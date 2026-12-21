# Editing terms: turning a note into a move

From the video (13:41): *"you can have it give you better outputs if you simply use … actual video editing terms."*
Its example is the same note, written two ways:

| typed in the player (b19 · 3:22.83) | in editing terms |
|---|---|
| hey lets add more motion here | slow push-in on the preview, then a whip pan to the beat list |

On every notes round, the agent restates each note this way (one line each) before changing anything. The user can
correct the translation before the re-render, which is cheaper than correcting the render.

## The words an editor uses (the six on screen, plus common ones)

| term | what it is | typical note it answers |
|---|---|---|
| **push-in** | slow zoom toward the subject (scale 1.0 → 1.08 over the beat) | "more motion", "feels static" |
| **whip pan** | very fast pan with motion blur that carries into the next shot | "snappier transition", "connect these two" |
| **match cut** | cut between two shots that share a shape, position or motion | "make the switch feel smooth" |
| **J-cut** | next shot's *audio* starts before its picture | "the cut feels abrupt" |
| **L-cut** | current shot's audio continues over the next picture | "let that line breathe" |
| **speed ramp** | speed changes within a shot (fast → slow on the key moment) | "make that moment hit" |
| **rack focus** | focus shifts from one plane to another (blur → sharp) | "draw the eye to X" |
| punch-in | hard cut to a tighter crop of the same shot | "emphasize this line" |
| pull-back / reveal | zoom or move out to show context | "show where we are" |
| lower third | name or label bar in the lower third of the frame | "who is this / what is this" |
| kinetic type | words animating in sync with speech | "captions are boring" |
| hold | keep a frame still for a beat | "too fast to read" |
| camera shake | small procedural shake on impact | "needs impact" |
| cutaway / B-roll | cut to supporting footage while the voice continues | "show, don't tell" |

## Where to find more moves
- The HyperFrames catalog: https://hyperframes.heygen.com/catalog. Categories include 3D, Carousels, Text & captions,
  Code, Transitions, Data & charts, Scenes & demos, Cursors (Agent Cursor, Drag and Drop Cursor, Marquee Select…),
  Motion & effects, Camera (Camcorder HUD, Camera Scan Gate, **Camera Shake**, Drift Hold, Focus Rack, Pan Stations,
  Pull Back Reveal, **Push In**, Scroll Camera Story, UI Focus Zoom, Camera Punch-In), Surfaces and Texture.
  Each block page has an install line (`npx hyperframes add camera-shake`, which writes
  `compositions/components/camera-shake.html`), a live preview, tunable variables and "Copy agent request".
- The user can paste a catalog link into a note, or attach a reference clip (📎 in the beats player).
- References still beat words. When a note says "like the intro of reference X", open `references/` and look.
