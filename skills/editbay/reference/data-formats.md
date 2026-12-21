# Data formats (the contract between the agent and the editors)

Everything lives in `<project>/.work/`. Paths inside JSON are **relative to the project root**.
Times are seconds (float). The agent writes the "agent →" files; the editors write the "editor →" files.
The editor server (`editor/server.py`) exposes each as `GET/POST /api/<name>`.

| File | Who writes | Read by |
|------|-----------|---------|
| `state.json` | `scripts/state.py`, editor Approve buttons | every skill (gates) |
| `transcript.json` | `scripts/transcribe.py` | rough-cut, storyboard |
| `peaks.json` | `scripts/peaks.py` | rough-cut editor (waveform) |
| `edl.json` | agent → (proposal), editor → (user trims) | rough-cut, storyboard, build-edit |
| `storyboard.json` | agent → | storyboard editor |
| `storyboard-feedback.json` | editor → | storyboard skill |
| `beats.json` | agent → (after each render round) | beats player |
| `notes.json` | editor → (user), agent → (status updates) | build-edit, sound-design |
| `checks.json` | beat-checker agent → | beats player |
| `rounds.json` | agent → | beats player |
| `sounds-index.json` | `scripts/index_sounds.py` | sound curation editor |
| `curation.json` | editor → | `scripts/apply_curation.py` |
| `cues.json` | agent → (placement), editor → (notes only) | beats player (sound mode), final-render |
| `events.log` | server (one JSON line per save/approve) | the agent, to see what changed |

## state.json
```json
{"rough_cut_approved": false, "storyboard_approved": false, "picture_approved": false,
 "sound_approved": false, "template": null, "approved_at": {"rough_cut_approved": "2026-12-20T21:00:00"}}
```

## transcript.json  (list of segments)
```json
[{"start": 0.0, "end": 2.1, "text": "The goal is simple.",
  "words": [{"w": "The", "start": 0.0, "end": 0.12}, {"w": "goal", "start": 0.12, "end": 0.4}]}]
```

## peaks.json
```json
{"source": "raw/take.mp4", "rate": 50, "duration": 612.4, "peaks": [0.01, 0.2, 0.83]}
```
`rate` = peaks per second of source; values 0..1.

## edl.json  (the rough cut)
```json
{"source": "raw/take.mp4", "version": 3,
 "clips": [{"id": "c1", "in": 0.42, "out": 12.9}, {"id": "c2", "in": 14.1, "out": 31.0}],
 "proposed": [{"in": 0.42, "out": 12.6}, {"in": 14.1, "out": 31.0}],
 "flags": [{"t": 22.4, "kind": "spelling", "note": "heard 'claude.ai slash downloads', check the URL"}],
 "removed": [{"in": 12.9, "out": 14.1, "reason": "dead air"}, {"in": 40.2, "out": 46.0, "reason": "retake"}]}
```
Clips are in source seconds, in play order, and must not overlap. `removed` is informational (why
The agent cut something), so the user can see it and pull it back. `proposed` is the agent's last proposal: the Cut
review page counts "N edges moved, ±X s" against it and colors moved edges and pulled-back words amber. The agent
rewrites `proposed` whenever it changes `clips` itself. `flags` (source seconds) show as ▼ markers. Optional
`hooks: [{"n": 1, "in": 2.1, "out": 9.8}, …]` lists alternate openings (source seconds); only hook 1 is in `clips`.

## storyboard.json
```json
{"title": "Storyboard v1: <video title>", "version": 1,
 "intro": "What changed in this version, what to review.",
 "beats": [{"id": "b01", "n": 1, "title": "Open: beginner to top 1%", "start": 0.0, "end": 7.1,
            "start_word": 0, "end_word": 21, "layout": "split",
            "stills": [".work/storyboard/b01-1.png", ".work/storyboard/b01-2.png"],
            "say": "In the next 10 minutes...", "on_screen": "macro crop on ...", "wording": "\"10 minutes.\", \"top 1%\""}]}
```
`start`/`end` are in **cut time** (after the rough cut). `start_word`/`end_word` index into the flat word
list of the transcript, so beats survive re-trims: recompute times from words after each rough-cut change.
`layout` is one of `full-face`, `split`, `full-graphic`, `screen`, `broll`, `text` (free text is allowed).

## storyboard-feedback.json
```json
{"general": "overall colors too dark",
 "beats": {"b10": {"decision": "change", "comment": "background too black, muddy"},
           "b11": {"decision": "change", "comment": "not full-screen face here"},
           "b12": {"decision": "drop", "comment": ""}}}
```
Beats without an entry count as `keep`.

## beats.json  (the edit, written after every render round)
```json
{"picture": "52245bd0", "video": ".work/preview.mp4", "duration": 588.2, "verified": false,
 "cues_hash": null,
 "beats": [{"id": "b01", "start": 0.0, "end": 7.1, "title": "OPEN", "text": "transcript...",
            "layout": "split", "clip": ".work/beats/beat-01.mp4"}]}
```
`picture` is a short hash of the rendered preview; it changes every round. `verified` becomes true once
beat-checker passes this picture. `cues_hash` is the hash of `cues.json` baked into this picture (null = voice only).

## notes.json
```json
{"notes": [{"id": "n1", "t": 3.6, "frame": 108, "beat": "b01", "text": "first 3.5 s feel weak, use a video of jarvis", "status": "open",
            "picture": "52245bd0", "round": "picture", "created": "2026-12-20T21:04:00",
            "thumb": "data:image/jpeg;base64,…", "attachments": [".work/attachments/20261220-210400-jarvis.mp4"]}]}
```
`beat` is null for a whole-video note (Shift+N). `attachments` are files the user pasted, dropped or picked
with 📎 (served by `POST /api/upload`, stored in `.work/attachments/`): open them before applying the note.
`status`: `open` (new), `applied` (The agent fixed it in a later picture), `dropped`. A note whose `picture`
differs from the current `beats.json.picture` is shown as "older picture". Approve is blocked while any
note is `open`.

## checks.json  (beat-checker output)
```json
{"picture": "52245bd0", "checks": [{"beat": "b07", "severity": "blocker", "issue": "caption overlaps face",
                                    "frame": ".work/checks/beat-07_03.jpg"}]}
```

## rounds.json
```json
{"rounds": [{"n": 1, "picture": "52245bd0", "at": "2026-12-20T21:10", "summary": "first build",
             "beats_changed": ["b01", "b02"]}]}
```

## sounds-index.json / curation.json
```json
{"sounds": [{"id": "whoosh-fast-1", "file": "library/whoosh/fast-1.wav", "name": "whoosh/fast #1",
             "category": "Moves: layout switches, things flying in", "duration": 0.3,
             "desc": "fast crisp whoosh", "peaks": [0.1, 0.8, 0.3], "lufs": -14.2, "level_db": -8.8}],
 "preview_ref_lufs": -23, "voice_sample": ".work/voice-sample.wav", "voice_lufs": -18.5, "under_lu": 22}
```
`lufs` = max momentary loudness of the file; `level_db` = gain that plays it at `preview_ref_lufs`, so quiet
sounds get a fair hearing. **V** plays it at `(voice_lufs − under_lu) − lufs` under the voice sample.
```json
{"decisions": {"whoosh-fast-1": "yes", "whoosh-sweep-1": "no"}}
```

## cues.json
```json
{"cues": [{"id": "q1", "t": 1.82, "sound": "es-knock-wood", "file": "sounds/es-knock-wood.wav",
           "lane": "main", "gain_db": -14, "desc": "the five sources slam into the pile on 'expert'"}]}
```
`t` is in preview (cut) time. `lane` = `main` (big moves) or `detail` (small UI clicks). `gain_db` is set by
`scripts/level_cues.py --under 22` (the voice's integrated LUFS minus 22, minus the sound's loudness), unless
hand-tuned.
