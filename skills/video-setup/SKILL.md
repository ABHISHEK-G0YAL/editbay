---
name: video-setup
description: Step 01 of the video editing workflow. Scaffolds the project folder (raw, references, broll, final, sounds, templates), checks and installs the toolchain (ffmpeg, faster-whisper, HyperFrames, Playwright), gathers raw footage, references and creative direction, and transcribes with word timings. Use when starting a new video edit or when the user hands over raw footage.
argument-hint: "[project-dir]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 01 · Setup

## 1. Folder structure
```bash
bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/scaffold.sh" <project-dir>        # the folder the user named; default video-project
```
```
video-project/
  raw/          raw uncut footage (one or more takes)
  references/   videos you want to look/sound like (YouTube links in chat are fine too)
  broll/        optional b-roll
  final/        finished deliverables
  sounds/       curated sound effects (filled by sound-curation)
  templates/    saved edit styles (edit-template)
  .work/        internal: state.json gates, transcript, edl, storyboard, beats, notes…
```

## 2. Toolchain check (install only with the user's OK)
```bash
ffmpeg -version | head -1; python3 -c "import faster_whisper" && echo faster-whisper ok
node --version   # HyperFrames needs Node >= 22.19
npx --yes hyperframes --version; npx --yes playwright --version
```
Missing pieces: `brew install ffmpeg`; `pip install faster-whisper` (use a venv; if PyAV errors with
`metadata_errors`, run `pip install "av<17"`); `npx playwright install chromium`; and the official HyperFrames
skills, if the user wants them: Claude Code `claude plugin marketplace add heygen-com/hyperframes && claude plugin install hyperframes@hyperframes`;
other agents: follow the HyperFrames README (https://github.com/heygen-com/hyperframes). The CLI itself (`npx hyperframes`) is all this pack needs.

## 3. Gather the brief (ask only for what's missing, in one message)
- Raw footage → `raw/`. Several takes or a separate mic track? Ask whether there's a **clap** at the start.
- References → `references/` (or links), **or** a template from `templates/` ("use template one").
- Creative direction in a few sentences: vibe, palette, fonts, pace, "look exactly like reference X".
- Format: 9:16 short or 16:9 long-form, target length, platform.
- A/B plan: did they record several hooks ("hook one / two / three")? Write it into `.work/plan.md`.

Write the brief to `.work/brief.md` (direction, references, format, template, hooks).

## 4. Check the audio is actually there, then transcribe with word timings
The kickoff prompt in the video starts with "First check the audio is actually there." A muted mic, or audio
recorded to a separate file, wastes the whole rough cut.
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/check_audio.py" <project>/raw/*        # exit 1 = no audio or near-silent: stop and ask
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/transcribe.py" <project>/raw/<take> <project>/.work   # → transcript.json/.txt
```
Several takes: transcribe each, and pick or join them in the rough cut.

## 5. Hand off: start 02 and 03 together
In the **same turn**, run `rough-cut` (fast, gets the user working) and then `storyboard`. Tell the user:
"Rough cut is open in the browser. Trim it while I storyboard. Nothing gets rendered until you approve both."
Copy-paste versions of the user prompts are in `${CLAUDE_SKILL_DIR}/../editbay/templates/prompts.md`.
