---
name: edit-template
description: Saves a finished edit's style as a reusable template (palette, type, motion vocabulary, beat compositions, curated sounds, render settings), upgrades an existing template with the latest notes (template one → v2), or makes variants of a finished edit (recolors, alternate hooks) for A/B testing. Use after a video is finished, or when the user says "use template X" or "make variants".
argument-hint: "save <name> | upgrade <name> | variants"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# Templates: make the workflow better every run

## save <name>
Write `templates/<name>/` (inside the project, or a shared `~/video-templates/<name>/` if the user wants it
across projects):
- `style.md`: palette (hex), fonts, caption style, layout rules, motion vocabulary (named moves + when to use them)
- `compositions/`: the reusable HyperFrames beat compositions (hook, split, full-graphic, list, screen demo, CTA),
  parameterized
- `sfx/` + `INDEX.json`: the curated sounds, copied from `sounds/` (his: `templates/ivory/sfx/`). Next time,
  sound-curation copies them back and skips the curation round.
- `beats.md`: typical beats per minute, which layouts follow which, pacing notes
- `render.md`: size/fps/encoder that worked on this hardware
- `CHANGELOG.md`: v1 = what this video established
Next video: in setup, "use template <name>". The storyboard then starts from it instead of references.

## upgrade <name>
After the second video, fold that video's notes into the template (they show what the template got wrong):
read `.work/notes.json` (applied notes) and the storyboard changes, update `style.md`/`compositions/`, bump the
version, and log it in `CHANGELOG.md` ("v2: tighter captions, no full-black backgrounds"). Repeat every video.

## variants
- **Recolor**: re-render the finished edit with another palette from the template. Only colors change; timing and
  beats are untouched, so it's cheap. Name each palette after the base look, as he does: one edit in his "sky"
  look became five: `sky`, `sky noir`, `sky storm`, `sky sunset`, `sky vice pastel`. Save the palettes in
  `style.md` so the next video can recolor in one line. Export `final/<name>-<palette>.mp4`.
  How he uses them: post all five as Instagram trial reels in the same 48-hour window, then boost the winner
  and cross-post it. He says the recolors were not flagged as similar content. That's his observation, not a
  platform guarantee; verify it yourself.
- **Alternate hooks**: hook takes are recorded in `edl.json` `hooks` during the rough cut. After the main edit
  (hook 1) is approved, for each other hook: swap only the hook clip, re-time and re-render only the hook beats
  (the body beats and their delivery slices are reused), and export `final/<name>-v2-hook2.mp4`,
  `final/<name>-v3-hook3.mp4`.
- Variants multiply, so ask before rendering more than three, and render them with the final-render settings.

## His looks, for reference
His short-form templates are `charcoal`, `inverse` and `sky` (plus recolors), grown from "template one" →
"+ his new notes" → "template one, v2". His skill is called `/claude-edit`; this pack's is `editbay` (`/editbay:editbay` in Claude Code).
