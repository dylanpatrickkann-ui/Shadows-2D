#!/usr/bin/env python3
"""Export the masters for the experimental Godot runtime (engine/godot).

    python tools/godot/build_content.py            # engine/godot/data/content.json + assets.json (generated, not committed)
    python tools/godot/build_content.py --check    # fail when the generated files are out of date
    python tools/godot/build_content.py --pack DIR # also copy the artwork the exported levels use (for a standalone export)

There is one content pipeline: every value comes from tools/proto_map.py through the functions of tools/build_prototype.py
(same files, same transforms, same cinematic compiler), so the two engines can never read different data. No level, room or
scene is written by hand for Godot. Engine-owned tables that are still JavaScript come from engine/godot/tables/
engine_tables.json (tools/godot/oracle.py tables).
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_prototype as bp  # noqa: E402
from proto_map import DATA_ONLY, MAP  # noqa: E402

GD = ROOT / "engine" / "godot"
VERSION = "shadows2d.godot_bundle/1"


def value_of(name):
    kind, rel, *opt = MAP[name]
    v = bp.master_value(kind, rel, *opt)
    if name in bp.TRANSFORMS:
        v = bp.TRANSFORMS[name](v)
    if name in DATA_ONLY:
        v = bp.strip_comments(v)
    if name == "ENEMIES":
        v = bp.strip_enemy_text(v)
    return v


def levels_and_dialogue():
    levels, dialogue = {}, {}
    for name in MAP:
        v = value_of(name)
        if isinstance(v, dict) and v.get("format") == "shadows2d.level/1":
            levels[v["id"]] = v
        elif isinstance(v, dict) and v:
            for d in v.values():
                if isinstance(d, dict) and d.get("format") == "shadows2d.level/1":
                    levels[d["id"]] = d
                elif isinstance(d, dict) and str(d.get("format", "")).startswith("shadows2d.dialogue/"):
                    dialogue[d["id"]] = {k: x for k, x in d.items() if k != "_layout"}
    return levels, dialogue


def kit_frames(kit_im):
    """The union the page builds at start-up: every kit's frames, with the kit's image number (engine constant "im")."""
    frames, facades, floors = {}, {}, {}
    for name in MAP:
        v = value_of(name)
        if isinstance(v, dict) and isinstance(v.get("frames"), dict):
            for k, f in v["frames"].items():
                frames[k] = {**f, "im": kit_im.get(name, 0)}
            facades.update(v.get("facades") or {})
            floors.update(v.get("floors") or {})
    return frames, facades, floors


def build():
    tables = json.loads((GD / "tables" / "engine_tables.json").read_text(encoding="utf-8"))
    levels, dialogue = levels_and_dialogue()
    frames, facades, floors = kit_frames(tables["kit_im"])
    names = ["CHARS", "CLASSES", "ABILITIES", "ARTTREES", "UTILITIES", "ENEMIES", "AIMOD", "RULES", "CAMPAIGN", "ITEMS", "CINE",
             "EVENTS", "QUESTS", "PORT", "COSTUMES", "SACTIONS", "PAIRED", "ATTACH", "PROPMAP", "PERC", "AMBP", "STATUSES", "FACTIONS", "GFX"]
    data = {n: value_of(n) for n in names if n in MAP}
    data |= {"format": VERSION, "levels": levels, "dialogue": dialogue, "frames": frames, "facades": facades, "floors": floors, "tables": tables}
    return data


def assets_of(data):
    text = json.dumps(data)
    paths = sorted(set(re.findall(r'"(?:@asset:)?((?:art|content)/[\w./-]+\.(?:png|webp|jpg))"', text)))
    return {p: [(ROOT / p).stat().st_size, *bp.image_size(ROOT / p)] for p in paths if (ROOT / p).is_file()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--pack", type=Path)
    a = ap.parse_args()
    data = build()
    assets = assets_of(data)
    out = {"content.json": data, "assets.json": assets}
    (GD / "data").mkdir(parents=True, exist_ok=True)
    stale = []
    for name, v in out.items():
        text, f = json.dumps(v, ensure_ascii=False, separators=(",", ":")), GD / "data" / name
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            stale.append(name)
            if not a.check:
                f.write_text(text, encoding="utf-8")
    if a.check and stale:
        raise SystemExit("out of date: " + ", ".join(stale) + " (python tools/godot/build_content.py)")
    print(f"Godot bundle: {len(data['levels'])} levels, {len(data['dialogue'])} dialogues, {len(data['CINE'])} cinematics, "
          f"{len(data['frames'])} kit frames, {len(assets)} images ({sum(v[0] for v in assets.values()) / 1e6:.0f} MB)"
          + ("; wrote " + ", ".join(stale) if stale and not a.check else "; up to date"))
    if a.pack:
        for p in assets:
            (a.pack / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / p, a.pack / p)
        print(f"packed {len(assets)} images into {a.pack}")


if __name__ == "__main__":
    main()
