---
name: build-edit
description: Step 04 of the video editing workflow. Builds the approved storyboard with HyperFrames, rendering every beat as its own clip, has a fresh reviewer (a subagent that didn't build them) verify the rendered frames, stitches a preview, and opens the beats player (beat timeline, notes at exact seconds, checks, rounds, Approve). Use after the rough cut and storyboard are approved, and on "go" to apply the user's notes.
argument-hint: "[project-dir]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 04 · The edit (every beat is its own clip)

## Preconditions (enforced)
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/state.py" <project> require rough_cut_approved storyboard_approved
```
If it prints BLOCKED, stop and send the user back to that step.

## Build round 1
1. **Footage per beat**: from `.work/rough-cut/cut.mp4`, cut each beat's segment by its cut-time `start`/`end`
   (`ffmpeg -ss <start> -to <end> -i cut.mp4 …` re-encoded, so the cuts are frame-accurate) into
   `hf/assets/<id>.mp4`.
2. **Compose**: extend each storyboard composition `hf/compositions/<id>.html` into the full beat: the footage
   clip, layout, graphics, captions/wording, and the motion described in `on_screen`. Same `data-width/height/fps`
   for every beat.
3. **Render each beat separately** (in parallel where the hardware allows; check `scripts/hardware_probe.sh`):
   ```bash
   npx hyperframes render -c compositions/<id>.html -o <project>/.work/beats/<id>.mp4 --quality draft
   ```
   Why: a note on beat 2 re-renders a 10–20 s clip instead of the whole video. The review copy can be draft
   quality; it must match the approved cut frame for frame ("17,645 frames, matching your cut exactly").
   **Start the delivery slices in the background** (`run_in_background`) as soon as round 1 is out:
   the same compositions at the final size, `--quality delivery`, into `.work/beats-final/<id>.mp4`. While the
   user reviews, the final is drawing. When they approve, the final only needs the changed slices plus the join.
   Each round, re-queue the delivery render for just the beats that changed.
4. **Independent verification**: a reviewer that did not build the beats checks them. Give it the project path,
   the beats rendered this round, and the absolute path of the `editbay` folder (`${CLAUDE_SKILL_DIR}/../editbay`).
   - Claude Code: launch the `beat-checker` agent from this pack.
   - Other agents with subagents (Codex, Copilot, Antigravity): start a fresh subagent and tell it to follow
     `${CLAUDE_SKILL_DIR}/../editbay/reference/beat-checker.md`.
   - No subagents: do it yourself as a separate pass, re-reading only that file and the frames, not your own code.
   The reviewer writes `.work/checks.json`. Fix every **blocker**, re-render those beats, and re-check them. Minor issues: fix them or list them for the user.
5. **Stitch + publish the round**:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/build_preview.py" <project> --summary "first build"
   ```
   Then set `"verified": true` in `.work/beats.json` once checks pass for this picture.
6. **Open the beats player**: `bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/open_editor.sh" <project> beats`.
   What the user sees, as in the video:
   - top bar: `<project> picture 52245bd0 UNVERIFIED|VERIFIED`, `Saved`, Light/Dark, `Can't approve: 1 open note`
     (or `6 notes on an older picture, not applied`), Approve. Approve stays disabled while any note is open.
   - wide layout: preview left, BEATS list in the middle (`b19 3:22.83 MODEL AND EFFORT | transcript…`; click a
     row to play that beat from its start; Native size shows the real pixels), tabs on the right:
     NOTES / CHECKS / ROUNDS / SOUND. In the narrow browser pane beside the chat, BEATS becomes a tab
     (`?skin=wide` or `?skin=narrow` forces either).
   - bottom: Play ‹ › `3:22.83 · frame 6085 · b19` Note, Whole video, Sound: voice only; the beat strip
     (shaded split / full-graphic, note dots above it, hover = `b19 · 3:22.83 · split · title`).
   - **leaving a note**: N (or the Note button) turns the bar into `b19 · 3:22.83 · frame 6085 [What should change?]
     Enter save · Esc close`. The note is saved on that exact frame with a thumbnail. 📎, paste or drop attaches
     a screenshot or reference clip (saved to `.work/attachments/`; the note shows "(attached)").
     Shift+N is a whole-video note. Each note's time is a "Jump to frame N" link; Drop removes it.
   - Keys: Space, ←/→ frame, ↑/↓ beat, N, Shift+N.
   Nothing changes until the user says so: "This page can't wake a session."

End your turn: *"Picture <hash> is up: N beats, verified by a fresh checker that didn't build it. Scrub the whole
timeline and press N wherever something's off. Leave notes on beats in the player and tell me **go** here when
you're done, or click **Approve** if it's right. The delivery slices are drawing in the background."*

## On "go" (a notes round)
1. Read `.work/notes.json`, take `status: open`, and group by `beat` (`null` = whole-video note). Open every
   `attachments` file (images with Read, clips with `sample_frames.sh`). An attachment is usually "use this
   instead" or "make it look like this".
2. **Restate each note in editing terms** before you touch anything, one line each, e.g. *b19 "hey lets add more
   motion here" → slow push-in on the preview, then a whip pan to the beat list.* Use
   `${CLAUDE_SKILL_DIR}/../editbay/reference/editing-terms.md` and the HyperFrames catalog
   (https://hyperframes.heygen.com/catalog; `npx hyperframes add <block>`) to name the move. Precise terms give
   better output than "more motion".
3. For each beat: change the composition and re-render **only that beat**. Whole-video notes (palette, font,
   pacing) may touch many beats; say how many before re-rendering them all.
4. Re-run `beat-checker` on the changed beats only, and re-queue their delivery slices in the background.
5. `build_preview.py <project> --summary "<what changed>" --changed b03,b07 --applied n1,n2`, set `verified`, and
   reopen the player. Say which notes were applied and which weren't, and why.

Most creative steering already happened in the storyboard, so expect few notes here. If a note is really a
storyboard-level change (a new beat or a new concept), say so and confirm before doing a big re-render.

## On approval → gate
`state.py <project> set picture_approved true` (if not already), then continue to sound (`sound-curation`
if `sounds/INDEX.json` doesn't exist yet, otherwise `sound-design`).
