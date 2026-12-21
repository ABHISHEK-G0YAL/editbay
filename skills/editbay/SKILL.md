---
name: editbay
description: Editbay, the master video-editing skill. Chains the whole gated workflow (setup → rough cut → storyboard → edit → sound → final render) with a human approval gate after every step and browser editors for trimming, notes and sound picks. Use when the user wants raw footage turned into a finished video, says "edit my video", "continue the edit", "where are we", "go", or "approved" during an edit.
argument-hint: "[project-dir] (default: video-project)"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). It holds `scripts/`, `editor/`, `reference/` and `templates/`,
> which every step skill of this pack uses.

# Editbay: the chained video-editing workflow

You run a six-step pipeline. Each step is its own skill. You move forward **only** when the user approves.
The first edit is never the final one. So decide things at the cheapest layer first: timing on audio,
then the look on stills, and only then rendered frames. Never try to produce the finished video in one pass.

```
01 setup ─► 02 rough cut ─┬─► 04 edit ─► 05 sound ─► 06 final ─► (template)
            03 storyboard ┘  (2 and 3 run in parallel; 4 needs both approved)
```

| Step | Skill | Editor (browser pane) | Gate in `.work/state.json` |
|------|-------|-----------------------|----------------------------|
| 00 | `editbay-setup` (once per computer) | — | — |
| 01 | `video-setup` | — | — |
| 02 | `rough-cut` | rough-cut | `rough_cut_approved` |
| 03 | `storyboard` | storyboard | `storyboard_approved` |
| 04 | `build-edit` | beats | `picture_approved` |
| 05 | `sound-curation` (once per library), then `sound-design` | sounds, sound-review | `sound_approved` |
| 06 | `final-render` | — | — |
| + | `edit-template` | — | — |

## Every time this skill runs
0. **First run on this computer.** If `~/.editbay/setup.json` does not exist, set the machine up before anything
   else: follow the `editbay-setup` skill (it asks only yes/no questions). If it exists with `"status": "declined"`,
   carry on, but when a step fails for a missing tool, offer `editbay-setup` again.
1. **Locate the project**: the folder the user named (the skill's argument), otherwise `video-project/` in the working directory. If
   `<project>/.work/state.json` doesn't exist, run step 01.
2. **Read the state**:
   ```bash
   cat <project>/.work/state.json; tail -n 5 <project>/.work/events.log 2>/dev/null
   ```
3. **Work out the next step** with the table above. The first gate that isn't true decides it, but steps 02
   and 03 are both "current" until both are approved.
4. **Interpret the user's message**:
   - "go" / "I left notes" / "applied my trims" → re-enter the current step's skill in *apply feedback* mode.
   - "approved" / "looks good" about the current step → if the gate isn't already true (they may have pressed
     Approve), set it: `python3 "${CLAUDE_SKILL_DIR}/scripts/state.py" <project> set <gate> true`. Then start the next step.
   - anything else → treat it as direction for the current step.
5. **Invoke the step skill** and follow it. Every step ends the same way (see
   `${CLAUDE_SKILL_DIR}/reference/human-in-the-loop.md`): open the editor, tell the user in one line what to
   review and to say **go** or **approved**, then **end your turn**. Don't wait, poll, or move ahead.
6. **Chain automatically on approval.** When a gate flips, go straight into the next step in the same turn
   (e.g. after the picture is approved, start sound curation) until you reach the next human gate.

## Status line to show the user each turn
`01 setup ✓ — 02 rough cut ✓ — 03 storyboard ● — 04 edit — 05 sound — 06 final` (✓ approved, ● current)

## Principles that apply to every step
- **Time is the budget.** Cheap previews before expensive renders. Say how long a render will take before
  starting anything over ~2 minutes.
- **One beat = one clip.** A note on beat 7 re-renders beat 7 only.
- **The builder doesn't verify itself.** After every render round, a fresh reviewer that didn't build the beats
  inspects frames before the user sees anything (see `build-edit`, step 4).
- **Notes don't start work by themselves.** Act on them only when the user says go.
- **Speak like an editor**: push-in, whip pan, match cut, J-cut, speed ramp, rack focus. Restate every note in
  editing terms before applying it ("more motion here" → "slow push-in on the preview, then a whip pan to the
  beat list"); see `${CLAUDE_SKILL_DIR}/reference/editing-terms.md`. If the user can't name a move, browse
  https://hyperframes.heygen.com/catalog together, or ask for a reference clip (📎 on a note).
- **Templates grow.** After a finished video, offer `edit-template`.

Data formats: `${CLAUDE_SKILL_DIR}/reference/data-formats.md`. HyperFrames usage:
`${CLAUDE_SKILL_DIR}/reference/hyperframes.md`.
