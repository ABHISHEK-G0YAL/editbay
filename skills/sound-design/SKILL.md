---
name: sound-design
description: Step 05b of the video editing workflow. Places sound effects from the curated sounds/ palette onto the approved picture as timed cues (main and detail lanes), previews them in the beats player in sound mode, applies notes, then bakes the mix. Use after the picture is approved and sounds are curated.
argument-hint: "[project-dir]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 05b · Sound design

## Preconditions
`state.py <project> require picture_approved` and `sounds/INDEX.json` exists (otherwise run `sound-curation`).

## Place cues
His sound rule, from the video:
- **cues 18–26 LU under his voice**
- **at most 8 every 30 s**
- **only sounds a human has listened to** (said Yes to in the curation player)

Use **only** sounds listed in `sounds/INDEX.json`. Never synthesize new ones. Walk the beats
(`.work/beats.json`) and the storyboard's `on_screen` text, and place cues where something *happens*:
- `main` lane: layout switches, things flying in or slamming, big reveals (whoosh, knock, hit).
- `detail` lane: UI clicks, typing, small pops.
- Silence is a choice too. Every cue gets a `desc` saying *why* it's there ("the five sources slam into the
  pile on 'expert'").

Write `.work/cues.json` (format in `${CLAUDE_SKILL_DIR}/../editbay/reference/data-formats.md`) without `gain_db`, then let
the leveller set the gains and enforce the rule:
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/level_cues.py" <project> --under 22    # 18 = louder, 26 = quieter; detail cues: add ~4 LU by hand
```
It measures the voice (integrated LUFS) and each sound, writes `gain_db` so every cue sits that far under the
voice, and exits 1 if any 30 s window holds more than 8 cues or a cue uses a sound nobody said Yes to. Fix those
first. A cue that already has `gain_db` is kept (hand-tuned); `--force` re-levels everything.

## Review
```bash
bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/open_editor.sh" <project> sound-review
```
The beats player opens in sound mode: a cue lane under the beat strip and a SOUND tab listing every cue (time,
sound, lane, why) with a Note button. Until the mix is baked, cues play live in the browser, marked
"Cues changed since this picture was rendered". Notes are saved with round `sound`.

End your turn: *"N cues placed. Listen through with sound on. Press N, or Note on a cue, for anything that's wrong,
then say **go** or **approved**."*

## On "go"
Apply the open sound-round notes to `cues.json` (move, swap, cut, or change the level: "too loud" = lower
`gain_db` by 3–4 dB), mark them applied, re-run `level_cues.py` for any new cues, then bake for an honest listen:
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/mix_cues.py" <project>        # updates preview + cues_hash; --duck to sidechain under voice
```
Reopen the player.

## On approval → gate
Bake the final mix (`mix_cues.py`) if cues changed since the last bake, then
`state.py <project> set sound_approved true` and continue to `final-render`.
