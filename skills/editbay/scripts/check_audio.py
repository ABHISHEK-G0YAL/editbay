#!/usr/bin/env python3
"""Step one of the kickoff prompt: "First check the audio is actually there."

Usage: check_audio.py <file> [<file> ...]

For each file: does it have an audio stream, how loud is it (mean / max dBFS via volumedetect), and how much
of it is near-silent. Exit code 1 if any file has no audio or is effectively silent, so the agent stops before
cutting a video whose mic was muted or recorded to a separate file (then ask for the mic file and use
clap_offset.py to sync)."""
import json, re, subprocess, sys

bad = 0
for f in sys.argv[1:]:
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f],
                                   capture_output=True, text=True).stdout or "{}")
    aud = [s for s in pr.get("streams", []) if s.get("codec_type") == "audio"]
    dur = float(pr.get("format", {}).get("duration", 0) or 0)
    if not aud:
        print(f"NO AUDIO  {f}  (video only: is the mic recorded to a separate file?)"); bad = 1; continue
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-map", "0:a:0", "-af", "volumedetect,silencedetect=noise=-50dB:d=1",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = float((re.search(r"mean_volume: (-?[\d.]+)", r) or [0, -99])[1])
    peak = float((re.search(r"max_volume: (-?[\d.]+)", r) or [0, -99])[1])
    sil = sum(float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r))
    ok = mean > -50 and peak > -30 and (dur == 0 or sil / dur < 0.9)
    bad |= not ok
    a0 = aud[0]
    print(f"{'OK      ' if ok else 'SILENT? '}  {f}  {a0.get('codec_name')} {a0.get('sample_rate')}Hz ch={a0.get('channels')}  "
          f"mean {mean:.1f} dBFS  peak {peak:.1f} dBFS  near-silent {sil:.0f}s of {dur:.0f}s")
sys.exit(1 if bad else 0)
