#!/usr/bin/env python3
"""Mix sound cues (.work/cues.json) into a video. Usage: mix_cues.py <project> [in=.work/preview.mp4] [out=.work/preview.mp4] [--duck]
Video is stream-copied; only audio is re-encoded. When writing the preview it updates beats.json cues_hash
so the beats player knows the cues are baked in. --duck lowers cues further under speech (sidechain)."""
import sys, json, subprocess, pathlib, shutil
proj = pathlib.Path(sys.argv[1]).resolve(); work = proj / ".work"
args = [x for x in sys.argv[2:] if not x.startswith("--")]; duck = "--duck" in sys.argv
src = proj / (args[0] if args else ".work/preview.mp4"); out = proj / (args[1] if len(args) > 1 else ".work/preview.mp4")
cues = json.loads((work / "cues.json").read_text()).get("cues", [])
def cues_hash(cs):  # must match editor/ui/beats.html cuesHash()
    s = ";".join(f"{c['t']:.3f}|{c['sound']}|{float(c.get('gain_db', -12)):g}" for c in cs); x = 2166136261
    for ch in s: x ^= ord(ch); x = (x * 16777619) & 0xFFFFFFFF
    return f"{x:08x}"
base = src
if out == src:  # keep a clean voice-only copy to mix from, so repeated rounds don't stack cues
    clean = work / "preview.voice.mp4"
    if not clean.exists(): shutil.copy(src, clean)
    base = clean
inputs, fc, labels = ["-i", str(base)], [], ["[0:a]"]
for i, c in enumerate(cues):
    inputs += ["-i", str(proj / c["file"])]; ms = int(round(c["t"] * 1000))
    fc.append(f"[{i+1}:a]aresample=48000,adelay={ms}|{ms},volume={float(c.get('gain_db', -12))}dB[c{i}]"); labels.append(f"[c{i}]")
if cues:
    if duck:
        fc.append("".join(labels[1:]) + f"amix=inputs={len(cues)}:normalize=0[sfx];[sfx][0:a]sidechaincompress=threshold=0.05:ratio=4[sfxd];[0:a][sfxd]amix=inputs=2:normalize=0[a]")
    else:
        fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first[a]")
    tmp = out.with_suffix(".mixing.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(out)
else:
    shutil.copy(base, out)
bj = work / "beats.json"
if out == work / "preview.mp4" and bj.exists():
    b = json.loads(bj.read_text()); b["cues_hash"] = cues_hash(cues) if cues else None; bj.write_text(json.dumps(b, indent=1))
print(f"mixed {len(cues)} cues -> {out}")
