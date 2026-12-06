#!/usr/bin/env python3
"""Inventory icon report for the Book One item system.

Every item names one generic icon type (`icon`). A type is covered when it is an existing atlas frame or the economy file's
`icons` map points it at one; otherwise the menu shows a temporary placeholder. This tool writes:

  design/rules/book-one-item-icons.md        existing vs missing icon types, with the items that use each
  art/requests/book_one_item_icons.artreq.json  one board request for every missing type (for ChatGPT), stable frame ids

  python tools/item_icon_report.py          # print the summary
  python tools/item_icon_report.py --write  # also write the two files
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# what each missing type should show (art direction from design/rules/book-one-items-equipment.md)
LOOK = {
    "icon_draught": "a small stoppered glass bottle of liquid (Imperial alchemy); neutral color, tinted per item in-engine if needed",
    "icon_elixir": "a slim ornate glass phial with a wax seal (Imperial combat elixir)",
    "icon_grenade": "a compact cylindrical hand grenade with a pin, Haven magitek styling",
    "icon_bottle": "a cheap liquor bottle, half full",
    "icon_sticker": "a single die-cut skate sticker, blank graphic (all stickers share this sprite)",
    "icon_rune": "a small flat carved rune stone with a glowing engraved line (all runes share this sprite)",
    "icon_skateboard": "Alex's skateboard seen from below, worn deck with stickers",
    "icon_sun_ring": "Sophetia's Sun Ring: a gold ring set with a sun motif",
    "icon_ordinary_shirt": "a folded ordinary t-shirt", "icon_hoodie": "a folded hoodie", "icon_athletic_jacket": "a folded athletic zip jacket",
    "icon_field_jacket": "a folded military-style field jacket", "icon_coat": "a long coat on a hanger", "icon_mage_robes": "folded mage robes with trim",
    "icon_enchanted_mantle": "a folded mantle with faint glowing embroidery",
    "icon_fingerless_gloves": "a pair of fingerless gloves", "icon_hand_wraps": "rolled cloth hand wraps", "icon_reinforced_gloves": "reinforced work gloves",
    "icon_bracers": "a pair of leather bracers", "icon_ceremonial_mage_gloves": "a pair of fine ceremonial mage gloves",
    "icon_sneakers": "a pair of sneakers", "icon_skate_shoes": "a pair of flat-soled skate shoes", "icon_military_boots": "a pair of military boots",
    "icon_leather_boots": "a pair of leather travel boots", "icon_mage_slippers": "a pair of soft mage slippers",
    "icon_ring": "a plain ring", "icon_necklace": "a pendant necklace", "icon_bracelet": "a magitek bracelet with a small emitter",
    "icon_gemstone": "a cut gemstone", "icon_magitek_device": "a small magitek device with a glowing indicator",
    "icon_talisman": "an amulet / talisman on a cord", "icon_fang_necklace": "a necklace with a single large fang", "icon_wristwatch": "a wristwatch with a cracked face",
    "icon_scrap_metal": "a few pieces of scrap metal", "icon_circuitry": "a small circuit board", "icon_wiring": "a coil of copper wire",
    "icon_power_cell": "a cylindrical power cell", "icon_mechanical_core": "a spherical mechanical core in a housing",
    "icon_hide": "a folded animal hide", "icon_fang": "a single fang", "icon_claw": "a single large claw", "icon_carapace": "a piece of carapace shell",
    "icon_jewelry": "a small trinket of jewelry (silver and gold variants are tinted)", "icon_crystal": "a rough crystal",
    "icon_crystal_crimson": "a rough crystal of crystallized ichor, deep crimson red (ichor stays red)",
    "icon_ancient_relic": "an ancient Precursor relic fragment",
}


def load_meta():
    frames = set()
    for f in (ROOT / "art/atlases/prototype").glob("*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        fr = d.get("frames")
        if isinstance(fr, dict):
            frames |= set(fr)
        for v in d.values():
            if isinstance(v, dict) and isinstance(v.get("frames"), dict):
                frames |= set(v["frames"])
            if isinstance(v, dict) and isinstance(v.get("names"), list):
                frames |= set(v["names"])
    return frames


def main():
    econ = json.loads((ROOT / "content/rules/book_one_items.economy.json").read_text(encoding="utf-8"))
    icon_map = {k: v for k, v in (econ.get("icons") or {}).items() if not k.startswith("_")}
    frames = load_meta()
    use = defaultdict(list)
    for f in sorted((ROOT / "content/items").glob("*.item.json")):
        if f.name.startswith("_"):
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("icon") and "TODO" not in d["icon"]:
            use[d["icon"]].append(d["id"])
    have, missing = {}, {}
    for k, ids in sorted(use.items()):
        if k in frames:
            have[k] = (k, ids)
        elif k in icon_map and icon_map[k] in frames:
            have[k] = (icon_map[k], ids)
        else:
            missing[k] = ids
    print(f"Icon types used: {len(use)}  existing art: {len(have)}  missing: {len(missing)}")
    if "--write" not in sys.argv:
        for k in missing:
            print("  missing", k)
        return 0
    lines = ["# Book One item icons: existing vs missing", "",
             "GENERATED by tools/item_icon_report.py from content/items and content/rules/book_one_items.economy.json `icons`. "
             "One generic icon per recognizable item type (design/rules/book-one-items-equipment.md): names, descriptions and stats "
             "identify variants. Missing types show a dashed placeholder labelled with the type until art exists. Ichor stays red.", "",
             f"{len(use)} icon types: **{len(have)} have art**, **{len(missing)} missing**. Request for the missing ones: "
             "`art/requests/book_one_item_icons.artreq.json`.", "", "## Existing art", "", "| Icon type | Frame | Items |", "|---|---|---|"]
    for k, (fr, ids) in have.items():
        lines.append(f"| `{k}` | `{fr}` | {', '.join(ids)} |")
    lines += ["", "## Missing (stable ids for generation)", "", "| Icon type (frame id) | Look | Items |", "|---|---|---|"]
    for k, ids in missing.items():
        lines.append(f"| `{k}` | {LOOK.get(k, 'TODO: describe')} | {', '.join(ids)} |")
    (ROOT / "design/rules/book-one-item-icons.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    n = len(missing)
    cols = 8
    req = {"_notes": "GENERATED by tools/item_icon_report.py. Generic inventory icons for the Book One item system; frame ids are stable "
                     "(content/items icon keys). Cut with tools/build_board_atlas.py into an items icon atlas; then map nothing: the keys match.",
           "format": "shadows2d.artreq/1", "id": "book_one_item_icons", "kind": "props", "for": sorted(missing),
           "grid": {"cols": cols, "rows": -(-n // cols), "cell": 256, "baseline_y": 240, "deliver_px": [cols * 256, -(-n // cols) * 256]},
           "background": "transparent (hard alpha 0/255 only), or flat magenta #FF00FF",
           "facing": "three-quarter view, centred, consistent light from the upper left",
           "items": [{"frame": k, "look": LOOK.get(k, "")} for k in missing],
           "style_refs": ["art/source/haven_personal_items_2026-12-05/medical_supplies.png", "art/source/haven_personal_items_2026-12-05/haven_food_drink.png"],
           "prompt": ("Inventory icon sheet for a 2.5D illustrated action RPG, matching the painted, crisp detail of the supplied Haven personal-item "
                      "boards. One object per 256 px cell in reading order, " + str(n) + " objects, all at a consistent scale filling about 80% of the "
                      "cell, centred, no text, no labels, no panels, no drop shadows, hard-edged transparency. Objects in order: "
                      + "; ".join(f"{i + 1}. {LOOK.get(k, k)}" for i, k in enumerate(missing)) + ".")}
    (ROOT / "art/requests/book_one_item_icons.artreq.json").write_text(json.dumps(req, indent=1) + "\n", encoding="utf-8")
    print("wrote design/rules/book-one-item-icons.md and art/requests/book_one_item_icons.artreq.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
