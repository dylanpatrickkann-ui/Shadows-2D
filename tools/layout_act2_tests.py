#!/usr/bin/env python3
"""Generates content/levels/test_act2_systems/: the mechanical test arenas for the Act II gameplay foundations
(design/rules/act2-systems.md). NOT campaign content: no canon, no story placement, no approved balance. Scenery is lifted from
the approved Imperial, settlement and wilderness validation rooms (non-solid, back row only); people use approved sheets where
one exists; everything else is a labelled placeholder. Each arena is one room, started from Testing -> "Act II systems", with
exactly the story powers its scene would have (GDD section 6). Arenas for later grants say so in their label.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from act2.lib import two_bandits  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = ROOT / "content/levels/test_act2_systems"
TOP, BOT = 236, 340
SRC = {}
for f in ("test_imperial", "test_settlement", "test_wilderness"):
    for r in json.loads((ROOT / f"content/levels/{f}/{f}.level.json").read_text(encoding="utf-8"))["rooms"]:
        SRC[r["id"]] = r


def scenery(src, rid, w):
    s = SRC[src]
    out = {k: json.loads(json.dumps(s[k])) for k in ("style", "background", "background_motion", "ambient") if k in s}
    keep = []
    for p in s["props"]:
        if p["pos"].get("y", 0) > 240 or p["pos"].get("x", 0) > w + 80 or p.get("top"):
            continue
        q = {k: v for k, v in p.items() if k not in ("solid", "height", "footprint", "blocks_drone", "examine", "states", "if", "tags", "telekinesis")}
        keep.append({**json.loads(json.dumps(q)), "id": f"{rid}_{p['id']}", "solid": False})
    out["props"] = keep
    return out


def area(x, y, w, h):
    return {"x": x, "y": y, "w": w, "h": h}


FULL = lambda x, w: area(x, TOP, w, BOT - TOP)


def room(rid, name, src, w=960, start=(70, 300), **k):
    S = scenery(src, rid, w)
    props = S.pop("props") + k.pop("props", [])
    spawns = {"start": {"x": start[0], "y": start[1]}, **k.pop("spawns", {})}
    return {"id": rid, "name": name, "size": {"w": w, "h": 360}, "floor": {"top": 190, "bottom": BOT, "walk_top": TOP + 6},
            "camera": {"mode": "follow", "zoom": 1, "outside_fill": "#0d0c10"}, "spawns": spawns, **S, "props": props, "exits": k.pop("exits", []),
            "notes": "Mechanical test arena (tools/layout_act2_tests.py). Not campaign content.", **k}


def ph(pid, x, y, label, **k):
    return {"id": pid, "sprite": "placeholder", "placeholder_box": True, "label": label, "pos": {"x": x, "y": y}, "solid": k.pop("solid", False), **k}


def crate(pid, x, y, target=None, **k):
    return ph(pid, x, y, "loose crate (TK)", tags=["telekinesis"], telekinesis={**({"target": target} if target else {}), **k})


def npc(nid, ch, name, x, y, face="right", anim="idle", **k):
    return {"id": nid, "character": ch, "name": name, "pos": {"x": x, "y": y}, "facing": face, "anim": anim, **k}


def spawn(k, x, y, sid=None, **o):
    return {**({"id": sid} if sid else {}), "enemy_type": k, "pos": {"x": x, "y": y}, **o}


def enc(eid, spawns, **k):
    waves = k.pop("waves", None) or [{"spawns": spawns}]
    two_bandits([f for w in waves for f in w["spawns"]])
    return {"id": eid, "lock_room": True, "waves": waves, "persistence": k.pop("persistence", "repeatable"), **k}


def go(x, eid, *fx, **k):
    return {"id": f"go_{eid}", "area": FULL(x, 40), "once": True, "effects": [*fx, {"start_encounter": eid}], **k}


def say(t):
    return {"bark": {"speaker": "narrator", "text": t}}


CP = {"id": "cp", "area": FULL(40, 60), "once": True, "effects": [{"checkpoint": True}]}
TABLE = {"use": ["faction_table"]}
EV, AL = ["awakening_evan"], ["awakening_alex", "power_telepathy_send_alex", "power_chronokinesis_alex"]
EV2 = EV + ["power_telepathy_evan", "power_precognition_evan"]
AL2 = AL + ["power_devour_alex"]
R, A, D = [], {}, {}


def arena(rid, label, hero, flags, goal, **k):
    A[rid.removeprefix("a2_")] = {"room": rid, "label": label, "hero": hero, "flags": flags, "goal": goal, **k}


# ---------------------------------------------------------------- Evan
arena("a2_precog", "Evan: Precognition and hazards", "evan", EV2, "Q: Precognition. The pencil shows what is about to happen.", toggles=["precognition"])
R.append(room("a2_precog", "Test: Precognition", "imp_abandoned", 1200, triggers=[CP, go(820, "precog_archers")],
              hazards=[{"id": "vent", "kind": "steam", "area": area(230, TOP, 60, 104), "cycle": {"period_s": 3, "warn_s": .5, "active_s": .8}, "damage_fraction": .08, "status": "burning"},
                       {"id": "beam", "kind": "falling", "area": area(400, 250, 80, 70), "trigger": "enter", "warn_s": .9, "active_s": .3, "once": True, "damage_fraction": .15, "stagger_s": .5, "shake": 4},
                       {"id": "arc", "kind": "electric", "area": area(600, TOP, 50, 104), "cycle": {"period_s": 2.4, "warn_s": .4, "active_s": .7, "phase_s": 1.1}, "damage_fraction": .08, "status": "electrified"}],
              drills=[{"id": "foreseen", "title": "Read and move", "steps": [{"kind": "evade", "n": 3, "foreseen": True}], "on_done": [{"set_flag": "test_a2_evades"}, say("Three read, three avoided.")]}],
              encounters=[enc("precog_archers", [spawn("archer", 1080, 262), spawn("archer", 1120, 320)], on_clear=[{"drill": "stop"}], reactions=[{"on": "start", "do": [{"drill": "foreseen"}]}])]))

arena("a2_spar", "Evan: training and sparring", "evan", EV2, "Practise with the pebbles (Q, then J as one arrives), then step up to spar.", toggles=["precognition"])
R.append(room("a2_spar", "Test: training ground", "imp_ostet_camp", 960, triggers=[CP, go(330, "pebble_drill"), {"id": "go_spar", "area": FULL(560, 40), "once": False, "if": {"flag": "test_a2_drilled"}, "effects": [{"start_encounter": "spar"}]}],
              drills=[{"id": "pebbles", "title": "Blindfold", "blindfold": True, "steps": [{"kind": "deflect", "n": 2}, {"kind": "evade", "n": 2}], "on_done": [{"set_flag": "test_a2_drilled"}, {"encounter": {"clear": "a2_spar/pebble_drill"}}, say("Again tomorrow. Step up when you're ready to spar.")]}],
              encounters=[enc("pebble_drill", [spawn("test_tutor", 640, 290, "tutor", ai={"start": "stand", "engage": "stand", "fallback": "stand", "attacks": {"slash": None, "thrust": None, "delayed": None}, "states": {"stand": {"move": {"type": "hold"}, "duration": 1.2, "then": "attack:pebble"}}})],
                              resolution={"type": "investigate", "investigation": "drill_done", "trainer": "tutor", "text": "Read the pebbles", "ends": "leave"}, reactions=[{"on": "start", "do": [{"drill": "pebbles"}]}]),
                          enc("spar", [spawn("test_tutor", 760, 290, "tutor", boss={"name": "Sparring tutor (fixture)"})],
                              resolution={"type": "spar", "foe": "tutor", "hp_below": .3, "ends": "stay", "lose_text": "Again. From the start.", "on_resolve": [{"set_flag": "test_a2_sparred"}, say("Enough. Good.")]})]))
R[-1]["drills"][0]["on_done"] = [{"set_flag": "test_a2_drilled"}, {"clue": {"investigation": "drill_done", "id": "drilled"}}, say("Again tomorrow. Step up when you're ready to spar.")]

arena("a2_sketch", "Evan: Sketch (Act III grant)", "evan", EV2 + ["power_sketch_evan"], "U at the gap draws the bridge. 2 ward, 3 snare, 4 falling weight.", learn=["evan_sketch_ward", "evan_sketch_snare", "evan_falling_weight"])
R.append(room("a2_sketch", "Test: Sketch constructs", "set_rural", 1100, triggers=[CP, go(620, "sketch_fight")],
              colliders=[{"id": "gap", "x": 330, "y": TOP - 6, "w": 90, "d": 112, "h": 80, "art": "invisible", "if": {"not_flag": "test_a2_bridge"}}],
              hazards=[{"id": "gap_mark", "kind": "collapse", "area": area(330, TOP, 90, 104), "trigger": "flag:test_a2_never", "warn_s": 1, "damage_fraction": 0, "if": {"not_flag": "test_a2_bridge"}}],
              props=[ph("bridge_site", 300, 290, "broken footbridge (U: draw)", sketch={"construct": "bridge", "effects": [{"set_flag": "test_a2_bridge"}]})],
              encounters=[enc("sketch_fight", [spawn("archer", 960, 260), spawn("swordsman", 900, 310)])]))

arena("a2_mind", "Evan: telepathy and memory dive", "evan", EV2, "U beside the volunteer: read, then follow the thread.")
R.append(room("a2_mind", "Test: telepathy", "set_ardenne", 960, triggers=[CP],
              npcs=[npc("volunteer", "civ_ardenne_02", "Test volunteer", 360, 300, "left", dialogue="test_a2_volunteer", telepathy={"dialogue": "test_a2_thoughts", "memory": "test_telepathy_dive", "window_fraction": .3})]))

arena("a2_casters", "Evan: spellcaster and interrupts", "evan", EV2, "Every cast can be broken: stagger it (third hit, or Shadow Strike).", toggles=["precognition"])
R.append(room("a2_casters", "Test: elementalist", "imp_garrison", 1100, triggers=[CP, go(360, "caster")], encounters=[enc("caster", [spawn("test_battlemage", 860, 290, "mage", boss={"name": "Elementalist (fixture)"})])]))

arena("a2_rider", "Evan: two-phase boss", "evan", EV2, "Phase two starts when the rider loses the mount.", toggles=["precognition"])
R.append(room("a2_rider", "Test: mounted, then on foot", "wild_clearing", 1200, triggers=[CP, go(340, "rider")], encounters=[enc("rider", [spawn("test_rider", 900, 290, "rider", boss={"name": "Mounted knight (fixture)"})], persistence="permanent", rewards=[{"set_flag": "test_a2_rider_paid"}])]))

arena("a2_kindred", "Evan: Mist creatures and kinship", "evan", EV2, "They ignore a warlock until he strikes. The far one obeys no one.")
R.append(room("a2_kindred", "Test: kindred", "wild_clearing", 1200, triggers=[CP, {"id": "populate", "area": FULL(200, 40), "once": True, "effects": [{"start_encounter": "kin"}]}, {"id": "order", "area": FULL(560, 30), "once": True, "effects": [{"mist_command": {"order": "retreat"}}, say("They draw back.")]}],
              mist=[{"id": "bank", "area": FULL(420, 500), "status": ["dread"]}],
              encounters=[enc("kin", [spawn("beyond_crawler", 520, 270, "kin_a"), spawn("skitterer", 600, 320, "kin_b"), spawn("maw", 900, 290, "wild", ai={"defies_warlocks": True, "disposition": {"rules": {"warlock_kin": None}}})], ambient=True, lock_room=False)]))

# ---------------------------------------------------------------- Alex
arena("a2_shadowstep", "Alex: Shadow Step and Chronokinesis", "alex", AL, "1-2: Shadow Strike, Shadow Step. 3: Temporal Drag. Step over the low wall.", learn=["alex_temporal_drag", "alex_ambush"])
R.append(room("a2_shadowstep", "Test: Shadow Step", "imp_abandoned", 1100, triggers=[CP, go(560, "step_fight")],
              colliders=[{"id": "low_wall", "x": 300, "y": TOP - 6, "w": 26, "d": 112, "h": 44, "art": "invisible"}],
              props=[ph("low_wall_art", 313, 300, "low wall (Shadow Step)")],
              hazards=[{"id": "press", "kind": "falling", "area": area(420, TOP, 60, 104), "cycle": {"period_s": 2.2, "warn_s": .5, "active_s": .5}, "damage_fraction": .12, "stagger_s": .4}],
              encounters=[enc("step_fight", [spawn("swordsman", 860, 270), spawn("spearman", 920, 320)])]))

arena("a2_timestop", "Alex: Time Stop (Act III grant)", "alex", AL2 + ["power_time_stop_alex"], "Stop time to cross: the traps wait too.")
R.append(room("a2_timestop", "Test: Time Stop and traps", "imp_garrison", 1000, triggers=[CP],
              hazards=[{"id": f"arc{i}", "kind": "electric", "area": area(300 + 90 * i, TOP, 70, 104), "cycle": {"period_s": 1.1, "warn_s": .2, "active_s": .8, "phase_s": .25 * i}, "damage_fraction": .1, "status": "electrified"} for i in range(4)]))

arena("a2_devour", "Alex: Devour and its price", "alex", AL, "The leader falls first. Then six are left. Q: Devour.")
R.append(room("a2_devour", "Test: Devour", "wild_clearing", 1200, triggers=[CP, go(330, "seven")],
              npcs=[npc("rose", "rose", "Rose", 60, 280)],
              encounters=[enc("seven", [spawn("brigand", 560, 290, "leader", devour_memory="test_bandit_memory", start_state="idle"), *[spawn("bandit", 700 + 70 * i, 262 + 26 * i) for i in range(3)], spawn("highwayman", 960, 268), spawn("highwayman", 1000, 322), spawn("poacher", 1100, 290)],
                              persistence="once", reactions=[{"on": "start", "do": [{"set_flag": "power_devour_alex"}, {"devour": "leader"}, say("Something in him opens its mouth.")]}])]))

arena("a2_sense", "Alex: mind sweep and tracking", "alex", AL2 + ["power_pull_alex"], "Hold V to feel for minds. The red marks are a trail; the arrow is the pull.")
R.append(room("a2_sense", "Test: mind sweep", "wild_clearing", 1200, triggers=[CP], exits=[{"id": "on", "kind": "edge", "area": FULL(1190, 10), "to_room": "a2_pull", "to_spawn": "start"}],
              minds=[{"id": "someone", "kind": "human", "pos": {"x": 420, "y": 262}, "effects": [say("Someone. Cold, and trying to be quiet.")]}, {"id": "warlock", "kind": "warlock", "pos": {"x": 700, "y": 250}, "effects": [{"set_flag": "test_a2_sensed"}]},
                     {"id": "wall", "kind": "repel", "pos": {"x": 1100, "y": 262}}],
              trails=[{"id": "tracks", "points": [{"x": 260, "y": 310}, {"x": 420, "y": 324}, {"x": 600, "y": 300}, {"x": 780, "y": 318}], "effects": [{"set_flag": "test_a2_trail"}, say("It went this way.")]}]))
R.append(room("a2_pull", "Test: the pull, next room", "set_rural", 1100, markers={"goal": {"x": 940, "y": 290}}, exits=[{"id": "back", "kind": "edge", "area": FULL(0, 10), "to_room": "a2_sense", "to_spawn": "from_pull"}], spawns={}))
R[-2]["spawns"]["from_pull"] = {"x": 1150, "y": 300}

arena("a2_stealth", "Alex: stealth and restraint", "alex", AL2, "Stay in the dark. From behind, hold U and let go in time.")
R.append(room("a2_stealth", "Test: stealth", "imp_garrison", 1200, triggers=[CP],
              npcs=[npc("guard", "haven_enlisted_guard", "Guard", 430, 292, "right", restrain={"effects": [{"set_flag": "test_a2_guard_down"}], "on_late": [{"set_flag": "test_a2_guard_late"}]}),
                    npc("officer", "haven_officer", "Officer", 860, 292, "left")],
              stealth={"watchers": [{"ref": "npc:guard", "turn_s": 5}, {"ref": "npc:officer", "patrol": [720, 1020, 46]}], "hide": [area(250, TOP, 90, 40), area(560, TOP, 110, 40), area(980, 300, 100, 40)], "reset": True}))

arena("a2_ward", "Alex: Chain ward, thrown objects, Rose's shot", "alex", AL2 + ["ally_rose_armed"], "Inside the ring nothing answers. Outside it, a crate is still a crate (U). R: Rose.")
R.append(room("a2_ward", "Test: Chain ward", "set_ardenne", 1200, triggers=[CP, go(380, "ward_pair", {"follower": {"add": "rose", "distance": 60}})],
              npcs=[npc("rose", "rose", "Rose", 40, 282)],
              props=[crate("c1", 420, 262, stagger_s=.6), crate("c2", 470, 326, stagger_s=.6), crate("c3", 300, 268, stagger_s=.6)],
              wards=[{"id": "gate_ward", "kind": "chain", "pos": {"x": 700, "y": 292}, "radius": 60, "disarm": "test_a2_gate_ward_off"}],
              encounters=[enc("ward_pair", [spawn("test_captain", 860, 290, "captain", boss={"name": "Warden (fixture)"}), spawn("chainer_acolyte", 1000, 270, "acolyte")],
                              reactions=[{"on": "enemy_died", "do": [{"set_flag": "test_a2_gate_ward_off"}]}])]))

arena("a2_inquisitor", "Alex: ward keeper, fixed non-lethal end", "alex", AL2, "Lure him out, or fight inside with fists.")
R.append(room("a2_inquisitor", "Test: ward keeper", "set_rural", 1100, triggers=[CP, go(360, "keeper")], props=[crate("k1", 330, 262, stagger_s=.6), crate("k2", 960, 322, stagger_s=.6), crate("k3", 500, 330, stagger_s=.6)],
              encounters=[enc("keeper", [spawn("test_inquisitor", 760, 290, "keeper", boss={"name": "Ward keeper (fixture)"})], persistence="permanent")]))

arena("a2_squad", "Alex: commander and shield line", "alex", AL2, "Break the line and the orders stop meaning anything.")
ORD = {"use": ["takes_orders"]}
R.append(room("a2_squad", "Test: squad", "wild_clearing", 1200, triggers=[CP, go(340, "squad")],
              encounters=[enc("squad", [spawn("test_captain", 880, 290, "captain", boss={"name": "Squad leader (fixture)"}), spawn("swordsman", 780, 264, ai=ORD), spawn("swordsman", 800, 320, ai=ORD), spawn("spearman", 940, 300, ai=ORD), spawn("archer", 1080, 280)])]))

arena("a2_objects", "Alex: breakables, levers, plates, traps", "alex", AL2, "Break, throw, pull from afar, weigh down the plate.")
R.append(room("a2_objects", "Test: combat objects", "imp_abandoned", 1200, triggers=[CP, go(640, "object_fight")],
              props=[ph("box", 200, 300, "weak crate", breakable={"hits": 2, "effects": [{"set_flag": "test_a2_box"}]}),
                     ph("lever", 440, 250, "lever (TK)", tags=["telekinesis"], telekinesis={"activate": True, "effects": [{"set_flag": "test_a2_lever"}, say("A latch lets go somewhere.")]}),
                     ph("stone", 520, 322, "loose stone (TK)", tags=["telekinesis"], telekinesis={"placement": True, "target": "plate_anchor"}), ph("plate_anchor", 600, 300, "pressure plate"),
                     ph("keg_a", 860, 270, "powder keg", breakable={"hits": 1, "explode": {"radius": 90, "damage_fraction": .4, "status": "burning", "stagger_s": .8}}),
                     ph("keg_b", 920, 286, "powder keg", breakable={"hits": 1, "explode": {"radius": 90, "damage_fraction": .4, "status": "burning", "stagger_s": .8}})],
              plates=[{"id": "plate", "area": area(576, 284, 48, 32), "on_press": [{"set_flag": "test_a2_plate"}], "on_release": [{"clear_flag": "test_a2_plate"}]}],
              hazards=[{"id": "gas", "kind": "toxic", "area": area(700, TOP, 60, 104), "cycle": {"period_s": 4, "warn_s": .8, "active_s": 1.6}, "status": "poisoned", "hits": ["hero", "enemies"], "disarm": "test_a2_lever"}],
              encounters=[enc("object_fight", [spawn("bandit", 880, 290), spawn("bandit", 920, 262), spawn("brigand", 990, 310)])]))

arena("a2_escape", "Alex: escape against the clock", "alex", AL2, "Don't fight them. Get out.")
R.append(room("a2_escape", "Test: escape", "wild_clearing", 1400, triggers=[CP, go(200, "escape")],
              encounters=[enc("escape", [], waves=[{"spawns": [spawn("wolf", 520, 270, ai={"use": ["pack_hunter"], "disposition": None}), spawn("bandit", 700, 310), spawn("bandit", 820, 264)]}, {"when": {"elapsed_gte": 8}, "spawns": [spawn("bandit", 240, 300), spawn("bandit", 180, 270)]}],
                              resolution={"type": "escape", "area": FULL(1300, 100), "fail_after": 45, "text": "Reach the far side", "on_resolve": [{"set_flag": "test_a2_escaped"}]})]))

# ---------------------------------------------------------------- Sophetia
SO = {"hero_sprite": "sophetia_standin"}
LIGHT = ["sophetia_light_lance", "sophetia_prism_beads", "sophetia_aegis", "sophetia_mirror_ward", "sophetia_sanctuary", "sophetia_eclipse"]
arena("a2_light", "Sophetia: light magic gallery", "sophetia", [], "1 Lance, 2 Beads, 3 Aegis, 4 Mirror, 5 Sanctuary, 6 Eclipse.", learn=LIGHT)
R.append(room("a2_light", "Test: light", "set_ardenne", 1100, triggers=[CP, {"id": "pop", "area": FULL(110, 30), "once": True, "effects": [{"start_encounter": "dummies"}]}], **SO,
              encounters=[enc("dummies", [spawn("test_dummy", 420, 280), spawn("test_dummy", 560, 316), spawn("test_dummy", 700, 266)], ambient=True, lock_room=False)]))

arena("a2_shade", "Sophetia: false images and white light", "sophetia", [], "The broken outline is the lie. Light holds the real one still.", learn=["sophetia_light_lance", "sophetia_aegis"])
R.append(room("a2_shade", "Test: false images", "imp_abandoned", 1100, triggers=[CP, go(340, "shade")], **SO, encounters=[enc("shade", [spawn("test_shade", 760, 290, "shade", boss={"name": "Displaced shape (fixture)"})])]))

arena("a2_flyer", "Sophetia: air and ground construct", "sophetia", [], "Cannon and bombs from above; claws below. Stagger opens it.", learn=LIGHT)
R.append(room("a2_flyer", "Test: Warhawk pattern", "imp_garrison", 1200, triggers=[CP, go(340, "hawk")], **SO, encounters=[enc("hawk", [spawn("test_warhawk", 800, 280, "hawk", boss={"name": "Air / ground construct (fixture)"})], persistence="permanent")]))

arena("a2_protect", "Sophetia: protect, with Imperial allies", "sophetia", [], "Stand between them. Sanctuary (2) helps the people inside it.", learn=["sophetia_light_lance", "sophetia_sanctuary"])
R.append(room("a2_protect", "Test: protect", "imp_refugee_road", 1300, triggers=[CP, go(360, "hold_line")], **SO,
              npcs=[npc("refugee_a", "civ_ardenne_04", "Refugee", 560, 290, faction="civilian"), npc("refugee_b", "civ_ardenne_07", "Refugee", 600, 312, "left", faction="civilian")],
              encounters=[enc("hold_line", [], waves=[{"spawns": [spawn("beyond_crawler", 1100, 280, ai={"use": ["faction_table"], "targeting": {"prefer": "npc"}}), spawn("beyond_crawler", 1160, 320, ai=TABLE), spawn("swordsman", 660, 270, "ally_a", ai=TABLE), spawn("spearman", 690, 322, "ally_b", ai=TABLE)]}],
                              resolution={"type": "protect", "npcs": ["refugee_a", "refugee_b"], "seconds": 30, "text": "Keep the refugees safe", "fail_text": "They were too close. Again.", "on_resolve": [{"set_flag": "test_a2_protected"}]})]))

arena("a2_escort", "Sophetia: escort refugees", "sophetia", [], "Lead them to the wagons. They follow you; they wait if you say so (E).", learn=["sophetia_light_lance", "sophetia_sanctuary"])
R.append(room("a2_escort", "Test: escort", "imp_refugee_road", 1500, triggers=[CP, go(200, "road", {"follower": {"add": "ref_1", "distance": 34, "transitions": True}}, {"follower": {"add": "ref_2", "distance": 62, "transitions": True}}, {"follower": {"add": "ref_3", "distance": 90, "transitions": True}})], **SO,
              markers={"wagons": {"x": 1340, "y": 290}},
              npcs=[npc("ref_1", "civ_ardenne_04", "Refugee", 130, 270, faction="civilian"), npc("ref_2", "civ_ardenne_08", "Refugee", 110, 300, faction="civilian"), npc("ref_3", "civ_ardenne_10", "Refugee", 90, 326, faction="civilian")],
              encounters=[enc("road", [], waves=[{"spawns": [spawn("bandit", 700, 270, ai=TABLE), spawn("bandit", 760, 318, ai=TABLE)]}, {"when": {"elapsed_gte": 14}, "spawns": [spawn("highwayman", 1180, 290, ai=TABLE)]}],
                              resolution={"type": "escort", "npcs": ["ref_1", "ref_2", "ref_3"], "marker": "wagons", "radius": 110, "text": "Lead them to the wagons", "on_resolve": [{"set_flag": "test_a2_escorted"}, {"follower": {"wait": "ref_1"}}, {"follower": {"wait": "ref_2"}}, {"follower": {"wait": "ref_3"}}]})]))

arena("a2_mist", "Sophetia: Mist front and a ward", "sophetia", [], "The Mist comes in. It stops at the ring.", learn=["sophetia_light_lance"])
R.append(room("a2_mist", "Test: Mist front", "imp_abandoned", 1200, start=(560, 300), triggers=[], **SO,
              mist=[{"id": "front", "area": FULL(1000, 200), "toward": "left", "speed": 26, "limit": 0, "status": ["dread", "reality_fracture"]}],
              wards=[{"id": "ring", "kind": "chain", "pos": {"x": 300, "y": 292}, "radius": 120, "suppress": True}]))

arena("a2_scry", "Sophetia: investigation and scrying", "sophetia", [], "Look, read, then ask the water (U).")
R.append(room("a2_scry", "Test: investigation", "set_ardenne", 1200, triggers=[CP,
              {"id": "clue_ash", "area": area(260, 270, 50, 40), "on": "interact", "label": "Look", "effects": [{"clue": {"investigation": "pattern", "id": "ash"}}, say("Ash, laid in a line. Nobody spills a line.")]},
              {"id": "clue_mark", "area": area(460, 270, 50, 40), "on": "interact", "label": "Look", "effects": [{"clue": {"investigation": "pattern", "id": "mark"}}, say("The same mark, cut twice.")]}], **SO,
              props=[ph("glyph", 640, 262, "inscription", arcane={"interpretation": "Power flows through a ward and binds.", "clues": ["The first symbol channels power. The final symbol holds."], "slots": [None, "ward", None], "solution": ["flow", "ward", "bind"], "effects": [{"set_flag": "test_a2_trap_off"}, {"clue": {"investigation": "pattern", "id": "glyph"}}]}),
                     ph("bowl", 960, 300, "water bowl", scry={"device": "water_bowl", "target": {"room": "a2_pull", "marker": "goal"}, "direction": "right", "confidence": .7, "noise": .15, "effects": [{"set_flag": "test_a2_scried"}]}),
                     ph("mirror_dish", 1060, 300, "mercury dish (locked)", scry={"device": "mercury", "direction": "right", "confidence": .9})],
              hazards=[{"id": "hidden_seal", "kind": "magic", "magical": True, "concealed": True, "area": area(780, TOP, 70, 104), "trigger": "enter", "warn_s": .7, "active_s": .3, "status": ["hexed", "slowed"], "disarm": "test_a2_trap_off"}]))

# ---------------------------------------------------------------- shared
arena("a2_factions", "Shared: factions in a three-way fight", "sophetia", [], "Imperials, outlaws and the Beyond. Strike a soldier and that changes.", learn=["sophetia_light_lance"])
R.append(room("a2_factions", "Test: factions", "imp_garrison", 1300, triggers=[CP, {"id": "pop", "area": FULL(180, 30), "once": True, "effects": [{"start_encounter": "three_way"}]}, {"id": "betray", "area": area(330, 240, 40, 30), "on": "interact", "label": "Break the peace (test)", "effects": [{"allegiance": {"from": "imperial", "toward": "imperial", "is": "hostile"}}]}], **SO,
              encounters=[enc("three_way", [spawn("swordsman", 560, 270, ai=TABLE), spawn("spearman", 580, 320, ai=TABLE), spawn("bandit", 900, 270, ai=TABLE), spawn("brigand", 940, 316, ai=TABLE), spawn("beyond_crawler", 1160, 290, ai=TABLE)], ambient=True, lock_room=False)]))

arena("a2_beast", "Shared: beast that tires", "evan", EV2, "Bait the big ones. When it lowers its head, go.", toggles=["precognition"])
R.append(room("a2_beast", "Test: spent after power", "wild_clearing", 1200, triggers=[CP, go(340, "beast")], encounters=[enc("beast", [spawn("test_beast", 860, 290, "beast", boss={"name": "Storm beast (fixture)"})])]))

arena("a2_survive", "Shared: survive (time or half health)", "evan", EV2, "Hold on. Or hurt it enough.", toggles=["precognition"])
R.append(room("a2_survive", "Test: survive", "imp_abandoned", 1100, triggers=[CP, go(340, "survive")], encounters=[enc("survive", [spawn("test_captain", 760, 290, "foe", boss={"name": "Duellist (fixture)"})],
              resolution={"type": "survive", "seconds": 40, "foe": "foe", "hp_below": .5, "ends": "leave", "text": "Hold out", "on_resolve": [{"set_flag": "test_a2_survived"}]})]))

arena("a2_routes", "Shared: three routes, one save", "evan", EV2, "The markers finish a hub or hand over to another lead.")
R.append(room("a2_routes", "Test: routes", "set_rural", 1100, triggers=[CP, {"id": "begin", "area": FULL(40, 60), "once": True, "if": {"not": {"route": {"lead": "evan", "hub_gte": 0}}}, "effects": [{"route": {"begin": ["evan", "alex", "sophetia"], "hubs": 2,
              "entries": {l: {"level": "test_act2_systems", "cp": None, "goal": f"{l}: own place, own pockets"} for l in ("evan", "alex", "sophetia")}}}]},
              *[{"id": f"to_{l}", "area": area(300 + 130 * i, 262, 50, 40), "on": "interact", "label": f"Play {l.title()}", "effects": [{"route": {"switch": l}}]} for i, l in enumerate(("evan", "alex", "sophetia"))],
              {"id": "hub", "area": area(760, 262, 60, 40), "on": "interact", "label": "Finish this hub", "effects": [{"route": {"finish_hub": True}}, {"catch_up": {"id": "test_band", "level": 3}}]}]))

for r in R:   # the entry of a route lands in the routes room
    for t in r.get("triggers", []):
        for e in t.get("effects", []):
            for q in ((e.get("route") or {}).get("entries") or {}).values():
                q["cp"] = {"room": "a2_routes", "x": 160, "z": 90}

LEVEL = {"format": "shadows2d.level/1", "id": "test_act2_systems", "title": "Test: Act II systems", "order": "test", "status": "draft",
         "summary": "Mechanical test arenas and scenario fixtures for design/rules/act2-systems.md. Not campaign content: nothing here is canon, a story placement or approved balance.",
         "goal": "Pick an arena from Testing.", "player": {"party": ["evan"], "start_room": "a2_precog", "start_spawn": "start", "disabled": ["board"], "knockout_text": "Down. Again."},
         "arenas": A,
         "tracks": [{"id": "the_pull", "owner": "alex", "kind": "pull", "if": {"flag": "power_pull_alex"}, "room": "a2_pull", "marker": "goal", "confidence": .7}],
         "investigations": {"pattern": {"title": "The pattern", "clues": ["ash", "mark", "glyph"], "effects": [{"set_flag": "test_a2_pattern"}]}, "drill_done": {"title": "Training", "clues": ["drilled"]}},
         "rooms": R, "notes": "Generated by tools/layout_act2_tests.py."}


def dlg(did, name, text):
    return {"id": did, "format": "shadows2d.dialogue/1", "speakers": {"civ_ardenne_02": {"name": name, "portrait": False}}, "entry": [{"node": "a"}], "nodes": {"a": {"speaker": "civ_ardenne_02", "lines": [text], "next": "@end"}}}


if __name__ == "__main__":
    from generated_guard import Guard
    (OUT / "dialogue").mkdir(parents=True, exist_ok=True)
    G = Guard(__file__)
    G.write(OUT / "test_act2_systems.level.json", LEVEL, indent=1)
    G.write(OUT / "dialogue/test_a2_volunteer.dialogue.json", dlg("test_a2_volunteer", "Test volunteer", "PLACEHOLDER: I'm only here to be tested on."), indent=1)
    G.write(OUT / "dialogue/test_a2_thoughts.dialogue.json", dlg("test_a2_thoughts", "Test volunteer", "PLACEHOLDER: a thought, plainly labelled."), indent=1)
    G.finish()
    print(f"test_act2_systems: {len(R)} rooms, {len(A)} arenas")
