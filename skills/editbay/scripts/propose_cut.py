#!/usr/bin/env python3
"""First-pass rough cut. Usage:
  propose_cut.py <project> <source-rel-path> [--max-gap 0.55] [--pad 0.12] [--noise -35] [--fillers um,uh,erm,ah,hmm]

Dead air comes from the AUDIO (ffmpeg silencedetect), not from word timestamps: Whisper often stretches
words across pauses, so transcript-only cutting misses them. Words are used for filler removal and for
trimming the head/tail. Writes .work/edl.json. This is only a proposal: the agent then removes retakes and
false starts, and the user trims in the rough-cut editor."""
import sys, json, argparse, pathlib, re, subprocess

ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("source")
ap.add_argument("--max-gap", type=float, default=0.55, help="silences longer than this are cut")
ap.add_argument("--pad", type=float, default=0.12, help="breath kept on each side of a cut")
ap.add_argument("--noise", default="-35", help="silence threshold in dB")
ap.add_argument("--fillers", default="um,uh,uhm,erm,ah,hmm,mm")
a = ap.parse_args()
proj = pathlib.Path(a.project); work = proj / ".work"; src = proj / a.source

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                           capture_output=True, text=True, check=True).stdout)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", f"silencedetect=noise={a.noise}dB:d={a.max_gap}", "-f", "null", "-"],
                   capture_output=True, text=True)
sil, st = [], None
for l in r.stderr.splitlines():
    if m := re.search(r"silence_start: (-?[\d.]+)", l): st = max(0.0, float(m[1]))
    if (m := re.search(r"silence_end: ([\d.]+)", l)) and st is not None: sil.append((st, float(m[1]))); st = None
if st is not None: sil.append((st, dur))

words = []
tp = work / "transcript.json"
if tp.exists():
    words = [w for s in json.loads(tp.read_text()) for w in s.get("words", [])]
fill = set(a.fillers.split(","))

removed = []
# head / tail before first and after last word
if words:
    if words[0]["start"] - a.pad > 0.05: removed.append([0.0, words[0]["start"] - a.pad, "head"])
    if dur - (words[-1]["end"] + a.pad) > 0.05: removed.append([words[-1]["end"] + a.pad, dur, "tail"])
for s, e in sil:
    s2, e2 = (s + a.pad if s > 0 else 0.0), (e - a.pad if e < dur else dur)
    if e2 - s2 > 0.05: removed.append([s2, e2, "dead air"])
for w in words:
    if re.sub(r"[^a-z]", "", w["w"].lower()) in fill:
        removed.append([w["start"], w["end"], f"filler '{w['w'].strip()}'"])

# merge removed ranges, then keep the complement
removed.sort()
merged = []
for s, e, why in removed:
    if merged and s <= merged[-1][1] + 0.02:
        merged[-1][1] = max(merged[-1][1], e)
        if why not in merged[-1][2]: merged[-1][2] += f", {why}"
    else:
        merged.append([s, e, why])
clips, t = [], 0.0
for s, e, _ in merged:
    if s - t > 0.15: clips.append({"in": round(t, 3), "out": round(s, 3)})
    t = max(t, e)
if dur - t > 0.15: clips.append({"in": round(t, 3), "out": round(dur, 3)})
for i, c in enumerate(clips): c["id"] = f"c{i+1}"

# "proposed" is the baseline the Cut review page diffs against ("5 edges moved, -0.10 s", amber words the user
# pulled back). Whenever the agent itself changes the clips (retakes, applying "go"), it rewrites "proposed" too.
# "flags" are optional trims / spellings the agent wants the user's ear on: [{"t": src_sec, "kind": "trim", "note": "..."}].
edl = {"source": a.source, "version": 1, "clips": clips,
       "proposed": [{"in": c["in"], "out": c["out"]} for c in clips], "flags": [],
       "removed": [{"in": round(s, 3), "out": round(e, 3), "reason": why} for s, e, why in merged]}
(work / "edl.json").write_text(json.dumps(edl, indent=1))
kept = sum(c["out"] - c["in"] for c in clips)
print(f"edl.json: {len(clips)} clips, {kept:.1f}s kept of {dur:.1f}s, {len(merged)} cuts "
      f"({sum(1 for m in merged if 'dead air' in m[2])} dead air, {sum(1 for m in merged if 'filler' in m[2])} filler)")
