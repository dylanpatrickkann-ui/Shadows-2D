#!/usr/bin/env python3
"""Regression run of the experimental Godot runtime against the current engine.

    python tests/godot/test_godot.py                 # logic: bundle, replay of every recording (Act I, every enemy archetype, the Act II encounters), quest and status rules, room geometry (headless, no GPU)
    python tests/godot/test_godot.py --tables        # + both engines register the same levels, sheets, casts and kits (Chrome)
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
sys.path.insert(0, str(ROOT / "tools/godot"))
from preview import find_godot  # noqa: E402

GODOT = find_godot()
# content the runtime skips and reports today (design/godot/COMPATIBILITY.md); any other name fails the run. Shorten it as they are ported.
KNOWN_GAPS: set[str] = set()
# room systems of phase 5 groups 2 and 3: the arenas may enter such a room, they just never use the system
ROOM_LATER = "room system:"
failed = []


def check(name, good, text):
    print(("ok    " if good else "FAIL  ") + f"{name}: {text}")
    if not good:
        failed.append(name)


REGIONS = ["act2_a1_alainne", "act2_e1_first_camp", "act2_s1_refugee_camp"]      # regions whose words are written, at least as drafts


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


def tables():
    """What the running page registered (levels, sheets, casts, kits) against what tools/registry.py works out for Godot."""
    # The committed Studio preview is rebuilt asynchronously on main; PR content can be newer.
    # Compare the page built from the exact same masters as the Godot bundle, not a stale generated page.
    subprocess.run([sys.executable, str(ROOT / "tools/build_prototype.py")], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, str(ROOT / "tools/godot/oracle.py"), "tables"], check=True, stdout=subprocess.DEVNULL)
    sys.path.insert(0, str(ROOT / "tools"))
    import registry
    page = json.loads((OUT / "page_tables.json").read_text(encoding="utf-8"))
    here = json.loads(json.dumps(registry.runtime_tables()))
    here |= {"frames": {n: f["im"] for n, f in registry.kit_frames()[0].items()}}
    page["meta"].pop("sophetia_standin", None)          # a stand-in the page builds from her cast; Godot draws the cast itself

    def sheets(T, k):
        one = lambda i: {**T["atlases"][i], "skip": sorted(T["atlases"][i]["skip"] or [])}      # noqa: E731
        return {n: [one(i) for i in L] for n, L in T[k].items()} if isinstance(T[k], dict) else [one(i) for i in T[k]]
    wrong = [k for k in ("spr", "nsh", "ns", "chk", "castset") if sheets(page, k) != sheets(here, k)]
    wrong += [k for k in ("meta", "kit_images", "frames", "anims", "propr", "charmap", "charname", "npcgest") if page[k] != here[k]]
    for i in page["levels"].keys() | here["levels"].keys():
        a, b = ({k: v for k, v in T["levels"].get(i, {}).items() if k != "style" and v not in (None, False)} for T in (page, here))
        if a != b:
            wrong.append(f"level {i}: {sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))}")
    check("registries", not wrong, f"{len(here['levels'])} levels, {len(here['atlases'])} sheets, {len(here['kit_images'])} kits as in the page" if not wrong else str(wrong)[:600])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tables", action="store_true", help="compare the registries with what the running page registered (Chrome)")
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
    for f in ("replay.json", "geometry.json", "play.json", "saves.json", "controls.json", "rules.json", "ships.json", "talents.json", "spares.json", "pad.json", "seating.json", "subterranean.json"):
        (OUT / f).unlink(missing_ok=True)
    r = subprocess.run([sys.executable, str(ROOT / "tools/godot/build_content.py")], capture_output=True, text=True)
    check("bundle", r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[-1])
    if r.returncode:
        return 1
    if not any((GD / ".godot").glob("global_script_class_cache.cfg")):
        subprocess.run([GODOT, "--headless", "--path", str(GD), "--import"], capture_output=True, timeout=600)

    retired = json.loads((ROOT / "tests/godot/retired.json").read_text(encoding="utf-8"))
    want = a.level or sorted({p.name.split(".")[0] for p in (ROOT / "tests/godot/golden").glob("*.trace.json.gz")} - set(retired))
    godot("replay.gd", OUT / "replay.json", *a.level)
    res = result(OUT / "replay.json")
    for k in want:
        v = res.get(k)
        gaps = {g for g in v["gaps"] if not g.startswith(ROOM_LATER)} if v else set()
        good = bool(v) and v["first"] is None and v["steps"] > 0 and v["matched"] >= v["steps"] - 1 and not gaps - KNOWN_GAPS
        check(f"replay {k}", good, "no result" if not v else f"{v['matched']}/{v['steps']} steps" + (f"; {v['first']}" if v["first"] else "") + (f"; skipped, known: {', '.join(sorted(gaps & KNOWN_GAPS))}" if gaps & KNOWN_GAPS else "") + (f"; NEW GAPS {sorted(gaps - KNOWN_GAPS)}" if gaps - KNOWN_GAPS else ""))

    walks = []
    if shutil.which("node"):
        r = subprocess.run(["node", str(ROOT / "tests/godot/quest_walk.cjs"), str(GD / "data/content.json"), str(OUT / "quest_walks.json")], capture_output=True, text=True)
        check("quest walks of the page", r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[-1])
        walks = [OUT / "quest_walks.json"] if r.returncode == 0 else []
        r = subprocess.run(["node", str(ROOT / "tests/godot/looks.cjs"), str(GD / "data/content.json"), str(OUT / "looks.json")], capture_output=True, text=True)
        check("costumes of the page", r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[-1])
        walks += [OUT / "looks.json"] if r.returncode == 0 and walks else []
    godot("rules.gd", OUT / "rules.json", *walks)
    g = result(OUT / "rules.json")
    check("quest, status, faction, encounter and appearance rules", g.get("failed") == 0 and g.get("checks", 0) > 100, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:600])

    godot("geometry.gd", OUT / "geometry.json")
    g = result(OUT / "geometry.json")
    check("geometry", g.get("failed") == 0 and g.get("checks", 0) > 0, f"{g.get('rooms')} rooms, {g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:400])

    godot("saves.gd", OUT / "saves.json")
    g = result(OUT / "saves.json")
    check("saves of the page", g.get("failed") == 0 and g.get("saves", 0) > 0, f"{g.get('saves')} loaded, {g.get('failed')} differ {g.get('first') or ''}"[:400])

    godot("audio.gd", OUT / "audio.json")
    g = result(OUT / "audio.json")
    check("sound", g.get("bad") == [] and g.get("checks", 0) > 80, f"{g.get('checks')} checks {g.get('bad') or ''}"[:600])

    godot("forest_wildlife.gd", OUT / "forest_wildlife.json")
    godot("guardian_support.gd", OUT / "guardian_support.json")

    godot("story.gd", OUT / "story.json")
    g = result(OUT / "story.json")
    check("Act II on foot, from Act I's card", g.get("bad") == [] and g.get("checks", 0) >= 11 and not g.get("missing"), f"{len(g.get('trail') or [])} rooms, {g.get('lines')} lines, ends in {g.get('ended')} {g.get('bad') or ''}"[:600])

    for lv in REGIONS:
        godot("story.gd", OUT / "region.json", "--region", lv)
        g = result(OUT / "region.json")
        check(f"{lv}, every quest on foot", g.get("bad") == [] and g.get("lines", 0) > 60 and not g.get("missing"), f"{len(g.get('trail') or [])} rooms, {g.get('lines')} lines {g.get('bad') or ''}"[:600])

    godot("ships.gd", OUT / "ships.json")
    g = result(OUT / "ships.json")
    check("Tulio's ship: ropes, crew, 2.07 and 2.10 on foot", g.get("bad") == [] and g.get("checks", 0) > 180, f"{g.get('checks')} checks {g.get('bad') or ''}"[:900])

    godot("talents.gd", OUT / "talents.json")
    g = result(OUT / "talents.json")
    check("talent trees", g.get("bad") == [] and g.get("checks", 0) > 300, f"{g.get('checks')} checks {g.get('bad') or ''}"[:900])

    godot("spares.gd", OUT / "spares.json")
    g = result(OUT / "spares.json")
    check("Evan kills nobody, Alex only when pushed", g.get("bad") == [] and g.get("checks", 0) > 60, f"{g.get('checks')} checks {g.get('bad') or ''}"[:900])

    godot("controls.gd", OUT / "controls.json")
    g = result(OUT / "controls.json")
    check("keys, buttons and moving them", g.get("failed") == 0, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:400])

    godot("pad.gd", OUT / "pad.json")
    g = result(OUT / "pad.json")
    check("everything with a controller alone", g.get("failed") == 0 and g.get("checks", 0) > 40, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:600])

    godot("exploration.gd", OUT / "exploration.json")
    g = result(OUT / "exploration.json")
    check("Couronne and the forest explored with a controller", g.get("failed") == 0 and g.get("checks", 0) > 250, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:600])

    godot("seating.gd", OUT / "seating.json")
    g = result(OUT / "seating.json")
    check("who sits and lies where, ropes at rest", g.get("failed") == 0 and g.get("checks", 0) > 40, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:600])

    godot("subterranean.gd", OUT / "subterranean.json")
    g = result(OUT / "subterranean.json")
    check("caves: ways, jambs, water, state pairs, scenery", g.get("failed") == 0 and g.get("checks", 0) > 150, f"{g.get('checks')} checks, {g.get('failed')} failed {g.get('first') or ''}"[:600])

    if a.tables:
        tables()
    if a.live:
        lv = (a.level or ["haven_morning"])[0]
        godot("play.gd", OUT / "play.json", "--trace", lv, window=True, flags=("--fixed-fps", "30"))
        p = result(OUT / "play.json")
        check(f"live {lv}", bool(p) and p["first"] is None and p["matched"] >= p["steps"] - 1 and not p["missing"], json.dumps(p))
    if a.build:
        godot("guardian_support.gd", "--content", OUT / "export/content.json")
        (OUT / "play.json").unlink(missing_ok=True)
        godot("play.gd", OUT / "play.json", "--trace", "act1", "--files", OUT / "export/files.json", window=True, flags=("--fixed-fps", "30"))
        p = result(OUT / "play.json")
        check("build files, archived whole act (legacy Guardian projection)", bool(p) and p["first"] is None and p["matched"] >= p["steps"] - 1 and not p["missing"], json.dumps(p))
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
