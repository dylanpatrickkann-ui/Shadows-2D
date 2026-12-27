#!/usr/bin/env python3
"""Export the Godot bundle again whenever a master changes (Studio, Director and Workbench save into content/).

    python tools/godot/watch.py            # keep this running next to:  godot --path engine/godot -- --level <id> [--cinematic <id>] --watch

A broken master is reported and the last good bundle stays in place.
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WATCHED = [ROOT / "content", ROOT / "art" / "atlases" / "prototype", ROOT / "engine" / "shared"]


def stamp():
    return max((f.stat().st_mtime_ns for d in WATCHED for f in d.rglob("*.json")), default=0)


def main():
    last = None
    print("watching content/ (Ctrl+C ends)")
    while True:
        now = stamp()
        if now != last:
            last = now
            t = time.time()
            r = subprocess.run([sys.executable, str(ROOT / "tools/godot/build_content.py")], capture_output=True, text=True)
            print(time.strftime("%H:%M:%S"), (r.stdout or r.stderr).strip().splitlines()[-1], f"({time.time() - t:.1f} s)", flush=True)
        time.sleep(0.5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
