---
name: final-render
description: Step 06 of the video editing workflow. Probes the hardware (Apple Silicon VideoToolbox, NVIDIA NVENC, CPU), researches and states the fastest sensible render path for the target (4K30 / 1080p / vertical), renders only the beats that need it at final settings, mixes the approved cues, verifies the output, and writes it into final/. Use when picture and sound are approved.
argument-hint: "[project-dir] [4k30|1080p|1080x1920]"
---

> **Paths.** `${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md (Claude Code fills it in; in other
> agents, use that folder's absolute path). Shared scripts, editors and references live in the sibling
> `editbay` skill: `${CLAUDE_SKILL_DIR}/../editbay/`.

# 06 · Final render

## Preconditions
```bash
python3 "${CLAUDE_SKILL_DIR}/../editbay/scripts/state.py" <project> require rough_cut_approved storyboard_approved picture_approved sound_approved
```

## Plan before you render
1. Target: the skill's argument, or ask (4K30, 1080p30, 1080×1920 for shorts).
2. **Probe the hardware**: `bash "${CLAUDE_SKILL_DIR}/../editbay/scripts/hardware_probe.sh`." A laptop and a desktop with an
   NVIDIA GPU need different plans. Without this step the agent may render everything on the CPU for hours.
3. Research the best path for *this* machine (HyperFrames `--gpu`, worker count; ffmpeg `h264_videotoolbox` /
   `hevc_videotoolbox` on Apple Silicon, `h264_nvenc`/`hevc_nvenc` on NVIDIA, otherwise x264 `-preset medium`).
   Then tell the user in 3 lines: encoder, resolution/fps, estimated time. Proceed unless they object.

## Render
1. **Reuse the delivery slices** that `build-edit` drew in the background (`.work/beats-final/<id>.mp4`): only
   beats whose slice is missing or older than their composition need rendering ("the final is only the changed
   slices plus the join"). Check `rounds.json` for the beats changed since each slice was queued. Otherwise re-render each beat at the target
   (same command as build-edit, with the target size in the compositions' `data-width/height`, and `--gpu` if
   available), in parallel batches.
2. Stitch: `build_preview.py <project> --summary "final render"`, then mix the approved cues into the output:
   `mix_cues.py <project> .work/preview.mp4 final/<name>.mp4` (re-encode video with the chosen hardware encoder if
   the beats aren't already at the delivery codec/bitrate).
3. If it's running far slower than estimated, stop and re-plan; don't wait it out.

## Verify + deliver
- `ffprobe` the output: duration ≈ beats total, audio present, resolution/fps correct.
- `scripts/sample_frames.sh final/<name>.mp4 8 .work/final-check` and look for black or frozen frames.
- Report the path, size and duration. Then offer: **save as a template** (`edit-template`), and any planned
  variants (alternate hooks, recolors).
