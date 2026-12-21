---
name: sound-curation
description: Step 05a of the video editing workflow. Takes a real-recording sound library (e.g. github.com/Leonxlnx/earshot), indexes it, and opens the Sound curation editor where the user marks every sound Yes/Maybe/No, auditioning it alone or over their own voice. Then copies only the keepers into sounds/. Use once per library, before sound design, or when the user wants to re-curate sounds.
argument-hint: "[project-dir] [library-dir-or-repo-url]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 05a · Sound curation (once, then reuse forever)

AI-generated sound effects sound cheap. Use real recordings, and curate them: give the agent hundreds of
sounds and it will reach for junk every time. Curate them once and keep ~10–25.

## Get a library
**Already curated?** If the chosen template has `templates/<name>/sfx/` (his lives at `templates/ivory/sfx/`:
`es-knock-wood.wav`, `es-click-snap.wav`, `es-whoosh-fast-crisp.wav`, `es-pop-1.wav`, …), copy it into `sounds/`,
write `sounds/INDEX.json` from it, and skip this step.

Otherwise ask the user for a library. The video uses **earshot**: https://github.com/Leonxlnx/earshot
(site: leonxlnx.github.io/earshot-site; MIT). It is not a folder of files: it is a CLI, Python package, MCP
server and Claude Code plugin that renders *new takes from real recordings* on request
(`earshot make "three variations of a footstep on gravel" -o step.ogg`), from a catalogue of 922 designs, and
`earshot build` assembles what the catalogue lacks from recorded parts. Its README gives the install
(`npx skills add Leonxlnx/earshot` for the agent skills, `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`
for the tool). Before installing anything, show the user the repo and its license and get an OK. Then render a
starter set for the jobs your edit needs into a folder outside the project, e.g. `~/sfx/earshot/<category>/`
(he curated 78: *Moves: layout switches, things flying in*, clicks, pops, knocks…), and write a sidecar
`<name>.txt` with earshot's own description of each file.
Any folder of wav/mp3/ogg files works too: subfolders become categories; a sidecar `<name>.json` with
`{"desc": …, "category": …}`, or a `<name>.txt`, adds descriptions.

## Index + open
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/index_sounds.py" <project> <library-dir> --voice raw/<take>@<seconds-with-speech>
bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/open_editor.sh" <project> sounds
```
The editor shows "78 of 78 decided · 22 yes · 0 maybe · 56 no", filters (Not decided / All / Yes / Maybe / No),
one section per category ("Moves: layout switches, things flying in · 23 shown"), and waveform rows with ▶ and
**v**. Every sound is **levelled** (played as if it peaked at −23 LUFS) so quiet ones get a fair hearing. **v**
plays it under a 3 s sample of the user's voice *at the level it would sit in the edit* (22 LU under), which is
how it will really be heard. Clicking a waveform plays from that point (useful for long files). Picks save as
you go. Keys: Space, V, J/K, Y/M/N, with auto-advance after each pick.

End your turn: *"Curation is open: N sounds. Pick Yes/Maybe/No (Y/M/N keys). He kept 22 of 78; aim for 10–25
keepers. Say **go** when done."*

## On "go"
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/apply_curation.py" <project>          # add --maybe to keep maybes
```
That copies the keepers into `sounds/` with `sounds/INDEX.json`. Report the count per category, then go straight on to
`sound-design`. Save the curated set into the template later so the next video skips this step.
