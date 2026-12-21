#!/usr/bin/env python3
"""List silences via ffmpeg silencedetect. Usage: find_dead_air.py <video> [noise_db=-35] [min_sec=0.4]
Prints JSON [{start,end,dur}] - candidates for the rough cut (a human still reviews them)."""
import sys, re, json, subprocess
v = sys.argv[1]; db = sys.argv[2] if len(sys.argv) > 2 else "-35"; d = sys.argv[3] if len(sys.argv) > 3 else "0.4"
r = subprocess.run(["ffmpeg","-hide_banner","-i",v,"-af",f"silencedetect=noise={db}dB:d={d}","-f","null","-"],capture_output=True,text=True)
st, out = None, []
for l in r.stderr.splitlines():
    if m := re.search(r"silence_start: ([\d.]+)", l): st = float(m[1])
    if (m := re.search(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", l)) and st is not None:
        out.append({"start": st, "end": float(m[1]), "dur": float(m[2])}); st = None
print(json.dumps(out, indent=1))
