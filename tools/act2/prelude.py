"""Act II prelude, units 2.01 to 2.17: the fixed canon sequence before the hubs, then the crossroads where the three routes open.
Sources: design/gdd/campaign_map.md (Act II Part 1), design/gdd/act2_three_routes.md §3, design/adaptation/chapters/act2_empire.md.
The village of Avinci is Alainne (register notes 2.08, 2.14)."""
from .lib import Level, bark, civ, fight, foe, full, glyph, look, memory, par, pull, said, scene, sense, take, talk

CH = "design/adaptation/chapters/act2_empire.md"
EV0 = ["awakening_evan", "awakening_alex", "power_telepathy_send_alex", "act1_complete"]
EV1 = EV0 + ["power_telepathy_evan"]
EV2 = EV1 + ["power_precognition_evan"]
AL1 = EV1 + ["power_chronokinesis_alex"]
CALM = ["attack", "offense", "board", "dash", "powers"]


def catch_up(lead, level):   # approved bands (GDD §7, G5/G6): the floor of the stretch that starts here, granted once
    return {"catch_up": {"id": f"act2_{level}", "level": level}}


def levels():
    out = []
    # ---------------------------------------------------------------- 2.01, 2.02
    L = Level("act2_blue_rose_fall", "br", "evan", "The Blue Rose falls", "Hold on.", "2.01", "7.01", "Evan rides the Blue Rose down into the sea, stands off Sophetia on the wet deck, sees the coast, and learns two-way telepathy under Tulio's eyes.",
              next_="act2_xeras_debrief", dev={"flags": EV0}, disabled=["board", "offense", "attack"], ko="A crate takes his legs. Again.")
    L.room("deck", "The Blue Rose, falling", "deck", 1500, "Reactive hazards only; no combat.", hazards=[
        {"id": f"crate_{i}", "kind": "falling", "area": full(x, 60), "cycle": {"period_s": 3.0, "warn_s": .9, "active_s": .5, "phase_s": ph}, "damage_fraction": .12, "stagger_s": .4, "shake": 3} for i, (x, ph) in enumerate(((320, 0), (560, 1.1), (800, 2.0), (1040, .6)))])
    L.room("adrift", "Waterlogged deck", "deck", 1000)
    L.room("tow", "Under tow: Tulio's ship", "ship", 1000)
    L.connect("deck", "adrift", "R", locked={"objective": {"quest": "act2_br_fall", "id": "repair", "done": False}}, bark_="Hold on first.", back=False)
    L.connect("adrift", "tow", "R", locked={"objective": {"quest": "act2_br_fall", "id": "tulio", "done": False}}, bark_="Not yet.", back=False)
    L.npc("adrift", "emera", idle=["Emera catches her breath and checks the coast"]).npc("adrift", "sophetia", idle=["Sophetia keeps her distance and her dignity"]).npc("tow", "tulio", idle=["Tulio does not look at him"])
    L.npc("tow", "emera2", ("Emera", "emera", True), idle=["Emera plays the prisoner"])
    L.arrive("sky and ocean change places; Evan has the rail and nothing else", needs=["tilting deck plate or camera roll", "Evan clinging pose"], fx=[catch_up("evan", 3)])
    L.quest("fall", "Below", None, [
        look("deck", "rail", "Reach the engine rail", "Evan gets a hand on the rail by the engine", box="engine rail", label="Hold on"),
        scene("deck", "repair", "Emera hot-wires the engine", "Emera climbs out to the engine and jumps a cable inches from the turbine", "The ship slows and strikes the sea bow first", needs=["Emera at the engine", "water impact"]),
        scene("adrift", "standoff", "The stand-off", "Emera speaks first; Evan raises his shadows; Sophetia gives her name and order; nobody attacks", needs=["Emera with a plank", "Evan tendrils idle"]),
        look("adrift", "coast", "See the coast", "Mountains. Evan has never seen anything that size stand still", box="the coastline", label="Look"),
        scene("adrift", "tulio", "Tulio finds them", "Captain Lisandro arrives, asks for Rose and turns from grief to rage", "Ropes the boys will not catch; Sophetia ties them herself", needs=["Tulio sheet", "Tulio's ship alongside"]),
        scene("tow", "vow", "Prisoners", "Tulio's vow, Haven's return to the mainland, and what being his guests means", needs=["Tulio sheet"], fx=[{"set_flag": "power_telepathy_evan"}]),
        talk("emera2", "mindvoice", "Send Emera a thought", said("evan", "Play along for now.", f"{CH} §6.2"), "Emera answers inside his head: she wants an apology, later, at home", fx=[]),
    ], mandatory=True, reward="power_telepathy_evan", summary="The Blue Rose is going down.", on_done=[{"end_level": "act2_xeras_debrief"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.03
    L = Level("act2_xeras_debrief", "xd", "alex", "The debrief", "Find out what they want.", "2.03", "7.02", "Alex wakes to a drink and a view, sweeps the building for minds, finds Xeras, and hears what he was for.", next_="act2_alex_cell", dev={"flags": EV1}, disabled=["attack", "offense", "board", "dash"])
    L.room("chamber", "A chamber over the clouds", "chamber", 1000)
    L.npc("chamber", "xeras", idle=["Xeras waits for the next question"], if_={"objective": {"quest": "act2_xd_debrief", "id": "sweep", "done": True}})
    L.arrive("an opulent room above the clouds, a red-eyed aide, clothes and a skateboard laid out", needs=["chamber interior", "red-eyed aide"], fx=[catch_up("alex", 3)])
    L.quest("debrief", "The debrief", None, [
        par(look("chamber", "drink", "Try the bar", "A bottle bursts in his hand; the aide says it happens all the time", box="drinks cabinet"), look("chamber", "door", "Try the door", "Locked, politely", box="door"), look("chamber", "window", "Look out", "Clouds below, no city", box="window")),
        sense("chamber", "sweep", "Reach out for minds (hold V)", "repel", "So many are like his own; one of them notices and shuts him out"),
        scene("chamber", "truth", "What the hospital was for", "Xeras is thanked for nothing; the doctor gets a name: Sadem", "Rose is alive, at Huxley", "Junkies without a place in the world: no one was supposed to notice", said("xeras", "Such elevation requires sacrifice.", "design/gdd/campaign_map.md 2.3"), needs=["shadow tremors cracking glass"]),
    ], mandatory=True, summary="They want something from him.", on_done=[{"end_level": "act2_alex_cell"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.04 to 2.06
    L = Level("act2_alex_cell", "ac", "alex", "The crow", "Get out.", "2.05", "7.03", "A church in Couronne hears that the Heralds are found. In a bare cell Alex draws a sigil, meets Yarth, steps through the dark to the skatepark, and breaks Rose out of Huxley.",
              next_="act2_tulio_ship_escape", dev={"flags": EV1}, disabled=["board", "attack", "offense", "powers"], ko="Not like this. Again.")
    L.room("church", "A small church in Couronne", "temple", 900, "Interlude 2.04 plays here before control passes to Alex.", hide_hero=True)
    L.room("cell", "The cell", "cell", 760)
    L.room("skatepark", "Skatepark, night", "haven", 1200, disabled=["attack", "offense"])
    L.room("ward", "Huxley: ward corridor", "clinic", 1300, "Stealth: two watchers, dark corners.", disabled=["board", "attack", "offense"], stealth={
        "watchers": [{"ref": "npc:ac_guard_hall", "patrol": [520, 900, 46]}], "hide": [{"x": 250, "y": 236, "w": 120, "h": 42}, {"x": 640, "y": 236, "w": 120, "h": 42}, {"x": 980, "y": 236, "w": 120, "h": 42}], "reset": True})
    L.room("roserm", "Huxley: Rose's room", "clinic", 800, disabled=["board", "attack", "offense"])
    L.room("roof", "Huxley: skiff dock", "night", 900, disabled=["board", "attack", "offense"])
    q = "act2_ac_crow"
    L.connect("skatepark", "ward", "R", locked={"objective": {"quest": q, "id": "plan", "done": False}}, bark_="No way down from here yet.", back=False)
    L.connect("ward", "roserm", "R")
    L.connect("roserm", "roof", "R", locked={"objective": {"quest": q, "id": "keys", "done": False}}, bark_="Not without her.", back=False)
    L.npc("ward", "guard_hall", ("Huxley guard", "haven_enlisted_guard", True), idle=["The guard is not here to talk"], x=700)
    L.npc("roserm", "guard", ("Guard with a newspaper", "haven_enlisted_guard", True), idle=["He hasn't looked up"], x=360, face="right", restrain={"effects": [{"quest": {"quest": q, "objective": "guard"}}, bark("[Placeholder: the shadows let go in time; he is breathing]")]})
    L.npc("roserm", "rose", idle=["Rose, cuffed to the bed, taking stock of him"], x=600)
    L.npc("skatepark", "yarth", idle=["The crow on the rail, pleased with itself"])
    L.arrive("Gretta prays to no god in particular; the community's Chain; a report from LaCoeur", said("narrator_voice", "The Crow has found our Heralds.", "design/gdd/campaign_map.md 2.4"), needs=["Gretta sheet", "church interior plate"], fx=[{"script": [{"go": {"room": "ac_cell", "spawn": "start"}}]}])
    L.quest("crow", "The crow", None, [
        par(look("cell", "bed", "Look around", "Every escape plan ends with a screwup like him", box="cot"), look("cell", "mirror", "The mirror", "Too many eyes, antlers, mouths: not his face", box="mirror")),
        look("cell", "ichor", "The vial", "He takes it; the room holds still again", box="ichor vial", label="Take it", fx=[{"sanity": 40}], stay=False),
        scene("cell", "voice", "Something answers", "A voice in the walls offers a pact and keeps its promises", "Soap for the sigil, a bitten thumb for the name", needs=["Beyond voice presentation"]),
        look("cell", "sigil", "Draw the sigil", "The shape closes under his hand", box="sigil on the floor", label="Draw"),
        scene("cell", "yarth", "The crow", "He says the name; ozone and decay; a crow walks out of nothing", "Guards at the door", needs=["sigil art", "Yarth crow sheet", "guards bursting in"], fx=[{"set_flag": "power_chronokinesis_alex"}]),
        look("cell", "step", "The dark corner", "All places are one. He steps", box="the dark corner", label="Step into the dark", fx=[{"script": [{"fade": {"to": 1, "duration": .3}}, {"wait": .3}, {"go": {"room": "ac_skatepark", "spawn": "start"}}, {"fade": {"to": 0, "duration": .5}}]}]),
        talk("yarth", "plan", "Talk to the crow", "Lesson one, invisible eyes everywhere, and the problem of the ground", "He knows exactly where to find a pilot"),
        look("roserm", "guard", "The guard by the bed", "Hold him from behind and let go in time (U), or slip past while he reads", box="newspaper", label="Slip past", stay=False),
        scene("roserm", "rose", "Rose", "She calls him by another name first; the crow is introduced", said("alex", "Can you still fly?", f"{CH} §7.3"), said("rose", "Like a hawk.", f"{CH} §7.3"), needs=["Rose cuffed to the bed", "guard on the floor, breathing"]),
        take("roserm", "keys", "Take the keys and the pistol", ("rose_pistol_key", "Guard's keys"), "Keys for her. The pistol he keeps, for now", box="keys and pistol"),
        look("roof", "skiff", "The skiff", "It is not his, and it is not locked", box="skiff airship", label="Leave", stay=True),
    ], mandatory=True, reward="power_chronokinesis_alex (with Shadow Step)", summary="No way out of the cell. Then something speaks.", on_done=[{"end_level": "act2_tulio_ship_escape"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.07
    L = Level("act2_tulio_ship_escape", "ts", "evan", "Off Tulio's ship", "Get to Emera.", "2.07", "7.04", "Evan paints with smoke, sees trouble before it happens, finds Emera, bluffs a bomb and cuts the rope.", next_="act2_alainne_arrival", dev={"flags": EV1}, disabled=["board", "attack", "offense"], ko="Caught. Back to the cell.")
    L.room("cell", "Below decks: the cell", "ship", 760)
    creak = [{"id": f"board_{i}", "kind": "collapse", "area": full(x, 54), "cycle": {"period_s": 2.8, "warn_s": .6, "active_s": .8, "phase_s": ph}, "damage_fraction": .1, "stagger_s": .5} for i, (x, ph) in enumerate(((300, 0), (560, 1.0), (860, 1.9)))]
    L.room("hold", "Below decks: the hold", "ship", 1300, "Stealth with Precognition: it shows hazards and turns before they happen.", hazards=creak, stealth={"watchers": [{"ref": "npc:ts_drunk", "turn_s": 4}], "hide": [{"x": 420, "y": 236, "w": 110, "h": 40}, {"x": 700, "y": 236, "w": 110, "h": 40}], "reset": True})
    L.room("emcell", "The nicer cell", "ship", 760)
    L.room("deck", "On deck", "deck", 1300)
    q = "act2_ts_escape"
    L.connect("cell", "hold", "R", locked={"objective": {"quest": q, "id": "lock", "done": False}}, bark_="Locked.")
    L.connect("hold", "emcell", "D").connect("hold", "deck", "R", locked={"objective": {"quest": q, "id": "plan", "done": False}}, bark_="Not without Emera.", back=False)
    L.npc("hold", "drunk", ("Drunk crewman", "civ_calais_04", True), idle=["He is busy with the rum"], x=980)
    L.npc("emcell", "emera", idle=["Emera is already working on the plan"]).npc("deck", "tulio", idle=["Tulio is not in a talking mood"], x=1050)
    L.arrive("a cell, a lantern, smoke; Evan draws in it without a pencil", needs=["Evan smoke drawing"], fx=[])
    L.quest("escape", "They don't know that", None, [
        look("cell", "smoke", "Draw in the smoke", "Lines hang in the air where his fingers were", box="lantern smoke", label="Draw"),
        scene("cell", "sight", "Extra eyes", "He sees the guard drop the cup before the guard drops the cup", needs=["precognition ghost of the guard"], fx=[{"set_flag": "power_precognition_evan"}]),
        pull("cell", "lock", "Work the lock (U)", "cell lock", "The bolt slides without a key", by_hand=False),
        talk("emera", "plan", "Find Emera", "Ten kegs of rum, one bomb that does not exist", said("evan", "They don't know that.", f"{CH} §7.4")),
        scene("deck", "bluff", "The bluff", "The crew runs to save the rum", "Emera goes down the tow rope", needs=["crew scatter", "Emera on the rope"]),
        look("deck", "wheel", "The wheel", "A sword through the steering column", box="ship's wheel", label="Smash it"),
        look("deck", "rope", "The tow rope", "Shadow, sharpened", box="tow rope", label="Cut it"),
        scene("deck", "aground", "Aground", "Tulio swears an oath on his mother's name; Sophetia watches and lets them go", said("evan", "Um… sorry for the mess.", f"{CH} §7.4"), needs=["ship runs aground"]),
    ], mandatory=True, reward="power_precognition_evan (with the Blade form)", summary="Find Emera and get off this ship.", on_done=[{"end_level": "act2_alainne_arrival"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.08
    L = Level("act2_alainne_arrival", "av", "alex", "Alainne: arrival", "Find her somewhere to lie down.", "2.08", "7.05", "Alex half carries Rose out of the forest and into Alainne, plays the hostage taker badly, and keeps to the lantern light because his eyes glow.", next_="act2_blue_rose_wreck", dev={"flags": AL1}, disabled=["board", "attack", "offense"])
    L.room("edge", "Edge of the forest", "forest", 1300)
    L.room("village", "Alainne: village street", "rural", 1500)
    L.room("tavern", "Alainne: tavern", "tavern", 800)
    q = "act2_av_arrival"
    L.connect("edge", "village", "R", locked={"objective": {"quest": q, "id": "carry", "done": False}}, bark_="Rose first.").connect("village", "tavern", "D", locked={"objective": {"quest": q, "id": "lantern", "done": False}}, bark_="Not until his eyes are out of the dark.")
    L.npc("edge", "rose", idle=["Rose: one hand on her side, one eye on him"], x=200)
    L.npc("edge", "yarth", idle=["The crow has flown ahead: north, then up"])
    L.npc("village", "villager_a", civ("ostet", 2, "Villager"), idle=["She looks at the skateboard, then at him"]).npc("village", "villager_b", civ("ostet", 5, "Villager"), idle=["He pulls his boy a little closer"])
    L.npc("tavern", "keeper", civ("ostet", 7, "Bartender"), idle=["The bartender keeps wiping the same cup"])
    L.arrive("the skiff is down for good; plains, a forest, no city anywhere", said("alex", "I hotwired it.", f"{CH} §8.1"), needs=["landed skiff"], fx=[])
    L.quest("arrival", "Slow us down is all", None, [
        talk("rose", "carry", "Help Rose walk", "He puts her arm over his shoulder and says she is slowing them down", fx=[{"follower": {"add": "av_rose", "distance": 30, "speed": 70, "transitions": True}}]),
        scene("village", "eyes", "Your eyes", said("rose", "Stay close to the lanterns… Your eyes glow.", f"{CH} §8.1"), "Out-of-place clothes, a board, and a very bad hostage act", staged=False),
        look("village", "lantern", "Stand in the lantern light", "In the light he is just a boy with strange shoes", kit="imp_set_street_lantern", box="lantern", label="Stay in the light"),
        scene("tavern", "table", "The tavern", "Witches or wyrds, says the bartender; Alex's shadow moves on its own", "Rose pays with the coin sewn into her sleeve", "Whose war it was, and who should be forgiven for it", needs=["seated tavern poses", "writhing shadow"]),
        scene("tavern", "stairs", "The stairs", "Her legs go; a shadow catches her before he does", said("alex", "Don't you go dying on me.", f"{CH} §8.1"), needs=["shadow catch"]),
    ], mandatory=True, summary="Rose needs a bed. Alex needs everyone to stop staring.", on_done=[{"follower": {"dismiss": "av_rose"}}, {"end_level": "act2_blue_rose_wreck"}],
        blocked="Conspicuousness (eye glow in the dark, E12) has no approved mechanic: only the lantern beat is playable")
    out.append(L)

    # ---------------------------------------------------------------- 2.09, 2.10
    L = Level("act2_blue_rose_wreck", "bw", "sophetia", "The wreck", "Look at what they left.", "2.10", "7.06", "An unnamed officer draws above Couronne. On the beach Sophetia reads the wreck, survives the trap, feels the Aether tear, and parts from Tulio.", next_="act2_couronne_streets", dev={"flags": EV2}, ko="Up. Look again.")
    L.room("overlook", "Above Couronne", "night", 900, "Interlude 2.09.", hide_hero=True)
    L.room("beach", "The beach", "beach", 1400)
    L.npc("beach", "tulio", idle=["Knaves, says Tulio, and several other things"], x=1180)
    L.arrive("Lieutenant (unnamed) kneels on old flagstones above the candlelit city and begins to draw", needs=["Mays silhouette", "Couronne skyline at night"], fx=[catch_up("sophetia", 2), {"script": [{"go": {"room": "bw_beach", "spawn": "start"}}]}])
    L.quest("wreck", "Resourceful", None, [
        par(look("beach", "hull", "The hull", "Run aground on purpose, or by someone who had never steered", box="wrecked hull"), look("beach", "prints", "Footprints", "Two sets, light, uphill and fast", box="footprints"), look("beach", "engine", "The engine", "Someone clever has been at the array", box="levitator array")),
        glyph("beach", "trap", "Read the spell on the engine (U)", "crude spell", "Power is held, then released all at once.", "It gathers first. Then it is let go.", [None, None], ["bind", "flow"]),
        scene("beach", "blast", "Get back", said("sophetia", "Everyone, get back!", f"{CH} §8.3"), "The wreck goes up", needs=["wreck explosion", "burning wreck state"]),
        scene("beach", "tear", "A thing she has felt once", "The Aether opens like a tumorous flower; the last time was the day of the Fall", "She goes to the ritual, Tulio goes after the boy; he swears on his house not to kill him", needs=["Aether distortion over the hills"]),
    ], mandatory=True, summary="Read the wreck before anyone touches it.", on_done=[{"end_level": "act2_couronne_streets"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.11 to 2.13
    L = Level("act2_couronne_streets", "cs", "evan", "Couronne", "Get through the city unseen.", "2.11", "7.07", "Evan and Emera slip in with the pilgrims, lose their only part to a pickpocket, catch him, and make enemies of the city guard. Above the city the ritual goes wrong.", next_="act2_alainne_inn", dev={"flags": EV2}, ko="Winded. Get up.")
    L.room("gate", "Pilgrim gate", "ardenne", 1400)
    L.room("docks", "Couronne docks", "calais", 1400)
    L.room("alley", "Slum alleys", "ruin", 1300)
    L.room("ruin", "The burned temple above the city", "temple", 1000, "Cinematic 2.12 (Sophetia against Rainoc) and interlude 2.13.", hide_hero=True)
    q = "act2_cs_thief"
    L.connect("gate", "docks", "R").connect("docks", "alley", "R", locked={"objective": {"quest": q, "id": "missing", "done": False}}, bark_="Emera first.")
    L.npc("gate", "pilgrim", civ("ardenne", 3, "Pilgrim"), idle=["A prayer, a cough, a blister"]).npc("gate", "emera", idle=["Emera keeps her head down and her hood up"])
    L.npc("docks", "sailor", civ("calais", 6, "Sailor"), idle=["He leers. Emera has seen better"])
    L.npc("alley", "veraken", idle=["The boy, cornered, looking for the next door"], if_={"objective": {"quest": q, "id": "snag", "done": True}})
    L.arrive("eyes down among the pilgrims; the glow is a liability here", needs=["pilgrim crowd", "hooded Evan and Emera"], fx=[])
    L.quest("thief", "You can't lie to me, kid", None, [
        look("docks", "part", "Look for a way home", "A silver component worn as a bracelet, a crowd, a boy who bumps into her and apologises", box="dock stalls"),
        scene("docks", "missing", "It's gone", "The part is gone, Evan takes it on himself, and Emera tells him to stop", "He says he is afraid. She says they are in this together", needs=["Veraken bump", "Evan and Emera close talk"]),
        par(look("alley", "turn_a", "The first corner", "A loose shutter, still swinging", box="swinging shutter"), look("alley", "turn_b", "The second corner", "Wet footprints, small", box="wet footprints")),
        pull("alley", "snag", "Trip him (U)", "the running boy", "A shadow takes his ankle"),
        talk("veraken", "mind", "Ask him where it is", said("evan", "You can't lie to me, kid… I'm already in your head.", f"{CH} §8.4"), "He lies anyway"),
        fight("alley", "guards", "The city guard", [foe("couronne_guard", 760, 270, hostile=False), foe("couronne_guard", 840, 316, hostile=False), foe("couronne_guard", 930, 290, hostile=False)], text="They know the boy and they start with him; Evan is on the ground before he decides anything"),
        scene("alley", "run", "Mage", "Someone shouts the word; Veraken knows where to hide", needs=["fist of tendrils", "axe dodge preview"], fx=[{"script": [{"fade": {"to": 1, "duration": .4}}, {"wait": .4}, {"go": {"room": "cs_ruin", "spawn": "start"}}, {"fade": {"to": 0, "duration": .6}}]}]),
        scene("ruin", "ritual", "Sophetia and the swordsman", "Three warlocks around a fissure; one holds her off", "Stone, light, mirrors, darkness; he is always already gone", "He names himself: Captain Junji Rainoc", "She breaks away and the beads go up behind her; the Mist comes through", needs=["Rainoc sheet", "ritual fissure", "Sophetia full kit staging", "bead web"]),
        scene("ruin", "summoning", "And in They poured", "A cut finger, a crimson star, a thousand voices glad to be asked", needs=["abstract summoning plate"]),
    ], mandatory=True, summary="In with the pilgrims, down to the docks, out by night.", on_done=[{"end_level": "act2_alainne_inn"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.14
    L = Level("act2_alainne_inn", "ai", "alex", "Alainne: the inn", "Sit with her.", "2.14", "7.08", "A red moon, a feverish pilot, and the truth about Project Seven.", next_="act2_couronne_mist", dev={"flags": AL1}, disabled=CALM)
    L.room("room", "Alainne: inn room, night", "home", 700)
    L.npc("room", "rose", idle=["Rose has gone quiet"], x=420).npc("room", "yarth", idle=["Yarth, on the sill, being patient"], x=600)
    L.arrive("ruddy moonlight; Alex can't sleep", needs=["inn room at night, window and bed", "tentacle helping Rose sit up"])
    L.quest("night", "Project Seven", None, [
        talk("rose", "seven", "Talk to Rose", "What the study was, what the aptitude test measured, and that he scored average", "His father was a mage"),
        talk("yarth", "destined", "Listen to the crow", said("yarth", "Very special-unique, Alex. Destined.", f"{CH} §9.3")),
        look("room", "torch", "Look out of the window", "Far off, like a torch on the horizon: Evan", box="window", label="Reach out"),
    ], mandatory=True, summary="She can't sleep either.", on_done=[{"end_level": "act2_couronne_mist"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.15, 2.16
    L = Level("act2_couronne_mist", "cm", "evan", "The Mist", "Earn the boy's help.", "2.15", "7.09", "Evan reads a life he was not offered, makes a deal with Veraken, runs from the Mist, and has to outlast Tulio.", next_="act2_couronne_outskirts", dev={"flags": EV2}, ko="No. Again.")
    L.room("shack", "Veraken's shack", "interior", 760, disabled=["board", "attack", "offense"])
    L.room("slums", "The slums, running", "abandoned", 1300, "Chase: the Mist front advances. It does not hurt a warlock; being overtaken means trying again.", mist=[{"id": "front", "area": full(-240, 200), "toward": "right", "speed": 58, "limit": 1080, "status": ["dread"], "if": {"objective": {"quest": "act2_cm_mist", "id": "call", "done": True}}}])
    L.room("court", "Ruined courtyard", "ruin", 1200)
    q = "act2_cm_mist"
    L.connect("shack", "slums", "R", locked={"objective": {"quest": q, "id": "call", "done": False}}, bark_="The boy is still talking.", back=False)
    L.connect("slums", "court", "R", locked={"objective": {"quest": q, "id": "run", "done": False}}, bark_="Keep moving.", back=False)
    L.npc("shack", "veraken", idle=["Veraken, near the door, always near the door"], x=430).npc("shack", "emera", idle=["Emera is watching both of them"], x=250)
    L.npc("court", "veraken2", ("Veraken", "veraken", True), idle=["He has hold of Evan's trouser leg"], x=330)
    L.arrive("a shack with one blanket; the part is already sold", needs=["shack interior"], fx=[])
    L.quest("mist", "Kindred", None, [
        memory("shack", "dive", "The boy's memory", "act2_veraken_memory", ["hunger, and rain through the roof", "hands that hit", "a doorway, and everyone walking past it"], "telepathy"),
        talk("veraken", "deal", "Say sorry", "A boot knife, an apology, a deal", said("veraken", "Then you never come near me again.", f"{CH} §10.1")),
        scene("shack", "call", "The call", "The universe lurches; something knows his name; Emera hears nothing", needs=["drifting wood grain", "Beyond voice presentation"]),
        fight("slums", "run", "Run to the wall", [], waves=[{"spawns": []}], res={"type": "escape", "area": full(1120, 100), "fail_after": 45, "text": "Outrun the Mist", "fail_text": "It closes over him. Again."}, type_="clear_encounter"),
        talk("veraken2", "come", "Speak to Veraken", said("evan", "Veraken, come with us.", f"{CH} §10.2")),
        fight("court", "tulio", "Outlast Tulio", [foe("boss_tulio", 820, 290, "tulio", boss={"name": "Tulio"})], boss=True,
              res={"type": "survive", "seconds": 240, "foe": "tulio", "hp_below": .5, "ends": "leave", "text": "Outlast Tulio", "lose_text": "Not yet. Up."}, text="Tulio and six of his crew; the next one will not miss", type_="survive"),
        scene("court", "kindred", "Kindred", "A creature comes down the wall and stops in front of Evan", said("beyond", "Kindred.", f"{CH} §10.3"), said("evan", "Don't let them follow us!", f"{CH} §10.3"), "It obeys, once", needs=["descending creature", "crew scattering", "tunnel crawl", "forest at night"]),
    ], mandatory=True, summary="He read the boy without asking. Now he has to ask.", on_done=[{"end_level": "act2_couronne_outskirts"}])
    out.append(L)

    # ---------------------------------------------------------------- 2.17
    L = Level("act2_couronne_outskirts", "co", "sophetia", "Out of Couronne", "Reach the gate.", "2.17", "7.10", "Sophetia falls back through the outskirts as the Mist comes in, holds the gate with strangers, and meets Gretta.", next_="act2_crossroads", dev={"flags": EV2, "learn": ["sophetia_light_lance", "sophetia_aegis"]})
    L.room("streets", "Falling back", "ardenne", 1400, mist=[{"id": "behind", "area": full(0, 90), "status": ["dread"]}])
    L.room("gate", "The outer gate", "road", 1300)
    q = "act2_co_gate"
    L.connect("streets", "gate", "R", locked={"objective": {"quest": q, "id": "crawlers", "done": False}}, bark_="Not with those behind her.", back=False)
    L.npc("gate", "tulio", idle=["Tulio is counting his crew, and stopping early"], x=520).npc("gate", "gretta", idle=["Gretta cleans her axe on someone's cloak"], x=660)
    L.npc("gate", "survivor_a", civ("ardenne", 7, "Survivor"), idle=["She is holding a shoe that isn't hers"], faction="civilian", x=300).npc("gate", "survivor_b", civ("ardenne", 8, "Survivor"), idle=["He keeps looking back"], faction="civilian", x=380)
    L.arrive("the beads have gone up behind her; the streets are full of things that have no business having legs", needs=["Couronne under Mist"], fx=[])
    L.quest("gate", "Those from beyond", None, [
        fight("streets", "crawlers", "Clear the street", [foe("beyond_crawler", 720, 270), foe("beyond_crawler", 820, 316), foe("skitterer", 900, 290)]),
        fight("gate", "hold", "Hold the gate", [foe("beyond_crawler", 1040, 270, ai={"use": ["faction_table"], "targeting": {"prefer": "npc"}}, hostile=False), foe("beyond_crawler", 1100, 316, ai={"use": ["faction_table"]}, hostile=False)],
              res={"type": "protect", "npcs": ["co_survivor_a", "co_survivor_b"], "seconds": 40, "text": "Keep the survivors safe", "fail_text": "They were too close. Again."}),
        scene("gate", "spider", "The child-faced thing", "Something with an infant's face comes over the barricade; a woman with an axe opens it", "Tulio's wind takes the spray", needs=["spider horror (B11, optional boss, not built)", "Gretta sheet with axe"]),
        talk("gretta", "gretta", "Meet Gretta", "An Outrider, three names of the dead, and a question about the Mist"),
        talk("tulio", "leave", "Leave with them", "The refugees are moving; she is needed there before she is needed anywhere else"),
    ], mandatory=True, summary="Get out ahead of the Mist, with whoever can still walk.", on_done=[{"set_flag": "act2_prelude_complete"}, {"end_level": "act2_crossroads"}],
        blocked="B11 spider horror stays a cinematic (D10); no optional fight is approved in detail")
    L.flags["act2_prelude_complete"] = "Units 2.01 to 2.17 are done: the three routes open."
    out.append(L)
    return out
