#!/usr/bin/env python3
"""Generate build/registry.json from content/ — the list of every id ChatGPT may use.

Usage:  python tools/build_registry.py

Never edit build/registry.json by hand; re-run this instead. Copy the result into
the gpt-pack (build/gpt-pack/) before uploading the pack to ChatGPT.

Also writes build/schemas/<format>.schema.json for the repo-owned v4 formats (tools/schemas.py).
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schemas import SCHEMAS, as_document  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"
SUFFIX = {"char": "characters", "npc": "npcs", "enemy": "enemies", "item": "items",
          "ability": "abilities", "level": "levels", "dialogue": "dialogues", "artreq": "art_requests",
          "tree": "trees", "utility": "utilities", "class": "classes", "campaign": "campaigns", "ai": "ai_modules",
          # character framework (design/rules/character-appearance.md): ids scenes may use to direct characters
          "costume": "costumes", "action": "semantic_actions", "paired": "paired_actions", "attachment": "attachments"}


def build_registry():
    """The registry as a dict (also used by tools/build_ai_context.py)."""
    reg = {k: [] for k in SUFFIX.values()}
    reg["scenes"] = []
    for p in sorted(C.rglob("*.json")):
        if p.name.startswith("_") or p.name == "flags.json":
            continue
        parts = p.name.split(".")
        if len(parts) < 3 or parts[-2] not in SUFFIX:
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        entry = {"id": data.get("id"), "name": data.get("name") or data.get("title"),
                 "file": str(p.relative_to(ROOT))}
        if parts[-2] in ("char", "npc"):
            entry["speaker"] = data.get("speaker_id", data.get("id"))
            if data.get("speaker_aliases"):
                entry["aliases"] = data["speaker_aliases"]
        kind = parts[-2]
        if kind == "char":
            entry.update({k: data.get(k) for k in ("class", "trees", "utilities")})
        elif kind == "ability":
            entry.update({k: data.get(k) for k in ("owner", "kind", "tree_family", "modifies", "status") if data.get(k)})
        elif kind == "tree":
            entry.update({k: data.get(k) for k in ("owner", "family", "variant", "nodes_status") if data.get(k)})
        elif kind == "utility":
            entry["owners"] = data.get("owners")
        elif kind == "campaign":
            entry.update({k: data.get(k) for k in ("level_cap", "levels")})
        elif kind == "costume":
            entry.update({"character": data.get("character"), "role": data.get("role"), "default": bool(data.get("default")),
                          "actions": sorted((data.get("actions") or {}).keys()), "held_objects": data.get("held_objects") or []})
        elif kind == "action":
            entry.update({k: data.get(k) for k in ("kind", "priority", "params", "paired") if data.get(k)})
        elif kind == "paired":
            entry.update({"mode": data.get("mode"), "roles": {r: v.get("character") for r, v in (data.get("participants") or {}).items()},
                          "animations": sorted(((data.get("combined") or {}).get("animations") or {}).keys())})
        reg[SUFFIX[kind]].append(entry)
    for p in sorted(C.rglob("*.scene.txt")):
        if not p.name.startswith("_"):
            reg["scenes"].append({"id": p.name.split(".")[0], "file": str(p.relative_to(ROOT))})

    flags = json.loads((C / "flags.json").read_text(encoding="utf-8"))
    flat = [f["id"] for f in flags.get("flags", [])]
    for g in flags.get("groups", []):
        flat += [f'{g["id"]}_{v}' for v in g["values"]]
    reg["flags"] = sorted(flat)
    reg["speakers"] = sorted({"narrator"} | {e["speaker"] for e in reg["characters"] + reg["npcs"]}
                             | {a for e in reg["npcs"] for a in e.get("aliases", [])})

    atl = ROOT / "art" / "atlases"   # runtime atlases live in art/atlases/<engine>/ (prototype/), PNG or WebP
    reg["atlases"] = sorted({p.stem for p in atl.rglob("*") if p.suffix.lower() in (".png", ".webp")})

    reg["status_note"] = ("Ability/tree entries marked draft/candidate/partial are design candidates, not finalized "
                          "content. ChatGPT may reference these ids but must not set their numbers.")
    return reg


def main():
    reg = {"generated": date.today().isoformat(), **build_registry()}
    sdir = ROOT / "build" / "schemas"
    sdir.mkdir(parents=True, exist_ok=True)
    for suffix in SCHEMAS:
        doc = as_document(suffix)
        (sdir / (doc["$id"].replace("/", "_v") + ".schema.json")).write_text(json.dumps(doc, indent=2), encoding="utf-8")
    out = ROOT / "build" / "registry.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    counts = ", ".join(f"{len(v)} {k}" for k, v in reg.items() if isinstance(v, list))
    print(f"Wrote {out.relative_to(ROOT)}: {counts}")


if __name__ == "__main__":
    main()
