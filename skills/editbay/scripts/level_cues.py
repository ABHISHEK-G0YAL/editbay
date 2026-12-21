#!/usr/bin/env python3
"""Set each cue's gain so it sits a fixed distance under the voice, and enforce the density rule.

Usage: level_cues.py <project> [--under 22] [--video .work/preview.voice.mp4] [--max 8 --per 30] [--force]

His rule: cues 18-26 LU under the voice, at most 8 every 30 s, only sounds a human has listened to.
- Voice loudness = integrated LUFS of the voice-only preview (or --video).
- Sound loudness = max momentary LUFS of the sound file.
- gain_db = (voice - under) - sound, written into .work/cues.json (cues that already have gain_db keep it
  unless --force, so a hand-tuned cue is not overwritten).
- Warns (exit 1) when any 30 s window holds more than 8 cues, or a cue's sound is not in sounds/INDEX.json
  (i.e. nobody said Yes to it in the curation player)."""
import argparse, json, pathlib, re, subprocess, sys

ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--under", type=float, default=22.0)
ap.add_argument("--video"); ap.add_argument("--max", type=int, default=8); ap.add_argument("--per", type=float, default=30.0)
ap.add_argument("--force", action="store_true")
a = ap.parse_args()
proj = pathlib.Path(a.project).resolve(); work = proj / ".work"
cp = work / "cues.json"; doc = json.loads(cp.read_text()); cues = doc.get("cues", [])

def ebur(p, pad=False):
    af = "apad=whole_dur=0.5,ebur128" if pad else "ebur128"   # one-shots shorter than the 400 ms window get padded
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", af, "-f", "null", "-"], capture_output=True, text=True).stderr
def integrated(p):
    m = re.findall(r"I:\s*(-?[\d.]+) LUFS", ebur(p)); return float(m[-1]) if m else None
def momentary_max(p):
    ms = [float(x) for x in re.findall(r"\sM:\s*(-?[\d.]+)", ebur(p, pad=True)) if float(x) > -70]; return max(ms) if ms else None

vid = proj / (a.video or (".work/preview.voice.mp4" if (work / "preview.voice.mp4").exists() else ".work/preview.mp4"))
V = integrated(vid)
if V is None: sys.exit(f"could not measure voice loudness in {vid}")
target = V - a.under
print(f"voice {V:.1f} LUFS -> cues at about {target:.1f} LUFS ({a.under:g} LU under)")
cache, problems = {}, 0
for c in cues:
    if "gain_db" in c and not a.force: continue
    f = proj / c["file"]
    if f not in cache: cache[f] = momentary_max(f)
    L = cache[f]
    c["gain_db"] = round(max(-40.0, min(12.0, target - L)), 1) if L is not None else -12.0
    print(f"  {c['t']:7.2f}  {c['sound']:<28} {'?' if L is None else f'{L:.1f}'} LUFS -> gain {c['gain_db']:+.1f} dB")

ts = sorted(c["t"] for c in cues)
for i, t in enumerate(ts):
    n = sum(1 for u in ts[i:] if u < t + a.per)
    if n > a.max:
        print(f"WARN too dense: {n} cues in {a.per:g} s from {t:.1f}s (max {a.max})"); problems = 1; break
ix = proj / "sounds" / "INDEX.json"
if ix.exists():
    d = json.loads(ix.read_text()); d = d.get("sounds", []) if isinstance(d, dict) else d
    ok = {s.get("id") for s in d} | {s.get("file") for s in d}
    for c in cues:
        if c.get("sound") not in ok and c.get("file") not in ok: print(f"WARN {c['sound']} at {c['t']:.1f}s is not a curated (Yes) sound"); problems = 1
cp.write_text(json.dumps(doc, indent=1))
print(f"wrote gains for {len(cues)} cues")
sys.exit(problems)
