# editbay

A skill pack for coding agents that turns raw footage into an edited video through a **six-step, gated,
beat-based workflow with browser editors**: a human approval after every step, and a master skill (`editbay`)
that chains it all. It works in Claude Code, Codex, GitHub Copilot (CLI and VS Code), Antigravity, Gemini CLI and
any agent that reads [Agent Skills](https://agentskills.io) (`SKILL.md` folders).

Reconstructed from *"Claude Code video editing"* by Chase AI (https://www.youtube.com/watch?v=EYzW3slyG24):
the transcript, plus frame analysis of the editors shown on screen. The video's author sells his own skill
(`/claude-edit`) and player; this is an independent re-creation of the **workflow and editors as shown**, not his code.

## The idea
Don't ask an agent for the finished video in one shot. The first edit is never final, and iterating after
graphics and sound exist costs hours. Decide things at the cheapest layer:

```
 01 setup ─► 02 ROUGH CUT ─────────┐
             (audio only, you trim) ├─► 04 EDIT ──────► 05 SOUND ────────► 06 RENDER ─► template
 03 STORYBOARD (stills per beat) ──┘   (1 clip/beat,    (curate once,      (probe hw
    runs in parallel with 02            fresh checker,   then cues)         first)
                                        your notes)
      ▲ every arrow is a human gate: you say "approved" (or press Approve)
```

## Install

The repo is public, so installing needs no GitHub sign-in. Replace `ABHISHEK-G0YAL/editbay` if you fork it.

| Agent | Install | Invoke |
|---|---|---|
| **Claude Code** | `claude plugin marketplace add ABHISHEK-G0YAL/editbay`<br>`claude plugin install editbay@editbay` | `/editbay:editbay` (or `/editbay` if nothing else uses it) |
| **Codex** (CLI / app) | `codex plugin marketplace add ABHISHEK-G0YAL/editbay`<br>then install **Editbay** from `/plugins` (CLI) or the Plugins tab (app) | `$editbay` or ask "edit my video with editbay" |
| **GitHub Copilot CLI** | `copilot plugin marketplace add ABHISHEK-G0YAL/editbay`<br>`copilot plugin install editbay@editbay` | `/editbay` or ask |
| **Antigravity** | `agy plugin install https://github.com/ABHISHEK-G0YAL/editbay.git`<br>or from a local clone: `git clone https://github.com/ABHISHEK-G0YAL/editbay.git && agy plugin install ./editbay` | `/editbay:editbay` |
| **Gemini CLI** | `gemini skills install https://github.com/ABHISHEK-G0YAL/editbay.git --path skills` | ask "edit my video with editbay" |
| **VS Code Copilot / Cursor / others** | `npx skills add ABHISHEK-G0YAL/editbay` (pick your agent), or copy `skills/*` into `.github/skills/`, `.agents/skills/` or `~/.agents/skills/` | ask, or `/editbay` |

Try it without installing:
`claude --plugin-dir ./editbay` · `copilot --plugin-dir ./editbay` · `agy plugin install ./editbay` (local clone).

**Keep the skills together.** The step skills call the scripts and editors inside the `editbay` skill folder
(`../editbay/` next to them). Plugin installs keep that layout; if you copy skills by hand, copy all nine.

**Recommended:** the official HyperFrames skills (authoring rules for the motion-graphics engine). Claude Code:
`claude plugin marketplace add heygen-com/hyperframes && claude plugin install hyperframes@hyperframes`; other agents:
see https://github.com/heygen-com/hyperframes. The pack only needs the CLI (`npx hyperframes`).

### First run

The first time you start Claude Code after installing, editbay asks one question: set this computer up now?
Say yes and the agent runs `editbay-setup`: it checks every tool each step needs, offers to reuse environments
you already have, installs the rest after one yes/no (into `~/.editbay/`, no sudo), and runs a real self test.
Other agents do the same the first time you run the `editbay` skill. Any time later: `/editbay:editbay-setup`, or
`python3 skills/editbay/scripts/setup.py check`.

Toolchain (step 01 checks it and offers to install what's missing):

| Tool | Used for |
|------|----------|
| ffmpeg | cutting, joining beats, mixing cues, encoding |
| faster-whisper (`pip install faster-whisper`) | word-timed transcripts |
| HyperFrames (Node ≥ 22.19, `npx hyperframes`) | HTML → MP4 motion graphics, one composition per beat |
| Playwright | screenshots of generated graphics |
| Python 3 (stdlib) | the editor server and scripts |

## Usage: the flow
Open your agent in an empty folder and run the `editbay` skill (see the table above). It reads
`.work/state.json`, tells you where you are (`01 setup ✓ — 02 rough cut ● — 03 storyboard ● — 04 edit — 05 sound — 06 final`),
runs the next step, opens that step's editor, and stops. You review in the browser, then reply in chat:

- **"go"**: "I've left trims/notes, apply them." The agent reads the editor's files, changes only what you touched, and reopens.
- **"approved"** (or the Approve button): the gate flips and the agent chains straight into the next step.

The editors **can't wake the agent**; they only save files. That's deliberate and matches the video ("say *go* in chat").
Agents with a built-in browser pane (Claude Code desktop, Antigravity, the Codex app, VS Code) show the editor
beside the chat; otherwise it opens in your browser.

| # | Skill (invoke alone or via `editbay`) | Editor that opens | What you do there |
|---|----------------------------------------|-------------------|-------------------|
| 01 | `video-setup` | — | Drop footage in `raw/`, references in `references/`, give direction |
| 02 | `rough-cut` | **Cut review**: clips on a waveform, word strip | Drag edges to trim or pull back cuts · Q/W trim to playhead · S split · Del · ⌘Z/⇧⌘Z · **Approve cut** |
| 03 | `storyboard` | **Storyboard**: numbered beats, stills, You say / On screen / Wording | Keep / Change / Drop + comment per beat · **Approve** |
| 04 | `build-edit` | **Beats player**: preview, beat list, beat strip, NOTES / CHECKS / ROUNDS / SOUND | N = note on this exact frame (📎 attach a screenshot or clip) · ↑↓ beat · ←→ frame · Approve is locked while notes are open |
| 05a | `sound-curation` | **Sound curation**: every sound with a waveform | Y / M / N per sound · V = hear it under your own voice at mix level |
| 05b | `sound-design` | **Beats player, sound mode**: cue lane + SOUND tab | Note on any cue · **Approve** |
| 06 | `final-render` | — | Confirm the render plan (encoder, size, ETA) |
| + | `edit-template` | — | "save template one", "upgrade", "make variants" (recolors, alternate hooks) |

After every render round, a **fresh reviewer that didn't build the beats** checks sampled frames and writes
`checks.json` (the "fresh subagent" from the video). Claude Code uses the bundled `beat-checker` agent; other
agents start a subagent with [skills/editbay/reference/beat-checker.md](skills/editbay/reference/beat-checker.md).

Copy-paste prompts from the video: [skills/editbay/templates/prompts.md](skills/editbay/templates/prompts.md).

## Project layout (created by step 01)
```
video-project/
  raw/ references/ broll/ final/ sounds/ templates/
  hf/                      HyperFrames project: compositions/<beat-id>.html, assets/
  .work/                   state.json (gates), transcript, peaks, edl, storyboard(+feedback),
                           beats/<id>.mp4, preview.mp4, beats.json, notes, checks, rounds,
                           sounds-index, curation, cues, attachments/, events.log
```
The full JSON contract is in [skills/editbay/reference/data-formats.md](skills/editbay/reference/data-formats.md).

## What's in the repo
```
plugin.json                       Agent Plugins 1.0 manifest (Codex, Copilot CLI, Antigravity)
.claude-plugin/plugin.json        Claude Code manifest
.claude-plugin/marketplace.json   Claude Code marketplace (Copilot CLI reads it too)
.codex-plugin/plugin.json         Codex compatibility manifest
.agents/plugins/marketplace.json  Codex marketplace
agents/beat-checker.md            Claude Code subagent (wraps reference/beat-checker.md)
skills/
  editbay/            master skill + everything shared:
    SKILL.md
    scripts/          scaffold.sh state.py check_audio.py transcribe.py propose_cut.py find_retakes.py peaks.py
                      find_dead_air.py clap_offset.py render_cut.py build_preview.py index_sounds.py
                      apply_curation.py level_cues.py mix_cues.py open_editor.sh sample_frames.sh hardware_probe.sh
    editor/           server.py (stdlib, 127.0.0.1 only) + ui/ (cut review, storyboard, beats player, sound curation)
    reference/        data-formats  human-in-the-loop  hyperframes  editing-terms  beat-checker
    templates/        prompts.md
  video-setup/  rough-cut/  storyboard/  build-edit/
  sound-curation/  sound-design/  final-render/  edit-template/
```
Paths inside the skills are written as `${CLAUDE_SKILL_DIR}/../editbay/...`. Claude Code fills in
`${CLAUDE_SKILL_DIR}`; each skill tells other agents to use the folder that holds its `SKILL.md`.

## Tested
On a demo project built from 80 s of the source video, with 1.6 s pauses inserted to fake a raw take:
- `propose_cut.py` found all 5 inserted pauses (80.0 s → 73.2 s, 0.12 s breath kept at each cut).
  It uses the audio (silencedetect), because Whisper word timestamps stretch across pauses.
- Rough-cut editor: seek, split, delete, undo/redo, edge drag (clamped at the neighbor clip), playback that skips cut
  ranges, autosave to `edl.json`; "N edges moved, ±X s" counter, amber moved edges and pulled-back words, the
  agent's ▼ flags, "✓ Cut approved HH:MM" badge, Light theme.
- Storyboard: Keep/Change/Drop, a comment auto-sets Change, saved to `storyboard-feedback.json`.
- Beats player: click a beat row to play it; N opens the inline note bar (`b05 · 0:35.86 · frame 1076 [What should change?]`),
  Enter saves with frame, beat, picture hash, thumbnail and an uploaded attachment; narrow layout turns BEATS into a
  tab; note dots; older-picture flag; Approve locked while notes are open; checker flags on tiles.
- Curation → `apply_curation.py` → `mix_cues.py` (baked cues detected by a hash shared between Python and the
  browser; moving a cue flags the picture as stale; re-baking doesn't stack cues).
- Sound curation: ▶ at the levelled volume, V under the voice at 22 LU, click-a-waveform seek.
- Scripts: `check_audio.py`, `find_retakes.py` (keeps the last full take, skips recorded alternate hooks),
  `index_sounds.py` loudness, `level_cues.py` (22 LU under the voice; flags unapproved sounds).
- Server: path traversal blocked, gate file not directly writable, Range requests, uploads limited to media/doc types and 200 MB.
- Packaging: `claude plugin validate .` and `agy plugin validate . --strict` pass. Installed into throwaway configs:
  Claude Code from this GitHub repo (private at the time) (marketplace add + install: 9 skills) and Antigravity from a local
  clone (9 skills + the beat-checker agent). In both installed copies all 44 `${CLAUDE_SKILL_DIR}` paths resolve,
  and the scripts and editor server run from the installed folder.
  Not tried (CLIs not on the test machine): Codex, Copilot CLI, Gemini CLI, `npx skills`; their manifests follow
  the official docs (Dec 2026) and use the same `skills/` folders.

**Not tested end to end:** a real HyperFrames render (the storyboard/edit steps follow the documented CLI:
`npx hyperframes render -c compositions/<id>.html -o …`; check `--help` on your install), and the earshot library itself.

## Credits and notes
- Full list with licences: [NOTICE.md](NOTICE.md).
- Workflow and editor designs: Chase AI's video. Sound library recommended there: https://github.com/Leonxlnx/earshot.
- HyperFrames: https://hyperframes.heygen.com (catalog: /catalog, useful vocabulary for notes).
- The "recolor = separate Instagram trial reels" tactic in `edit-template` is the creator's claim about platform behavior.

## License

[MIT](LICENSE) © 2026 Abhishek Goyal. It covers everything in this repo, including the prompts, skills, scripts and
editors. Tools installed separately keep their own licences; see [NOTICE.md](NOTICE.md).
