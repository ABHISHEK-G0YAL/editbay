#!/usr/bin/env bash
# Create the project folder layout. Usage: scaffold.sh [project-dir]
set -euo pipefail
ROOT="${1:-video-project}"
mkdir -p "$ROOT"/{raw,references,broll,final,sounds,templates,.work/beats,.work/storyboard,.work/rough-cut}
STATE="$ROOT/.work/state.json"
[ -f "$STATE" ] || cat > "$STATE" <<'JSON'
{
  "rough_cut_approved": false,
  "storyboard_approved": false,
  "picture_approved": false,
  "sound_approved": false,
  "template": null
}
JSON
echo "Scaffolded $ROOT"; ls -1 "$ROOT"
