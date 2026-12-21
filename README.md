# video-edit-workflow

A Claude Code plugin that turns raw footage into an edited video through a **six-step, gated, beat-based
workflow with browser editors**, a human approval after every step, and a master skill that chains it all.

Reconstructed from *"Claude Code video editing"* by Chase AI (https://www.youtube.com/watch?v=EYzW3slyG24):
the transcript, plus frame analysis of the editors shown on screen. The video's author sells his own skill
and player; this is an independent re-creation of the **workflow and editors as shown**, not his code.

## The idea
Don't ask Claude for the finished video in one shot. The first edit is never final, and iterating after
graphics and sound exist costs hours. Decide things at the cheapest layer:

```
 01 setup ─► 02 ROUGH CUT ─────────┐
             (audio only, you trim) ├─► 04 EDIT ──────► 05 SOUND ────────► 06 RENDER ─► template
 03 STORYBOARD (stills per beat) ──┘   (1 clip/beat,    (curate once,      (probe hw
    runs in parallel with 02            checker agent,   then cues)         first)
                                        notes)
      ▲ every arrow is a human gate: you say "approved" (or press Approve)
```

## Install
```bash
claude --plugin-dir ./video-edit-workflow          # try it for one session
```
For permanent use, add it to a marketplace you own (`/plugin marketplace add <owner>/<repo>`) and install it from there.
Skills show up as `/video-edit-workflow:<skill>`.

**Also install the official HyperFrames skills** (authoring rules for the motion-graphics engine):
```bash
claude plugin marketplace add heygen-com/hyperframes && claude plugin install hyperframes@hyperframes
```

Toolchain (step 01 checks it and offers to install what's missing):

| Tool | Used for |
|------|----------|
| ffmpeg | cutting, joining beats, mixing cues, encoding |
| faster-whisper (`pip install faster-whisper`) | word-timed transcripts |
| HyperFrames (Node ≥ 22.19, `npx hyperframes`) | HTML → MP4 motion graphics, one composition per beat |
| Playwright | screenshots of generated graphics |
| Python 3 (stdlib) | the editor server and scripts |

## Usage: the flow
Open Claude Code in an empty folder and run:
```
/video-edit-workflow:video-edit
```
That's the **master skill**. It reads `.work/state.json`, tells you where you are
(`01 setup ✓ — 02 rough cut ● — 03 storyboard ● — 04 edit — 05 sound — 06 final`), runs the next step,
opens that step's editor, and stops. You review in the browser, then reply in chat:

- **"go"**: "I've left trims/notes, apply them." Claude reads the editor's files, changes only what you touched, and reopens.
- **"approved"** (or the Approve button): the gate flips and Claude chains straight into the next step.

The editors **can't wake Claude**; they only save files. That's deliberate and matches the video ("say *go* in chat").

| # | Skill (invoke alone or via the master) | Editor that opens | What you do there |
|---|----------------------------------------|-------------------|-------------------|
| 01 | `video-setup` | — | Drop footage in `raw/`, references in `references/`, give direction |
| 02 | `rough-cut` | **Cut review**: clips on a waveform, word strip | Drag edges to trim or pull back cuts · Q/W trim to playhead · S split · Del · ⌘Z · **Approve cut** |
| 03 | `storyboard` | **Storyboard**: numbered beats, stills, You say / On screen / Wording | Keep / Change / Drop + comment per beat · **Approve** |
| 04 | `build-edit` | **Beats player**: preview, beat list, beat strip, NOTES / CHECKS / ROUNDS / SOUND | N = note at this exact second · ↑↓ beat · ←→ frame · Approve is locked while notes are open |
| 05a | `sound-curation` | **Sound curation**: every sound with a waveform | Y / M / N per sound · V = hear it over your own voice |
| 05b | `sound-design` | **Beats player, sound mode**: cue lane + SOUND tab | Note on any cue · **Approve** |
| 06 | `final-render` | — | Confirm the render plan (encoder, size, ETA) |
| + | `edit-template` | — | "save template one", "upgrade", "make variants" |

The agent **`beat-checker`** is the "fresh subagent that didn't build it" from the video. It inspects
sampled frames of every rendered beat and writes `checks.json`, which the beats player shows.

Copy-paste prompts from the video: [templates/prompts.md](templates/prompts.md).

## Project layout (created by step 01)
```
claude-edit/
  raw/ references/ broll/ final/ sounds/ templates/
  hf/                      HyperFrames project: compositions/<beat-id>.html, assets/
  .work/                   state.json (gates), transcript, peaks, edl, storyboard(+feedback),
                           beats/<id>.mp4, preview.mp4, beats.json, notes, checks, rounds,
                           sounds-index, curation, cues, events.log
```
The full JSON contract is in [reference/data-formats.md](reference/data-formats.md).

## What's in the plugin
```
.claude-plugin/plugin.json
skills/
  video-edit/        master: chains all steps, human-in-the-loop
  video-setup/  rough-cut/  storyboard/  build-edit/
  sound-curation/  sound-design/  final-render/  edit-template/
agents/beat-checker.md
editor/
  server.py          stdlib HTTP server, 127.0.0.1 only, Range support, allow-listed JSON writes
  ui/index.html      step overview
  ui/rough-cut.html  Cut review
  ui/storyboard.html Storyboard
  ui/beats.html      Beats player (picture + sound modes)
  ui/sounds.html     Sound curation
scripts/
  scaffold.sh  state.py  check_audio.py  transcribe.py  propose_cut.py  find_retakes.py  peaks.py
  find_dead_air.py  clap_offset.py  render_cut.py  build_preview.py  index_sounds.py  apply_curation.py
  level_cues.py  mix_cues.py  open_editor.sh  sample_frames.sh  hardware_probe.sh
reference/
  data-formats.md  human-in-the-loop.md  hyperframes.md  editing-terms.md
templates/prompts.md
research/            transcript + key frames from the source video
```

## Tested
On a demo project built from 80 s of the source video, with 1.6 s pauses inserted to fake a raw take:
- `propose_cut.py` found all 5 inserted pauses (80.0 s → 73.2 s, 0.12 s breath kept at each cut).
  It uses the audio (silencedetect), because Whisper word timestamps stretch across pauses.
- Rough-cut editor: seek, split, delete, undo/redo, edge drag (clamped at the neighbor clip), playback that skips cut ranges, autosave to `edl.json`; "N edges moved, ±X s" counter, amber moved edges and pulled-back words, Claude's ▼ flags, "✓ Cut approved HH:MM" badge, Light theme.
- Storyboard: Keep/Change/Drop, a comment auto-sets Change, saved to `storyboard-feedback.json`.
- Beats player: click a beat row to play it; N opens the inline note bar (`b05 · 0:35.86 · frame 1076 [What should change?]`), Enter saves with frame, beat, picture hash, thumbnail and an uploaded attachment; narrow layout turns BEATS into a tab; note dots; older-picture flag;
  Approve locked while notes are open; checker flags on tiles.
- Curation → `apply_curation.py` → `mix_cues.py` (baked cues detected by a hash shared between Python and the
  browser; moving a cue flags the picture as stale; re-baking doesn't stack cues).
- Sound curation: ▶ at the levelled volume, V under the voice at 22 LU, click-a-waveform seek; the library is
  served from its own folder (audio files only, via `.work/library`).
- Scripts: `check_audio.py` (flags a video-only file and a silent one), `find_retakes.py` (keeps the last full
  take, ignores a later fragment), `index_sounds.py` loudness (short one-shots padded so they can be measured),
  `level_cues.py` (gains set 22 LU under the voice; flags a cue that uses an unapproved sound).
- Server: path traversal blocked, gate file not directly writable, Range requests for video seeking, uploads
  limited to media/doc types and 200 MB.
- `claude plugin validate`: passed.

**Not tested end to end:** a real HyperFrames render (the storyboard/edit steps follow the documented CLI:
`npx hyperframes render -c compositions/<id>.html -o …`; check `--help` on your install), and the earshot
library itself.

## Credits and notes
- Workflow and editor designs: Chase AI's video. Sound library recommended there: https://github.com/Leonxlnx/earshot.
- HyperFrames: https://hyperframes.heygen.com (catalog: /catalog, useful vocabulary for notes).
- The "recolor = separate Instagram trial reels" tactic in `edit-template` is the creator's claim about platform behavior.
- To publish to the plugin directory you'd still need a LICENSE and a 512 px icon (`claude plugin validate . --profile directory`).
