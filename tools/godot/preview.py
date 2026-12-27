#!/usr/bin/env python3
"""Open a room or a cinematic in the Godot game while you edit (the Studio's "Play in Godot" button uses this).

    python tools/godot/preview.py level1_errand --room diner
    python tools/godot/preview.py haven_morning --cinematic cine_hm_intervene
    python tools/godot/preview.py --find            # which Godot program is used

The window stays open: every later call sends it the new content, and it carries on where the hero stands. The Studio sends its open,
unsaved level, so nothing has to be saved to be tried. The bundle is engine/godot/data/preview.json; masters are only read.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/godot")]
GD = ROOT / "engine/godot"
BUNDLE = GD / "data/preview.json"
OLDEST = (4, 7)
running = None          # the window this process opened


class NotReady(Exception):
    """Something the author can put right; the message says how."""


def _version(name):
    m = re.search(r"v?(\d+)\.(\d+)(?:\.(\d+))?", name)
    return tuple(int(x or 0) for x in m.groups()) if m else (0, 0, 0)


def find_godot():
    """$GODOT, the PATH, then a downloaded Godot 4.7+ in the usual places. None when there is none."""
    if os.environ.get("GODOT") and Path(os.environ["GODOT"]).is_file():
        return os.environ["GODOT"]
    for n in ("godot", "godot4"):
        if shutil.which(n):
            return shutil.which(n)
    home = Path.home()
    places = [ROOT / "tools/bin", ROOT.parent, home / "Downloads", home / "Desktop", home / "Godot", home / "Applications", Path("/Applications"),
              Path(os.environ.get("ProgramFiles", "C:/Program Files")), Path("C:/Godot")]
    found = []
    for d in places:
        for pattern in ("Godot*.exe", "*odot*/Godot*.exe", "Godot*.app/Contents/MacOS/Godot", "Godot_v*linux*", "*odot*/Godot_v*linux*"):
            try:
                found += [p for p in d.glob(pattern) if p.is_file() and "console" not in p.name.lower() and p.suffix != ".zip"]
            except OSError:
                pass
    good = [p for p in found if _version(str(p))[:2] >= OLDEST or _version(str(p)) == (0, 0, 0)]
    return str(max(good, key=lambda p: _version(str(p)))) if good else None


def bundle(level, room=None, cinematic=None, draft=None):
    """Write the preview bundle. draft: a level document to use in place of the saved one."""
    import build_content as bc
    import registry
    registry.level_files.cache_clear()
    if not (GD / "data/packs.json").exists():
        bc.refresh()
    data = bc.build({draft["id"]: draft} if draft else None)
    if level not in data["levels"]:
        raise NotReady(f"no level {level}")
    rooms = [r["id"] for r in data["levels"][level]["rooms"]]
    if cinematic:
        if cinematic not in data["CINE"]:
            raise NotReady(f"no saved cinematic {cinematic}")
        room = data["CINE"][cinematic].get("room") or room
    if room and room not in rooms:
        raise NotReady(f"{level} has no room {room}")
    data["preview"] = {"level": level, "room": room, "cinematic": cinematic}
    fd, tmp = tempfile.mkstemp(dir=BUNDLE.parent, prefix=".preview-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, BUNDLE)          # whole or not at all: the game may be reading it


def show(level, room=None, cinematic=None, draft=None):
    """Send the state to the open window, or open one. Returns "opened" or "updated"."""
    global running
    program = find_godot()
    if not program:
        raise NotReady("Godot was not found. Download Godot 4.7 or later (standard version) from godotengine.org, unzip it into your Downloads folder, "
                       "and press the button again. It can also live anywhere if the GODOT environment variable names the program.")
    bundle(level, room, cinematic, draft)
    if running and running.poll() is None:
        return "updated"
    if not (GD / ".godot/global_script_class_cache.cfg").exists():
        subprocess.run([program, "--headless", "--path", str(GD), "--import"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    running = subprocess.Popen([program, "--path", str(GD), "--", "--bundle", "res://data/preview.json", "--watch"],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return "opened"


def open_now():
    return bool(running and running.poll() is None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", nargs="?")
    ap.add_argument("--room")
    ap.add_argument("--cinematic")
    ap.add_argument("--find", action="store_true")
    a = ap.parse_args()
    if a.find or not a.level:
        return print(find_godot() or "no Godot program found")
    try:
        show(a.level, a.room, a.cinematic)
        running.wait()
    except NotReady as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()
