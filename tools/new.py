#!/usr/bin/env python3
"""Create a new piece of content from its template.

Usage:
  python tools/new.py <type> <id> [--name "Display Name"]

Types:
  character  npc  enemy  item  ability  tree  utility  ai  sound  level  artreq  dialogue  scene

Examples:
  python tools/new.py enemy rust_hound --name "Rust Hound"
  python tools/new.py level level3_steamworks --name "The Steamworks"
  python tools/new.py dialogue erik_skatepark --level level3_steamworks

Ids must be snake_case and unique across the whole game.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"

SIMPLE = {
    "character": (C / "characters", "char"),
    "npc": (C / "npcs", "npc"),
    "enemy": (C / "enemies", "enemy"),
    "item": (C / "items", "item"),
    "ability": (C / "abilities", "ability"),
    "tree": (C / "trees", "tree"),
    "utility": (C / "utilities", "utility"),
    "ai": (C / "ai", "ai"),
    "sound": (C / "sounds", "sound"),
}
ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def all_ids():
    ids = {}
    for p in C.rglob("*.json"):
        if p.name.startswith("_") or p.name == "flags.json":
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict) and "id" in data:
            ids[data["id"]] = p
    for p in C.rglob("*.scene.txt"):
        if not p.name.startswith("_"):
            ids[p.name.split(".")[0]] = p
    return ids


def fill(text, new_id, name):
    return text.replace("__ID__", new_id).replace("__NAME__", name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("type")
    ap.add_argument("id")
    ap.add_argument("--name", default=None)
    ap.add_argument("--level", default=None, help="level id (for dialogue, scene, artreq)")
    a = ap.parse_args()

    if not ID_RE.match(a.id):
        sys.exit(f"'{a.id}' is not snake_case (a-z, 0-9, _ ; must start with a letter).")
    existing = all_ids()
    if a.id in existing:
        sys.exit(f"Id '{a.id}' already exists: {existing[a.id].relative_to(ROOT)}")
    name = a.name or a.id.replace("_", " ").title()

    if a.type in SIMPLE:
        folder, suffix = SIMPLE[a.type]
        src = folder / f"_template.{suffix}.json"
        dst = folder / f"{a.id}.{suffix}.json"
        dst.write_text(fill(src.read_text(encoding="utf-8"), a.id, name), encoding="utf-8")
        made = [dst]
        if a.type in ("character", "npc"):
            bio = ROOT / "design" / "characters" / f"{a.id}.md"
            if not bio.exists():
                bio.write_text(fill((ROOT / "design/characters/_template.md").read_text(encoding="utf-8"), a.id, name), encoding="utf-8")
                made.append(bio)
    elif a.type == "level":
        src = C / "levels" / "_template_level"
        dst = C / "levels" / a.id
        if dst.exists():
            sys.exit(f"{dst.relative_to(ROOT)} already exists")
        for sub in ("dialogue", "scenes", "artreq"):
            (dst / sub).mkdir(parents=True)
        made = []
        for srcname, dstname in (("brief.md", "brief.md"), ("_template.level.json", f"{a.id}.level.json")):
            p = dst / dstname
            p.write_text(fill((src / srcname).read_text(encoding="utf-8"), a.id, name), encoding="utf-8")
            made.append(p)
    elif a.type in ("dialogue", "scene", "artreq"):
        if a.type == "artreq" and not a.level:
            folder = ROOT / "art" / "requests"
        else:
            if not a.level:
                sys.exit(f"--level <level_id> is required for {a.type}")
            lvl = C / "levels" / a.level
            if not lvl.exists():
                sys.exit(f"Level folder {lvl.relative_to(ROOT)} not found")
            folder = lvl / {"dialogue": "dialogue", "scene": "scenes", "artreq": "artreq"}[a.type]
        tmpl = C / "levels" / "_template_level" / {"dialogue": "dialogue/_template.dialogue.json",
                                                   "scene": "scenes/_template.scene.txt",
                                                   "artreq": "artreq/_template.artreq.json"}[a.type]
        ext = {"dialogue": "dialogue.json", "scene": "scene.txt", "artreq": "artreq.json"}[a.type]
        folder.mkdir(parents=True, exist_ok=True)
        dst = folder / f"{a.id}.{ext}"
        dst.write_text(fill(tmpl.read_text(encoding="utf-8"), a.id, name), encoding="utf-8")
        made = [dst]
    else:
        sys.exit(f"Unknown type '{a.type}'. See --help.")

    print("Created:")
    for p in made:
        print("  ", p.relative_to(ROOT))
    if a.type == "level":
        print(f"It can be played now: python tools/godot/build_content.py, then godot --path engine/godot -- --level {a.id}")
        print("Its place in the story: content/campaigns/book_one.campaign.json")
    print("Next: fill in the TODO fields, add a row to TRACKER.csv, run python tools/validate.py")


if __name__ == "__main__":
    main()
