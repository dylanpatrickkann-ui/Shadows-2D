# Level 5 (The Study) rooms, in engine px (Alex = 66) -> the level JSON, dialogues, NPC records and flags.
# Usage: python tools/layout_level5.py
# Owns content/levels/level5_the_study/ entirely (level + dialogue/), the Level 5 NPC records in content/npcs/ and the
# l5_* entries in content/flags.json. The level JSON stays the master the build reads; this script is the convenient way
# to re-tune geometry and re-issue the scene text. Design: design/levels/level5_the_study.md + design/levels/level5_handoff/.
# Dialogue: exact excerpt lines where the handoff gives them (LEVEL5_SCENE_PLAN.md); connective/narration lines are
# adaptation and marked as such in each file's "notes".
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LVL = ROOT / 'content/levels/level5_the_study'
K = 220 / 150
J = lambda e: round(e / K, 2)            # engine px -> JSON px
FY = lambda z: round(190 + z / K, 2)      # floor depth z (engine) -> JSON y
WY = lambda up: round(190 - up / K, 2)    # height above the floor line -> JSON y
A5 = "level5_kit_atlas"
AI = "interior_kit_atlas"


def bg(sprite, x, up=0, **k): return {"sprite": sprite, "atlas": A5, "pos": {"x": J(x), "y": WY(up)}, **k}
def wall(id_, sprite, cx, up, atlas=A5, **k): return {"id": id_, "sprite": sprite, "atlas": atlas, "layer": "wall", "pos": {"x": J(cx), "y": WY(up)}, "solid": False, **k}
def deco(id_, sprite, cx, zfront, atlas=A5, **k): return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": J(cx), "y": FY(zfront)}, "solid": False, **k}
def furn(id_, sprite, cx, zfront, fp, height, atlas=A5, **k):
    return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": J(cx), "y": FY(zfront)}, "solid": True,
            "footprint": {"x": J(fp[0]), "y": FY(fp[1]), "w": J(fp[2] - fp[0]), "h": J(fp[3] - fp[1])}, "height": J(height), **k}
def area(x0, z0, x1, z1):
    if z0 == 0:                           # reachable: the walking band starts ~10 engine px in front of the wall
        z1 = max(z1, 20)
    return {"x": J(x0), "y": FY(z0), "w": J(x1 - x0), "h": J(z1 - z0)}
def at(x, z): return {"x": J(x), "y": FY(z)}
def cam(mode, zoom, W, wall_, D, **k):
    return {"mode": mode, "zoom": zoom, "bounds": {"x": 0, "y": WY(wall_), "w": J(W), "h": round(FY(D) - WY(wall_) + 2 / K, 2)}, "outside_fill": "#07060c", **k}
def light(id_, x, z, h, r, color, i, **k): return {"id": id_, "at": {"x": J(x), "y": FY(z), "h": J(h)}, "radius": J(r), "color": color, "intensity": i, "falloff": "smooth", **k}
def bark(t, who="evan"): return {"bark": {"speaker": who, "text": t}}
def look(id_, box, text, who="evan", **k): return {"id": id_, "on": "interact", "once": False, "area": area(*box), "effects": [bark(text, who)], **k}
def npc(id_, ch, x, z, name, face="left", **k): return {"id": id_, "character": ch, "name": name, "pos": at(x, z), "facing": face, **k}
def mask(x, up0, w, h): return {"x": J(x), "y": WY(up0), "w": J(w), "h": J(h)}
F = lambda f: {"flag": f}
NF = lambda f: {"not_flag": f}
ALL = lambda *c: {"all": list(c)}
ENTER = lambda id_, box, eff, **k: {"id": id_, "on": "enter", "once": True, "area": area(*box), "effects": eff, **k}

# ================================================================ 1. air-train (single car, rear compartment)
W, WALL, D = 490, 122, 44
G = (19, 34, 78, 45)                      # glass inside train_wall_window: x offset, bottom above floor, w, h (measured)
mods = [("train_end_section", 0), ("train_wall_window", 41), ("train_pillar", 143), ("train_wall_window", 176),
        ("train_door_interior", 278), ("train_wall_window", 356), ("train_pillar", 458)]
wins = [x for s, x in mods if s == "train_wall_window"]
def layer(sprite, up, mid, tf, cf, **m):
    return {"sprite": sprite, "atlas": A5, "pos": {"x": 0, "y": WY(up)}, "motion": {"id": mid, "mask": "windows", "travel_factor": tf, "camera_factor": cf, **m}}
train = {"id": "air_train", "name": "Air-train, rear car", "style": {"d": "kit", "grid": [0, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D)},
 "camera": cam("follow", 3, W, WALL, D, notes="Engine px: 490 wide, wall 100 + ceiling 22, floor depth 44. Follow camera, 3x like Level 4."),
 "background_motion": {"speed": 260, "in_dialogue": "move", "camera_anchor_x": J(W / 2),
   "masks": {"windows": [mask(x + G[0], G[1], G[2], G[3]) for x in wins]},
   "notes": "One shared phase behind all three windows. Train and actors stay put; only the scenery moves. Travel factors: sky 0, far .09, mid .30, near .65, trackside 1.0 (outline values, provisional)."},
 "lighting": {"ambient": "#8a7f8e", "sources": [
     *[{**light(f"lamp_{i}", 0, 0, 0, 90, "#ffd9a0", .7, glow=.3), "prop": f"lamp_{i}", "at": {"x": 0, "y": 0, "h": J(4)}} for i in range(3)],
     light("info_glow", 317, 2, 96, 40, "#8fe0ff", .35, notes="door display: modest cyan spill")],
   "notes": "Night car: warm Deco lamps between windows, dim ambient; windows show the moving night city (no baked scenery)."},
 "spawns": {"start": at(420, 26)},
 "background": [
   *[bg(s, x) for s, x in mods],
   bg("train_ceiling", 0, 122, repeat_x=True),
   {"sprite": "train_floor", "atlas": A5, "floor": True},
   layer("px_sky_night", 34, "sky", 0, .9),
   layer("airship_distant_a", 66, "airships_far", .03, .8, velocity={"x": -3, "y": 0}, gap=300),
   layer("px_city_distant", 22, "far_city", .09, .6),
   layer("px_industrial_distant", 20, "far_industrial", .14, .55, gap=520, initial_phase=180),
   layer("airship_passenger", 70, "airships_near", .08, .5, velocity={"x": -6, "y": 0}, gap=620, initial_phase=90),
   layer("px_city_mid", 14, "mid_city", .30, .35),
   layer("px_city_near", 6, "near_city", .65, .15),
   layer("px_transit_near", 0, "trackside", 1.0, 0)],
 "props": [
   *[wall(f"lamp_{i}", "train_lamp", x, 62) for i, x in enumerate([160, 268, 474])],
   wall("info_display", "train_info_display", 317, 104),
   wall("poster", "train_poster", 159, 30),
   wall("utility", "train_utility_panel", 20, 40),
   wall("banner", "train_banner", 474, 34),
   *[wall(f"strap_{i}", "train_strap", x, 104) for i, x in enumerate([70, 110, 205, 245, 385, 425])],
   furn("bench_a", "train_bench_long", 92, 6, (60, 0, 124, 6), 14),
   furn("bench_b", "train_bench_long", 227, 6, (195, 0, 259, 6), 14),
   furn("bench_c", "train_bench_long", 407, 6, (375, 0, 439, 6), 14),
   deco("pole_a", "train_pole", 160, 30), deco("pole_b", "train_pole", 340, 30)],
 "npcs": [
   npc("commuter_reading", "commuter_c", 82, 7, "Passenger", "right", anim="read", barks=["*He turns a page without looking up.*"]),
   npc("commuter_phone", "commuter_a", 104, 7, "Passenger", "right"),
   npc("commuter_suit", "commuter_d", 236, 7, "Passenger", "right", anim="rest", barks=["*Asleep, or pretending to be.*"]),
   npc("alex", "alex_companion", 446, 18, "Alex", "left", barks=["...", "*Alex hugs his board and stares at the floor.*"])],
 "triggers": [
   ENTER("train_opening", (360, 0, 490, 44), [{"script": [
       {"wait": .6}, {"checkpoint": True}, {"say": "l5_train_opening"}, {"set_flag": "l5_train_call_done"},
       {"wait": .8}, {"background_speed": {"target": 0, "duration": 7}},
       bark("*The train eases into New Innsmouth.*", "narrator"), {"wait": 7.2},
       {"set_flag": "l5_train_arrived"}, {"objective": "Get off at New Innsmouth (doors in the middle of the car)."}]}],
       **{"if": NF("l5_train_arrived")}),
   look("look_window", (180, 0, 270, 12), "Haven goes by in pieces. Lights, towers, the odd airship.", **{"if": NF("l5_train_arrived")})],
 "exits": [{"id": "train_doors", "kind": "door", "area": area(290, 0, 344, 10), "to_room": "new_innsmouth_station", "to_spawn": "from_train",
            "locked_if": NF("l5_train_arrived"), "locked_bark": "Not our stop yet."}],
 "notes": "Single car, rear compartment. Evan and Alex keep to the rear, away from the passengers. Clear aisle (no colliders in the walking band). Doors unlock only after the call and the arrival."}

# ================================================================ 2. New Innsmouth station (elevated platform)
W, WALL, D = 560, 128, 52
station = {"id": "new_innsmouth_station", "name": "New Innsmouth Station", "style": {"d": "kit", "grid": [1, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "st_tile_b"},
 "camera": cam("follow", 3, W, WALL, D, notes="Engine px: 560 wide, open back with the night city, floor depth 52."),
 "lighting": {"ambient": "#5a6488", "sources": [
     *[{**light(f"lamp_{i}", 0, 0, 0, 110, "#ffd49a", .85, glow=.35), "prop": f"lamp_{i}", "at": {"x": 0, "y": 0, "h": J(86)}} for i in range(4)],
     light("kiosk_glow", 470, 2, 30, 46, "#8fe0ff", .35), light("board_glow", 300, 1, 70, 50, "#ffe3a8", .3)],
   "notes": "Night exterior: cool ambient, warm platform lamps (local pools), cyan kiosk spill. Sky is a separate layer."},
 "spawns": {"from_train": at(150, 30), "from_plaza": at(520, 30)},
 "background": [
   {"exterior": "night", "pos": {"x": 0, "y": WY(0)}, "size": {"w": J(W), "h": J(WALL)}, "sprite": "px_city_distant", "sprite_drop": J(-30)},
   bg("px_city_mid", 0, 2, repeat_x=True), bg("px_transit_near", 0, -8, repeat_x=True),
   bg("st_railing_a", 0, 0, repeat_x=True),
   *[bg("st_canopy", x, 66) for x in range(0, W, 144)],
   {"sprite": "st_tile_b", "atlas": A5, "floor": True}],
 "props": [
   wall("parked_train", "air_train_car_exterior", 150, 0, notes="the car they arrived in, parked at the platform behind them (background)"),
   *[deco(f"lamp_{i}", "st_lamppost", x, 4) for i, x in enumerate([40, 255, 385, 535])],
   wall("sign_station", "st_sign_new_innsmouth", 320, 70),
   deco("departures", "st_departures", 300, 6, notes="derived board: Haven destinations only (Arkham Park, Market Row, City Centre)"),
   deco("route_map", "st_route_map", 382, 6),
   furn("bench_a", "st_bench", 228, 8, (200, 2, 256, 8), 14), deco("planter_a", "st_planter", 278, 8),
   furn("kiosk", "st_kiosk_ticket", 452, 6, (440, 0, 465, 6), 40), furn("vending", "st_vending", 482, 6, (468, 0, 497, 6), 40),
   deco("bin", "st_bin", 418, 6), deco("banner_a", "st_banner", 350, 3),
   deco("stairs_down", "st_stairs", 536, 12, notes="stairs down to the plaza (exit)"),
   wall("wayfinding", "st_signs_wayfinding", 440, 52)],
 "npcs": [
   npc("platform_waiting", "phone_girl", 214, 26, "Commuter", "right", barks=["*She doesn't look up from her phone.*"]),
   npc("platform_walker", "white_cap_guy", 410, 34, "Commuter", "left", wander=40, barks=["Evening."])],
 "triggers": [
   ENTER("station_arrive", (100, 0, 200, 52), [{"checkpoint": True}, {"objective": "Head down to the plaza (stairs on the right)."}]),
   look("look_departures", (280, 0, 320, 14), "Arkham Park, Market Row, City Centre. No ticket needed to leave, at least."),
   look("look_map", (362, 0, 402, 14), "The research annex is a short walk from the station."),
   look("look_city", (40, 0, 120, 10), "Haven never really goes dark. Not up here.")],
 "exits": [{"id": "to_plaza", "area": area(520, 0, 560, 52), "to_room": "medical_plaza", "to_spawn": "from_station"},
           {"id": "back_to_train", "kind": "door", "area": area(118, 0, 182, 8), "to_room": "air_train", "to_spawn": "start", "locked_if": F("l5_train_arrived"),
            "locked_bark": "We're here. Come on."}],
 "notes": "Short elevated platform; railing and the open night city behind; the safe boundary is the back railing (walking band stops at the platform). No traversable track. Departure board text replaced with Haven names (derived sprite st_departures). No ticket fee."}

# ================================================================ 3. medical school plaza + research annex entrance
W, WALL, D = 640, 206, 60
plaza = {"id": "medical_plaza", "name": "New Innsmouth Medical School plaza", "style": {"d": "kit", "grid": [2, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "ra_tile_plaza"},
 "camera": cam("follow", 2, W, WALL, D, notes="Engine px: 640 wide, sky to 206, floor depth 60. 2x: the establishing exterior shows the whole campus height."),
 "lighting": {"ambient": "#4e5878", "sources": [
     *[{**light(f"lamp_{i}", 0, 0, 0, 120, "#ffd49a", .85, glow=.35), "prop": f"lamp_{i}", "at": {"x": 0, "y": 0, "h": J(90)}} for i in range(4)],
     light("annex_lobby", 556, 2, 40, 110, "#ffe6b8", .8, notes="warm lobby light through the glass entrance"),
     light("school_windows", 150, -20, 70, 150, "#ffd898", .35, notes="lit windows on the classical school, far side of the plaza"),
     light("kiosk_glow", 396, 4, 40, 40, "#8fe0ff", .3)],
   "notes": "Night campus: cool ambient over neutral daytime architecture, warm window/entrance pools, lamp posts. Murals take ambient + local light only (nonemissive)."},
 "spawns": {"from_station": at(24, 34), "from_lobby": at(560, 30)},
 "background": [
   {"exterior": "night", "pos": {"x": 0, "y": WY(0)}, "size": {"w": J(W), "h": J(WALL)}, "sprite": "px_city_distant", "sprite_drop": J(-60)},
   bg("ci_facade_arch", 40, 6), bg("ci_facade_windows", 104, 6), bg("ci_entrance_door", 169, 6), bg("ci_facade_banner", 225, 6), bg("ci_facade_tall", 274, 6),
   bg("ci_dome", 150, 88), bg("ci_roof_mansard", 50, 84), bg("ci_roof_windows", 236, 84),
   bg("ci_stairs", 159, 0),
   bg("ra_annex_block", 470, 0), bg("ra_annex_module", 368, 0), bg("ra_connector", 330, 0),
   {"sprite": "ra_tile_plaza", "atlas": A5, "floor": True}],
 "props": [
   wall("annex_doors", "clinic_door_sliding", 560, 0, notes="annex entrance: glass sliding doors (exit to reception)"),
   wall("mural_entrance", "mural_medicine", 560, 92, notes="Elysian progress mural (medicine) over the annex entrance; nonemissive"),
   wall("mural_pillar_l", "mural_pillar_caduceus", 486, 2), wall("mural_pillar_r", "mural_pillar_torch", 634, 2), wall("mural_care", "mural_care", 400, 92),
   deco("tree_a", "ra_tree_blossom", 70, 4), deco("tree_b", "ra_tree_green", 300, 4), deco("cypress_a", "ra_cypress", 18, 2), deco("tree_c", "ra_tree_blossom", 236, 2),
   *[deco(f"lamp_{i}", "ra_lamppost", x, 8) for i, x in enumerate([120, 270, 436, 620])],
   furn("monument", "ra_monument_sign", 190, 30, (130, 18, 250, 30), 30),
   deco("wayfinding", "ra_wayfinding", 350, 10), deco("kiosk", "ra_screen_kiosk", 396, 6),
   furn("bench_a", "ra_bench_a", 300, 46, (276, 40, 324, 46), 10), deco("planter_a", "ra_urn_flowers", 250, 48),
   deco("helix", "ra_helix", 30, 52), deco("bin", "ra_bin", 330, 46),
   {**deco("drone_a", "drone_courier", 200, 20), "elev": J(70), "notes": "civilian drone, ambient scenery (static placeholder, no AI)"},
   {**deco("drone_b", "drone_assistant", 470, 40), "elev": J(46)}],
 "npcs": [npc("alex", "alex_companion", 46, 42, "Alex", "right", barks=["...", "Big place."])],
 "triggers": [
   ENTER("plaza_arrive", (0, 0, 80, 60), [{"checkpoint": True}, {"objective": "The research annex: the glass building on the right."},
       {"script": [{"wait": .4}, bark("*Evan called ahead. The flyer checked out. And if it was a sting, that'd be entrapment. Probably.*", "narrator")]}]),
   ENTER("annex_entrance", (500, 0, 610, 30), [{"script": [{"say": "l5_plaza_entrance"}, {"set_flag": "l5_plaza_entrance_done"}]}], **{"if": NF("l5_plaza_entrance_done")}),
   look("look_monument", (140, 26, 240, 40), "New Innsmouth Medical School. Fancier than anywhere I've ever been sick."),
   look("look_mural", (596, 0, 636, 8), "Doctors and nurses holding up the sun. Very Elysian."),
   look("look_school", (150, 0, 220, 6), "The real medical school. White stone, a dome. The study's in the annex next door.")],
 "exits": [{"id": "to_lobby", "kind": "door", "area": area(530, 0, 590, 8), "to_room": "research_lobby", "to_spawn": "from_plaza",
            "locked_if": NF("l5_plaza_entrance_done"), "locked_bark": "..."},
           {"id": "to_station", "area": area(0, 0, 10, 60), "to_room": "new_innsmouth_station", "to_spawn": "from_plaza"}],
 "notes": "Prestigious white-domed classical school in the background past the trees; modern steel/glass research annex is the destination. Civic murals at the annex entrance. Drones are scenery."}

# ================================================================ 4. reception
W, WALL, D = 400, 100, 56
lobby = {"id": "research_lobby", "name": "Research annex: reception", "style": {"d": "kit", "grid": [3, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile"},
 "camera": cam("follow", 3, W, WALL, D),
 "lighting": {"ambient": "#e8ecf4", "sources": [
     *[light(f"ceiling_{i}", x, 20, 96, 150, "#ffffff", .55) for i, x in enumerate([80, 220, 350])],
     light("screen_glow", 240, 1, 60, 40, "#8fe0ff", .3)],
   "notes": "Harsh clinical light: bright neutral ambient plus broad white ceiling pools; screens get a small cyan spill."},
 "spawns": {"from_plaza": at(40, 30), "from_interview": at(360, 26)},
 "background": [bg("clinic_wall_tile", 0, repeat_x=True), bg("clinic_wall_stripe", 120), bg("clinic_wall_stripe", 240),
   {"sprite": "clinic_floor_tile", "atlas": A5, "floor": True}],
 "props": [
   wall("entrance", "clinic_door_sliding", 40, 0), wall("door_interviews", "clinic_door_double", 352, 0),
   wall("sign", "clinic_sign_facility", 210, 72), wall("screen", "clinic_screen_helix", 240, 50),
   wall("art_a", "clinic_art_a", 112, 44), wall("art_b", "clinic_art_c", 296, 44),
   *[wall(f"ceiling_light_{i}", "clinic_ceiling_light", x, 96) for i, x in enumerate([80, 220, 350])],
   furn("reception", "clinic_reception_desk", 210, 20, (152, 6, 268, 20), 26),
   furn("chairs", "clinic_chairs_3", 104, 10, (74, 2, 134, 10), 14), deco("plant", "clinic_plant", 140, 6), deco("wayfinding", "clinic_sign_wayfinding", 300, 4)],
 "npcs": [
   npc("receptionist", "receptionist", 214, 4, "Receptionist", "right", dialogue="l5_reception"),
   npc("alex", "alex_companion", 92, 30, "Alex", "right", **{"if": NF("l5_checked_in")}, barks=["*Alex sniffs and pulls a face.*"])],
 "triggers": [ENTER("lobby_arrive", (0, 0, 80, 56), [{"checkpoint": True}, {"objective": "Check in at reception."}]),
              look("look_art", (90, 0, 134, 8), "Abstract art. Calm blue blobs. Very reassuring."),
              look("look_posters", (280, 0, 320, 6), "Wayfinding: Clinical Services, Research, Testing Wing, Interview Rooms.")],
 "exits": [{"id": "to_interview", "kind": "door", "area": area(326, 0, 378, 8), "to_room": "interview_room", "to_spawn": "from_lobby",
            "locked_if": NF("l5_checked_in"), "locked_bark": "Should check in first."},
           {"id": "to_plaza", "kind": "door", "area": area(14, 0, 66, 8), "to_room": "medical_plaza", "to_spawn": "from_lobby", "locked_if": F("l5_checked_in"),
            "locked_bark": "Already signed in. No backing out now."}],
 "notes": "Legitimate-looking public facility: white tile, abstract art, reception, seating. Alex is escorted to a separate interview (hidden while away; party, inventory and board unchanged)."}

# ================================================================ 5. interview room
W, WALL, D = 240, 100, 50
interview = {"id": "interview_room", "name": "Interview room", "style": {"d": "kit", "grid": [4, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile_b"},
 "camera": cam("fixed", 3, W, WALL, D),
 "lighting": {"ambient": "#dfe3ea", "sources": [light("ceiling", 120, 18, 96, 140, "#ffffff", .5), light("screen", 60, 1, 50, 30, "#8fe0ff", .25)],
   "notes": "Neutral clinical lighting, compact office."},
 "spawns": {"from_lobby": at(30, 30)},
 "background": [bg("clinic_wall_panel", 0), bg("clinic_wall_tile", 119, repeat_x=True), {"sprite": "clinic_floor_tile_b", "atlas": A5, "floor": True}],
 "props": [wall("door", "clinic_door", 30, 0), wall("screen", "clinic_screen_brain", 60, 54), wall("poster", "clinic_poster_participants", 210, 40),
           wall("light", "clinic_ceiling_light", 120, 96),
           furn("desk", "clinic_desk_workstation", 140, 22, (88, 8, 196, 22), 22), deco("cabinet", "clinic_drawers", 214, 4), deco("plant", "clinic_plant_small", 92, 4)],
 "npcs": [npc("interview_doctor", "interview_doctor", 160, 4, "Doctor", "left", dialogue="l5_interview", anim="idle")],
 "triggers": [ENTER("interview_arrive", (0, 0, 70, 50), [{"checkpoint": True}, {"objective": "Talk to the doctor."}])],
 "exits": [],
 "notes": "Compact office; the interviewing doctor (provisional physician candidate B; not the white-haired doctor). After the waiver the scene cuts to the lounge."}

# ================================================================ 6. waiting lounge
W, WALL, D = 320, 100, 56
lounge = {"id": "research_lounge", "name": "Waiting lounge", "style": {"d": "kit", "grid": [5, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile"},
 "camera": cam("follow", 3, W, WALL, D),
 "lighting": {"ambient": "#e4e2dc", "sources": [light("ceiling_a", 90, 20, 96, 140, "#fff6e8", .5), light("ceiling_b", 240, 20, 96, 140, "#fff6e8", .5)],
   "notes": "Bright, slightly warmer than the clinic: waiting furniture."},
 "spawns": {"from_interview": at(40, 30), "from_tests": at(290, 30)},
 "background": [bg("clinic_wall_tile", 0, repeat_x=True), bg("clinic_wall_stripe", 120), {"sprite": "clinic_floor_tile", "atlas": A5, "floor": True}],
 "props": [wall("door_tests", "clinic_door", 290, 0), wall("art", "clinic_art_b", 150, 46), wall("poster", "clinic_poster_research", 60, 42),
           wall("light_a", "clinic_ceiling_light", 90, 96), wall("light_b", "clinic_ceiling_light", 240, 96),
           furn("armchair_a", "clinic_armchair", 100, 14, (84, 4, 116, 14), 14), furn("armchair_b", "clinic_armchair", 196, 14, (180, 4, 212, 14), 14),
           deco("table", "clinic_side_table", 148, 12), deco("plant", "clinic_plant", 236, 6)],
 "npcs": [npc("alex", "alex_companion", 212, 26, "Alex", "left", **{"if": F("l5_waiver_signed")}, barks=["*Alex picks at a loose thread on the armchair.*"])],
 "triggers": [ENTER("lounge_wait", (0, 0, 320, 56), [{"script": [{"checkpoint": True}, {"wait": .5},
                 bark("*Evan waits. Half an hour, give or take. Then Alex comes back, quieter than before.*", "narrator"), {"wait": .4},
                 {"say": "l5_lounge"}, {"set_flag": "l5_reunited"}, {"objective": "Testing wing: through the door on the right."}]}], **{"if": NF("l5_reunited")})],
 "exits": [{"id": "to_tests", "kind": "door", "area": area(266, 0, 314, 8), "to_room": "testing_wing", "to_spawn": "from_lounge", "locked_if": NF("l5_reunited"), "locked_bark": "..."}],
 "notes": "Compressed wait (narration, not real time). Alex rejoins; the father exchange is mandatory."}

# ================================================================ 7. medical testing wing
W, WALL, D = 560, 100, 56
STATIONS = [("questionnaire", "l5_questionnaire_done", 70), ("vitals", "l5_vitals_done", 190), ("samples", "l5_samples_done", 310), ("aetheric", "l5_aetheric_done", 450)]
ALLTESTS = ALL(*[F(f) for _, f, _ in STATIONS])
tests = {"id": "testing_wing", "name": "Testing wing", "style": {"d": "kit", "grid": [6, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile"},
 "camera": cam("follow", 3, W, WALL, D),
 "lighting": {"ambient": "#e2e6ee", "sources": [
     *[light(f"ceiling_{i}", x, 20, 96, 150, "#ffffff", .5) for i, x in enumerate([90, 260, 430])],
     light("kiosk_glow", 70, 2, 40, 40, "#8fe0ff", .3), light("vitals_glow", 214, 4, 40, 30, "#8fe0ff", .25),
     {**light("analyzer_red", 450, 6, 50, 70, "#ff3a32", .8, glow=.4), "on_if": F("l5_aetheric_done"), "notes": "ichor analysis: crimson, only while/after the analyzer runs"},
     {**light("analyzer_idle", 450, 6, 50, 50, "#8fe0ff", .35), "on_if": NF("l5_aetheric_done")}],
   "notes": "Bright neutral interior; powered displays have a subtle cyan spill; the ichor-related analyzer runs red."},
 "spawns": {"from_lounge": at(24, 30), "from_group": at(530, 30)},
 "background": [bg("clinic_wall_tile", 0, repeat_x=True), bg("clinic_wall_vent", 240),
   {"exterior": "night", "pos": {"x": J(352), "y": WY(30)}, "size": {"w": J(64), "h": J(50)}, "sprite": "px_city_distant", "sprite_drop": J(14)},
   bg("clinic_window", 350, 0), {"sprite": "clinic_floor_tile", "atlas": A5, "floor": True}],
 "props": [
   wall("door_group", "clinic_door_double", 524, 0), wall("door_lounge", "clinic_door", 24, 0),
   *[wall(f"light_{i}", "clinic_ceiling_light", x, 96) for i, x in enumerate([90, 260, 430])],
   wall("poster_ichor", "med_poster_ichor_trial", 404, 40), wall("monitor", "med_monitor_vitals", 214, 62),
   deco("kiosk", "med_support_kiosk", 70, 4), deco("analyzer_small", "med_analyzer_a", 104, 4),
   furn("exam_chair_v", "clinic_exam_chair", 190, 16, (176, 6, 204, 16), 18), deco("vitals_cart", "clinic_vitals_cart", 222, 8),
   furn("exam_chair_s", "clinic_exam_chair", 310, 16, (296, 6, 324, 16), 18), deco("iv", "clinic_iv_stand", 290, 6), deco("cart", "clinic_cart", 336, 8),
   deco("sample_station", "med_sample_station", 370, 4),
   {"id": "aetheric", "sprite": "aetheric_analyzer_idle", "atlas": A5, "pos": at(450, 10), "solid": True,
    "footprint": {"x": J(424), "y": FY(0), "w": J(52), "h": J(10)}, "height": J(40),
    "states": [{"if": F("l5_aetheric_done"), "sprite": "aetheric_analyzer_active"}],
    "notes": "idle (cyan) -> active (crimson ichor analysis) after the scan"},
   deco("fridge", "ichor_fridge", 494, 4), deco("rack", "ichor_rack_red", 412, 6)],
 "npcs": [
   npc("nurse_vitals", "nurse", 240, 20, "Nurse", "left", dialogue="l5_station_vitals"),
   npc("nurse_samples", "orderly", 352, 22, "Nurse", "left", dialogue="l5_station_samples"),
   npc("tech_aetheric", "lab_tech", 464, 22, "Lab tech", "left", dialogue="l5_station_aetheric"),
   npc("alex", "alex_companion", 40, 40, "Alex", "right", barks=["Needles. Great.", "*Alex rubs the crook of his arm.*"])],
 "triggers": [
   ENTER("tests_arrive", (0, 0, 60, 56), [{"checkpoint": True}, {"objective": "Tests: questionnaire, vitals, blood sample, Aetheric analysis (any order)."}]),
   {"id": "st_questionnaire", "on": "interact", "once": True, "area": area(54, 0, 92, 16), "if": NF("l5_questionnaire_done"), "effects": [
       bark("*Question after question on the terminal. Sleep, mood, appetite, use. Evan answers most of them honestly.*", "narrator"), {"set_flag": "l5_questionnaire_done"}]}],
 "exits": [{"id": "to_group", "kind": "door", "area": area(500, 0, 552, 8), "to_room": "group_testing", "to_spawn": "from_tests", "locked_if": {"not": ALLTESTS},
            "locked_bark": "Not until the tests are done."},
           {"id": "to_lounge", "kind": "door", "area": area(0, 0, 48, 8), "to_room": "research_lounge", "to_spawn": "from_tests"}],
 "notes": "Four short walkable stations in any order (no minigame, no scoring, no reward): the questionnaire terminal, and the nurse/tech at vitals, samples and the Aetheric analyzer (talk to them). Time is compressed by narration; night outside the window."}

# ================================================================ 8. group testing room + exposure (scripted)
W, WALL, D = 480, 100, 92
# seats (engine x, depth z) - three rows; Evan and Alex in the middle row, readable; the elderly pair front left
P = [("participant_01", 150, 18), ("participant_02", 196, 18), ("participant_03", 242, 18), ("participant_04", 288, 18), ("participant_05", 334, 18),
     ("participant_06", 120, 50), ("participant_07", 340, 50),
     ("participant_08", 380, 50), ("participant_09", 260, 82),
     ("participant_10", 120, 82), ("participant_11", 166, 82)]
EVAN_SEAT, ALEX_SEAT = (214, 50), (276, 50)
WOMAN = "participant_06"                      # impatient young woman (provisional assignment)
FLOOR_ORDER = ["participant_02", "participant_08", "participant_04", "participant_01", "participant_07", "participant_03", "participant_09", "participant_05"]
def npc_anim(i, a): return {"npc_anim": {"id": i, "anim": a}}
exposure = [
   {"set_flag": "l5_tests_done"}, {"checkpoint": True}, bark("*Hours later. Outside, it's full dark now.*", "narrator"), {"wait": .4}, {"walk_to": at(*EVAN_SEAT)}, {"face": "right"}, {"pose": "study_seat"}, {"set_flag": "l5_group_seated"},
   {"wait": .8}, {"say": "l5_group_dose"},
   bark("*The doctor opens a metal case. Labelled vials, glowing a rusty ruby red. One for each of them.*", "narrator"),
   *[npc_anim(i, "hold") for i, _, _ in P], {"pose": "study_hold"}, {"wait": 1.2},
   *[x for i, _, _ in P for x in (npc_anim(i, "drink"), {"wait": .12})], {"pose": "study_drink"}, {"wait": 1.8},
   *[npc_anim(i, "seat") for i, _, _ in P], {"pose": "study_seat"},
   # onset: pleasant thinning, distance, fleeting sketched vistas (Evan's viewpoint: shared + evan pools)
   {"perception": {"cue": "l5_onset"}}, {"wait": 2.6}, {"perception": {"cue": "l5_vista"}}, {"wait": 2.4},
   # weakness: limbs heavy, sound muffled; Evan tries to stand, misses the chair, falls. Others go down over several beats
   {"perception": {"cue": "l5_weakness"}}, npc_anim(FLOOR_ORDER[0], "slump"), {"wait": .7}, npc_anim("participant_10", "slump"),
   {"pose": "study_weak"}, {"set_flag": "l5_evan_stood"}, {"wait": 1.4}, npc_anim(FLOOR_ORDER[0], "floor"), npc_anim(FLOOR_ORDER[1], "slump"), {"wait": .6},
   {"pose": "study_fall"}, {"wait": 1.3}, npc_anim(FLOOR_ORDER[1], "floor"), npc_anim("participant_11", "slump"), npc_anim("alex", "slump"),
   {"pose": "study_floor"}, {"wait": .7}, npc_anim(FLOOR_ORDER[2], "slump"), {"wait": .5}, npc_anim(FLOOR_ORDER[2], "floor"), npc_anim(FLOOR_ORDER[3], "floor"),
   npc_anim("alex", "floor"), {"set_flag": "l5_alex_down"}, {"wait": .6}, npc_anim(FLOOR_ORDER[4], "slump"), npc_anim(FLOOR_ORDER[5], "floor"), {"wait": .5},
   npc_anim(FLOOR_ORDER[4], "floor"), npc_anim(FLOOR_ORDER[6], "floor"), npc_anim(FLOOR_ORDER[7], "slump"), {"wait": .8}, npc_anim(FLOOR_ORDER[7], "floor"),
   npc_anim(WOMAN, "slump"),
   # intrusion: darkness, whispers, eyes/tendrils; the white-haired man leans over the trembling woman, she goes still
   {"perception": {"cue": "l5_intrusion"}}, {"wait": 1.2}, npc_anim("sadem_woman", "lean"), {"wait": 1.4},
   {"intrusion": {"kind": "eye_glow", "npc": "xeras", "alpha": .35, "id": "xeras_eyes"}}, npc_anim(WOMAN, "floor"), {"wait": 1.2},
   {"set_flag": "l5_sadem_at_evan"}, {"wait": .6}, npc_anim("sadem_evan", "lean"), {"intrusion": {"kind": "eye_glow", "npc": "sadem_evan", "alpha": .9, "id": "sadem_eyes"}},
   {"wait": 1.4}, {"say": "l5_sleep"},
   {"fade": {"to": 1, "duration": 2.4}}, {"wait": 2.6}, {"perception_clear": "all"}, {"set_flag": "l5_study_done"}, {"end_level": True}]
group = {"id": "group_testing", "name": "Group testing room", "style": {"d": "kit", "grid": [7, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile_b"},
 "camera": cam("fixed", 2, W, WALL, D, notes="Fixed 2x so all thirteen participants and the three observers stay in view (480 x 192 engine px)."),
 "lighting": {"ambient": "#dfe3ea", "sources": [*[light(f"ceiling_{i}", x, 40, 96, 170, "#ffffff", .5) for i, x in enumerate([100, 240, 380])],
     light("ichor_case_glow", 424, 30, 26, 34, "#ff4a3a", .55, notes="crimson glow of the opened vial case")],
   "notes": "Uncluttered clinical room, ordinary until the scripted exposure; the horror is the separate perception layer, never baked into walls."},
 "spawns": {"from_tests": at(30, 40)},
 "background": [bg("clinic_wall_tile", 0, repeat_x=True), bg("clinic_wall_panel", 240), {"sprite": "clinic_floor_tile_b", "atlas": A5, "floor": True}],
 "props": [
   wall("door", "clinic_door_double", 40, 0), *[wall(f"light_{i}", "clinic_ceiling_light", x, 96) for i, x in enumerate([100, 240, 380])],
   wall("screen", "med_monitor_scan", 300, 62), wall("poster", "clinic_poster_protocols", 160, 44),
   furn("cart", "clinic_cart", 424, 30, (414, 24, 434, 30), 24), {**deco("ichor_case", "ichor_case", 424, 31), "elev": J(22), "notes": "red vials; narrative prop, never an inventory item"},
   {**deco("evan_chair", "study_chair", EVAN_SEAT[0] - 7, EVAN_SEAT[1] - 2), "if": F("l5_evan_stood"),
    "notes": "Evan's empty chair: hidden while his seated composite (which includes a chair) is shown, so there is never a second chair"},
   {**deco("alex_chair", "study_chair", ALEX_SEAT[0], ALEX_SEAT[1] - 2), "if": F("l5_alex_down"),
    "notes": "Alex's chair after he falls (his seated candidate frames show a darker chair: tracked visual debt)"},
   {**deco("alex_board", "skateboard_floor", ALEX_SEAT[0] + 26, ALEX_SEAT[1] + 4, atlas=AI), "notes": "Alex's board, set down beside his chair; stays his"}],
 "npcs": [
   *[npc(i, i, x, z, "Participant" if i != WOMAN else "Young woman", "right", anim="seat") for i, x, z in P],
   npc("alex", "alex_study", ALEX_SEAT[0], ALEX_SEAT[1], "Alex", "right", anim="seat",
       anim_states=[{"if": F("l5_study_done"), "anim": "floor"}]),
   npc("attending_doctor", "attending_doctor", 404, 40, "Doctor", "left"),
   npc("sadem_woman", "sadem", 146, 66, "White-haired doctor", "left", **{"if": NF("l5_sadem_at_evan")}),
   npc("sadem_evan", "sadem", 246, 60, "White-haired doctor", "left", **{"if": F("l5_sadem_at_evan")}),
   npc("xeras", "xeras", 452, 6, "Scarred man", "right", notes="never mirrored; native facing")],
 "triggers": [ENTER("group_exposure", (0, 0, 120, 92), [{"script": exposure}], **{"if": NF("l5_study_done")},
                    notes="Checkpoint first; flags inside the script are presentation state only. A reload restarts the room and the scene cleanly (scripts are never saved).")],
 "exits": [],
 "notes": "Thirteen participants (Evan, Alex, eleven others: nine collapse to the floor, two elderly lose consciousness seated) and three observers (attending doctor, white-haired doctor, scarred man; internal ids only). The exposure is scripted presentation: no Sanity change, no damage, no item use, no reward, no power. Ends once at \"Sleep\"."}

PERC = {"ambient": True, "smoothing_s": .7, "cues": {
   "l5_onset": {"channels": {"haze": .4, "tint": .25, "vignette": .15, "muffle": .3}, "tint_color": "#a8b8d0", "attack_s": 3, "release_s": 2, "priority": 1, "scope": "script",
                "notes": "thinning: pleasant distance, sounds fade (no strobe)"},
   "l5_vista": {"channels": {"haze": .3}, "attack_s": 1.4, "hold_s": 2.4, "release_s": 1.6, "priority": 2, "scope": "script",
                "intrusions": [{"pool": "evan", "role": "vista", "alpha": .55, "attack_s": 1.4, "release_s": 1.6, "life_s": 4.2}],
                "notes": "fleeting impossible vista from Evan's own (sketched) pool"},
   "l5_weakness": {"channels": {"vignette": .5, "muffle": .7, "desaturate": .3, "haze": .35}, "attack_s": 2.5, "release_s": 2, "priority": 3, "scope": "script",
                   "intrusions": [{"pool": "viewpoint", "role": "eye", "edge": "right", "at": .25, "alpha": .4, "attack_s": 2}],
                   "notes": "limbs heavy, muffled; input is locked by the script, never by a channel"},
   "l5_intrusion": {"channels": {"vignette": .78, "tint": .35, "desaturate": .4, "distortion": .12, "whispers_gain": .8}, "tint_color": "#2a1a3a", "attack_s": 2.2, "release_s": 1.5, "priority": 4, "scope": "script",
                    "intrusions": [{"pool": "viewpoint", "role": "tendril", "edge": "left", "at": .7, "alpha": .75}, {"pool": "shared", "role": "tendril", "edge": "right", "at": .35, "alpha": .7},
                                   {"pool": "viewpoint", "role": "figure", "edge": "right", "at": .6, "alpha": .45}, {"pool": "evan", "role": "eye", "edge": "left", "at": .15, "alpha": .5}],
                    "notes": "darkness, whispers, eyes and tendrils; key silhouettes and dialogue stay readable (visual cap 0.85). Eye glow is actor-local."}}}

level = {"format": "shadows2d.level/1", "id": "level5_the_study", "title": "Level 5: The Study", "order": "5", "status": "draft",
 "summary": "Night. Evan and Alex ride the air-train to New Innsmouth, cross the medical campus to the research annex, check in, are interviewed separately, wait, go through the tests and join the group session, where the ichor dose ends in a scripted Beyond exposure and the white-haired doctor's \"Sleep.\"",
 "goal": "Ride to New Innsmouth.",
 "player": {"party": ["evan"], "start_room": "air_train", "start_spawn": "start", "goal_room": "group_testing", "disabled": ["attack", "powers", "board", "dash"]},
 "perception": PERC,
 "end": {"title": "Level 5 complete", "text": "\"Sleep.\" Darkness. (The next scene is not authored yet: stable end marker. No payment, no new power, no items gained or lost; Sanity unchanged.)"},
 "notes": "Design: design/levels/level5_the_study.md, design/levels/level5_handoff/ (scene plan, engine brief, acceptance). Layout: tools/layout_level5.py. Art: level5_kit_atlas (art/requests/level5_extraction.json), level5_fx_atlas (art/requests/level5_beyond_extraction.json), level5_cast_atlas (art/requests/level5_cast.json). Visual debt: art/character_art_registry.json. No combat, powers, Sanity mutation, medical minigame or reward.",
 "rooms": [train, station, plaza, lobby, interview, lounge, tests, group]}

# ---------------------------------------------------------------- dialogue
def dlg(id_, title, speakers, nodes, entry=None, notes=""):
    return {"format": "shadows2d.dialogue/1", "id": id_, "title": title, "level": "level5_the_study", "speakers": speakers,
            "entry": entry or [{"node": list(nodes)[0]}], "nodes": nodes, "notes": notes}
SP = {"evan": {"name": "Evan", "character": "evan"}, "alex": {"name": "Alex", "character": "alex"}, "narrator": {"name": "", "character": "narrator"}}
def chain(seq):
    """[(speaker, [lines]), ...] -> linear nodes n0..nk"""
    nodes = {}
    for i, (s, lines) in enumerate(seq):
        nodes[f"n{i}"] = {"speaker": s, "lines": lines, "next": f"n{i + 1}" if i + 1 < len(seq) else "@end"}
    return nodes
D = [
 dlg("l5_train_opening", "Air-train: the ride and the call", {**SP, "emera": {"name": "Emera (phone)", "character": "emera"}}, chain([
   ("alex", ["You're totally sure about this, yo? I mean, it is a fuckton of cash, but..."]),
   ("evan", ["You shouldn't have dosed up before coming with me."]),
   ("alex", ["Shit, man, I thought it'd calm me down."]),
   ("evan", ["Dopehead."]),
   ("alex", ["Takes one to know one."]),
   ("narrator", ["*Evan's phone rings.*"]),
   ("evan", ["Are you fucking serious...?", "Hello?"]),
   ("emera", ["Evan?"]), ("evan", ["Yeah."]),
   ("emera", ["How are...? Look, we need to talk. I know you... that we..."]),
   ("evan", ["Please don't do this."]),
   ("emera", ["We need to. You know we do."]),
   ("evan", ["Fine. Can I get back to you? I'm kind of in the middle of something."]),
   ("emera", ["You'd better call me back, Brewer."]),
   ("evan", ["I will. Once I'm done.", "Take care of yourself."]),
   ("emera", ["You, too."]),
   ("narrator", ["*Evan hangs up. Alex noticed. He doesn't say anything.*"])]),
   notes="Excerpt lines verbatim (LEVEL5_SCENE_PLAN.md section 1). Narration lines are stage directions (adaptation). Linear: no choice can skip the call. Emera is offscreen; the speaker label marks the phone."),
 dlg("l5_plaza_entrance", "Annex entrance", SP, chain([
   ("alex", ["Ugh, I hate that medical smell. Reminds me of rehab."]), ("evan", ["Think of the money."]), ("narrator", ["*Alex shrugs.*"])]),
   notes="Excerpt lines verbatim; the shrug is the excerpt's stage direction."),
 dlg("l5_reception", "Reception check-in", {**SP, "receptionist": {"name": "Receptionist", "character": "receptionist"}}, {
   "checkin": {"speaker": "narrator", "lines": ["*The receptionist checks their names against the list, then their medical information, one form at a time.*",
                                                 "*Separate interviews, she explains. For privacy. A colleague takes Alex down the corridor.*"],
               "effects": [{"set_flag": "l5_checked_in"}, {"objective": "Interview rooms: the door on the right."}], "next": "@end"},
   "done": {"speaker": "receptionist", "lines": ["The interview rooms are just through there."], "next": "@end"}},
   entry=[{"if": F("l5_checked_in"), "node": "done"}, {"node": "checkin"}],
   notes="The excerpt gives narration, not receptionist dialogue: adapted as concise narration (no invented medical history). Alex is hidden while away (npc 'if'); party, inventory and board untouched."),
 dlg("l5_interview", "Interview", {**SP, "interview_doctor": {"name": "Doctor", "character": "interview_doctor"}}, {
   **chain([
     ("narrator", ["*Routine questions. How much ichor, how often, what it does to him. Other substances. Why he uses.*",
                   "*School, work, family. She writes it all down.*"]),
     ("interview_doctor", ["Any other underlying psychological or medical illnesses?"]),
     ("evan", ["I, uh..."]),
     ("narrator", ["*Evan lowers his wristband. Three old scars. The doctor makes a note and says nothing.*"]),
     ("interview_doctor", ["Your mother was Cassandra Brewer, correct?"]),
     ("evan", ["This is supposed to be anonymous."]),
     ("interview_doctor", ["Everything is confidential, I assure you. She was a medic, lost in the Fall, correct?"]),
     ("evan", ["Yeah, thanks for the reminder. I got a question. What are we doing for the study?"]),
     ("interview_doctor", ["We want to study the effects of the ichor on subjects in real-time, so we'll medically administer dosages for you.",
                           "And we'll be monitoring your physical and psychological responses. Please just sign this waiver."]),
     ("narrator", ["*Evan skims the waiver. Anonymity guaranteed, as far as he can tell. He signs.*"]),
     ("interview_doctor", ["Excellent. Thank you."])])},
   notes="Excerpt lines verbatim. Routine topics compressed as narration (no invented doses, diagnoses or answers). Wristband staging restrained, no close-up. Ends: flag l5_waiver_signed + cut to the lounge (node effects)."),
 dlg("l5_lounge", "Waiting lounge", SP, chain([
   ("evan", ["They ask you about your dad?"]),
   ("alex", ["Yeah."]),
   ("narrator", ["*Alex looks at the floor. Then a grin, forced.*"]),
   ("alex", ["As if I know anything about the guy! Darcy barely remembers him, and she's got a memory like an Aether-core."]),
   ("narrator", ["*They both laugh.*", "*Evan thinks of his mother. He wishes he had some ichor, just to get his mind off it.*"])]),
   notes="Excerpt lines verbatim; restrained narration for Evan's grief (adaptation). No joke at Alex's expense."),
 dlg("l5_group_dose", "Group room: the dose", {**SP, "participant_06": {"name": "Young woman", "character": "participant_06"},
                                              "attending_doctor": {"name": "Doctor", "character": "attending_doctor"}}, chain([
   ("participant_06", ["Hey, enough waiting around. Let's get that free shit."]),
   ("attending_doctor", ["Of course. Please note that your dosage has been based on your biological metrics, psychological profile, and past history of use, so do not exchange samples.",
                         "And take the entire dose."]),
   ("participant_06", ["You don't have to tell me twice."])]),
   notes="Excerpt lines verbatim. Participant_06 (pink hair) is a provisional assignment for the impatient young woman."),
 dlg("l5_sleep", "Sleep", {**SP, "sadem": {"name": "White-haired doctor", "character": "sadem"}}, chain([("sadem", ["Sleep."])]),
   notes="Exact line. Speaker label hides the identity (no name in the player UI).")]
def station(id_, who, label, flag, text, done):
    return dlg(id_, label, {**SP, who: {"name": {"nurse": "Nurse", "orderly": "Nurse", "lab_tech": "Lab tech"}[who], "character": who}}, {
        "run": {"speaker": "narrator", "lines": [text], "effects": [{"set_flag": flag}], "next": "@end"},
        "done": {"speaker": who, "lines": [done], "next": "@end"}}, entry=[{"if": F(flag), "node": "done"}, {"node": "run"}],
        notes="Testing-wing station: compressed narration, no minigame, no reward (adaptation).")
D += [station("l5_station_vitals", "nurse", "Vitals", "l5_vitals_done", "*Cuff, clip, cold stethoscope. The nurse types numbers Evan can't read upside down.*", "All done here."),
      station("l5_station_samples", "orderly", "Blood sample", "l5_samples_done", "*A quick pinch in the arm. A few vials, labelled and gone before he can look at them.*", "That's everything we need."),
      station("l5_station_aetheric", "lab_tech", "Aetheric analysis", "l5_aetheric_done", "*Standard Aetheric analysis. The column hums and glows red while the tech watches the screens.*", "Analysis is logged. You're done.")]
# interview end effects: flag + cut to the lounge (no softlock: the script runs from a dialogue node effect)
last = D[3]["nodes"][f"n{len(D[3]['nodes']) - 1}"]
last["effects"] = [{"set_flag": "l5_waiver_signed"}, {"script": [{"wait": .3}, {"fade": {"to": 1, "duration": .6}}, {"wait": .7}, {"go": {"room": "research_lounge", "spawn": "from_interview"}}, {"fade": {"to": 0, "duration": .8}}]}]

# ---------------------------------------------------------------- NPC records (generic library ids; Sadem/Xeras canonical)
NPCS = {
 "sadem": ("Dr. Sadem", "story NPC (canonical Bible); player-facing label 'White-haired doctor' until revealed", "design/characters/sadem.md"),
 "xeras": ("General Xeras", "story NPC (canonical Bible); player-facing label 'Scarred man' until revealed", "design/characters/xeras.md"),
 "interview_doctor": ("Doctor", "extra: interviewing physician (provisional candidate B)", None),
 "attending_doctor": ("Doctor", "extra: reusable doctor with tablet (staff atlas A)", None),
 "receptionist": ("Receptionist", "extra: reusable medical receptionist (staff atlas A)", None),
 "nurse": ("Nurse", "extra: reusable nurse (staff atlas A)", None), "orderly": ("Orderly", "extra: reusable orderly (staff atlas A)", None),
 "lab_tech": ("Lab tech", "extra: reusable lab technician (staff atlas A)", None),
 "alex_companion": ("Alex", "Alex as Evan's companion actor (cells copied from the live alex_atlas)", None),
 "alex_study": ("Alex", "Alex study poses (provisional Alpha subset, seated/collapse)", None),
 **{f"participant_{i:02d}": ("Participant" if i != 6 else "Young woman", "extra: study participant", None) for i in range(1, 12)},
 **{f"commuter_{c}": ("Passenger", "extra: reusable seated Haven civilian", None) for c in "abcd"}}

FLAGS = [("l5_train_call_done", "Emera's call on the train has played (mandatory)"), ("l5_train_arrived", "The air-train has stopped at New Innsmouth (doors unlock)"),
 ("l5_plaza_entrance_done", "Alex's 'medical smell' exchange at the annex entrance has played"), ("l5_checked_in", "Checked in at reception; Alex taken to his own interview"),
 ("l5_waiver_signed", "Evan signed the waiver; Alex is back in the lounge"), ("l5_reunited", "Lounge exchange about Alex's father has played"),
 ("l5_questionnaire_done", "Testing wing: questionnaire station"), ("l5_vitals_done", "Testing wing: vitals station"), ("l5_samples_done", "Testing wing: blood sample station"),
 ("l5_aetheric_done", "Testing wing: Aetheric analysis (analyzer shows its active red state)"), ("l5_tests_done", "All tests done; group room unlocked"),
 ("l5_group_seated", "Group room: Evan has taken his seat (presentation)"), ("l5_evan_stood", "Group room: Evan tried to stand (his empty chair is shown)"),
 ("l5_alex_down", "Group room: Alex has fallen (his empty chair is shown)"), ("l5_sadem_at_evan", "Group room: the white-haired doctor has moved to Evan"),
 ("l5_study_done", "The study scene ended at 'Sleep' (level complete)")]


SHORT = {"air_train": "tr", "new_innsmouth_station": "st", "medical_plaza": "pz", "research_lobby": "lb", "interview_room": "iv",
         "research_lounge": "lg", "testing_wing": "ts", "group_testing": "gr"}


def prefix_ids():
    """Prop ids are unique per level: prefix them with the room's short code (lights' "prop" and states follow)."""
    for r in level["rooms"]:
        s = SHORT[r["id"]]
        for p in r.get("props", []):
            if "id" in p:
                p["id"] = f"{s}_{p['id']}"
        for src in (r.get("lighting") or {}).get("sources", []):
            if "prop" in src:
                src["prop"] = f"{s}_{src['prop']}"


def main():
    prefix_ids()
    (LVL / 'dialogue').mkdir(parents=True, exist_ok=True)
    (LVL / 'level5_the_study.level.json').write_text(json.dumps(level, indent=1, ensure_ascii=False) + '\n')
    for d in D:
        (LVL / 'dialogue' / f"{d['id']}.dialogue.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    for id_, (name, role, bio) in NPCS.items():
        rec = {"id": id_, "name": name, "speaker_id": id_, "role": role, "first_level": "level5_the_study",
               "sprites": {"atlas": "level5_cast_atlas", "cell": 160, "anims": f"art/atlases/prototype/atlas_meta.json -> level5_cast.chars.{id_}"},
               "default_dialogue": None, "default_bark": None}
        if bio:
            rec["bio"] = bio
        (ROOT / 'content/npcs' / f'{id_}.npc.json').write_text(json.dumps(rec, indent=2) + '\n')
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text())
    fl['flags'] = [f for f in fl['flags'] if not f['id'].startswith('l5_')] + [{"id": i, "set_in": "level5_the_study", "meaning": m} for i, m in FLAGS]
    fp.write_text(json.dumps(fl, indent=2, ensure_ascii=False) + '\n')
    print(f"level5_the_study: {len(level['rooms'])} rooms, {len(D)} dialogues, {len(NPCS)} NPC records, {len(FLAGS)} flags")


if __name__ == '__main__':
    main()
