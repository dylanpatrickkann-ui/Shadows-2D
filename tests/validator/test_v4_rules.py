#!/usr/bin/env python3
"""Negative tests for tools/validate.py's v4 rules.

Copies tools/ and content/ to a temp dir, applies one breaking mutation at a time, and checks the
validator fails with the expected message. Also checks the untouched copy passes.

Usage:  python tests/validator/test_v4_rules.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def edit(path, fn):
    d = json.loads(path.read_text())
    fn(d)
    path.write_text(json.dumps(d, indent=2))


L5 = "content/levels/test_level5_systems/test_level5_systems.level.json"

LUT = "content/levels/test_utilities/test_utilities.level.json"
BOSS = "content/enemies/test_boss_foreman.enemy.json"
AIL = "content/levels/test_enemy_ai/test_enemy_ai.level.json"
CASES = [
    ("unknown stolen item", LUT, lambda d: d["rooms"][0]["props"][-1]["steal"].__setitem__("item", "missing"), "unknown steal item"),
    ("broken repair grid", LUT, lambda d: d["rooms"][0]["props"][4]["repair"]["cells"].pop(), "rectangular grid"),
    ("repair endpoint outside grid", LUT, lambda d: d["rooms"][0]["props"][4]["repair"].__setitem__("source", 99), "endpoint out of range"),
    ("invalid circuit connector mask", LUT, lambda d: d["rooms"][0]["props"][4]["repair"]["cells"][0].__setitem__("mask", 16), "prop_repair/1"),
    ("unknown glyph symbol", LUT, lambda d: d["rooms"][0]["props"][5]["arcane"]["solution"].__setitem__(0, "missing"), "unknown glyph symbol"),
    ("glyph solution wrong length", LUT, lambda d: d["rooms"][0]["props"][5]["arcane"]["solution"].pop(), "solution length"),
    ("glyph solution changes fixed symbol", LUT, lambda d: d["rooms"][0]["props"][5]["arcane"]["solution"].__setitem__(1, "bind"), "changes a fixed glyph"),
    ("missing glyph solution", LUT, lambda d: d["rooms"][0]["props"][5]["arcane"].pop("solution"), "supplied together"),
    ("telepathy with missing dialogue", LUT, lambda d: d["rooms"][0]["npcs"][0]["telepathy"].__setitem__("dialogue", "missing"), "unknown utility dialogue"),
    ("zero telepathy window", LUT, lambda d: d["rooms"][0]["npcs"][0]["telepathy"].__setitem__("window_fraction", 0), "npc_telepathy/1"),
    ("invalid charm challenge", LUT, lambda d: d["rooms"][0]["npcs"][0]["charm"].__setitem__("difficulty", 7), "npc_charm/1"),
    ("untagged telekinesis object", LUT, lambda d: d["rooms"][0]["props"][0].__setitem__("tags", []), "missing telekinesis tag"),
    ("unknown throw target", LUT, lambda d: d["rooms"][0]["props"][0]["telekinesis"].__setitem__("target", "missing"), "unknown encounter target"),
    ("invalid strength mode", LUT, lambda d: d["rooms"][0]["props"][2]["strength"].__setitem__("mode", "fly"), "prop_strength/1"),

    ("char with 2 trees", "content/characters/evan.char.json", lambda d: d["trees"].pop(), "exactly 3 trees"),
    # Book One reviewed combat roster rules
    ("grant offered as an Art choice", "content/abilities/shadow_strike.ability.json", lambda d: d["unlock"].__setitem__("art", True), "must not be offered as an Art choice"),
    ("modifier owner cannot use its base", "content/abilities/alex_seeking_bolt.ability.json", lambda d: d.__setitem__("owner", ["alex", "gretta"]), "can't use base"),
    ("story grant with unknown flag", "content/characters/evan.char.json", lambda d: d["story_grants"][1].__setitem__("flag", "no_such_flag"), "is not in content/flags.json"),
    ("story grant names an optional node", "content/characters/evan.char.json", lambda d: d["story_grants"][0]["abilities"].append("evan_shadow_lance"), "is an optional (Art choice) node"),
    ("utility sold as an Art choice", "content/abilities/evan_sketch_creation.ability.json", lambda d: (d.__setitem__("acquisition", "art_choice"), d["unlock"].__setitem__("art", True)), "can't be bought with an Art choice"),
    ("grant without a story grant", "content/characters/alex.char.json", lambda d: d["story_grants"].pop(), "grant has no story_grants entry"),
    ("char lists another's tree", "content/characters/evan.char.json",
     lambda d: d["trees"].__setitem__(1, "alex_time"), "owned by 'alex'"),
    ("warlock with one utility", "content/characters/alex.char.json", lambda d: d["utilities"].pop(), "2 innate utilities"),
    ("warlock without Art gate", "content/characters/alex.char.json", lambda d: d.pop("art_requires_flag"), "art_requires_flag"),
    ("Art gate flag undeclared", "content/characters/alex.char.json",
     lambda d: d.__setitem__("art_requires_flag", "no_such_flag"), "unknown flag 'no_such_flag'"),
    ("modifier of a modifier", "content/abilities/shadow_blade.ability.json",
     lambda d: d.__setitem__("modifies", "shadow_claw"), "modifies another modifier"),
    ("ability in no tree", "content/trees/evan_eldritch.tree.json", lambda d: d["nodes"].clear(), "not placed in any tree"),
    ("tree node not usable by owner", "content/trees/evan_eldritch.tree.json",
     lambda d: d["nodes"].append("devour"), "isn't usable by 'evan'"),
    ("cap above ceiling", "content/campaigns/book_one.campaign.json",
     lambda d: d.__setitem__("level_cap", 60), "level_cap above design_ceiling"),
    ("six slots is locked", "content/rules/mechanics.rules.json",
     lambda d: d["loadout"].__setitem__("active_slots", 8), "schema shadows2d.rules/1"),
    ("open_values names a missing key", "content/rules/mechanics.rules.json",
     lambda d: d["hp_regen"]["open_values"].append("nope"), "'nope' is not a key here"),
    ("bad grade", "content/characters/rose.char.json",
     lambda d: d["stats"]["agility"].__setitem__("grade", "Z"), "schema shadows2d.character/2"),
    ("class name shown in-game", "content/classes/wizard.class.json",
     lambda d: d.__setitem__("in_game_name", "Wizard"), "schema shadows2d.class/1"),
    # animated background layers + perception (design/rules/animated-backgrounds-and-perception.md)
    ("layer mask not declared", L5, lambda d: d["rooms"][0]["background"][2]["motion"].__setitem__("mask", "nowhere"), "not in background_motion.masks"),
    ("layer with zero tile size", L5, lambda d: d["rooms"][0]["background"][2]["size"].__setitem__("w", 0), "positive size"),
    ("non-numeric travel factor", L5, lambda d: d["rooms"][0]["background"][3]["motion"].__setitem__("travel_factor", "fast"), "background_layer_motion/1"),
    ("mask rect with negative height", L5, lambda d: d["rooms"][0]["background_motion"]["masks"]["windows"][0].__setitem__("h", -5), "room_background_motion/1"),
    ("unknown perception cue", L5, lambda d: d["rooms"][1]["triggers"][0]["effects"][0]["script"].__setitem__(3, {"perception": {"cue": "no_such_cue"}}), "unknown cue 'no_such_cue'"),
    ("cue intensity above 1", L5, lambda d: d["rooms"][1]["triggers"][0]["effects"][0]["script"].__setitem__(3, {"perception": {"cue": "study_thinning", "intensity": 3}}), "intensity must be 0..1"),
    ("negative fade duration", L5, lambda d: d["rooms"][1]["triggers"][0]["effects"][0]["script"].__setitem__(3, {"fade": {"to": 1, "duration": -1}}), "duration >= 0"),
    ("intrusion on an unknown npc", L5, lambda d: d["rooms"][1]["triggers"][0]["effects"][0]["script"].__setitem__(3, {"intrusion": {"kind": "eye_glow", "npc": "ghost"}}), "unknown npc 'ghost'"),
    ("unknown perception channel", "content/rules/perception.presentation.json",
     lambda d: d["cues"]["study_thinning"]["channels"].__setitem__("bloom", .5), "shadows2d.perception/1"),
    ("channel above 1", "content/rules/perception.presentation.json",
     lambda d: d["profiles"]["fraying"]["channels"].__setitem__("vignette", 1.5), "shadows2d.perception/1"),
    ("profile for a made-up Sanity band", "content/rules/perception.presentation.json",
     lambda d: d["profiles"].__setitem__("unhinged", {"channels": {}}), "is not a Sanity state"),
    ("negative cue attack", "content/rules/perception.presentation.json",
     lambda d: d["cues"]["study_vista"].__setitem__("attack_s", -1), "shadows2d.perception/1"),
    # enemy AI (tools/ai_checks.py, design/rules/enemy-ai.md)
    ("AI: unknown module", BOSS, lambda d: d["ai"]["use"].append("missing_module"), "unknown AI module"),
    ("AI: goto unknown state", BOSS, lambda d: d["ai"]["phases"][1].__setitem__("goto", "nowhere"), "unknown state 'nowhere'"),
    ("AI: phase pool names unknown attack", BOSS, lambda d: d["ai"]["phases"][0]["attacks"].append("kick"), "unknown attack 'kick'"),
    ("AI: unknown move type", BOSS, lambda d: d["ai"]["states"]["stalk"]["move"].__setitem__("type", "teleport_walk"), "unknown move type"),
    ("AI: unknown reaction event", BOSS, lambda d: d["ai"]["reactions"][0].__setitem__("on", "player_dodge"), "unknown event 'player_dodge'"),
    ("AI: unknown condition", BOSS, lambda d: d["ai"]["reactions"][0].__setitem__("if", {"player_near": 50}), "unknown condition 'player_near'"),
    ("AI: unknown action", BOSS, lambda d: d["ai"]["reactions"][0].__setitem__("do", [{"explode": 1}]), "unknown action 'explode'"),
    ("AI: summon unknown enemy", BOSS, lambda d: d["ai"]["states"]["roar"]["on_enter"][1]["spawn"].__setitem__("enemy_type", "ghost"), "unknown enemy_type 'ghost'"),
    ("AI: unthrottled tick reaction", BOSS, lambda d: d["ai"]["reactions"][1].pop("cooldown"), "tick reaction needs"),
    ("AI: hit outside active", BOSS, lambda d: d["ai"]["attacks"]["slam"]["tell"].__setitem__("hit", {"multiplier": 1}), "belong in 'active'"),
    ("AI: unknown anchor in encounter", AIL, lambda d: d["rooms"][1]["encounters"][0].__setitem__("anchors", {}), "anchor 'gantry'"),
    ("AI: unknown wave condition", AIL, lambda d: d["rooms"][0]["encounters"][0]["waves"][1].__setitem__("when", {"enemies_lte": 1}), "unknown encounter condition"),
    ("AI: patch on a legacy enemy", AIL, lambda d: d["rooms"][0]["encounters"][0]["waves"][0]["spawns"].append({"enemy_type": "construct_drone", "pos": {"x": 600, "y": 260}, "boss": True}), "need an enemy with an \"ai\" block"),
    ("AI: bad spawn patch target", AIL, lambda d: d["rooms"][0]["encounters"][0]["waves"][0]["spawns"][1]["ai"]["add_reactions"][0]["do"].__setitem__(1, {"goto": "run_away"}), "unknown state 'run_away'"),
    # Book One item system (tools/item_checks.py, schemas item/3, shop/1, economy/1)
    ("gear for an unknown character", "content/items/athletic_jacket.item.json", lambda d: d["equip"]["who"].append("nobody"), "unknown character 'nobody'"),
    ("upgrade shared by two leads", "content/items/drafting_pencils.item.json", lambda d: d["equip"]["who"].append("alex"), "exactly one lead"),
    ("modifier names an unknown Art", "content/items/architectural_drawing_set.item.json", lambda d: d["equip"]["mods"][0]["abilities"].append("no_such_art"), "unknown ability 'no_such_art'"),
    ("unknown modifier key", "content/items/copper_ring.item.json", lambda d: d["equip"].__setitem__("mods", [{"k": "luck", "v": 5}]), "item/3"),
    ("equipment without a level", "content/items/copper_ring.item.json", lambda d: d.pop("level"), "needs a level requirement"),
    ("valuable without its sale price", "content/items/scrap_metal.item.json", lambda d: d.pop("sell"), "approved sale price"),
    ("shop sells an unknown item", "content/shops/test_pharmacy.shop.json", lambda d: d["stock"].append({"item": "missing"}), "unknown item 'missing'"),
    ("shop sells a key item", "content/shops/test_pharmacy.shop.json", lambda d: d["stock"].append({"item": "staff_pass"}), "can't be sold by a merchant"),
    ("loot drops an unknown item", "content/rules/book_one_items.economy.json", lambda d: d["loot"]["profiles"]["small_drone"]["drops"].append({"item": "missing", "chance": 0.5}), "unknown item 'missing'"),
    ("loot chance above 1", "content/rules/book_one_items.economy.json", lambda d: d["loot"]["profiles"]["small_drone"]["drops"][0].__setitem__("chance", 1.5), "chance must be"),
    ("loot for an unknown enemy", "content/rules/book_one_items.economy.json", lambda d: d["loot"]["enemies"].__setitem__("no_such_enemy", {"profile": "small_drone"}), "unknown enemy 'no_such_enemy'"),
    ("alias shadows a real item", "content/rules/book_one_items.economy.json", lambda d: d["aliases"].__setitem__("bandages", "medical_kit"), "also a real item id"),
    ("open_shop to an unknown shop", LUT, lambda d: d["rooms"][0].setdefault("triggers", []).append({"id": "probe_shop", "area": {"x": 0, "y": 200, "w": 10, "h": 10}, "effects": [{"open_shop": "no_such_shop"}]}), "unknown shop 'no_such_shop'"),
]




def run(tmp):
    r = subprocess.run([sys.executable, str(tmp / "tools" / "validate.py"), "--strict"], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    fails = 0
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "repo"
        for sub in ("tools", "content"):
            shutil.copytree(ROOT / sub, base / sub)
        # validate.py also reads atlas metadata (frame keys) and art registries: copy the JSON, not the images
        for f in list((ROOT / "art").glob("*.json")) + list((ROOT / "art" / "atlases").rglob("*.json")):
            (base / f.relative_to(ROOT)).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, base / f.relative_to(ROOT))
        code, out = run(base)
        sys.path.insert(0, str(ROOT / "tools"))
        from ai_checks import engine_vocab_mismatches
        mm = engine_vocab_mismatches((ROOT / "engine/prototype/index.code.html").read_text(encoding="utf-8"))
        print(("PASS" if not mm else "FAIL") + "  enemy AI vocabularies match the engine (tools/ai_checks.py)" + "".join("\n    " + x for x in mm))
        fails += bool(mm)
        print(("PASS" if code == 0 else "FAIL") + "  untouched content validates")
        fails += code != 0
        for name, rel, fn, expect in CASES:
            case = Path(td) / name.replace(" ", "_").replace("'", "")
            shutil.copytree(base, case)
            edit(case / rel, fn)
            code, out = run(case)
            ok = code != 0 and expect in out
            fails += not ok
            print(("PASS" if ok else "FAIL") + f"  rejects: {name}" + ("" if ok else f"\n{out}"))
    print("OK" if not fails else f"{fails} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

