#!/usr/bin/env python3
"""editbay machine setup: check what is installed, install what is missing (standard library only).

  setup.py check [--json]        what each part of editbay needs, what is there, what is missing
  setup.py install <part>...     install parts: core transcribe hyperframes playwright hyperframes-skills
                                 (or: all-missing, which skips the optional ones)
  setup.py reuse <path>          use an existing Python env that already has faster-whisper
  setup.py selftest              transcribe a generated test clip and run `hyperframes doctor`
  setup.py done | decline        record that setup finished, or that the user said not now
  setup.py hook                  (Claude Code SessionStart hook) remind the agent once until setup is answered

Everything goes under ~/.editbay (or $EDITBAY_HOME): venv/, config.json, setup.json.
Nothing here uses sudo. Homebrew is only used, with the user's yes, for ffmpeg or node.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PACK = SCRIPTS.parent
HOME = Path(os.environ.get("EDITBAY_HOME", Path.home() / ".editbay")).expanduser()
CONFIG, MARKER, VENV = HOME / "config.json", HOME / "setup.json", HOME / "venv"
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WHISPER_MODEL = "small"


def read(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def env_python() -> str | None:
    python = read(CONFIG, {}).get("python")
    if python and Path(python).exists():
        return python
    candidate = VENV / "bin" / "python"
    return str(candidate) if candidate.exists() else None


def imports(python: str | None, module: str) -> bool:
    if not python:
        return False
    try:
        return subprocess.run([python, "-c", f"import {module}"], capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def node_version() -> tuple[int, ...] | None:
    node = shutil.which("node")
    if not node:
        return None
    try:
        return tuple(int(x) for x in subprocess.run([node, "--version"], capture_output=True, text=True,
                                                     timeout=20).stdout.strip().lstrip("v").split("."))
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def quiet(command: list[str], timeout: int = 120) -> bool:
    try:
        return subprocess.run(command, capture_output=True, timeout=timeout).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def whisper_cached() -> bool:
    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    return (hub / f"models--Systran--faster-whisper-{WHISPER_MODEL}").is_dir()


def playwright_browser() -> bool:
    caches = [Path.home() / "Library" / "Caches" / "ms-playwright", Path.home() / ".cache" / "ms-playwright"]
    return os.access(MAC_CHROME, os.X_OK) or any(any(c.glob("chromium-*")) for c in caches if c.is_dir())


def hyperframes_skills() -> bool | None:
    claude = shutil.which("claude")
    if not claude:
        return None
    try:
        out = subprocess.run([claude, "plugin", "list"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return "hyperframes@" in out


def reuse_candidates() -> list[str]:
    roots = [Path.cwd(), *(Path.home() / d for d in ("workspace", "Workspace", "code", "projects", "src", "dev"))]
    found, seen = [], set()
    for root in roots:
        if not root.is_dir():
            continue
        for project in [root, *sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("."))][:200]:
            for venv in (project / ".venv", project / "venv"):
                python = venv / "bin" / "python"
                if not python.exists():
                    continue
                key = (venv.stat().st_dev, venv.stat().st_ino)
                if key not in seen:
                    seen.add(key)
                    if imports(str(python), "faster_whisper"):
                        found.append(str(python))
    return found


def check() -> dict:
    python = env_python()
    node = node_version()
    skills = hyperframes_skills()
    parts = {
        "core": {"what": "cutting, joining, mixing and encoding",
                 "needs": {"python 3.10+": sys.version_info >= (3, 10),
                           "ffmpeg + ffprobe": bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))},
                 "install": "ffmpeg from Homebrew"},
        "transcribe": {"what": "word-timed transcripts (faster-whisper)",
                       "needs": {"python: faster_whisper": imports(python, "faster_whisper"),
                                 f"whisper '{WHISPER_MODEL}' model downloaded": whisper_cached()},
                       "install": "a private Python env in ~/.editbay/venv with faster-whisper (~250 MB) and the "
                                  f"Whisper '{WHISPER_MODEL}' model (~480 MB, one time)"},
        "hyperframes": {"what": "HTML motion graphics rendered to MP4, one composition per beat",
                        "needs": {"node 22.19+": bool(node and node[:2] >= (22, 19)),
                                  "hyperframes CLI cached for npx": quiet(["npx", "--no-install", "hyperframes", "--version"])
                                  if shutil.which("npx") else False},
                        "install": "the HyperFrames CLI into the npx cache" + ("; node from Homebrew" if not node or node[:2] < (22, 19) else "")},
        "playwright": {"what": "optional: screenshots of a composition at a beat (storyboard alternative)",
                       "needs": {"Chrome or Playwright Chromium": playwright_browser()},
                       "install": "Playwright's Chromium (~150 MB)", "optional": True},
        "hyperframes-skills": {"what": "optional: the official HyperFrames authoring skills for Claude Code",
                               "needs": {"hyperframes plugin installed": bool(skills)},
                               "install": "the heygen-com/hyperframes plugin (third-party) into Claude Code",
                               "optional": True},
    }
    if skills is None:
        parts.pop("hyperframes-skills")
    for part in parts.values():
        part["ready"] = all(part["needs"].values())
        part.setdefault("optional", False)
    missing = [k for k, v in parts.items() if not v["ready"]]
    return {"home": str(HOME), "python": python, "parts": parts, "missing": missing,
            "required_missing": [k for k in missing if not parts[k]["optional"]],
            "setup": read(MARKER, {}),
            "reuse": reuse_candidates() if "transcribe" in missing and not parts["transcribe"]["needs"]["python: faster_whisper"] else []}


def show(report: dict) -> None:
    print(f"editbay setup ({report['home']})")
    print(f"  python env: {report['python'] or '-'}")
    for name, part in report["parts"].items():
        state = "ready" if part["ready"] else ("missing (optional)" if part["optional"] else "missing")
        print(f"\n  [{state}] {name}: {part['what']}")
        for need, ok in part["needs"].items():
            print(f"      {'ok' if ok else '--'}  {need}")
        if not part["ready"]:
            print(f"      to install: {part['install']}")
    if report["reuse"]:
        print("\n  Python envs on this computer that already have faster-whisper:")
        for python in report["reuse"]:
            print(f"      {python}   -> setup.py reuse {python}")
    print("\n  missing: " + (", ".join(report["missing"]) or "nothing"))


def run(command: list[str], **kwargs) -> None:
    print("$ " + " ".join(command), flush=True)
    subprocess.run(command, check=True, **kwargs)


def ensure_venv() -> str:
    python = env_python()
    if python:
        return python
    run([sys.executable, "-m", "venv", str(VENV)])
    run([str(VENV / "bin" / "python"), "-m", "pip", "install", "--quiet", "--upgrade", "pip"])
    return str(VENV / "bin" / "python")


def brew(formula: str) -> None:
    if not shutil.which("brew"):
        raise SystemExit(f"{formula} is missing and Homebrew is not installed: install {formula} yourself, then run check again.")
    run(["brew", "install", formula])


def install(parts: list[str]) -> None:
    if parts == ["all-missing"]:
        parts = check()["required_missing"]
    for part in parts:
        print(f"\n== {part}", flush=True)
        if part == "core":
            if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
                brew("ffmpeg")
        elif part == "transcribe":
            python = ensure_venv()
            # PyAV 17 removed av.open(metadata_errors=…), which faster-whisper still passes when decoding.
            run([python, "-m", "pip", "install", "--quiet", "faster-whisper", "av<17"])
            print(f"downloading the Whisper '{WHISPER_MODEL}' model (about 480 MB, one time)…", flush=True)
            run([python, "-c", f"from faster_whisper import WhisperModel; WhisperModel('{WHISPER_MODEL}', compute_type='int8')"])
        elif part == "hyperframes":
            node = node_version()
            if not node or node[:2] < (22, 19):
                brew("node")
            run(["npx", "--yes", "hyperframes", "--version"])
        elif part == "playwright":
            run(["npx", "--yes", "playwright", "install", "chromium"])
        elif part == "hyperframes-skills":
            run(["claude", "plugin", "marketplace", "add", "heygen-com/hyperframes"])
            run(["claude", "plugin", "install", "hyperframes@hyperframes"])
        else:
            raise SystemExit(f"unknown part {part!r}: core, transcribe, hyperframes, playwright, hyperframes-skills or all-missing")
    print("\nInstalled. Run `setup.py check` to confirm, then `setup.py selftest`.")


def reuse(paths: list[str]) -> None:
    config = read(CONFIG, {})
    for raw in paths:
        path = Path(raw).expanduser()
        python = path / "bin" / "python" if path.is_dir() else path
        if not imports(str(python), "faster_whisper"):
            raise SystemExit(f"{python} cannot import faster_whisper")
        config["python"] = str(python)
        write(CONFIG, config)
        print(f"editbay will use {python}")


def selftest() -> None:
    failures = 0
    with tempfile.TemporaryDirectory(prefix="editbay-selftest-") as tmp:
        clip, out = Path(tmp) / "say.mp4", Path(tmp) / "out"
        made = False
        if shutil.which("say") and shutil.which("ffmpeg"):
            aiff = Path(tmp) / "say.aiff"
            made = quiet(["say", "-o", str(aiff), "Testing the editbay transcription setup."]) and quiet([
                "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=320x240:d=3", "-i", str(aiff),
                "-shortest", "-c:v", "libx264", "-c:a", "aac", str(clip)])
        if made:
            result = subprocess.run([sys.executable, str(SCRIPTS / "transcribe.py"), str(clip), str(out)],
                                    capture_output=True, text=True, timeout=600)
            text = (out / "transcript.txt").read_text() if (out / "transcript.txt").exists() else ""
            if result.returncode == 0 and "transcription" in text.lower():
                print(f"  ok  transcribed a test clip: {text.strip()}")
            else:
                failures += 1
                print(f"  --  transcription failed: {(result.stderr or text).strip()[-600:]}")
        else:
            print("  --  transcription test skipped (needs macOS `say` and ffmpeg to make a test clip)")
        if shutil.which("npx"):
            doctor = subprocess.run(["npx", "--no-install", "hyperframes", "doctor"], capture_output=True, text=True, timeout=300)
            print("  " + ("ok" if doctor.returncode == 0 else "--") + "  hyperframes doctor")
            print("\n".join("      " + line for line in (doctor.stdout + doctor.stderr).strip().splitlines()[-15:]))
            failures += doctor.returncode != 0
    raise SystemExit(1 if failures else 0)


def mark(status: str) -> None:
    report = check()
    write(MARKER, {"status": status, "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "ready": {k: v["ready"] for k, v in report["parts"].items()}})
    print(f"editbay setup recorded as {status} in {MARKER}")


def hook() -> None:
    if MARKER.exists():
        return
    setup = f'python3 "{SCRIPTS / "setup.py"}"'
    context = (
        "The editbay plugin (gated video editing of raw footage) is installed but has not been set up on this "
        "computer yet. In your first reply of this session, alongside whatever the user asked, ask them one yes/no "
        "question (use AskUserQuestion if you have it): \"editbay is installed but not set up. Check this computer "
        "and install what it needs now?\" If yes: follow the editbay-setup skill (/editbay:editbay-setup). "
        f"If no: run `{setup} decline` so you do not ask again, and tell them /editbay:editbay-setup sets it up later. "
        "Ask only once. If another plugin asks the same kind of question this session, ask both in one AskUserQuestion call.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    command, rest = args[0], args[1:]
    if command == "check":
        report = check()
        print(json.dumps(report, indent=1)) if "--json" in rest else show(report)
    elif command == "install":
        install(rest or ["all-missing"])
    elif command == "reuse":
        reuse(rest)
    elif command == "selftest":
        selftest()
    elif command in ("done", "decline"):
        mark("done" if command == "done" else "declined")
    elif command == "hook":
        hook()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
