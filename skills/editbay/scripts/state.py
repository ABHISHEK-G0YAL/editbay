#!/usr/bin/env python3
"""Approval gates. Usage: state.py <project> get|set <key> [true|false|value]
   state.py <project> require key1 key2 ...   (exit 1 if any gate is not true)"""
import json, sys, pathlib
p = pathlib.Path(sys.argv[1]) / ".work" / "state.json"
s = json.loads(p.read_text())
cmd = sys.argv[2]
if cmd == "get":
    print(s.get(sys.argv[3]))
elif cmd == "set":
    v = sys.argv[4]
    s[sys.argv[3]] = {"true": True, "false": False}.get(v.lower(), v)
    p.write_text(json.dumps(s, indent=2)); print("ok", sys.argv[3], "=", s[sys.argv[3]])
elif cmd == "require":
    missing = [k for k in sys.argv[3:] if s.get(k) is not True]
    if missing:
        print("BLOCKED - not approved yet:", ", ".join(missing)); sys.exit(1)
    print("gates ok")
else:
    sys.exit("bad command")
