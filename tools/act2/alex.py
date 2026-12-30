"""Alex's five hubs (A1 to A5). Source: design/gdd/hub_and_side_quest_design.md §10, §13, §16, §19, §22; bosses in
design/book_one_boss_planning.md §4, §7, §10, §13, §16. Quest titles are the register's."""
import json

from .evan import fin, hub
from .lib import HQ, ITEMS, ROOT, bark, civ, commit, fight, foe, full, look, memory, par, pull, said, scene, take, talk, trail

FL = ["awakening_evan", "awakening_alex", "power_telepathy_send_alex", "power_telepathy_evan", "power_precognition_evan", "power_chronokinesis_alex", "act1_complete", "act2_prelude_complete"]
FL2 = FL + ["power_devour_alex", "act2_a1_done"]
IN = ["board"]
CRATES = lambda code, xs: [{"id": f"{code}_throw_{i}", "sprite": "imp_store_barrel_closed", "pos": {"x": x, "y": y}, "solid": False, "tags": ["telekinesis"], "telekinesis": {"stagger_s": .6}} for i, (x, y) in enumerate(xs)]


def levels():
    out = []
    # ================================================================ A1
    L = hub("a1", "alainne", "Alainne", "Get enough together to leave.", "7.31", "A city kid, an injured hostage who explains everything, and a village that works for a living.", "act2_a2_calais", FL)
    L.room("room", "Alainne inn: Rose's room", "home", 760, disabled=IN).room("inn", "Alainne inn: common room", "tavern", 800, disabled=IN).room("square", "Village square", "rural", 1700).room("farm", "Farm", "rural", 1400, "Workers turn away in their routine; spotted = back to the gate.", stealth={"watchers": [{"ref": "npc:a1_hand_a", "turn_s": 4}, {"ref": "npc:a1_hand_b", "turn_s": 5}], "hide": [], "reset": True}).room("smithy", "Smithy", "smithy", 800, disabled=IN)
    L.room("outskirts", "Outskirts", "road", 1200).room("fork", "Woodland fork", "forest", 1100).room("hunt", "Hunting grounds", "forest", 1300).room("orepath", "Ore road", "forest", 1300).room("cave", "Cave", "cave", 1100).room("road", "The road northeast", "forest", 1500)
    L.connect("room", "inn", "R").connect("inn", "square", "R").connect("square", "farm", "D").connect("square", "smithy", "D").connect("square", "outskirts", "R").connect("outskirts", "fork", "D").connect("fork", "hunt", "R").connect("fork", "orepath", "D").connect("fork", "cave", "D")
    L.connect("outskirts", "road", "R", locked={"objective": {"quest": "act2_a1_q1", "id": "ready", "done": False}}, bark_="Not without Rose.", back=False)
    L.npc("room", "rose", idle=["Rose, propped up, giving directions"], if_={"objective": {"quest": "act2_a1_q1", "id": "ready", "done": False}}).npc("inn", "keeper", civ("ostet", 7, "Innkeeper"), idle=["Room, board, and no questions before noon"]).npc("inn", "traveller", civ("calais", 5, "Traveller"), idle=["He keeps one hand in his coat"])
    L.npc("square", "woman", civ("ostet", 2, "Woman in the square"), idle=["She is still looking at the ground as she walks"]).npc("farm", "farmer", civ("ostet", 5, "Farmer"), idle=["Work's done when it's done"], x=170).npc("farm", "hand_a", civ("ostet", 1, "Farmhand"), idle=["Lifts with his back"], x=620).npc("farm", "hand_b", civ("ostet", 4, "Farmhand"), idle=["Hums"], x=980)
    L.npc("smithy", "smith", civ("calais", 7, "Blacksmith"), idle=["Nothing to hammer until the ore comes"]).npc("fork", "yarth", idle=["The crow finds all of this very funny"]).npc("road", "rose2", ("Rose", "rose", True), idle=["Rose, behind him, breathing carefully"], x=120)
    L.shop("square", "merchant", civ("ostet", 6, "Merchant"), "A1: Skater Hoodie, Skate Shoes, The Jester's Crown; bandages, food, beer and wine").rest("room", "bed", "imp_set_bed").travel("room")
    S = f"{HQ} §10.3 (sample, for review)"
    L.arrive("morning at the inn; the bill, the food, the looks", said("alex", "Yo, how much is that in real money?", S), said("rose", "That is real money.", S), said("alex", "Yeah, no, I know. But, like, how much?", S))
    L.quest("q1", "Gathering supplies", None, [
        talk("rose", "list", "Ask Rose what they need", "Food, a carriage if they can, and somewhere to sleep that isn't this", "He says Evan's name twice without noticing"),
        look("inn", "bottle", "Something to drink", "He looks for a bottle before he looks for breakfast", kit="imp_set_bottle_shelf", box="bottles", label="Look"),
        commit("room", "ready", "Leave with Rose", "They set off together with whatever they have. It will have to be enough."),
        scene("road", "seven", "Seven minds", "The crow warns him; seven people in the trees; Rose behind him", "He tries talking", "They talk about selling them. The leader hits him, and they laugh", needs=["bandit leader blow", "manuscript transcription Ch11", "red star"]),
        fight("road", "bandits", "Hunger", [foe("brigand", 700, 290, "leader", start_state="idle", devour_memory="act2_bandit_leader"), foe("bandit", 820, 264), foe("bandit", 880, 300), foe("bandit", 940, 326), foe("highwayman", 1060, 268), foe("highwayman", 1100, 322), foe("poacher", 1260, 290)], boss=True, to_the_death=True,
              reactions=[{"on": "start", "do": [{"set_flag": "power_devour_alex"}, {"devour": "leader"}]}]),
        scene("road", "after", "What am I?", "Other people's mornings, other people's names", "Rose brings him back, a sentence at a time", needs=["aftermath staging", "stolen-memory overlay", "manuscript transcription Ch11"]),
        look("road", "supplies", "Abandoned supplies", "Rose finds what the bandits left behind: food, blankets, coin enough for the road", kit="imp_ruin_spilled_supply_cache", box="supplies"),
    ], mandatory=True, reward="power_devour_alex; guaranteed provisions", summary="They need food, money and a way onward.", on_done=fin("a1", "act2_a2_calais"))
    L.mem["act2_bandit_leader"] = {"id": "act2_bandit_leader", "format": "shadows2d.memory/1", "source": "devour", "status": "draft", "canon": False, "_notes": "Opt-in Devour flash (GDD proposal, author decision open). Placeholder text.", "fragments": [{"text": "[Placeholder: a winter morning that isn't his]"}]}
    L.quest("q2", "A Hunter's Instinct", "yarth", [
        trail("hunt", "tracks", "Follow the tracks", "Something small, in no hurry"),
        fight("hunt", "game", "The hunt", [foe("deer", 900, 280, hostile=False), foe("rabbit", 820, 310, hostile=False)], ambient=False, res={"type": "survive", "seconds": 25, "ends": "leave", "text": "Take what you can"}, type_="survive"),
        talk("yarth", "back", "Ask the crow how that was", said("yarth", "Just trust-feel, little wolf.", f"{HQ} §10.4 (approved line)")),
    ], offer="The crow thinks it is time he learned where food comes from", reward="ordinary hunting loot (item system)", summary="Yarth wants to teach him to hunt.")
    L.quest("q3", "Missing locket", "woman", [
        par(talk("keeper", "ask", "Ask the innkeeper", "A traveller paid for his room with someone else's silver"), look("square", "chain", "A broken chain", "Three links, near the well", box="broken chain")),
        talk("traveller", "confront", "Confront the traveller", "He gives it back, if he can walk away", choices=[("*Let him go*", [{"give_item": "stolen_locket"}])]),
        talk("woman", "back", "Return the locket", "She closes her hand on it before he can say anything"),
    ], offer="Someone took her locket and she can describe the coat he wore", reward="fixed payment (needs crowns)", summary="A woman in the square has lost a locket.")
    ITEMS["stolen_locket"] = ("Stolen locket", "A1 Missing locket")
    L.quest("q4", "More Ore", "smith", [
        look("orepath", "cart", "Find the shipment", "The cart is over. So is the driver", kit="imp_ruin_overturned_handcart"),
        fight("orepath", "beast", "What did this", [foe("stoneback", 840, 290)]),
        take("orepath", "ore", "Recover the ore", ("ore_shipment", "Ore shipment"), "Heavier than it looks, and it looks heavy", box="ore crates"),
        talk("smith", "back", "Bring it to the smith", "He asks about the driver first"),
    ], offer="A cart of ore was due three days ago", reward="fixed payment (needs crowns)", blocked="The beast is not chosen: a stoneback stands in", summary="The smith's ore never arrived.")
    L.quest("q5", "A “Hard Day's Work”", "farmer", [
        pull("farm", "plough", "Move the plough", "plough", "It slides into the barn. He stretches, for show", kit="imp_set_plough", by_hand=True),
        pull("farm", "harrow", "Move the harrow", "harrow", "Nobody looks round", kit="imp_set_harrow", by_hand=True),
        pull("farm", "hay", "Move the hay cart", "hay cart", "One wheel squeaks. He holds his breath", kit="imp_set_hay_cart", by_hand=True),
        talk("farmer", "back", "Collect your pay", "He was sweating the whole time, honest"),
    ], offer="Everything on this side of the yard needs to be on that side of the yard", reward="fixed payment (needs crowns)", summary="The farmer needs his gear moved.")
    L.quest("q6", "Something in the Dark", "yarth", [
        look("cave", "gear", "Abandoned belongings", "Whoever they were, they left at a run", box="abandoned gear"),
        look("cave", "still", "Stand still", "It is very large and very quiet, and it leans down to look at him", box="the thing in the dark", label="Stand still"),
        look("cave", "near", "Let it come closer", said("yarth", "You needn't be afraid of everything that frightens them, little wolf.", HQ)["text"], box="the thing in the dark", label="Hold out a hand", stay=False),
    ], offer="Something in the cave is not what the villagers think it is", reward="disc_025", blocked="The kindred creature's identity and look are not chosen", summary="Something lives in the cave.")
    L.disc(25, "cave", "adventurer's cache", "They won't be back for it", "No Brakes x1, Gold Trinket x1", when={"quest": {"id": "act2_a1_q6", "state": "completed"}}, kit="imp_store_imperial_trunk").disc(26, "orepath", "hunter's pack", "Hung on a branch and forgotten", "Animal Hide x2, Bandages x2", kit="imp_belong_travel_rucksack").disc(28, "outskirts", "quiet view", "Rose, when she can walk this far, tells him how people here greet each other")
    L.flags["disc_027_found"] = "Discovery disc_027 (hunting ground; ordinary hunting loot)."
    L.discoveries.append(("disc_027", "hunt", "Ordinary hunting loot only"))
    L.patrol("orepath", "Bandits on the ore road", foe("bandit", 620, 270), foe("bandit", 720, 316), foe("poacher", 820, 290))
    out.append(L)

    # ================================================================ A2
    L = hub("a2", "calais", "Calais", "Find someone who can help Rose.", "7.32", "A better inn, a worse conscience, a hedge mage, and the man who comes for her.", "act2_a3_geralt_manor", FL2)
    L.room("room", "Calais inn: room", "home", 760, disabled=IN).room("inn", "Calais inn: common room", "tavern", 800, disabled=IN).room("market", "Calais market", "calais", 1800).room("fields", "Shepherd's fields", "rural", 1500)
    L.room("junction", "Woodland junction", "forest", 1100).room("cache", "Bandit camp", "abandoned", 1300).room("predator", "Predator woods", "forest", 1400).room("smugglers", "Smugglers' hideout", "cave", 1400, colliders=[{"id": "ledge", "x": 420, "y": 230, "w": 26, "d": 60, "h": 44, "art": "invisible"}])
    L.room("cottage", "Hedge mage's cottage", "rural", 1200).room("ground", "Elemental grounds", "forest", 1300)
    L.connect("room", "inn", "R").connect("inn", "market", "R").connect("market", "fields", "D").connect("market", "junction", "D").connect("market", "cottage", "R").connect("cottage", "ground", "R").connect("junction", "cache", "D").connect("junction", "predator", "R").connect("junction", "smugglers", "D")
    L.connect("smugglers", "market", "D", locked={"not_flag": "disc_031_found"}, bark_="Latched from this side.", label="Shortcut to the market", oneway=True)
    L.npc("room", "rose", idle=["Rose, awake, watching the door"]).npc("inn", "keeper", civ("calais", 1, "Innkeeper"), idle=["Such a nice young couple"]).npc("market", "trader", civ("calais", 7, "Trader"), idle=["Business is business"]).npc("fields", "shepherd", civ("calais", 4, "Shepherd"), idle=["Three short. Always three short"]).npc("junction", "yarth", idle=["The crow has opinions about fear"])
    L.npc("cottage", "mage", civ("ardenne", 1, "Hedge mage"), idle=["Herbs, and a look that says she has seen eyes like his"]).shop("market", "merchant", civ("calais", 8, "Merchant"), "A2: Street Jacket, Runner's Hoodie, Lightweight Sneakers, Wolf Fang Necklace; healing draught, antidote, burn salve").rest("room", "bed", "imp_set_bed").travel("room")
    L.arrive("The full Refuge scene (Ch12 pp. 90-93): stolen memories, whiskey, the board", said("yarth", "Spicy water.", f"{HQ} §13.1 (source-indexed, Ch12)"), said("rose", "I'm afraid… for you.", "design/adaptation/chapters/act2_empire.md §12.1"), "He gives her back the pistol; a cigarette; her brother; then the vial and sleep",
             needs=["Ch12 pp. 90-93 transcription", "inn window in sun and dust", "pistol handoff hands", "Alex crying and asleep", "Rose smoking"], fx=[{"set_flag": "ally_rose_armed"}])
    L.quest("q1", "Bitter Medicine", None, [
        talk("rose", "worse", "Check on Rose", "She says it's fine in a voice that isn't"),
        talk("mage", "price", "Ask the hedge mage", "Not money: ingredients, from things that would rather keep them"),
        par(fight("ground", "elementals", "Elementals", [foe("salamander", 760, 270), foe("wisp", 840, 300), foe("salamander", 920, 316)])),
        take("ground", "herbs", "Gather the ingredients", ("elemental_reagents", "Elemental reagents"), "Warm, bright, and gone by tomorrow", box="reagents"),
        commit("ground", "ready", "Go back to the cottage", "Once the mage has what she needs, they will have to leave Calais."),
        scene("cottage", "caught", "The man with the sword", "A Witch Hunter has her by the arm; he looks at Alex's eyes and lets go of her", needs=["Witch Hunter sheet", "mage held at sword point"]),
        fight("cottage", "hunter", "The Witch Hunter", [foe("witch_hunter", 760, 290, "hunter", boss={"name": "Witch Hunter"})], boss=True, to_the_death=True),
        scene("cottage", "treat", "Bitter medicine", "He would not stop, so Alex stopped him; it is not the same as last time and it is", "The mage treats Rose; it helps, it does not cure", "She packs. She has lived here a long time", needs=["defensive kill staging", "treatment scene"]),
    ], mandatory=True, reward="core progression; Rose's treatment", summary="Rose is getting worse.", on_done=fin("a2", "act2_a3_geralt_manor"))
    L.quest("q2", "Patchwork the Past", "yarth", [
        memory("junction", "flash", "Whose memory is this?", "act2_patchwork", ["a split tree", "a marker stone, worn on one side", "a rope across the entrance: step over it"], "devour"),
        look("junction", "tree", "The split tree", "He has never been here. He knows which way to turn", kit="wld_tree_weathered_split_trunk", box="split tree"),
        fight("cache", "rest", "The ones who stayed behind", [foe("bandit", 800, 270), foe("bandit", 860, 316), foe("highwayman", 960, 290)]),
    ], offer="He has other people's memories now. The crow suggests using them", reward="disc_029 is the reward", summary="One of the men he ate knew a place.")
    SHEEP = []
    for i, (a, b) in enumerate((("behind the wall", "at the ditch"), ("in the hedge", "on the path"), ("in the kitchen garden", "halfway there"))):
        SHEEP.append([look("fields", f"s{i}a", f"Sheep {i + 1}: {a}", "It looks at him. It moves exactly far enough", box=f"sheep {i + 1}", label="Shoo", stay=False)])
        SHEEP.append([look("fields", f"s{i}b", f"Sheep {i + 1}: {b}", "Into the pen, as if it had been its own idea" if i < 2 else "Yo, I've fought actual monsters. Why is this thing harder?", box=f"sheep {i + 1}", label="Shoo", stay=False)])
    L.quest("q3", "Counting Sheep", "shepherd", [*SHEEP, talk("shepherd", "back", "Tell the shepherd", "She counts them again, to be sure")], offer="Three of hers are somewhere they shouldn't be", reward="fixed payment (needs crowns)", summary="Bring the shepherd's three sheep home.")
    L.quest("q4", "Sharpening Claws", "yarth", [
        look("predator", "prey", "Old prey", "Clean bones, stacked", box="old prey", fx=[{"set_flag": "disc_032_found"}]),
        trail("predator", "tracks", "Its tracks", "They were behind him the whole time"),
        fight("predator", "pup", "The young one", [foe("giant_spider", 760, 300, stats={"hp_mult": .25})], text="Alex does what the crow says. It is very small"),
        fight("predator", "mother", "The mother", [foe("giant_spider", 880, 290, "mother", boss={"name": "Giant spider"}, stats={"hp_mult": 1.6})], boss=True),
        talk("yarth", "back", "Talk to the crow", "That was fear, he says, before it was hunger"),
    ], offer="Something in these woods hunts better than he does", reward="ordinary loot", blocked="The predator is to be picked from the bestiary: a giant spider stands in (never a canid: canids do not fight Alex, BESTIARY §1); the Devour on the offspring is plain combat until staged", summary="Yarth has found him a teacher.")
    L.flags["disc_032_found"] = "Discovery disc_032 (predator territory, lore)."
    L.discoveries.append(("disc_032", "predator", "Lore: hunting behaviour"))
    L.quest("q5", "No Questions Asked", "trader", [
        fight("smugglers", "guards", "The guards", [foe("bandit", 700, 270), foe("bandit", 780, 316), foe("highwayman", 880, 290)]),
        fight("smugglers", "leader", "The leader", [foe("smuggler_leader", 960, 290, "leader", boss={"name": "Smuggler leader"})], boss=True),
        take("smugglers", "cargo", "Take the shipment", ("smuggled_shipment", "Merchant's shipment"), "Sealed, and lighter than promised", kit="imp_store_crate_closed", fx=[{"set_flag": "disc_031_found"}]),
        talk("trader", "back", "Deliver it", "They were cheating him. He was cheating them. Alex gets paid"),
    ], offer="A shipment, some former partners, and no questions", reward="fixed payment (needs crowns)", summary="Get a merchant's goods back from smugglers.")
    L.flags["disc_031_found"] = "Discovery disc_031 (hideout shortcut) open."
    L.discoveries.append(("disc_031", "smugglers", "Shortcut: hideout exit"))
    L.disc(29, "cache", "hidden cache", "Exactly where he remembers leaving it", "The Highwayman's Mark x1, Uncut Gemstone x1", when={"quest": {"id": "act2_a2_q2", "state": "completed"}}, kit="imp_store_imperial_trunk").disc(30, "smugglers", "smuggler ledge", "A step through the dark and he is on the other side of it", "Silver Trinket x2, Healing draught x1", kit="imp_store_crate_open")
    L.patrol("junction", "Bandits in the wood", foe("bandit", 620, 270), foe("bandit", 720, 316), foe("highwayman", 820, 290))
    out.append(L)

    # ================================================================ A3
    L = hub("a3", "geralt_manor", "Abandoned Geralt Manor", "Get Rose somewhere with walls.", "7.33", "Four walls, mostly. People in the woods who taught themselves. The Church, close behind.", "act2_a4_bellereve", FL2 + ["ally_rose_armed", "act2_a2_done"])
    L.room("hall", "Manor: entrance hall", "stone", 1200, disabled=IN).room("living", "Manor: living quarters", "home", 900, disabled=IN).room("storage", "Manor: storage", "ruin", 800, disabled=IN).room("wing", "Manor: sealed wing", "dream", 1200, disabled=IN).room("grounds", "Manor grounds", "rural", 1300)
    L.room("junction", "Woodland junction", "forest", 1100).room("anomaly", "A matter of seconds", "forest", 1300, hazards=[{"id": f"loop_{i}", "kind": "magic", "area": full(x, 80), "cycle": {"period_s": 3.2, "warn_s": .7, "active_s": 1.0, "phase_s": .8 * i}, "damage_fraction": .1, "stagger_s": .4} for i, x in enumerate((340, 560, 780))])
    L.room("trail", "Apprentice's trail", "forest", 1300).room("village", "Hidden community", "rural", 1400)
    L.connect("hall", "living", "R").connect("hall", "wing", "D").connect("hall", "grounds", "L").connect("living", "storage", "R").connect("grounds", "junction", "L").connect("junction", "anomaly", "D").connect("junction", "trail", "D").connect("junction", "village", "L")
    L.npc("living", "rose", idle=["Rose by the cold hearth"]).npc("hall", "yarth", idle=["The crow likes this house very much"]).npc("village", "healer", civ("ardenne", 1, "Healer"), idle=["She does not ask for money"]).npc("village", "mage_a", civ("ardenne", 3, "Hedge mage"), idle=["He learned from a book with half its pages missing"]).npc("village", "mage_b", civ("ardenne", 6, "Hedge mage"), idle=["Nobody taught her. She just kept doing it"])
    L.npc("village", "apprentice", civ("ardenne", 8, "Apprentice"), idle=["Can he really do that with shadows? Again?"], if_={"quest": {"id": "act2_a3_q4", "state": "completed"}})
    L.rest("living", "blankets by the hearth").travel("living")
    S = f"{HQ} §16.3 (illustrative)"
    L.arrive("Rose can't go further; a house with no one in it", said("rose", "It needs a little work.", S), said("alex", "Yo, it's got four walls. Mostly.", S), said("rose", "Three and a half.", S), said("alex", "See? You're looking at it all negative.", S), needs=["manor exterior"], fx=[])
    L.rooms["village"]["R"]["props"] += CRATES("a3", ((240, 304), (330, 326), (1160, 304), (1240, 322), (440, 262)))
    L.quest("q1", "Sanctuary", None, [
        talk("rose", "pain", "Sit with Rose", "She makes a joke halfway through and doesn't finish it"),
        scene("village", "found", "People in the woods", "Doors close; someone has a hand up; then they see how he holds himself", "Strange gifts, no teachers, nobody to tell: they know this one", needs=["hidden settlement", "wary villagers"]),
        talk("healer", "agree", "Ask for help", "She will come. He asks what it costs. Nothing"),
        talk("mage_a", "belong", "Stay a while", "What it was like, growing up as the odd one. He laughs more than he has in weeks"),
        scene("village", "heal", "Rose can travel", "It takes most of a night; in the morning she can stand, and the healer says to go slowly", needs=["healing scene"], fx=[{"set_flag": "act2_rose_healed"}]),
        commit("village", "ready", "Get ready to leave", "Someone has seen riders. When they come, Alex and Rose will have to go."),
        fight("village", "inquisitor", "The Inquisitor", [foe("chainer_inquisitor", 800, 290, "inquisitor", boss={"name": "Chainer Inquisitor"})], boss=True, text="A Church patrol, and one man who knows exactly what he is looking at"),
        scene("village", "spare", "Let him see where you go", "Alex leaves him alive, on purpose, looking the right way", "They ride after him, not into the village", needs=["Inquisitor kneeling", "diversion staging"]),
    ], mandatory=True, reward="core progression", summary="Rose can't travel. Someone in the woods might help.", on_done=fin("a3", "act2_a4_bellereve"))
    L.flags["act2_rose_healed"] = "The hedge healer treated Rose before Sanctuary's finale (A3): well enough to travel, not fully healed. Alex's hurry undoes some of it, which is the fever of Ch16."
    L.quest("q2", "House of Memories", "yarth", [
        par(look("wing", "dinner", "A family at dinner", "They pass a dish back and forth, forever", box="apparition: dinner"), look("wing", "hall", "An argument", "The same three words, no sound", box="apparition: hallway"), look("wing", "bed", "A bedroom", "Someone is reading to someone", box="apparition: bedroom")),
        look("wing", "entity", "What feeds on it", "Small, curious, not hungry for him", box="curious entity", label="Wait"),
        talk("yarth", "back", "Ask the crow", "Is a place the people, or what they left?"),
    ], offer="The locked part of the house is not empty", reward="disc_033", blocked="The family's history and the entity's identity are not chosen", summary="Something is still living in the sealed wing.")
    L.quest("q3", "A Matter of Seconds", "yarth", [
        look("anomaly", "leaves", "Falling leaves", "Up", box="rising leaves"),
        fight("anomaly", "beast", "What lives between", [foe("stoneback", 960, 290)]),
        look("anomaly", "centre", "The middle of it", said("yarth", "Backward relative to what?", HQ)["text"], box="still point"),
    ], offer="In the woods something keeps happening twice", reward="disc_034", blocked="The adapted creature is not chosen: a stoneback stands in (never a canid)", summary="Time is not behaving in the woods.")
    L.quest("q4", "The Witch's Apprentice", "mage_b", [
        look("trail", "basket", "An abandoned basket", "Half full. Dropped, not put down", kit="imp_store_wicker_hamper", box="basket"),
        fight("trail", "beast", "The thing by the tree", [foe("giant_spider", 860, 290)]),
        look("trail", "apprentice", "The apprentice", "Up a tree, less worried about the spider than about the Church", box="missing apprentice", label="Come on down", stay=False),
        talk("healer", "back", "Bring the apprentice home", "Alex is, apparently, amazing"),
    ], when={"objective": {"quest": "act2_a3_q1", "id": "agree", "done": True}}, offer="Their apprentice went for herbs and has not come back", reward="aid", blocked="The hostile creature and the apprentice's name and age are not chosen", summary="A young apprentice is missing in the woods.")
    L.quest("q5", "Home Improvement", "rose", [
        par(look("grounds", "wood", "Firewood", "He complains the whole way back", kit="imp_dom_covered_firewood_rack", label="Take"), pull("storage", "bed", "A bed (U)", "bed frame", "It walks through the door by itself", kit="imp_set_bed", by_hand=True), pull("living", "rubble", "Clear the floor (U)", "rubble", "Out of the window with it", kit="imp_ruin_broken_table_stool", by_hand=True)),
        look("living", "hearth", "Light the hearth", "It looks like somewhere", kit="imp_set_cooking_hearth", label="Light", fx=[{"set_flag": "disc_035_found"}]),
        talk("rose", "done", "Show Rose", "Evan would like it here, he says. She has noticed"),
    ], offer="If they are staying, she would like a floor", reward="disc_035: the room itself", summary="Make one room of the manor habitable.")
    L.flags["disc_035_found"] = "Discovery disc_035: the restored room (visible state)."
    L.discoveries.append(("disc_035", "living", "World state: comfortable room"))
    L.box("living", "a3_restored", "restored room", 520, 256, if_={"flag": "disc_035_found"}, kit="imp_hearth_iron_brazier")
    L.disc(33, "wing", "old belongings", "Nobody has needed these for a long time", "Antique Coin x2, Silverware x1", kit="imp_belong_personal_chest").disc(34, "anomaly", "recess", "It was here before he looked, and also after", "The Wolf's Jaw x1").disc(36, "grounds", "gardener's shed", "Tonics behind the pots", "Healing draught x2, Antidote x1", kit="imp_set_tool_rack")
    L.patrol("trail", "Something with too many legs", foe("giant_spider", 620, 270))
    out.append(L)

    # ================================================================ A4
    L = hub("a4", "bellereve", "Bellereve", "Get Rose a ride.", "7.34", "Stolen horses, a mill, a game of dice, and a dream that knows him.", "act2_a5_mireval", FL2 + ["ally_rose_armed", "act2_a2_done", "act2_a3_done", "act2_rose_healed"])
    L.room("inn", "Bellereve inn", "tavern", 820, disabled=IN).room("market", "Bellereve market", "calais", 1700).room("mill", "Mill and workshop", "smithy", 900, disabled=IN).room("yard", "Carriage yard", "rural", 1300).room("trail", "Mercenary trail", "forest", 1300).room("hideout", "Mercenary hideout", "abandoned", 1500)
    L.room("ruin_a", "Folded ruin: hall", "ruin", 900).room("ruin_b", "Folded ruin: the same hall", "ruin", 900).room("ruin_c", "Folded ruin: end chamber", "crypt", 900)
    NO = ["board", "attack", "offense", "dash", "powers"]
    L.room("d1", "Alex's bedroom", "home", 700, "Dream stage 1: movement and touch only.", disabled=NO).room("d2", "Crystal's bar", "haven_diner", 800, "Dream stage 2.", disabled=NO).room("d3", "School", "dream", 1100, "Dream stage 3: Telepathy returns.", disabled=["board", "attack", "offense", "dash"]).room("d4", "Skatepark", "haven", 1280, "Dream stage 4: board and Shadow Step return.", disabled=["attack", "offense"]).room("d5", "Crimson Sun", "sun", 1200, "Dream stage 5: everything he currently has.", disabled=[])
    L.connect("inn", "market", "R").connect("market", "mill", "D").connect("market", "yard", "R").connect("yard", "trail", "R").connect("trail", "hideout", "R").connect("market", "ruin_a", "D")
    L.connect("ruin_a", "ruin_b", "R").connect("ruin_b", "ruin_c", "R", locked={"objective": {"quest": "act2_a4_q3", "id": "thread", "done": False}}, bark_="He walks for a while. He is back where he started.").connect("ruin_c", "ruin_a", "D", label="Folded passage", locked={"not_flag": "disc_038_found"}, bark_="Not from here.", oneway=True)
    L.npc("inn", "rose", idle=["Rose, tired, not ill, and firm about the difference"]).npc("inn", "regular", civ("calais", 6, "Tavern regular"), idle=["Sit or don't"]).npc("market", "yarth", idle=["The crow would like to leave now"]).npc("mill", "millwright", civ("calais", 7, "Millwright"), idle=["Three generations and it has never made that noise"]).npc("yard", "carter", civ("calais", 4, "Carriage owner"), idle=["Fine carriage. No horses"])
    L.shop("market", "merchant", civ("calais", 8, "Merchant"), "A4: Reaper's Jacket, Reaper's Gloves, The Wild Hunt; regeneration draught, wine, whiskey").rest("inn", "bed", "imp_set_bed").travel("inn")
    L.arrive("a village with a market and no one hiding; Rose walks beside him", fx=[])
    S = f"{HQ} §19.3 (illustrative)"
    L.quest("q1", "The Road Ahead", None, [
        talk("carter", "deal", "Ask about the carriage", "Mercenaries took the horses. Get them back and he will take Rose anywhere"),
        talk("yarth", "pressure", "The crow is impatient", said("alex", "Yo, what am I supposed to do? Just leave her here?", S), said("yarth", "And who is tending Evan-friend?", S), said("alex", "...Shut up.", S)),
        fight("hideout", "captain", "The Mercenary Captain", [foe("mercenary_captain", 1060, 290, "captain", boss={"name": "Mercenary Captain"}), foe("swordsman", 900, 264, ai={"use": ["melee_brawler", "takes_orders"]}), foe("swordsman", 920, 320, ai={"use": ["melee_brawler", "takes_orders"]}), foe("spearman", 1000, 300, ai={"use": ["reach_fighter", "takes_orders"]}), foe("archer", 1260, 280)], boss=True),
        look("hideout", "horses", "The horses", "Two of them, deeply unimpressed", box="stolen horses", label="Untie"),
        talk("carter", "back", "Bring them back", "The carriage is theirs, first thing tomorrow"),
    ], mandatory=True, reward="core progression", summary="Rose needs a carriage. The carriage needs horses.")
    go = lambda room: {"script": [{"fade": {"to": 1, "duration": .4}}, {"wait": .4}, {"go": {"room": f"a4_{room}", "spawn": "start"}}, {"fade": {"to": 0, "duration": .6}}]}
    L.quest("q2", "Not Like Last Time", None, [
        talk("rose", "talk", "Say goodnight to Rose", "She thinks he is good at looking after people. He changes the subject"),
        commit("inn", "ready", "Go to sleep", "The carriage leaves in the morning."),
        scene("inn", "sleep", "Sleep", "It takes a while", fx=[go("d1")]),
        look("d1", "darcy", "Darcy at the door", "Mom needs help at the bar. He says he'll be right there", box="Darcy (dream)", label="Promise"),
        look("d1", "door", "The door", "His room. He tries it again. His room", box="bedroom door", label="Open", fx=[go("d2")]),
        par(look("d2", "glasses", "Dry the glasses", "They are wet again", box="wet glasses", label="Help"), look("d2", "chairs", "Put up the chairs", "They are down again", box="chairs", label="Help")),
        look("d2", "crystal", "Say sorry", "She doesn't say what he hears", box="Crystal (dream)", label="Say sorry", fx=[go("d3")]),
        par(look("d3", "teacher", "The teacher", "So much potential", box="teacher (dream)", label="Listen"), look("d3", "desk", "Unfinished work", "All of it has his name on it", box="desk", label="Look")),
        look("d3", "hall", "The end of the corridor", "It is further than it was", box="far door", label="Keep walking", fx=[go("d4")]),
        look("d4", "bench", "The bench", "Evan is drawing him and pretending not to be", box="Evan (dream)", label="Sit down"),
        look("d4", "chase", "Wait", "He never gets any closer", box="Evan, further off", label="Follow", fx=[go("d5")]),
        scene("d5", "sun", "Crimson Sun", "Not broken. Not waste", "He liked it, he says. He's a monster", said("yarth", "If monster mean protect-save friends, then monster good, yes?", "design/adaptation/chapters/act2_empire.md §14.1"), "He gives in; the star is warm; somewhere north-west, Evan, louder", needs=["dream stages 1-5 dressing", "Crimson Sun transition", "Ch14 temptation transcription"], fx=[{"set_flag": "power_pull_alex"}, go("inn")]),
    ], mandatory=True, after=["q1"], reward="power_pull_alex (tracking pull)", summary="One night at the inn.", on_done=fin("a4", "act2_a5_mireval"))
    L.quest("q3", "The Shortest Distance", "yarth", [
        look("ruin_a", "mark", "A cracked pillar", "Remember this one", kit="imp_set_ruined_entrance", box="cracked pillar"),
        look("ruin_b", "again", "The same pillar", "Same crack. Other side", kit="imp_set_ruined_entrance", box="cracked pillar"),
        look("ruin_b", "thread", "Listen for the draught", "Someone was frightened here, and went that way", box="where the wall is thin", label="Step through"),
        look("ruin_c", "end", "The end chamber", "Distance is a habit, says the crow", box="end chamber", fx=[{"set_flag": "disc_038_found"}]),
    ], offer="There is a ruin that is bigger than itself", reward="disc_037", summary="A ruin near Bellereve doesn't add up.")
    L.flags["disc_038_found"] = "Discovery disc_038 (folded passage) open."
    L.discoveries.append(("disc_038", "ruin_c", "Shortcut: ruin exit"))
    L.quest("q4", "Spare Parts", "millwright", [
        look("mill", "inspect", "Look at the mechanism", "He has fixed worse with less", kit="imp_set_grain_mill", box="mill mechanism"),
        par(look("mill", "gear", "A replacement gear", "Close enough, with a file", kit="imp_set_tool_rack", label="Take"), look("yard", "belt", "A belt from the carriage yard", "The carter owes him one anyway", box="spare belt", label="Take", stay=False)),
        talk("millwright", "fit", "Fit them", "Gear, belt, tension, in that order", choices=[("*Gear, then belt, then tension*", []), ("*Belt first… no. Start over*", [])]),
        talk("rose", "praise", "Tell Rose", "You're good at this, she says. He looks for the joke", fx=[{"set_flag": "disc_039_found"}]),
    ], offer="The mill has stopped and nobody here understands why", reward="fixed payment (needs crowns)", summary="The mill in Bellereve needs someone who understands machines.")
    L.flags["disc_039_found"] = "Discovery disc_039 (Rose recognises his talent)."
    L.discoveries.append(("disc_039", "mill", "Character moment"))
    L.quest("q5", "One More Round", "regular", [
        talk("regular", "play", "Play", "Imperial dice, explained once, quickly", choices=[("*Play it straight*", [{"set_flag": "act2_a4_dice_honest"}]), ("*Listen in on them*", [{"set_flag": "act2_a4_dice_cheat"}])]),
        talk("regular", "round", "One more round", "If he listened: they have no idea either. If he didn't: neither does he"),
        talk("rose", "wins", "Rose wants a turn", "She has done this before"),
    ], offer="They are a player short", reward="none", blocked="Dice rules and any stake are not decided: the game is a conversation for now", summary="Dice at the inn.")
    L.flags["act2_a4_dice_honest"] = "Alex played the dice game honestly (A4.q5)."
    L.flags["act2_a4_dice_cheat"] = "Alex tried to read the dice players (A4.q5)."
    L.disc(37, "ruin_c", "end chamber cache", "It has been waiting for someone who would take the long way", "The Unbound Road x1, Enchanted Crystal x1", when={"objective": {"quest": "act2_a4_q3", "id": "end", "done": True}}, kit="imp_store_imperial_trunk").disc(40, "hideout", "side cache", "Behind the tack", "Regeneration draught x1, Burn salve x1, Gold Trinket x1", kit="imp_store_crate_open")
    L.patrol("ruin_a", "What is left of the company", foe("swordsman", 620, 270), foe("swordsman", 720, 316), foe("archer", 820, 290), when={"quest": {"id": "act2_a4_q1", "state": "completed"}})
    out.append(L)

    # ================================================================ A5
    L = hub("a5", "mireval", "Mireval", "North-west.", "7.35", "Alex has never felt better. Rose has noticed.", "act2_crossroads", FL2 + ["ally_rose_armed", "act2_a2_done", "act2_a3_done", "act2_a4_done", "act2_rose_healed", "power_pull_alex"])
    src = json.loads((ROOT / "content/levels/level4_sneaking_out/level4_sneaking_out.level.json").read_text(encoding="utf-8"))
    SK = next(r["skate"] for r in src["rooms"] if r.get("skate"))   # the values of Alex's night ride: one skate model, not a second one
    L.room("inn", "Mireval inn", "tavern", 820, disabled=IN).room("market", "Mireval market", "calais", 1800).room("trails", "Countryside trails", "rural", 1500).room("race", "Race course", "rural", 2000, "Timed run on the board; retry as often as wanted.", skate=SK).room("temple", "Ruined temple", "temple", 1300)
    L.room("road", "North-west road", "road", 1400).room("gate", "Imperial checkpoint", "ardenne", 1700, disabled=IN)
    L.connect("inn", "market", "R").connect("market", "trails", "D").connect("trails", "race", "R").connect("trails", "temple", "D").connect("market", "road", "R").connect("road", "gate", "R", locked={"objective": {"quest": "act2_a5_q2", "id": "ready", "done": False}}, bark_="Not without the carriage.", back=False)
    L.npc("inn", "rose", idle=["Rose looks at him a moment longer than usual"]).npc("market", "entertainer", civ("calais", 9, "Entertainer"), idle=["Magick, says the sign, and it is lying"]).npc("trails", "racer", civ("ostet", 8, "Village kid"), idle=["Is that thing faster than running?"]).npc("trails", "yarth", idle=["The crow is proud of him"]).npc("gate", "rose2", ("Rose", "rose", True), idle=["Rose, in the carriage, hand under her coat"], x=150)
    L.shop("market", "merchant", civ("calais", 8, "Merchant"), "A5: Shadowwoven Hoodie, Wayfarer's Charm; healing, remedies, limited tinctures").rest("inn", "bed", "imp_set_bed").travel("inn")
    L.tracks = [{"id": "the_pull", "owner": "alex", "kind": "pull", "if": {"flag": "power_pull_alex"}, "room": "a5_gate", "marker": "north_west", "confidence": .7}]
    L.rooms["gate"]["R"]["markers"]["north_west"] = {"x": 1620, "y": 290}
    L.arrive("he is funny this morning; he is hungry; he slept", fx=[])
    L.quest("q1", "A Partner, Not a Prisoner", None, [
        scene("inn", "partner", "Partner", said("alex", "I know where Evan is.", "design/adaptation/chapters/act2_empire.md §14.1"), said("rose", "That's not the way to LaCoeur.", "design/adaptation/chapters/act2_empire.md §14.1"), "She has decided to trust him, and says so before he can make it a joke", "One condition: hear Sophetia out, all of it, and don't touch her", said("rose", "I'll help you find your boyfriend.", "design/adaptation/chapters/act2_empire.md §14.1"), said("rose", "Partner?", "design/adaptation/chapters/act2_empire.md §14.1"), needs=["handshake", "Ch14 partnership transcription"], fx=[{"set_flag": "act2_rose_partner"}]),
    ], mandatory=True, summary="Rose wants to talk before they leave.")
    L.flags["act2_rose_partner"] = "Rose and Alex are partners (Ch14); he agreed to hear Sophetia out."
    L.quest("q2", "The Long Way Home", None, [
        look("road", "pull", "Which way?", "North-west. It has a direction now", box="crossroads", label="Feel for it"),
        commit("road", "ready", "Take the carriage through", "The road to Kantsville is closed. They are going down it anyway."),
        scene("gate", "stop", "The checkpoint", "The driver's bribe works; Alex's eyes do not", "Yarth says through. Rose says winning isn't killing", needs=["carriage at the barrier"]),
        fight("gate", "warden", "The Roadwarden", [foe("roadwarden_captain", 900, 290, "captain", boss={"name": "Roadwarden Captain"}), foe("chainer_acolyte", 1080, 270, "acolyte")], boss=True, res={"type": "survive", "seconds": 100000, "foe": "captain", "hp_below": .06, "or_defeat": True, "ends": "leave", "text": "Break the Captain"}),
        look("gate", "captain", "The fallen Captain", "He is down, and the acolyte has run", box="fallen Captain", label="Stand over him"),
        scene("gate", "choice", "What Alex does", "The Captain looks up at him", needs=["fallen Captain", "Rose reaction"], staged=False, choices=[("*Leave him*", [{"set_flag": "act2_a5_warden_spared"}]), ("*Devour him*", [{"set_flag": "act2_a5_warden_devoured"}, {"memory": "act2_roadwarden"}])]),
        scene("gate", "wolf", "Little wolf", "Yarth shows him how to take someone with him", "An alley in Kantsville; Rose is shaking with cold", "Evan is close. Alex sits down next to her instead", needs=["first passage with a passenger", "Kantsville alley", "Ch15 transcription"]),
    ], mandatory=True, after=["q1"], reward="core progression", summary="Evan is north-west. So is the Imperial army.", on_done=fin("a5", "act2_crossroads"))
    L.flags["act2_a5_warden_spared"] = "Alex left the Roadwarden Captain alive (reaction only)."
    L.flags["act2_a5_warden_devoured"] = "Alex devoured the Roadwarden Captain (memory flash, Rose's reaction; no other effect)."
    L.mem["act2_roadwarden"] = {"id": "act2_roadwarden", "format": "shadows2d.memory/1", "source": "devour", "status": "draft", "canon": False, "_notes": "Placeholder; content is open (HQ §22.4).", "fragments": [{"text": "[Placeholder: a memory of the Captain's]"}]}
    L.rooms["gate"]["R"]["props"] += CRATES("a5", ((300, 304), (420, 326), (1300, 304), (1400, 322), (560, 262)))
    L.quest("q3", "Among Kindred", "yarth", [
        look("temple", "watch", "Shapes in the nave", "They stop when he stops", box="kindred (following)", label="Look"),
        look("temple", "mimic", "One of them waves", "He waved first", box="kindred (mimicking)", label="Wave"),
        look("temple", "follow", "Follow it", "It wants him to see something", box="kindred (waiting)", label="Follow", stay=False),
    ], offer="There is a place nearby where nobody would mind his eyes", reward="disc_041", blocked="Which kindred appear is not chosen; they are placeholders that never fight", summary="Yarth wants him to meet some people.")
    L.quest("q4", "Fast Friends", "racer", [
        fight("race", "run", "Race", [], waves=[{"spawns": []}], res={"type": "escape", "area": full(1860, 130), "fail_after": 40, "text": "Reach the flag", "fail_text": "Again! Again!"}),
        look("race", "flag", "The flag", "They want to know everything about the wheels", box="finish flag", label="Take a bow", fx=[{"set_flag": "disc_042_found"}]),
        talk("racer", "teach", "Teach them", "He lets go of the kid's hand and the kid does not fall"),
    ], offer="First to the flag", reward="agreed prize (open)", blocked="Race rules, rivals and the prize are not decided: it is a run against the clock", summary="The village kids think they can outrun a skateboard.")
    L.flags["disc_042_found"] = "Discovery disc_042 (village trail)."
    L.discoveries.append(("disc_042", "race", "Shortcut: village trail"))
    L.quest("q5", "Nothing Up My Sleeve", "entertainer", [
        look("market", "float", "The floating cup", "No strings. They check", box="cup", label="Lift it"),
        look("market", "guess", "Pick a card", "He knows. He pretends to think", box="cards", label="Guess"),
        look("market", "shadow", "The shadow finale", "It bows. He didn't tell it to", box="shadow screen", label="Raise a shadow", fx=[{"set_flag": "disc_043_found"}]),
        talk("rose", "saw", "Rose was watching", "He was in control the whole time, he says"),
    ], offer="A volunteer from the audience", reward="open", summary="A travelling entertainer needs an assistant.")
    L.flags["disc_043_found"] = "Discovery disc_043 (applause, and Rose's concern)."
    L.discoveries.append(("disc_043", "market", "Character moment"))
    L.disc(41, "temple", "abandoned offerings", "Left for them, a long time ago", "The Merry Fool x1, Whispering Crystal x1", when={"quest": {"id": "act2_a5_q3", "state": "completed"}}, kit="imp_store_wicker_hamper").disc(44, "road", "roadside crate", "Fell off something in a hurry", "Healing draught x2, Purification draught x1", kit="imp_store_crate_closed")
    L.patrol("trails", "Bandits on the trail", foe("bandit", 620, 270), foe("bandit", 720, 316), foe("brigand", 820, 290))
    out.append(L)
    return out
