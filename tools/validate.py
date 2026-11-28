#!/usr/bin/env python3
"""Check that all content is consistent.

Usage:  python tools/validate.py [--strict]

Checks
  * every json file parses and has an "id" matching its file name
  * ids are unique across the whole game
  * required fields per type are present
  * references resolve: flags, items, enemies, dialogues, speakers, npcs, levels
  * leftover "TODO" values are listed (warnings)

Missing references are warnings by default (the game is still being built);
--strict turns them into errors. Files starting with "_" are templates and skipped.
Keys starting with "_" (e.g. "_notes") are comments and ignored.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"

TYPES = {  # suffix -> (type name, required fields)
    "char": ("character", ["id", "name", "class", "base", "stats", "sprites"]),
    "npc": ("npc", ["id", "name", "sprites"]),
    "enemy": ("enemy", ["id", "name", "stats", "behaviour", "sprites"]),
    "item": ("item", ["id", "name", "kind", "description"]),
    "ability": ("ability", ["id", "name", "owner", "tier", "cost"]),
    "level": ("level", ["id", "title", "rooms", "player"]),
    "dialogue": ("dialogue", ["id", "entry", "nodes"]),
    "artreq": ("artreq", ["id", "kind", "grid", "prompt"]),
}
SYSTEM_SPEAKERS = {"narrator"}
SPECIAL_NODES = {"@end"}

REF_KEYS = {
    "flag": "flag", "not_flag": "flag", "set_flag": "flag", "clear_flag": "flag",
    "has_item": "item", "not_item": "item", "give_item": "item", "take_item": "item",
    "enemy_type": "enemy",
    "start_dialogue": "dialogue", "dialogue": "dialogue",
    "speaker": "speaker", "character": "person", "in_party": "character",
    "end_level": "level",
}


def load_flags():
    p = C / "flags.json"
    if not p.exists():
        return set()
    data = json.loads(p.read_text(encoding="utf-8"))
    flags = {f["id"] for f in data.get("flags", [])}
    for g in data.get("groups", []):
        for v in g["values"]:
            flags.add(f'{g["id"]}_{v}')
    return flags


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.startswith("_"):
                continue
            yield path + "/" + k, k, v
            yield from walk(v, path + "/" + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}[{i}]")


def main():
    strict = "--strict" in sys.argv
    errors, warnings = [], []
    ids = {}
    by_type = defaultdict(set)
    docs = []

    for p in sorted(C.rglob("*.json")):
        rel = p.relative_to(ROOT)
        if p.name.startswith("_") or p.name in ("flags.json", "props.json"):
            continue
        parts = p.name.split(".")
        if len(parts) < 3 or parts[-2] not in TYPES:
            warnings.append(f"{rel}: name should be <id>.<type>.json (types: {', '.join(TYPES)})")
            continue
        tname, required = TYPES[parts[-2]]
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: invalid JSON ({e})")
            continue
        fid = data.get("id")
        if fid != parts[0]:
            errors.append(f"{rel}: id '{fid}' doesn't match file name '{parts[0]}'")
        if fid in ids:
            errors.append(f"{rel}: id '{fid}' already used by {ids[fid]}")
        ids[fid] = rel
        by_type[tname].add(fid)
        for f in required:
            if f not in data:
                errors.append(f"{rel}: missing required field '{f}'")
        docs.append((rel, tname, data))
        for alias in data.get("speaker_aliases", []):
            by_type["speaker_alias"].add(alias)

    for p in sorted(C.rglob("*.scene.txt")):
        if not p.name.startswith("_"):
            by_type["scene"].add(p.name.split(".")[0])

    flags = load_flags()
    speakers = by_type["character"] | by_type["npc"] | by_type.pop("speaker_alias", set()) | SYSTEM_SPEAKERS
    known = {"flag": flags, "item": by_type["item"], "enemy": by_type["enemy"],
             "dialogue": by_type["dialogue"], "speaker": speakers,
             "character": by_type["character"], "level": by_type["level"],
             "person": by_type["character"] | by_type["npc"] | SYSTEM_SPEAKERS}

    missing = defaultdict(set)
    todos = []
    for rel, tname, data in docs:
        local_speakers = set(data.get("speakers", {}).keys()) if isinstance(data.get("speakers"), dict) else set()
        node_ids = set(data.get("nodes", {}).keys()) if tname == "dialogue" and isinstance(data.get("nodes"), dict) else set()
        for path, k, v in walk(data):
            if isinstance(v, str) and "TODO" in v:
                todos.append(f"{rel}{path}")
            if k in REF_KEYS and isinstance(v, str):
                kind = REF_KEYS[k]
                if v.startswith("todo") or v in known[kind] or (kind == "speaker" and v in local_speakers):
                    continue
                missing[(kind, v)].add(str(rel))
            if tname == "dialogue" and k == "next" and isinstance(v, str):
                if v not in node_ids and v not in SPECIAL_NODES:
                    errors.append(f"{rel}{path}: next -> unknown node '{v}'")

    for (kind, v), where in sorted(missing.items()):
        msg = f"unknown {kind} '{v}' (used in {', '.join(sorted(where))})"
        (errors if strict else warnings).append(msg)

    print(f"Checked {len(docs)} files: " + ", ".join(f"{len(v)} {k}" for k, v in sorted(by_type.items())))
    print(f"Flags declared: {len(flags)}")
    for w in warnings:
        print("  warn :", w)
    if todos:
        print(f"  todo : {len(todos)} TODO values left (run with --todos to list)")
        if "--todos" in sys.argv:
            for t in todos:
                print("         ", t)
    for e in errors:
        print("  ERROR:", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
