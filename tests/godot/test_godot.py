#!/usr/bin/env python3
"""Regression run of the experimental Godot runtime against the current engine.

    python tests/godot/test_godot.py                 # logic: bundle, replay of every Act I recording, room geometry (headless, no GPU)
    python tests/godot/test_godot.py --live          # + one level played through the real main scene with keyboard events
    python tests/godot/test_godot.py --pictures      # + every Act I room drawn by both engines and compared (Chrome, X or xvfb-run)
    python tests/godot/test_godot.py --level fangs_point

The Godot program is $GODOT, or "godot" on the PATH (4.7 or later). The references in tests/godot/golden/ were recorded from
engine/prototype/index.html by tools/godot/oracle.py; record them again only when the page's behaviour changes on purpose.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GD, OUT = ROOT / "engine/godot", ROOT / "build/godot"
GODOT = os.environ.get("GODOT") or shutil.which("godot") or shutil.which("godot4")
# content the runtime skips and reports today (design/godot/COMPATIBILITY.md); any other name fails the run. Shorten it as they are ported.
KNOWN_GAPS: set[str] = set()
failed = []


def check(name, good, text):
    print(("ok    " if good else "FAIL  ") + f"{name}: {text}")
    if not good:
        failed.append(name)


def godot(script, *args, window=False, timeout=900, flags=()):
    cmd = [GODOT, *(["--audio-driver", "Dummy"] if window else ["--headless"]), *flags, "--path", str(GD), "-s", f"tests/{script}", "--", str(ROOT), *map(str, args)]
    if window and not os.environ.get("DISPLAY") and shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1088x24", *cmd]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:      # a script error leaves the program running
        return check(f"{script} runs clean", False, f"no end after {timeout} s")
    errors = [q for q in (r.stdout + r.stderr).splitlines() if q.startswith(("SCRIPT ERROR", "ERROR")) and "still in use at exit" not in q]
    check(f"{script} runs clean", r.returncode == 0 and not errors, errors[0] if errors else f"exit {r.returncode}")


def result(path):
    return json.loads(path.read_text()) if path.exists() else {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--strip", action="store_true", help="a full frame of every 150th step of all recordings, both engines (about 10 minutes)")
    ap.add_argument("--build", action="store_true", help="play the whole act with only the files of the last export (tools/godot/export.py)")
    ap.add_argument("--reuse-page-pictures", action="store_true", help="keep build/godot/frames_js from the last run")
    ap.add_argument("--level", action="append", default=[])
    a = ap.parse_args()
    if not GODOT:
        raise SystemExit("Godot not found: set GODOT to the program (4.7 or later)")
    OUT.mkdir(parents=True, exist_ok=True)
    for f in ("replay.json", "geometry.json", "play.json", "saves.json", "controls.json"):
        (OUT / f).unlink(missing_ok=True)
    r = subprocess.run([sys.executable, str(ROOT / "tools/godot/build_content.py")], capture_output=True, text=True)
    check("bundle", r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[-1])
    if r.returncode:
        return 1
    if not any((GD / ".godot").glob("global_script_class_cache.cfg")):
        subprocess.run([GODOT, "--headless", "--path", str(GD), "--import"], capture_output=True, timeout=600)

    want = a.level or sorted(p.name.split(".")[0] for p in (ROOT / "tests/godot/golden").glob("*.trace.json.gz"))
    godot("replay.gd", OUT / "replay.json", *a.level)
    res = result(OUT / "replay.json")
    for k in want:
        v = res.get(k)
        gaps = set(v["gaps"]) if v else set()
        good = bool(v) and v["first"] is None and v["steps"] > 0 and v["matched"] >= v["steps"] - 1 and not gaps - KNOWN_GAPS
        check(f"replay {k}", good, "no result" if not v else f"{v['matched']}/{v['steps']} steps" + (f"; {v['first']}" if v["first"] else "") + (f"; skipped, known: {', '.join(sorted(gaps & KNOWN_GAPS))}" if gaps & KNOWN_GAPS else "") + (f"; NEW GAPS {sorted(gaps - KNOWN_GAPS)}" if gaps - KNOWN_GAPS else ""))

    godot("geometry.gd", OUT / "geometry.json")
    g = result(OUT / "geometry.json")
    check("geometry", g.get("failed") == 0 and g.get("checks", 0) > 0, f"{g.get('rooms')} rooms, {g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:400])

    godot("saves.gd", OUT / "saves.json")
    g = result(OUT / "saves.json")
    check("saves of the page", g.get("failed") == 0 and g.get("saves", 0) > 0, f"{g.get('saves')} loaded, {g.get('failed')} differ {g.get('first') or ''}"[:400])

    godot("controls.gd", OUT / "controls.json")
    g = result(OUT / "controls.json")
    check("gamepad map", g.get("failed") == 0, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:400])

    if a.live:
        lv = (a.level or ["haven_morning"])[0]
        godot("play.gd", OUT / "play.json", "--trace", lv, window=True, flags=("--fixed-fps", "30"))
        p = result(OUT / "play.json")
        check(f"live {lv}", bool(p) and p["first"] is None and p["matched"] >= p["steps"] - 1 and not p["missing"], json.dumps(p))
    if a.build:
        (OUT / "play.json").unlink(missing_ok=True)
        godot("play.gd", OUT / "play.json", "--trace", "act1", "--files", OUT / "export/files.json", window=True, flags=("--fixed-fps", "30"))
        p = result(OUT / "play.json")
        check("build files, whole act", bool(p) and p["first"] is None and p["matched"] >= p["steps"] - 1 and not p["missing"], json.dumps(p))
    if a.strip:
        if not a.reuse_page_pictures:
            subprocess.run([sys.executable, str(ROOT / "tools/godot/oracle.py"), "strip"], check=True, stdout=subprocess.DEVNULL)
        shutil.rmtree(OUT / "strip_gd", ignore_errors=True)
        godot("shots.gd", OUT / "strip.job.json", OUT / "strip_gd", window=True)
        r = subprocess.run([sys.executable, str(ROOT / "tests/godot/compare_frames.py"), "--strip"], capture_output=True, text=True)
        check("frames of the whole act", r.returncode == 0, r.stdout.strip())
    if a.pictures:
        shutil.rmtree(OUT / "frames_gd", ignore_errors=True)
        if not a.reuse_page_pictures:
            shutil.rmtree(OUT / "frames_js", ignore_errors=True)
            subprocess.run([sys.executable, str(ROOT / "tools/godot/oracle.py"), "frames"], check=True, stdout=subprocess.DEVNULL)
        godot("shots.gd", OUT / "frames.job.json", OUT / "frames_gd", window=True)
        r = subprocess.run([sys.executable, str(ROOT / "tests/godot/compare_frames.py")], capture_output=True, text=True)
        check("pictures", r.returncode == 0, r.stdout.strip())
    print("FAILED: " + ", ".join(failed) if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
