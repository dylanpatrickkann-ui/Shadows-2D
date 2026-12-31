"""Act II enemies: the fifteen approved regional bosses, Tulio, and the ordinary archetypes the hubs need.

Moves come from design/book_one_boss_planning.md and design/bestiary/BESTIARY.md; behaviour is assembled from the reusable modules in
content/ai/. Every number is a DRAFT placeholder (there is no enemy stat curve yet) and every look is a code-drawn stand-in.
"""
BP = "design/book_one_boss_planning.md"
KNEEL = {"kneel": {"move": {"type": "hold"}, "duration": 1.2, "on_enter": [{"ward": False}], "then": "gone"}, "gone": {"move": {"type": "hold"}, "on_enter": [{"leave": True}]}}
SHADOW, WIND, STEEL, CHAIN = "#2a1640", "#cfe6f0", "#ffd060", "#e8d9a0"


def hit(mult, reach, tell, rng=None, w=2, cd=2.0, act=.14, rec=.8, kb=180, move=None, shape=None, status=None, depth=None, **k):
    h = {"multiplier": mult, "reach": reach, "knockback": kb, **({"shape": shape} if shape else {}), **({"status": status} if status else {}), **({"depth": depth} if depth else {})}
    return {"range": rng or [0, reach + 6], "weight": w, "cooldown": cd, "tell": {"duration": tell}, "active": {"duration": act, "hit": h, **({"move": move} if move else {})}, "recover": {"duration": rec}, **k}


def do(rng, tell, *acts, w=2, cd=4, rec=.7, act=.1, **k):
    return {"range": rng, "weight": w, "cooldown": cd, "tell": {"duration": tell}, "active": {"duration": act, "events": [{"at": a.pop("_at", 0), "do": [a]} for a in [dict(x) for x in acts]]}, "recover": {"duration": rec}, **k}


def shot(speed, mult, r=8, color=SHADOW, **k):
    return {"projectile": {"speed": speed, "multiplier": mult, "radius": r, "color": color, **k}}


def zone(at, r, delay, mult, color=SHADOW, **k):
    return {"zone": {"at": at, "radius": r, "delay": delay, "multiplier": mult, "color": color, **k}}


COUNTER = {"on": "guarded", "if": {"all": [{"attacking": False}, {"player_within": 80}]}, "chance": .6, "cooldown": 2.5, "do": [{"attack": "bash"}]}
FOES = {}


def foe(fid, name, family, stats, ai, look, src, summary, eldritch=False, faction=None, **k):
    hp, atk, arm = stats
    FOES[fid] = {"id": fid, "name": name, "family": family, "eldritch": eldritch, "status": "draft", "look": f"Approved sheet {look['cast']} ({look['char']})." if look["kind"] == "sprite" else "PLACEHOLDER (code-drawn).", "stats": {"hp": hp, "attack": atk, "armor": arm, "pierce": 0, "move_speed": 1.0},
                 "flies": k.pop("flies", False), "behaviour": {"summary": summary, "weak_to": [], "resists": []}, "ai": ai, "render": look, "rewards": {"marks": 0, "items": [], "xp": 0},
                 "sprites": {"atlas": look.get("cast", "code"), "frames": [], "todo": [k.pop("todo", "sheet when an art package is approved")]}, **({"faction": faction} if faction else {}), **k,
                 "_notes": f"Act II greybox (tools/act2/foes.py). Moves: {src}. Stats, timings and look are DRAFT placeholders."}


fig = lambda c, a, w=26, h=68, **k: {"kind": "figure", "color": c, "accent": a, "w": w, "h": h, **k}
brute = lambda c, a, w=32, h=74, **k: {"kind": "brute", "color": c, "accent": a, "w": w, "h": h, **k}
beast = lambda c, a, w=48, h=40, **k: {"kind": "beast", "color": c, "accent": a, "w": w, "h": h, "death": "collapse", **k}

two = lambda n: {"tell": [0, 1] if n == 4 else [0], "active": [n - 2], "recover": [n - 1]}      # noqa: E731   a blow of n drawings
RAINOC = {"kind": "sprite", "cast": "rainoc_blades_cast", "char": "rainoc_blades", "w": 26, "h": 72, "color": "#23232c", "accent": "#c8b8a0", "stride": 60, "flinch": 0.24,
          "state_anims": {"staggered": "staggered"},
          "attack_frames": {"slash": two(4), "thrust": two(3), "delayed": two(3), "pebble": {"tell": [0, 1, 2], "active": [3], "recover": [4, 5]}, "light_counter": {"tell": [0], "active": [1], "recover": [1]}}}

GUARD = {"kind": "sprite", "cast": "imperial_guard_cast", "char": "imperial_guard", "w": 26, "h": 70, "color": "#6e6250", "accent": "#b8a070", "stride": 84, "flinch": 0.22,
         "state_anims": {"staggered": "staggered", "kneel": "yield", "gone": "yield"}, "attack_frames": {"jab": two(3), "lunge": two(3)}}

# ---------------------------------------------------------------- prelude
foe("boss_tulio", "Tulio", "human", (900, 20, 8), {"use": ["boss_rules", "melee_brawler"], "engage": "measure", "fallback": "measure",
    "states": {"measure": {"move": {"type": "strafe", "range": 110, "speed": 150, "depth": 30}, "duration": [.6, 1.1]}, "riposte_guard": {"move": {"type": "hold"}, "duration": 1.1, "then": "measure"},
               "gust_away": {"move": {"type": "retreat", "range": 240, "speed": 420}, "duration": .4, "then": "measure"}},
    "guard": {"states": ["riposte_guard"], "arc": "all", "reduce": .8, "break_after": 5, "break_state": "staggered", "reset_s": 2},
    "attacks": {"jab": None, "lunge": None, "rapier_thrust": hit(.9, 84, .4, w=3, cd=1.2, rec=.5, depth=12), "lunging_thrust": hit(1.2, 44, .75, [90, 360], cd=3.5, act=.35, rec=.9, move={"type": "dash", "speed": 480}, shape="contact"),
                "wind_blade": do([130, 460], .7, shot(380, .9, 12, WIND), cd=3), "flourish": hit(1.1, 96, .8, [0, 90], cd=5, act=.2, rec=1.2, shape="around", kb=260),
                "stance": {"range": [0, 160], "weight": 1, "cooldown": 7, "tell": {"duration": .3}, "active": {"duration": .05}, "recover": {"duration": .05, "then": "riposte_guard"}}, "bash": hit(1.0, 80, .22, w=0, cd=1, rec=.6)},
    "reactions": [COUNTER, {"on": "hurt", "if": {"player_within": 70}, "chance": .25, "cooldown": 6, "do": [{"goto": "gust_away"}]}]},
    fig("#5a3a34", "#c8502c", 26, 72), f"{BP} §2", "Survival duel: quick thrusts, a long lunge, wind blades, a guarded riposte and a gust to disengage.", faction="outlaw", todo="Tulio in-game sheet: rapier thrust, lunge, flourish, guard, riposte, retreat")
foe("couronne_guard", "City guard", "human", (90, 12, 6), {"use": ["melee_brawler", "faction_imperial"], "states": KNEEL}, GUARD, "design/adaptation/chapters/act2_empire.md §8.4", "City guard with a spear used as a staff. Beaten, never killed.",
    defeat={"state": "kneel", "text": "He stays down."}, faction="imperial", todo="nothing open")

# ---------------------------------------------------------------- Evan
foe("rainoc_trainer", "Rainoc", "human", (600, 12, 4), {"use": ["sparring_tutor"]}, RAINOC, f"{BP} §3", "Training duel: slow honest cuts, a held blow, a pebble that only staggers. Nobody is hurt.", todo="a walk with the sabres drawn, a sidestep, a salute (guard drawings stand in)")
foe("imperial_battlemage", "Imperial Battlemage", "human", (560, 18, 5), {"use": ["boss_rules", "elementalist", "faction_imperial"]}, fig("#4a4a78", "#ff9a40"), f"{BP} §6", "Firebolt, lightning strike, wall of flame, elemental barrier, gust.", uses_mana=True, faction="imperial")
foe("sir_goff", "Sir Goff", "human", (950, 22, 16), {"use": ["boss_rules", "guard_fighter", "faction_imperial"], "states": {"staggered": {"move": {"type": "hold"}, "on_enter": [{"expose": 1.4}], "on_exit": [{"expose": 1}], "anim": "stagger"}, **KNEEL},
    "attacks": {"strike": None, "heavy_slash": hit(1.2, 86, .75, w=3, cd=1.6, rec=.9, kb=260), "advance_1": hit(.8, 62, .5, [30, 130], cd=4, rec=.25, move={"type": "dash", "speed": 200}, chain={"to": "advance_2", "chance": 1}), "advance_2": hit(1.0, 66, .35, w=0, cd=0, rec=1.1, move={"type": "dash", "speed": 220}),
                "enchanted_charge": hit(1.4, 40, .95, [140, 480], cd=7, act=.6, rec=1.1, move={"type": "dash", "speed": 420}, shape="contact", kb=420), "ground_slam": do([0, 150], .9, zone("self", 105, .15, 1.2, "#a9c4ff"), cd=6, rec=1.1)}},
    brute("#9aa0a8", "#8fb0ff", 34, 80), f"{BP} §9", "Enchanted armour: heavy slash, two-step advance, glowing charge, ground pulse, guard. A stagger weakens the armour.", defeat={"state": "kneel", "text": "The knight goes to one knee."}, faction="imperial", todo="Sir Goff: distinctive armour sheet and enchantment effects")
foe("thunderstag", "Thunderstag", "beast", (850, 21, 6), {"use": ["boss_rules", "spent_after_power"]}, beast("#5a6070", "#8fd0ff", 78, 70), f"{BP} §12", "Antler sweep, charging gore with an electrified trail, discharge, lightning strike; exhausted after its strongest acts.", size="large", todo="Thunderstag sheet: sweep, paw and charge, discharge, tired, fall")
foe("drake_knight", "Drake Knight", "human", (1000, 23, 12), {"use": ["boss_rules", "mounted_two_phase", "faction_imperial"], "states": KNEEL}, brute("#5a4632", "#e0c080", 48, 88), f"{BP} §15", "Mounted: charge, bite, tail sweep, flame breath, dive. On foot: lance thrust, sweep, enchanted thrust, braced stance.", defeat={"state": "kneel", "text": "The knight kneels, disarmed."}, faction="imperial", todo="Mounted drake and knight, dismount, on-foot lance set")

# ---------------------------------------------------------------- Alex
foe("witch_hunter", "Witch Hunter", "human", (700, 21, 9), {"use": ["boss_rules", "guard_fighter"],
    "attacks": {"strike": None, "combo_1": hit(.7, 60, .4, [0, 90], w=3, cd=2, rec=.15, move={"type": "dash", "speed": 150}, chain={"to": "combo_2", "chance": 1}), "combo_2": hit(.7, 60, .22, w=0, cd=0, rec=.2, move={"type": "dash", "speed": 150}, chain={"to": "combo_3", "chance": 1}), "combo_3": hit(1.3, 66, .4, w=0, cd=0, rec=1.0, kb=280),
                "enchanted_slash": hit(1.6, 112, .95, cd=7, rec=1.0, kb=300), "throwing_knife": do([140, 460], .4, shot(520, .5, 5, "#d8dce0"), cd=2.4, rec=.4), "pursuing_lunge": hit(1.2, 40, .7, [100, 380], cd=4, act=.4, rec=.9, move={"type": "dash", "speed": 460}, shape="contact")},
    "reactions": [COUNTER]}, fig("#3a3230", "#d0d8e0", 28, 74), f"{BP} §7", "Relentless enchanted swordsman: three-hit advance, glowing slash, knife, long lunge, parry and counter. No Chain powers.", faction="church_of_the_chain", todo="Witch Hunter sheet (shared human sword set, long coat)")
foe("chainer_inquisitor", "Chainer Inquisitor", "human", (800, 21, 10), {"use": ["boss_rules", "ward_keeper", "faction_imperial"], "states": KNEEL}, brute("#5c5648", CHAIN), f"{BP} §10", "Mace, chain lash, binding, a temporary Chain ward and a consecrated blow. Always survives.", defeat={"state": "kneel", "text": "He can't go on."}, resist={"displace": .5}, faction="church_of_the_chain")
foe("mercenary_captain", "Mercenary Captain", "human", (720, 21, 10), {"use": ["boss_rules", "squad_leader"], "attacks": {"enchanted_strike": hit(1.6, 82, .95, cd=6, rec=1.0, kb=300)}, "reactions": [COUNTER]}, brute("#6a4a3a", STEEL, 32, 76), f"{BP} §13", "Glowing sword strike, three-part advance, block and counter, rally, coordinated assault.", faction="outlaw")
foe("roadwarden_captain", "Roadwarden Captain", "human", (780, 21, 13), {"use": ["boss_rules", "guard_fighter", "faction_imperial"],
    "states": {"shielded_advance": {"move": {"type": "approach", "range": 40, "speed": 110}, "duration": 1.6, "then": "@attack", "anim": "guard_walk"}, "fallen": {"move": {"type": "hold"}, "anim": "stagger"}}, "guard": {"states": ["advance", "hold_guard", "shielded_advance"]},
    "attacks": {"strike": None, "shield_bash": hit(.7, 52, .45, w=3, cd=2.5, rec=.5, kb=380), "sword_1": hit(.8, 60, .45, cd=3, rec=.2, chain={"to": "sword_2", "chance": 1}), "sword_2": hit(.8, 60, .25, w=0, cd=0, rec=.25, chain={"to": "sword_3", "chance": 1}), "sword_3": hit(1.3, 66, .5, w=0, cd=0, rec=1.0, kb=280),
                "enchanted_strike": hit(1.6, 84, 1.0, cd=8, rec=1.1, kb=320), "press_on": {"range": [90, 400], "weight": 2, "cooldown": 6, "tell": {"duration": .3}, "active": {"duration": .05}, "recover": {"duration": .05, "then": "shielded_advance"}}}, "reactions": [COUNTER]},
    brute("#5a6270", STEEL, 34, 78), f"{BP} §16", "Shield bash, sword combination, shielded advance, enchanted strike.", faction="imperial")
foe("smuggler_leader", "Smuggler leader", "human", (420, 18, 7), {"use": ["boss_rules", "guard_fighter"], "attacks": {"fire_potion": do([110, 420], .7, zone("player", 48, .8, .9, "#ff7a30", duration=2, tick=.7, status="burning"), cd=4, rec=.6)}}, brute("#5a4636", "#ff9a40"), "design/gdd/hub_and_side_quest_design.md §13.4 (A2.q5)", "Brigand who throws fire potions.", faction="outlaw")

# ---------------------------------------------------------------- Sophetia
foe("couronne_horror", "Couronne Horror", "horror", (800, 22, 4), {"use": ["boss_rules", "maw_kit"]}, brute("#0c0810", "#ff4060", 92, 86, death="disperse"), f"{BP} §5", "An oversized Maw: expanding bite, submerged approach, tendril sweep, shadow burst. White light hurts it most.", eldritch=True, damage_types={"light": 1.4}, size="large", faction="beyond", todo="none by default: scale the Maw sheet when it exists")
foe("ardenne_stalker", "Ardenne Entity", "horror", (820, 21, 4), {"use": ["boss_rules", "false_images"], "attacks": {"distended_strike": hit(1.1, 190, .9, [70, 220], cd=3.5, rec=1.0, kb=240, depth=14)}}, fig("#120c14", "#e0e0ff", 24, 104, death="disperse", reach=60), f"{BP} §8", "An enhanced Stalker: impossible reach, displacement, ambush, false images, shadow bolt. White light forces one shape.", eldritch=True, damage_types={"light": 1.25}, faction="beyond", todo="none by default: Stalker sheet plus a stretch effect for the arm")
foe("warhawk", "Warhawk", "construct", (1100, 22, 10), {"use": ["boss_rules", "air_ground_cycle"]}, {"kind": "drone", "scale": 2.6, "death": "shutdown"}, f"{BP} §11", "Air and ground states: cannon, bombardment, Ticks; claw, crushing strike, ground cannon, take-off. A stagger opens the machinery.", flies=True, size="large", faction="haven_military", todo="Warhawk sheet: hover, land, take off, cannon, claw, Tick release, exposed machinery")
foe("gareth", "Gareth", "human", (820, 20, 6), {"use": ["boss_rules", "conventional_caster"], "vars": {"calls": 0},
    "attacks": {"bolt": None, "eruption": None, "shove": None, "shadow_bolts": do([90, 460], .7, shot(300, .6), {**shot(300, .6), "_at": .25}, {**shot(300, .6), "_at": .5}, w=3, cd=2.6, act=.6, magical=True), "tendril": do([60, 300], .75, {"push_player": {"x": -260, "z": 0}}, shot(520, .7, 9, SHADOW, life=.6), cd=5),
                "thrown_object": do([120, 460], .9, shot(420, 1.0, 13, "#8a7a60"), cd=4.5), "barrier": do([0, 500], .7, {"barrier": {"hp_fraction": .14, "duration_s": 6}}, cd=13, w=1, magical=True, **{"if": {"has_barrier": False}}),
                "conjure": do([0, 600], 1.1, {"spawn": {"enemy_type": "beyond_crawler", "count": 1, "max_alive": 2, "spread": 90, "ai": {"disposition": None}}}, {"spawn": {"enemy_type": "skitterer", "count": 1, "max_alive": 3, "spread": 120, "ai": {"disposition": None}}}, {"add": {"calls": 1}}, w=3, cd=12, magical=True, interruptible=True, **{"if": {"all": [{"allies_lte": 1}, {"var_lte": {"calls": 4}}]}})},
    "reactions": [{"on": "hurt_light", "if": {"has_barrier": True}, "do": [{"barrier": {"hp_fraction": .001, "duration_s": .1}}]}], "states": KNEEL},
    fig("#1e1a26", "#c0304a", 26, 72), f"{BP} §14", "Shadow bolts, a pulling tendril, thrown objects, a barrier that light undoes, and a finite number of conjured creatures.", defeat={"state": "kneel", "text": "Gareth can't lift his hands."}, faction="haven_military", todo="Gareth: distinctive sheet; warlock casting set")
foe("hollow_choir", "Hollow Choir", "horror", (1000, 21, 3), {"use": ["boss_rules", "false_images"], "center_y": 44, "states": {"forced_shape": {"duration": 2.4, "on_enter": [{"end_illusions": True}, {"expose": 1.5}]}},
    "attacks": {"strike": None, "shadow_bolt": None, "discordant_cry": do([0, 260], 1.0, zone("self", 150, .35, .9, "#b48cff"), cd=5, rec=1.0), "grasping_hands": do([60, 420], .7, zone("player", 44, .9, .3, SHADOW, status="rooted"), cd=6),
                "choral_barrage": do([90, 480], .8, shot(270, .5), {**shot(270, .5), "_at": .22}, {**shot(270, .5), "_at": .6}, {**shot(270, .5), "_at": .78}, w=3, cd=4, act=.9)}},
    brute("#100a16", "#e8e0ff", 90, 96, death="disperse"), f"{BP} §17", "Voices and faces: a distorted cry, grasping hands, an uneven barrage, false congregations. White light forces one shape.", eldritch=True, damage_types={"light": 1.3}, size="large", faction="beyond", todo="modular faces, arms and shadow masses")

# ---------------------------------------------------------------- ordinary archetypes from the approved bestiary that had no enemy file
ARCH = "design/bestiary/BESTIARY.md"
foe("shambler", "Shambler", "undead", (90, 14, 2), {"use": ["melee_brawler"], "vars": {"speed_mult": .6}}, fig("#5a6458", "#b8c0a0", 26, 66, death="collapse"), f"{ARCH} (shambler)", "Slow reanimated body: closes in, heavy swing.")
foe("skeleton", "Skeleton", "undead", (80, 14, 4), {"use": ["melee_brawler"]}, fig("#c8c0a8", "#6a6050", 22, 66, death="collapse"), f"{ARCH} (skeleton)", "Quick, brittle swordsman.")
foe("ghost", "Ghost", "undead", (120, 15, 0), {"use": ["false_images"], "attacks": {"divide": None}}, fig("#8aa0b8", "#e8f0ff", 24, 72, death="disperse"), f"{ARCH} (ghost)", "Fades out, returns with a warning, casts from range.")
foe("animator", "Animator", "human", (320, 16, 4), {"use": ["conventional_caster"], "vars": {"calls": 0}, "attacks": {"raise_dead": do([0, 600], 1.2, {"spawn": {"enemy_type": "shambler", "count": 1, "max_alive": 2, "spread": 90}}, {"add": {"calls": 1}}, w=3, cd=9, magical=True, interruptible=True, **{"if": {"var_lte": {"calls": 4}}})}}, fig("#2e3a34", "#9fd08a"), f"{ARCH} (animator)", "Necromancer: bolts from range, raises a limited number of dead.")
foe("salamander", "Salamander", "elemental", (100, 15, 3), {"use": ["melee_brawler"]}, beast("#a8482a", "#ffb060", 46, 26), f"{ARCH} (salamander)", "Fire spirit that lunges.")
foe("wisp", "Wisp", "elemental", (60, 12, 0), {"use": ["swooper"]}, {"kind": "orb", "color": "#e8d9a0", "accent": "#fff6d0", "w": 16, "h": 30, "death": "disperse"}, f"{ARCH} (wisp)", "Small floating spirit: darts and swoops.", flies=True)
foe("direwolf", "Direwolf", "beast", (260, 19, 4), {"use": ["melee_brawler", "canid_affinity"]}, beast("#4a4a54", "#ffd060", 66, 54), f"{ARCH} (direwolf)", "Large native predator that stalks and lunges.")
foe("stoneback", "Stoneback", "beast", (220, 18, 12), {"use": ["melee_brawler"], "vars": {"speed_mult": .7}}, beast("#7a7468", "#c8b888", 60, 44), f"{ARCH} (stoneback)", "Slow armoured beast.")
foe("giant_spider", "Giant spider", "beast", (240, 17, 4), {"use": ["ambusher"]}, beast("#3a3230", "#c0d060", 60, 34), f"{ARCH} (giant spider)", "Cave predator that drops out of sight and rises behind.")

AI = {"maw_kit": {"id": "maw_kit", "format": "shadows2d.ai/1", "status": "draft", "summary": "Maw at boss size: expanding bite, submerged approach, a wide tendril sweep and a violent short-range burst of shadow with a long recovery.",
                  "_notes": f"Engine px and seconds. All numbers are configurable TEST values (no enemy stat curve yet; design/rules/stats.md). Source: {BP} §5", "use": ["ambusher"],
                  "attacks": {"strike": hit(1.2, 96, .7, w=3, cd=1.8, rec=.9, shape="around"), "emerge_strike": {"active": {"duration": .18, "hit": {"shape": "around", "multiplier": 1.3, "reach": 90, "knockback": 260}}}, "tendril_sweep": hit(.9, 170, .8, cd=4, act=.2, rec=.9, kb=220, depth=30), "shadow_expulsion": hit(1.4, 140, 1.2, cd=8, act=.16, rec=1.5, kb=420, shape="around")},
                  "reactions": [{"on": "hurt_light", "if": {"hidden": False}, "cooldown": 7, "do": [{"goto": "staggered"}]}]},
      "phantom": {"id": "phantom", "format": "shadows2d.ai/1", "status": "draft", "summary": "Phantom of the Conjuration Site and the shelter: a Whisperer whose touch takes Sanity and never health; while the warlock is insane, false copies of it appear.",
                  "_notes": "All numbers are DRAFT placeholders. Sanity only: E1.q5 / E3.q3 (design/gdd/hub_and_side_quest_design.md); insanity and visions: author, 2026-12-26.", "use": ["drifting_whisperer"],
                  "attacks": {"shadow_cast": None, "mind_touch": do([0, 84], .9, {"if": {"all": [{"player_within": 92}, {"player_dashing": False}]}, "sanity": -9}, cd=2.6, rec=.9)},
                  "add_reactions": [{"on": "tick", "if": {"sanity_lte": 0}, "cooldown": 9, "do": [{"illusions": {"count": 1, "spread": 120, "duration_s": 5}}]}]}}
