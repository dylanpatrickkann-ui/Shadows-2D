# Maintenance room (maintenance_room, order 6.2): room on the approved plate, Director cinematics and derived overlays.
# Usage: python tools/layout_maintenance_room.py [--art]
#   --art also rewrites art/rooms/maintenance_room/ from the approved sources (window states masked to the plate's panes, desk
#   papers, telephone cord, shelf cut). The approved sources are never edited.
# Dialogue, flags, objectives and checkpoints are the existing ones: this file only stages them.
# Record, coordinates and edit points: design/levels/maintenance_room/INTEGRATION.md.
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ID = 'maintenance_room'
PKG = 'maintenance_room_2026_12_24'
SRC = f'art/source/{PKG}/'
OUT = f'art/rooms/{ID}/'
KIT, FXK, ENG = 'maintenance_kit_atlas', 'maintenance_kit_atlas', 'haven_engineering_kit_atlas'
K = 220 / 150                              # engine px per JSON px
PX = 5                                     # plate px per engine px (uniform): the desk top meets the seated hands, door and shelf fit a 68 px Evan
PW, PH_, FLOOR = 2048, 768, 590            # plate size; plate y of the wall/floor line
X = lambda px: round(px / PX / K, 3)
Y = lambda py: round(190 + (py - FLOOR) / PX / K, 3)
U = X                                      # a length in plate px
L = lambda e: round(e / K, 3)              # a length in engine px (sprite logical px)

# ------------------------------------------------------------------------------------------------------------- places
DOOR, SHELF, WINDOW, SEAT = 76, 386, 1018, (1632, 620)
PHONE = (1826, 350)                        # centre and top of the wall plate
CALL = (1712, 640)                         # Evan at the phone (staged inside the desk's collider: he steps out before control returns)
OFF_DESK = (1690, 704)
CAB, CAB_DOWN = (1965, 612), (1892, 664)
ALEX = (985, 668)                          # by the window
REACH_A = (150, 652)                       # Alex left of the shelf, reaching right as drawn
REACH_E = (655, 672)                       # Evan right of the shelf, facing it
BIN = (650, 728)
SLOTS = (-54, -12, 30)                      # where the three parts lie inside the tray, plate px from its centre
PARTS = [('part_1', 'eng_brass_gear', 262, 694), ('part_2', 'eng_bearing', 392, 726), ('part_3', 'eng_coupling', 520, 690)]
HAND_E, HAND_A1, HAND_A2, PALM = (24, 55.5), (25.5, 54.5), (27, 55.5), (12, 46)     # drawn hands, logical px from the feet
PANES = [(630, 229, 791, 456), (806, 229, 1234, 456), (1250, 229, 1407, 456)]
MOON = (1118, 266)
PAPER = (1626, 449, 78, 15)                # the plate's own loose sheet lies here


def at(px, py, **k):
    return {"x": X(px), "y": Y(py), **k}


def kit(id_, sprite, px, py, up=0, **k):
    """A kit frame standing (or, for FX, rooted) `up` engine px above the floor point (px, py)."""
    return {"id": id_, "sprite": sprite, "atlas": KIT, "pos": at(px, py), "elev": L(up), "depth_offset": 0, "solid": False, **k}


def cut(id_, image, x, y, w, h, base, order, **k):
    return {"id": id_, "pos": {"x": X(x + w / 2), "y": Y(base)}, "elev": U(base - (y + h)), "depth_offset": 0, "sort_offset": order, "solid": False,
            "composite": {"image": OUT + image, "columns": 1, "rows": 1, "width": U(w), "height": U(h), "smooth": True}, **k}


GX0, GY0, GX1, GY1 = PANES[0][0], PANES[0][1], PANES[2][2], PANES[2][3]
glass = lambda id_, image, order, **k: cut(id_, image, GX0, GY0, GX1 - GX0, GY1 - GY0, 592, order, **k)
paper = lambda id_, n, order, **k: cut(id_, f'paper_{n}.png', *PAPER, 611, order, **k)
fx = lambda id_, sprite, who, hand, order=6, **k: kit(id_, sprite, who[0] + hand[0] * PX * k.pop('dir', 1), who[1], hand[1], sort_offset=order, hidden=True, **k)
CLOCK = kit('clock', 'mr_clock_0412', 1520, 592, (592 - 318) / PX, layer='wall')
props = [
    {"id": "door", "sprite": "component_bin", "atlas": "interior_kit_atlas", "pos": at(DOOR, 600), "solid": False, "hidden": True, "scale": .1, "notes": "anchor only: the door is painted in the plate"},
    {"id": "shelves", "sprite": "component_bin", "atlas": "interior_kit_atlas", "pos": at(SHELF, 600), "solid": False, "hidden": True, "scale": .1, "notes": "anchor only: the shelf is painted in the plate"},
    {"id": "desk", "sprite": "component_bin", "atlas": "interior_kit_atlas", "pos": at(1618, 604), "solid": False, "hidden": True, "scale": .1, "notes": "anchor only: the desk is painted in the plate"},
    glass('window', 'window_clouds.png', 0, **{"if": {"not_flag": "mr_coast_revealed"}}),
    glass('window_coast', 'window_coast.png', 0, **{"if": {"flag": "mr_coast_revealed"}}),
    glass('window_fading', 'window_clouds.png', .1, hidden=True, notes="stand-in on top of the coast while the clouds part"),
    CLOCK,
    kit('phone', 'mr_phone_on', *(PHONE[0], 592), (592 - PHONE[1]) / PX, sort_offset=1, label="Wall phone"),
    kit('phone_off', 'mr_phone_off', *(PHONE[0], 592), (592 - PHONE[1]) / PX, sort_offset=1, hidden=True),
    cut('cord', 'cord_ear.png', 1732, 340, 120, 140, 641, 9, hidden=True, notes="receiver (drawn in Evan's hand) to the wall plate"),
    cut('cord_low', 'cord_low.png', 1732, 340, 120, 140, 641, 9, hidden=True),
    kit('cabinet', 'mr_cabinet_up', *CAB, **{"if": {"not_flag": "mr_cabinet_down"}}),
    kit('cabinet_fallen', 'mr_cabinet_down', *CAB_DOWN, **{"if": {"flag": "mr_cabinet_down"}}),
    kit('cabinet_tipping', 'mr_cabinet_up', *CAB, hidden=True),
    kit('cabinet_landed', 'mr_cabinet_down', *CAB_DOWN, hidden=True),
    cut('shelf_shaking', 'shelf_cut.png', 226, 176, 322, 436, 612, 0, hidden=True),
    {"id": "chair", "sprite": "chair_hoodie_plain", "atlas": "alex_bedroom_hd_atlas", "pos": at(1579, 617), "depth_offset": 0, "solid": False},
    paper('paper', 0, 1), paper('paper_layout', 1, 2, **{"if": {"flag": "mr_stroke_1"}}), paper('paper_detail', 2, 3, **{"if": {"flag": "mr_stroke_2"}}),
    paper('paper_done', 3, 4, **{"if": {"flag": "l_maint_sketch_done"}}),
    paper('live_1', 1, 5, hidden=True), paper('live_2', 2, 5, hidden=True), paper('live_3', 3, 5, hidden=True),
    kit('parts_bin', 'mr_parts_bin', *BIN, sort_offset=-.5, notes="approved open tray (2026-12-24); parts lie between it and its front wall"),
    kit('parts_bin_lip', 'mr_parts_bin_lip', *BIN, sort_offset=.5, notes="the same drawing's front wall")]
for i, (id_, spr, x, y) in enumerate(PARTS, 1):
    props += [{"id": id_, "sprite": spr, "atlas": ENG, "pos": at(x, y), "solid": False, "scale": .28, "if": {"flag": "mr_awakened"}, "tags": ["telekinesis"],
               "telekinesis": {"target": f"bin_slot_{i}", "placement": True, "effects": [{"set_flag": f"mr_part_{i}"}, {"checkpoint": True}]}},
              {"id": f"bin_slot_{i}", "sprite": "component_bin", "atlas": "interior_kit_atlas", "pos": at(BIN[0] + SLOTS[i - 1], BIN[1]), "elev": L(4.4), "depth_offset": 0, "solid": False, "hidden": True, "scale": .1}]
props += [
    fx('lash', 'mr_fx_barb', REACH_A, HAND_A1), fx('grasp', 'mr_fx_grasp', REACH_A, HAND_A2), fx('wisp_shelf', 'mr_fx_wisp', REACH_A, PALM),
    fx('tendril', 'mr_fx_tendril_left', REACH_E, HAND_E, dir=-1), fx('embers', 'mr_fx_embers', (REACH_E[0] - 200, REACH_E[1]), (0, 56))]
TALK_A = (1290, 676)                       # Alex during "we got some real options": left of the cabinet, clear of the desk's chair
props += [fx('wisp_talk', 'mr_fx_wisp', TALK_A, PALM), fx('wisp_window', 'mr_fx_wisp', ALEX, PALM)]
# the string of shadow crosses the room to the cabinet: the approved lash, then the thin tendril carrying on from its tip
CAB_HIT = 330
LASH_A = (CAB[0] - 420, 676)
props += [fx('lash_cabinet', 'mr_fx_barb', LASH_A, HAND_A1), fx('lash_cabinet_far', 'mr_fx_tendril', (LASH_A[0] + 128, LASH_A[1]), HAND_A1)]

# -------------------------------------------------------------------------------------------------------------- room
area = lambda x0, x1, y0=596, y1=766: {"x": X(x0), "y": Y(y0), "w": U(x1 - x0), "h": U(y1 - y0)}
trig = lambda id_, label, ar, cond, effects: {"id": id_, "label": label, "area": ar, "on": "interact", "once": True, "if": cond, "effects": effects}
nf, f_ = lambda x: {"not_flag": x}, lambda x: {"flag": x}
two = lambda a, b: {"all": [f_(f'mr_part_{a}'), f_(f'mr_part_{b}')]}
bark = lambda text: [{"bark": {"speaker": "evan", "text": text}}]
play = lambda c: [{"cinematic": c}]
DESK_A, WIN_A = area(1430, 1780), area(790, 1210)
triggers = [
    trig('mr_clock', 'Check the time', area(1440, 1600), nf('mr_help_done'), bark("4:12 a.m. How long were we out?")),
    trig('mr_shelf_inspect', 'Inspect the shelves', area(228, 560), nf('mr_help_done'), bark("Oil, old paper, spare parts. At least it's quiet in here.")),
    trig('mr_clouds', 'Look outside', area(1212, 1420), nf('mr_help_done'), bark("Nothing but clouds. Nothing to tell us where we are.")),
    trig('mr_help', 'Talk to Alex', WIN_A, nf('mr_help_done'), play('cine_mr_argument')),
    trig('mr_draw', 'Draw the hospital (1/3)', DESK_A, {"all": [f_('mr_help_done'), nf('mr_stroke_1')]}, play('cine_mr_draw_1')),
    trig('mr_draw_2', 'Draw the hospital (2/3)', DESK_A, {"all": [f_('mr_stroke_1'), nf('mr_stroke_2')]}, play('cine_mr_draw_2')),
    trig('mr_draw_3', 'Draw the hospital (3/3)', DESK_A, {"all": [f_('mr_stroke_2'), nf('l_maint_sketch_done')]}, play('cine_mr_draw_3')),
    trig('mr_practice_done', 'Talk to Alex', WIN_A, {"all": [f_('mr_awakened'), {"any": [two(1, 2), two(1, 3), two(2, 3)]}, nf('mr_cabinet_down')]}, play('cine_mr_cabinet')),
    trig('mr_cabinet', 'Fallen file cabinet', area(1700, 2040), {"all": [f_('mr_cabinet_down'), nf('mr_cabinet_seen')]},
         [{"script": [{"say": "mr_cabinet_inspect"}, {"set_flag": "mr_cabinet_seen"}, {"objective": "Use the wall phone."}, {"checkpoint": True}]}]),
    trig('mr_phone', 'Use the wall phone', area(1640, 1860), {"all": [f_('mr_cabinet_seen'), nf('l_maint_voicemail_left')]}, play('cine_mr_privacy')),
    trig('mr_window_chat', 'Talk to Alex', WIN_A, {"all": [f_('l_maint_voicemail_left'), nf('mr_window_chat_done'), nf('mr_land_seen')]}, play('cine_mr_future')),
    trig('mr_window', 'Look out the window', area(790, 1420), {"all": [f_('l_maint_voicemail_left'), f_('mr_window_chat_done'), nf('mr_land_seen')]}, play('cine_mr_land'))]
ZOOM = 3.542
room = {
    "id": "maintenance", "name": "Maintenance room — 4:12 a.m.", "style": {"d": "painted", "grid": [0, 0]}, "size": {"w": X(PW), "h": 360},
    "floor": {"top": 190, "bottom": Y(PH_ - 2), "walk_padding": 3},
    "camera": {"mode": "follow", "zoom": ZOOM, "bounds": {"x": 0, "y": Y(0), "w": X(PW), "h": U(PH_)}, "outside_fill": "#04080c"},
    "painted": {"image": SRC + "01_maintenance_room_background.png", "top": Y(0), "height": U(PH_), "smooth": True},
    "background": [], "spawns": {"start": at(300, 700)}, "props": props,
    "npcs": [
        {"id": "alex", "character": "alex_hospital", "idle_sheet": "alex_maint", "name": "Alex", "pos": at(*ALEX), "facing": "left", "anim": "idle", "idle_lines": ["…"], "if": nf('mr_clothes_given')},
        {"id": "alex_dressed", "character": "alex_companion", "name": "Alex", "pos": at(*ALEX), "facing": "left", "anim": "idle", "if": f_('mr_clothes_given'), "notes": "existing hoodie frames, after Rose hands over the clothes"},
        {"id": "rose", "character": "rose_escape", "name": "Rose", "pos": at(150, 676), "facing": "right", "anim": "idle", "if": f_('mr_land_seen'), "idle_lines": ["We need to move."]}],
    "triggers": triggers, "exits": [],
    "colliders": [{"id": "shelf_base", "x": X(228), "y": 190, "w": U(317), "d": U(22), "h": 24}, {"id": "desk_base", "x": X(1445), "y": 190, "w": U(345), "d": U(28), "h": 22}],
    "hero_sprite": "evan_hospital_walk", "hero_outfit_until": "mr_clothes_given", "hero_scene": "evan_maint",
    "first_magick": {"tether": "mr_fx_tendril", "embers": "mr_fx_embers", "star": "mr_fx_star", "hand": list(HAND_E), "pose": "reach", "focus_pose": "focus", "release": "cine_mr_first_reach"},
    "lighting": {"ambient": "#c2cde2", "soft_edges": True, "influence": {"background": 0, "characters": 1, "props": .55, "foreground": 0}, "sources": [
        {"id": "window_moon", "at": {"x": X(1010), "y": 192, "h": L(30)}, "radius": 96, "color": "#a9cdf2", "intensity": .34, "falloff": "smooth"}]},
    "notes": "Approved plate at 5 px per engine px (uniform). Door, shelf, window frame and desk are the plate's own; their old clinic stand-ins are gone and only "
             "their anchors remain. Overhead light and desk lamp stay off."}

# -------------------------------------------------------------------------------------------------------- cinematics
EV, AL, RO = 'evan_maint', 'alex_maint', 'rose_maint'
P = lambda who, *names, **k: {n: {"atlas": who, "frames": [f'{who}__{n}'], "shadow": not n.startswith('draw_')} for n in names if n != 'neutral'} | ({'neutral': {"atlas": 'evan_hospital_walk', "frames": ['evan_hospital_walk__idle'], "shadow": True}} if 'neutral' in names else {})
hold = lambda s: {"hold": s}
pose = lambda a, p: {"pose": {"actor": a, "pose": p}}
place = lambda a, xy, face, **k: {"place": {"actor": a, **at(*xy), "face": face, **k}}
walk = lambda xy, face=None, speed=62: {"walk": {"actor": "evan", **at(*xy), "speed": speed, **({"face": face} if face else {})}}
prop = lambda id_, v=True: {"prop": {"id": id_, "visible": v}}
gone = lambda id_, t=.45: {"prop_move": {"id": id_, "t": t, "fade_from": 0, "hide": True}}
sfx = lambda s: {"sfx": {"id": s}}
eff = lambda *e: {"effects": list(e)}


def shot(px, zoom=ZOOM, move=0, up=33, fy=.42, **k):
    return {"shot": {"x": X(px), "y": Y(660), "h": L(up), "zoom": zoom, "frame_y": fy, "move": move, **k}}


def alex_walk(*pts, face=None, speed=46, start=None):
    """Alex's integrated hospital walk along a path (NPC moves need the walk animation switched on)."""
    out, cur = [pose('alex', None), eff({"npc_anim": {"id": "alex", "anim": "walk"}})], start
    for q in pts:
        d = math.hypot((q[0] - cur[0]), (q[1] - cur[1])) / PX / K
        out.append({"move": {"actor": "alex", **at(*q), "t": round(d / speed, 2), "ease": "linear", "face": "right" if q[0] > cur[0] else "left"}})
        cur = q
    out.append(eff({"npc_anim": {"id": "alex", "anim": "idle"}}))
    if face:
        out.append({"face": {"actor": "alex", "dir": face}})
    return out


def rattle(big=.55, n=5, still=.05):
    """The painted shelf's contents shiver: a pixel-aligned cut of the plate moves a fraction of a pixel and settles."""
    cx, out = X(226 + 161), [prop('shelf_shaking')]
    for i in range(n):
        out.append({"prop_move": {"id": "shelf_shaking", "x": round(cx + (-1) ** i * big * (1 - i / n), 3), "t": still, "wait": True}})
    return out + [{"prop_move": {"id": "shelf_shaking", "x": cx, "t": still, "wait": True}}, prop('shelf_shaking', False)]


def cine(id_, title, dialogue=None, actors=('evan', 'alex'), **k):
    refs = {'evan': {"ref": "hero"}, 'alex': {"ref": "npc", "npc": "alex"}, 'rose': {"ref": "npc", "npc": "rose"}, 'alex_dressed': {"ref": "npc", "npc": "alex_dressed"}}
    return {"format": "shadows2d.cinematic/1", "id": id_, "title": title, "room": "maintenance", "skippable": True,
            **({"dialogue": dialogue} if dialogue else {}), "actors": {a: refs[a] for a in actors}, **k}


LISTEN = 'neutral'                         # approved neutral hospital stand (supplement, 2026-12-24)
TALK = 'reach_doubt'
AE = (ALEX[0] + 200, 684)                  # Evan facing Alex by the window
argument = cine(
    'cine_mr_argument', 'The help argument', 'mr_help_argument',
    poses={**P(EV, LISTEN, TALK), **P(AL, 'anxious_head', 'argue', 'surprised')},
    intro=[shot(1040), {"parallel": [[walk(AE, 'left')], alex_walk((850, 668), ALEX, start=ALEX, face='right')]}, pose('evan', LISTEN), pose('alex', 'anxious_head'), shot(1085, 4.2, 1.2), hold(.5)],
    cues={"n1": [pose('evan', TALK)], "n2": [pose('alex', 'argue'), pose('evan', LISTEN)], "n3": [pose('evan', TALK)], "n4": [pose('evan', LISTEN)],
          "n5": [pose('alex', 'surprised')], "n6": [pose('evan', TALK)], "n7": [pose('alex', 'anxious_head'), pose('evan', LISTEN)], "n8": [pose('evan', TALK), shot(1085, 4.6, .8)],
          "n9": [pose('alex', 'argue'), pose('evan', LISTEN)], "n10": [pose('evan', TALK)], "n11": [pose('alex', 'argue'), pose('evan', LISTEN)],
          "n12": [pose('evan', TALK)], "n13": [pose('alex', 'surprised'), pose('evan', LISTEN)],
          "n13#2": [pose('alex', None), {"face": {"actor": "alex", "dir": "left"}}],
          "n14": [shot(1085, 4.0, 1.2), *alex_walk((880, 664), start=ALEX, face='left'), pose('alex', 'anxious_head'), hold(.3)]},
    outro=[hold(.6), *alex_walk(ALEX, start=(880, 664), face='left', speed=52)],
    end=[{"set_flag": "mr_help_done"}, {"objective": "Go to the desk and draw."}, {"checkpoint": True}], release=at(*AE, face="right"),
    notes="Alex paces with his integrated hospital walk and breaks off into the approved key poses; Evan keeps to two quiet poses.")

SEATED = lambda p: [place('evan', SEAT, 'right', pose=p)]
FEET = (SEAT[0] - 99, 676)                 # where he stands up to
close = lambda n: eff({"closeup": {"sprite": f"mr_sketch_{n}", "scale": 1.9, "hold": "dialogue"}})
DESK_SHOT = lambda z=4.6, mv=0: shot(1640, z, mv, 40)
scribble = lambda n: [s for _ in range(n) for s in (pose('evan', 'draw_stroke_a'), hold(.34), pose('evan', 'draw_stroke_b'), hold(.34))]
STATES = ['blank', 'layout', 'detail', 'complete']


def drawing(n, title, sit, end, outro):
    a, b = STATES[n - 1], STATES[n]
    return cine(f'cine_mr_draw_{n}', title, f'mr_draw_{n}', actors=('evan', 'alex'), poses=P(EV, 'draw_ready', 'draw_stroke_a', 'draw_stroke_b', 'draw_pause', 'draw_startled', 'draw_rise'), intro=[
        shot(1560), walk(FEET, 'right'), *([shot(1600, 4.2, 1.0)] if sit else []), pose('evan', 'draw_rise'), hold(.28), *SEATED('draw_ready'), DESK_SHOT(4.6, 1.1), hold(.7),
        *scribble(2), prop(f'live_{n}'), *scribble(1)],
        cues={"n0": [close(a), hold(.75), close(b)]}, outro=outro, end=end,
        **({"release": at(*FEET, face="right")} if n < 3 else {}))


stand_up = [eff({"closeup": None}), pose('evan', 'draw_pause'), hold(.8), pose('evan', 'draw_rise'), hold(.3), place('evan', FEET, 'right', pose='draw_rise'), hold(.12)]
draw1 = drawing(1, 'Drawing: outline', True, [{"set_flag": "mr_stroke_1"}, {"objective": "Continue drawing (2/3)."}, {"checkpoint": True}], stand_up)
draw2 = drawing(2, 'Drawing: details', False, [{"set_flag": "mr_stroke_2"}, {"objective": "Finish drawing (3/3)."}, {"checkpoint": True}], stand_up)
draw3 = drawing(3, 'Drawing: memory', False, [{"set_flag": "l_maint_sketch_done"}], [
    eff({"closeup": None}), pose('evan', 'draw_pause'), hold(.9), sfx('shelf_rattle'), pose('evan', 'draw_startled'), {"shake": {"amp": .7, "t": .35}}, hold(.75),
    {"transition": {"cinematic": "cine_mr_discovery", "style": "cut"}}])
draw3['notes'] = "The desk shot holds until the rattle; the cut carries the same seated, startled frame into the next cinematic."
EV_NEAR = (700, 684)
discovery = cine(
    'cine_mr_discovery', 'Alex: first magick', 'mr_magick_demo',
    poses={**P(EV, 'draw_startled', 'draw_rise', 'reach_failed', LISTEN, TALK), **P(AL, 'first_reach', 'surprised', 'deliberate_reach', 'excited_hand', 'argue')},
    intro=[place('alex', REACH_A, 'right', pose='first_reach'), *SEATED('draw_startled'), prop('live_3'), DESK_SHOT(), shot(330, ZOOM, 1.15, wait=True),
           sfx('shadow_lash'), prop('lash'), *rattle(.7, 6), gone('lash', .4), hold(.35)],
    cues={"n1": [pose('alex', 'surprised'), shot(300, 4.3, .8)],
          "n2": [shot(420, ZOOM, .9), place('evan', (980, 690), 'left'), pose('evan', None), walk(EV_NEAR, 'left', 78), pose('evan', TALK)],
          "n3": [pose('evan', LISTEN), pose('alex', 'argue')], "n3#2": [pose('alex', 'surprised')], "n4": [pose('evan', TALK)],
          "n5": [pose('evan', LISTEN), pose('alex', 'deliberate_reach'), hold(.25), prop('grasp'), *rattle(.5, 5), hold(.35), gone('grasp', .6), hold(.3), pose('alex', 'excited_hand'), prop('wisp_shelf')],
          "n6": [prop('wisp_shelf', False), pose('evan', 'reach_failed'), pose('alex', 'surprised'), hold(.9)],
          "n7": [pose('evan', TALK), pose('alex', 'argue')], "n7#2": [pose('alex', 'excited_hand'), prop('wisp_shelf'), pose('evan', LISTEN)]},
    end=[{"set_flag": "l_maint_sketch_done"}, {"set_flag": "mr_coached"}, {"objective": "Hold U to think of the star. Release U to reach."}, {"checkpoint": True}],
    outro=[prop('wisp_shelf', False), {"face": {"actor": "evan", "dir": "right"}}, *alex_walk((420, 730), (720, 740), ALEX, start=REACH_A, face='left', speed=74)],
    release=at(*EV_NEAR, face="left"),
    notes="Evan's failed reach has no effect on purpose.")
first_reach = cine(
    'cine_mr_first_reach', 'Evan reaches', 'mr_first_reach', poses={**P(EV, 'focus_star', 'reach_success', 'reach_shock', TALK), **P(AL, 'surprised', 'argue', 'privacy_release', 'excited_hand')},
    intro=[shot(560, 3.7, .7), pose('evan', 'focus_star'), walk(REACH_E, 'left', 90), pose('evan', 'focus_star'), {"face": {"actor": "alex", "dir": "left"}}, pose('alex', 'privacy_release'), hold(.35),
           pose('evan', 'reach_success'), sfx('shadow_lash'), prop('tendril'), prop('embers'), *rattle(.7, 6), hold(.45), pose('alex', 'excited_hand'), gone('tendril', .5), gone('embers', .7), hold(.3)],
    cues={"n1": [{"face": {"actor": "evan", "dir": "right"}}, pose('evan', 'reach_shock'), pose('alex', 'surprised'), shot(800, 3.7, 1.0), hold(.35)], "n2": [pose('alex', 'argue')], "n3": [pose('evan', TALK), pose('alex', None)], "n4": [pose('alex', 'argue')], "n5": [pose('evan', 'focus_star')]},
    end=[{"set_flag": "awakening_evan"}, {"set_flag": "awakening_alex"}, {"set_flag": "mr_awakened"},
         {"objective": "Approach a loose part and press U to move it into the bin. Place any two."}, {"checkpoint": True}],
    release=at(*REACH_E, face="left"), notes="Started by the engine when U is released (room first_magick.release). Alex watches from the window; facing left he shows his own left-facing drawings (cast `left`).")
TALK_E = (1110, 690)
tip = {"parallel": [
    [{"prop_move": {"id": "cabinet_tipping", "x": X(CAB[0] - 80), "y": Y(CAB[1] + 44), "h": L(-9), "t": .42, "spin": -.25, "ease": "fall", "wait": True}}, prop('cabinet_tipping', False),
     prop('cabinet_landed'), sfx('cabinet_crash'), {"shake": {"amp": 2.2, "t": .4}}, eff({"sparks": {"x": X(CAB_DOWN[0]), "y": Y(CAB_DOWN[1]), "h": 4, "n": 14, "spread": .9, "color": "#5d6a72"}})],
    [hold(.18), gone('lash_cabinet', .4)], [hold(.18), gone('lash_cabinet_far', .4)]]}
cabinet = cine(
    'cine_mr_cabinet', "Nothing's free", 'mr_nothing_free', poses={**P(EV, LISTEN, TALK, 'reach_shock', 'reach_headache'), **P(AL, 'excited_hand', 'argue', 'first_reach', 'surprised')},
    intro=[shot(1200, 3.7), {"parallel": [[walk(TALK_E, 'right')], alex_walk(TALK_A, start=ALEX, face='right')]}, pose('evan', LISTEN), pose('alex', 'excited_hand'), prop('wisp_talk'), hold(.5)],
    cues={"n1": [pose('evan', TALK)], "n2": [pose('evan', LISTEN)], "n3": [prop('wisp_talk', False), pose('alex', 'argue'), pose('evan', TALK)], "n4": [pose('evan', LISTEN)],
          "n5": [prop('cabinet_landed', False), prop('cabinet_fallen', False), prop('cabinet_tipping'), shot(1700, ZOOM, .9),
                 {"move": {"actor": "alex", **at(*LASH_A), "t": .9, "ease": "smooth"}}, pose('alex', 'first_reach'), hold(.25), sfx('shadow_lash'), prop('lash_cabinet'), hold(.08), prop('lash_cabinet_far'), hold(.1), tip, hold(.5)],
          "n6": [pose('alex', 'excited_hand')], "n6#2": [place('evan', (LASH_A[0] - 190, 690), 'right', pose='reach_headache'), shot(1560, 4.0, 1.0)],
          "n7": [pose('evan', 'reach_headache')], "n8": [pose('alex', 'argue')], "n8#2": [pose('alex', 'excited_hand')], "n9": [pose('evan', TALK)], "n10": [pose('evan', LISTEN), pose('alex', 'argue')]},
    end=[{"objective": "Inspect the fallen cabinet."}, {"checkpoint": True}], release=at(LASH_A[0] - 190, 690, face="right"),
    outro=[hold(.2), shot(1300, ZOOM, 1.0), *alex_walk(ALEX, start=LASH_A, face='right', speed=74)],
    notes="mr_cabinet_down is set by the dialogue's own node effect; stand-ins cover the swap until the tip has played.")

WAIT_A = (1360, 672)
OFFHOOK = [prop('phone', False), prop('phone_off'), prop('cord')]
PHONE_SHOT = lambda z=ZOOM, mv=0: shot(1620, z, mv, 38)
PRIV = ['privacy_raise', 'privacy_cover', 'privacy_hold', 'privacy_shrug', 'privacy_look_away', 'privacy_release']
CALLP = ['phone_reach', 'phone_pickup', 'phone_dial', 'phone_listen', 'phone_voicemail', 'phone_return']
privacy = cine(
    'cine_mr_privacy', 'The wall phone', 'mr_phone_choice', poses={**P(EV, LISTEN, TALK, *CALLP), **P(AL, *PRIV)},
    intro=[PHONE_SHOT(), {"parallel": [[walk((CALL[0] - 60, 650), 'left')], alex_walk(WAIT_A, start=ALEX, face='right', speed=60)]}, pose('evan', TALK), hold(.2)],
    cues={"n1": [pose('evan', LISTEN), pose('alex', 'privacy_release')], "n2": [pose('alex', 'privacy_raise'), hold(.5), pose('alex', 'privacy_cover')], "n3": [pose('alex', 'privacy_shrug')],
          "n4": [pose('alex', 'privacy_hold'), {"move": {"actor": "evan", **at(*CALL), "t": .35, "face": "right", "pose": "phone_reach"}}, hold(.45), *OFFHOOK, pose('evan', 'phone_pickup')],
          "n5": [pose('evan', 'phone_listen')], "n6": [pose('evan', 'phone_dial'), hold(.5)]},
    outro=[hold(.5), {"transition": {"cinematic": "cine_mr_voicemail", "style": "cut"}}],
    notes="The receiver is drawn in Evan's hand from phone_pickup on, so only the off-hook wall plate and the cord are props.")
voicemail = cine(
    'cine_mr_voicemail', 'Voicemail to Emera', 'mr_voicemail', poses={**P(EV, *CALLP), **P(AL, *PRIV)},
    intro=[*OFFHOOK, place('alex', WAIT_A, 'right', pose='privacy_hold'), place('evan', CALL, 'right', pose='phone_dial'), PHONE_SHOT(), hold(.3), pose('evan', 'phone_listen'), shot(1690, 4.5, 2.4, 38)],
    cues={"n1": [pose('evan', 'phone_voicemail')], "n2": [pose('evan', 'phone_listen'), pose('alex', 'privacy_look_away')], "n2#2": [pose('evan', 'phone_voicemail'), hold(.4)]},
    outro=[hold(1.0), pose('evan', 'phone_return'), prop('cord', False), prop('cord_low'), hold(.6), prop('cord_low', False), prop('phone_off', False), prop('phone'), pose('evan', 'phone_reach'), sfx('phone_hook'), hold(.45),
           PHONE_SHOT(ZOOM, 1.2), pose('alex', 'privacy_release'), hold(.8), pose('evan', None), {"parallel": [[walk(OFF_DESK, 'left', 50)], alex_walk(ALEX, start=WAIT_A, face='right', speed=60)]}],
    end=[{"set_flag": "l_maint_voicemail_left"}, {"objective": "Talk to Alex by the window."}, {"checkpoint": True}], release=at(*OFF_DESK, face="left"))
future = cine(
    'cine_mr_future', 'The future', 'mr_window', poses={**P(EV, LISTEN, TALK), **P(AL, 'argue', 'excited_hand', 'privacy_release', 'surprised')},
    intro=[shot(1050, 3.8), walk(AE, 'left'), {"face": {"actor": "alex", "dir": "right"}}, pose('alex', 'privacy_release'), pose('evan', TALK), hold(.3)],
    cues={"n1": [pose('evan', LISTEN)], "n3": [shot(1085, 4.3, 2.5), pose('alex', 'argue')], "n4": [pose('evan', TALK), pose('alex', 'privacy_release')], "n5": [pose('evan', LISTEN)],
          "n6": [pose('evan', TALK)], "n7": [pose('evan', LISTEN), pose('alex', 'argue')], "n7#2": [pose('alex', 'excited_hand'), prop('wisp_window'), hold(.5)], "n8": [pose('evan', TALK)],
          "n9": [pose('evan', LISTEN)], "n10": [pose('evan', TALK), gone('wisp_window', .8)], "n11": [pose('evan', LISTEN), pose('alex', 'argue')], "n12": [pose('evan', TALK)], "n13": [pose('evan', LISTEN), pose('alex', 'privacy_release')]},
    end=[{"set_flag": "mr_window_chat_done"}, {"objective": "Look out the window."}, {"checkpoint": True}], release=at(*AE, face="left"))
LAND_A, LAND_E = (905, 668), (1335, 684)   # either side of the coast, so nobody stands in front of it
land = cine(
    'cine_mr_land', 'Land', 'mr_land', poses={**P(EV, LISTEN, TALK), **P(AL, 'surprised', 'first_reach', 'privacy_release')},
    intro=[shot(1100, 3.7), {"parallel": [[walk(LAND_E, 'left')], alex_walk(LAND_A, start=ALEX, face='right')]}, pose('evan', LISTEN), pose('alex', 'privacy_release'), hold(.5), pose('alex', 'surprised'), hold(.3)],
    cues={"n1": [pose('evan', TALK)],
          "n2": [pose('evan', LISTEN), pose('alex', 'first_reach'), {"prop_move": {"id": "window_fading", "t": 3.4, "fade_from": 0, "hide": True}}, {"shot": {"x": X(1120), "y": Y(590), "h": L(46), "zoom": 5.0, "frame_y": .42, "move": 2.6}}, hold(2.6)],
          "n3": []},
    outro=[hold(1.4), shot(1100, 3.7, 1.6, wait=True), {"transition": {"cinematic": "cine_mr_rose", "style": "cut"}}], end=[{"set_flag": "mr_land_seen"}],
    notes="The node effect flips the window to the coast; the clouds stand-in on top fades, so the moon and frame never move.")
ROSE_AT = (690, 684)
rose = cine(
    'cine_mr_rose', 'Time to move', 'mr_rose', actors=('evan', 'alex', 'rose', 'alex_dressed'),
    poses={**P(EV, LISTEN, TALK), **P(AL, 'privacy_release'), **P(RO, 'clothes_hold', 'clothes_present', 'clothes_release', 'clothes_beckon'),
           "clothes_carry": {"atlas": RO, "frames": [f'{RO}__clothes_carry_step_a', f'{RO}__clothes_carry_step_b'], "fps": 3.2, "shadow": True}},
    intro=[place('evan', LAND_E, 'left', pose=LISTEN), place('alex', LAND_A, 'left'), place('rose', (96, 660), 'right', pose='clothes_carry'), shot(1100, 3.7), shot(560, ZOOM, 1.3),
           {"move": {"actor": "rose", **at(*ROSE_AT), "t": 2.6, "ease": "linear", "face": "right"}}, pose('rose', 'clothes_hold'), shot(980, 3.7, .9), hold(.3)],
    cues={"n1": [pose('evan', TALK)], "n2": [pose('evan', LISTEN), pose('rose', 'clothes_present'), hold(.4)],
          "n3": [{"fade": {"to": 1, "duration": .55, "wait": True}}, eff({"set_flag": "mr_clothes_given"}), pose('evan', None), place('alex_dressed', LAND_A, 'left'), pose('rose', 'clothes_release'), hold(.55),
                 {"fade": {"to": 0, "duration": .6, "wait": True}}],
          "n4": [pose('rose', 'clothes_release')]},
    outro=[pose('rose', 'clothes_beckon'), hold(1.1), {"fade": {"to": 1, "duration": .8, "wait": True}}, hold(.05)],
    end=[{"set_flag": "mr_clothes_given"}, {"end_level": "emera_drone_bay"}],
    notes="Rose is the 'rose' NPC, present only after mr_land_seen. The clothes change hands during a short fade: the bundle is drawn in her arms before it and gone after it.")
CINES = [argument, draw1, draw2, draw3, discovery, first_reach, cabinet, privacy, voicemail, future, land, rose]
if any(not c for c in land['cues'].values()):
    land['cues'] = {k: v for k, v in land['cues'].items() if v}

FLAG = ("mr_clothes_given", "Rose has handed over the clothes: both boys are in street clothes (level complete)")


# --------------------------------------------------------------------------------------------------------------- art
def art():
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    d = ROOT / OUT
    d.mkdir(parents=True, exist_ok=True)
    plate = Image.open(ROOT / SRC / '01_maintenance_room_background.png').convert('RGB')
    # window: both strips scaled alike and placed by their own moon on the plate's moon, so nothing but the clouds changes
    w = Image.open(ROOT / SRC / '03_maintenance_window_states.png').convert('RGB')
    s = .541
    gw, gh = GX1 - GX0, GY1 - GY0
    mask = Image.new('L', (gw * 4, gh * 4))
    g = ImageDraw.Draw(mask)
    for x0, y0, x1, y1 in PANES:
        g.rectangle([(x0 - GX0) * 4 + 5, 5, (x1 - GX0) * 4 - 6, (y1 - y0) * 4 - 6], fill=255)
    mask = mask.resize((gw, gh), Image.BOX)
    for name, (y0, y1) in (('window_clouds.png', (0, 485)), ('window_coast.png', (491, 977))):
        st = w.crop((0, y0, w.width, y1))
        a = np.asarray(st.convert('L')).astype(float)
        top = a[:260]
        yy, xx = np.nonzero(top > 200)
        m = (float(np.median(xx)), float(np.median(yy)))
        ox, oy = MOON[0] - GX0 - m[0] * s, MOON[1] - GY0 - m[1] * s
        im = st.resize((round(st.width * s), round(st.height * s)), Image.LANCZOS)
        print(name, 'moon', m, 'offset', round(ox, 1), round(oy, 1), 'covers', im.width + ox - gw, im.height + oy - gh)
        assert ox <= 0 and oy <= 0 and im.width + ox >= gw and im.height + oy >= gh, 'the strip must cover all panes'
        im = im.transform((gw, gh), Image.AFFINE, (1, 0, -ox, 0, 1, -oy), Image.BICUBIC)
        q = np.asarray(im).astype(float)
        lum = q.mean(2, keepdims=True) / 255
        q *= 1 - .24 * np.clip(lum * 2.2, 0, 1) * (lum < .7)      # the plate's moonlit clouds are a little darker; the moon keeps its value
        im = Image.fromarray(q.clip(0, 255).astype('uint8')).convert('RGBA')
        im.putalpha(mask)
        im.save(d / name)
    # the sheet on the desk: each approved drawing state laid flat
    b = Image.open(ROOT / SRC / '04_evan_hospital_sketch_progression.png').convert('RGBA')
    pw, ph, q = PAPER[2] * 4, PAPER[3] * 4, 14 * 4
    for i, (x, y, ww, hh) in enumerate([(54, 41, 668, 443), (813, 41, 669, 443), (54, 541, 668, 443), (814, 541, 668, 443)]):
        c = b.crop((x + 6, y + 6, x + ww - 6, y + hh - 6))
        quad = [(q, 0), (pw - 4, 0), (pw - q, ph), (0, ph)]      # leaning with the desk's perspective
        src = [(0, 0), (c.width, 0), (c.width, c.height), (0, c.height)]
        A = np.array([r for (X_, Y_), (u, v) in zip(quad, src) for r in ([X_, Y_, 1, 0, 0, 0, -u * X_, -u * Y_], [0, 0, 0, X_, Y_, 1, -v * X_, -v * Y_])], float)
        k = np.linalg.solve(A, np.array([t for u in src for t in u], float))
        c = c.resize((c.width, c.height)).transform((pw, ph), Image.PERSPECTIVE, tuple(k), Image.BICUBIC)
        dim = Image.eval(c.convert('RGB'), lambda v: round(v * .82))
        dim.putalpha(c.getchannel('A'))
        dim.save(d / f'paper_{i}.png')
    # telephone cord: beads of the approved cord laid along a hanging curve between receiver and wall plate
    pr = Image.open(ROOT / SRC / '02_maintenance_interactive_props.png').convert('RGBA')
    bead = pr.crop((1287, 778, 1313, 797))
    X0, Y0, CW, CH, z = 1732, 340, 120, 140, 4
    bh = 3.0 * z
    for name, (rx, ry), sag in (('cord_ear.png', (CALL[0] + 6 * PX, CALL[1] - 54 * PX), 46), ('cord_low.png', (CALL[0] + 16 * PX, CALL[1] - 45 * PX), 26)):
        ex, ey = PHONE[0] - 11, PHONE[1] + 50
        pts = [((1 - t) * rx + t * ex, (1 - t) * ry + t * ey + sag * 4 * t * (1 - t)) for t in [i / 400 for i in range(401)]]
        im = Image.new('RGBA', (CW * z, CH * z))
        acc, step = 0, 2.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            acc += math.hypot(bx - ax, by - ay)
            if acc >= step:
                acc -= step
                r = bead.resize((round(bh * 1.35), round(bh)), Image.LANCZOS).rotate(90 - math.degrees(math.atan2(by - ay, bx - ax)), Image.BICUBIC, expand=True)
                im.alpha_composite(r, (round((bx - X0) * z - r.width / 2), round((by - Y0) * z - r.height / 2)))
        im.save(d / name)
    # the shelf with everything on it, cut from the plate, for the rattle
    x, y, ww, hh = 226, 176, 322, 436
    c = plate.crop((x, y, x + ww, y + hh)).convert('RGBA')
    m = Image.new('L', (ww, hh))
    ImageDraw.Draw(m).rectangle([6, 4, ww - 7, hh - 8], fill=255)
    c.putalpha(m.filter(ImageFilter.GaussianBlur(2)))
    c.save(d / 'shelf_cut.png')


def main():
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    if '--art' in sys.argv:
        art()
    G = Guard(__file__)
    d = ROOT / 'content/levels' / ID
    (d / 'cinematics').mkdir(parents=True, exist_ok=True)
    level = json.loads((d / f'{ID}.level.json').read_text(encoding='utf-8'))
    level['notes'] = ("Maintenance-room brief and manuscript Chapter Four, pp. 22-25, on the approved art of 2026-12-24. Built by tools/layout_maintenance_room.py. Ordinary drawing is three "
                      "interactions; two of three parts suffice. No combat or placement Sanity cost. Required future conversation before the land reveal. In-engine art review pending.")
    level['rooms'] = [room]
    G.write(d / f'{ID}.level.json', level, indent=1)
    for c in CINES:
        G.write(d / 'cinematics' / f"{c['id']}.cinematic.json", c, indent=1)
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text(encoding='utf-8'))
    if not any(f['id'] == FLAG[0] for f in fl['flags']):
        i = max(n for n, f in enumerate(fl['flags']) if f['id'].startswith('mr_')) + 1
        fl['flags'].insert(i, {"id": FLAG[0], "set_in": ID, "meaning": FLAG[1]})
        fp.write_text(json.dumps(fl, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    G.finish()
    print(f"{ID}: {len(props)} props, {len(triggers)} triggers, {len(CINES)} cinematics")


if __name__ == '__main__':
    main()
