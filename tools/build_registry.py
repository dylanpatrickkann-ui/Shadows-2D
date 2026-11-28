#!/usr/bin/env python3
"""Generate build/registry.json from content/ — the list of every id ChatGPT may use.

Usage:  python tools/build_registry.py

Never edit build/registry.json by hand; re-run this instead. Copy the result into
the gpt-pack (build/gpt-pack/) before uploading the pack to ChatGPT.
"""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"
SUFFIX = {"char": "characters", "npc": "npcs", "enemy": "enemies", "item": "items",
          "ability": "abilities", "level": "levels", "dialogue": "dialogues", "artreq": "art_requests"}


def main():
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
        reg[SUFFIX[parts[-2]]].append(entry)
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

    atl = ROOT / "art" / "atlases"
    reg["atlases"] = sorted(p.stem for p in atl.glob("*.png"))

    reg = {"generated": date.today().isoformat(), **reg}
    out = ROOT / "build" / "registry.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    counts = ", ".join(f"{len(v)} {k}" for k, v in reg.items() if isinstance(v, list))
    print(f"Wrote {out.relative_to(ROOT)}: {counts}")


if __name__ == "__main__":
    main()
