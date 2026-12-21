#!/usr/bin/env python3
"""Waveform peaks for the rough-cut editor. Usage: peaks.py <project> [source-rel-path] [rate=50]
Writes <project>/.work/peaks.json. Source defaults to edl.json's source."""
import sys, json, subprocess, pathlib, array
proj = pathlib.Path(sys.argv[1]); work = proj / ".work"
src = sys.argv[2] if len(sys.argv) > 2 else json.loads((work / "edl.json").read_text())["source"]
rate = int(sys.argv[3]) if len(sys.argv) > 3 else 50
SR = 8000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(proj / src), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
a = array.array("h"); a.frombytes(raw); win = SR // rate
pk = [max((abs(x) for x in a[i:i + win]), default=0) for i in range(0, len(a), win)]
m = max(pk) or 1
# perceptual-ish scaling so quiet speech is still visible
out = [round(min(1.0, (p / m) ** 0.6), 3) for p in pk]
(work / "peaks.json").write_text(json.dumps({"source": src, "rate": rate, "duration": len(a) / SR, "peaks": out}))
print(f"peaks.json: {len(out)} peaks @ {rate}/s for {src}")
