# Level 4 (Sneaking Out) rooms beyond Alex's bedroom, in engine px (Alex = 66) -> the level JSON.
# Usage: python tools/layout_level4.py content/levels/level4_sneaking_out/level4_sneaking_out.level.json
# Merges: replaces only the rooms it owns (upstairs_hallway, darcy_bedroom, fire_escape, alley_residential, alley_service, opening_street) and the level
# header (summary, goal, player, end). Alex's bedroom is owned by tools/layout_alex_bedroom.py and is never touched here.
# The level JSON stays the master the build reads; this script is the convenient way to re-tune geometry.
# Colliders are authored separately from art (JSON px; independent of sprites and camera zoom).
import json
import os, sys

K = 220 / 150
J = lambda e: round(e / K, 2)            # engine px -> JSON px (x, sizes, heights)
FY = lambda z: round(190 + z / K, 2)      # floor depth z (engine) -> JSON y
WY = lambda up: round(190 - up / K, 2)    # height above the floor line on the back wall -> JSON y
A4 = "level4_kit_atlas"
AI = "interior_kit_atlas"


def bg(sprite, x, up=0, atlas=A4, **k): return {"sprite": sprite, "atlas": atlas, "pos": {"x": J(x), "y": WY(up)}, **k}
def wall(id_, sprite, cx, up, atlas=A4, **k): return {"id": id_, "sprite": sprite, "atlas": atlas, "layer": "wall", "pos": {"x": J(cx), "y": WY(up)}, "solid": False, **k}
def deco(id_, sprite, cx, zfront, atlas=A4, **k):  # art only: never collision
    return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": J(cx), "y": FY(zfront)}, "solid": False, **k}
def furn(id_, sprite, cx, zfront, fp, height, atlas=A4, **k):
    return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": J(cx), "y": FY(zfront)}, "solid": True,
            "footprint": {"x": J(fp[0]), "y": FY(fp[1]), "w": J(fp[2] - fp[0]), "h": J(fp[3] - fp[1])}, "height": J(height), **k}
def col(id_, x0, z0, x1, z1, h, **k): return {"id": id_, "x": J(x0), "y": FY(z0), "w": J(x1 - x0), "d": J(z1 - z0), "h": J(h), **k}
def area(x0, z0, x1, z1): return {"x": J(x0), "y": FY(z0), "w": J(x1 - x0), "h": J(z1 - z0)}
def bark(t, who="alex"): return {"bark": {"speaker": who, "text": t}}
def look(id_, box, text, **k): return {"id": id_, "on": "interact", "once": False, "area": area(*box), "effects": [bark(text)], **k}
def at(x, z): return {"x": J(x), "y": FY(z)}
def cam(mode, zoom, W, wall, D, extra=0, **k):
    return {"mode": mode, "zoom": zoom, "bounds": {"x": 0, "y": WY(wall), "w": J(W), "h": round(FY(D) - WY(wall) + 2 / K, 2)}, "outside_fill": "#07060c", **k}
def light(id_, x, z, h, r, color, i, **k): return {"id": id_, "at": {"x": J(x), "y": FY(z), "h": J(h)}, "radius": J(r), "color": color, "intensity": i, "falloff": "smooth", **k}
F = lambda f: {"flag": f}
NF = lambda f: {"not_flag": f}
ALL = lambda *c: {"all": list(c)}

# ---------------------------------------------------------------- upstairs hallway
W, WALL, D = 320, 100, 46
hall = {"id": "upstairs_hallway", "name": "Upstairs hallway", "style": {"d": "kit", "grid": [1, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "dfloor_wood_a"},
 "camera": cam("fixed", 3, W, WALL, D, notes="Engine px: 320 wide (the whole 3x view), wall 100, floor depth 46. Same zoom as the bedrooms."),
 "lighting": {"ambient": "#6a5e58", "sources": [
     {**light("sconce_a", 0, 0, 0, 70, "#ffd08c", .75, glow=.25), "prop": "sconce_a", "at": {"x": 0, "y": 0, "h": J(8)}},
     {**light("sconce_b", 0, 0, 0, 70, "#ffd08c", .75, glow=.25), "prop": "sconce_b", "at": {"x": 0, "y": 0, "h": J(8)}},
     light("bar_glow", 262, 4, 30, 64, "#ffae5c", .55, notes="Warm spill from the family bar downstairs (no source fixture).")],
   "notes": "Moderate warm ambient; two Deco sconces; bar glow from the stairwell. Night (no windows)."},
 "spawns": {"from_alex": at(36, 22), "from_darcy": at(172, 22)},
 "background": [
   bg("hwall_wainscot", 0, repeat_x=True),
   {"sprite": "dfloor_wood_a", "atlas": A4, "floor": True},
   bg("runner_hall_floor", 60, -(D - 6) * 1.0, notes="Burgundy runner on the floor (floor decal; walking path stays clear)."),
   bg("photo_city_tower", 80, 54), bg("photo_coast_town", 133, 56)],
 "props": [
   wall("alex_door", "bedroom_door_closed", 36, 0, atlas=AI, notes="Alex's door: same art as inside his room."),
   wall("sconce_a", "sconce_deco_off", 70, 56),
   wall("father_photo", "conant_father_photo", 108, 50, notes="Approved story portrait (conant_father_photo). Optional inspection."),
   wall("sconce_b", "sconce_deco_off", 146, 56),
   wall("darcy_door", "ddoor_closed", 172, 0),
   wall("stairwell", "stairwell_portal_down", 262, 0, notes="Visual only: stairs down to the family bar. Not a route this pass."),
   furn("console", "console_table_dressed", 108, 9, (86, 0, 130, 9), 20),
   deco("plant", "plant_monstera", 210, 8)],
 "exits": [
   {"id": "to_alex_room", "kind": "door", "area": area(14, 0, 58, 16), "to_room": "alex_bedroom", "to_spawn": "from_hall"},
   {"id": "to_darcy_room", "kind": "door", "area": area(152, 0, 192, 16), "to_room": "darcy_bedroom", "to_spawn": "from_hall"}],
 "triggers": [
   {"id": "father_photo", "on": "interact", "once": False, "area": area(88, 0, 128, 22), "effects": [{"start_dialogue": "l4_father_photo"}]},
   look("stairwell_bark", (226, 0, 300, 20), "Nope. Not happening.", notes="Optional bark (adaptation). The bar stays downstairs: no Crystal encounter.")],
 "notes": "Compact shared family space (handoff LEVEL4_DESIGN). Clear path between doors; no stealth. Stairwell is a non-progression bark."}

# ---------------------------------------------------------------- Darcy's bedroom
W, WALL, D = 192, 100, 72
darcy = {"id": "darcy_bedroom", "name": "Darcy's room", "style": {"d": "kit", "grid": [2, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "dfloor_wood_b"},
 "camera": cam("fixed", 3, W, WALL, D, notes="Engine px: 192 wide (same apartment shell as Alex's room), wall 100, floor depth 72."),
 "lighting": {"ambient": "#b8a690", "sources": [
     {**light("ceiling", 0, 0, 0, 125, "#fff0d6", .55, glow=.15), "prop": "ceiling_light", "at": {"x": 0, "y": 0, "h": J(3)}},
     light("window_cool", 34, 2, 40, 30, "#8090d0", .3, notes="Faint cool night contribution at the window.")],
   "notes": "Bright from indoor lights (not daylight). Night outside. No baked lighting on the shell."},
 "spawns": {"from_hall": at(166, 28)},
 "background": [
   bg("dwall_deco", 0), bg("dwall_plain", 116, repeat_x=True),
   {"exterior": "night", "sprite": "haven_night_skyline", "sprite_x": J(-150), "sprite_drop": J(22), "pos": {"x": J(14), "y": WY(36)}, "size": {"w": J(40), "h": J(46)},
    "notes": "Night view behind the window glass (skyline is a separate layer)."},
   {"sprite": "dfloor_wood_b", "atlas": A4, "floor": True},
   bg("rug_ornate_floor", 70, -(52), notes="Rug in the central standing space."),
   bg("wall_art_haven", 83, 50), bg("wall_art_blossom", 128, 52), bg("doutlet", 60, 5), bg("dswitch", 140, 40)],
 "props": [
   wall("darcy_window", "dwindow_night", 34, 34),
   wall("ceiling_light", "ceiling_light_deco", 96, 79, notes="Light comes from the lighting pass (no baked emission)."),
   wall("darcy_room_door", "ddoor_open", 166, 0, notes="Open: Alex speaks from the threshold."),
   furn("darcy_bed", "bed_floral", 42, 32, (2, 2, 82, 30), 20, notes="Neatly made floral bed (primary)."),
   furn("darcy_nightstand", "nightstand_candle", 93, 8, (84, 0, 103, 8), 22),
   furn("darcy_bookshelf", "bookshelf_standard", 120, 8, (104, 0, 137, 8), 60, notes="A few uneven stacks: tidy room, slightly messy books."),
   furn("darcy_mirror", "mirror_standalone", 132, 40, (124, 34, 140, 40), 58, notes="Neutral mirror art, no reflection character."),
   furn("darcy_chair", "chair_throw", 18, 70, (8, 64, 30, 70), 18),
   deco("darcy_plant", "plant_trailing", 182, 30)],
 "npcs": [{"id": "darcy_room", "character": "darcy", "name": "Darcy", "pos": at(112, 44), "facing": "right", "anim": "dresses", "dialogue": "l4_darcy_doorway",
           "anim_states": [{"if": F("l4_darcy_cover_discussed"), "anim": "dresses"}],
           "if": F("l4_darcy_interrupt_complete"), "notes": "Before the mirror comparing two dresses."}],
 "exits": [{"id": "to_hall", "kind": "door", "area": area(146, 0, 188, 14), "to_room": "upstairs_hallway", "to_spawn": "from_darcy"}],
 "triggers": [
   {"id": "talk_darcy", "on": "interact", "once": False, "area": area(120, 22, 192, 46), "effects": [{"start_dialogue": "l4_darcy_doorway"}],
    "notes": "Alex talks from the threshold; no need to walk deep into the room."},
   look("look_bookshelf", (104, 8, 126, 20), "She actually reads these. Weird."),
   look("look_bed", (4, 30, 70, 44), "Made. Of course it's made.")],
 "notes": "Darcy's room (handoff LEVEL4_DESIGN): one bed, one storage piece, one mirror; central floor clear."}

# ---------------------------------------------------------------- fire escape (exterior)
W, WALL, D = 320, 205, 60
PH = 80                                   # platform height (engine px)
fe = {"id": "fire_escape", "name": "Fire escape", "style": {"d": "kit", "grid": [0, 1]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "tile": "alley_ground_a"},
 "camera": cam("fixed", 2, W, WALL, D, notes="Engine px: 320 wide, facade to 205, ground depth 60. 2x shows platform, ladder and dumpster together."),
 "disabled": ["attack", "powers", "board", "dash"],
 "lighting": {"ambient": "#4a4a78", "sources": [
     {**light("wall_lamp", 0, 0, 0, 95, "#ffbd7a", .9, glow=.35), "prop": "wall_lamp", "at": {"x": 0, "y": 0, "h": J(10)}},
     light("alex_window", 70, 2, PH + 22, 42, "#ffb36b", .55, notes="Desk lamp spill from Alex's window.")],
   "notes": "Night: cool ambient, one wall lamp over the landing, warm spill from Alex's window."},
 "spawns": {"window": at(70, 12), "ground": at(40, 40)},
 "background": [
   {"exterior": "night", "sprite": "haven_night_skyline", "sprite_x": 0, "sprite_drop": J(40), "pos": {"x": 0, "y": WY(176)}, "size": {"w": J(W), "h": J(WALL - 176)}, "notes": "Sky + skyline layer above the roofline (separate layer)."},
   bg("ext_brick_tile", 0, 0, repeat_x=True, rows=4),
   {"sprite": "alley_ground_a", "atlas": A4, "floor": True},
   bg("ext_window_lit", 41, PH + 4, notes="Alex's window (lamp on)."), bg("ext_window_dark", 200, PH + 4), bg("ext_window_dark", 120, 8),
   bg("ext_pilaster", 166, 0, rows=1), bg("ext_ac_unit", 240, 48), bg("ext_pipes", 290, 0), bg("ext_pipes", 290, 32), bg("ext_utility_box", 8, 30)],
 "props": [
   wall("brace_a", "fe_brace", 70, PH - 34), wall("brace_b", "fe_brace", 150, PH - 34),
   wall("rail_back", "fe_rail_straight", 100, PH, notes="Back rail: behind the actor."),
   wall("ladder", "fe_ladder", 178, PH - 47, notes="Ladder from the landing toward the dumpster."),
   wall("wall_lamp", "ext_wall_lamp", 120, 116),
   deco("platform_a", "fe_platform_m", 76, 24, elev=J(PH - 16)), deco("platform_b", "fe_platform_m", 146, 24, elev=J(PH - 16)),
   deco("rail_front_a", "fe_rail_straight", 59, 25, elev=J(PH + 5), notes="Front rail: drawn in front of the actor."),
   deco("rail_front_b", "fe_rail_straight", 97, 25, elev=J(PH + 5)), deco("rail_front_c", "fe_rail_straight", 135, 25, elev=J(PH + 5)),
   {"id": "story_dumpster", "sprite": "dumpster_closed", "atlas": A4, "pos": at(178, 32), "solid": True,
    "footprint": {"x": J(148), "y": FY(8), "w": J(60), "h": J(24)}, "height": J(40),
    "states": [{"if": F("l4_dumpster_collapsed"), "sprite": "dumpster_lid_folded"}],
    "notes": "Story dumpster: lid folds once (l4_dumpster_collapsed). Same canvas and base in both states."},
   deco("bags", "trash_bags_pair", 228, 30), deco("boxes", "boxes_stacked", 120, 26),
   deco("wrapper", "greasy_wrapper", 198, 44, **{"if": F("l4_dumpster_sequence_complete"), "notes": "Kicked off Alex's heel."}),
   deco("trash_can", "trash_can_lidded", 262, 20)],
 "colliders": [
   col("landing", 40, 0, 184, 24, PH, notes="Platform deck, 80 above the ground."),
   col("rail_front", 38, 22, 172, 25, 300, notes="Front rail: keeps Alex on the landing (ladder gap at x 172-184)."),
   col("rail_left", 36, 0, 40, 25, 300), col("rail_right", 184, 0, 188, 25, 300, notes="Ladder end: the way down is the ladder beat, never a free drop.")],
 "exits": [{"id": "to_alley", "area": area(304, 0, 320, D), "to_room": "alley_residential", "to_spawn": "from_escape",
            "locked_if": NF("l4_dumpster_sequence_complete")}],
 "triggers": [
   {"id": "climb_down", "on": "interact", "once": False, "area": area(158, 0, 186, 22), "if": ALL(F("l4_bedroom_escaped"), NF("l4_dumpster_sequence_complete")),
    "effects": [{"script": [
      {"walk_to": {"x": J(178), "y": FY(12)}}, {"face": "left"},
      {"move_to": {"x": J(178), "y": FY(12), "h": J(46), "t": 1.3, "pose": "ladder"}},
      {"bark": {"speaker": "alex", "text": "Okay. Easy. Just drop."}},
      {"move_to": {"x": J(178), "y": FY(16), "h": J(40), "t": .25, "ease": "fall", "pose": "dump_drop"}},
      {"pose": "dump_lid"}, {"wait": .2},
      {"set_flag": "l4_dumpster_collapsed"},
      {"hide_below": {"prop": "story_dumpster", "h": J(48)}},
      {"move_to": {"x": J(178), "y": FY(16), "h": 0, "t": .22, "ease": "fall", "pose": "dump_fall"}},
      {"bark": {"speaker": "alex", "text": "Fuck!"}},
      {"hide_below": None},
      {"pose": "dump_hands"}, {"wait": .8}, {"pose": "dump_peek"}, {"wait": .6},
      {"move_to": {"x": J(184), "y": FY(30), "h": J(30), "t": .7, "ease": "out", "pose": "dump_crawl"}},
      {"move_to": {"x": J(194), "y": FY(40), "h": 0, "t": .35, "ease": "fall", "pose": "dump_step"}},
      {"wait": .4}, {"face": "right"},
      {"bark": {"speaker": "alex", "text": "Of course. Trash goes in the trash can."}},
      {"pose": "dump_brush"}, {"set_flag": "l4_dumpster_sequence_complete"},
      {"bark": {"speaker": "alex", "text": "Good luck covering that up with bodyspray. Man..."}},
      {"checkpoint": True}, {"objective": "Head down the alley."}]}],
    "notes": "hide_below h 48: the visible rim line of the folded lid seen from Alex's depth (20 px behind the front face); it clips the fall into the dumpster. The hands-on-rim and peek poses are drawn only above the lid (no clip). Ladder + drop are a scripted descent (no general ladder physics). Impact happens once; no damage, no item. Poses: approved back-view ladder descent and the eight-pose dumpster mishap (alex_scenes atlas, tools/build_alex_illustrated.py)."},
   look("look_dumpster_after", (146, 30, 210, 46), "Yeah. That's staying like that.", **{"if": F("l4_dumpster_sequence_complete")})],
 "notes": "Short descent: window -> landing -> ladder -> scripted drop onto the story dumpster. Structure colliders are separate from the platform/rail art."}

# ---------------------------------------------------------------- night ride: three alley segments
# Geometry from design/levels/level4_sneaking_out.md ("Nighttime ride - provisional geometry"): x anchors are logical
# (JSON) px, lanes are fractions of the walkable depth (rear .2, middle .5, front .8). Colliders are authored here,
# separate from their art (prop <id>_art), and never depend on camera zoom. Heights/footprints: engine px, tuned by
# playtest (tests/regression/level4_scene.js measures the ollie and checks routes).
D = 96                                    # floor depth (engine px); walkable z = 10..90
LZ = lambda f: 10 + f * 80                # lane fraction -> engine z
X = lambda jxp: jxp * K                   # logical (JSON) x -> engine x
SKATE = {"push_accel": J(600), "push_period": .5, "push_kick": .55, "max_speed": J(330), "coast_drag": J(34), "drag_k": .1,
         "brake": J(640), "turn_speed": J(25), "steer_min": J(70), "steer_ratio": .35, "steer_max": J(150), "steer_resp": 10,
         "air_steer": .35, "air_drag": .05, "ollie_v": J(360), "bump_speed": J(90), "wipe_speed": J(250), "stumble_s": .3, "wipe_s": .7,
         "bail_barks": ["Whoa-", "Ow. Okay.", "Eyes up, Alex."],
         "notes": "Playtest values (JSON px/s, x1.4667 = engine). Measured and tuned in tests/regression/level4_scene.js; see design/rules/skateboard-movement.md. Not locked."}
SKDIS = ["attack", "powers", "dash"]


def segment(id_, name, grid, wjson, obstacles, background, lamps, exits, triggers, spawns, extra_lights=(), notes=""):
    W = X(wjson)
    props, cols = [], []
    for oid, xj, lane, (w, d, h), spr, *opt in obstacles:
        cx, cz = X(xj), LZ(lane)
        o = opt[0] if opt else {}
        cols.append(col(oid, cx - w / 2, cz - d / 2, cx + w / 2, cz + d / 2, h, art=oid + "_art", **o))
        props.append(deco(oid + "_art", spr, cx, cz + d / 2))
    return {"id": id_, "name": name, "style": {"d": "kit", "grid": grid}, "size": {"w": J(W), "h": 360},
            "floor": {"top": 190, "bottom": FY(D), "tile": "alley_ground_a"},
            "camera": cam("follow", 2, W, 150, D, notes="Follow 2x: same outdoor scale in every segment (480 world px visible)."),
            "disabled": SKDIS, "skate": SKATE,
            "lighting": {"ambient": "#3c3e66", "sources": [{**light("%s_lamp_%d" % (id_, k), 0, 0, 0, 120, "#ffb878", .85, glow=.3), "prop": "%s_lamp_%d" % (id_, k), "at": {"x": 0, "y": 0, "h": J(10)}} for k in range(len(lamps))] + list(extra_lights)},
            "spawns": spawns,
            "background": [{"exterior": "night", "sprite": "haven_night_skyline", "sprite_x": 0, "sprite_drop": J(-6), "pos": {"x": 0, "y": WY(0)}, "size": {"w": J(W), "h": J(150)},
                            "notes": "Sky + skyline layer (separate from the facades)."}] + background + [{"sprite": "alley_ground_a", "atlas": A4, "floor": True}],
            "props": [wall("%s_lamp_%d" % (id_, k), "ext_wall_lamp", x, up) for k, (x, up) in enumerate(lamps)] + props,
            "colliders": cols, "exits": exits, "triggers": triggers, "notes": notes}


def edge(id_, side, W, to, spawn, **k):
    a = area(0, 0, 20, D) if side < 0 else area(W - 20, 0, W, D)
    return {"id": id_, "area": a, "to_room": to, "to_spawn": spawn, "keep_motion": True, **k}


Wr, Ws, Wt = X(960), X(1280), X(960)
res = segment("alley_residential", "Residential alley", [1, 1], 960, [
    ("res_bag", 280, .5, (18, 14, 10), "trash_bag"),
    ("res_pallet", 480, .2, (26, 20, 9), "pallet_flat"),
    ("res_box", 660, .5, (18, 16, 12), "box_open"),
    ("res_dumpster", 820, .2, (58, 26, 40), "dumpster_green", {"tall": True})],
  [bg("alley_wall_brick_a", 0, 0, repeat_x=True, rows=4), bg("alley_brick_tile_graffiti", 520, 0),
   bg("alley_window_lit", 60, 70), bg("alley_window_dark", 160, 70), bg("alley_window_lit", 420, 72), bg("alley_window_dark", 700, 70),
   bg("alley_window_lit", 980, 74), bg("alley_wall_pipes", 300, 0), bg("alley_wall_pipes", 1180, 0), bg("ac_unit_large", 860, 70), bg("alley_fe_ladder", 1250, 50)],
  [(180, 120), (620, 120), (1100, 120)],
  [{"id": "to_escape", "area": area(0, 0, 8, D), "to_room": "fire_escape", "to_spawn": "ground"},
   edge("to_service", 1, Wr, "alley_service", "from_residential")],
  [{"id": "alley_intro", "on": "enter", "once": True, "area": area(0, 0, 120, D), "if": NF("l4_skate_started"), "effects": [{"script": [
      {"wait": .3}, {"bark": {"speaker": "alex", "text": "Darcy missed me. Was in the bathroom. Didn't know Mom needed help."}},
      {"objective": "B: board down. Hold \u2192 push, \u2190 brake, \u2191\u2193 steer, Space ollie. (E: phone)"}]}]},
   {"id": "phone_off", "on": "interact", "once": True, "area": area(20, 10, 140, 90), "if": NF("l4_phone_off"),
    "effects": [{"set_flag": "l4_phone_off"}, bark("Battery died. Tragic.")], "notes": "Optional; narrative only."},
   {"id": "mount_board", "on": "enter", "once": True, "area": area(X(190), 0, X(200), D), "if": NF("l4_skate_started"), "effects": [{"script": [
      {"board": "on"}, {"set_flag": "l4_skate_started"}, {"bark": {"speaker": "alex", "text": "Me, my board, Evan..."}}]}],
    "notes": "End of the launch zone (x 0-200): mounts the board if the player hasn't pressed B yet."}],
  {"from_escape": at(30, 50), "from_service": at(Wr - 30, 50)},
  notes="Segment A (learn): one obstacle per beat, each with a bypass lane; the dumpster is steer-around only.")
ser = segment("alley_service", "Service alley", [2, 1], 1280, [
    ("ser_crate", 240, .5, (22, 18, 16), "crate_wood"),
    ("ser_can", 430, .8, (30, 14, 12), "trash_can_tipped"),
    ("ser_dumpster", 610, .2, (58, 26, 44), "dumpster_blue", {"tall": True}),
    ("ser_cluster", 800, .5, (34, 20, 12), "boxes_pile"),
    ("ser_barrier", 1000, .8, (30, 14, 20), "barrier_concrete_striped")],
  [bg("alley_wall_stone_a", 0, 0, repeat_x=True, rows=4), bg("alley_wall_grate", 140, 40), bg("alley_wall_louvre", 380, 44), bg("electrical_box_warning", 520, 40),
   bg("alley_wall_pipes", 700, 0), bg("vent_box", 900, 70), bg("alley_window_lit", 1100, 74), bg("sign_neon_bar", 1300, 60), bg("alley_wall_vent", 1500, 0),
   bg("pipe_vertical_a", 1640, 0), bg("pipe_vertical_b", 1660, 0)],
  [(240, 120), (760, 120), (1300, 120), (1760, 120)],
  [edge("to_residential", -1, Ws, "alley_residential", "from_service"), edge("to_street", 1, Ws, "opening_street", "from_service")],
  [{"id": "ride_bark", "on": "enter", "once": True, "area": area(0, 0, 60, D), "effects": [bark("And money and drugs."), bark("Heh.")]}],
  {"from_residential": at(30, 50), "from_street": at(Ws - 30, 50)},
  extra_lights=[light("magitek_cyan", 520, 4, 44, 60, "#5fe0ff", .5, notes="Cyan magitek accent at the junction box.")],
  notes="Segment B (flow): run-up, then alternating lanes; the cluster at 800 is jumpable (measured) or bypassed front/rear.")
st = segment("opening_street", "Street corner", [3, 1], 960, [
    ("st_bin", 240, .2, (18, 16, 20), "recycle_bin"),
    ("st_curb", 400, .5, (40, 8, 6), "ledge_concrete")],
  [bg("alley_wall_brick_a", 0, 0, repeat_x=True, to_x=J(440), rows=3), bg("alley_window_lit", 120, 70), bg("alley_wall_stone_a", 440, 0, repeat_x=True, to_x=J(520), rows=2),
   bg("sign_haven_deco", 1300, 0, notes="Quiet street corner: open sky, Haven sign.")],
  [(200, 110), (500, 70)],
  [edge("to_service_back", -1, Wt, "alley_service", "from_street")],
  [{"id": "guilt_beat", "on": "enter", "once": True, "grounded": True, "area": area(X(560), 0, X(760), D), "if": NF("l4_guilt_scene_complete"), "effects": [{"script": [
      {"bark": {"speaker": "alex", "text": "Help her tomorrow. Make it up to her."}},
      {"bark": {"speaker": "alex", "text": "Not like last time."}},
      {"coast_stop": {"brake": J(260)}}, {"face": "right"}, {"pose": {"name": "lookback", "once": True}}, {"wait": 1.4},
      {"bark": {"speaker": "alex", "text": "Yeah. This'll be different."}}, {"wait": .6},
      {"set_flag": "l4_guilt_scene_complete"}, {"checkpoint": True},
      {"objective": "Meet Evan."}]}],
    "notes": "Only required stop. Fires once Alex is grounded (never interrupts an ollie). The approved quiet look-back: Alex stays on the board, looks back toward home and pushes off (alex_scenes lookback0-5)."},
   {"id": "meet_evan_marker", "on": "enter", "once": True, "area": area(X(930), 0, Wt, D), "if": F("l4_guilt_scene_complete"),
    "effects": [{"script": [{"fade": {"to": 1, "duration": 0.8}}, {"wait": 0.85}, {"end_level": "level5_the_study"}]}],
    "notes": "Hands over to Level 5 (the train). The Evan meeting itself is not authored; Level 5 opens with both on board."}],
  {"from_service": at(30, 50)},
  notes="Segment C (release and reflection): bin and optional curb, then a clear stretch (x 520-960) for the guilt beat.")
ALLEY = [res, ser, st]

ROOMS = [hall, darcy, fe] + ALLEY


def main():
    path = sys.argv[1]
    L = json.load(open(path))
    keep = [r for r in L["rooms"] if r["id"] not in {r_["id"] for r_ in ROOMS} | {"night_alley"}]   # night_alley: replaced by the three segments
    L["rooms"] = keep + ROOMS
    L["summary"] = ("Night. Alex diagnoses the salvaged Bayze stereo, gets caught by Darcy, reads Evan's message about a paid study, "
                    "asks Darcy to cover for him, escapes down the fire escape (and into a dumpster) and skates off to meet Evan.")
    L["goal"] = "Look at the stereo on your desk."
    L["player"] = {"party": ["alex"], "start_room": "alex_bedroom", "start_spawn": "start", "goal_room": "opening_street",
                   "disabled": ["attack", "powers", "board", "dash"],
                   "appearance": [
                       {"character": "alex", "if": NF("l4_hoodie_collected"), "outfit": "tank_top",
                        "notes": "Bedroom at night: the approved tank-top outfit until Alex pulls on the charcoal hoodie (take_hoodie)."},
                       {"character": "alex", "if": ALL(F("l4_board_collected"), NF("l4_skate_started")), "carry": "board",
                        "notes": "Board under the arm while walking until the board goes down in the alley."}]}
    L["end"] = {"title": "Level 4 complete",
                "text": "Alex slipped out, survived the dumpster and skated toward Evan. (Fallback only: the level hands over to Level 5.)"}
    L["notes"] = ("Design: design/levels/level4_handoff/ (supersedes design/levels/level4_sneaking_out.md where they differ) and design/levels/level4_bedroom/. "
                  "Dialogue: design/dialogues/level4_sneaking_out_dialogue.md -> dialogue/. Art: interior_kit_atlas (bedroom) + level4_kit_atlas (art/requests/level4_extraction.json). "
                  "Layout: tools/layout_alex_bedroom.py (bedroom) and tools/layout_level4.py (everything else). No repair, scoring, tricks or powers.")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    owned = {"header"} | {"room:" + r["id"] for r in ROOMS} | {"room:night_alley"}
    G = Guard(__file__)
    G.write(path, L, indent=1, owns=lambda k: k in owned)
    G.finish()


if __name__ == "__main__":
    main()
