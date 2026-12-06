#!/usr/bin/env python3
"""Book One item catalog: approved design tables -> content/items/*.item.json (shadows2d.item/3).

The approved catalog is design/rules/book-one-items-equipment.md (author-approved December 6, 2026). This tool reads its
tables, turns every bonus phrase into typed data (flat `stats` and percentage `mods`), and writes one item file per
record. After the first import the item files are the runtime masters; `--check` (run by tests/items/test_items.py)
fails when an approved field in content drifts from the design document.

  python tools/book_one_items.py --check     # compare content with the approved tables (default)
  python tools/book_one_items.py --write     # (re)write the generated item files; keeps provisional fields already tuned

Approved fields: name, level, eligible characters, slot, bonuses, valuable sale prices, consumable prices and effects
stated in the document. Provisional fields (equipment purchase prices, icon assignments, open consumable values) are
marked in each file's "provisional" list and are never compared.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "design/rules/book-one-items-equipment.md"
OUT = ROOT / "content/items"
HEADER = "GENERATED from design/rules/book-one-items-equipment.md by tools/book_one_items.py, then the runtime master."

WHO = {"Evan": ["evan"], "Alex": ["alex"], "Sophetia": ["sophetia"], "Evan, Alex": ["evan", "alex"],
       "Evan, Alex, Sophetia": ["evan", "alex", "sophetia"], "All three leads": ["evan", "alex", "sophetia"]}
ATTRS = {"strength", "agility", "vigor", "dexterity", "resilience"}

# Equipment price bands (approved): exact prices are provisional authored data. A level's provisional price is
# interpolated inside its band and rounded to $5.
BANDS = [(1, 5, 15, 60), (6, 10, 60, 150), (11, 15, 150, 350), (16, 20, 350, 800)]


def band_price(level):
    for lo, hi, p0, p1 in BANDS:
        if lo <= level <= hi:
            return int(round((p0 + (p1 - p0) * (level - lo) / max(1, hi - lo)) / 5.0) * 5)
    raise ValueError(level)


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "_", name.lower().replace("'", "")).strip("_")
    return s


# ---------------------------------------------------------------- bonus phrases -> data
# Each rule: regex (full match, case-insensitive) -> function(match) -> list of ("stat", key, n) / ("mod", dict).
def M(**k):
    return [("mod", k)]


def S(key, n):
    return [("stat", key, n)]


def pctv(m, g=1):
    return float(m.group(g))


RULES = [
    (r"none", lambda m: []),
    (r"(strength|agility|vigor|dexterity|resilience) ([+-]\d+)", lambda m: S(m.group(1).lower(), int(m.group(2)))),
    (r"armor \+(\d+)", lambda m: S("armor", int(m.group(1)))),
    (r"base attack \+(\d+)", lambda m: S("attack", int(m.group(1)))),
    (r"all five primary attributes \+(\d+)", lambda m: [("stat", a, int(m.group(1))) for a in sorted(ATTRS)]),
    (r"max hp \+(\d+)%", lambda m: M(k="max_hp", v=pctv(m))),
    (r"max mana \+(\d+)", lambda m: M(k="max_mana", add=int(m.group(1)))),
    # damage
    (r"sketch (?:art )?damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tags=["sketch"])),
    (r"sketch damage \+(\d+)% while lucid", lambda m: M(k="damage", v=pctv(m), tags=["sketch"], when={"sanity_state": "lucid"})),
    (r"projectile damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), scope="projectile")),
    (r"heavy shadow art damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), group="heavy_shadow")),
    (r"shadow art damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tags=["shadow"])),
    (r"additional (\d+)% bonus below 40 sanity", lambda m: M(k="damage", v=pctv(m), tags=["shadow"], when={"sanity_below": 40})),
    (r"basic attack damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), scope="basic")),
    (r"eldritch damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), scope="any", dtype="eldritch")),
    (r"offensive light spell damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tags=["light_offensive"])),
    (r"light spell damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tags=["light"], scope="any")),
    (r"area-of-effect spell damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tags=["spell"], aoe=True)),
    (r"apocrypha art damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tree="apocrypha")),
    (r"spell damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), tags=["spell"])),
    (r"shadow claw damage \+(\d+)%", lambda m: M(k="damage", v=pctv(m), abilities=["shadow_strike"], requires_mod="shadow_claw")),
    (r"damage dealt \+(\d+)% (?:while )?below 40 sanity", lambda m: M(k="damage", v=pctv(m), scope="any", when={"sanity_below": 40})),
    (r"reflected projectile damage \+(\d+)%", lambda m: M(k="reflect_damage", v=pctv(m))),
    # costs
    (r"sketch (?:art )?sanity cost ([+-]\d+)%", lambda m: M(k="cost", v=pctv(m), resource="sanity", tags=["sketch"])),
    (r"shadow sanity cost ([+-]\d+)%", lambda m: M(k="cost", v=pctv(m), resource="sanity", tags=["shadow"])),
    (r"sanity cost ([+-]\d+)%", lambda m: M(k="cost", v=pctv(m), resource="sanity")),
    (r"their mana cost ([+-]\d+)%", lambda m: M(k="cost", v=pctv(m), resource="mana", tree="apocrypha")),
    (r"mana cost ([+-]\d+)%", lambda m: M(k="cost", v=pctv(m), resource="mana")),
    # cooldowns
    (r"sketch art cooldowns -(\d+)%", lambda m: M(k="cooldown", v=-pctv(m), tags=["sketch"])),
    (r"temporal art cooldowns -(\d+)%", lambda m: M(k="cooldown", v=-pctv(m), tags=["time"])),
    (r"shadow art cooldowns -(\d+)%", lambda m: M(k="cooldown", v=-pctv(m), tags=["shadow"])),
    (r"offensive spell cooldowns -(\d+)%", lambda m: M(k="cooldown", v=-pctv(m), tags=["spell"], offensive=True)),
    (r"warding art cooldowns -(\d+)%", lambda m: M(k="cooldown", v=-pctv(m), tags=["warding"])),
    (r"all art cooldowns -(\d+)%", lambda m: M(k="cooldown", v=-pctv(m))),
    # cast time
    (r"sketch casting time -(\d+)%", lambda m: M(k="cast_time", v=-pctv(m), tags=["sketch"])),
    (r"casting time -(\d+)%", lambda m: M(k="cast_time", v=-pctv(m))),
    # durations and constructs
    (r"sketch ward and sketch snare duration \+(\d+)%", lambda m: M(k="duration", v=pctv(m), abilities=["evan_sketch_ward", "evan_sketch_snare"])),
    (r"mirror ward duration \+(\d+)%", lambda m: M(k="duration", v=pctv(m), abilities=["sophetia_mirror_ward"])),
    (r"defensive ward duration \+(\d+)%", lambda m: M(k="duration", v=pctv(m), tags=["warding"])),
    (r"construct duration \+(\d+)%", lambda m: M(k="construct_duration", v=pctv(m), tags=["sketch"])),
    (r"sketch construct durability \+(\d+)%", lambda m: M(k="construct_durability", v=pctv(m), tags=["sketch"])),
    (r"sketch damage and construct durability \+(\d+)%",
     lambda m: [("mod", {"k": "damage", "v": pctv(m), "tags": ["sketch"]}), ("mod", {"k": "construct_durability", "v": pctv(m), "tags": ["sketch"]})]),
    # movement
    (r"move(?:ment)? speed ([+-]\d+)%", lambda m: M(k="move_speed", v=pctv(m))),
    (r"dash distance \+(\d+)%", lambda m: M(k="dash_distance", v=pctv(m))),
    (r"dash cooldown -(\d+)%", lambda m: M(k="dash_cooldown", v=-pctv(m))),
    (r"dash invulnerability duration \+(\d+)%", lambda m: M(k="dash_invuln", v=pctv(m))),
    (r"attack speed \+(\d+)%", lambda m: M(k="attack_speed", v=pctv(m))),
    # resources
    (r"natural sanity regen ([+-]\d+)%", lambda m: M(k="sanity_regen", v=pctv(m))),
    (r"natural mana regen ([+-]\d+)%", lambda m: M(k="mana_regen", v=pctv(m))),
    (r"devour healing \+(\d+)% relative to normal amount", lambda m: M(k="devour_heal", v=pctv(m))),
    (r"health-restoring consumable effectiveness \+(\d+)%", lambda m: M(k="heal_items", v=pctv(m))),
    (r"ichor effectiveness \+(\d+)%", lambda m: M(k="ichor_items", v=pctv(m))),
    (r"external sanity loss -(\d+)%", lambda m: M(k="external_sanity_loss", v=-pctv(m))),
    # incoming
    (r"incoming magical damage -(\d+)%", lambda m: M(k="damage_taken", v=-pctv(m), dtype="magical")),
    (r"incoming physical damage -(\d+)%", lambda m: M(k="damage_taken", v=-pctv(m), dtype="physical")),
    (r"incoming damage -(\d+)% while lucid", lambda m: M(k="damage_taken", v=-pctv(m), when={"sanity_state": "lucid"})),
    (r"incoming knockback -(\d+)%", lambda m: M(k="knockback_taken", v=-pctv(m))),
    (r"movement-impairing status duration -(\d+)%", lambda m: M(k="impair_duration", v=-pctv(m))),
]
COMPILED = [(re.compile(rx + r"$", re.I), fn) for rx, fn in RULES]


def parse_bonus(text):
    stats, mods = {}, []
    # "Sketch damage and construct durability +25%" must not split on "and"; split on ";" only
    for part in [p.strip() for p in text.split(";") if p.strip()]:
        for rx, fn in COMPILED:
            m = rx.match(part)
            if m:
                for out in fn(m):
                    if out[0] == "stat":
                        stats[out[1]] = stats.get(out[1], 0) + out[2]
                    else:
                        mods.append(out[1])
                break
        else:
            raise SystemExit(f"unparsed bonus phrase: {part!r} (in {text!r})")
    return stats, mods


# ---------------------------------------------------------------- tables
def tables(md):
    """Yields (heading, rows) for every markdown table, rows as lists of cell strings."""
    heading, rows, out = None, [], []
    for line in md.splitlines():
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            rows.append(cells)
        elif rows:
            out.append((heading, rows))
            rows = []
    if rows:
        out.append((heading, rows))
    return out


SLOT_OF = {"Body equipment": "body", "Hand equipment": "hands", "Footwear": "feet", "Accessories": "accessory"}
UPGRADE_OF = {"Evan": "evan", "Alex": "alex", "Sophetia": "sophetia"}


def approved_catalog():
    md = DOC.read_text(encoding="utf-8")
    items = []
    for heading, rows in tables(md):
        head, body = rows[0], rows[1:]
        h0 = heading.split(" — ")[0]
        if h0 in UPGRADE_OF:   # signature upgrades
            who = UPGRADE_OF[h0]
            for lv, name, bonus in body:
                stats, mods = parse_bonus(bonus)
                items.append({"id": slug(name), "name": name, "kind": "upgrade", "level": int(lv), "bonus_text": bonus,
                              "equip": {"slot": "upgrade", "who": [who], "stats": stats, "mods": mods}})
        elif h0 in SLOT_OF:
            for lv, name, who, bonus, icon in body:
                stats, mods = parse_bonus(bonus)
                items.append({"id": slug(name), "name": name, "kind": "gear", "level": int(lv), "bonus_text": bonus, "icon_type": icon,
                              "equip": {"slot": SLOT_OF[h0], "who": WHO[who], "stats": stats, "mods": mods}})
        elif h0.startswith("Miscellaneous loot"):
            for origin, name, sale, icon in body:
                items.append({"id": slug(name), "name": name, "kind": "valuable", "origin": origin.lower(), "sell": int(sale), "icon_type": icon})
        elif head[:2] == ["Item", "Price ($)"]:
            prices = {}
            for name, price in body:
                prices[name] = price
            items.append({"_prices": prices})
    return items


# ---------------------------------------------------------------- consumables (effects from the approved bullet list)
# Values the document states are approved; values it leaves open are prototype defaults listed in "provisional".
CONSUMABLES = [
    # id, name, price key, icon type, use, provisional fields, description
    ("bandages", "Bandages", "Bandages", "bandages", {"heal_pct": 20, "over_s": 5, "interrupt_on_damage": True}, [],
     "Restores 20% of max HP over 5 seconds. Taking damage interrupts it."),
    ("medical_kit", "Medical Kit", "Medical kit / healing draught", "medical kit", {"heal_pct": 40}, [],
     "Restores 40% of max HP at once."),
    ("healing_draught", "Healing Draught", "Medical kit / healing draught", "draught", {"heal_pct": 40}, [],
     "An Imperial remedy. Restores 40% of max HP at once."),
    ("regeneration_draught", "Regeneration Draught", "Regeneration draught", "draught", {"heal_pct": 60, "over_s": 15}, [],
     "Restores 60% of max HP over 15 seconds. Damage doesn't interrupt it."),
    ("ichor_half_vial", "Ichor (half vial)", "Half ichor vial", "ichor half vial", {"sanity": 25}, [],
     "Quickly restores 25 Sanity."),
    ("ichor_vial", "Ichor vial", "Full ichor vial", "ichor vial", {"sanity": 50}, [],
     "Quickly restores 50 Sanity."),
    ("refined_ichor", "Refined Ichor", "Refined ichor", "ichor vial", {"sanity": 75}, [],
     "Restores 75 Sanity."),
    ("ichor_stabilizer", "Ichor Stabilizer", "Ichor stabilizer", "ichor vial",
     {"buff": {"id": "ichor_stabilizer", "duration_s": 30, "mods": [{"k": "sanity_regen", "v": 50}]}}, ["use.buff.mods"],
     "Raises natural Sanity regeneration for 30 seconds."),
    ("lesser_mana_draught", "Lesser Mana Draught", "Lesser Mana draught", "draught", {"mana_pct": 25}, [],
     "Restores 25% of max Mana."),
    ("greater_mana_draught", "Greater Mana Draught", "Greater Mana draught", "draught", {"mana_pct": 50}, [],
     "Restores 50% of max Mana."),
    ("clarity_elixir", "Clarity Elixir", "Clarity elixir", "elixir",
     {"buff": {"id": "clarity_elixir", "duration_s": 30, "mods": [{"k": "cost", "v": -25, "resource": "mana"}]}}, [],
     "Spells cost 25% less Mana for 30 seconds."),
    ("coffee", "Coffee", "Coffee", "coffee",
     {"buff": {"id": "coffee", "duration_s": 60, "mods": [{"k": "dash_cooldown", "v": -15}]}}, ["use.buff"],
     "Shorter dash recovery for a minute. (Prototype effect: the final coffee behaviour waits on movement mechanics.)"),
    ("energy_drink", "Energy Drink", "Energy drink", "energy drink",
     {"buff": {"id": "energy_drink", "duration_s": 60, "mods": [{"k": "move_speed", "v": 15, "uncapped": True}]}}, ["use.buff.duration_s"],
     "+15% movement speed for a while."),
    ("snack", "Snack", "Snack", "snack", {"heal_pct": 10}, [], "Restores 10% of max HP."),
    ("prepared_meal", "Prepared Meal", "Prepared meal", "meal",
     {"buff": {"id": "prepared_meal", "duration_s": 300, "mods": [{"k": "max_hp", "v": 15}]}}, [],
     "+15% max HP for 5 minutes of active play."),
    ("antidote", "Antidote", "Ordinary status remedies", "medicine bottle", {"cure": ["poison"]}, [], "Removes poison."),
    ("burn_salve", "Burn Salve", "Ordinary status remedies", "medicine bottle", {"cure": ["burning"]}, [], "Removes burning."),
    ("coagulant", "Coagulant", "Ordinary status remedies", "medicine bottle", {"cure": ["bleeding"]}, [], "Removes bleeding."),
    ("purification_draught", "Purification Draught", "Purification draught", "draught", {"cure": ["magical_debuff"]}, [],
     "Removes conventional magical debuffs. Doesn't end a Breakdown."),
    ("strength_elixir", "Strength Elixir", "Combat enhancement elixirs", "elixir",
     {"buff": {"id": "strength_elixir", "duration_s": 30, "mods": [{"k": "damage", "v": 20, "scope": "any", "dtype": "physical"}]}}, [],
     "+20% physical damage for 30 seconds."),
    ("warding_elixir", "Warding Elixir", "Combat enhancement elixirs", "elixir",
     {"buff": {"id": "warding_elixir", "duration_s": 30, "mods": [{"k": "damage_taken", "v": -20}]}}, [],
     "-20% incoming damage for 30 seconds."),
    ("arcane_elixir", "Arcane Elixir", "Combat enhancement elixirs", "elixir",
     {"buff": {"id": "arcane_elixir", "duration_s": 30, "mods": [{"k": "damage", "v": 20, "scope": "any", "dtype": "magical"}]}}, [],
     "+20% magical damage for 30 seconds."),
    ("swiftness_elixir", "Swiftness Elixir", "Combat enhancement elixirs", "elixir",
     {"buff": {"id": "swiftness_elixir", "duration_s": 30, "mods": [{"k": "move_speed", "v": 20, "uncapped": True}]}}, [],
     "+20% movement speed for 30 seconds."),
    ("fragmentation_grenade", "Fragmentation Grenade", "Fragmentation grenade", "grenade",
     {"grenade": {"type": "fragmentation", "range_tiles": 4, "radius_tiles": 1.5, "delay_s": 0.6, "multiplier": 1.6, "damage_type": "physical", "stagger_s": 0.4, "knockback": 140}},
     ["use.grenade"], "Thrown. Physical damage in an area."),
    ("smoke_grenade", "Smoke Grenade", "Smoke grenade", "grenade",
     {"grenade": {"type": "smoke", "range_tiles": 4, "radius_tiles": 2, "delay_s": 0.5, "blind_s": 4}},
     ["use.grenade"], "Thrown. Enemies caught in the smoke lose track of their target."),
    ("aether_grenade", "Aether Grenade", "Aether grenade", "grenade",
     {"grenade": {"type": "aether", "range_tiles": 4, "radius_tiles": 1.75, "delay_s": 0.6, "multiplier": 1.8, "damage_type": "spell", "stagger_s": 0.5, "knockback": 100}},
     ["use.grenade"], "Thrown. Magical damage in an area. (Proposed effect, not yet approved in detail.)"),
    ("alcohol", "Liquor", "Alcohol", "bottle",
     {"who": ["alex"], "buff": {"id": "alcohol", "duration_s": 45, "mods": [{"k": "sanity_regen", "v": 50}, {"k": "damage", "v": -15, "scope": "any"}],
                                "then": {"id": "alcohol_rebound", "duration_s": 45, "mods": [{"k": "sanity_regen", "v": -30}]}}},
     ["use.buff", "price"],
     "Takes the edge off for a while, then worse. (Prototype values; exact effects open.)"),
]

PERSONAL = [
    ("personal_evan_sketchpad", "Sketchpad", "evan", "sketchpad", "Evan's sketchpad. He never goes anywhere without it."),
    ("personal_alex_skateboard", "Skateboard", "alex", "skateboard", "Alex's skateboard, stickers and all."),
    ("personal_sophetia_sun_ring", "Sun Ring", "sophetia", "sun ring", "Sophetia's Sun Ring, the focus of her Light magick."),
]


def price_of(table, key):
    v = table[key]
    if "–" in v or "-" in v:   # "5–15": a band; the item takes the low end as a provisional price
        lo = int(re.split(r"[–-]", v)[0])
        return lo, True
    return int(v), False


def build():
    cat = approved_catalog()
    prices = next(x["_prices"] for x in cat if "_prices" in x)
    out = {}
    for it in cat:
        if "_prices" in it:
            continue
        rec = {"_notes": HEADER, "format": "shadows2d.item/3", "id": it["id"], "name": it["name"], "kind": it["kind"]}
        prov = []
        if it["kind"] in ("gear", "upgrade"):
            rec["description"] = it["bonus_text"] if it["bonus_text"].lower() != "none" else "No bonus. A starting set."
            rec["level"] = it["level"]
            rec["price"] = band_price(it["level"]) if not (it["kind"] == "upgrade" and it["level"] == 1) else 0
            rec["stack"] = False
            if rec["price"]:
                prov.append("price")
            rec["icon"] = "icon_" + slug(it.get("icon_type") or {"evan": "drawing materials", "alex": "sticker", "sophetia": "rune"}[it["equip"]["who"][0]])
            if it["kind"] == "upgrade":
                rec["starter"] = it["level"] == 1
            eq = {"slot": it["equip"]["slot"], "who": it["equip"]["who"]}
            if it["equip"]["stats"]:
                eq["stats"] = it["equip"]["stats"]
            if it["equip"]["mods"]:
                eq["mods"] = it["equip"]["mods"]
            rec["equip"] = eq
        elif it["kind"] == "valuable":
            rec["description"] = f"{it['origin'].capitalize()} salvage. Sells for ${it['sell']}."
            rec["origin"] = it["origin"]
            rec["sell"] = it["sell"]
            rec["stack"] = True
            rec["icon"] = "icon_" + slug(it["icon_type"])
        out[rec["id"]] = rec
    for cid, name, pkey, icon, use, prov, desc in CONSUMABLES:
        p, band = price_of(prices, pkey)
        rec = {"_notes": HEADER, "format": "shadows2d.item/3", "id": cid, "name": name, "kind": "consumable", "description": desc,
               "price": p, "stack": True, "icon": "icon_" + slug(icon), "use": use}
        if band or prov:
            rec["provisional"] = sorted(set(prov + (["price"] if band else [])))
        out[cid] = rec
    for pid, name, who, icon, desc in PERSONAL:
        out[pid] = {"_notes": HEADER, "format": "shadows2d.item/3", "id": pid, "name": name, "kind": "personal", "description": desc,
                    "who": [who], "stack": False, "icon": "icon_" + slug(icon)}
    for rec in out.values():
        if rec["kind"] in ("gear", "upgrade") and rec.get("price"):
            rec["provisional"] = ["price"]
    return out


APPROVED = {"gear": ["name", "kind", "level", "equip"], "upgrade": ["name", "kind", "level", "equip", "starter"],
            "valuable": ["name", "kind", "sell", "origin"], "consumable": ["name", "kind", "price", "use"], "personal": ["kind", "who"]}


def strip_prov(rec, gen):
    """Fields marked provisional in the generated record are not compared."""
    out = {}
    for k in APPROVED[gen["kind"]]:
        if k in gen.get("provisional", []):
            continue
        v = rec.get(k)
        if k == "use":   # nested provisional paths, e.g. use.buff.mods
            v = json.loads(json.dumps(v))
            for path in gen.get("provisional", []):
                if path.startswith("use."):
                    cur, keys = v, path.split(".")[1:]
                    for kk in keys[:-1]:
                        cur = cur.get(kk, {}) if isinstance(cur, dict) else {}
                    if isinstance(cur, dict):
                        cur.pop(keys[-1], None)
        out[k] = v
    return out


def main():
    write = "--write" in sys.argv
    gen = build()
    drift = []
    for iid, rec in sorted(gen.items()):
        path = OUT / f"{iid}.item.json"
        if write:
            old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            if old and old.get("format") == "shadows2d.item/3":   # keep tuned provisional values
                for k in rec.get("provisional", []):
                    if "." not in k and k in old:
                        rec[k] = old[k]
            if old.get("icon") and "TODO" not in old["icon"]:   # an existing icon (e.g. item_ichor_vial art) is kept
                rec["icon"] = old["icon"]
            path.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            continue
        if not path.exists():
            drift.append(f"missing {path.relative_to(ROOT)}")
            continue
        cur = json.loads(path.read_text(encoding="utf-8"))
        a, b = strip_prov(cur, rec), strip_prov(rec, rec)
        if a != b:
            drift.append(f"{iid}: content {a} != approved {b}")
    counts = {}
    for r in gen.values():
        counts[r["kind"]] = counts.get(r["kind"], 0) + 1
    print("Book One catalog:", ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    if write:
        print(f"Wrote {len(gen)} item files.")
        return 0
    for d in drift:
        print("  DRIFT:", d)
    print("OK" if not drift else f"{len(drift)} difference(s) from the approved catalog")
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
