#!/usr/bin/env python3
"""List likely retakes / false starts so the agent can keep the LAST clean take of each line.

Usage: find_retakes.py <project> [--window 45] [--min-words 3] [--apply]

Reads .work/transcript.json (word timestamps). A line is a retake candidate when a later sentence, within
--window seconds, starts with the same first --min-words words (case/punctuation ignored) or repeats most
of it. Prints candidates; with --apply it removes the earlier take from .work/edl.json (clips split around it),
records it in "removed" with reason "retake", and rewrites "proposed" so the Cut review baseline matches.
Lines inside edl.json "hooks" (alternate openings the user recorded on purpose) are never retakes: they
are skipped. Always listen before trusting it: the agent reviews the list, the user hears every join in the editor."""
import argparse, json, pathlib, re

ap = argparse.ArgumentParser(); ap.add_argument("project")
ap.add_argument("--window", type=float, default=45.0); ap.add_argument("--min-words", type=int, default=3)
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()
work = pathlib.Path(a.project) / ".work"
segs = json.loads((work / "transcript.json").read_text())
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())

# sentence-ish units: split segments on sentence punctuation, keep word timings
units = []
for s in segs:
    cur = []
    for w in s.get("words", []):
        cur.append(w)
        if re.search(r"[.!?]$", w["w"].strip()):
            units.append(cur); cur = []
    if cur: units.append(cur)
units = [u for u in units if len(u) >= a.min_words]
# alternate hooks look exactly like retakes ("hook one / hook two / hook three"): leave them alone
ep0 = work / "edl.json"
hooks = json.loads(ep0.read_text()).get("hooks", []) if ep0.exists() else []
in_hook = lambda u: any(h["in"] - 0.2 <= u[0]["start"] and u[-1]["end"] <= h["out"] + 0.2 for h in hooks)
units = [u for u in units if not in_hook(u)]
if hooks: print(f"skipping {len(hooks)} recorded hook(s)")

def covered(x, y):
    """Share of the EARLIER take's words that the later take repeats (in order, small drift allowed)."""
    A, B = [norm(w["w"]) for w in x], [norm(w["w"]) for w in y]
    j = hit = 0
    for w in A:
        for k in range(j, min(len(B), j + 3)):
            if B[k] == w: hit += 1; j = k + 1; break
    return hit / max(1, len(A))

cands = []
for i, u in enumerate(units):
    head = [norm(w["w"]) for w in u[:a.min_words]]
    for v in units[i + 1:]:
        if v[0]["start"] - u[-1]["end"] > a.window: break
        # the later take must be at least ~as complete as the earlier one (a later fragment is not a retake of a full line)
        if len(v) < 0.6 * len(u): continue
        if [norm(w["w"]) for w in v[:a.min_words]] == head and covered(u, v) >= 0.6 or covered(u, v) >= 0.8:
            cands.append({"in": round(u[0]["start"], 3), "out": round(u[-1]["end"], 3),
                          "earlier": " ".join(w["w"].strip() for w in u), "kept": " ".join(w["w"].strip() for w in v),
                          "kept_at": round(v[0]["start"], 3)})
            break

for c in cands:
    print(f"{c['in']:8.2f}-{c['out']:<8.2f} retake of line at {c['kept_at']:.2f}\n   cut : {c['earlier']}\n   keep: {c['kept']}")
print(f"{len(cands)} retake candidate(s)")

if a.apply and cands:
    ep = work / "edl.json"; edl = json.loads(ep.read_text())
    for c in cands:
        out = []
        for cl in edl["clips"]:
            if cl["out"] <= c["in"] or cl["in"] >= c["out"]: out.append(cl); continue
            if cl["in"] < c["in"] - 0.15: out.append({**cl, "out": c["in"]})
            if cl["out"] > c["out"] + 0.15: out.append({**cl, "id": cl["id"] + "b", "in": c["out"]})
        edl["clips"] = out
        edl.setdefault("removed", []).append({"in": c["in"], "out": c["out"], "reason": "retake"})
    edl["proposed"] = [{"in": c["in"], "out": c["out"]} for c in edl["clips"]]
    edl["version"] = edl.get("version", 1) + 1
    ep.write_text(json.dumps(edl, indent=1)); print(f"applied: edl.json now {len(edl['clips'])} clips")
