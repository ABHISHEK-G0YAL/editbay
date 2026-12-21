#!/usr/bin/env python3
"""Local review server for the video-edit-workflow editors.

Usage:  python3 server.py <project-dir> [--port 4870]

Serves (bound to 127.0.0.1 only):
  /                      index of editors with the current gate state
  /ui/<file>             the editor pages (rough-cut, storyboard, beats, sounds)
  /media/<path>          any file inside the project dir, with HTTP Range support (video seeking)
  GET  /api/<name>       <project>/.work/<name>.json   (404 -> {} )
  POST /api/<name>       writes JSON body to <project>/.work/<name>.json (allow-listed names)
  POST /api/approve/<gate>   sets a gate in .work/state.json to true (gate allow-list)
  POST /api/upload?name=x.png raw bytes -> .work/attachments/<stamp>-x.png (note attachments; type allow-list)

The editors never trigger Claude. They write files; the user says "go" / "approved" in chat and
Claude reads them. ("This page can't wake a session.")
"""
import argparse, json, mimetypes, os, re, sys, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

UI = Path(__file__).resolve().parent / "ui"
WRITABLE = {"edl", "storyboard-feedback", "notes", "curation", "cues", "events"}
READABLE = WRITABLE | {"state", "transcript", "storyboard", "beats", "checks", "rounds",
                       "sounds-index", "peaks", "manifest"}
GATES = {"rough_cut_approved", "storyboard_approved", "picture_approved", "sound_approved"}
UPLOAD_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".mov", ".webm", ".wav", ".mp3", ".pdf", ".txt"}
UPLOAD_MAX = 200 * 1024 * 1024
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("audio/wav", ".wav")


AUDIO_EXT = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aif", ".aiff"}


def safe_join(root: Path, rel: str) -> Path | None:
    p = (root / unquote(rel)).resolve()
    if p == root or root in p.parents:
        return p
    # .work/library is a symlink to the sound library outside the project (index_sounds.py). Serve audio
    # files from that one folder only: the one recorded in sounds-index.json.
    if unquote(rel).startswith(".work/library/") and p.suffix.lower() in AUDIO_EXT:
        try:
            lib = Path(json.loads((root / ".work/sounds-index.json").read_text())["library"]).resolve()
        except Exception:
            return None
        if lib in p.parents:
            return p
    return None


class H(BaseHTTPRequestHandler):
    root: Path = Path(".")

    def log_message(self, fmt, *a):  # quieter log
        sys.stderr.write("[editor] " + fmt % a + "\n")

    # ---------- helpers
    def send_json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def send_file(self, p: Path):
        if not p or not p.is_file():
            return self.send_error(404)
        size = p.stat().st_size
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
            if m[1]:
                start = int(m[1]); end = int(m[2]) if m[2] else end
            elif m[2]:
                start = size - int(m[2])
            end = min(end, size - 1)
            if start > end:
                self.send_response(416); self.send_header("Content-Range", f"bytes */{size}"); self.end_headers(); return
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with open(p, "rb") as f:
            f.seek(start); left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk: break
                    self.wfile.write(chunk); left -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def work(self, name):
        return self.root / ".work" / f"{name}.json"

    # ---------- routes
    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            return self.send_file(UI / "index.html")
        if path.startswith("/ui/"):
            return self.send_file(safe_join(UI, path[4:]))
        if path.startswith("/media/"):
            return self.send_file(safe_join(self.root, path[7:]))
        if path == "/api/project":
            return self.send_json({"name": self.root.name, "root": str(self.root)})
        if path.startswith("/api/"):
            name = path[5:]
            if name not in READABLE:
                return self.send_error(404)
            f = self.work(name)
            return self.send_json(json.loads(f.read_text()) if f.exists() else {})
        self.send_error(404)

    def do_POST(self):
        u = urlparse(self.path); path = u.path
        n = int(self.headers.get("Content-Length") or 0)
        if path == "/api/upload":
            return self.upload(n, parse_qs(u.query).get("name", ["attachment"])[0])
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except json.JSONDecodeError:
            return self.send_json({"error": "bad json"}, 400)
        if path.startswith("/api/approve/"):
            gate = path.rsplit("/", 1)[1]
            if gate not in GATES:
                return self.send_json({"error": "unknown gate"}, 400)
            st = self.work("state"); s = json.loads(st.read_text()) if st.exists() else {}
            s[gate] = True
            s.setdefault("approved_at", {})[gate] = time.strftime("%Y-%m-%dT%H:%M:%S")
            st.write_text(json.dumps(s, indent=2))
            self.log_event({"type": "approve", "gate": gate})
            return self.send_json(s)
        if path.startswith("/api/"):
            name = path[5:]
            if name not in WRITABLE:
                return self.send_json({"error": "not writable"}, 403)
            f = self.work(name); f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(body, indent=1)); tmp.replace(f)
            self.log_event({"type": "save", "file": f"{name}.json"})
            return self.send_json({"ok": True, "saved": f"{name}.json"})
        self.send_error(404)

    def upload(self, n, name):
        """Attachment for a note (a pasted screenshot, a reference clip). Stored in .work/attachments/."""
        ext = Path(name).suffix.lower()
        if ext not in UPLOAD_EXT:
            self.rfile.read(n); return self.send_json({"error": f"file type {ext or '?'} not allowed"}, 400)
        if n <= 0 or n > UPLOAD_MAX:
            self.rfile.read(n); return self.send_json({"error": "empty or too large (max 200 MB)"}, 413)
        stem = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(name).stem)[:40] or "file"
        rel = Path(".work") / "attachments" / f"{time.strftime('%Y%m%d-%H%M%S')}-{stem}{ext}"
        dst = self.root / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        with open(dst, "wb") as f:
            left = n
            while left > 0:
                chunk = self.rfile.read(min(1 << 20, left))
                if not chunk: break
                f.write(chunk); left -= len(chunk)
        self.log_event({"type": "upload", "file": str(rel)})
        return self.send_json({"ok": True, "path": str(rel)})

    def log_event(self, ev):
        ev["t"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        with open(self.root / ".work" / "events.log", "a") as f:
            f.write(json.dumps(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--port", type=int, default=4870)
    a = ap.parse_args()
    root = Path(a.project).resolve()
    (root / ".work").mkdir(parents=True, exist_ok=True)
    H.root = root
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"editor server: http://127.0.0.1:{a.port}/  (project {root})", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
