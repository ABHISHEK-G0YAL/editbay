---
name: storyboard
description: Step 03 of the video editing workflow. Splits the transcript into beats (about 5 per minute), designs each beat's visuals from the references or template, renders only 1–2 stills per beat with HyperFrames/Playwright, and opens the Storyboard editor where the user marks each beat keep/change/drop with comments. Use alongside the rough cut, before any full rendering.
argument-hint: "[project-dir]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 03 · Storyboard (stills, not video)

Runs **in parallel** with the rough cut. A beat is a scene: something different happens on screen. A 10-minute
video is about 50 beats; a 40-second short is about 8–10. Stills only, so changing direction now costs seconds, not
hours of rendering.

## Build it
1. Read `.work/brief.md`, the references (watch them: sample frames with `scripts/sample_frames.sh`) or
   `templates/<name>/style.md`.
2. Split `.work/transcript.json` into beats on topic shifts, emphasis, lists, examples, CTAs. For each beat write:
   `id` (b01…), `n`, `title` (short, caps-style), `start_word`/`end_word` (indices into the flat word list, so
   rough-cut trims never break the storyboard), `start`/`end` (cut time, from the current `edl.json`),
   `layout` (`full-face`, `split`, `full-graphic`, `screen`, `broll`, `text`), `say` (the words), `on_screen`
   (concrete visual direction in editor vocabulary: "macro crop on Download, pull back to a wall of 100 chat
   boxes, 99 drop out"), `wording` (exact on-screen text).
3. Make the stills. Per beat, author a HyperFrames composition `hf/compositions/<id>.html` (see
   `${CLAUDE_SKILL_DIR}/../editbay/reference/hyperframes.md`), then render 1–2 draft frames:
   `npx hyperframes render -c compositions/<id>.html --format png-sequence --fps 2 --quality draft -o <project>/.work/storyboard/<id>`.
   Keep the 1–2 most representative frames as `.work/storyboard/<id>-1.png`, `-2.png` and delete the rest.
   (Alternative: screenshot `npx hyperframes preview` with Playwright at the beat's key moment.)
   For face shots, grab the actual frame from the footage at that time with ffmpeg.
4. Write `.work/storyboard.json` (`title`, `version`, `intro` = what changed / what to look at, `beats`).
   Format: `${CLAUDE_SKILL_DIR}/../editbay/reference/data-formats.md`.

## Open the editor
```bash
bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/open_editor.sh" <project> storyboard
```
The user sees numbered beats with time range, stills, You say / On screen / Wording, and a Keep/Change/Drop
choice plus a comment per beat, with a general note on top. Everything autosaves to `storyboard-feedback.json`.

End your turn: *"Storyboard v1 is up: N beats. Go through it carefully; every change after this costs real
render time. Mark beats Change/Drop with a note, then say **go**, or **approved**."*

## On "go"
Read `storyboard-feedback.json` and `general`. For every `change`/`drop`, update only that beat (stills, on_screen,
wording; dropped beats merge their words into the neighbor), bump `version`, rewrite `intro` with "vN: what
changed", clear the handled feedback entries, and reopen. Untouched beats keep their stills, so don't re-render them.

## On approval → gate
`state.py <project> set storyboard_approved true`. If `rough_cut_approved` is also true, start `build-edit`;
otherwise tell the user the storyboard is locked and the rough cut is what's left.
