# Hospital escape (hospital_awakening) + Emera's mining-drone bay (emera_drone_bay), in engine px (Evan 68, Alex 66) -> level
# JSON, dialogue and the he_*/bay_* flags.
# Usage: python tools/layout_hospital_escape.py   (after tools/cut_escape_scenes.py and tools/cut_cast_sheet.py
#        art/requests/hospital_escape_cast.json: plate sizes and overlay places are read from the generated atlas JSON)
# Owns the content/levels/hospital_awakening and content/levels/emera_drone_bay directories and the he_*/bay_* entries in
# content/flags.json. (Until 2026-12-01 tools/layout_level6.py wrote a one-room hospital_awakening stub; Level 6 still hands
# over to it with end_level "hospital_awakening".)
#
# Sources and authority (handoff design/levels/hospital_escape_handoff/, scene plan design/levels/haven_escape_scene_and_asset_plan.md):
# - Rooms are actor-free painted plates (art/source/hospital_escape/PROVENANCE.json) at hero scale; furniture that changes state
#   (beds, IV stands, cabinet) is a separate prop; staging composites only informed placement.
# - Verbatim approved text: the IV label, the plaque IDs C-49 and B-52, and Emera's line when she ignores Evan's call.
#   Every other line is narration paraphrasing the scene plan's narrative anchors: provisional, for author review, never
#   new spoken script. Rose's clothes stay in narration (no clothing art).
# - Emera's repair is scripted (no repair minigame, no Repair utility handler): she moves round the drone with small contact
#   sparks, ignores the call midway, replaces the fried lensing array and runs the scrap test. The lift hands over to emera_lift_restaurant.
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K = 220 / 150
J = lambda e: round(e / K, 2)              # engine px -> JSON px
FY = lambda z: round(190 + z / K, 2)       # floor depth z (engine) -> JSON y
WY = lambda up: round(190 - up / K, 2)     # height above the floor line -> JSON y
F = lambda f: {"flag": f}
NF = lambda f: {"not_flag": f}
ALL = lambda *c: {"all": list(c)}
AH, AM = "hospital_escape_kit_atlas", "machine_room_kit_atlas"
KIT = {AH: json.loads((ROOT / "art/atlases/prototype/hospital_escape_kit.json").read_text(encoding="utf-8"))["frames"],
       AM: json.loads((ROOT / "art/atlases/prototype/machine_room_kit.json").read_text(encoding="utf-8"))["frames"]}


def area(x0, z0, x1, z1):
    if z0 == 0:                               # reachable: the walking band starts 10 engine px in front of the wall
        z1 = max(z1, 20)
    return {"x": J(x0), "y": FY(z0), "w": J(x1 - x0), "h": J(z1 - z0)}
def at(x, z): return {"x": J(x), "y": FY(z)}
def light(id_, x, z, h, r, color, i, **k): return {"id": id_, "at": {"x": J(x), "y": FY(z), "h": J(h)}, "radius": J(r), "color": color, "intensity": i, "falloff": "smooth", **k}
def npc(id_, ch, x, z, name, face="left", **k): return {"id": id_, "character": ch, "name": name, "pos": at(x, z), "facing": face, **k}
def say(d): return {"say": d}
def pose(n, once=False, live=False): return {"pose": {"name": n, **({"once": True} if once else {}), **({"live": True} if live else {})}}
def spark(x, z, h, n=5): return {"sparks": {"x": J(x), "y": FY(z), "h": J(h), "n": n}}
def walk(x, z, face=None): return {"walk_to": {"x": J(x), "y": FY(z), **({"face": face} if face else {})}}
def beat(id_, box, effects, cond=None, on="interact", once=True, label=None):
    return {"id": id_, "area": area(*box), "on": on, "once": once, **({"if": cond} if cond else {}), **({"label": label} if label else {}), "effects": effects}


def plate_room(id_, name, plate, atlas, up, zoom, mode, grid, **extra):
    """A kit room whose backdrop is one actor-free painted plate: wall height `up` above the floor line (engine px, measured
    on the plate's back-wall junction), floor depth = the rest of the plate."""
    f = KIT[atlas][plate]
    W, H = f["w"], f["h"]
    D = H - up
    room = {"id": id_, "name": name, "style": {"d": "kit", "grid": grid},
            "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D)},
            "camera": {"mode": mode, "zoom": zoom, "bounds": {"x": 0, "y": WY(up), "w": J(W), "h": round(FY(D) - WY(up) + 2 / K, 2)}, "outside_fill": "#07060c"},
            "background": [{"sprite": plate, "atlas": atlas, "pos": {"x": 0, "y": FY(D)},
                            "notes": f"painted plate {W}x{H} engine px; wall {up} px, floor depth {D} px"}],
            "spawns": {}, "props": [], "exits": [], "triggers": [], "npcs": [], "colliders": []}
    room.update(extra)
    return room, W, D


def overlay_prop(id_, frame, atlas, plate_h, up, layer=None, **k):
    """Place an aligned overlay from cut_escape_scenes.py ("place" = top-left in its plate) on the plate's own pixels."""
    f = KIT[atlas][frame]
    x, y = f["place"]["x"], f["place"]["y"]
    zb = y + f["h"] - up                      # bottom edge below the floor line (engine px)
    cx = x + f["w"] / 2
    if layer == "wall":                       # wall layer: bottom drawn exactly at pos.y
        return {"id": id_, "sprite": frame, "atlas": atlas, "layer": "wall", "pos": {"x": J(cx), "y": FY(zb)}, "solid": False, **k}
    return {"id": id_, "sprite": frame, "atlas": atlas, "pos": {"x": J(cx), "y": FY(zb - 4)}, **k}   # depth-sorted: engine adds 4


def solid(x0, z0, x1, z1, h): return {"solid": True, "footprint": {"x": J(x0), "y": FY(z0), "w": J(x1 - x0), "h": J(z1 - z0)}, "height": J(h)}
def col(id_, x0, z0, x1, z1, h=120, art=None): return {"id": id_, "x": J(x0), "y": FY(z0), "w": J(x1 - x0), "d": J(z1 - z0), "h": J(h), **({"art": art} if art else {})}


DLG = {"hospital_awakening": [], "emera_drone_bay": []}
SP = {"narrator": {"name": "", "character": "narrator"}, "emera": {"name": "Emera", "character": "emera"}}
PROV = ("Provisional adaptation for gameplay: narration paraphrasing the narrative anchors of design/levels/haven_escape_scene_and_asset_plan.md "
        "(author review). Not approved script; verbatim approved text is marked in 'verbatim'.")


def dlg(level, id_, title, seq, verbatim=None):
    nodes = {}
    for i, (s, lines) in enumerate(seq):
        nodes[f"n{i}"] = {"speaker": s, "lines": lines, "next": f"n{i + 1}" if i + 1 < len(seq) else "@end"}
    d = {"format": "shadows2d.dialogue/1", "id": id_, "title": title, "level": level,
         "speakers": {s: SP[s] for s, _ in seq}, "entry": [{"node": "n0"}], "nodes": nodes, "notes": PROV}
    if verbatim:
        d["verbatim"] = verbatim
    DLG[level].append(d)


N = lambda *l: ("narrator", [f"*{x}*" for x in l])
HA = "hospital_awakening"

# ============================================================== Hospital escape (Evan; Alex as NPC, then as the paired hero)
dlg(HA, "he_dream", "Dream", [N("Charcoal on an endless canvas. Glass, torn pages, and a red opening that hums.")])
dlg(HA, "he_wake", "Evan wakes", [N("Evan wakes, groggy, in a sterile room he doesn't know.",
                                    "A tee and sweatpants, bare feet. Alex lies in the other bed.")])
dlg(HA, "he_iv_label", "The IV bag", [N("An IV line runs into Evan's arm. The bag's label reads:"),
                                       ("narrator", ['"Ichor 47% by volume, 53% adjusted isotonic saline by volume."']),
                                       N("He pulls the lines out.")],
    verbatim=["Ichor 47% by volume, 53% adjusted isotonic saline by volume."])
dlg(HA, "he_mirror", "Mirror", [N("In the mirror, Evan's eyes glow red.")])
dlg(HA, "he_lights", "Lights", [N("The fluorescents flicker on before he reaches the switch.")])
dlg(HA, "he_camera", "Camera", [N("A dome camera watches the room from the corner.")])
dlg(HA, "he_alex_falls", "Waking Alex", [N("Evan pulls the IVs from Alex and shakes him. Alex tumbles off the bed.")])
dlg(HA, "he_alex_nestles", "Alex", [N("Alex nestles against Evan for a moment before he finds his feet.")])
dlg(HA, "he_loot", "The cabinet", [N("The cabinet holds packaged ichor. They take some.")])
dlg(HA, "he_sense", "Corridor", [N("Identical doors line the corridor. Alex can feel people behind them.")])
dlg(HA, "he_plaques", "Plaques", [N("No names on the doors, only plaques. Alex reads them: C-49 and B-52.")],
    verbatim=["C-49", "B-52"])
dlg(HA, "he_rose_meets", "Rose", [N("A woman in a lab coat meets them in the corridor: Rose."),
                                   N("She says she found clothes for them, and leads them toward the service stairs.")])
dlg(HA, "he_bypass", "Alarmed exit", [N("At the alarmed exit, Rose opens the door with a multitool.")])
dlg(HA, "he_outside", "Outside", [N("Outside, a strange moon hangs over the city."),
                                   N("Faint shadows outline Alex, and Evan's hand.")])

# ---- 1. subject room (plate: dim_empty_hospital_room; back wall 163 px; furniture separate)
subject, W1, D1 = plate_room("hospital_subject_room", "Hospital subject room", "he_subject_room_plate", AH, 163, 2, "fixed", [0, 1],
                             hero_sprite="evan_hospital_walk", hero_scene="evan_hospital_scene")
EVAN_BED, ALEX_BED = (76, 50), (334, 22)      # bed centre x, front depth (engine px)
subject["lighting"] = {"ambient": "#6c7182", "sources": [
    light("ceiling_a", 145, 30, 140, 170, "#e8f0ff", .55, on_if=F("he_lights_on")),
    light("ceiling_b", 305, 30, 140, 170, "#e8f0ff", .55, on_if=F("he_lights_on")),
    light("evan_ichor", 24, 34, 44, 34, "#ff3a32", .45, glow=.25, notes="ichor IV bag: always red"),
    light("alex_ichor", 388, 12, 44, 34, "#ff3a32", .45, glow=.25),
    light("door_gap", 236, 4, 2, 40, "#9fd8ff", .25)],
    "notes": "Dark until he_lights_on (the fluorescents come on as Evan nears the switch). Mild: the plate is already lit dimly."}
subject["spawns"] = {"awake": at(EVAN_BED[0], EVAN_BED[1] + 8), "from_corridor": at(236, 18)}
subject["props"] = [
    {"id": "evan_bed", "sprite": "he_bed", "atlas": AH, "pos": at(EVAN_BED[0], EVAN_BED[1] - 4), **solid(32, 38, 120, EVAN_BED[1], 18)},
    {"id": "alex_bed", "sprite": "he_bed", "atlas": AH, "pos": at(ALEX_BED[0], ALEX_BED[1] - 4), **solid(290, 8, 378, ALEX_BED[1], 18)},
    {"id": "evan_iv", "sprite": "he_iv_bag", "atlas": AH, "pos": at(22, 34), "solid": False},
    {"id": "alex_iv", "sprite": "he_iv_bag", "atlas": AH, "pos": at(388, 12), "solid": False},
    {"id": "cabinet", "sprite": "he_cabinet_closed", "atlas": AH, "pos": at(166, 2), **solid(129, 0, 203, 6, 90),
     "states": [{"if": F("he_cabinet_looted"), "sprite": "he_cabinet_looted"}, {"if": F("he_cabinet_open"), "sprite": "he_cabinet_open"}],
     "notes": "closed -> open (full) -> looted; one canvas, the swaps never move"}]
subject["colliders"] = [col("left_wall", 0, 0, 58, 30), col("right_alcove", 396, 0, 426, 34)]
subject["npcs"] = [
    npc("alex_asleep", "alex_hospital", ALEX_BED[0], ALEX_BED[1] + 2, "Alex", "right", anim="sleep", **{"if": NF("he_alex_fell")}),
    npc("alex_up", "alex_hospital", 352, 40, "Alex", "left", anim="idle", **{"if": ALL(F("he_alex_up"), NF("he_cabinet_open"))}),
    npc("alex_cabinet", "alex_hospital", 196, 22, "Alex", "left", anim="idle", **{"if": F("he_cabinet_open")})]
subject["exits"] = [{"id": "to_corridor", "kind": "door", "area": area(210, 0, 262, 12), "to_room": "hospital_corridor", "to_spawn": "from_room",
                     "label": "Corridor", "locked_if": NF("he_alex_up"), "locked_bark": "Wake Alex first."}]
subject["triggers"] = [
    beat("he_wake", (40, 40, 112, 62), [{"script": [
        {"fade": {"to": 1, "duration": 0}}, pose("sleep"), {"wait": .3}, say("he_dream"),
        {"fade": {"to": 0, "duration": 1.6}}, {"wait": 1.6}, pose("wake_sit"), {"wait": 1.4}, say("he_wake"),
        {"move_to": {"x": J(EVAN_BED[0] + 6), "y": FY(EVAN_BED[1] + 8), "t": .35, "ease": "out"}}, pose("groggy"), {"wait": 1.0},
        {"set_flag": "he_awake"}, {"checkpoint": True}]}], NF("he_awake"), on="enter"),
    beat("he_iv", (0, 30, 50, 66), [{"script": [{"face": "left"}, pose("iv_hold"), {"wait": .7}, say("he_iv_label"), {"set_flag": "he_iv_removed"}]}],
         F("he_awake"), label="IV stand"),
    beat("he_mirror", (86, 0, 130, 22), [{"script": [{"face": "left"}, pose("face"), {"wait": .5}, say("he_mirror"), {"set_flag": "he_mirror_seen"}]}],
         F("he_awake"), label="Mirror"),
    beat("he_lights", (226, 0, 300, 34), [{"start_dialogue": "he_lights"}, {"set_flag": "he_lights_on"}], ALL(F("he_awake"), NF("he_lights_on")), on="enter"),
    beat("he_camera", (360, 34, 426, 70), [{"start_dialogue": "he_camera"}, {"set_flag": "he_camera_seen"}], F("he_awake"), label="Camera"),
    beat("he_wake_alex", (280, 22, 392, 46), [{"script": [
        walk(318, 30, "right"), pose("reach"), {"wait": .8}, say("he_alex_falls"), {"set_flag": "he_alex_fell"},
        {"move_to": {"x": J(330), "y": FY(40), "t": .2}}, {"face": "right"}, pose("pair_floor"), {"wait": 1.3}, pose("pair_sit"), {"wait": 1.7},
        pose("pair_hold"), say("he_alex_nestles"), {"wait": 1.2}, pose("pair_rise", once=True), {"wait": 1.8},
        {"move_to": {"x": J(326), "y": FY(40), "t": .1}}, {"set_flag": "he_alex_up"}, {"objective": "Leave the room."}, {"checkpoint": True}]}],
         ALL(F("he_awake"), NF("he_alex_up")), label="Wake Alex"),
    beat("he_cabinet", (126, 0, 206, 26), [{"script": [
        walk(160, 22, "left"), {"fade": {"to": 1, "duration": .25}}, {"wait": .25}, {"set_flag": "he_cabinet_open"},
        {"fade": {"to": 0, "duration": .3}}, {"npc_anim": {"id": "alex_cabinet", "anim": "loot"}}, {"face": "left"}, pose("loot", once=True), {"wait": 1.7},
        say("he_loot"), {"set_flag": "he_cabinet_looted"}, {"npc_anim": {"id": "alex_cabinet", "anim": "idle"}}]}],
         ALL(F("he_alex_up"), NF("he_cabinet_open")), label="Cabinet"),
    beat("he_door_check", (204, 0, 268, 22), [{"script": [{"face": "right"}, pose("door_check"), {"wait": .9}]}],
         ALL(F("he_alex_up"), NF("he_door_checked")), on="enter")]
subject["triggers"][-1]["effects"][0]["script"].append({"set_flag": "he_door_checked"})
subject["notes"] = ("Plate dim_empty_hospital_room at 0.255 (staging: 'blond_evan_at_the_hospital_door', 'dark ... two beds'). Evan stands and "
                    "walks in the approved hospital clothes (2026-12-24); his scene poses and Alex/pair frames are the new sheets.")

# ---- 2. corridor (plate: second_door_opens_in_pixel_hospital_corridor; back wall 122 px) - Evan supporting Alex as one hero sprite
corridor, W2, D2 = plate_room("hospital_corridor", "Hospital corridor", "he_corridor_plate", AH, 122, 3, "follow", [1, 1],
                              hero_sprite="evan_alex_hospital", hero_scene="evan_alex_pair_scene")
corridor["lighting"] = {"ambient": "#d6dce4", "sources": [light(f"tube_{i}", x, 20, 110, 90, "#e8fbff", .2) for i, x in enumerate((46, 135, 225, 316, 406, 496))],
                        "notes": "Painted fluorescents; mild cool pools."}
corridor["spawns"] = {"from_room": at(112, 22), "from_stairs": at(520, 30)}
corridor["npcs"] = [npc("rose", "rose_escape", 470, 26, "Rose", "left", anim="idle")]
corridor["triggers"] = [
    beat("he_sense", (80, 0, 160, 58), [{"script": [pose("pair_sense"), {"wait": .6}, say("he_sense"), pose("pair_look"), {"wait": .9}]}],
         NF("he_sensed"), on="enter"),
    beat("he_plaques", (128, 0, 168, 22), [{"script": [{"face": "right"}, pose("pair_point"), {"wait": .5}, say("he_plaques"), {"set_flag": "he_plaques_read"}]}],
         None, label="Door plaques"),
    beat("he_rose", (340, 0, 400, 58), [{"script": [
        pose("pair_alert"), {"npc_anim": {"id": "rose", "anim": "look"}}, {"wait": .6}, say("he_rose_meets"),
        {"npc_anim": {"id": "rose", "anim": "beckon"}}, pose("pair_guide"), {"wait": .8}, {"set_flag": "he_rose_met"},
        {"objective": "Follow Rose to the service stairs."}, {"checkpoint": True}]}], NF("he_rose_met"), on="enter")]
corridor["triggers"][0]["effects"][0]["script"].append({"set_flag": "he_sensed"})
corridor["exits"] = [
    {"id": "to_room", "kind": "door", "area": area(96, 0, 130, 10), "to_room": "hospital_subject_room", "to_spawn": "from_corridor", "label": "Subject room"},
    {"id": "to_stairs", "area": area(522, 0, 541, 58), "to_room": "hospital_stairwell", "to_spawn": "from_corridor",
     "label": "Service stairs", "locked_if": NF("he_rose_met"), "locked_bark": "Not this way yet."}]
corridor["notes"] = "Plate at 0.249 (staging: the two 'Hospital corridor' composites, aligned with this plate). Evan and Alex move as one paired sprite."

# ---- 3. service stairwell (plate: dim_hospital_stairwell_with_green_exit; back wall 135 px)
stairs, W3, D3 = plate_room("hospital_stairwell", "Service stairwell", "he_stairwell_plate", AH, 135, 3, "fixed", [2, 1],
                            hero_sprite="evan_alex_hospital", hero_scene="evan_alex_pair_scene")
stairs["lighting"] = {"ambient": "#d0d6dc", "sources": [light("exit_sign", 258, 2, 92, 70, "#7dffa8", .28, glow=.2),
                                                        light("tube", 160, 20, 130, 110, "#e8fbff", .18)],
                      "notes": "The green EXIT sign and door gap are painted; small green spill only. No alarm event (do not infer one from fixtures)."}
stairs["spawns"] = {"from_corridor": at(132, 18)}
stairs["npcs"] = [npc("rose", "rose_escape", 298, 12, "Rose", "left", anim="beckon")]
stairs["colliders"] = [col("stairs", 0, 0, 118, 26)]
stairs["triggers"] = [beat("he_bypass", (200, 0, 288, 47), [{"script": [
    walk(250, 20, "right"), {"npc_anim": {"id": "rose", "anim": "tool"}}, {"wait": .6}, say("he_bypass"), {"wait": .6},
    {"npc_anim": {"id": "rose", "anim": "beckon"}}, {"set_flag": "he_exit_open"}, {"fade": {"to": 1, "duration": .6}}, {"wait": .65},
    {"go": {"room": "hospital_exit", "spawn": "still"}}]}], NF("he_exit_open"), on="enter")]
stairs["notes"] = "Plate at 0.193 (staging: 'rose_bypasses_the_hospital_exit_alarm'). They arrive at the foot of the stairs; Rose works the door hardware."

# ---- 4. outside: cinematic still (the staging composite with its baked actors; hero hidden; never a live background)
outside, W4, D4 = plate_room("hospital_exit", "Outside the hospital", "he_exit_still", AH, 151, 3, "fixed", [3, 1], hide_hero=True, disabled=["attack", "offense", "board", "dash", "powers", "jump"])
outside["lighting"] = {"ambient": "#ffffff", "sources": []}
outside["spawns"] = {"still": at(160, 20)}
outside["triggers"] = [beat("he_outside", (0, 0, W4, D4), [{"script": [
    {"fade": {"to": 0, "duration": 1.2}}, {"wait": 1.4}, say("he_outside"), {"wait": .4}, {"set_flag": "he_escaped"},
    {"fade": {"to": 1, "duration": 1.0}}, {"wait": 1.05}, {"end_level": True}]}], NF("he_escaped"), on="enter")]
outside["notes"] = ("Cinematic still: 'quiet_hospital_exit_into_new_innsmouth' already shows Evan, Alex and Rose, so the room hides the hero "
                    "(hide_hero) and nothing else is drawn on it. Shadow-outline effect around Alex and Evan's hand: narration only (no effect art yet).")

hospital = {"format": "shadows2d.level/1", "id": HA, "title": "Hospital escape", "order": "6.1", "status": "draft",
    "summary": "Evan wakes in the subject room, wakes Alex, loots the cabinet; Rose meets them in the corridor and lets them out through the alarmed exit.",
    "goal": "Get out of the hospital.",
    "player": {"party": ["evan"], "roster": "main", "start_room": "hospital_subject_room", "start_spawn": "awake",
               "disabled": ["attack", "offense", "board", "dash", "powers"]},
    "end": {"title": "Out of the hospital", "text": "Development boundary: the maintenance-room hiding place (telekinesis tutorial) is a later slice."},
    "notes": ("Built by tools/layout_hospital_escape.py from the 2026-12-01 hospital escape handoff. No combat. Alex is an NPC in the subject room, then "
              "travels with Evan as one paired hero sprite. Rose (lab coat) is an NPC. Level 6's pending vial transfer is NOT triggered here "
              "(its beat is still unplaced). Looted ichor is narration only: no item is granted until the author picks the item and quantity."),
    "rooms": [subject, corridor, stairs, outside]}

# ============================================================== Mining-drone bay (Emera)
BA = "emera_drone_bay"
dlg(BA, "bay_disconnect", "Sixth drone", [N("The sixth mining drone of Emera's shift. She disconnects the primary engine and drive before she inspects anything.")])
dlg(BA, "bay_conduits", "Diagnostics", [N("Conduits. Regulators. The synchronized oscillators.")])
dlg(BA, "bay_aether", "Aether-drive", [N("The Aether-drive was replaced recently. She checks it anyway.")])
dlg(BA, "bay_call", "The call", [N("Her phone rings. Evan."),
                                  ("emera", ["No call for three days. And now he calls at work. Damn it. You know what, Brewer? You can wait."]),
                                  N("She lets it ring and goes back to work.")],
    verbatim=["No call for three days. And now he calls at work. Damn it. You know what, Brewer? You can wait."])
dlg(BA, "bay_lens", "Lensing array", [N("The lensing array is fried.")])
dlg(BA, "bay_part", "Parts drawers", [N("A replacement lensing array from the parts drawers.")])
dlg(BA, "bay_install", "Replacement", [N("She seats the new array and closes the service panel.")])
dlg(BA, "bay_power", "Power", [N("She reconnects the engine and drive and restores power.")])
dlg(BA, "bay_scrap", "Scrap test", [N("Scrap for a test. It hangs beneath the underside intake, vanishes inside, and drops into the rear collection bins.")])

bay, W5, D5 = plate_room("drone_bay", "Mining-drone repair bay", "mr_bay_plate", AM, 166, 2, "fixed", [0, 0])
PH = KIT[AM]["mr_bay_plate"]["h"]
bay["lighting"] = {"ambient": "#c4c8d2", "sources": [
    light("desk_lamp", 52, 4, 96, 90, "#ffc27a", .35, glow=.15),
    light("ceiling_a", 128, 30, 150, 150, "#f2f6ff", .25), light("ceiling_b", 336, 30, 150, 150, "#f2f6ff", .25),
    light("intake_glow", 228, 8, 24, 46, "#7fe6ff", .75, glow=.45, on_if=F("bay_powered"), notes="levitation intake after restart (scrap-test composite)")],
    "notes": "Night shift: warm desk lamp, cool ceiling; the cyan intake glow appears only once the drone is powered."}
bay["spawns"] = {"start": at(132, 36)}
bay["props"] = [
    overlay_prop("panel_work", "mr_panel_work", AM, PH, 166, layer="wall", **{"if": F("bay_panel_staged")},
                 notes="staged composite 'emera_repairs_the_mining_drone': open service panel + Emera at work; shown only while the hero is hidden"),
    {**overlay_prop("workbench", "mr_workbench_fg", AM, PH, 166), **solid(282, 42, 421, 59, 30), "notes": "foreground workbench (occludes Emera behind it)"},
    {**overlay_prop("crate", "mr_crate_fg", AM, PH, 166), **solid(86, 49, 124, 57, 18), "notes": "foreground crate"},
    {"id": "scrap_in", "sprite": "mr_scrap", "atlas": AM, "pos": at(214, 26), "elev": J(30), "hidden": True, "solid": False},
    {"id": "scrap_out", "sprite": "mr_scrap", "atlas": AM, "pos": at(336, 6), "elev": J(52), "hidden": True, "solid": False}]
bay["colliders"] = [col("drone", 140, 0, 318, 14, 70), col("desk", 0, 0, 116, 10, 40), col("cart", 0, 26, 66, 60, 36),
                    col("bins", 312, 0, 380, 10, 36)]
ROW = 24                                       # Emera's working line in front of the drone
bay["triggers"] = [
    beat("bay_diagnose", (146, 12, 316, 34), [{"script": [
        walk(170, ROW, "left"), pose("crouch_work", live=True), spark(166, 12, 16), {"wait": .45}, spark(170, 12, 14, 4), {"wait": .35},
        say("bay_disconnect"), {"set_flag": "bay_disconnected"},
        walk(204, ROW, "right"), pose("interact"), spark(208, 10, 30), {"wait": .5}, spark(204, 10, 34, 4), {"wait": .4}, say("bay_conduits"),
        walk(300, ROW, "right"), pose("crouch_work", live=True), spark(304, 10, 38), {"wait": .5}, spark(300, 10, 34, 4), {"wait": .3}, say("bay_aether"),
        {"face": "left"}, {"wait": .4}, say("bay_call"), {"set_flag": "bay_call_ignored"},
        walk(258, 20, "left"), {"hide_hero": True}, {"set_flag": "bay_panel_staged"},
        spark(238, 10, 46, 4), {"wait": .5}, spark(232, 10, 44, 5), {"wait": .5}, spark(240, 10, 48, 3), {"wait": .4}, say("bay_lens"),
        {"clear_flag": "bay_panel_staged"}, {"hide_hero": False}, {"set_flag": "bay_diag_done"},
        {"objective": "Get a replacement lensing array."}, {"checkpoint": True}]}], NF("bay_diag_done"), label="Mining drone"),
    beat("bay_parts", (66, 0, 122, 24), [{"script": [walk(96, 16, "left"), pose("interact"), {"wait": .6}, say("bay_part"), {"set_flag": "bay_have_lens"},
                                                     {"objective": "Install the lensing array."}]}],
         ALL(F("bay_diag_done"), NF("bay_have_lens")), label="Parts drawers"),
    beat("bay_install", (146, 12, 316, 34), [{"script": [
        walk(258, 20, "left"), {"hide_hero": True}, {"set_flag": "bay_panel_staged"},
        spark(236, 10, 46, 5), {"wait": .45}, spark(242, 10, 44, 4), {"wait": .45}, spark(234, 10, 50, 3), {"wait": .5}, say("bay_install"),
        {"clear_flag": "bay_panel_staged"}, {"hide_hero": False}, {"set_flag": "bay_lens_replaced"},
        walk(170, ROW, "left"), pose("crouch_work", live=True), spark(166, 12, 16, 6), {"wait": .5}, say("bay_power"),
        {"set_flag": "bay_powered"}, {"wait": .4}, {"objective": "Test the drone with scrap."}, {"checkpoint": True}]}],
         ALL(F("bay_have_lens"), NF("bay_lens_replaced")), label="Install lensing array"),
    beat("bay_scrap_test", (196, 14, 262, 40), [{"script": [
        walk(208, 26, "right"), pose("talk"), {"wait": .35},
        {"prop_move": {"id": "scrap_in", "x": J(228), "y": FY(10), "h": J(18), "t": .55, "arc": J(10), "spin": 1, "wait": True}},
        {"prop_move": {"id": "scrap_in", "h": J(21), "t": .9, "wait": True}},
        {"prop_move": {"id": "scrap_in", "h": J(25), "t": .25, "hide": True, "wait": True}}, {"wait": .6},
        {"prop_move": {"id": "scrap_out", "x": J(340), "y": FY(6), "h": J(34), "t": .45, "ease": "fall", "wait": True}},
        say("bay_scrap"), {"set_flag": "bay_scrap_test"}, {"objective": "Take the lift."}, {"checkpoint": True}]}],
         ALL(F("bay_lens_replaced"), NF("bay_scrap_test")), label="Scrap test"),
    beat("bay_lift", (388, 0, 436, 18), [{"script": [{"fade": {"to": 1, "duration": .8}}, {"wait": .85}, {"set_flag": "bay_lift"}, {"end_level": "emera_lift_restaurant"}]}],
         F("bay_scrap_test"), label="Lift")]
bay["notes"] = ("Plate industrial_mining_drone_repair_bay at 0.261 (Emera 64 px). Foreground workbench/crate are exact difference cut-outs of "
                "'drone_repair_bay_with_new_foreground_props'; panel_work is the staged repair composite (hero hidden while it shows). Powered "
                "state = intake glow light; the scrap-test composite panels are not pixel-aligned with the plate, so scrap and bins are animated "
                "props. The double doors at the right are the lift: the level ends there.")
bayl = {"format": "shadows2d.level/1", "id": BA, "title": "Haven: mining-drone bay", "order": "6.3", "status": "draft",
    "summary": "Emera diagnoses the sixth mining drone of her shift, ignores Evan's call, replaces the fried lensing array, runs the scrap test and heads for the lift.",
    "goal": "Repair the mining drone.",
    "player": {"party": ["emera"], "roster": "emera", "start_room": "drone_bay", "start_spawn": "start",
               "disabled": ["attack", "offense", "board", "dash", "powers"]},
    "end": {"title": "Drone repaired", "text": "Emera takes the lift up through Haven (emera_lift_restaurant)."},
    "notes": ("Built by tools/layout_hospital_escape.py. Scripted repair only (no repair minigame; the Repair utility keeps no handler). Order 6.3: "
              "the maintenance-room telekinesis tutorial (6.2, where Evan makes the call) is not built yet, so this level is reached from the "
              "title-menu test entry. Emera's own roster (no Evan/Alex inventory)."),
    "rooms": [bay]}

FLAGS = [
    ("he_awake", "hospital_awakening", "Evan is awake and on his feet"),
    ("he_iv_removed", "hospital_awakening", "Evan read the IV label and pulled the lines"),
    ("he_mirror_seen", "hospital_awakening", "Evan saw his red eyes in the mirror"),
    ("he_lights_on", "hospital_awakening", "Subject-room fluorescents on"),
    ("he_camera_seen", "hospital_awakening", "Evan noticed the dome camera"),
    ("he_alex_fell", "hospital_awakening", "Alex fell from his bed (sleeping Alex hidden)"),
    ("he_alex_up", "hospital_awakening", "Alex is awake and standing"),
    ("he_cabinet_open", "hospital_awakening", "Cabinet opened (Alex at the cabinet)"),
    ("he_cabinet_looted", "hospital_awakening", "Packaged ichor taken (narration only, no item)"),
    ("he_door_checked", "hospital_awakening", "Evan checked the room door"),
    ("he_sensed", "hospital_awakening", "Alex sensed the other occupants"),
    ("he_plaques_read", "hospital_awakening", "Alex read the plaques C-49 and B-52"),
    ("he_rose_met", "hospital_awakening", "Rose met them in the corridor"),
    ("he_exit_open", "hospital_awakening", "Rose opened the alarmed exit"),
    ("he_escaped", "hospital_awakening", "Outside the hospital (level complete)"),
    ("bay_disconnected", "emera_drone_bay", "Drive and primary engine disconnected"),
    ("bay_call_ignored", "emera_drone_bay", "Emera ignored Evan's call (voicemail heard later, at Uncle Pai's)"),
    ("bay_panel_staged", "emera_drone_bay", "Presentation: the staged open-panel repair layer is showing"),
    ("bay_diag_done", "emera_drone_bay", "Diagnostics done; the lensing array is fried"),
    ("bay_have_lens", "emera_drone_bay", "Replacement lensing array taken from the parts drawers"),
    ("bay_lens_replaced", "emera_drone_bay", "New lensing array installed"),
    ("bay_powered", "emera_drone_bay", "Drone power restored (intake glow)"),
    ("bay_scrap_test", "emera_drone_bay", "Scrap test passed"),
    ("bay_lift", "emera_drone_bay", "Emera took the lift (level complete)"),
]


G = None   # tools/generated_guard.Guard, created in main()


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    G.write(path, obj, indent=1)


def main():
    global G
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    G = Guard(__file__)
    for lvl in (hospital, bayl):
        d = ROOT / 'content/levels' / lvl['id']
        (d / 'dialogue').mkdir(parents=True, exist_ok=True)
        G.prune((d / 'dialogue').glob('*.dialogue.json'))
        write(d / f"{lvl['id']}.level.json", lvl)
        for x in DLG[lvl['id']]:
            write(d / 'dialogue' / f"{x['id']}.dialogue.json", x)
    for id_, role in (("alex_hospital", "Alex in hospital clothes (subject room: asleep, standing, looting the cabinet)"),
                      ("rose_escape", "Rose in her hospital lab-coat disguise during the escape (encounter gestures, multitool)")):
        write(ROOT / 'content/npcs' / f'{id_}.npc.json', {"id": id_, "name": id_.split("_")[0].title(), "speaker_id": id_, "role": role,
              "first_level": HA, "sprites": {"atlas": "hospital_escape_cast_atlas", "cell": 160,
              "anims": f"art/atlases/prototype/atlas_meta.json -> hospital_escape_cast.chars.{id_}"}, "default_dialogue": None, "default_bark": None})
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text(encoding="utf-8"))
    fl['flags'] = [f for f in fl['flags'] if not f['id'].startswith(('he_', 'bay_'))] + [{"id": i, "set_in": s, "meaning": m} for i, s, m in FLAGS]
    G.write(fp, fl, indent=2, owns=lambda k: k.startswith(('flag:he_', 'flag:bay_')))
    G.finish()
    print(f"{HA}: {len(hospital['rooms'])} rooms, {len(DLG[HA])} dialogues; {BA}: {len(bayl['rooms'])} room, {len(DLG[BA])} dialogues; {len(FLAGS)} flags")


if __name__ == '__main__':
    main()
