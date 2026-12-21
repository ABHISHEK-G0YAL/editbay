#!/usr/bin/env bash
# Start the review server for a project (if not already running) and print the editor URL.
# Usage: open_editor.sh <project> [page: index|rough-cut|storyboard|beats|sound-review|sounds] [port=4870]
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PROJ="$(cd "$1" && pwd)"; PAGE="${2:-index}"; PORT="${3:-4870}"
mkdir -p "$PROJ/.work"
running="$(curl -s "http://127.0.0.1:$PORT/api/project" 2>/dev/null || true)"
if [[ "$running" != *"\"root\": \"$PROJ\""* ]]; then
  if [ -n "$running" ]; then echo "port $PORT serves another project; pass a different port" >&2; exit 1; fi
  nohup python3 "$HERE/editor/server.py" "$PROJ" --port "$PORT" > "$PROJ/.work/editor.log" 2>&1 &
  echo $! > "$PROJ/.work/editor.pid"
  for _ in $(seq 1 30); do curl -s "http://127.0.0.1:$PORT/api/project" >/dev/null 2>&1 && break; sleep 0.2; done
fi
case "$PAGE" in
  index) P="/";; sound-review) P="/ui/beats.html?mode=sound";; *) P="/ui/$PAGE.html";;
esac
echo "http://127.0.0.1:$PORT$P"
