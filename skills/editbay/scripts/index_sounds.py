#!/usr/bin/env python3
"""Index a sound library for the curation editor.
Usage: index_sounds.py <project> <library-dir> [--voice raw/take.mp4@12.0]
Category = the sound's parent folder (or a 'category' in a sidecar <name>.json); description from
sidecar <name>.json {"desc": ...} or <name>.txt. The library dir is symlinked into the project as
.work/library so the editor can serve it. --voice cuts 3 s of your voice for the 'play over voice' button."""
import sys, json, subprocess, pathlib, array, argparse, os
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("library"); ap.add_argument("--voice")
a = ap.parse_args(); proj = pathlib.Path(a.project).resolve(); work = proj / ".work"; lib = pathlib.Path(a.library).resolve()
link = work / "library"
if link.is_symlink() or link.exists():
    if link.is_symlink(): link.unlink()
if not link.exists(): os.symlink(lib, link)
def peaks(p, n=80):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    x = array.array("h"); x.frombytes(raw[: len(raw) // 2 * 2])
    if not x: return [], 0
    w = max(1, len(x) // n); pk = [max(abs(v) for v in x[i:i + w]) for i in range(0, len(x), w)][:n]; m = max(pk) or 1
    return [round(v / m, 2) for v in pk], len(x) / 8000
def loudness(p):
    """Max momentary loudness (LUFS, 400 ms window). Short one-shots are padded to 0.5 s so the meter can read them."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "apad=whole_dur=0.5,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    ms = [float(m) for m in __import__("re").findall(r"\sM:\s*(-?[\d.]+)", r)]
    ms = [m for m in ms if m > -70]
    return round(max(ms), 1) if ms else None
REF = -23.0   # preview level: every sound is played as if it peaked at -23 LUFS, so quiet ones get a fair hearing
sounds = []
for p in sorted(lib.rglob("*")):
    if p.suffix.lower() not in {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aif", ".aiff"}: continue
    meta = {}
    if p.with_suffix(".json").exists():
        try: meta = json.loads(p.with_suffix(".json").read_text())
        except Exception: pass
    elif p.with_suffix(".txt").exists(): meta = {"desc": p.with_suffix(".txt").read_text().strip()}
    pk, d = peaks(p); rel = p.relative_to(lib); L = loudness(p)
    sounds.append({"id": str(rel.with_suffix("")).replace("/", "-").replace(" ", "_"), "file": f".work/library/{rel}",
                   "name": meta.get("name") or str(rel.with_suffix("")), "category": meta.get("category") or (rel.parent.name if rel.parent.name else "Other"),
                   "duration": round(d, 2), "desc": meta.get("desc", ""), "peaks": pk,
                   "lufs": L, "level_db": round(max(-24.0, min(18.0, REF - L)), 1) if L is not None else 0.0})
idx = {"library": str(lib), "sounds": sounds, "preview_ref_lufs": REF}
if a.voice:
    src, _, at = a.voice.partition("@")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", at or "0", "-t", "3", "-i", str(proj / src), "-vn", "-ac", "1", str(work / "voice-sample.wav")], check=True)
    idx["voice_sample"] = ".work/voice-sample.wav"
    idx["voice_lufs"] = loudness(work / "voice-sample.wav")
    idx["under_lu"] = 22   # 'V' plays a sound this far under your voice: the level it would sit at in the edit (18-26 LU)
(work / "sounds-index.json").write_text(json.dumps(idx, indent=1))
print(f"indexed {len(sounds)} sounds from {lib}")
