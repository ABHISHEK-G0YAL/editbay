#!/usr/bin/env bash
# Sample N evenly spaced frames from a clip for review. Usage: sample_frames.sh <clip> <n> <outdir>
set -euo pipefail
clip="$1"; n="$2"; out="$3"; mkdir -p "$out"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")
for i in $(seq 1 "$n"); do
  t=$(python3 -c "print($dur*$i/($n+1))")
  ffmpeg -v error -y -ss "$t" -i "$clip" -frames:v 1 -vf scale=960:-2 "$out/$(basename "${clip%.*}")_$(printf %02d "$i").jpg"
done; echo "wrote $n frames to $out"
