#!/usr/bin/env python3
"""After rendering beat clips, stitch the preview and (re)write beats.json + a round entry.
Usage: build_preview.py <project> [--summary "what changed"] [--changed b03,b07]
Reads .work/storyboard.json for beat order/titles/text/layout and expects one clip per beat at
.work/beats/<beat-id>.mp4 (same codec/size/fps for all). Writes .work/preview.mp4, .work/beats.json,
appends .work/rounds.json, and marks notes on older pictures that were addressed as 'applied' only if
The agent passes --applied n1,n2."""
import sys, json, subprocess, pathlib, hashlib, argparse, time, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--summary", default="")
ap.add_argument("--changed", default=""); ap.add_argument("--applied", default="")
a = ap.parse_args(); proj = pathlib.Path(a.project).resolve(); work = proj / ".work"
sb = json.loads((work / "storyboard.json").read_text())
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout)
beats, t, h = [], 0.0, hashlib.sha1()
lst = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
for b in sb["beats"]:
    clip = work / "beats" / f"{b['id']}.mp4"
    if not clip.exists(): sys.exit(f"missing clip for {b['id']}: {clip}")
    d = dur(clip); st = clip.stat(); h.update(f"{clip.name}:{st.st_size}:{st.st_mtime_ns}".encode())
    beats.append({"id": b["id"], "start": round(t, 3), "end": round(t + d, 3), "title": b.get("title", ""),
                  "text": b.get("say", ""), "layout": b.get("layout", ""), "clip": f".work/beats/{clip.name}"})
    lst.write(f"file '{clip}'\n"); t += d
lst.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", "-movflags", "+faststart", str(work / "preview.mp4")], check=True)
pic = h.hexdigest()[:8]
old = json.loads((work / "beats.json").read_text()) if (work / "beats.json").exists() else {}
fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(work / "preview.mp4")], capture_output=True, text=True).stdout.strip()
num, _, den = fps.partition("/"); fps = round(float(num) / float(den or 1), 3) if num else 30
(work / "beats.json").write_text(json.dumps({"picture": pic, "video": ".work/preview.mp4", "duration": round(t, 3), "fps": fps,
    "verified": False, "cues_hash": old.get("cues_hash") if old.get("picture") == pic else None, "beats": beats}, indent=1))
rp = work / "rounds.json"; rounds = json.loads(rp.read_text())["rounds"] if rp.exists() else []
if not rounds or rounds[-1]["picture"] != pic:
    rounds.append({"n": len(rounds) + 1, "picture": pic, "at": time.strftime("%Y-%m-%d %H:%M"), "summary": a.summary or ("first build" if not rounds else ""),
                   "beats_changed": [x for x in a.changed.split(",") if x]})
    rp.write_text(json.dumps({"rounds": rounds}, indent=1))
if a.applied:
    np_ = work / "notes.json"; notes = json.loads(np_.read_text())
    for n in notes.get("notes", []):
        if n["id"] in a.applied.split(","): n["status"] = "applied"
    np_.write_text(json.dumps(notes, indent=1))
print(f"picture {pic}: {len(beats)} beats, {t:.1f}s -> .work/preview.mp4, beats.json (verified=false until beat-checker passes)")
