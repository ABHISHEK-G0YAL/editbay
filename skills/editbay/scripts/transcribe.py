#!/usr/bin/env python3
"""Word-level transcript with faster-whisper.
Usage: transcribe.py <video> <out-dir> [model=small]
Writes <out-dir>/transcript.json (segments + words with start/end) and transcript.txt."""
import sys, json, subprocess, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _env  # noqa: E402,F401  (restart under the editbay Python env if one is set up)
from faster_whisper import WhisperModel
video, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
model = sys.argv[3] if len(sys.argv) > 3 else "small"
wav = pathlib.Path(tempfile.mkdtemp()) / "a.wav"
# Extract mono 16k audio first: avoids PyAV decode quirks and is faster.
subprocess.run(["ffmpeg","-v","error","-y","-i",video,"-vn","-ac","1","-ar","16000",str(wav)],check=True)
try:  # use the cached model first: avoids hanging on a Hugging Face network check
    m = WhisperModel(model, compute_type="int8", local_files_only=True)
except Exception:
    m = WhisperModel(model, compute_type="int8")
segs, _ = m.transcribe(str(wav), word_timestamps=True, vad_filter=True)
data, lines = [], []
for s in segs:
    data.append({"start": s.start, "end": s.end, "text": s.text.strip(),
                 "words": [{"w": w.word.strip(), "start": w.start, "end": w.end} for w in (s.words or [])]})
    lines.append(f"[{int(s.start//60)}:{int(s.start%60):02d}] {s.text.strip()}")
(out/"transcript.json").write_text(json.dumps(data, indent=1))
(out/"transcript.txt").write_text("\n".join(lines))
print(f"{len(data)} segments -> {out}")
