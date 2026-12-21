#!/usr/bin/env python3
"""Find the loudest transient (the clap) in the first N seconds. Usage: clap_offset.py <media> [window=15]
Run on camera audio and on external-mic audio; the difference of the two times is the sync offset."""
import sys, subprocess, numpy as np
f, win = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "15"
raw = subprocess.run(["ffmpeg","-v","error","-t",win,"-i",f,"-vn","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
a = np.abs(np.frombuffer(raw, dtype=np.int16).astype(float))
print(f"clap at {a.argmax()/16000:.3f}s")
