# HyperFrames cheat sheet (for the storyboard and edit steps)

Source: https://hyperframes.heygen.com docs (llms.txt, CLI, rendering, compositions, catalog). Re-check
`npx hyperframes render --help` on the user's install; flags below were documented at time of writing.

**What:** HeyGen's open-source (Apache-2.0) HTML → video framework. You author scenes as HTML/CSS/JS
(GSAP for motion) and it renders them deterministically to MP4 with headless Chrome + FFmpeg.

**Install:** Node.js ≥ 22.19 and FFmpeg. `npx hyperframes init <dir>` scaffolds a project
(`index.html`, `compositions/`, `assets/`). Global: `npm i -g hyperframes`.
Official agent skills: `claude plugin marketplace add heygen-com/hyperframes` then
`claude plugin install hyperframes@hyperframes` (skills: `hyperframes`, `hyperframes-cli`, `media-use`).
**Install that plugin too**: it carries the authoring rules; this plugin carries the workflow.

**Authoring rules (short):**
- Root element: `data-composition-id`, `data-width`, `data-height`, optional `data-fps` (default 30).
- Timed elements: `class="clip"` + `data-start`, `data-duration`, `data-track-index`.
- Motion: a *paused* GSAP timeline registered as `window.__timelines["<id>"]`. Never play/pause/seek media
  or toggle visibility by time in scripts; the renderer drives time.
- Sub-scenes: `<div data-composition-src="compositions/intro.html" data-start=… data-duration=… data-track-index=…>`;
  the sub-file wraps its content in `<template>`.

**Commands:**
| Need | Command |
|------|---------|
| Live preview | `npx hyperframes preview [dir] --port 3002` |
| Lint / sanity | `npx hyperframes lint`, `npx hyperframes check` |
| Render one beat | `npx hyperframes render -c compositions/b07.html -o ../.work/beats/b07.mp4 --quality delivery` |
| Quick draft | `... --quality draft` |
| Stills for storyboard | `... -c compositions/b07.html --format png-sequence --fps 2 --quality draft -o ../.work/storyboard/b07` then keep 1–2 frames, or screenshot the preview with Playwright |
| GPU | `--gpu` (check hardware first) |
| Catalog | `npx hyperframes catalog --query "zoom" --json`, `npx hyperframes add cinematic-zoom` |

There is no duration/size override flag: size comes from `data-width/height`, duration from the timeline.

**Catalog categories** (vocabulary for notes): 3D, Carousels, Text & captions, Code, Transitions (shader,
CSS), Data & charts, Cursors, Motion & effects, Surfaces, Blocks, Scenes & demos, Camera, Lower thirds.
Browse https://hyperframes.heygen.com/catalog with the user when they can't name the move they want.

**Beat = composition.** Keep one composition per beat (`compositions/<beat-id>.html`) that embeds the cut
footage segment for that beat as a video clip + graphics on top. Render each to `.work/beats/<beat-id>.mp4`
with *identical* width/height/fps/codec so `build_preview.py` can join them losslessly.
