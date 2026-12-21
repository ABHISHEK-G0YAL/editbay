#!/usr/bin/env bash
# What can this machine render with? Feed the output to the agent before choosing a render path.
echo "== OS/CPU"; uname -sm
if [ "$(uname)" = Darwin ]; then sysctl -n machdep.cpu.brand_string; sysctl -n hw.ncpu | sed 's/^/cores: /'
  system_profiler SPDisplaysDataType 2>/dev/null | grep -E "Chipset|Model|Cores" | head -3
else nproc | sed 's/^/cores: /'; command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; fi
echo "== ffmpeg hardware encoders"; ffmpeg -hide_banner -encoders 2>/dev/null | grep -E "videotoolbox|nvenc|qsv|vaapi|amf" || echo "none (CPU x264/x265 only)"
