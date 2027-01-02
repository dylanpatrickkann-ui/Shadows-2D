"""Evan's five camps (E1 to E5). Source: design/gdd/hub_and_side_quest_design.md §9, §12, §15, §18, §21; bosses in
design/book_one_boss_planning.md §3, §6, §9, §12, §15. Quest titles are the register's."""
from .lib import BP, HQ, Level, bark, civ, commit, drill, fight, foe, full, look, memory, par, pull, said, scene, take, talk

FL = ["awakening_evan", "awakening_alex", "power_telepathy_send_alex", "power_telepathy_evan", "power_precognition_evan", "act1_complete", "act2_prelude_complete"]
BAND_END = 10   # author, 2026-12-26


def fin(code, nxt):
    """A region closes: its flag, the route's tier, and the crossroads, where the next region (nxt) opens once all three leads are level."""
    top = [{"catch_up": {"id": "act2_end", "level": BAND_END}}] if code[1] == "5" else []
    return [{"set_flag": f"act2_{code}_done"}, *top, {"route": {"finish_hub": True}}, {"end_level": "act2_crossroads"}]


def floor(code):
    """Safety net at the start of a region: never above what the main path's XP has already given (tools/act2/xp.py), so it only lifts a
    lead whose save or Testing-menu start skipped earlier regions. Author's target: level 10 at the end of Act II (2026-12-26)."""
    a, n = {"e": 6, "a": 6, "s": 5}[code[0]], int(code[1])
    return {"catch_up": {"id": f"act2_hub{n}", "level": int(a + (BAND_END - a) * (n - 1) / 5)}}


def hub(code, slug, title, goal, order, summary, nxt, prev, band=None):
    n = int(code[1])
    lead = {"e": "evan", "a": "alex", "s": "sophetia"}[code[0]]
    L = Level(f"act2_{code}_{slug}", code, lead, title, goal, code.upper(), order, summary, next_=nxt, dev={"flags": prev}, hub=n)
    L.floor = [floor(code)]
    L.flags[f"act2_{code}_done"] = f"Region {code.upper()} finished: its boss is resolved and the region is closed."
    return L


def phantoms(room, oid, title, text):
    """Phantoms take Sanity, never health. At 0 Sanity: insanity (the existing Breakdown) and horrifying visions, then the fight goes on
    (author, 2026-12-26). Nobody can be knocked out here, so there is nothing to retry."""
    ai = {"use": ["phantom", "faction_beyond"]}
    return fight(room, oid, title, [foe("whisperer", 640, 270, ai=ai), foe("whisperer", 760, 316, ai=ai), foe("whisperer", 860, 290, ai=ai)], text=text,
                 reactions=[{"on": "tick", "once": False, "if": {"sanity_lte": 0}, "do": [{"perception": {"cue": "insanity", "duration": 5}}]}])


CASE_X = 740      # Case's corner of every camp: right of all doorways, so whoever walks up to him comes from the side he works on


def corner(L, home, anim, states=(), bench=None, things=()):
    """Case at work (design/levels/act2/CASE_DRONES_ART_INTEGRATION.md). states: (condition, animation), first match; things: (piece, dx, y, condition, extra fields)."""
    X = CASE_X
    L.npc(home, "case", idle=["Case has something open on the bench and wants to talk about it"], x=X, anim=anim, **({"anim_states": [{"if": c, "anim": n} for c, n in states]} if states else {}))
    L.deco(home, ("imp_set_workbench", *(bench or (X + 26, 246))))
    for i, (piece, dx, y, when, more) in enumerate(things):
        L.box(home, f"{L.code}_case_{i}", None, X + dx, y, if_=when, kit=piece, **more)


def camp(L, home, living, case):
    """case: what `corner` needs, per camp."""
    L.npc(home, "rainoc", idle=["Rainoc watches the tree line and has time for a question"])
    corner(L, home, **case)
    L.npc(home, "mays", idle=["Mays keeps her notes face down"], x=410)
    L.npc(living, "emera", idle=["Emera on camp life, unimpressed"]).npc(living, "veraken", idle=["Veraken has questions about how things in Haven work"])
    L.deco(home, ("imp_mil_campaign_map_table", 260, 246), ("imp_furn_portable_writing_desk", 420, 246), ("imp_store_crate_closed", CASE_X + 84, 246)).deco(living, ("imp_tent_infantry_wedge", 240, 226), ("imp_hearth_military_fire_ring", 460, 262), ("imp_bed_military_bedroll", 640, 250))


def stage(q, *states):
    """A quest's state as a condition: stage("act2_e2_q2", "completed")."""
    return {"quest": {"id": q, "state": list(states) if len(states) > 1 else states[0]}}


def before(q):
    return {"not": stage(q, "active", "completed")}


PERCH = {"anim": "perch", "anims": {"perch": {"frames": ["cd_drone_perched"] * 4 + ["cd_drone_perched_scan"] * 2, "fps": 1}}}
CASE = {
    # E1's camp is hand-owned (adopted); this is what it holds as well
    "e1": {"anim": "tinker_sit", "states": [(stage("act2_e1_q2", "completed"), "remote_sit")],
           "things": [("cd_radio_open", -25, 279, None, {}), ("cd_toolbox", 34, 280, None, {}), ("cd_cable_spool", -48, 270, None, {}), ("cd_drone_perched", -56, 288, stage("act2_e1_q2", "completed"), PERCH)]},
    # the relay on the bench goes with Evan; afterwards the radio is shut: signal, finally
    "e2": {"anim": "tinker_stand", "states": [(stage("act2_e2_q2", "completed"), "idle")], "bench": (CASE_X - 42, 270),
           "things": [("cd_secondary_relay", -40, 271, before("act2_e2_q2"), {"elev": 24}), ("cd_processor", -57, 271, None, {"elev": 24}), ("cd_radio_open", 36, 282, {"not": stage("act2_e2_q2", "completed")}, {}), ("cd_radio_closed", 36, 282, stage("act2_e2_q2", "completed"), {}), ("cd_toolbox", 58, 272, None, {})]},
    # while the drone is out he sees through it
    "e3": {"anim": "tinker_kneel", "states": [(stage("act2_e3_q2", "active"), "remote"), (stage("act2_e3_q2", "completed"), "activate")],
           "things": [("cd_drone_service_side_open", -30, 281, before("act2_e3_q2"), {}), ("cd_drone_perched", -40, 284, stage("act2_e3_q2", "completed"), PERCH), ("cd_power_pack", 34, 282, None, {}), ("cd_charging_cable", 52, 288, None, {})]},
    "e4": {"anim": "tinker_sit", "states": [(stage("act2_e4_q4", "completed"), "sit")],
           "things": [("cd_radio_open", -25, 279, {"not": stage("act2_e4_q4", "completed")}, {}), ("cd_radio_closed", -27, 279, stage("act2_e4_q4", "completed"), {}), ("cd_cable_spool", 38, 282, None, {}), ("cd_toolbox", 60, 274, None, {})]},
    # something broken, put back together with a snap of the fingers
    "e5": {"anim": "tinker_bench", "states": [(stage("act2_e5_q3", "completed"), "snap_idle")],
           "things": [("imp_store_crate_closed", 2, 275, None, {"scale": .74, "sort_offset": -9}), ("cd_drone_wreck_open", -36, 284, {"not": stage("act2_e5_q3", "completed")}, {}), ("cd_drone_perched", -40, 284, stage("act2_e5_q3", "completed"), PERCH), ("cd_salvage_bundle", -58, 274, {"not": stage("act2_e5_q3", "completed")}, {}), ("cd_aetheric_analysis_array", 34, 280, None, {}), ("cd_toolbox", 56, 286, None, {})]},
}


def levels():
    out = []
    # ================================================================ E1
    L = hub("e1", "first_camp", "First Camp", "Find your feet among the warlocks.", "7.21", "Rainoc, Case and Mays take in Evan, Emera and Veraken near the ruins of Couronne.", "act2_e2_ostet", FL)
    L.room("road", "Forest road", "forest", 1300, "Recruitment (units 2.20, 2.21).")
    L.room("camp", "First Camp: clearing", "camp", 1300).room("ground", "Training ground", "garrison", 1200).room("living", "Living quarters", "camp", 1000)
    L.room("fork", "Woodland fork", "forest", 1100).room("wreck", "Downed drone", "forest", 1300).room("grove", "Elemental grove", "forest", 1300)
    L.room("outskirts", "Couronne outskirts", "abandoned", 1200).room("streets", "Ruined streets", "ardenne", 1400).room("temple", "Abandoned temple", "temple", 1000)
    L.connect("road", "camp", "R", locked={"objective": {"quest": "act2_e1_q0", "id": "rainoc", "done": False}}, bark_="Not alone. Not yet.", back=False)
    L.tree({"camp": ["ground"]}).connect("camp", "living", "D").connect("camp", "fork", "D").connect("fork", "wreck", "D").connect("fork", "grove", "R").connect("fork", "outskirts", "D").tree({"outskirts": ["streets"], "streets": ["temple"]})
    camp(L, "camp", "living", CASE["e1"])
    L.rest("living").travel("camp").shop("camp", "quartermaster", ("Quartermaster", "haven_enlisted_guard", True), "E1: Drafting Pencils, Athletic Jacket, Training Wraps, Training Shoes; bandages and ordinary food")
    L.arrive("morning after; no breakfast; Emera with a radio, Veraken limping, Evan asleep for twelve hours", needs=["forest camp without a camp"])
    L.quest("q0", "Warlock", None, [
        fight("road", "patrol", "The patrol", [foe("archer", 1050, 262), foe("levy", 860, 280), foe("levy", 920, 318)], text="An arrow he has already seen", res={"type": "survive", "seconds": 35, "ends": "leave", "text": "Hold on"}, type_="survive"),
        scene("road", "rainoc", "The man in the black coat", "A Chainer's light puts Evan on his knees", "A stranger ends the patrol, knows Emera's full name, and hears that Veraken is Evan's son", needs=["Rainoc sheet", "Chain light on Evan"], fx=[{"set_flag": "evan_with_rainoc"}]),
        talk("rainoc", "ask", "Ask Rainoc about the Mist", "Operational security, he says, and says it kindly"),
        talk("veraken", "food", "Veraken hasn't eaten", said("veraken", "What do I have to do for it?", f"{HQ} §9.3 (sample, for review)"), said("evan", "Eat it, preferably.", f"{HQ} §9.3 (sample, for review)"), said("veraken", "No, I mean after.", f"{HQ} §9.3 (sample, for review)"), said("evan", "Nothing, buddy. It's dinner.", f"{HQ} §9.3 (sample, for review)")),
    ], mandatory=True, summary="Someone found them before the Empire did.")
    L.quest("q1", "Rainoc quest", None, [
        talk("rainoc", "brief", "Report to Rainoc", "Read, wait, move: what he already does, on purpose this time"),
        drill("ground", "pebbles", "The pebbles", "rainoc_trainer", [{"kind": "evade", "n": 3}], "Read them and move", ai={"start": "stand", "engage": "stand", "fallback": "stand", "attacks": {"slash": None, "thrust": None, "delayed": None}, "states": {"stand": {"move": {"type": "hold"}, "duration": 1.2, "then": "attack:pebble"}}}),
        drill("ground", "blindfold", "The blindfold", "rainoc_trainer", [{"kind": "evade", "n": 3}], "Without looking", blindfold=True, ai={"start": "stand", "engage": "stand", "fallback": "stand", "attacks": {"slash": None, "thrust": None, "delayed": None}, "states": {"stand": {"move": {"type": "hold"}, "duration": 1.4, "then": "attack:pebble"}}}),
        look("living", "drawing", "The drawing of Alex", "Wherever he is, Evan hopes he is warm", box="Evan's drawing", label="Look"),
        commit("ground", "ready", "Tell Rainoc you're ready", "Rainoc will break camp once this is done.", label="I'm ready"),
        fight("ground", "duel", "Spar with Rainoc", [foe("rainoc_trainer", 760, 290, "rainoc", boss={"name": "Rainoc"})], boss=True, res={"type": "spar", "foe": "rainoc", "hp_below": .3, "ends": "stay", "lose_text": "Again. From the start."}),
        scene("ground", "praise", "Well done", "He means it, and Evan can tell", needs=["Rainoc salute"]),
    ], mandatory=True, after=["q0"], reward="core progression", summary="Rainoc wants to see what he can do.", on_done=fin("e1", "act2_e2_ostet"))
    L.quest("q2", "Case quest", "case", [
        look("wreck", "wreckage", "Find the wreckage", "Shot, not fallen", kit="cd_wing_left"),
        fight("wreck", "bandits", "The bandits who shot it down", [foe("bandit", 820, 270), foe("bandit", 900, 316), foe("brigand", 980, 290)]),
        take("wreck", "drone", "Recover the drone", ("disabled_drone", "Disabled drone"), "Dented, dark, light enough to carry", kit="cd_drone_wreck_flat"),
        talk("case", "back", "Bring it back to Case", "A machine with a boring, useful job. Case is delighted, the way Alex would be"),
    ], after=["q0"], offer="Case lost a drone over the woods and would like it back", reward="supplies", summary="Case's drone went down in the woods.")
    L.quest("q3", "Mays quest", "mays", [
        par(fight("grove", "spirits_a", "Ashes from the grove", [foe("salamander", 760, 280), foe("wisp", 860, 300)]), look("grove", "scorch", "Study the scorched ring", "They dance here, or did", box="scorched ring")),
        fight("grove", "spirits_b", "The deeper grove", [foe("salamander", 700, 270), foe("salamander", 800, 316), foe("wisp", 900, 290)]),
        take("grove", "ashes", "Collect the ashes", ("elemental_ashes", "Elemental ashes"), "Still warm. They never quite stop moving", box="elemental ashes"),
        talk("mays", "back", "Bring the ashes to Mays", "She is a little too interested in how they died"),
    ], after=["q0"], offer="Mays needs the ashes of elemental spirits and would rather not get them herself", reward="supplies", summary="Mays wants elemental ashes from the grove.")
    L.quest("q4", "Ruins of Couronne", None, [
        look("outskirts", "gate", "Go back to the city", "He knows this corner. He knew this corner", box="collapsed corner"),
        fight("streets", "looters", "The looters", [foe("bandit", 820, 270), foe("bandit", 880, 316), foe("highwayman", 980, 290)], text="They are not surprised to see anyone. They are annoyed"),
        look("streets", "street", "The empty street", "Laundry still up. No one to take it in", box="devastated street"),
    ], after=["q0"], found="outskirts", summary="Evan wants to see what is left of Couronne.")
    L.quest("q5", "The Conjuration Site", None, [
        look("temple", "altar", "The altered stone", "The floor has been somewhere else and come back wrong", box="altered altar", fx=[{"sanity": -10}, {"perception": {"cue": "study_thinning", "intensity": .5, "duration": 4}}]),
        look("temple", "voices", "Get out", "Voices that know his name, and what he draws", box="the way out", label="Back away", fx=[{"sanity": -10}]),
        phantoms("temple", "phantoms", "What stands in the way", "They were always between him and the way out"),
    ], after=["q0"], found="temple", summary="The ruined streets end at a temple nobody loots.")
    L.disc(5, "wreck", "secondary wreckage", "Loose salvage, away from the drone", "Electronic Components x2, Scrap Metal x3", kit="cd_salvage_bundle").disc(6, "streets", "collapsed shop", "Someone's shop, someone's till", "Silver Trinket x1, Bandages x2", kit="imp_ruin_broken_crate_pottery_cluster")
    L.disc(7, "outskirts", "artist's satchel", "Another artist dropped this and ran", "Drafting Pencils x1", kit="imp_belong_travel_rucksack").disc(8, "temple", "temple traces", "Stone that has been asked to do something stone does not do")
    L.patrol("outskirts", "Looters outside Couronne", foe("bandit", 620, 270), foe("bandit", 720, 316), foe("highwayman", 820, 290))
    out.append(L)

    # ================================================================ E2
    L = hub("e2", "ostet", "Second Camp, near Ostet", "Keep them fed, dressed and safe.", "7.22", "A working village, a boy who will not ask for anything, and an order that sounds like protection.", "act2_e3_hopes_crossing", FL + ["evan_with_rainoc", "act2_e1_done"])
    L.room("camp", "Second Camp: clearing", "camp", 1300).room("living", "Living quarters", "camp", 1000).room("ostet", "Ostet: village street", "ostet", 1700).room("crest", "Quiet crest", "mist", 900, "Night scene; no combat.")
    L.room("fork", "Woodland fork", "forest", 1100).room("grove", "Altered grove", "forest", 1300, "Mist-altered native plants and creatures.", mist=[{"id": "remnant", "area": full(700, 260), "status": ["dread"]}])
    L.room("tower", "Wizard tower: lower rooms", "tower", 1200).room("stair", "Tower stair", "tower", 1100, hazards=[{"id": f"stone_{i}", "kind": "collapse", "area": full(x, 60), "trigger": "enter", "warn_s": .9, "active_s": .4, "damage_fraction": .12, "stagger_s": .4} for i, x in enumerate((320, 620, 860))]).room("top", "Tower: upper chamber and roof", "tower", 1100)
    L.room("cave", "Ostet cave", "ostet_cave", 1300).room("relay", "Relay approach", "garrison", 1400, "Patrols can be avoided or fought.", stealth={"watchers": [{"ref": "npc:e2_sentry_a", "patrol": [500, 760, 44]}, {"ref": "npc:e2_sentry_b", "patrol": [860, 1140, 44]}], "hide": [full(380, 90) | {"h": 40}, full(780, 80) | {"h": 40}], "on_spotted": [{"start_encounter": "e2_relay_guards"}]}).room("mast", "Imperial relay", "garrison", 1200)
    q1 = "act2_e2_q1"
    L.tree({"camp": ["ostet"]}).connect("camp", "living", "D").connect("camp", "crest", "D").connect("camp", "fork", "D").connect("fork", "tower", "D").connect("fork", "grove", "R").connect("fork", "cave", "D")
    L.tree({"tower": ["stair"], "stair": ["top"]}).connect("top", "tower", "D", locked={"not_flag": "act2_e2_tower_latch"}, bark_="Latched from this side.", label="Shortcut down", oneway=True)
    L.connect("camp", "relay", "D", locked={"objective": {"quest": q1, "id": "ready", "done": False}}, bark_="No reason to go that way yet.", label="Mission: the relay", back=False).connect("relay", "mast", "R", back=False)
    camp(L, "camp", "living", CASE["e2"])
    L.rest("living").travel("camp")
    L.npc("ostet", "tailor", civ("ostet", 3, "Tailor"), idle=["Good cloth, honest price, no questions"]).npc("ostet", "baker", civ("ostet", 6, "Baker"), idle=["Everything smells better in here"]).npc("ostet", "gossip", civ("ostet", 8, "Resident"), idle=["The cave again"])
    L.npc("relay", "sentry_a", ("Relay sentry", "imperial_guard_c", True), idle=["Eyes front"], x=560, if_={"not": {"encounter": {"room": "e2_relay", "id": "e2_relay_guards"}}}).npc("relay", "sentry_b", ("Relay sentry", "imperial_guard_d", True), idle=["Eyes front"], x=940, if_={"not": {"encounter": {"room": "e2_relay", "id": "e2_relay_guards"}}})
    L.rooms["relay"]["R"]["encounters"].append({"id": "e2_relay_guards", "lock_room": True, "persistence": "once", "waves": [{"spawns": [foe("swordsman", 700, 270), foe("spearman", 780, 316), foe("archer", 1000, 290)]}]})
    L.arrive("the same tents, a different treeline; Evan is getting good at pegs", fx=[])
    L.quest("q4", "A Piece of Home", None, [
        talk("veraken", "clothes", "Look at the state of him", "Dirty clothes, another ration he does not finish, and an apology for it"),
        par(talk("tailor", "shirt", "Something clean to wear", "Clothes in roughly the right size, paid for already"), talk("baker", "treat", "Something that isn't a ration", "Still warm")),
        talk("veraken", "give", "Give them to Veraken", "No price. He looks for one anyway"),
        scene("crest", "chain", "The dead tree", "Night watch; the boy comes up with a knife and asks why, and why son", "The knife comes down", "He offers the silver chain he stole from Emera; Evan closes his fingers around it", "They keep watch: what Couronne was, what Haven is", needs=["crest at night with dead tree", "Veraken knife poses", "silver chain close-up", "Ch13 pp. 104-105 transcription"], fx=[{"set_flag": "act2_chain_kept"}]),
    ], mandatory=True, summary="Veraken needs clothes, and a meal that isn't a ration.")
    L.flags["act2_chain_kept"] = "Veraken keeps Emera's silver chain (Ch13). Not the Act III Chain power."
    L.quest("q1", "Orders are Orders", None, [
        talk("rainoc", "order", "Rainoc's order", "How long can he keep the boy safe if Imperial mages are tracking this camp?", "What do I need to do?"),
        commit("camp", "ready", "Leave for the relay", "Rainoc will move the camp as soon as the relay is down."),
        look("mast", "relay", "Disrupt the relay", "The hum stops. So does everything else", box="Imperial relay", kit="imp_mil_magickal_signal_beacon", label="Disrupt"),
        fight("mast", "mage", "The battlemage", [foe("imperial_battlemage", 840, 290, "mage", boss={"name": "Imperial Battlemage"})], boss=True),
        scene("mast", "report", "Reported", "The relay is silent; nobody will find them tonight; Evan holds on to that", needs=["relay disrupted state"]),
    ], mandatory=True, after=["q4"], reward="core progression", summary="A relay lets the mages of the valley find the camp.", on_done=fin("e2", "act2_e3_hopes_crossing"))
    L.quest("q2", "Dead Signal", "case", [
        fight("tower", "dead", "The lower rooms", [foe("skeleton", 720, 270), foe("skeleton", 820, 316), foe("shambler", 920, 290)]),
        fight("top", "wizard", "The wizard's ghost", [foe("ghost", 760, 290, "wizard", boss={"name": "The tower's wizard"}, stats={"hp_mult": 3})], boss=True),
        look("top", "install", "Install the relay", "Case's lights come on, one after another", box="Elysian relay mount", label="Install", leaves="cd_secondary_relay", up=19),
        look("top", "latch", "Open the latch", "A quicker way down", box="latch", label="Unlatch", fx=[{"set_flag": "act2_e2_tower_latch"}, {"set_flag": "disc_010_found"}]),
        talk("case", "back", "Report to Case", "Signal, finally. He complains about the hardware the way Alex did"),
    ], offer="Case has a relay and nowhere high enough to put it", reward="supplies", summary="Put Case's relay on top of the old tower.")
    L.flags["act2_e2_tower_latch"] = "The tower's shortcut is open (disc_010)."
    L.flags["disc_010_found"] = "Discovery disc_010 claimed (tower shortcut)."
    L.discoveries.append(("disc_010", "top", "Shortcut: tower stair return"))
    L.quest("q3", "Touch of the Mist", "mays", [
        par(look("grove", "plants", "Compare the plants", "Leaves that turn to follow him", kit="wld_magick_eye_pod_shrub"), look("grove", "tree", "The looping tree", "It grows into itself", kit="wld_magick_looping_tree"), look("grove", "animal", "Something that was a deer", "It watches him go by. It is not afraid, and not a deer", box="altered deer")),
        fight("grove", "mutants", "The ones that aren't docile", [foe("salamander", 760, 280), foe("stoneback", 880, 300)]),
        take("grove", "sample", "Take the research evidence", ("mist_sample_bundle", "Grove samples"), "Sealed, labelled, still moving", box="sample bundle"),
        talk("mays", "back", "Report to Mays", "She asks what it does. He asks if it hurts them"),
    ], offer="Mays wants to know what the Mist did to a grove nearby", reward="supplies", summary="Study the grove the Mist touched.")
    L.quest("q5", "Haunter of the Dark", "gossip", [
        look("cave", "packs", "Abandoned equipment", "Three packs. No one came back for them", kit="imp_ruin_spilled_supply_cache"),
        fight("cave", "beast", "What lives here", [foe("giant_spider", 860, 290, "haunter", boss={"name": "The haunter"}, stats={"hp_mult": 2})], boss=True),
        talk("gossip", "back", "Tell them it's gone", "Nobody asks about the packs"),
    ], offer="There is treasure in the cave. There are also the people who went for it", reward="disc_011 is the reward", blocked="Which bestiary beast haunts the cave is not chosen: a giant spider stands in", summary="Adventurers go into the cave near Ostet and stay there.")
    L.disc(9, "stair", "landing cache", "Someone hid this in a hurry", "Healing draught x1, Copper Ring x1", kit="imp_store_wicker_hamper").disc(11, "cave", "cave treasure", "It is, in fact, treasure", "Artist's Charcoal x1, Enchanted Crystal x1", when={"quest": {"id": "act2_e2_q5", "state": ["active", "completed"]}}).disc(12, "grove", "strange tracks", "Tracks with one toe too many")
    L.patrol("grove", "Restless spirits", foe("salamander", 620, 270), foe("wisp", 720, 316))
    out.append(L)

    # ================================================================ E3
    L = hub("e3", "hopes_crossing", "Third Camp, near Hope's Crossing", "Do the job. Look after your own.", "7.23", "Refugees crowd the road, Emera is homesick, and the pass Evan is asked to take is the way out.", "act2_e4_fourth_camp", FL + ["evan_with_rainoc", "act2_e1_done", "act2_e2_done"])
    L.room("camp", "Third Camp: clearing", "camp", 1300).room("living", "Living quarters", "camp", 1000).room("town", "Hope's Crossing", "ostet", 1700).room("roadside", "Refugee road", "road", 1400).room("wagon", "Abandoned wagon", "abandoned", 1200)
    L.room("valley", "Woodland valley", "forest", 1400).room("vantage", "Valley vantage", "forest", 1200).room("shelter", "Roadside shelter", "ruin", 900).room("glen", "Peaceful glen", "forest", 1100, "Night outing; nothing here is hostile and nothing is hidden.").room("approach", "Mountain approach", "garrison", 1400).room("pass", "The pass", "garrison", 1300)
    L.tree({"camp": ["town"], "town": ["roadside"], "roadside": ["wagon"]}).connect("camp", "living", "D").connect("camp", "valley", "D").connect("valley", "vantage", "R").connect("valley", "shelter", "D").connect("valley", "glen", "D")
    L.connect("camp", "approach", "D", locked={"objective": {"quest": "act2_e3_q1", "id": "ready", "done": False}}, bark_="Not without orders.", label="Mission: the pass", back=False).connect("approach", "pass", "R", back=False)
    camp(L, "camp", "living", CASE["e3"])
    L.rest("living").travel("camp")
    L.npc("town", "shopkeeper", civ("ostet", 6, "Shopkeeper"), idle=["Prices went up again. He is sorry about it"]).npc("town", "rumour", civ("ostet", 2, "Traveller"), idle=["Machines in the hills, warlocks behind them"]).npc("roadside", "family", civ("ardenne", 4, "Refugee mother"), idle=["They left with what they could carry"]).npc("roadside", "refugee", civ("ardenne", 8, "Refugee"), idle=["The pass is still open, they say. Just get to the pass"])
    L.arrive("wagons on the road all night, all going the same way", fx=[])
    L.quest("q4", "Somewhere Quiet", None, [
        talk("emera", "tired", "Emera is tired", "Of tents, of rations, of being brave about it"),
        par(talk("shopkeeper", "comforts", "Blankets, clean clothes, something nice", "Set aside for him, paid for"), talk("rumour", "glen", "Hear about the glen", "Lights in the water, and nothing that bites")),
        talk("veraken", "school", "Drawing with Veraken", said("veraken", "Do they really have schools where you just learn how to draw?", f"{HQ} §15.3 (illustrative)"), said("evan", "Yeah. Well, there's a little more to it than that.", f"{HQ} §15.3 (illustrative)"), said("veraken", "Sounds better than learning how to fight.", f"{HQ} §15.3 (illustrative)"), said("evan", "Yeah. It is.", f"{HQ} §15.3 (illustrative)")),
        scene("glen", "night", "The glen", "Elementals drift over the water and mind their own business", "He leans in. She says no, gently: that part of them is over, and he is already with someone else", "He doesn't follow. They stay until it gets cold", needs=["glen at night", "drifting elementals", "Evan and Emera seated poses"], fx=[{"set_flag": "disc_016_found"}]),
    ], mandatory=True, summary="Emera needs one evening that isn't the war.")
    L.flags["disc_016_found"] = "Discovery disc_016 (the glen, character moment)."
    L.discoveries.append(("disc_016", "glen", "Character moment: Emera and Evan"))
    L.quest("q1", "No Way Back", None, [
        talk("rainoc", "order", "Rainoc's order", "Reinforcements and supplies come through that pass"),
        commit("camp", "ready", "Leave for the pass", "Rainoc will not come back to this camp."),
        fight("approach", "defenders", "The defenders", [foe("swordsman", 760, 270), foe("spearman", 840, 316), foe("archer", 1060, 280)]),
        fight("approach", "second", "The second line", [foe("swordsman", 780, 280), foe("swordsman", 860, 310), foe("archer", 1060, 300)]),
        fight("pass", "goff", "Sir Goff", [foe("sir_goff", 860, 290, "goff", boss={"name": "Sir Goff"})], boss=True),
        scene("pass", "wagons", "What the pass was for", "From the overlook: wagons, hundreds of people, and nowhere for them to go", said("evan", "You said we were stopping reinforcements. Those are families down there.", f"{HQ} §15.4 (illustrative)"), said("rainoc", "And what happens to your family if you let the Empire dictate where we can go?", f"{HQ} §15.4 (illustrative)"), said("evan", "That doesn't make this right.", f"{HQ} §15.4 (illustrative)"), said("rainoc", "Then become good enough that you never have to stand helpless and watch someone you love die again.", f"{HQ} §15.4 (illustrative)"), needs=["overlook with wagon queue", "Goff's fate (open)"]),
    ], mandatory=True, after=["q4"], reward="core progression", blocked="Sir Goff's fate after his defeat is open: he yields and leaves, nothing more is said", summary="Rainoc wants the mountain pass.", on_done=fin("e3", "act2_e4_fourth_camp"))
    DR = [("Recon drone", "recon_drone", True)]
    L.npc("valley", "drone", DR[0], idle=["The drone hovers and hums"], x=560, faction="civilian", if_={"quest": {"id": "act2_e3_q2", "state": "active"}}).npc("vantage", "drone2", DR[0], idle=["The drone hovers and hums"], x=560, faction="civilian", if_={"quest": {"id": "act2_e3_q2", "state": "active"}})
    PR = lambda n, t: {"type": "protect", "npcs": [n], "seconds": 30, "text": t, "fail_text": "Case swears over the radio. Again."}
    L.quest("q2", "Eyes in the Sky", "case", [
        fight("valley", "station_a", "First signal station", [foe("wolf", 900, 270, ai={"use": ["pack_hunter"], "targeting": {"npcs": True, "prefer": "npc"}}), foe("wolf", 1000, 316, ai={"use": ["pack_hunter"], "targeting": {"npcs": True, "prefer": "npc"}})], res=PR("e3_drone", "Keep the drone in one piece")),
        fight("vantage", "station_b", "Second signal station", [foe("wolf", 860, 270, ai={"use": ["pack_hunter"], "targeting": {"npcs": True, "prefer": "npc"}}), foe("stoneback", 960, 300, ai={"targeting": {"npcs": True, "prefer": "npc"}})], res=PR("e3_drone2", "Hold until the picture clears")),
        look("vantage", "feed", "Watch the feed", "Soldiers, he says. Families, Evan says", box="drone feed", label="Watch"),
        talk("case", "back", "Report to Case", "Numbers, for Case. Faces, for Evan"),
    ], offer="Case needs a drone walked through a valley that eats signals", reward="supplies", summary="Escort the reconnaissance drone through the valley.")
    L.quest("q3", "Residual Effects", "mays", [
        par(look("shelter", "messages", "Messages on the wall", "To whoever comes after, in five different hands", box="wall messages"), look("shelter", "furniture", "The furniture", "Every chair faces the door", kit="imp_ruin_broken_table_stool")),
        look("shelter", "wrong", "Look again", "The room is the same. He is almost sure", box="the same room", fx=[{"sanity": -8}, {"perception": {"cue": "study_thinning", "intensity": .4, "duration": 4}}]),
        phantoms("shelter", "phantoms", "Voices", "The voices have a shape now"),
        talk("mays", "back", "Report to Mays", "She is delighted. He is not"),
    ], offer="People who slept in that shelter came out different. Mays would like to know how", reward="disc_015 is separate", summary="Look into the shelter where travellers lost themselves.")
    L.quest("q5", "The Things We Carry", "family", [
        look("wagon", "wagon", "Find the wagon", "One wheel gone, everything else still packed", kit="imp_set_wrecked_cart"),
        fight("wagon", "beasts", "Something is living in it", [foe("wolf", 820, 270), foe("wolf", 900, 316)]),
        take("wagon", "keepsakes", "Take the family's things", ("family_keepsakes", "Family keepsakes"), "Letters, a doll, a toy horse", kit="imp_belong_rag_doll"),
        talk("family", "back", "Bring them back", "She counts them twice and then stops counting"),
    ], offer="They had to leave the wagon, and what was in it", reward="gratitude; no payment", summary="A family's wagon is still out on the road.")
    L.disc(13, "vantage", "valley overlook", "From up here the road looks like a river going the wrong way").disc(14, "wagon", "abandoned cache", "Someone else's, long gone", "Healing draught x1, Silver Trinket x1", kit="imp_store_sack_tied").disc(15, "shelter", "concealed compartment", "Behind the panel the messages point at", "Artist's Pendant x1", when={"objective": {"quest": "act2_e3_q3", "id": "wrong", "done": True}})
    L.patrol("roadside", "Wolves on the refugee road", foe("wolf", 950, 270), foe("wolf", 1050, 316), x=950)
    out.append(L)

    # ================================================================ E4
    L = hub("e4", "fourth_camp", "Fourth Camp", "Be useful.", "7.24", "A deer, a hunt that is really a hunt, a portrait, a television, and a night watch.", "act2_e5_veyrac", FL + ["evan_with_rainoc", "act2_e1_done", "act2_e2_done", "act2_e3_done"])
    L.room("trail", "On the march", "forest", 1200, "The deer: cinematic only.").room("camp", "Fourth Camp: clearing", "camp", 1300).room("living", "Living quarters", "camp", 1000).room("town", "Settlement (name open)", "rural", 1600).room("guild", "Artisans' guild", "guild", 900)
    L.room("hunt", "Hunting ground", "forest", 1300).room("den", "The clearing", "forest", 1300).room("abbeyroad", "Abbey road", "mist", 1000).room("abbey", "Ruined abbey", "crypt", 1300).room("pinnacle", "Abbey pinnacle", "tower", 1100).room("watch", "Watch position", "night", 1000, "Night; cinematic. The player never aims at anyone here.")
    L.connect("trail", "camp", "R", locked={"objective": {"quest": "act2_e4_q0", "id": "deer", "done": False}}, bark_="Something moved.", back=False).tree({"camp": ["town"]}).connect("town", "guild", "D").connect("camp", "living", "D").connect("camp", "hunt", "D").tree({"hunt": ["den"]}).connect("camp", "abbeyroad", "D").tree({"abbeyroad": ["abbey"], "abbey": ["pinnacle"]})
    L.connect("pinnacle", "abbeyroad", "D", locked={"not_flag": "act2_e4_abbey_latch"}, bark_="Latched from this side.", label="Shortcut out", oneway=True).connect("camp", "watch", "D", locked={"objective": {"quest": "act2_e4_q1", "id": "ready", "done": False}}, bark_="His watch isn't until tonight.", label="Night watch", back=False)
    camp(L, "camp", "living", CASE["e4"])
    L.rest("living").travel("camp")
    L.npc("town", "mother", civ("ostet", 4, "Older woman"), idle=["Her son leaves on the first of the month"]).npc("town", "recruit", civ("ostet", 1, "Recruit"), idle=["He says he isn't nervous"], if_={"quest": {"id": "act2_e4_q5", "state": ["active", "completed"]}}).npc("guild", "artisan", civ("ardenne", 2, "Artisan"), idle=["Work he would like someone to notice"]).npc("guild", "porter", civ("ardenne", 6, "Guild porter"), idle=["The stores are not open to visitors"])
    L.arrive("a march through thin forest; Evan is thinking about schools, and tutors, and whether the boy would like the sea", needs=["march staging"], fx=[])
    L.quest("q0", "The deer", None, [
        scene("trail", "deer", "A snap in the trees", "A frightened mind, a sound, and his hand is already moving", "Rainoc finishes it and praises the reflex", "Emera and Veraken look at Evan", needs=["deer cinematic", "shadow spear (cinematic only)", "Ch14 transcription"]),
        talk("rainoc", "after", "Rainoc has something for him", "Real work, and the first watch tonight"),
    ], mandatory=True, summary="Something moved in the trees.")
    L.quest("q2", "The Burden of Strength", None, [
        talk("case", "ask", "Ask Case about the antlers", "They would boost the radio. They are attached to something"),
        look("hunt", "scars", "Track it", "Bark split and fused, the smell after lightning", box="scorched trees"),
        fight("den", "stag", "The Thunderstag", [foe("thunderstag", 880, 290, "stag", boss={"name": "Thunderstag"})], boss=True),
        take("den", "antlers", "Take the antlers", ("thunderstag_antlers", "Thunderstag antlers"), "They still bite", box="antlers"),
        talk("rainoc", "back", "Report to Rainoc", "This time it was dangerous. That is supposed to help"),
    ], mandatory=True, after=["q0"], reward="core progression", summary="Rainoc offers a hunt that means something.")
    L.quest("q1", "The Night Watch", None, [
        commit("camp", "ready", "Take first watch", "After tonight the camp moves on."),
        scene("watch", "rebuke", "Veraken", "The boy says he sounds like Rainoc", "Evan explains why that is useful. The boy did not ask for useful", needs=["watch plate at night", "Ch14 pp. 111-112 transcription"]),
        look("watch", "shape", "Something in the dark", "A shape. A weight on a branch. He has done this before", box="shape in the dark", label="Look ahead"),
        scene("watch", "scout", "The scout", "It happens the way he saw it", "It is a child", "Rainoc is proud. It doesn't help", "Mays gives him back the gun, a vial, and an invitation; he takes the vial", needs=["fixed cinematic (D12): no player input, no graphic close-up", "scout figure", "Ch14 pp. 112-114 transcription"]),
    ], mandatory=True, after=["q2"], summary="First watch.", on_done=fin("e4", "act2_e5_veyrac"))
    L.quest("q3", "An Artist's Touch", "mays", [
        look("guild", "works", "Look at the work", "Someone here can draw hands", kit="imp_set_scholarly_lectern"),
        par(talk("artisan", "sample", "Get a sample of the charcoal", "Talk about how it was done, and mean it", choices=[("*Ask how the shading was done*", []), ("*Ask to buy a stick*", [])])),
        talk("mays", "back", "Bring it to Mays", "She will use it for summoning. He keeps thinking about the hands", fx=[{"set_flag": "disc_017_found"}]),
    ], offer="A guild in town makes a charcoal Mays wants to try", reward="disc_017: Enchanted Charcoal x1 (item system)", blocked="Stealth and combat ways into the guild need an approved opponent and access route; the conversation route is playable", summary="Get a sample of the guild's charcoal.")
    L.flags["disc_017_found"] = "Discovery disc_017 (guild reward) earned."
    L.discoveries.append(("disc_017", "guild", "Enchanted Charcoal x1"))
    L.quest("q4", "TV on the Radio", "case", [
        fight("abbey", "dead", "The nave", [foe("skeleton", 720, 270), foe("shambler", 800, 316), foe("skeleton", 900, 290)]),
        fight("pinnacle", "necromancer", "The Chainer who stayed", [foe("animator", 780, 290, "necromancer", boss={"name": "Fallen Chainer"}, stats={"hp_mult": 1.6})], boss=True),
        look("pinnacle", "install", "Install the transceiver", "Green light", box="transceiver mount", label="Install", leaves="cd_radio_closed", up=19, fx=[{"set_flag": "act2_e4_abbey_latch"}, {"set_flag": "disc_019_found"}]),
        talk("case", "back", "Tell Case it works", "It was for the finale of Air Force", choices=[("*Stay and watch it*", [bark("[Placeholder: fifteen seconds of Air Force]")]), ("*Leave him to it*", [])]),
    ], offer="Case needs a transceiver somewhere high, and would rather not say why", reward="disc_018 is separate", summary="Put a transceiver on top of the ruined abbey.")
    L.flags["act2_e4_abbey_latch"] = "The abbey shortcut is open (disc_019)."
    L.flags["disc_019_found"] = "Discovery disc_019 (abbey shortcut)."
    L.discoveries.append(("disc_019", "pinnacle", "Shortcut: abbey entrance"))
    L.quest("q5", "A Face to Remember", "mother", [
        look("town", "spot", "Find a quiet spot", "Good light, a wall to lean on", kit="imp_set_wood_bench", label="Here", fx=[{"set_flag": "disc_020_found"}]),
        talk("recruit", "sit", "Draw the recruit", "He wants to be useful. So did Evan"),
        talk("mother", "give", "Give her the portrait", "She holds it by the edges", choices=[("*Take the payment she offers*", [{"set_flag": "act2_e4_portrait_paid"}]), ("*Don't take it*", [])]),
    ], offer="A portrait costs more than she has, and he leaves soon", reward="fixed payment, only if accepted (needs crowns)", summary="A mother wants a picture of her son before he goes.")
    L.flags["disc_020_found"] = "Discovery disc_020 (portrait site, character moment)."
    L.flags["act2_e4_portrait_paid"] = "Evan accepted the mother's payment (E4.q5)."
    L.discoveries.append(("disc_020", "town", "Character moment"))
    L.disc(18, "abbey", "side crypt", "The masonry gives", "Silverware x1, Soul Residue x1, Regeneration draught x1")
    L.patrol("abbeyroad", "What walks out of the abbey", foe("skeleton", 620, 270), foe("skeleton", 720, 316), foe("shambler", 820, 290))
    out.append(L)

    # ================================================================ E5
    L = hub("e5", "veyrac", "Fifth Camp, near Veyrac", "Work out what you want.", "7.25", "Mays names the Gate, a knight refuses to turn around, and a boy decides who Evan is.", "act2_crossroads", FL + ["evan_with_rainoc", "act2_e1_done", "act2_e2_done", "act2_e3_done", "act2_e4_done"])
    L.room("camp", "Fifth Camp: clearing", "camp", 1300).room("living", "Living quarters", "camp", 1100).room("tent", "Mays's tent", "interior", 760).room("veyrac", "Veyrac", "rural", 1600).room("school", "Village school", "home", 760, "Safe: nothing hostile here.").room("empty", "Abandoned building", "ruin", 1000)
    L.room("field", "Battlefield wreckage", "abandoned", 1300).room("woods", "Woodland road", "forest", 1300).room("road", "The road", "forest", 1400)
    L.tree({"camp": ["veyrac"]}).connect("camp", "living", "D").connect("camp", "tent", "D").connect("veyrac", "school", "D").connect("veyrac", "empty", "R").connect("camp", "field", "D").connect("camp", "woods", "D", locked={"objective": {"quest": "act2_e5_q2", "id": "order", "done": False}}, bark_="Nobody has sent him that way.").connect("woods", "road", "R")
    camp(L, "camp", "living", CASE["e5"])
    L.npc("tent", "mays2", ("Mays", "mays", True), idle=["She has said what she wanted to say"]).npc("school", "teacher", civ("ostet", 6, "Teacher"), idle=["Sums, then letters, then noise"]).npc("school", "child", civ("ostet", 8, "Child"), idle=["About the same age"])
    L.rest("living").travel("camp")
    L.arrive("Evan does not look at Emera, or at Veraken", needs=["subdued Evan idle"], fx=[])
    L.quest("q1", "An Invitation", None, [
        scene("tent", "pitch", "Mays's tent", "She has plans for him, and room in them for the boy", "Temporary things, limited numbers, reality closing the wound", "The Gate: under Elysium, old, and big enough", said("evan", "You'd really…? You'd kill everyone?", f"{HQ} §21.4 (source-indexed, Ch15)"), said("mays", "I'd do it twice if it would protect Haven.", f"{HQ} §21.4 (source-indexed, Ch15)"), needs=["seated two-shot", "Ch15 pp. 115-121 transcription"], fx=[{"set_flag": "act2_gate_named_evan"}]),
    ], mandatory=True, summary="Mays wants a word.")
    L.flags["act2_gate_named_evan"] = "Mays has told Evan about the Gate (Ch15). Evan's knowledge only."
    K = f"{BP} §15"
    L.quest("q2", "The Last Line of Defense", None, [
        talk("rainoc", "order", "Rainoc's order", "A hunting party, close, and coming this way"),
        fight("woods", "party", "The hunting party", [foe("swordsman", 760, 270), foe("spearman", 840, 316), foe("archer", 1040, 280)]),
        scene("road", "before", "The knight", said("knight", "Stand aside, boy. Imperial business.", K), said("evan", "You can't go any further.", K), said("knight", "And by whose authority?", K), said("evan", "Nobody's. Just… please. Turn around.", K), "The knight lowers his lance", said("knight", "Ah. You're one of them.", K), said("evan", "Yeah.", K), said("knight", "Then may the gods forgive me.", K), said("evan", "Yeah. You too.", K), needs=["mounted Drake Knight"]),
        fight("road", "knight", "The Drake Knight", [foe("drake_knight", 960, 290, "knight", boss={"name": "Drake Knight"})], boss=True),
        scene("road", "mercy", "Finish it", said("knight", "Well? Finish it.", K), "Evan stares at him", said("knight", "I will not beg.", K), said("evan", "I'm not asking you to.", K), "Evan lowers his weapon", said("knight", "What are you doing?", K), said("evan", "Going home.", K), said("knight", "You would leave an enemy alive?", K), said("evan", "You're a person, man. Just… go.", K), needs=["knight kneeling, disarmed", "drake's fate (open)"]),
        talk("rainoc", "report", "Report to Rainoc", said("rainoc", "The hunting party?", K), said("evan", "Taken care of.", K), said("rainoc", "And the knight?", K), said("evan", "He's alive.", K), said("rainoc", "Evan.", K), said("evan", "What?", K), said("rainoc", "He may return with reinforcements. You understand that, don't you?", K), said("evan", "Yeah.", K), said("rainoc", "Then why?", K), said("evan", "Because I didn't have to kill him.", K), said("rainoc", "I thought we'd moved past this.", K), said("evan", "So did I.", K)),
    ], mandatory=True, after=["q1"], reward="core progression", summary="Somebody is coming for the camp.")
    Cc = f"{HQ} §21.4 (source-indexed, Ch16)"
    L.quest("q5", "The Guy Who Saved Me", None, [
        commit("camp", "ready", "Go and sit down", "Once tonight is over, the camp leaves for Kantsville."),
        scene("living", "guard", "Veraken plays guard", "The knife is a sword, the crate is a gate; Evan hears the maxims under it", needs=["Veraken playing guard"]),
        talk("emera", "emera", "Emera", "Punishing himself will not bring anyone back. She does not forgive him either"),
        talk("case", "case", "Case", "Something on the bench, and what you do with broken things"),
        scene("living", "skatepark", "The skatepark", "He draws it in shadow: himself on the bench with a sketchbook, Alex mid-trick, half a smirk", "It comes apart", needs=["shadow drawing of the skatepark and dissolve"]),
        scene("living", "gift", "What Veraken brought", "A stolen vial, for if it would help. Evan puts it in his pocket", said("veraken", "You're the guy that saved me on the street. You'll always be that guy.", Cc), needs=["ichor gift hands", "Ch16 transcription"]),
        scene("living", "decide", "Purpose", "Thousands of minds to the north-west; it was purpose he wanted, not this", "He asks the boy, quietly, to take what they will need", needs=["departure preparations"]),
    ], mandatory=True, after=["q2"], summary="Evan has run out of people to report to.", on_done=fin("e5", "act2_crossroads"))
    L.quest("q3", "Some Assembly Required", "case", [
        fight("field", "machines", "Machines that no longer know him", [foe("construct_drone_swarm", 760, 270), foe("construct_drone_swarm", 840, 316), foe("construct_gunner", 980, 290)], text="Sparking, half blind, firing at everything"),
        take("field", "parts", "Recover the parts", ("repair_parts", "Repair parts"), "Two good couplings and a bad one", kit="cd_salvage_bundle"),
        talk("case", "fit", "Fix it together", "Coupling, then regulator, then swearing", choices=[("*Coupling first*", []), ("*Regulator first, then start over*", [])]),
    ], offer="Case could fix it if the battlefield would give the parts back", reward="disc_021 and disc_022 are separate", summary="Salvage parts for Case from the battlefield.")
    L.quest("q4", "The World Outside", "teacher", [
        par(take("empty", "books", "Books", ("school_books", "School books"), "Damp, readable", box="school books"), take("empty", "paper", "Paper and pencils", ("writing_materials", "Writing materials"), "Enough for a week", box="writing materials"), pull("empty", "benches", "The benches (U)", "two benches", "They scrape across the floor by themselves", kit="imp_furn_short_bench", by_hand=True)),
        talk("teacher", "back", "Bring everything back", "Someone sits on a bench at once"),
        look("school", "draw", "Draw something for them", "A dragon, by popular demand. One of them is about the right age", box="blackboard", label="Draw"),
        talk("teacher", "thanks", "The teacher", "She thanks him for an ordinary afternoon"),
    ], offer="A school, no books, and more children every week", reward="none; an ordinary afternoon", summary="The school in Veyrac needs almost everything.")
    L.disc(21, "field", "spare parts", "Not the ones Case asked for", "Magitek Components x2, Military Processor x1", kit="cd_processor").disc(22, "field", "damaged field storage", "The lock is melted, which helps", "Cognitive Regulator x1").disc(23, "empty", "classroom alcove", "A register, stopped mid-page", kit="imp_set_bookcase").disc(24, "woods", "roadside cache", "Left by someone faster", "Healing draught x2, Coagulant x1", kit="imp_store_crate_open")
    L.patrol("field", "Lost machines", foe("construct_drone_swarm", 620, 270), foe("construct_gunner", 720, 316))
    out.append(L)
    return out
