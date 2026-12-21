# Level 5 (The Study) rooms, in engine px (Alex = 66) -> the level JSON, dialogues, NPC records and flags.
# Usage: python tools/layout_level5.py
# NOTE (2026-12-05): the level JSON has since been hand-tuned (painted rooms, cameras, lighting); this script no longer
# reproduces it byte-for-byte. Diff before re-running it, and port deliberate changes both ways.
# Owns content/levels/level5_the_study/ entirely (level + dialogue/), the Level 5 NPC records in content/npcs/ and the
# l5_* entries in content/flags.json. The level JSON stays the master the build reads; this script is the convenient way
# to re-tune geometry and re-issue the scene text. Design: design/levels/level5_the_study.md + design/levels/level5_handoff/.
# Dialogue: converted from the author-approved Markdown (design/dialogues/level5_the_study_*.md, authoritative). Each JSON
# file's "notes" names its source section; edit the Markdown, mirror the change here, re-run.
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

DLG_SRC = "design/dialogues/level5_the_study_{}.md"   # authoritative Markdown sources (author-approved 2026-11-29)
def say(d): return {"say": d}
def talk_d(d): return {"start_dialogue": d}
def obs(id_, box, dlg_id, once=True, cond=None, **k):
    t = {"id": id_, "on": "interact", "once": once, "area": area(*box), "effects": [talk_d(dlg_id)], **k}
    if cond:
        t["if"] = cond
    return t

# ================================================================ 1. air-train (single car, rear compartment)
W, WALL, D = 490, 122, 44
G = (19, 34, 78, 45)                      # glass inside train_wall_window: x offset, bottom above floor, w, h (measured)
mods = [("train_end_section", 0), ("train_wall_window", 41), ("train_pillar", 143), ("train_wall_window", 176),
        ("train_door_interior", 278), ("train_wall_window", 356), ("train_pillar", 458)]
wins = [x for s, x in mods if s == "train_wall_window"]
def layer(sprite, up, mid, tf, cf, **m):
    return {"sprite": sprite, "atlas": A5, "pos": {"x": 0, "y": WY(up)}, "motion": {"id": mid, "mask": "windows", "travel_factor": tf, "camera_factor": cf, **m}}
DOOR = (290, 0, 344, 10)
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
 "spawns": {"start": at(430, 26)},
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
   npc("commuter_reading", "commuter_c", 82, 7, "Passenger", "right", anim="read", dialogue="l5_train_passenger"),
   npc("commuter_phone", "commuter_a", 104, 7, "Passenger", "right"),
   npc("commuter_suit", "commuter_d", 60, 7, "Passenger", "right", anim="rest"),
   npc("alex", "alex_companion", 470, 20, "Alex", "left")],
 "triggers": [
   ENTER("train_opening", (360, 0, 490, 44), [{"script": [
       {"wait": .8}, say("l5_train_opening"), {"set_flag": "l5_train_call_done"},
       {"objective": "Ride to New Innsmouth. (Train doors in the middle of the car when you're ready.)"}]}], **{"if": NF("l5_train_call_done")}),
   {"id": "arrival_cue", "on": "interact", "once": True, "area": area(*DOOR), "if": ALL(F("l5_train_call_done"), NF("l5_train_arrived")),
    "effects": [{"script": [say("l5_train_arrival"), {"background_speed": {"target": 0, "duration": 6}}, {"wait": 6.2},
                            {"set_flag": "l5_train_arrived"}, {"objective": "Leave the train."}, {"checkpoint": True}]}],
    "notes": "Player-initiated arrival (approved spec option): exploration first, then the doors. Short scripted slow-down, never a real-time wait gate."},
   ENTER("arrived_state", (0, 0, 490, 44), [{"background_speed": 0}], **{"if": F("l5_train_arrived")},
         notes="Reload/re-entry after arrival: scenery already stopped, doors usable."),
   obs("phone", (372, 0, 442, 16), "l5_train_phone", once=False, cond=F("l5_train_call_done"),
       notes="Evan's phone (no phone UI): first a one-time reflection on the call, then the study flyer details"),
   obs("look_window", (180, 0, 270, 12), "l5_train_window", once=False, cond=F("l5_train_call_done"))],
 "exits": [{"id": "train_doors", "kind": "door", "area": area(*DOOR), "to_room": "new_innsmouth_station", "to_spawn": "from_train",
            "locked_if": NF("l5_train_arrived"), "locked_bark": "Not our stop yet."}],
 "notes": f"Single car, rear compartment. Dialogue: {DLG_SRC.format('air_train')}. Evan and Alex keep to the rear, away from the passengers; clear aisle. The call is mandatory and linear; arrival is player-initiated at the doors."}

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
   npc("platform_waiting", "phone_girl", 214, 26, "Commuter", "right"),
   npc("platform_walker", "white_cap_guy", 410, 34, "Commuter", "left", wander=40),
   npc("alex", "alex_companion", 104, 36, "Alex", "right", dialogue="l5_station_alex")],
 "triggers": [
   ENTER("station_arrive", (100, 0, 200, 52), [{"script": [bark("The doors open. Evan and Alex step onto the platform.", "narrator"),
       {"objective": "Find the clinical research facility (stairs on the right)."}, {"checkpoint": True}]}])],
 "exits": [{"id": "to_plaza", "area": area(520, 0, 560, 52), "to_room": "medical_plaza", "to_spawn": "from_station"},
           {"id": "back_to_train", "kind": "door", "area": area(118, 0, 182, 8), "to_room": "air_train", "to_spawn": "start", "locked_if": F("l5_train_arrived"),
            "locked_bark": "We're here. Come on."}],
 "notes": f"Short elevated platform. Dialogue: {DLG_SRC.format('new_innsmouth')}. Optional talk with Alex; no ticket cost; departure board shows Haven names only."}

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
 "spawns": {"from_station": at(52.8, 34), "from_lobby": at(560, 30)},
 "background": [
   {"exterior": "night", "pos": {"x": 0, "y": WY(0)}, "size": {"w": J(W), "h": J(WALL)}, "sprite": "px_city_distant", "sprite_drop": J(-60)},
   bg("ci_facade_arch", 40, 6), bg("ci_facade_windows", 104, 6), bg("ci_entrance_door", 169, 6), bg("ci_facade_banner", 225, 6), bg("ci_facade_tall", 274, 6),
   bg("ci_dome", 150, 88), bg("ci_roof_mansard", 50, 84), bg("ci_roof_windows", 236, 84),
   bg("ci_stairs", 159, 0),
   bg("ra_annex_block", 470, 0), bg("ra_annex_module", 368, 0), bg("ra_connector", 330, 0),
   bg("airship_civic_large", 300, 168, notes="passing airship (fixed anchor for the optional observation)"),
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
   {**deco("drone_b", "drone_cleaning", 470, 40), "elev": J(30), "notes": "groundskeeping drone (anchor for Alex's observation)"}],
 "npcs": [npc("alex", "alex_companion", 46, 42, "Alex", "right", dialogue="l5_plaza_alex")],
 "triggers": [
   ENTER("plaza_arrive", (0, 0, 80, 60), [{"checkpoint": True}, {"objective": "Find the clinical research facility: the glass annex on the right."}]),
   ENTER("annex_entrance", (500, 0, 610, 30), [{"script": [say("l5_plaza_entrance"), {"set_flag": "l5_plaza_entrance_done"},
       {"objective": "Check in at reception."}]}], **{"if": NF("l5_plaza_entrance_done")}),
   obs("obs_dome", (150, 0, 220, 14), "l5_obs_dome"),
   obs("obs_mural", (596, 0, 636, 14), "l5_obs_mural"),
   obs("obs_drone", (448, 30, 494, 50), "l5_obs_drone"),
   obs("obs_directory", (330, 0, 372, 18), "l5_obs_directory"),
   obs("obs_airship", (280, 0, 326, 14), "l5_obs_airship"),
   obs("obs_staff_pass", (312, 40, 350, 60), "l5_obs_staff_pass",
       notes="Optional one-shot look into the plaza bin (pz_bin): Evan notices a medical pass and leaves it. No item, flag for Level 6, "
             "objective or inventory change; Rose's pickup in Level 6 never depends on it. Box sits in front of the bin, clear of the "
             "directory (z 0-18) and airship (z 0-14) boxes.")],
 "exits": [{"id": "to_lobby", "kind": "door", "area": area(530, 0, 590, 8), "to_room": "research_lobby", "to_spawn": "from_plaza",
            "locked_if": NF("l5_plaza_entrance_done"), "locked_bark": "..."},
           {"id": "to_station", "area": area(0, 0, 10, 60), "to_room": "new_innsmouth_station", "to_spawn": "from_plaza"}],
 "notes": f"Dialogue: {DLG_SRC.format('new_innsmouth')}. Classical school in the background, glass annex as destination. Observations are one-shot and optional; the sting reassurance is optional (talk to Alex); the entrance exchange is mandatory once."}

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
   npc("alex", "alex_companion", 92, 30, "Alex", "right", **{"if": NF("l5_checked_in")})],
 "triggers": [ENTER("lobby_arrive", (0, 0, 80, 56), [{"checkpoint": True}, {"objective": "Check in at reception."}])],
 "exits": [{"id": "to_interview", "kind": "door", "area": area(326, 0, 378, 8), "to_room": "interview_room", "to_spawn": "from_lobby",
            "locked_if": NF("l5_checked_in"), "locked_bark": "Should check in first."},
           {"id": "to_plaza", "kind": "door", "area": area(14, 0, 66, 8), "to_room": "medical_plaza", "to_spawn": "from_lobby", "locked_if": F("l5_checked_in"),
            "locked_bark": "Already signed in. No backing out now."}],
 "notes": f"Dialogue: {DLG_SRC.format('new_innsmouth')}. Check-in at the desk; the escort to separate interviews is a fade + room change (no NPC pathing); Alex is hidden while away (party, inventory and board unchanged)."}

# ================================================================ 5. interview room
W, WALL, D = 240, 100, 50
interview = {"id": "interview_room", "name": "Interview room", "style": {"d": "kit", "grid": [4, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile_b"},
 "camera": cam("fixed", 3, W, WALL, D),
 "lighting": {"ambient": "#dfe3ea", "sources": [light("ceiling", 120, 18, 96, 140, "#ffffff", .5), light("screen", 60, 1, 50, 30, "#8fe0ff", .25)],
   "notes": "Neutral clinical lighting, compact office."},
 "spawns": {"from_lobby": at(80, 28)},
 "background": [bg("clinic_wall_panel", 0), bg("clinic_wall_tile", 119, repeat_x=True), {"sprite": "clinic_floor_tile_b", "atlas": A5, "floor": True}],
 "props": [wall("door", "clinic_door", 30, 0), wall("screen", "clinic_screen_brain", 60, 54), wall("poster", "clinic_poster_participants", 210, 40),
           wall("light", "clinic_ceiling_light", 120, 96),
           furn("desk", "clinic_desk_workstation", 140, 22, (88, 8, 196, 22), 22), deco("cabinet", "clinic_drawers", 214, 4), deco("plant", "clinic_plant_small", 92, 4)],
 "npcs": [npc("interview_doctor", "interview_doctor", 160, 4, "Doctor", "left", dialogue="l5_interview", anim="idle")],
 "triggers": [ENTER("interview_start", (0, 0, 240, 50), [{"checkpoint": True}, {"objective": "Complete the interview."},
                    {"script": [{"wait": .5}, {"face": "right"}, say("l5_interview")]}], **{"if": NF("l5_waiver_signed")},
                    notes="Starts on entry (one-time); branches converge; the waiver signature cuts to the lounge.")],
 "exits": [],
 "notes": f"Dialogue: {DLG_SRC.format('interview')}. Interviewing doctor (provisional physician candidate B; not the white-haired doctor). Evan's seated pose and the wristband gesture are narrated (visual debt)."}

# ================================================================ 6. waiting lounge
W, WALL, D = 320, 100, 56
lounge = {"id": "research_lounge", "name": "Waiting lounge", "style": {"d": "kit", "grid": [5, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile"},
 "camera": cam("follow", 3, W, WALL, D),
 "lighting": {"ambient": "#e4e2dc", "sources": [light("ceiling_a", 90, 20, 96, 140, "#fff6e8", .5), light("ceiling_b", 240, 20, 96, 140, "#fff6e8", .5),
     light("terminal_glow", 36, 2, 44, 34, "#8fe0ff", .3)],
   "notes": "Bright, slightly warmer than the clinic: waiting furniture."},
 "spawns": {"from_interview": at(40, 34), "from_tests": at(290, 30)},
 "background": [bg("clinic_wall_tile", 0, repeat_x=True), bg("clinic_wall_stripe", 120), {"sprite": "clinic_floor_tile", "atlas": A5, "floor": True}],
 "props": [wall("door_tests", "clinic_door", 290, 0), wall("art", "clinic_art_b", 150, 46), wall("poster", "clinic_poster_research", 236, 46),
           wall("light_a", "clinic_ceiling_light", 90, 96), wall("light_b", "clinic_ceiling_light", 240, 96),
           deco("terminal", "ra_screen_kiosk", 36, 4, notes="medical information terminal"), furn("vending", "st_vending", 66, 6, (52, 0, 80, 6), 40),
           furn("armchair_a", "clinic_armchair", 116, 16, (100, 6, 132, 16), 14), furn("armchair_b", "clinic_armchair", 206, 16, (190, 6, 222, 16), 14),
           deco("table", "clinic_side_table", 162, 14), deco("plant", "clinic_plant", 254, 6)],
 "npcs": [npc("alex", "alex_companion", 214, 30, "Alex", "left", dialogue="l5_lounge_alex", **{"if": F("l5_alex_returned")}),
          npc("staff", "orderly", 240, 46, "Staff", "left", **{"if": F("l5_reunited")})],
 "triggers": [
   ENTER("lounge_arrive", (0, 0, 320, 56), [{"script": [{"wait": .4}, say("l5_lounge_doctor"), {"set_flag": "l5_lounge_waiting"},
        {"objective": "Wait for Alex. (Sit in the armchair when you're ready.)"}, {"checkpoint": True}]}], **{"if": NF("l5_lounge_waiting")}),
   obs("obs_painting", (134, 0, 168, 10), "l5_obs_painting", once=False),
   obs("obs_terminal", (20, 0, 50, 16), "l5_obs_terminal", once=False),
   obs("obs_vending", (52, 0, 84, 16), "l5_obs_vending", once=False),
   obs("obs_phone", (150, 14, 176, 30), "l5_lounge_phone", once=False, notes="Evan's phone (no phone UI), at the side table"),
   {"id": "sit_wait", "on": "interact", "once": True, "area": area(100, 14, 134, 30), "if": ALL(F("l5_lounge_waiting"), NF("l5_alex_returned")),
    "effects": [{"script": [say("l5_lounge_sit"), {"fade": {"to": 1, "duration": .6}}, {"wait": .7}, {"set_flag": "l5_alex_returned"},
                            {"fade": {"to": 0, "duration": .8}}, {"wait": .4}, say("l5_lounge"), {"set_flag": "l5_reunited"},
                            {"objective": "Head for the testing wing (door on the right)."}, {"checkpoint": True}]}],
    "notes": "Empty chair: sit and wait (narrated; no seated pose) -> time transition -> Alex returns (mandatory exchange)."},
   {"id": "staff_summons", "on": "enter", "once": True, "area": area(252, 0, 320, 56), "if": ALL(F("l5_reunited"), NF("l5_tests_called")),
    "effects": [{"script": [say("l5_lounge_staff"), {"set_flag": "l5_tests_called"}, {"objective": "Complete the preliminary medical tests."}]}]},
   {"id": "staff_summons_door", "on": "interact", "once": True, "area": area(266, 0, 314, 8), "if": ALL(F("l5_reunited"), NF("l5_tests_called")),
    "effects": [{"script": [say("l5_lounge_staff"), {"set_flag": "l5_tests_called"}, {"objective": "Complete the preliminary medical tests."}]}],
    "notes": "same summons from the door itself, so a player already standing there is never stuck"}],
 "exits": [{"id": "to_tests", "kind": "door", "area": area(266, 0, 314, 8), "to_room": "testing_wing", "to_spawn": "from_lounge", "locked_if": NF("l5_tests_called"), "locked_bark": "..."}],
 "notes": f"Dialogue: {DLG_SRC.format('lounge')}. Wait (story time compressed by the chair interaction), Alex returns, father exchange, optional reflection, staff summons to the tests."}

# ================================================================ 7. medical testing wing
W, WALL, D = 560, 100, 56
STATIONS = [("questionnaire", "l5_questionnaire_done", 70), ("vitals", "l5_vitals_done", 190), ("samples", "l5_samples_done", 310), ("aetheric", "l5_aetheric_done", 450)]
ALLTESTS = ALL(*[F(f) for _, f, _ in STATIONS])
SUMMON = [{"script": [say("l5_tests_summons"), {"set_flag": "l5_tests_done"}, {"objective": "Join the other study participants (double doors)."}, {"checkpoint": True}]}]
tests = {"id": "testing_wing", "name": "Testing wing", "style": {"d": "kit", "grid": [6, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile"},
 "camera": cam("follow", 3, W, WALL, D),
 "lighting": {"ambient": "#e2e6ee", "sources": [
     *[light(f"ceiling_{i}", x, 20, 96, 150, "#ffffff", .5) for i, x in enumerate([90, 260, 430])],
     light("kiosk_glow", 70, 2, 40, 40, "#8fe0ff", .3), light("vitals_glow", 214, 4, 40, 30, "#8fe0ff", .25),
     {**light("analyzer_red", 450, 6, 50, 70, "#ff3a32", .8, glow=.4), "on_if": F("l5_aetheric_done"), "notes": "ichor-related analysis: crimson, from the scan on"},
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
   furn("exam_bed_v", "clinic_exam_bed", 196, 14, (172, 6, 220, 14), 14), deco("vitals_cart", "clinic_vitals_cart", 226, 8),
   furn("exam_chair_s", "clinic_exam_chair", 310, 16, (296, 6, 324, 16), 18), deco("iv", "clinic_iv_stand", 290, 6), deco("cart", "clinic_cart", 336, 8),
   deco("sample_station", "med_sample_station", 370, 4),
   {"id": "aetheric", "sprite": "aetheric_analyzer_idle", "atlas": A5, "pos": at(450, 10), "solid": True,
    "footprint": {"x": J(424), "y": FY(0), "w": J(52), "h": J(10)}, "height": J(40),
    "states": [{"if": F("l5_aetheric_done"), "sprite": "aetheric_analyzer_active"}],
    "notes": "idle (cyan) -> active (crimson ichor analysis) after the scan"},
   deco("fridge", "ichor_fridge", 494, 4), deco("rack", "ichor_rack_red", 412, 6)],
 "npcs": [
   npc("doctor_vitals", "nurse", 240, 20, "Doctor", "left", dialogue="l5_station_vitals"),
   npc("staff_samples", "orderly", 352, 22, "Staff", "left", dialogue="l5_station_samples"),
   npc("staff_aetheric", "lab_tech", 464, 22, "Staff", "left", dialogue="l5_station_aetheric"),
   npc("alex", "alex_companion", 150, 38, "Alex", "right", dialogue="l5_tests_alex")],
 "triggers": [
   ENTER("tests_arrive", (0, 0, 60, 56), [{"checkpoint": True}, {"objective": "Complete the preliminary medical tests: questionnaire, vitals, blood sample, Aetheric analysis."}]),
   obs("st_questionnaire", (54, 0, 92, 16), "l5_station_questionnaire", cond=NF("l5_questionnaire_done")),
   {"id": "summons", "on": "enter", "once": True, "area": area(488, 0, 560, 56), "if": ALL(ALLTESTS, NF("l5_tests_done")), "effects": SUMMON},
   {"id": "summons_door", "on": "interact", "once": True, "area": area(500, 0, 552, 8), "if": ALL(ALLTESTS, NF("l5_tests_done")), "effects": SUMMON,
    "notes": "same summons from the door, so finishing the last station beside it never strands the player"}],
 "exits": [{"id": "to_group", "kind": "door", "area": area(500, 0, 552, 8), "to_room": "group_testing", "to_spawn": "from_tests", "locked_if": NF("l5_tests_done"),
            "locked_bark": "The tests are complete. Wait for the group-session summons.", "locked_bark_missing": [{'flag': 'l5_questionnaire_done', 'label': 'questionnaire (terminal on the left)'}, {'flag': 'l5_vitals_done', 'label': 'vitals'}, {'flag': 'l5_samples_done', 'label': 'blood sample'}, {'flag': 'l5_aetheric_done', 'label': 'Aetheric scan'}]},
           {"id": "to_lounge", "kind": "door", "area": area(0, 0, 48, 8), "to_room": "research_lounge", "to_spawn": "from_tests"}],
 "notes": f"Dialogue: {DLG_SRC.format('lounge')}. Four brief stations in any order (independent flags): questionnaire terminal, vitals (the expanded fitness / raccoon-brain beat), blood sample, Aetheric scan. No minigame, scoring or reward. Hours pass in the summons narration; night outside the window."}

# ================================================================ 8. group testing room + exposure (scripted)
W, WALL, D = 480, 100, 92
# Six subjects (author-approved 2026-12-05, New_Innsmouth_Study_Cinematics handoff): participants 01, 02, 06, 10 + Evan and Alex.
# 03, 04, 05, 07, 08, 09 and 11 are archived (art/source, level5_cast, content/npcs) for Book Two and must not come back here.
P = [("participant_01", 150, 18), ("participant_02", 288, 18),
     ("participant_06", 120, 50),
     ("participant_10", 260, 82)]
TALKERS = {"participant_06": ("Young woman", "l5_group_woman"), "participant_01": ("Young man", "l5_group_nervous"),
           "participant_10": ("Elderly man", "l5_group_elderly_man")}   # l5_group_student (05) and l5_group_elderly_woman (11): library only
EVAN_SEAT, ALEX_SEAT = (214, 50), (276, 50)
WOMAN = "participant_06"                      # impatient young woman (provisional assignment)
def npc_anim(i, a): return {"npc_anim": {"id": i, "anim": a}}
session = [
   {"set_flag": "l5_group_session_started"}, {"walk_to": at(*EVAN_SEAT)}, {"face": "right"}, {"pose": "study_seat"}, {"set_flag": "l5_group_seated"},
   {"wait": .6}, say("l5_group_admin"),
   *[npc_anim(i, "hold") for i, _, _ in P], npc_anim("alex", "vial_inspect"), {"pose": "study_hold"}, {"wait": 1.2},
   *[x for i, _, _ in P for x in (npc_anim(i, "drink"), {"wait": .12})], {"wait": round(.12 * (11 - len(P)), 2)}, npc_anim("alex", "vial_drink"), {"pose": "study_drink"}, {"wait": 1.8},
   *[npc_anim(i, "seat") for i, _, _ in P], npc_anim("alex", "vial_after"), {"pose": "study_seat"},
   # onset: pleasant haze, the room thinning, fleeting graphite geometry (Evan's viewpoint: shared + evan pools)
   {"perception": {"cue": "l5_onset"}}, {"wait": 1.6}, say("l5_group_onset_a"), {"perception": {"cue": "l5_vista"}}, {"wait": 1.6}, say("l5_group_onset_b"),
   # weakness: 02 slumps then falls, 10 slumps to unconscious_seated (held, never the floor), 01 slumps then falls as Alex goes
   # down; the waits of the seven removed subjects are kept so the beat timing is unchanged
   {"perception": {"cue": "l5_weakness"}}, say("l5_group_onset_c"), npc_anim("participant_02", "slump"), npc_anim("participant_10", "slump"),
   {"pose": "study_weak"}, {"set_flag": "l5_evan_stood"}, {"wait": 1.2}, npc_anim("participant_02", "floor"), {"wait": .5},
   {"pose": "study_fall"}, {"wait": 1.3}, npc_anim("alex", "slump"),
   {"pose": "study_floor"}, {"wait": .7}, npc_anim("participant_01", "slump"), {"wait": .5}, npc_anim("participant_01", "floor"),
   npc_anim("alex", "floor"), {"set_flag": "l5_alex_down"}, {"wait": .6}, {"wait": .5}, {"wait": .8},
   npc_anim(WOMAN, "slump"), say("l5_group_collapse"),
   # intrusion: darkness, whispers, eyes/tendrils; the white-haired doctor bends over the trembling woman, she goes still
   {"perception": {"cue": "l5_intrusion"}}, {"wait": 1.0}, npc_anim("sadem_woman", "lean"), {"wait": 1.2},
   {"intrusion": {"kind": "eye_glow", "npc": "xeras", "alpha": .35, "id": "xeras_eyes"}}, npc_anim(WOMAN, "floor"), {"wait": 1.0},
   {"set_flag": "l5_sadem_at_evan"}, {"wait": .5}, say("l5_group_approach_a"),
   npc_anim("sadem_evan", "lean"), {"intrusion": {"kind": "eye_glow", "npc": "sadem_evan", "alpha": .9, "id": "sadem_eyes"}}, {"wait": .6},
   say("l5_group_approach_b"), {"wait": .4}, say("l5_sleep"),
   {"fade": {"to": 1, "duration": 2.4}}, {"wait": 2.6}, {"perception_clear": "all"}, {"set_flag": "l5_study_done"},
   # hand over on black to Interlude I (tools/layout_level6.py); the fade stays black across the handover. Level 5's "end" text stays
   # the fallback if the interlude is ever missing from a build.
   {"end_level": "interlude_01_blue_rose"}]
group = {"id": "group_testing", "name": "Group testing room", "style": {"d": "kit", "grid": [7, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "clinic_floor_tile_b"},
 "camera": cam("fixed", 2, W, WALL, D, notes="Fixed 2x so all thirteen participants and the three observers stay in view (480 x 192 engine px)."),
 "lighting": {"ambient": "#dfe3ea", "sources": [*[light(f"ceiling_{i}", x, 40, 96, 170, "#ffffff", .5) for i, x in enumerate([100, 240, 380])],
     light("ichor_case_glow", 424, 30, 26, 34, "#ff4a3a", .55, notes="crimson glow of the vial case")],
   "notes": "Uncluttered clinical room, ordinary until the scripted exposure; the horror is the separate perception layer, never baked into walls."},
 "spawns": {"from_tests": at(30, 40)},
 "background": [bg("clinic_wall_tile", 0, repeat_x=True), bg("clinic_wall_panel", 240), {"sprite": "clinic_floor_tile_b", "atlas": A5, "floor": True}],
 "props": [
   wall("door", "clinic_door_double", 40, 0), *[wall(f"light_{i}", "clinic_ceiling_light", x, 96) for i, x in enumerate([100, 240, 380])],
   wall("screen", "med_monitor_scan", 300, 62), wall("poster", "clinic_poster_protocols", 160, 44),
   furn("cart", "clinic_cart", 424, 30, (414, 24, 434, 30), 24), {**deco("ichor_case", "ichor_case", 424, 31), "elev": J(22), "notes": "ruby-rust vials; narrative prop, never an inventory item"},
   {**deco("evan_chair", "study_chair", EVAN_SEAT[0] - 7, EVAN_SEAT[1] - 2), "sort_offset": -5,
    "notes": "Draw Evan's independent chair behind the seated actor and keep it visible after he stands."},
   {**deco("alex_chair", "study_chair", ALEX_SEAT[0], ALEX_SEAT[1] - 2),
    "notes": "Alex's chair, always drawn: every Alex study frame is approved illustrated art without a chair (2026-12-04)"},
   {**deco("alex_board", "skateboard_floor", ALEX_SEAT[0] + 26, ALEX_SEAT[1] + 4, atlas=AI), "notes": "Alex's board, set down beside his chair; stays his"},
   *[{**deco(f"chair_{i[-2:]}", "study_chair", x - 7, z - 2), "notes": f"{i}'s chair, always drawn: the illustrated study_group_cast frames carry no chair"} for i, x, z in P]],
 "npcs": [
   *[npc(i, i, x, z, TALKERS.get(i, ("Participant",))[0], "right", anim="seat", **({"dialogue": TALKERS[i][1]} if i in TALKERS else {})) for i, x, z in P],
   npc("alex", "alex_study", ALEX_SEAT[0], ALEX_SEAT[1], "Alex", "right", anim="seat", anim_states=[{"if": F("l5_study_done"), "anim": "floor_still"}]),
   npc("attending_doctor", "attending_doctor", 398, 56, "Doctor", "left"),
   npc("sadem_woman", "sadem", 146, 66, "White-haired doctor", "left", **{"if": NF("l5_sadem_at_evan")}),
   npc("sadem_evan", "sadem", 246, 60, "White-haired doctor", "left", **{"if": F("l5_sadem_at_evan")}),
   npc("xeras", "xeras", 452, 6, "Scarred man", "right", dialogue="l5_group_scarred_man", notes="never mirrored; native facing")],
 "triggers": [
   ENTER("group_enter", (0, 0, 120, 92), [{"script": [{"wait": .4}, say("l5_group_enter"), {"set_flag": "l5_group_entered"}, {"objective": "Take your seat (the empty chair)."},
       {"checkpoint": True}]}], **{"if": NF("l5_group_entered")}, notes="Safe pre-session checkpoint after the arrival exchange."),
   {"id": "take_seat", "on": "interact", "once": True, "area": area(192, 40, 236, 60), "if": ALL(F("l5_group_entered"), NF("l5_study_done")),
    "effects": [{"script": session}], "notes": "One-time mandatory linear scene. Presentation only: no Sanity, damage, item, reward or power. Ends once at 'Sleep.'"}],
 "exits": [],
 "notes": f"Dialogue: {DLG_SRC.format('group_session')}. Six subjects (Evan, Alex and participants 01, 02, 06, 10: three collapse to the floor, the elderly man loses consciousness seated) and three observers (attending doctor, white-haired doctor, scarred man; internal ids only)."}

PERC = {"ambient": True, "smoothing_s": .7, "cues": {
   "l5_onset": {"channels": {"haze": .4, "tint": .25, "vignette": .15, "muffle": .3}, "tint_color": "#a8b8d0", "attack_s": 3, "release_s": 2, "priority": 1, "scope": "script",
                "intrusions": [{"pool": "evan", "role": "geometry", "edge": "right", "at": .3, "alpha": .35, "attack_s": 1.5, "release_s": 1.5, "life_s": 3.5}],
                "notes": "pleasant haze, the room thinning; one restrained graphite form (no strobe)"},
   "l5_vista": {"channels": {"haze": .3}, "attack_s": 1.4, "hold_s": 2.4, "release_s": 1.6, "priority": 2, "scope": "script",
                "intrusions": [{"pool": "evan", "role": "vista", "alpha": .55, "attack_s": 1.4, "release_s": 1.6, "life_s": 4.2}],
                "notes": "fleeting impossible vista from Evan's own (sketched) pool"},
   "l5_weakness": {"channels": {"vignette": .5, "muffle": .7, "desaturate": .3, "haze": .35}, "attack_s": 2.5, "release_s": 2, "priority": 3, "scope": "script",
                   "intrusions": [{"pool": "shared", "role": "eye", "edge": "right", "at": .25, "alpha": .4, "attack_s": 2}],
                   "notes": "voices indistinct, limbs heavy; input is locked by the script, never by a channel"},
   "l5_intrusion": {"channels": {"vignette": .78, "tint": .35, "desaturate": .4, "distortion": .12, "whispers_gain": .8}, "tint_color": "#2a1a3a", "attack_s": 2.2, "release_s": 1.5, "priority": 4, "scope": "script",
                    "intrusions": [{"pool": "viewpoint", "role": "tendril", "edge": "left", "at": .7, "alpha": .75}, {"sprite": "bey_tendril_curl", "edge": "right", "at": .55, "alpha": .65},
                                   {"pool": "viewpoint", "role": "figure", "edge": "right", "at": .6, "alpha": .45}, {"pool": "evan", "role": "eye", "edge": "left", "at": .15, "alpha": .5}],
                    "notes": "darkness, whispers, eyes and tendrils (shared + Evan pools; Alex's pool reserved for his own viewpoint). Readable (visual cap 0.85). Eye glow is actor-local."}}}

level = {"format": "shadows2d.level/1", "id": "level5_the_study", "title": "Level 5: The Study", "order": "5", "status": "draft",
 "summary": "Night. Evan and Alex ride the air-train to New Innsmouth, cross the medical campus to the research annex, check in, are interviewed separately, wait, go through the preliminary tests and join the group session, where the ichor dose ends in a scripted Beyond exposure and the white-haired doctor's \"Sleep.\"",
 "goal": "Ride to New Innsmouth.",
 "player": {"party": ["evan"], "start_room": "air_train", "start_spawn": "start", "goal_room": "group_testing", "disabled": ["attack", "powers", "board", "dash"]},
 "perception": PERC,
 "end": {"title": "Level 5 complete", "text": "\"Sleep.\" Darkness. (The next scene is not authored yet: stable end marker. No payment, no new power, no items gained or lost; Sanity unchanged.)"},
 "notes": "Design: design/levels/level5_the_study.md. Dialogue (authoritative, author-approved 2026-11-29): design/dialogues/level5_the_study_*.md, converted by tools/layout_level5.py into dialogue/. Art: level5_kit_atlas, level5_fx_atlas, level5_cast_atlas. Visual debt: art/character_art_registry.json. No combat, powers, Sanity mutation, withdrawal, medical minigame, compensation or reward.",
 "rooms": [train, station, plaza, lobby, interview, lounge, tests, group]}

# ---------------------------------------------------------------- dialogue (converted from the approved Markdown; see each file's "notes")
def dlg(id_, title, speakers, nodes, entry=None, notes="", src=None):
    return {"format": "shadows2d.dialogue/1", "id": id_, "title": title, "level": "level5_the_study", "speakers": speakers,
            "entry": entry or [{"node": list(nodes)[0]}], "nodes": nodes,
            "notes": (f"Source: {DLG_SRC.format(src)} (authoritative; edit there, then re-run tools/layout_level5.py). " if src else "") + notes}
SP = {"evan": {"name": "Evan", "character": "evan"}, "alex": {"name": "Alex", "character": "alex"}, "narrator": {"name": "", "character": "narrator"},
      "evan_thought": {"name": "Evan (thinking)", "character": "evan"}}
def chain(seq, prefix="n", last_next="@end"):
    """[(speaker, [lines]) | (speaker, [lines], {node extras}), ...] -> linear nodes"""
    nodes = {}
    for i, it in enumerate(seq):
        s, lines = it[0], it[1]
        nodes[f"{prefix}{i}"] = {"speaker": s, "lines": lines, "next": f"{prefix}{i + 1}" if i + 1 < len(seq) else last_next, **(it[2] if len(it) > 2 else {})}
    return nodes
N = lambda *l: ("narrator", [f"*{x}*" for x in l])
def one(id_, src, who, line, title, notes="Optional one-shot observation (proposed adaptation, approved)."):
    sp = {**SP} if who in SP else {**SP, who: {"name": who.title(), "character": who}}
    return dlg(id_, title, sp, {"n0": {"speaker": who, "lines": [line], "next": "@end"}}, notes=notes, src=src)
DOC = {"interview_doctor": {"name": "Doctor", "character": "interview_doctor"}}
EMERA = {"emera": {"name": "Emera (phone)", "character": "emera"}}
D = [
 # ---- air-train
 dlg("l5_train_opening", "Air-train: the ride and the call", {**SP, **EMERA}, chain([
   N("Alex hugs his board a little closer under his arm, head lolling lazily."),
   ("alex", ["You're totally sure about this, yo? I mean, it is a fuckton of cash, but..."]),
   ("evan", ["You shouldn't have dosed up before coming with me."]),
   ("alex", ["Shit, man, I thought it'd calm me down."]),
   ("evan", ["Dopehead."]),
   ("alex", ["Takes one to know one."]),
   N("Evan's phone rings."),
   ("evan", ["Are you fucking serious...?"]),
   N("Evan considers letting it ring, then answers."),
   ("evan", ["Hello?"]),
   ("emera", ["Evan?"]), ("evan", ["Yeah."]),
   ("emera", ["How are...?"]), N("She trails off."),
   ("emera", ["Look, we need to talk. I know you... that we..."]),
   ("evan", ["Please don't do this."]),
   ("emera", ["We need to. You know we do."]),
   ("evan", ["Fine. Can I get back to you? I'm kind of in the middle of something."]),
   ("emera", ["You'd better call me back, Brewer."]),
   ("evan", ["I will. Once I'm done."]), N("A brief pause."),
   ("evan", ["Take care of yourself."]),
   ("emera", ["You, too."]),
   N("Evan hangs up. Alex watches from the corner of his eye but says nothing.")]),
   notes="Sections 1-2, unbranched. Emera is a remote speaker (label marks the phone); never spawned.", src="air_train"),
 dlg("l5_train_phone", "Air-train: Evan's phone", SP, {
   "reflect": {"speaker": "evan_thought", "lines": ["We used to end those calls with \"I love you.\""], "effects": [{"set_flag": "l5_train_phone_reflection_seen"}], "next": "@end"},
   "flyer": {"speaker": "evan_thought", "lines": ["Five thousand marks. They confirmed everything on the flyer when I called."], "next": "@end"}},
   entry=[{"if": NF("l5_train_phone_reflection_seen"), "node": "reflect"}, {"node": "flyer"}],
   notes="Section 3: one-time reflection, then the study flyer thought (no flyer prop; the phone stands in, as the spec allows). No compensation granted.", src="air_train"),
 one("l5_train_window", "air_train", "evan_thought", "At least the view's nice.", "Air-train: window"),
 dlg("l5_train_passenger", "Air-train: passenger", {**SP, "commuter_c": {"name": "Passenger", "character": "commuter_c"}},
     {"n0": {"speaker": "commuter_c", "lines": ["Sorry, was I in your way?"], "next": "@end"}}, notes="Section 3: optional ambient line.", src="air_train"),
 dlg("l5_train_arrival", "Air-train: arrival", {**SP, "announcement": {"name": "Announcement", "character": "narrator"}}, chain([
   ("announcement", ["Now arriving at New Innsmouth."]), N("The city scenery gradually slows. The train comes to a stop.")]),
   notes="Section 4. The slow-down and door unlock follow in the trigger script.", src="air_train"),
 # ---- New Innsmouth
 dlg("l5_station_alex", "Station: where we're going", SP, {
   **chain([("alex", ["Yo, you know where we're going, right?"]), ("evan", ["Medical school's supposed to be right outside the station."]), ("alex", ["Sweet. Less walking."])])},
   notes="Section 1: optional conversation.", src="new_innsmouth"),
 one("l5_obs_dome", "new_innsmouth", "evan", "That's the main campus. Probably worth sketching sometime.", "Plaza: dome"),
 one("l5_obs_mural", "new_innsmouth", "evan", "I wonder how long something like this takes to make.", "Plaza: mural"),
 one("l5_obs_drone", "new_innsmouth", "alex", "Little dude's probably got a better work ethic than me.", "Plaza: drone"),
 one("l5_obs_directory", "new_innsmouth", "evan", "Clinical research annex. This way.", "Plaza: directory"),
 dlg("l5_obs_staff_pass", "Plaza: the bin (staff pass foreshadowing)", SP, chain([
   ("evan_thought", ["Huh. Some medical pass or whatever."]),
   ("evan_thought", ["None of my business."])]),
   notes="Author-directed addition 2026-11-29 (section 'Staff pass foreshadowing'). Optional one-shot; no pickup, no item, no Level 6 flag.", src="new_innsmouth"),
 one("l5_obs_airship", "new_innsmouth", "alex", "Man, I'd love to get my hands on one of those engines.", "Plaza: airship",
     notes="Optional one-shot; anchored to the airship placed in the plaza sky."),
 dlg("l5_plaza_alex", "Plaza: is this a sting?", SP, {
   **chain([("alex", ["You sure this ain't some kinda sting?"]), ("evan", ["I called ahead. Everything on the flyer checked out."]),
            ("alex", ["Yeah, but cops can lie, right?"]),
            ("evan", ["My dad's a cop, Alex. I know how this stuff works.", "They can't advertise free ichor, ask us to show up and then arrest us for it. I'd have a field day with that."]),
            ("alex", ["Alright, man. You're the expert."], {"effects": [{"set_flag": "l5_plaza_reassurance_seen"}]})]),
   "again": {"speaker": "narrator", "lines": ["*Alex nods toward the annex.*"], "next": "@end"}},
   entry=[{"if": F("l5_plaza_reassurance_seen"), "node": "again"}, {"node": "n0"}],
   notes="Section 3: optional, one-time (afterwards a stage direction only). Evan's subjective reasoning, not legal advice.", src="new_innsmouth"),
 dlg("l5_plaza_entrance", "Annex entrance", SP, chain([
   N("Alex wrinkles his nose as they approach the annex."),
   ("alex", ["Ugh, I hate that medical smell.", "Reminds me of rehab."]), ("evan", ["Think of the money."]), N("Alex shrugs.")]),
   notes="Section 4: mandatory, manuscript dialogue; trigger once at the doorway.", src="new_innsmouth"),
 dlg("l5_reception", "Reception check-in", {**SP, "receptionist": {"name": "Receptionist", "character": "receptionist"}}, {
   **chain([("receptionist", ["Good evening. How can I help you?"]),
            ("evan", ["We're here for the ichor study. I called earlier."]),
            ("receptionist", ["Of course. I'll just need some information from both of you."]),
            N("She checks them in and enters their medical information."),
            ("receptionist", ["We'll be interviewing you separately, for privacy reasons."]),
            ("alex", ["Separately?"]), ("receptionist", ["It's strictly procedure."]), ("evan", ["Alright."]),
            N("She indicates the interview rooms."),
            ("receptionist", ["If you'll follow me, please."], {"effects": [{"set_flag": "l5_checked_in"}, {"objective": "Complete the interview."},
                {"script": [{"fade": {"to": 1, "duration": .6}}, {"wait": .7}, {"go": {"room": "interview_room", "spawn": "from_lobby"}}, {"fade": {"to": 0, "duration": .8}}]}]})])},
   entry=[{"node": "n0"}],
   notes="Section 5. Escort = fade + room change (no NPC pathing); Alex is hidden while at his own interview (not shown).", src="new_innsmouth"),
 # ---- interview (convergent branches; no lasting state)
 dlg("l5_interview", "Evan's private interview", {**SP, **DOC}, {
   "open": {"speaker": "narrator", "lines": ["*Evan sits across from the doctor. She reviews his information and smiles pleasantly.*"], "next": "q1"},
   "q1": {"speaker": "interview_doctor", "lines": ["Before we begin, I'd like to ask you a few questions about your history with ichor."], "next": "q1b"},
   "q1b": {"speaker": "evan", "lines": ["Sure."], "next": "q1c"},
   "q1c": {"speaker": "interview_doctor", "lines": ["How would you describe the impact ichor has had on your daily life?"], "choices": [
       {"text": "It helps me get through the day.", "next": "a1"},
       {"text": "I manage. I go to school. I have a life.", "next": "b1"},
       {"text": "It depends. Sometimes it helps me concentrate. Sometimes I just want to stop thinking.", "next": "c1"}]},
   "a1": {"speaker": "interview_doctor", "lines": ["And how do you feel on days when you don't take it?"], "next": "a2"},
   "a2": {"speaker": "evan", "lines": ["Not great."], "next": "conv"},
   "b1": {"speaker": "interview_doctor", "lines": ["I'm not suggesting otherwise. We're interested in your experience with the substance."], "next": "b2"},
   "b2": {"speaker": "evan", "lines": ["Right."], "next": "conv"},
   "c1": {"speaker": "interview_doctor", "lines": ["Would you describe that second effect as particularly desirable?"], "next": "c2"},
   "c2": {"speaker": "evan", "lines": ["Sometimes."], "next": "conv"},
   "conv": {"speaker": "interview_doctor", "lines": ["I see."], "next": "conv2"},
   "conv2": {"speaker": "narrator", "lines": ["*She makes a note.*", "*The doctor asks about frequency, amount, other substances and Evan's reasons for using ichor.*"],
             "effects": [{"npc_anim": {"id": "interview_doctor", "anim": "note"}}], "next": "q2"},
   "q2": {"speaker": "interview_doctor", "lines": ["Any other underlying psychological or medical illnesses?"], "next": "q2b",
          "effects": [{"npc_anim": {"id": "interview_doctor", "anim": "idle"}}]},
   "q2b": {"speaker": "narrator", "lines": ["*Evan hesitates.*"], "choices": [
       {"text": "I, uh...", "next": "d1"},
       {"text": "Is this going to affect whether I qualify?", "next": "e1"},
       {"text": "*Say nothing.*", "next": "f1"}]},
   "d1": {"speaker": "narrator", "lines": ["*He struggles to find the words.*"], "next": "wrist"},
   "e1": {"speaker": "interview_doctor", "lines": ["We need an accurate medical history to conduct the study."], "next": "e2"},
   "e2": {"speaker": "evan", "lines": ["Okay."], "next": "wrist"},
   "f1": {"speaker": "narrator", "lines": ["*Evan looks down at his wrist.*"], "next": "wrist"},
   "wrist": {"speaker": "narrator", "lines": ["*Evan extends his arm and lowers his wristband, revealing three old scars. The doctor makes a note without commenting.*"],
             "effects": [{"npc_anim": {"id": "interview_doctor", "anim": "note"}}], "next": "fam"},
   "fam": {"speaker": "narrator", "lines": ["*More questions follow: education, work history, family.*"], "next": "cas1",
           "effects": [{"npc_anim": {"id": "interview_doctor", "anim": "idle"}}]},
   "cas1": {"speaker": "interview_doctor", "lines": ["Your mother was Cassandra Brewer, correct?"], "next": "cas2"},
   "cas2": {"speaker": "evan", "lines": ["This is supposed to be anonymous."], "next": "cas3"},
   "cas3": {"speaker": "interview_doctor", "lines": ["Everything is confidential, I assure you. She was a medic, lost in the Fall, correct?"], "next": "cas4"},
   "cas4": {"speaker": "evan", "lines": ["Yeah, thanks for the reminder. I got a question. What are we doing for the study?"], "next": "w1"},
   "w1": {"speaker": "interview_doctor", "lines": ["We want to study the effects of the ichor on subjects in real-time, so we'll medically administer dosages for you.",
                                                   "And we'll be monitoring your physical and psychological responses. Please just sign this waiver."], "next": "w2"},
   "w2": {"speaker": "narrator", "lines": ["*She slides a clipboard across the table.*"], "choices": [
       {"text": "*Read the waiver.*", "next": "read"}, {"text": "*Sign the waiver.*", "next": "sign"}]},
   "read": {"speaker": "evan_thought", "lines": ["Anonymity's guaranteed. Alright."], "choices": [{"text": "*Sign the waiver.*", "next": "sign"}]},
   "sign": {"speaker": "narrator", "lines": ["*Evan signs and passes the clipboard back.*"], "next": "thanks"},
   "thanks": {"speaker": "interview_doctor", "lines": ["Excellent. Thank you."], "next": "out"},
   "out": {"speaker": "narrator", "lines": ["*The doctor leads him back to the lounge.*"], "next": "@end",
           "effects": [{"set_flag": "l5_waiver_signed"}, {"objective": "Wait for Alex."},
                       {"script": [{"wait": .3}, {"fade": {"to": 1, "duration": .6}}, {"wait": .7}, {"go": {"room": "research_lounge", "spawn": "from_interview"}}, {"fade": {"to": 0, "duration": .8}}]}]}},
   entry=[{"node": "open"}],
   notes="Choices change only Evan's manner of answering and converge (no flags, stats, Sanity or relationships). Spoken choices are shown once as Evan's line (target nodes never repeat them). Waiver inspection is optional; signing is the single required action.", src="interview"),
 # ---- lounge
 dlg("l5_lounge_doctor", "Lounge: waiting", {**SP, **DOC}, chain([
   N("The doctor escorts Evan into the lounge."),
   ("interview_doctor", ["Your friend should be finished shortly. Please make yourself comfortable."]), ("evan", ["Thanks."]), N("She leaves.")]),
   notes="Section 1. The doctor is not spawned in the lounge (remote lines while the scene fades in).", src="lounge"),
 one("l5_obs_painting", "lounge", "evan", "Huh. I kinda like this one.", "Lounge: painting"),
 one("l5_obs_terminal", "lounge", "evan", "Nothing about how long we're supposed to be here.", "Lounge: information terminal"),
 one("l5_obs_vending", "lounge", "evan", "Not really hungry.", "Lounge: vending machine"),
 dlg("l5_lounge_phone", "Lounge: Evan's phone", SP, {
   "ichor": {"speaker": "evan", "lines": ["I'll call her when we're done."], "next": "ichor2"},
   "ichor2": {"speaker": "evan_thought", "lines": ["Could use some ichor right now."], "next": "@end"},
   "plain": {"speaker": "evan", "lines": ["I'll call her when we're done."], "next": "@end"}},
   entry=[{"if": {"any": [{"has_item": "ichor_vial"}, {"has_item": "ichor_half_vial"}]}, "node": "ichor"}, {"node": "plain"}],
   notes="Section 1 phone line; the 'Could use some ichor' thought (section 3) only when Evan carries ichor (nothing is consumed or removed).", src="lounge"),
 dlg("l5_lounge_sit", "Lounge: sit and wait", SP, chain([N("Evan sits down to wait for Alex.")]),
     notes="Section 1 'Empty chair' action. No seated pose in the armchair: narrator fallback (visual debt).", src="lounge"),
 dlg("l5_lounge", "Lounge: Alex returns", SP, chain([
   N("Alex returns to the lounge carrying his board. He looks unusually reflective. Evan approaches."),
   ("evan", ["They ask you about your dad?"]),
   ("alex", ["Yeah."]),
   N("Alex looks down. Then he puts on a dopey grin."),
   ("alex", ["As if I know anything about the guy! Darcy barely remembers him, and she's got a memory like an Aether-core."]),
   N("Alex laughs, and Evan joins him.")]),
   notes="Section 2: mandatory, unbranched manuscript exchange. Board shown as carried only in narration (no carry frame: visual debt).", src="lounge"),
 dlg("l5_lounge_alex", "Lounge: quiet aftermath", SP, {
   "think": {"speaker": "evan_thought", "lines": ["Thinking about Mom's bad enough. Talking about her's worse.", "Everyone lost somebody in the Fall. Doesn't make it any easier."],
             "effects": [{"set_flag": "l5_lounge_reflection_seen"}], "next": "@end"},
   "quiet": {"speaker": "narrator", "lines": ["*Alex doesn't say anything. Neither does Evan.*"], "next": "@end"}},
   entry=[{"if": NF("l5_lounge_reflection_seen"), "node": "think"}, {"node": "quiet"}],
   notes="Section 3: optional one-time reflection on talking to Alex again; afterwards a stage direction only (no new Alex dialogue).", src="lounge"),
 dlg("l5_lounge_staff", "Lounge: preliminary tests", {**SP, "orderly": {"name": "Staff", "character": "orderly"}}, chain([
   N("An ordinary member of the medical staff approaches."),
   ("orderly", ["If you're both ready, we'll begin the preliminary tests."]), ("evan", ["Alright."]),
   ("alex", ["How long's this gonna take?"]),
   ("orderly", ["We have a few assessments to complete before this evening's group session."]), N("They follow the staff member.")]),
   notes="Section 4 transition; plays when Evan heads for the door after the reunion.", src="lounge"),
 # ---- testing wing stations
 dlg("l5_station_questionnaire", "Tests: questionnaire", {**SP, "lab_tech": {"name": "Staff", "character": "lab_tech"}}, chain([
   ("lab_tech", ["Please complete the questionnaire on the terminal."]), ("narrator", ["*Evan completes the assessment.*"], {"effects": [{"set_flag": "l5_questionnaire_done"}]})]),
   notes="Section 4 station.", src="lounge"),
 dlg("l5_station_vitals", "Tests: vitals", {**SP, "nurse": {"name": "Doctor", "character": "nurse"}}, {
   **chain([
     N("Evan sits on the examination table. The doctor finishes taking his blood pressure and reviews the readings."),
     ("nurse", ["Excellent. Do you exercise regularly?"]), ("evan", ["Yeah. Pretty much every day."]),
     ("nurse", ["It shows. You're in very good shape."]), ("alex", ["Dude practically lives at the gym."]),
     ("evan", ["You could come with me sometime."]), ("alex", ["Yeah, that ain't happening."]),
     N("Alex takes Evan's place. The doctor checks his pulse."),
     ("nurse", ["Your heart rate's a little elevated."]),
     ("alex", ["Probably my meds. They keep my raccoon brain from bouncing off the walls."]),
     N("The doctor consults his medical chart."),
     ("nurse", ["Ah, yes. Attention Disorder."]), ("alex", ["Yep..."]),
     N("Evan suppresses a smile. Alex looks toward the opposite wall."),
     ("nurse", ["Alright. Everything else looks fine."]),
     ("narrator", ["*She enters the readings into her terminal.*"], {"effects": [{"set_flag": "l5_vitals_done"}, {"objective": "Proceed to blood sampling."}]})]),
   "done": {"speaker": "nurse", "lines": ["Alright. Everything else looks fine."], "next": "@end"}},
   entry=[{"if": F("l5_vitals_done"), "node": "done"}, {"node": "n0"}],
   notes="Expanded vitals beat (author-directed addition): linear; no measured values, drug or dose. Exam-table and pulse-check poses narrated (visual debt). Speaker label 'Doctor' on the reusable nurse actor.", src="lounge"),
 dlg("l5_station_samples", "Tests: blood sample", {**SP, "orderly": {"name": "Staff", "character": "orderly"}}, {
   "n0": {"speaker": "orderly", "lines": ["We'll need a blood sample."], "next": "n1"},
   "n1": {"speaker": "narrator", "lines": ["*The technician collects a sample.*"], "effects": [{"set_flag": "l5_samples_done"}], "next": "@end"},
   "done": {"speaker": "orderly", "lines": ["That's everything from you."], "next": "@end"}},
   entry=[{"if": F("l5_samples_done"), "node": "done"}, {"node": "n0"}],
   notes="Section 4 station, non-graphic. The 'done' line is a minimal repeat-visit adaptation.", src="lounge"),
 dlg("l5_station_aetheric", "Tests: Aetheric analysis", {**SP, "lab_tech": {"name": "Staff", "character": "lab_tech"}}, {
   "n0": {"speaker": "lab_tech", "lines": ["Stand still for a moment, please."], "next": "n1"},
   "n1": {"speaker": "narrator", "lines": ["*The analyzer runs a standard scan.*"], "effects": [{"set_flag": "l5_aetheric_done"}], "next": "@end"},
   "done": {"speaker": "lab_tech", "lines": ["You're all set."], "next": "@end"}},
   entry=[{"if": F("l5_aetheric_done"), "node": "done"}, {"node": "n0"}],
   notes="Section 4 station. The analyzer switches to its crimson (ichor-handling) state; no extraordinary result shown. 'done' line is a minimal repeat-visit adaptation.", src="lounge"),
 dlg("l5_tests_alex", "Tests: Alex", SP, {
   "money": {"speaker": "alex", "lines": ["Man, I better get the whole five thousand for this."], "next": "@end"},
   "wait": {"speaker": "narrator", "lines": ["*Alex waits his turn.*"], "next": "@end"}},
   entry=[{"if": ALLTESTS, "node": "money"}, {"node": "wait"}],
   notes="Optional Alex bark after the final station (section 4); before that a stage direction only.", src="lounge"),
 dlg("l5_tests_summons", "Tests: group session summons", {**SP, "orderly": {"name": "Staff", "character": "orderly"}}, chain([
   N("Time passes. Outside, it's full dark now. The staff summons both boys to the group testing room."),
   ("orderly", ["We're ready for the group session. This way, please."])]),
   notes="Section 5. Night continuity: hours pass in narration, no daytime reset.", src="lounge"),
 # ---- group session
 dlg("l5_group_enter", "Group room: arrival", SP, chain([
   N("Staff ushers the boys into a room with eleven other volunteers."),
   ("alex", ["Finally."]), ("evan", ["You've got somewhere else to be?"]), ("alex", ["Nah. Just getting bored."])]),
   notes="Section 1.", src="group_session"),
 *[dlg(d, f"Group room: {lab.lower()}", {**SP, pid: {"name": lab, "character": pid}}, {"n0": {"speaker": pid, "lines": [line], "next": "@end"}},
       notes="Optional player-initiated line (section 1); ends immediately.", src="group_session")
   for pid, lab, d, line in [("participant_06", "Young woman", "l5_group_woman", "Been here for hours. They could at least give us something to eat."),
                             ("participant_01", "Young man", "l5_group_nervous", "You guys ever done one of these studies before?"),
                             ("participant_05", "Student", "l5_group_student", "Five thousand marks. That's practically my entire semester taken care of."),
                             ("participant_10", "Elderly man", "l5_group_elderly_man", "Very thorough, aren't they? I don't think my own doctor's ever asked me that many questions."),
                             ("participant_11", "Elderly woman", "l5_group_elderly_woman", "They've all been very pleasant so far.")]],   # 05 / 11: library only
 dlg("l5_group_scarred_man", "Group room: the scarred man", SP, {
   "n0": {"speaker": "evan_thought", "lines": ["That guy doesn't look much like a doctor."], "next": "n1"},
   "n1": {"speaker": "narrator", "lines": ["*For an instant, Evan thinks he sees a faint red glow in the man's eyes.*"], "next": "n2",
          "effects": [{"intrusion": {"kind": "eye_glow", "npc": "xeras", "alpha": .45, "life_s": 1.6, "attack_s": .3, "release_s": .8}}]},
   "n2": {"speaker": "evan_thought", "lines": ["Must be the lighting."], "next": "@end"}},
   notes="Section 2: optional inspection; subtle actor-local crimson glow only. No name shown.", src="group_session"),
 dlg("l5_group_admin", "Group room: administration", {**SP, "attending_doctor": {"name": "Doctor", "character": "attending_doctor"},
                                                      "participant_06": {"name": "Young woman", "character": "participant_06"}}, chain([
   N("The attending physician addresses the room."),
   ("attending_doctor", ["This evening we'll be conducting our first series of physiological tests. You'll shortly be receiving your promised dosage of ichor."]),
   ("participant_06", ["Hey, enough waiting around. Let's get that free shit."]),
   ("narrator", ["*Alex snickers.*"], {"effects": [npc_anim("alex", "snicker")]}),
   ("attending_doctor", ["Now, your dosage has been based on your biological metrics, psychological profile, and past history of use, so do not exchange samples.", "And take the entire dose."],
    {"effects": [npc_anim("alex", "seat")]}),
   N("An attendant opens a metal case of labelled, ruby-rust vials and distributes the samples.")]),
   notes="Section 3, linear. No inventory item, payment or refusal branch.", src="group_session"),
 dlg("l5_group_onset_a", "Group room: onset 1", SP, chain([N("Evan and Alex take their samples. For a moment, everything seems pleasantly hazy."), ("evan_thought", ["Huh. That's nice."])]),
     notes="Section 4.", src="group_session"),
 dlg("l5_group_onset_b", "Group room: onset 2", SP, chain([N("The room begins to look strangely insubstantial."), ("evan_thought", ["Something's... different."])]),
     notes="Section 4.", src="group_session"),
 dlg("l5_group_onset_c", "Group room: onset 3", SP, chain([N("Voices become indistinct. Evan tries to steady himself. He reaches for the chair, misses, and falls.")]),
     notes="Section 4 (the reach/miss is staged by the weak -> fall poses that follow).", src="group_session"),
 dlg("l5_group_collapse", "Group room: collapse", SP, chain([N("Evan lies on the floor. Alex has fallen nearby, motionless. Other volunteers have also collapsed, some twitching.")]),
     notes="Section 5.", src="group_session"),
 dlg("l5_group_approach_a", "Group room: approach", SP, chain([N("The white-haired doctor bends over a trembling woman. She goes still. He turns toward Evan and approaches."),
                                                              ("evan_thought", ["Alex..."])]), notes="Section 5.", src="group_session"),
 dlg("l5_group_approach_b", "Group room: crimson", SP, chain([N("The doctor's irises glow crimson. Something seems to reach into Evan's mind.")]),
     notes="Section 5. Eye glow is the actor-local intrusion.", src="group_session"),
 dlg("l5_sleep", "Sleep", {**SP, "sadem": {"name": "White-haired doctor", "character": "sadem"}}, chain([("sadem", ["Sleep."], {"expression": "mental_intrusion"})]),
   notes="The last line; fade to black follows. Speaker label hides the identity.", src="group_session")]

FLAGS = [("l5_train_call_done", "Air-train: opening conversation and Emera's call complete (spec label l5_train_call_complete)"),
 ("l5_train_phone_reflection_seen", "Air-train: optional one-time phone reflection seen"),
 ("l5_train_arrived", "Air-train: arrival announcement played, scenery stopped, doors unlocked"),
 ("l5_plaza_reassurance_seen", "Plaza: optional 'sting' conversation with Alex seen"),
 ("l5_plaza_entrance_done", "Plaza: mandatory 'medical smell' exchange at the annex (spec label l5_annex_arrival_complete)"),
 ("l5_checked_in", "Reception check-in complete; Alex taken to his own interview (spec label l5_reception_complete)"),
 ("l5_waiver_signed", "Interview complete, waiver signed (spec labels l5_interview_complete / l5_waiver_signed)"),
 ("l5_lounge_waiting", "Lounge: the doctor has left Evan to wait"),
 ("l5_alex_returned", "Lounge: Alex is back (actor shown again)"),
 ("l5_reunited", "Lounge: mandatory father exchange played (spec label l5_lounge_reunited)"),
 ("l5_lounge_reflection_seen", "Lounge: optional reflection seen"),
 ("l5_tests_called", "Lounge: staff called the boys to the preliminary tests"),
 ("l5_questionnaire_done", "Tests: questionnaire station"), ("l5_vitals_done", "Tests: vitals station"), ("l5_samples_done", "Tests: blood sample station"),
 ("l5_aetheric_done", "Tests: Aetheric analysis (analyzer in its crimson active state)"),
 ("l5_tests_done", "Tests complete; summoned to the group session (spec label l5_preliminary_tests_complete)"),
 ("l5_group_entered", "Group room: arrival exchange played (safe pre-session checkpoint)"),
 ("l5_group_session_started", "Group room: Evan took his seat; the scripted session began"),
 ("l5_group_seated", "Group room: Evan seated (presentation)"), ("l5_evan_stood", "Group room: Evan tried to stand (his empty chair is shown)"),
 ("l5_alex_down", "Group room: Alex has fallen (his empty chair is shown)"), ("l5_sadem_at_evan", "Group room: the white-haired doctor has moved to Evan"),
 ("l5_study_done", "The study scene ended at 'Sleep' (spec label l5_study_complete)")]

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
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    G = Guard(__file__)
    G.prune((LVL / 'dialogue').glob('l5_*.dialogue.json'))   # generated: stale files never linger (unless edited by hand)
    G.write(LVL / 'level5_the_study.level.json', level, indent=1)
    for d in D:
        G.write(LVL / 'dialogue' / f"{d['id']}.dialogue.json", d, indent=1)
    for id_, (name, role, bio) in NPCS.items():
        rec = {"id": id_, "name": name, "speaker_id": id_, "role": role, "first_level": "level5_the_study",
               "sprites": {"atlas": "level5_cast_atlas", "cell": 160, "anims": f"art/atlases/prototype/atlas_meta.json -> level5_cast.chars.{id_}"},
               "default_dialogue": None, "default_bark": None}
        if bio:
            rec["bio"] = bio
        G.write(ROOT / 'content/npcs' / f'{id_}.npc.json', rec, indent=2, ensure_ascii=True)
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text())
    fl['flags'] = [f for f in fl['flags'] if not f['id'].startswith('l5_')] + [{"id": i, "set_in": "level5_the_study", "meaning": m} for i, m in FLAGS]
    G.write(fp, fl, indent=2, owns=lambda k: k.startswith('flag:l5_'))
    G.finish()
    print(f"level5_the_study: {len(level['rooms'])} rooms, {len(D)} dialogues, {len(NPCS)} NPC records, {len(FLAGS)} flags")


if __name__ == '__main__':
    main()
