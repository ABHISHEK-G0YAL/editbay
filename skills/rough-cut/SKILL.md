---
name: rough-cut
description: Step 02 of the video editing workflow. Builds an audio-first rough cut (removes dead air, filler words, retakes, checks lip sync) and opens the Cut review editor in the browser so the user can drag-trim, split, delete or pull back cuts and approve. Use to lock timing before any graphics exist, or when the user says "go" after trimming.
argument-hint: "[project-dir]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 02 · Rough cut (lock timing before graphics exist)

Timing changes made later break every motion graphic. Here they cost nothing. Only the voice matters at
this step: no graphics, no music.

## Build the first cut
1. Inputs: `raw/<take>`, `.work/transcript.json` (run `scripts/transcribe.py` if missing).
2. Machine proposal:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/propose_cut.py" <project> raw/<take>     # → .work/edl.json
   python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/peaks.py" <project>                      # → .work/peaks.json (waveform)
   python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/find_dead_air.py" <project>/raw/<take>   # cross-check silences against the audio
   ```
3. **Your editorial pass** (the script can't do this). Read `transcript.txt` and edit `edl.json`:
   - **retakes / false starts**: keep the *last clean take* of each line. List candidates with
     `python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/find_retakes.py" <project>`, check each against the transcript, then
     `--apply` (or edit by hand). Removed takes get a `removed` entry with `reason: "retake"`.
   - **check each cut against the audio, not just the transcript**: Whisper stretches words over pauses, so a
     transcript-only cut misses dead air and clips words. Edges should sit in silence (check `peaks.json`).
   - don't over-tighten: keep breath pauses after sentences. People who pause mid-sentence lose words to aggressive cuts.
   - **flags**: anything you're unsure of (an optional trim, a stumble you left in, a word Whisper may have
     misheard, e.g. "claude.ai slash downloads") goes into `edl.flags` as `{"t": <source sec>, "kind": "trim"|"spelling"|"sync", "note": "…"}`.
     They show as ▼ markers on the Cut review timeline, for the user's ear to decide.
   - whenever **you** change `clips`, set `edl.proposed` to the same list. The page diffs the user's work against
     it: "5 edges moved, −0.10 s", amber edges, and amber words the user pulled back from what you cut.
4. **Sync check** (separate camera + mic): `scripts/clap_offset.py` on both sources, align by the difference;
   otherwise compare waveforms. Report any offset yourself rather than waiting for the user to notice drift.
5. **Fresh reader** (optional, recommended on long takes): before opening the page, have a subagent that didn't
   cut it read the kept transcript end to end and report clipped words, doubled lines and suspected mishears.
   Add what it finds to `flags`. The video waits for this before opening the cut page.

## Open the editor
```bash
bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/open_editor.sh" <project> rough-cut     # prints the URL
```
Open the URL in the browser pane (or `open <url>`). What the user sees, as in the video:
- top bar: `9:51.6 · 38 clips · 7 edges moved, +3.30 s` (their changes against your proposal), Approve cut;
  after approval a `✓ Cut approved 13:53` badge.
- the video, then Undo / Redo / Split S / Delete Del, ▶ and `0:53.0 / 9:51.6`, − + Fit.
- the timeline: teal waveform clips labelled with their length (`22.4s`), white outline = selected, orange =
  hover, amber lines = edges they moved, ▼ = your flags, the words under the clips (amber = pulled back,
  bold = playing), and a scroll bar.
- they **listen across every join**: playback jumps the cuts like the final video will.
- Drag a clip's edge to trim, or drag it outward to pull back what was cut. Q/W trim the start/end to the
  playhead, S splits, click + Del removes, ⌘Z / ⇧⌘Z undo/redo, Ctrl+scroll zooms. Everything autosaves to
  `.work/edl.json`. Light/Dark switch in the top bar.

End your turn with: *"Rough cut is up: N clips, M:SS (from X:XX raw), sync checked. I kept the last clean take of
each line and flagged K spots (▼) for your ear. Listen for clipped words, pauses that are too tight, and lip sync.
Trim what's off, then say **go**, or **approved** / press Approve cut."*

## On "go"
Re-read `edl.json` (the user's trims are in it; `version` went up), diff `clips` against `proposed`, and respect
every user trim. Apply any extra direction they typed, resolve the flags they acted on, then set
`proposed = clips` (their work becomes the new baseline). Re-run `peaks.py` only if the source changed, refresh
the editor, and summarize what changed.

## On approval → gate
`python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/state.py" <project> set rough_cut_approved true` (if the button didn't already).
Then:
- render the cut once for the build step: `python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/render_cut.py" <project>` → `.work/rough-cut/cut.mp4`
- **re-time the storyboard**: storyboard beats are bound to word indices, so recompute each beat's
  `start`/`end` in cut time from the approved EDL (a word's cut time = its clip's offset + (word.start − clip.in);
  words that fell in removed ranges move to the nearest kept edge). "Only the voice moves" at this step: a 3 s
  trim in clip 2 shifts every beat after it, and because nothing is drawn yet, that costs nothing.
- If the storyboard is approved too, continue to `build-edit`.

## Several hooks recorded (A/B openings)
If `.work/brief.md` or `.work/plan.md` says the user recorded more than one hook ("this is hook one… hook two…"),
**find every hook take before cutting retakes**, because they look exactly like retakes. Record them in `edl.json`:
```json
"hooks": [{"n": 1, "in": 2.1, "out": 9.8}, {"n": 2, "in": 11.0, "out": 18.4}, {"n": 3, "in": 19.2, "out": 26.0}]
```
Keep only hook 1 in `clips` (that's the edit you build), and cut the spoken markers ("hook two") themselves.
`find_retakes.py` skips anything inside `hooks`. Hooks 2 and 3 become their own videos at the end
(`edit-template variants`), with the same body.
