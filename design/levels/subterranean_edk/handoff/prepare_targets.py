#!/usr/bin/env python3
"""Populate an extracted handoff's manifest with proposed kit targets.
Run only after verifying current repository kit slots and reviewing targets.
No images or repository files are modified.
"""
import argparse
import json
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--first-im", required=True, type=int,
               help="Next free contiguous kit slot from the current repo's registry.py --free")
p.add_argument("--folder", type=Path, default=Path(__file__).resolve().parent)
a = p.parse_args()
if a.first_im < 0:
    p.error("first-im must be nonnegative")
manifest = a.folder / "art_package.json"
m = json.loads(manifest.read_text())
if m.get("targets"):
    p.error("manifest already contains targets; review it manually instead")
targets = json.loads((a.folder / "proposed_targets.json").read_text())
for i, kit in enumerate(targets["kits"]):
    kit["im"] = a.first_im + i
m["targets"] = targets
tmp = manifest.with_suffix(".tmp")
tmp.write_text(json.dumps(m, indent=2) + "\n")
tmp.replace(manifest)
print(f"Prepared {len(targets['kits'])} kits, slots {a.first_im}–{a.first_im + len(targets['kits']) - 1}.")
