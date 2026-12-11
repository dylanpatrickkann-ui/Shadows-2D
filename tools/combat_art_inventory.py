#!/usr/bin/env python3
"""Book One combat art inventory: which animation and VFX keys the reviewed Arts need, and which exist.

Reads the "art" blocks of content/abilities/*.ability.json, the request manifest art/requests/book_one_combat_art.json
(descriptions, priorities, base families) and the live atlas metadata (art/atlases/prototype/*.json). Writes
art/requests/book_one_combat_art_inventory.md and .csv. Fails if an ability names a key the manifest doesn't describe.

  python tools/combat_art_inventory.py           # write the inventory
  python tools/combat_art_inventory.py --check   # only verify coverage
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "art/requests/book_one_combat_art.json"
OUT = ROOT / "art/requests/book_one_combat_art_inventory"
HERO_ATLASES = {"evan": ["evan", "evan_attacks", "evan_2x"], "alex": ["alex", "alex_scenes"], "sophetia": ["sophetia", "sophetia_arts"]}
REUSED = {
    "evan": "jab1_/jab2_/cross (combo), hurt, run (dash), cast, sketch, create, draw, idle/walk/jump/land",
    "alex": "cast, hurt, stagger, run (dash), idle/walk/jump/land; living-shadow cast frames",
    "sophetia": "approved 2026-12-10/11 illustrated boards (art package sophetia_illustrated_2026_12_10): hero sheet sophetia, ability poses sophetia_arts, effects kits sophetia_fx / sophetia_arts_fx, modular beam sophetia_beam",
}


# Effect keys the engine draws procedurally on purpose (documented in design/infrastructure/sophetia_art_integration.md);
# they count as resolved, never as missing art.
PROCEDURAL = {
    "fx_prism_ray_network": "vector strokes between the gameplay bead anchors (warm-gold outer, ivory core, faint prismatic accent); the board's beam-tile row is deliberately unused",
    "fx_phantasm_shimmer": "Sophetia's own current frame at the decoy position with procedural alpha and a cool colour shift",
    "fx_reflected_projectile": "the reflected projectile keeps its sprite; an ivory-gold trail is drawn behind it",
    "fx_stolen_light_charge": "the onyx-absorb glow (fx_onyx_ring_absorb_3) held at the onyx hand with a slow, non-flashing pulse",
    "fx_light_lance_beam": "modular sun-ring beam (art/atlases/prototype/sophetia_beam.json: emitter, tiled body, tip / impact cap); length from the gameplay endpoint",
    "fx_light_ray_sustained": "modular sun-ring beam in its sustain state while the Focused Ray channel lasts",
}


def atlas_keys():
    meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text())
    keys = {k: {re.sub(r"\d+$", "", n) for n in v.get("names", [])} | set(v.get("anims") or {}) for k, v in meta.items()}
    for f in (ROOT / "art/atlases/prototype").glob("*.json"):
        if f.name == "atlas_meta.json":
            continue
        d = json.loads(f.read_text())
        names = d.get("names") or list((d.get("frames") or {}).keys())
        keys[f.stem] = {re.sub(r"\d+$", "", n) for n in names}
    return keys


def per_hero(v, hero):
    return v.get(hero) if isinstance(v, dict) else v


def main():
    man = json.loads(MAN.read_text())
    abil = {json.loads(f.read_text())["id"]: json.loads(f.read_text()) for f in (ROOT / "content/abilities").glob("*.ability.json") if not f.name.startswith("_")}
    keys = atlas_keys()
    errors, uses_anim, uses_fx, fallback = [], {}, {}, {}
    for aid, a in sorted(abil.items()):
        art = a.get("art") or {}
        owners = a["owner"] if isinstance(a["owner"], list) else [a["owner"]]
        for hero in owners:
            if hero not in HERO_ATLASES:
                continue
            k = per_hero(art.get("hero_anim"), hero)
            if k:
                if k not in man["hero_anims"].get(hero, {}):
                    errors.append(f"{aid}: hero anim '{k}' for {hero} is not described in {MAN.name}")
                uses_anim.setdefault((hero, k), set()).add(aid)
                fallback[(hero, k)] = art.get("fallback")
            for fx in per_hero(art.get("fx"), hero) or []:
                if fx not in man["fx"]:
                    errors.append(f"{aid}: fx '{fx}' is not described in {MAN.name}")
                uses_fx.setdefault(fx, set()).add(aid)
    if errors or "--check" in sys.argv:
        print("\n".join(errors) or "OK: every ability art key is described")
        sys.exit(1 if errors else 0)
    rows = []
    for hero, anims in man["hero_anims"].items():
        have = set().union(*[keys.get(a, set()) for a in HERO_ATLASES[hero]]) if HERO_ATLASES[hero] else set()
        for k, d in anims.items():
            present = k in have or (k + "_") in have
            used = sorted(uses_anim.get((hero, k), set())) or d["for"]
            fb = fallback.get((hero, k))
            if hero == "alex" and k in ("jab", "jab2", "kick"):
                fb = "talk / interact / run2 stand-ins"
            if hero == "sophetia":
                fb = "none" if present else "provisional vector figure (labelled 'provisional')"
            rows.append({"id": f"ANIM-{hero}-{k}", "character": hero, "type": "character animation", "key": k, "status": "present" if present else "missing",
                         "priority": d["priority"], "used_by": ", ".join(used), "current_fallback": fb or "none", "description": d["desc"]})
    all_fx = set().union(*keys.values())
    all_fx |= {n.rstrip("_") for n in all_fx}          # kit frames <key>_0.._n
    for k, d in man["fx"].items():
        st = "present" if k in all_fx else "procedural" if k in PROCEDURAL else "missing"
        rows.append({"id": f"FX-{d['who']}-{k[3:]}", "character": d["who"], "type": "visual effect", "key": k, "status": st,
                     "priority": d["priority"], "used_by": ", ".join(sorted(uses_fx.get(k, set()))) or ("handoff art audit" if d.get("handoff_only") else "-"),
                     "current_fallback": ("documented procedural: " + PROCEDURAL[k]) if st == "procedural" else "none" if st == "present" else
                     "procedural placeholder drawn by the engine" if uses_fx.get(k) else "none", "description": d["desc"]})
    order = {"P1": 0, "P2": 1, "P3": 2}
    rows.sort(key=lambda r: (["evan", "alex", "sophetia"].index(r["character"]), r["type"], order[r["priority"]], r["key"]))
    with open(str(OUT) + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    miss = [r for r in rows if r["status"] == "missing"]
    L = ["# Book One combat: animation and VFX inventory", "",
         "Generated by `python tools/combat_art_inventory.py` from the ability `art` blocks, `art/requests/book_one_combat_art.json` and the live atlas metadata. "
         "Nothing here is approved art. P1 = grants / Part One essentials, P2 = optional Arts, P3 = upgrades.", "",
         f"**{len(miss)} missing of {len(rows)} keys** — character animations: {sum(r['type'] == 'character animation' for r in miss)}, visual effects: {sum(r['type'] == 'visual effect' for r in miss)}.", "",
         "## Style rules for every sheet", ""] + [f"- **{k}**: {v}" for k, v in man["style"].items()] + [""]
    for ref, txt in man.get("style_references", {}).items():
        L += [f"- Reference ({ref}): {txt}"]
    L += [""]
    for hero in ("evan", "alex", "sophetia"):
        L += [f"## {hero.capitalize()}", "", f"Reused as-is: {REUSED[hero]}.", ""]
        for typ in ("character animation", "visual effect"):
            rs = [r for r in rows if r["character"] == hero and r["type"] == typ]
            L += [f"### {typ.capitalize()}s", "", "| Pri | Key | Status | Used by | Current fallback | What to draw |", "|---|---|---|---|---|---|"]
            L += [f"| {r['priority']} | `{r['key']}` | {r['status']} | {r['used_by']} | {r['current_fallback']} | {r['description']} |" for r in rs] + [""]
    Path(str(OUT) + ".md").write_text("\n".join(L), encoding="utf-8")
    print(f"{len(rows)} keys, {len(miss)} missing -> {OUT.relative_to(ROOT)}.md / .csv")


if __name__ == "__main__":
    main()
