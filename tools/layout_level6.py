# Interlude I (The Blue Rose) + Level 6: Infiltration (opening slice), in engine px (Alex = 66) -> level JSON, dialogue,
# NPC records, the staff-pass item and the int_*/l6_* flags.
# Usage: python tools/layout_level6.py   (run tools/layout_level5.py first if Level 5 changed: the shared rooms come from it)
# Owns content/levels/interlude_01_blue_rose/ and content/levels/level6_infiltration/ entirely, the dock_*/durran NPC records,
# content/items/staff_pass.item.json and the int_*/l6_* entries in content/flags.json.
#
# Shared New Innsmouth geometry: Level 6 does NOT keep its own copy of the station and plaza. It imports the Level 5 room
# builders (tools/layout_level5.py: `station`, `plaza`) and copies their size, floor, camera, lighting, background, props and
# spawns unchanged (same prop ids, so pz_bin is the same can at the same spot). Only party, NPCs, triggers, exits and
# dialogue are Level 6's own. tests/regression/level6.js fails if the two ever drift.
#
# Dialogue: interlude lines are verbatim from design/dialogues/interlude_01_blue_rose.md (authoritative). Rose's Level 6
# lines are the PROPOSED lines in design/levels/level6_infiltration.md (provisional, for author review).
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout_level5 as L5  # noqa: E402  (module import builds the Level 5 rooms; nothing is written)
from layout_level5 import J, FY, WY, K, area, at, cam, light, npc, chain  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AD = "haven_dock_kit_atlas"
A5 = "level5_kit_atlas"
F = lambda f: {"flag": f}
NF = lambda f: {"not_flag": f}
ALL = lambda *c: {"all": list(c)}


def bg(sprite, x, up=0, atlas=AD, **k): return {"sprite": sprite, "atlas": atlas, "pos": {"x": J(x), "y": WY(up)}, **k}
def wall(id_, sprite, cx, up, atlas=AD, **k): return {"id": id_, "sprite": sprite, "atlas": atlas, "layer": "wall", "pos": {"x": J(cx), "y": WY(up)}, "solid": False, **k}
def deco(id_, sprite, cx, z, atlas=AD, **k): return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": J(cx), "y": FY(z)}, "solid": False, **k}
def furn(id_, sprite, cx, z, fp, height, atlas=AD, **k):
    return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": J(cx), "y": FY(z)}, "solid": True,
            "footprint": {"x": J(fp[0]), "y": FY(fp[1]), "w": J(fp[2] - fp[0]), "h": J(fp[3] - fp[1])}, "height": J(height), **k}
def drift(sprite, x, up, mid, vx, gap=0, phase=0, alpha=None, **k):
    m = {"id": mid, "travel_factor": 0, "camera_factor": 0, "velocity": {"x": vx, "y": 0}, "gap": gap, "initial_phase": phase}
    if alpha is not None:
        m["alpha"] = alpha
    return {**bg(sprite, x, up), "motion": m, **k}
def say(d): return {"say": d}
def thought(t): return {"bark": {"speaker": "rose", "text": t}}


# ======================================================================= Interlude I: The Blue Rose (cinematic, no control)
# Shot 1: establishing view of the lower-district airship bay (fixed 2x camera; Rose is off frame, x 540 > view 480).
W, WALL, D = 560, 206, 60
bay = {"id": "haven_airship_bay", "name": "Haven, lower district: airship bay", "style": {"d": "kit", "grid": [0, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D)},
 "camera": {**cam("fixed", 2, 480, WALL, D), "center": {"x": J(240), "y": round((WY(WALL) + FY(D)) / 2, 2)},
            "notes": "Establishing shot. Fixed 2x over the left 480 engine px; Rose waits off frame (alcove) at x 540."},
 "lighting": {"ambient": "#56607e", "sources": [
     *[{**light(f"dock_lamp_{i}", 0, 0, 0, 120, "#ffcf8a", .85, glow=.3), "prop": f"lamp_{i}", "at": {"x": 0, "y": 0, "h": J(64)}} for i in range(2)],
     light("beacon_glow", 452, 6, 30, 44, "#ffb060", .4),
     light("ship_running_lights", 330, -30, 110, 90, "#8fe8ff", .25, notes="cyan Aetheric propulsion spill under the hull (unrelated to ichor, which is always red)")],
   "notes": "Late-night continuity from Level 5 (the boards' sunset is not canon time): cool ambient air, warm local industrial lamps, cyan propulsion."},
 "background_motion": {"speed": 0, "in_dialogue": "move",
   "notes": "No travel: the dock is still. Only own-velocity drift (clouds, mist, distant generic airships), JSON px/s, slow and chosen by eye."},
 "spawns": {"start": at(540, 30)},
 "background": [
   {"exterior": "night", "pos": {"x": 0, "y": WY(0)}, "size": {"w": J(W), "h": J(WALL)}, "sprite": "px_city_distant", "sprite_drop": J(-40)},
   bg("district_float_large", 18, 92), bg("district_float_medium", 300, 118), bg("district_float_small_a", 232, 150),
   drift("airship_far_b", 0, 150, "airships_far", -5, gap=380, phase=120),
   drift("airship_far_c", 0, 172, "airships_far_2", 3, gap=520, phase=40),
   drift("cloud_bank_c", 0, 46, "clouds_far", -2, gap=60, alpha=.85),
   bg("dock_skyline_b", 250, 6), bg("sky_walkway_b", 20, 40),
   drift("mist_ribbon_b", 0, 18, "mist_far", 3, gap=40, alpha=.7),
   bg("blue_rose_side", 168, 70, notes="the Blue Rose hangs at her mooring (exterior only); gentle idle motion not added (no bob system)"),
   bg("district_underside_a", 0, 108, notes="the district plate overhead: fixed architecture, not a drifting cloud"),
   bg("dock_rail_a", 0, 0, repeat_x=True),
   {"sprite": "dock_tile_plate", "atlas": AD, "floor": True}],
 "props": [
   wall("pillar_a", "dock_pillar_truss", 22, 0), wall("pillar_b", "dock_pillar_truss", 470, 0),
   wall("gantry", "dock_gantry", 250, 0, notes="mooring gantry next to the ship"),
   wall("lamp_0", "dock_pillar_lamp_arm", 104, 0), wall("lamp_1", "dock_pillar_lamp_arm", 380, 0),
   wall("banner_rose", "banner_blue_rose", 430, 54, notes="Blue Rose-specific marking at her berth"),
   wall("sign_b4", "dock_sign_b4", 150, 70),
   furn("crates_a", "crate_wood_stack", 60, 22, (40, 10, 80, 22), 40),
   furn("crate_rose", "crate_blue_rose", 300, 14, (262, 6, 338, 14), 30, notes="Blue Rose marked cargo; contents unspecified"),
   furn("cart", "freight_cart", 418, 44, (392, 36, 444, 44), 30),
   deco("barrel_a", "barrel_metal", 28, 52), deco("bollard_a", "dock_bollard", 470, 8), deco("beacon", "dock_beacon", 452, 6),
   deco("case_a", "case_metal_small", 82, 30), deco("winch", "dock_winch", 206, 6)],
 "npcs": [
   npc("worker_manifest", "dock_clipboard_cap", 220, 30, "Dockworker", "right", anim="manifest"),
   npc("worker_signal", "dock_strongman", 352, 22, "Dockworker", "left", anim="signal"),
   npc("worker_controls", "dock_blonde_tablet", 168, 10, "Dockworker", "right", anim="controls"),
   npc("worker_carry", "dock_redhead_goggles", 120, 46, "Dockworker", "right", anim="idle", walk_anim="carry", wander=70),
   npc("worker_walk", "dock_bob_cap", 300, 54, "Dockworker", "left", wander=60),
   npc("worker_rest", "dock_goggles_ponytail", 470, 40, "Dockworker", "left", anim="rest")],
 "triggers": [
   {"id": "interlude", "on": "enter", "once": True, "area": area(500, 0, 560, 60), "if": NF("int_blue_rose_done"), "effects": [{"script": [
     {"fade": {"to": 1, "duration": 0}}, {"checkpoint": True},
     {"wait": .8}, {"fade": {"to": 0, "duration": 2.2}}, {"wait": 5.4},
     {"fade": {"to": 1, "duration": 1.0}}, {"wait": 1.1},
     {"go": {"room": "haven_dock_alcove", "spawn": "rail"}}, {"face": "right"}, {"pose": {"name": "wind", "live": True}},
     {"fade": {"to": 0, "duration": 1.4}}, {"wait": 2.6},
     say("int_blue_rose_call"),
     {"pose": {"name": "phone_throw", "once": True}}, {"wait": .42},
     {"prop_move": {"id": "phone", "x": J(318), "y": FY(10), "h": J(-150), "t": 2.4, "ease": "fall", "arc": J(26), "spin": 4, "fade_from": .55, "hide": True}},
     {"wait": 1.4}, {"pose": {"name": "wind", "live": True}}, {"wait": 1.6},
     {"fade": {"to": 1, "duration": 1.8}}, {"wait": 2.0},
     {"set_flag": "int_blue_rose_done"}, {"end_level": "level6_infiltration"}]}],
    "notes": "The whole interlude is one script (input off throughout; scripts are never saved). The checkpoint at the start (on black) "
             "makes a reload replay the interlude from its first shot, never the study and never a locked half-script."}],
 "exits": [],
 "notes": "Interlude I, shot 1 (design/dialogues/interlude_01_blue_rose.md). Generic dock kit + Blue Rose exterior; dockworkers are ambient "
          "background actors (no dialogue, no tasks simulated). No cargo contents, district name or ship facts."}

# Shot 2: Rose's alcove at the end of a ledge (fixed 3x). Floor tiles stop at the ledge end; past it is open air with clouds below,
# where the thrown phone falls and fades behind a foreground cloud.
W, WALL, D, LEDGE = 320, 138, 82, 250
alcove = {"id": "haven_dock_alcove", "name": "Haven, lower district: a private alcove", "style": {"d": "kit", "grid": [1, 0]},
 "size": {"w": J(W), "h": 360}, "floor": {"top": 190, "bottom": FY(D), "notes": "deep band only so the view reaches the open air under the ledge; tiles stop at depth 40"},
 "camera": {"mode": "fixed", "zoom": 3, "bounds": {"x": 0, "y": WY(100), "w": J(W), "h": J(100 + 82)}, "outside_fill": "#07060c",
            "notes": "Closer view of Rose at the ledge rail. View spans 100 px above to 82 px below the floor line so Rose stands in the upper 60% "
                     "and the dialogue box never covers her; the open air under the ledge shows the clouds below."},
 "lighting": {"ambient": "#5a6282", "sources": [
     light("alcove_lamp", 40, 0, 70, 120, "#ffcf8a", .55, notes="warm spill from a lamp just off frame (left)")],
   "notes": "Out of the camera network's sight: one warm spill, cool night air."},
 "background_motion": {"speed": 0, "in_dialogue": "move", "notes": "Drift only (clouds below, mist, a far airship). Never covers Rose or the dialogue box."},
 "spawns": {"rail": at(206, 6)},
 "background": [
   {"exterior": "night", "pos": {"x": 0, "y": WY(-80)}, "size": {"w": J(W), "h": J(WALL + 80)}},
   bg("district_float_small_b", 210, 96), bg("district_float_medium", 4, 52),
   drift("airship_far_a", 0, 108, "airship_far", -4, gap=420, phase=200),
   bg("blue_rose_side_far", 80, 72, notes="the Blue Rose, hanging against the sky beyond the dock"),
   drift("cloud_bank_a", 0, -6, "clouds_below", -3, gap=40),
   drift("cloud_bank_e", 0, -34, "clouds_below_2", 4, gap=60, phase=130),
   drift("mist_bank_b", 0, -50, "mist_below", -2, gap=30, alpha=.9),
   bg("district_underside_b", 0, 60, notes="the blooming plate of the district above"),
   bg("dock_tile_plate", 0, -9, repeat_x=True, to_x=J(LEDGE)), bg("dock_tile_plate", 0, -40, repeat_x=True, to_x=J(LEDGE)),
   bg("dock_truss_beam", LEDGE - 120, -40)],
 "props": [
   *[wall(f"rail_{i}", "dock_rail_a", x, 0) for i, x in enumerate([39, 117, 195])],
   deco("post", "dock_bracket", LEDGE + 6, 40, notes="ledge end support (decor)"),
   {**deco("phone", "burner_phone", 216, 5), "elev": J(40), "hidden": True,
    "notes": "the burner phone once thrown: shown and flown by the script's prop_move, then hidden (separate prop; never two phones)"},
   {**deco("mist_front", "cloud_wisp_b", 300, 30), "elev": J(-60), "notes": "foreground wisp below the ledge: the phone disappears behind it"}],
 "npcs": [],
 "triggers": [],
 "exits": [],
 "notes": "Interlude I, shot 2. Rose stands at the rail (scene railing; the board's railing composites are not used). Durran is voice only."}

interlude = {"format": "shadows2d.level/1", "id": "interlude_01_blue_rose", "title": "Interlude: The Blue Rose", "order": "5.5", "status": "draft",
 "summary": "After the study's 'Sleep', Haven's lower docks: Rose takes Durran's call, learns there is one staff pass, and throws the burner phone into the clouds.",
 "goal": None,
 "player": {"party": ["rose"], "roster": "rose", "start_room": "haven_airship_bay", "start_spawn": "start", "disabled": ["attack", "offense", "board", "dash", "powers"], "hud": False},
 "end": {"title": "Interlude complete", "text": "(Fallback only: the interlude hands over to Level 6.)"},
 "notes": "Non-interactive story beat (design/dialogues/interlude_01_blue_rose.md, dialogue verbatim). Separate roster 'rose': Evan and Alex's inventory "
          "and marks are stashed untouched and their character state carries through unchanged. No movement, combat, choices, rewards or items.",
 "rooms": [bay, alcove]}

SPI = {"rose": {"name": "Rose", "character": "rose"}, "durran": {"name": "Durran (phone)", "character": "durran"},
       "narrator": {"name": "", "character": "narrator"}}
def ANIM(n, once=False): return {"anim": {"name": n, "live": True, **({"once": True} if once else {})}}
INT_DLG = [{"format": "shadows2d.dialogue/1", "id": "int_blue_rose_call", "title": "Interlude: Durran's call", "level": "interlude_01_blue_rose",
 "speakers": SPI, "entry": [{"node": "n0"}],
 "nodes": chain([
   ("narrator", ["*Her burner phone rings.*"], {"effects": [ANIM("wind")]}),
   ("rose", ["Is the line secure?"], {"effects": [ANIM("phone_answer", True)]}),
   ("durran", ["As secure as it can be."], {"effects": [ANIM("phone_listen")]}),
   ("narrator", ["*The line crackles.*"]),
   ("rose", ["Good enough, I guess. Were you able to get the staff passes?"], {"effects": [ANIM("phone_talk")]}),
   ("durran", ["One."], {"effects": [ANIM("phone_listen")]}),
   ("rose", ["So I'm going in alone."], {"effects": [ANIM("phone_talk")]}),
   ("durran", ["If we hold off for a few days, we might be able to send in a team."], {"effects": [ANIM("phone_listen")]}),
   ("rose", ["One or two might get by. A team? No. We'll all get ourselves killed."], {"effects": [ANIM("phone_talk")]}),
   ("narrator", ["*She considers it, fingers tapping a melody against the railing.*"], {"effects": [ANIM("gesture")]}),
   ("rose", ["One is perfect. I have the blueprints for the hospital.", "I should be able to get in and out of the record rooms.",
             "And I'll see what evidence I can gather. About the ichor study. About the Project."], {"effects": [ANIM("phone_talk")]}),
   ("durran", ["No disinfectant like sunlight, right?"], {"effects": [ANIM("phone_listen")]}),
   ("rose", ["I take it you'll leave the pass at the usual drop?"], {"effects": [ANIM("phone_talk")]}),
   ("durran", ["Yep. And you'll drop your evidence in your usual spot?"], {"effects": [ANIM("phone_listen")]}),
   ("rose", ["Of course. Take care of yourself."], {"effects": [ANIM("phone_talk")]}),
   ("durran", ["You, too."], {"effects": [ANIM("phone_end", True)]})]),
 "notes": "Source: design/dialogues/interlude_01_blue_rose.md (authoritative). 13 spoken turns verbatim and in order (Rose's long turn split into "
          "three lines of one node, words unchanged). Narrator lines only where no animation/audio can carry it: the ring and the crackle (no audio "
          "bus), the melody tap (gesture frames show a tap, not the rail). The coat in the wind and the throw are animated, so they have no text. "
          "Durran is a remote speaker: no sprite. Node effects only change Rose's pose."}]

# ======================================================================= Level 6: Infiltration (opening slice)
GEOM = ("size", "floor", "camera", "lighting", "background", "props", "spawns", "style", "name")   # shared with Level 5, verbatim
def shared(room, short):
    r = {k: copy.deepcopy(room[k]) for k in ("id",) + GEOM if k in room}
    for p_ in r.get("props", []):
        if "id" in p_:
            p_["id"] = f"{short}_{p_['id']}"
    for src in (r.get("lighting") or {}).get("sources", []):
        if "prop" in src:
            src["prop"] = f"{short}_{src['prop']}"
    return r

st6 = shared(L5.station, "st")
st6.update({
 "npcs": [n for n in copy.deepcopy(L5.station["npcs"]) if n["character"] != "alex_companion"],
 "triggers": [
   {"id": "rose_arrives", "on": "enter", "once": True, "area": area(100, 0, 200, 52), "if": NF("l6_arrived"), "effects": [{"script": [
     {"face": "right"}, {"wait": .5}, say("l6_station_arrival"), {"set_flag": "l6_arrived"},
     {"objective": "Retrieve the staff pass."}, {"checkpoint": True}]}]}],
 "exits": [{"id": "to_plaza", "area": area(520, 0, 560, 52), "to_room": "medical_plaza", "to_spawn": "from_station"}],
 "notes": "SHARED GEOMETRY: size/floor/camera/lighting/background/props/spawns copied verbatim from Level 5 (tools/layout_level5.py "
          "`station`) by tools/layout_level6.py. Level 6 owns only NPCs (ambient commuters; no Alex), triggers and exits (no return to the train)."})

STAFF_PASS = "staff_pass"
pz6 = shared(L5.plaza, "pz")
BIN = (312, 40, 350, 60)       # the same box as Evan's optional look in Level 5, in front of pz_bin
pz6.update({
 "npcs": [n for n in copy.deepcopy(L5.plaza["npcs"]) if n["character"] != "alex_companion"],
 "triggers": [
   {"id": "plaza_arrive", "on": "enter", "once": True, "area": area(0, 0, 80, 60), "effects": [{"checkpoint": True}]},
   {"id": "dead_drop", "on": "interact", "once": True, "area": area(*BIN), "if": ALL(F("l6_arrived"), NF("l6_staff_pass_found")), "effects": [{"script": [
     {"face": "right"}, {"pose": {"name": "retrieve", "once": True}}, {"wait": 1.1},
     {"give_item": STAFF_PASS}, {"set_flag": "l6_staff_pass_found"}, say("l6_dead_drop"),
     {"objective": "Enter the hospital."}, {"checkpoint": True}]}],
    "notes": "Durran's dead drop in pz_bin (the can Evan may have looked into in Level 5). Independent of anything Evan did; granted once (flag + once)."},
   {"id": "dead_drop_empty", "on": "interact", "once": False, "area": area(*BIN), "if": F("l6_staff_pass_found"),
    "effects": [thought("Nothing else in there.")], "notes": "repeat look after the pickup: no second pass"},
   {"id": "hospital_doors", "on": "interact", "once": False, "area": area(530, 0, 590, 10), "if": F("l6_staff_pass_found"), "effects": [{"script": [
     say("l6_dev_boundary"), {"set_flag": "l6_opening_done"}, {"end_level": True}]}],
    "notes": "DEVELOPMENT BOUNDARY. The hospital entry, route, stealth, Lockpick handler, evidence and outcome are not designed yet; the slice ends here."},
   {"id": "hospital_doors_no_pass", "on": "interact", "once": False, "area": area(530, 0, 590, 10), "if": NF("l6_staff_pass_found"),
    "effects": [thought("Not without Durran's pass.")]}],
 "exits": [{"id": "to_station", "area": area(0, 0, 10, 60), "to_room": "new_innsmouth_station", "to_spawn": "from_plaza"}],
 "notes": "SHARED GEOMETRY from Level 5 (`plaza`), incl. pz_bin (ra_bin) at the same spot. Level 6 owns only NPCs (no Alex), triggers and exits."})

level6 = {"format": "shadows2d.level/1", "id": "level6_infiltration", "title": "Level 6: Infiltration (opening)", "order": "6", "status": "draft",
 "summary": "Rose returns to New Innsmouth Station, collects Durran's staff pass from the plaza dead drop and heads for the hospital. Opening slice only.",
 "goal": "Retrieve the staff pass.",
 "player": {"party": ["rose"], "roster": "rose", "start_room": "new_innsmouth_station", "start_spawn": "from_train", "goal_room": "medical_plaza",
            "disabled": ["attack", "offense", "board", "powers"]},
 "end": {"title": "Level 6: development boundary",
         "text": "Rose has Durran's staff pass and is at the hospital doors. The infiltration itself (route, stealth, Lockpick, records, evidence, outcome) "
                 "is not designed yet. This is a test slice, not the finished level."},
 "notes": "Opening slice (design/levels/level6_infiltration.md). Attacks and every offensive input are disabled for the level ('offense'); movement, jump, "
          "dash, interact and utilities stay (Lockpick has no handler yet, design/levels/level6_lockpick_stealth_proposal.md). Rose's own roster: "
          "the staff pass never enters Evan/Alex's inventory. No Alex, study triggers, powers, Sanity or rewards.",
 "rooms": [st6, pz6]}

SP6 = {"rose": {"name": "Rose", "character": "rose"}, "rose_thought": {"name": "Rose (thinking)", "character": "rose"},
       "narrator": {"name": "", "character": "narrator"}}
L6_DLG = [
 {"format": "shadows2d.dialogue/1", "id": "l6_station_arrival", "title": "Station: Rose arrives", "level": "level6_infiltration", "speakers": SP6,
  "entry": [{"node": "n0"}], "nodes": chain([("rose_thought", ["Alright, Durran. Let's see what you've got for me."])]),
  "notes": "PROPOSED line (design/levels/level6_infiltration.md, 'Level 6 proposed opening dialogue'), not manuscript text; for author review."},
 {"format": "shadows2d.dialogue/1", "id": "l6_dead_drop", "title": "Plaza: the dead drop", "level": "level6_infiltration", "speakers": SP6,
  "entry": [{"node": "n0"}], "nodes": chain([("rose", ["Perfect."])]),
  "notes": "PROPOSED line (design/levels/level6_infiltration.md), for author review."},
 {"format": "shadows2d.dialogue/1", "id": "l6_dev_boundary", "title": "Hospital doors: development boundary", "level": "level6_infiltration", "speakers": SP6,
  "entry": [{"node": "n0"}], "nodes": chain([("narrator", ["*Development boundary: the hospital infiltration is not designed yet.*"])]),
  "notes": "Engineering marker, not story text. Replace when the hospital route is approved."}]

FLAGS = [("int_blue_rose_done", "interlude_01_blue_rose", "Interlude I (Durran's call at the Blue Rose) has played; the level hands over to Level 6"),
         ("l6_arrived", "level6_infiltration", "Rose has arrived at New Innsmouth Station (arrival thought shown)"),
         ("l6_staff_pass_found", "level6_infiltration", "Rose took Durran's staff pass from the plaza dead drop (pz_bin); granted once"),
         ("l6_opening_done", "level6_infiltration", "Rose reached the hospital doors with the pass (development boundary of the opening slice)")]

NPCS = {**{c: ("Dockworker", f"extra: generic Haven dockworker ({c[5:].replace('_', ' ')})") for c in
           ("dock_brown_hair", "dock_goggles_ponytail", "dock_foreman_beard", "dock_headwrap", "dock_clipboard_cap", "dock_redhead_goggles",
            "dock_strongman", "dock_blonde_tablet", "dock_apron", "dock_bob_cap")}}

ITEM = {"id": STAFF_PASS, "name": "Staff Pass", "kind": "key", "description": "Durran's hospital staff pass. Gets Rose through ordinary staff doors; not everywhere.",
        "price_marks": 0, "effect": {}, "usable": False, "icon": "TODO",
        "_notes": "PROPOSED id/name (design/levels/level6_infiltration.md: reconcile with registry). Key item in Rose's roster only. Grants no universal "
                  "clearance: what it opens is decided per door when the hospital is designed. No real-world access details."}


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + '\n')


def main():
    for lvl, dlgs in ((interlude, INT_DLG), (level6, L6_DLG)):
        d = ROOT / 'content/levels' / lvl['id']
        (d / 'dialogue').mkdir(parents=True, exist_ok=True)
        for old in (d / 'dialogue').glob('*.dialogue.json'):
            old.unlink()
        write(d / f"{lvl['id']}.level.json", lvl)
        for x in dlgs:
            write(d / 'dialogue' / f"{x['id']}.dialogue.json", x)
    for id_, (name, role) in NPCS.items():
        write(ROOT / 'content/npcs' / f'{id_}.npc.json', {"id": id_, "name": name, "speaker_id": id_, "role": role, "first_level": "interlude_01_blue_rose",
              "sprites": {"atlas": "haven_dock_cast_atlas", "cell": 160, "anims": f"art/atlases/prototype/atlas_meta.json -> haven_dock_cast.chars.{id_}"},
              "default_dialogue": None, "default_bark": None})
    write(ROOT / 'content/npcs/durran.npc.json', {"id": "durran", "name": "Durran", "speaker_id": "durran",
          "role": "story NPC, voice only (phone). Rose's contact; appearance not established: no sprite, no model",
          "first_level": "interlude_01_blue_rose", "sprites": None, "default_dialogue": None, "default_bark": None})
    write(ROOT / f'content/items/{STAFF_PASS}.item.json', ITEM)
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text())
    fl['flags'] = [f for f in fl['flags'] if not f['id'].startswith(('int_', 'l6_'))] + [{"id": i, "set_in": s, "meaning": m} for i, s, m in FLAGS]
    fp.write_text(json.dumps(fl, indent=2, ensure_ascii=False) + '\n')
    print(f"interlude_01_blue_rose: {len(interlude['rooms'])} rooms, {len(INT_DLG)} dialogue; level6_infiltration: {len(level6['rooms'])} rooms, "
          f"{len(L6_DLG)} dialogues; {len(NPCS) + 1} NPC records, {len(FLAGS)} flags, item {STAFF_PASS}")


if __name__ == '__main__':
    main()
