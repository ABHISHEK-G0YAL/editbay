#!/usr/bin/env python3
"""Render the rough cut (edl.json) to a file with ffmpeg. Usage: render_cut.py <project> [out=.work/rough-cut/cut.mp4] [--fast]
--fast renders 720p ultrafast for review; default keeps source resolution."""
import sys, json, subprocess, pathlib
proj = pathlib.Path(sys.argv[1]); work = proj / ".work"; fast = "--fast" in sys.argv
args = [x for x in sys.argv[2:] if not x.startswith("--")]
out = proj / (args[0] if args else ".work/rough-cut/cut.mp4"); out.parent.mkdir(parents=True, exist_ok=True)
edl = json.loads((work / "edl.json").read_text()); clips = edl["clips"]
parts, labels = [], ""
for i, c in enumerate(clips):
    parts.append(f"[0:v]trim={c['in']}:{c['out']},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={c['in']}:{c['out']},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0,c['out']-c['in']-0.012):.3f}:d=0.012[a{i}]")
    labels += f"[v{i}][a{i}]"
fc = ";".join(parts) + f";{labels}concat=n={len(clips)}:v=1:a=1[v][a]"
if fast: fc += ";[v]scale=-2:720[v2]"
(work / "rough-cut" / "filter.txt").write_text(fc)  # kept for debugging
enc = ["-c:v", "libx264", "-preset", "ultrafast" if fast else "medium", "-crf", "23" if fast else "18", "-c:a", "aac", "-b:a", "192k"]
cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(proj / edl["source"]), "-filter_complex", fc,
       "-map", "[v2]" if fast else "[v]", "-map", "[a]", *enc, str(out)]
subprocess.run(cmd, check=True); print(f"wrote {out}")
