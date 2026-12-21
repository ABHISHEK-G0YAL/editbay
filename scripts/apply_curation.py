#!/usr/bin/env python3
"""Copy curated sounds into <project>/sounds/. Usage: apply_curation.py <project> [--maybe]
Copies every 'yes' (and 'maybe' with --maybe) from .work/curation.json and writes sounds/INDEX.json
(name, category, desc, duration) which the sound-design step uses as its only allowed palette."""
import sys, json, shutil, pathlib
proj = pathlib.Path(sys.argv[1]).resolve(); work = proj / ".work"; take = {"yes"} | ({"maybe"} if "--maybe" in sys.argv else set())
idx = json.loads((work / "sounds-index.json").read_text())["sounds"]; dec = json.loads((work / "curation.json").read_text()).get("decisions", {})
out = proj / "sounds"; out.mkdir(exist_ok=True); kept = []
for s in idx:
    if dec.get(s["id"]) in take:
        src = (proj / s["file"]).resolve(); dst = out / (s["id"] + src.suffix); shutil.copy(src, dst)
        kept.append({k: s.get(k) for k in ("id", "name", "category", "desc", "duration", "lufs")} | {"file": f"sounds/{dst.name}"})
(out / "INDEX.json").write_text(json.dumps(kept, indent=1))
print(f"{len(kept)} sounds -> sounds/ ({sum(1 for v in dec.values() if v=='no')} rejected)")
