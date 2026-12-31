"""Sophetia's five hubs (S1 to S5). Source: design/gdd/hub_and_side_quest_design.md §11, §14, §17, §20, §23; bosses in
design/book_one_boss_planning.md §5, §8, §11, §14, §17. Quest titles are the register's. Continuity lock: nothing in this route tells
Sophetia where Evan is or whom he is with."""
from .evan import fin, hub
from .lib import HQ, bark, civ, commit, fight, foe, full, glyph, look, par, said, scene, scry, take, talk

FL = ["act1_complete", "act2_prelude_complete"]
LEARN = ["sophetia_light_lance", "sophetia_aegis", "sophetia_sanctuary"]
TABLE = {"use": ["faction_table"]}


def friends(L, room, x=None):
    L.npc(room, "tulio", idle=["Tulio is thinking about Rose and says he is thinking about supplies"]).npc(room, "gretta", idle=["Gretta sees to whatever is nearest and needs seeing to"])


def levels():
    out = []
    # ================================================================ S1
    L = hub("s1", "refugee_camp", "Refugee Camp", "See them safe.", "7.41", "The people who got out of Couronne, what they need, and what is still in there.", "act2_s2_ardenne", FL)
    L.dev["learn"] = LEARN[:2]
    L.room("camp", "Refugee camp", "road", 1500).room("medical", "Medical tents and chapel", "camp", 1100).room("shelters", "Shelters", "road", 1200).room("cityroad", "Road to Couronne", "abandoned", 1100).room("streets", "Ruined streets", "ardenne", 1500)
    L.room("annex", "Witch Hunter annex", "stone", 1200).room("barracks", "Ruined barracks", "garrison", 1200).room("cathedral", "Cathedral", "temple", 1200).room("crypt", "Cathedral crypt", "crypt", 1100).room("depot", "Supply depot", "ruin", 1300)
    L.connect("camp", "medical", "D").connect("camp", "shelters", "L").connect("camp", "cityroad", "R").connect("cityroad", "streets", "R").connect("streets", "annex", "D").connect("streets", "barracks", "D").connect("streets", "cathedral", "D").connect("cathedral", "crypt", "R")
    L.connect("streets", "depot", "R", locked={"objective": {"quest": "act2_s1_q1", "id": "ready", "done": False}}, bark_="Not alone with that in there. Not yet.").connect("barracks", "cityroad", "D", locked={"not_flag": "disc_048_found"}, bark_="Latched from this side.", label="Side latch: back to the road", oneway=True)
    friends(L, "camp")
    L.npc("camp", "organiser", civ("ardenne", 4, "Supply organiser"), idle=["Flour, lamp oil, bandages, in that order"]).npc("medical", "acolyte", civ("ardenne", 11, "Chainer acolyte"), idle=["He has not slept, and is polite about it"]).npc("medical", "patient", civ("ardenne", 7, "Wounded refugee"), idle=["She asks if it followed them"]).npc("shelters", "volunteer", civ("ardenne", 2, "Volunteer"), idle=["He used to be a cooper"]).npc("shelters", "widow", civ("ardenne", 8, "Refugee"), idle=["Half a ration, and she gives half of that away"])
    L.rest("camp", "camp bed", "imp_med_plain_cot").travel("camp")
    S = f"{HQ} §11.3 (sample, for review)"
    L.arrive("a few hundred people and forty tents", said("sophetia", "We need to get these people somewhere safe. Then we can follow him.", S), said("tulio", "And if he reaches another town first?", S), said("sophetia", "I know. Believe me, I know.", S), needs=["refugee camp dressing"])
    L.quest("q3", "The Leylines", None, [
        talk("gretta", "church", "Ask Gretta what the Church knows", "The ritual sat on a leyline, and the Church keeps lists of those"),
        look("annex", "records", "The damaged ward", "Someone broke this from the inside", box="broken ward", fx=[{"set_flag": "disc_047_found"}]),
        fight("annex", "hunter", "The last man in the archive", [foe("witch_hunter", 800, 290, "hunter", ai={"vars": {"speed_mult": 1.1}}, stats={"hp_mult": .8}, boss={"name": "Maddened Witch Hunter"})], boss=True, text="He is guarding it from everyone, including her"),
        take("annex", "map", "Take the leyline map", ("leyline_map", "Leyline map"), "Lines, and a city on one of them", box="archive chest"),
        talk("tulio", "review", "Look at it together", "It says where. It does not say where next", fx=[{"set_flag": "act2_leyline_map"}]),
    ], mandatory=True, reward="the leyline map", summary="Church records might say where Rainoc goes next.")
    L.flags["disc_047_found"] = "Discovery disc_047 (Church leyline records)."
    L.discoveries.append(("disc_047", "annex", "Lore: Church leyline records"))
    L.flags["act2_leyline_map"] = "Sophetia has the Church's leyline map (S1.q3)."
    L.quest("q1", "Scavengers", "organiser", [
        par(take("streets", "food", "Food from the storerooms", ("refugee_provisions", "Provisions"), "Untouched. Whoever stored it isn't coming back", kit="imp_food_provision_basket"), take("streets", "medicine", "Medicine", ("refugee_medicine", "Medical bundle"), "Enough for the worst of them", kit="imp_med_medical_satchel")),
        fight("streets", "looters", "Other people had the same idea", [foe("bandit", 900, 270), foe("bandit", 980, 316), foe("highwayman", 1080, 290)]),
        commit("streets", "ready", "Open the last depot", "When the wagons are loaded the camp leaves for Ardenne.", needs="act2_s1_q3", needs_text="Not before they have the Church's map. Without it they would be leaving with nowhere to go."),
        fight("depot", "horror", "The Couronne Horror", [foe("couronne_horror", 860, 290, "horror", boss={"name": "Couronne Horror"})], boss=True),
        look("depot", "stores", "The stores behind it", "Enough", kit="imp_vehicle_imperial_supply_wagon", box="stores", label="Load up"),
        scene("camp", "distribute", "Enough for everyone", "Nobody pushes. Somebody starts to sing and is told to stop", "They leave for Ardenne in the morning", needs=["distribution tableau", "wagons leaving"]),
    ], mandatory=True, when={"objective": {"quest": "act2_s1_q3", "id": "church", "done": True}}, offer="The camp needs what the city left behind", reward="core progression", summary="The camp is out of almost everything.", on_done=fin("s1", "act2_s2_ardenne"))
    L.quest("q2", "Illness of the Mind and Soul", "acolyte", [
        look("streets", "witness", "Where the old man fell", "A sandal, a prayer book, a smear", box="marked street"),
        take("streets", "chain", "The master's Chain", ("chainers_chain", "The mentor's Chain"), "Heavier than it looks", box="a Chain in the rubble"),
        talk("acolyte", "back", "Bring it to the acolyte", "He holds it. Some of the shouting stops. Not all of it", fx=[{"set_flag": "act2_s1_chain_returned"}]),
    ], offer="His master's Chain is still in the city", reward="a calmer tent", summary="A young acolyte is tending people he can't help.")
    L.flags["act2_s1_chain_returned"] = "S1.q2: the acolyte has his mentor's Chain (reaction in Ardenne)."
    L.quest("q4", "Forearmed", "volunteer", [
        fight("barracks", "squatters", "The barracks", [foe("brigand", 820, 280), foe("bandit", 900, 316), foe("poacher", 1040, 290)]),
        take("barracks", "arms", "The weapon crates", ("weapon_shipment", "Weapon crates"), "Imperial issue, never opened", kit="imp_mil_melee_weapon_rack", box="weapon crates"),
        look("barracks", "latch", "The side latch", "Shorter this way", box="side latch", label="Unlatch", fx=[{"set_flag": "disc_048_found"}]),
        talk("volunteer", "back", "Bring them back", "It won't be enough. It is something to hold", fx=[{"set_flag": "act2_s1_volunteers_armed"}]),
    ], offer="They would like to be able to stand in front of their children", reward="a guarded perimeter", summary="The volunteers want weapons from the old barracks.")
    L.flags["disc_048_found"] = "Discovery disc_048 (barracks side latch)."
    L.discoveries.append(("disc_048", "barracks", "Shortcut: ruined barracks return"))
    L.flags["act2_s1_volunteers_armed"] = "S1.q4: the volunteers are armed (reaction in Ardenne)."
    L.quest("q5", "The Corpse Taker", "widow", [
        fight("cathedral", "dead", "The nave", [foe("shambler", 760, 270), foe("shambler", 840, 316), foe("skeleton", 940, 290)]),
        fight("crypt", "necromancer", "The necromancer", [foe("animator", 760, 290, "necromancer", boss={"name": "The corpse taker"})], boss=True),
        look("crypt", "rest", "Lay them straight", "It is all she can do for them", box="the disturbed dead", label="Kneel", fx=[{"set_flag": "act2_s1_dead_at_rest"}]),
        talk("widow", "back", "Tell the families", "Now they can mourn"),
    ], offer="Her husband died in the city. Someone has seen him walking", reward="families can mourn", summary="The dead are walking near the cathedral.")
    L.flags["act2_s1_dead_at_rest"] = "S1.q5: the necromancer is dead (reaction in Ardenne)."
    L.disc(45, "streets", "civilian storage", "No one's, now", "Bandages x2, Lesser Mana draught x1", kit="imp_ruin_spilled_supply_cache")
    L.disc(46, "cathedral", "alcove inscription", "Behind the third saint", "Rune of Focus x1, Bone Fragments x2")
    L.patrol("crypt", "The unquiet crypt", foe("shambler", 620, 270), foe("skeleton", 720, 316), foe("skeleton", 820, 290))
    out.append(L)

    # ================================================================ S2
    L = hub("s2", "ardenne", "Ardenne", "Find his trail.", "7.42", "A town that works, a small guild nobody thanks, and a place where something was tried.", "act2_s3_fort_grossir", FL + ["act2_s1_done", "act2_leyline_map"])
    L.dev["learn"] = LEARN
    L.room("market", "Ardenne market", "ardenne", 1800).room("guild", "Mage guild", "guild", 1000).room("quarter", "Refugee quarter", "road", 1300).room("outskirts", "Outskirts", "rural", 1500).room("water", "Watercourse", "forest", 1300)
    L.room("catacombs", "Catacombs", "crypt", 1300).room("deep", "Catacombs: central ward", "crypt", 1100).room("trail", "Investigation trail", "forest", 1300).room("site", "Experiment site", "mist", 1000)
    L.connect("market", "guild", "D").connect("market", "quarter", "L").connect("market", "outskirts", "R").connect("outskirts", "water", "R").connect("outskirts", "catacombs", "D").connect("catacombs", "deep", "R").connect("deep", "outskirts", "D", locked={"not_flag": "disc_050_found"}, bark_="The mechanism is dead.", label="Restored passage", oneway=True)
    L.connect("market", "trail", "D", locked={"objective": {"quest": "act2_s2_q1", "id": "brief", "done": False}}, bark_="She should hear what the guild knows first.").connect("trail", "site", "R", locked={"objective": {"quest": "act2_s2_q1", "id": "ready", "done": False}}, bark_="Something is wrong with the air past here.")
    friends(L, "market")
    L.npc("guild", "scholar", civ("ardenne", 1, "Guild scholar"), idle=["Three shelves. There used to be a library"]).npc("guild", "rival", civ("ardenne", 3, "Guild researcher"), idle=["He has a theory. It is the wrong one, says the scholar"]).npc("quarter", "family", civ("ardenne", 7, "Refugee"), idle=["She remembers Sophetia. She isn't sure how to say it"]).npc("quarter", "medic", civ("ardenne", 5, "Aid worker"), idle=["Everyone is alive. That is as far as it goes"])
    L.npc("market", "townsman", civ("ardenne", 10, "Townsman"), idle=["Mages. When the well breaks, suddenly everyone knows one"]).npc("outskirts", "accused", civ("ardenne", 6, "Hedge mage"), idle=["She has packed, just in case"]).npc("outskirts", "official", civ("ardenne", 9, "Town official"), idle=["He would like this to be simple"])
    L.shop("guild", "supplier", civ("ardenne", 2, "Guild supplier"), "S2: Rune of Radiance, Rune of Economy, Warded Vestments, Sapphire Ring; healing and Mana draughts").rest("guild", "guest cot", "imp_med_plain_cot").travel("guild")
    S = f"{HQ} §14.3 (illustrative)"
    L.arrive("a market day; familiar faces in line for bread instead of water", needs=["returning refugees"], fx=[])
    L.quest("q1", "The Trail of Ash", None, [
        talk("scholar", "brief", "The guild's briefing", said("scholar", "We've measured it three times. It cannot be doing that.", S), said("sophetia", "And yet it is.", S), said("scholar", "Do you have any idea how much Elysian research the Church destroyed? Gods know how much of it we could have used now.", S), "Their investigator went out nine days ago"),
        par(look("trail", "camp", "The investigator's camp", "Notes weighed down with a stone", kit="imp_ruin_extinguished_tripod_hearth", box="cold camp"), look("trail", "ash", "Ash", "Laid in a line. Nobody spills a line", box="line of ash"), look("trail", "boots", "Boot prints", "Not Imperial issue", box="boot prints")),
        commit("trail", "ready", "Go on to the site", "Whatever is there, she will have to follow where it points."),
        fight("site", "entity", "What was left behind", [foe("ardenne_stalker", 720, 290, "entity", boss={"name": "Ardenne Entity"})], boss=True, text="It stands very still. Then it isn't there"),
        look("site", "evidence", "The warlocks' notes", "A direction, a date, a hand she has seen before", box="abandoned research", label="Take the pages"),
        talk("scholar", "report", "Report to the guild", "Fort Grossir lies that way. So does everything Haven is throwing at it"),
    ], mandatory=True, reward="core progression", blocked="The missing investigator's fate is open and never stated", summary="The guild has lost an investigator, and measured something impossible.", on_done=fin("s2", "act2_s3_fort_grossir"))
    for f, line in (("act2_s1_chain_returned", "The boy with the Chain is with the sick ones now. It is quieter"), ("act2_s1_volunteers_armed", "The cooper stands guard at night. He has stopped apologising for it"), ("act2_s1_dead_at_rest", "Her husband has a grave")):
        L.react("family", {"flag": f}, line)
    L.quest("q2", "Those We Saved", "family", [
        talk("medic", "needs", "Ask what's missing", "Blankets, salve, and word of three people"),
        par(talk("townsman", "stores", "The civic stores", "He grumbles, and signs"), look("quarter", "message", "The list of names", "She copies it out so it can travel", box="list of names", label="Copy")),
        talk("medic", "deliver", "Deliver it", "One of the three has been heard of. The other two have not"),
    ], offer="They are safe here. There are still things nobody has time for", reward="a better quarter", summary="Look in on the people from the camp.")
    L.quest("q3", "Academic Disagreement", "rival", [
        look("guild", "control_a", "First test: fire and water", "Steam. Everyone relaxes", kit="imp_set_alchemy_station", label="Test"),
        look("guild", "control_b", "Second test: earth and air", "Dust. As written", kit="imp_set_enchantment_desk", label="Test"),
        look("guild", "anomaly", "Third test: the sample", "Cold flame, falling upward. Again: the same", kit="imp_set_ritual_table", label="Test", fx=[{"set_flag": "disc_051_found"}]),
        talk("scholar", "argue", "Let them argue", "Neither theory survives. Neither scholar minds as much as she expected"),
    ], offer="Two scholars, one sample, no agreement", reward="knowledge", blocked="Exact reactions and their wording need worldbuilding review", summary="Settle an argument at the guild, or at least watch it.")
    L.flags["disc_051_found"] = "Discovery disc_051 (experimental result)."
    L.discoveries.append(("disc_051", "guild", "Lore: limits of elemental theories"))
    L.quest("q4", "Light Beneath the Earth", "scholar", [
        fight("catacombs", "dead", "The restless dead", [foe("skeleton", 760, 270), foe("skeleton", 840, 316), foe("shambler", 940, 290)]),
        glyph("catacombs", "node", "The first ward", "ward stone", "Power flows through a ward and binds.", "The first symbol channels power. The last symbol holds it.", [None, "ward", None], ["flow", "ward", "bind"]),
        glyph("deep", "central", "The central ward", "central ward", "A bound flow, revealed, becomes a ward.", "It begins with what holds and ends with what protects.", [None, "flow", None], ["bind", "flow", "ward"], fx=[{"set_flag": "disc_050_found"}]),
        talk("scholar", "back", "Tell the scholar", "Four hundred years, and it only needed someone to read it"),
    ], offer="The wards under the hill are failing", reward="disc_049 and disc_050", summary="Restore the old wards in the catacombs.")
    L.flags["disc_050_found"] = "Discovery disc_050 (restored catacomb passage)."
    L.discoveries.append(("disc_050", "deep", "Shortcut: catacomb entrance"))
    L.quest("q5", "A Mage's Duty", "accused", [
        talk("official", "stay", "Speak for her", "He will wait. Because it is Sophetia asking"),
        par(look("outskirts", "well", "The shared well", "Every sick house drinks from it", kit="imp_set_open_well", box="well"), look("water", "tracks", "Upstream", "Something large lies down here to sleep", box="flattened reeds")),
        fight("water", "beast", "What sleeps in the water", [foe("stoneback", 860, 290, "beast", boss={"name": "River beast"}, stats={"hp_mult": 1.8})], boss=True),
        take("water", "proof", "Take proof", ("contamination_evidence", "Evidence from the stream"), "Shed scales, and the water around them", box="shed scales"),
        talk("official", "clear", "Clear her name", "She unpacks"),
    ], offer="People are ill, and she is the one who lives alone", reward="a neighbour kept", blocked="The creature is not chosen: a stoneback stands in", summary="A hedge mage is accused of poisoning the town.")
    L.disc(49, "deep", "ward recess", "A second lock, for whoever got this far", "Rune of Economy x1, Enchanted Crystal x1").disc(52, "water", "side path", "A fisherman's things, dry", "Healing draught x1, Antidote x1", kit="imp_belong_boots_and_satchel")
    L.patrol("catacombs", "The restless dead", foe("skeleton", 620, 270), foe("skeleton", 720, 316), foe("shambler", 820, 290))
    out.append(L)

    # ================================================================ S3
    L = hub("s3", "fort_grossir", "Fort Grossir", "Hold the fort.", "7.43", "Haven isn't trying to take the fort. It is trying to make everyone in it tired.", "act2_s4_valcroix", FL + ["act2_s1_done", "act2_leyline_map", "act2_s2_done"])
    L.dev["learn"] = LEARN
    L.room("yard", "Central courtyard", "garrison", 1700).room("command", "Command quarters", "stone", 900).room("barracks", "Barracks and infirmary", "camp", 1200).room("tunnels", "Maintenance tunnels", "tunnel", 1300).room("stores", "Storerooms", "tunnel", 1000).room("towers", "Defensive towers", "tower", 1100).room("wards", "Ward chamber", "crypt", 1000)
    L.room("gate", "Outer gate", "garrison", 1300).room("watch", "Damaged watchpost", "abandoned", 1300).room("siege", "The wall, under attack", "garrison", 1500).room("arena", "Siege platform", "garrison", 1500)
    L.connect("yard", "command", "D").connect("yard", "barracks", "D").connect("yard", "towers", "R").connect("yard", "gate", "L").connect("barracks", "tunnels", "R").connect("tunnels", "stores", "R").connect("towers", "wards", "R").connect("wards", "yard", "D", locked={"not_flag": "disc_055_found"}, bark_="The connector is dark.", label="Tower connector", oneway=True).connect("gate", "watch", "L")
    L.connect("yard", "siege", "D", locked={"objective": {"quest": "act2_s3_q1", "id": "ready", "done": False}}, bark_="The wall is quiet. For now.", label="To the wall", back=False).connect("siege", "arena", "R", back=False)
    friends(L, "yard")
    L.npc("command", "officer", civ("ardenne", 9, "Imperial officer"), idle=["Reports in piles, by how bad they are"]).npc("barracks", "veteran", civ("ardenne", 10, "Veteran"), idle=["He remembers the last time machines came over a wall"]).npc("barracks", "surgeon", civ("ardenne", 5, "Surgeon"), idle=["Next"]).npc("towers", "wardmage", civ("ardenne", 1, "Ward mage"), idle=["Holding. Just"])
    L.npc("watch", "recruit", civ("ostet", 1, "Young recruit"), idle=["He is trying to sound older"], x=300, faction="imperial", if_={"objective": {"quest": "act2_s3_q4", "id": "back", "done": False}}).npc("watch", "scout", civ("ardenne", 10, "Wounded scout"), idle=["Leg's gone quiet. He doesn't like it"], x=380, faction="imperial", if_={"objective": {"quest": "act2_s3_q4", "id": "back", "done": False}})
    L.shop("yard", "quartermaster", civ("ardenne", 2, "Quartermaster"), "S3: Rune of Reflection candidates, warded gear; healing and Mana draughts").rest("command", "officer's cot", "imp_bed_officer_cot").travel("command")
    S = f"{HQ} §17.3 (illustrative)"
    L.arrive("sentries who don't look up when the horses come in; they are looking at the sky", needs=["fort courtyard"], fx=[])
    L.quest("q1", "Death from Above", None, [
        talk("officer", "brief", "Command briefing", said("officer", "They've not even tried to take the fort.", S), said("sophetia", "Then perhaps taking it was never their intention.", S)),
        commit("command", "ready", "Take your place on the wall", "The next wave is the big one. After it, Rainoc's trail won't wait."),
        fight("siege", "first", "The first wave", [foe("construct_drone_swarm", 900, 270), foe("construct_drone_swarm", 980, 316), foe("shrike", 1060, 290), foe("swordsman", 620, 270, "ally_a", ai=TABLE, hostile=False), foe("spearman", 640, 320, "ally_b", ai=TABLE, hostile=False)], res={"type": "survive", "seconds": 40, "ends": "leave", "text": "Hold the wall"}, type_="survive"),
        fight("siege", "second", "The gate crew", [foe("tick", 900, 270), foe("tick", 960, 316), foe("construct_gunner", 1060, 290)]),
        fight("arena", "warhawk", "The Warhawk", [foe("warhawk", 960, 280, "warhawk", boss={"name": "Warhawk"})], boss=True),
        scene("arena", "after", "Quiet", "The fort is still here. Not everyone in it is", "In the wreckage, orders; in the orders, a route: Valcroix", needs=["post-siege state", "Warhawk wreck"]),
    ], mandatory=True, reward="core progression", summary="Something bigger is coming for the fort.", on_done=fin("s3", "act2_s4_valcroix"))
    L.quest("q2", "An Unseen Enemy", "veteran", [
        look("tunnels", "lamp", "A lamp on the floor", "Still warm", kit="imp_light_oil_lantern", box="dropped lamp"),
        fight("tunnels", "ambush", "Something in the pipes", [foe("tick", 820, 270), foe("construct_drone_swarm", 900, 316)], text="Metal, moving when the light doesn't"),
        fight("stores", "nest", "The nest", [foe("tick", 640, 270), foe("tick", 700, 316), foe("construct_gunner", 800, 290)]),
        talk("veteran", "back", "Report", "He asks about the men. She tells him what she saw and no more"),
    ], offer="Two men went to the stores and nobody has seen them since", reward="disc_053 is separate", blocked="The missing soldiers' fates are open and not stated", summary="Men have gone missing below the fort.")
    L.quest("q3", "A Fortress of Light", "wardmage", [
        glyph("towers", "tower", "The tower ward", "tower ward", "Power flows, and is bound.", "What moves must come before what holds.", [None, None], ["flow", "bind"]),
        glyph("wards", "heart", "The heart of it", "ward heart", "Bind the flow and it becomes a ward.", "It ends with what protects.", [None, "flow", None], ["bind", "flow", "ward"], fx=[{"set_flag": "disc_055_found"}, {"set_flag": "act2_s3_wards_lit"}]),
        talk("wardmage", "back", "Tell the ward mage", "Every window on the east side lights up at once"),
    ], offer="Half the wards are out and she has one pair of hands", reward="visible wards in the siege (no required advantage)", summary="Restore the fort's wards.")
    L.flags["disc_055_found"] = "Discovery disc_055 (tower connector)."
    L.discoveries.append(("disc_055", "wards", "Shortcut: internal defence route"))
    L.flags["act2_s3_wards_lit"] = "S3.q3: the fort's wards are restored (visual state only)."
    L.box("siege", "s3_ward_visual", "restored ward", 300, 246, if_={"flag": "act2_s3_wards_lit"}, kit="imp_fort_paired_ward_pylons")
    L.rooms["watch"]["R"]["markers"]["gate"] = {"x": 1180, "y": 290}
    L.quest("q4", "The Price of Courage", "surgeon", [
        look("gate", "gear", "Dropped gear", "A trail of it, heavier things first", kit="imp_ruin_discarded_armor_cluster", box="dropped gear"),
        fight("watch", "machines", "Around the watchpost", [foe("construct_drone_swarm", 820, 270), foe("construct_gunner", 940, 300)]),
        fight("watch", "escort", "Walk them out", [], waves=[{"when": {"elapsed_gte": 3}, "spawns": [foe("construct_drone_swarm", 900, 280, ai={"targeting": {"npcs": True, "prefer": "npc"}})]}], pre=[{"follower": {"add": "s3_recruit", "distance": 34}}, {"follower": {"add": "s3_scout", "distance": 62}}],
              res={"type": "escort", "npcs": ["s3_recruit", "s3_scout"], "marker": "gate", "radius": 110, "text": "Lead them to the gate", "fail_text": "Not like that. Again.", "on_resolve": [{"follower": {"dismiss": "s3_recruit"}}, {"follower": {"dismiss": "s3_scout"}}]}),
        talk("surgeon", "back", "The infirmary", "The recruit asks if he can stay with the other one"),
    ], offer="A patrol is overdue at the watchpost", reward="disc_056 is separate; the survivors come home", summary="Find the patrol that went out to the watchpost.")
    L.quest("q5", "Intelligence and Intent", "officer", [
        par(look("command", "report_a", "A report: couriers", "Three routes cut. None of them held", kit="imp_mil_dispatch_chest", box="report"), look("command", "report_b", "A report: villages", "Nobody hurt. Nobody sleeping either", kit="imp_mil_field_writing_desk", box="report"), look("command", "device", "A captured device", "It does nothing but make a noise at night", box="captured device")),
        talk("officer", "conclude", "What they want", "Not the fort. The people in it, tired and looking the wrong way"),
    ], offer="He has all the pieces and no picture", reward="understanding", summary="Help the command staff read Haven's intentions.")
    L.disc(53, "stores", "maintenance recess", "They were building something out of this", "Military Processor x1, Magitek Components x1").disc(54, "wards", "side ward", "An old mage's private lock", "Rune of Reflection x1").disc(56, "watch", "field supplies", "Left when they ran", "Greater Mana draught x1, Healing draught x1", kit="imp_store_crate_open")
    L.patrol("tunnels", "Machines in the tunnels", foe("tick", 620, 270), foe("construct_drone_swarm", 720, 316))
    out.append(L)

    # ================================================================ S4
    L = hub("s4", "valcroix", "Valcroix", "Follow the reports.", "7.44", "A town with a monument to something Sophetia did.", "act2_s5_monte", FL + ["act2_s1_done", "act2_leyline_map", "act2_s2_done", "act2_s3_done"])
    L.dev["learn"] = LEARN
    L.room("market", "Valcroix market", "calais", 1800).room("memorial", "Victory memorial", "ardenne", 1100).room("records", "Command and records", "guild", 900).room("hospital", "Medical centre", "camp", 1200).room("streets", "Residential streets", "ostet", 1400).room("country", "Countryside", "rural", 1500).room("waystation", "Courier road", "forest", 1300).room("outpost", "Imperial outpost", "abandoned", 1500)
    L.room("h_march", "Fifteen years ago: the march", "road", 1300, "Historical recollection; nothing here can be taken back.").room("h_kingsport", "Fifteen years ago: Kingsport", "haven", 1280, "Old Elysium in the Haven kit (author's reuse rule).").room("h_bastion", "Fifteen years ago: the last bastion", "haven", 1280).room("h_victory", "Fifteen years ago: victory", "haven", 1200)
    L.connect("market", "memorial", "D").connect("market", "records", "D").connect("market", "hospital", "L").connect("market", "streets", "D").connect("market", "country", "R").connect("country", "waystation", "D")
    L.connect("country", "outpost", "R", locked={"objective": {"quest": "act2_s4_q2", "id": "ready", "done": False}}, bark_="Not until she knows what she is walking into.")
    friends(L, "market")
    L.npc("memorial", "elder", civ("ardenne", 10, "Elderly veteran"), idle=["He straightens up when she passes"]).npc("records", "clerk", civ("ardenne", 3, "Requisition officer"), idle=["It is all in order. That is what troubles her"]).npc("hospital", "physician", civ("ardenne", 1, "Physician"), idle=["Beds, then water, then names"]).npc("hospital", "captive", ("Captured serviceman", "haven_enlisted_guard", True), idle=["He is younger than his uniform"]).npc("streets", "mother", civ("calais", 4, "Mother"), idle=["They took the flour, politely"])
    L.shop("market", "merchant", civ("calais", 8, "Merchant"), "S4: warded gear, runes; regeneration and Mana draughts").rest("records", "guest cot", "imp_med_plain_cot").travel("records")
    q = "act2_s4_q1"
    go = lambda room: {"script": [{"fade": {"to": 1, "duration": .4}}, {"wait": .4}, {"go": {"room": f"s4_{room}", "spawn": "start"}}, {"fade": {"to": 0, "duration": .6}}]}
    L.arrive("A Hero of the Empire: an old soldier knows her face, tells the crowd what she did, and thanks her", "Tulio notices how long she takes to answer", needs=["victory memorial", "brief burning-city flashes", "recruits marching past"], fx=[])
    L.quest("q1", "The War We Won", None, [
        look("memorial", "stone", "The inscription", "All of it is true. None of it is what happened", kit="imp_set_healing_shrine", box="inscription", fx=[{"set_flag": "disc_057_found"}]),
        scene("memorial", "recall", "She would rather remember", "The square goes quiet, and then it isn't this square", fx=[go("h_march")], needs=["transition into recollection"]),
        look("h_march", "comrades", "The march", "Everyone around her is certain. So is she", box="marching column", label="Walk with them"),
        look("h_march", "road", "The road to Kingsport", "Smoke, a long way off", box="the road ahead", label="Go on", fx=[go("h_kingsport")]),
        par(look("h_kingsport", "toys", "A doorstep", "Shoes, by size", kit="imp_belong_rag_doll", box="doorstep"), look("h_kingsport", "sky", "The sky", "Dragons, theirs, and what they are doing", box="dragons over the city", label="Look up")),
        look("h_kingsport", "on", "Keep going", "She keeps going", box="burning street", label="Go on", fx=[go("h_bastion")]),
        fight("h_bastion", "bastion", "The last bastion", [foe("construct_gunner", 800, 270), foe("construct_gunner", 880, 316), foe("bulwark", 960, 290)], text="Machines, and the people behind them; she is very good at this"),
        look("h_bastion", "through", "The gate is open", "Ludendorf is next", box="broken gate", label="Go on", fx=[go("h_victory")]),
        look("h_victory", "room", "An ordinary room", "A table laid for four", kit="imp_furn_military_mess_table", box="laid table"),
        scene("h_victory", "cheer", "Victory", "They lift her onto somebody's shoulders", "The monument again. Tulio asks if she wants to leave", needs=["celebration", "young Sophetia look"], fx=[go("memorial")]),
    ], mandatory=True, blocked="The temporary historical kit (stronger light, younger Sophetia) is not specified: her current kit is used; no loot or progress comes from the past", summary="Valcroix remembers her.")
    L.flags["disc_057_found"] = "Discovery disc_057 (memorial inscriptions)."
    L.discoveries.append(("disc_057", "memorial", "Lore: official memory of war"))
    S = f"{HQ} §20.4 (suggested)"
    L.quests["act2_s4_q1"]["no_fight_xp"] = True   # a flashback: the quest pays, its fights do not
    L.quest("q2", "The War We Inherited", None, [
        talk("clerk", "reports", "The reports", "A warlock is taking the road apart, one post at a time"),
        commit("country", "ready", "Go to the outpost", "He is moving. After this, so is she."),
        scene("outpost", "gareth", "He knows who she is", said("gareth", "You're going to lecture me about innocent lives? Wearing that?", S), said("sophetia", "I know what we did.", S), said("gareth", "Then you know why we're here.", S), needs=["Gareth sheet"]),
        fight("outpost", "fight", "Gareth", [foe("gareth", 1000, 290, "gareth", boss={"name": "Gareth"})], boss=True),
        look("outpost", "papers", "What he was carrying", "Marching orders. A name on them she was looking for", box="Gareth's papers", label="Read"),
        scene("outpost", "after", "Nobody cheers", "Tulio says nothing for once", needs=["Gareth's fate (open)"]),
    ], mandatory=True, after=["q1"], reward="core progression", blocked="Gareth's fate after his defeat is open: he yields and leaves", summary="Someone is hunting Imperial soldiers outside Valcroix.", on_done=fin("s4", "act2_s5_monte"))
    L.quest("q3", "The Enemy in the Next Bed", "physician", [
        look("hospital", "residue", "What is hurting him", "Shadow, still in the wound", box="wounded soldier", label="Examine"),
        look("hospital", "supplies", "The physician's list", "Third shelf, blue wax", kit="imp_med_open_physician_kit", box="medicine shelf", label="Fetch"),
        talk("captive", "talk", "The man in the next bed", "Haven, a sister, whether it is true about the dragons"),
        talk("physician", "back", "Help finish the round", "Half the ward would like him moved. The physician does not hear them"),
    ], offer="Magick wounds, and more patients than hands", reward="open", summary="Help at the medical centre.")
    L.quest("q4", "In the Name of the Empress", "mother", [
        par(look("records", "ledger", "The ledger", "Every sack, every signature", kit="imp_set_bookcase", box="ledger", fx=[{"set_flag": "disc_059_found"}]), look("streets", "pantry", "An empty pantry", "Swept clean, by someone with nothing else to do", kit="imp_set_kitchen_cupboard", box="pantry")),
        talk("clerk", "remedy", "Take it to the officer", "It wins the war, he says, and believes it", choices=[("*Ask him to change the allotment*", [{"set_flag": "act2_s4_allotment_revised"}]), ("*Arrange relief from the stores*", [{"set_flag": "act2_s4_relief_arranged"}]), ("*Take it to his superior*", [{"set_flag": "act2_s4_escalated"}])]),
        talk("mother", "back", "Tell the families", "It is a start, and it has a seal on it"),
    ], offer="Everything they took was legal", reward="visible relief", summary="Legal requisitions are leaving families with nothing.")
    for f, t in (("disc_059_found", "Discovery disc_059 (requisition records)."), ("act2_s4_allotment_revised", "S4.q4: the officer revised the allotment."), ("act2_s4_relief_arranged", "S4.q4: relief came from the stores."), ("act2_s4_escalated", "S4.q4: the officer's superior took it up.")):
        L.flags[f] = t
    L.discoveries.append(("disc_059", "records", "Lore: wartime requisitions"))
    L.quest("q5", "Letters Never Sent", "clerk", [
        look("waystation", "bag", "A torn strap", "And a horse that has gone home on its own", box="torn strap"),
        fight("waystation", "beast", "Its territory", [foe("direwolf", 880, 290)]),
        take("waystation", "letters", "Take the letters", ("undelivered_letters", "Undelivered letters"), "Dry, mostly", box="courier's satchel"),
        par(talk("mother", "letter_a", "A letter for a mother", "She reads it standing up"), talk("elder", "letter_b", "A letter for a father", "He asks her to read it to him")),
        look("records", "rose", "Write to Rose", "Three lines. She folds it and puts it away", kit="imp_furn_portable_writing_desk", box="writing desk", label="Write"),
    ], offer="The courier is four days late", reward="the letters arrive", blocked="The courier's fate and the creature are open: a direwolf stands in", summary="A courier and his letters never arrived.")
    L.disc(58, "waystation", "abandoned waystation", "Not the courier's; older than that", "Rare Manuscript x1, Regeneration draught x1", kit="imp_ruin_collapsed_shelter").disc(60, "country", "concealed ward", "Someone hid this from everyone but a mage", "Prism Pendant x1")
    L.patrol("waystation", "Robbers at the waystation", foe("bandit", 620, 270), foe("highwayman", 720, 316), foe("bandit", 820, 290))
    out.append(L)

    # ================================================================ S5
    L = hub("s5", "monte", "Captain Monte's Encampment", "Find out what he is going to do.", "7.45", "An army is gathering at Kantsville, and that is the worst thing it could do.", "act2_crossroads", FL + ["act2_s1_done", "act2_leyline_map", "act2_s2_done", "act2_s3_done", "act2_s4_done"])
    L.dev["learn"] = LEARN
    L.room("ride", "On the road", "rural", 1300, "Horses, the rancher, the bowl.").room("camp", "Monte's encampment", "garrison", 1700).room("quarters", "Companions' quarters", "camp", 1000).room("research", "Research tent", "camp", 1000).room("command", "Command tent", "camp", 900)
    L.room("hills", "Leyline viewpoint, west", "rural", 1200).room("ridge", "Leyline viewpoint, ridge", "mist", 1000).room("lab", "Scholar's laboratory", "guild", 1100).room("settlement", "Affected settlement", "ruin", 1500, mist=[{"id": "fracture", "area": full(1100, 260), "status": ["dread"]}])
    q = "act2_s5_q0"
    L.connect("ride", "camp", "R", locked={"objective": {"quest": q, "id": "bowl", "done": False}}, bark_="Which way?", back=False).connect("camp", "quarters", "D").connect("camp", "research", "D").connect("camp", "command", "D").connect("camp", "hills", "R").connect("hills", "ridge", "R").connect("hills", "lab", "D").connect("camp", "settlement", "D", locked={"objective": {"quest": "act2_s5_q4", "id": "scouts", "done": False}}, bark_="No word from out there yet.")
    friends(L, "quarters")
    L.npc("ride", "rancher", civ("ostet", 5, "Rancher"), idle=["The letter is very official. The horses were very good"]).npc("camp", "soldier", ("Soldier", "imperial_guard_c", True), idle=["He makes the sign of the Chain when he thinks no one is looking"]).npc("camp", "scoutleader", civ("ardenne", 2, "Scout"), idle=["He doesn't want to go back out there"]).npc("command", "sergeant", idle=["The sergeant is protective of the Captain's time"]).npc("command", "monte", idle=["Monte moves a red token, and then moves it back"]).npc("research", "assistant", civ("ardenne", 3, "Research assistant"), idle=["Please don't touch the spoon"])
    L.shop("camp", "quartermaster", civ("ardenne", 9, "Quartermaster"), "S5: Rune of the Zenith candidates, Guardian gear; Greater Mana draught, elixirs").rest("quarters", "cot", "imp_bed_officer_cot").travel("quarters")
    L.arrive("three riders, two of whom can ride", needs=["horseback travel"], fx=[])
    L.quest("q0", "Horses", None, [
        talk("rancher", "horses", "The rancher", "A letter of compensation, a seal, and no real choice for him; she knows"),
        scry("ride", "bowl", "Read the water (U)", "left", .7, "The ripples run west"),
    ], mandatory=True, summary="They need to go faster.")
    S = f"{HQ} §23.4 (proposed)"
    L.quest("q1", "A Different Invitation", None, [
        talk("gretta", "gretta", "Gretta on warlocks", "She has buried people because of warlocks. She says so"),
        scene("quarters", "invite", "What she owes him", said("sophetia", "The last time I saw that boy, I gave him every reason to fear me.", S), said("tulio", "And you believe he'll listen to you now?", S), said("sophetia", "I believe I owe him the opportunity to refuse.", S), needs=["three-way conversation"]),
    ], mandatory=True, after=["q0"], summary="If they find Evan, what then?")
    L.quest("q4", "An Echo of Couronne", None, [
        talk("scoutleader", "scouts", "The scouts' report", "A small settlement, and fog that stayed"),
        par(look("settlement", "table", "A laid table", "Still warm. It has been two days", kit="imp_set_dining_table", box="laid table"), look("settlement", "wall", "Handprints", "On the inside of the wall, all the way up", box="handprints")),
        fight("settlement", "choir", "The Hollow Choir", [foe("hollow_choir", 940, 290, "choir", boss={"name": "Hollow Choir"})], boss=True),
        look("settlement", "fracture", "The fracture", "It is closing. While it was open, one frightened village fed it", box="fracture", label="Study"),
        talk("scoutleader", "back", "Tell them it's over", "She thinks about ten thousand frightened people in one place"),
    ], mandatory=True, after=["q1"], reward="core progression", summary="Scouts have found a village the Mist touched.")
    A = "design/adaptation/chapters/act2_empire.md §13.2"
    L.quest("q5", "Twenty Thousand", None, [
        commit("command", "ready", "Ask to see the Captain", "Whatever he says, she will ride tonight."),
        talk("sergeant", "sergeant", "The sergeant", "The Captain is busy. The sigil says he isn't"),
        scene("command", "map", "The map table", "Red tokens; Couronne crossed out; Haven strikes, withdraws, leaves its machines behind", "Drake Knights. Baron Krieger. Kantsville: twenty thousand", "She sees it before he has finished the sentence", "Monte does not hold with superstition", said("gretta", "If'n ye see the Mist—run.", A), needs=["map table and red tokens", "Monte sheet", "Ch13 transcription"], fx=[{"set_flag": "act2_kantsville_known_sophetia"}]),
        scene("command", "ride", "Kantsville", "Three horses, no rest", needs=["departure on horseback"]),
    ], mandatory=True, after=["q4"], summary="Captain Monte has a map.", on_done=fin("s5", "act2_crossroads"))
    L.flags["act2_kantsville_known_sophetia"] = "Sophetia knows the army is massing at Kantsville (Ch13). Says nothing about Evan."
    L.quest("q2", "That Which Does Not Belong", "assistant", [
        par(look("research", "spoon", "The spoon", "Heavier when nobody is looking at it", box="Mist-altered spoon"), look("research", "control", "An ordinary spoon", "A spoon", kit="imp_cook_utensil_crock", box="ordinary spoon")),
        look("lab", "notes", "The scholar's notes", "Neat, then less neat, then only the word 'again'", kit="imp_set_scholarly_lectern", box="notes"),
        glyph("lab", "seal", "The seal", "sealed cabinet", "Power revealed, then bound.", "Show it first. Then hold it.", [None, None], ["reveal", "bind"]),
        talk("assistant", "back", "Back to the tent", "It isn't a fifth element. It is something that doesn't care about the other four"),
    ], offer="Things recovered from the Mist's edge, behaving badly", reward="disc_061 is separate", blocked="The scholar's fate is open and not stated", summary="Study objects that break the rules.")
    L.quest("q3", "The Shape of the Wound", "tulio", [
        scry("hills", "west", "First reading (U)", "right", .6, "The water leans east, and shivers"),
        scry("ridge", "ridge", "Second reading (U)", "left", .6, "And from here, west"),
        look("ridge", "pattern", "Compare them", "They aren't random. Someone is choosing", box="two readings", label="Compare", fx=[{"set_flag": "disc_062_found"}]),
        talk("tulio", "back", "Show Tulio the map", "A shape, not yet a place"),
    ], offer="With the map and the bowl, there may be a pattern", reward="disc_062", summary="Compare readings along the leylines.")
    L.flags["disc_062_found"] = "Discovery disc_062 (ritual site pattern)."
    L.discoveries.append(("disc_062", "ridge", "Lore: recurring ritual site pattern"))
    L.disc(61, "lab", "sealed compartment", "He locked this away from himself", "Rune of the Zenith x1, Clarity elixir x1", when={"objective": {"quest": "act2_s5_q2", "id": "seal", "done": True}}).disc(63, "settlement", "abandoned shelter", "Packed, and never picked up", "Greater Mana draught x2, Warding elixir x1", kit="imp_store_crate_open").disc(64, "command", "map-table context", "Where people were, and where they are now", kit="imp_mil_campaign_map_table", when={"quest": {"id": "act2_s5_q1", "state": "completed"}})
    L.patrol("hills", "Things in the hills", foe("beyond_crawler", 620, 270), foe("beyond_crawler", 720, 316))
    out.append(L)
    return out
