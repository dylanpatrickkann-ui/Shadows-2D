# Emera's lift ride and Uncle Pai's (emera_lift_restaurant, order 6.35): level, Director cinematics, events and el_* flags.
# Usage: python tools/layout_emera_lift_restaurant.py [--art]
#   --art also rewrites art/rooms/emera_lift_restaurant/ (table foregrounds cut pixel-aligned from the approved plate, and the
#   haze gradient behind the lift scenery, sampled from the approved panorama). The approved sources are never edited.
# Record, coordinates and edit points: design/levels/emera_lift_restaurant/INTEGRATION.md.
#
# Sequence authority: README_CLAUDE.md of the 2026-12-24 handoff (supersedes the 2026-12-01 lift-only handoff). No line of
# dialogue is written here: the voicemail plays content/levels/maintenance_room/dialogue/mr_voicemail (nodes n1, n2).
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ID = 'emera_lift_restaurant'
SRC = 'art/source/emera_lift_restaurant_hd_2026_12_24/'
OUT = f'art/rooms/{ID}/'
K = 220 / 150                              # engine px per JSON px
J = lambda e: round(e / K, 3)
CAST, LK, PK = 'emera_lift', 'emera_lift_kit_atlas', 'uncle_pai_kit_atlas'

# ----------------------------------------------------------------------------------------------------------------- lift
# Everything is measured on the approved 1672x941 staging previews. S: engine px per preview px, so that Emera stands 64
# engine px tall as in the previews. hb: engine px above the bottom of the view.
S = .2246
W, H = 1672 * S, 941 * S
UP = 725 * S                               # the platform's back edge is the floor line
Y0 = 190 + (H - UP) / K                    # JSON y of the bottom of the view
RAMP, CRUISE, SETTLE = 3.0, 13.5, 11.0     # s: gather speed, steady climb, slow to a crawl beside the farm
EFF = RAMP / 2 + CRUISE + SETTLE / 2       # a layer at cruise speed v travels v * EFF in all
# world stack (bottom of the view = 0 at the start): deck A, girder, deck B (mirrored), girder, deck C, floor divider, farm
DECK = [0, 185, 370]
GIRDER = [174, 359]
DIVIDER, FARM = 553, 566
V_WORLD = FARM / EFF                       # the farm floor meets the bottom of the view as the lift settles
V_SHAFT, V_FAR = V_WORLD * 2.2, 2.6
props, moves = [], []                      # moves: (prop id, hb at the start, cruise speed)


def lp(id_, sprite, x, hb, v=None, **k):
    props.append({"id": id_, "sprite": sprite, "atlas": LK, "layer": "wall", "pos": {"x": J(x), "y": round(Y0, 3)}, "elev": J(hb), "solid": False, **k})
    if v:
        moves.append((id_, hb, v))


def plate(id_, image, x, hb, w, h, v=None, **k):
    props.append({"id": id_, "layer": "wall", "pos": {"x": J(x), "y": round(Y0, 3)}, "elev": J(hb), "depth_offset": 0, "solid": False,
                  "composite": {"image": SRC + image, "columns": 1, "rows": 1, "width": J(w), "height": J(h), "smooth": True, **k}})
    if v:
        moves.append((id_, hb, v))


P = lambda px: px * S                      # preview px -> engine px
PH = lambda py: (941 - py) * S             # preview y -> hb inside a plate standing at 0
HAZE = {"color": "#2b3560", "amount": .34, "smooth": True}
FHAZE = {"color": "#8a7a4a", "amount": .16, "smooth": True}

plate('far_city', 'industrial_far_panorama.png', W / 2, 104, 391, 487 * 391 / 2172, V_FAR, crop=[0, 36, 2172, 487])
FIG = [  # deck, sprite, plate x, plate y of the feet (gaps between the painted machines)
    (0, 'el_worker_clipboard', 1318, 441), (0, 'el_mech_maint', 520, 793), (0, 'el_mech_lift_drone', 1215, 345),
    (1, 'el_mech_porter', 1318, 441), (1, 'el_worker_tools', 1590, 793), (1, 'el_mech_lift_drone', 1000, 640),
    (2, 'el_worker_stand', 1318, 441), (2, 'el_mech_porter', 520, 793), (2, 'el_mech_lift_drone', 1140, 330)]
for i, hb in enumerate(DECK):
    fl = i == 1
    plate(f'deck_{i}', 'industrial_processing_midground.png', W / 2, hb, W, H, V_WORLD, **({"flip_x": True} if fl else {}))
    for n, (d, spr, x, y) in enumerate(FIG):
        if d == i:
            lp(f'deck_{i}_fig_{n}', spr, P(1672 - x if fl else x), hb + PH(y), V_WORLD, haze=HAZE)
for i, hb in enumerate(GIRDER):
    for n, x in enumerate((W / 2 - 126, W / 2 + 126, W / 2)):
        lp(f'girder_{i}_{n}', 'el_girder', x, hb, V_WORLD)
plate('farm', 'farm_clean_background.png', W / 2, FARM, W, H, V_WORLD)
for n, x in enumerate((612, 1165)):
    lp(f'sun_{n}', 'el_sun_on', P(x), FARM + PH(218), V_WORLD)
lp('farm_mech_water', 'el_mech_water', P(502), FARM + PH(537), V_WORLD, haze=FHAZE)
lp('farm_mech_prune', 'el_mech_prune', P(1322), FARM + PH(590), V_WORLD, haze=FHAZE)
# the mechanical floor between industry and farms: braces, a double girder and bolted plates over the seam
for n, x in enumerate((52, 146, 240, 334)):
    lp(f'divider_brace_l{n}', 'el_brace_left', x - 13, DIVIDER - 20, V_WORLD)
    lp(f'divider_brace_r{n}', 'el_brace_right', x + 13, DIVIDER - 20, V_WORLD)
for n, x in enumerate((W / 2 - 126, W / 2 + 126, W / 2)):
    lp(f'divider_low_{n}', 'el_girder', x, DIVIDER - 5, V_WORLD)
    lp(f'divider_top_{n}', 'el_girder', x, DIVIDER + 6, V_WORLD)
for n, x in enumerate((82, 188, 294)):
    lp(f'divider_plate_{n}', 'el_plate', x, DIVIDER, V_WORLD)
# the shaft itself, nearest and fastest: cross girders, guide rails with the cable, lamps bolted to the rails
SEG = 172.0
NSEG = int((V_SHAFT * EFF + H) / SEG) + 2
for i in range(NSEG):
    hb = -20 + i * SEG
    if i % 2:
        for n, x in enumerate((W / 2 - 126, W / 2 + 126, W / 2)):
            lp(f'shaft_beam_{i}_{n}', 'el_girder', x, hb + 90, V_SHAFT)
    lp(f'rail_l{i}', 'el_rail_left', 26, hb, V_SHAFT)
    lp(f'rail_r{i}', 'el_rail_right', W - 26, hb, V_SHAFT)
    if i % 2 == 0:
        lp(f'lamp_l{i}', 'el_lamp_on', 45, hb + 112, V_SHAFT)
        lp(f'lamp_r{i}', 'el_lamp_on_right', W - 45, hb + 112, V_SHAFT)
# the carriage never moves
lp('carriage', 'el_carriage', P(855), -1.6)
lp('panel', 'el_panel', P(268), PH(648))
lp('gate_left', 'el_gate_left', P(150), PH(818))
lp('gate_right', 'el_gate_right', P(1560), PH(818))
EM = {"x": J(P(605)), "y": round(190 + P(770 - 725) / K, 3)}


def climb(phase):
    """One Director clip per phase of the climb: a lane per scenery prop (a sequence would be counted as one move after
    another). The carriage and Emera have none."""
    out = []
    for id_, hb, v in moves:
        d0, d1, d2 = v * RAMP / 2, v * (RAMP / 2 + CRUISE), v * EFF
        h, t, ease = {'ramp': (hb - d0, RAMP, 'fall'), 'cruise': (hb - d1, CRUISE, None), 'settle': (hb - d2, SETTLE, 'out')}[phase]
        out.append({"prop_move": {"id": id_, "h": J(h), "t": t, "wait": True, **({"ease": ease} if ease else {})}})
    return {"parallel": [[m] for m in out]}


def phone(screen, items, right=930, top=92, h=330):
    """The approved HD phone (up_phone_lit) with a UI-001 screen inside its glass. Glass corners measured on the kit frame."""
    k = h / 451
    x0, y0 = right - 227 * k, top
    q = [[58, 40], [199, 54], [217, 384], [75, 397]]
    return {"effects": [{"phone": {"frame": "up_phone_lit", "frame_rect": [round(x0, 1), y0, round(227 * k, 1), h],
                                   "quad": [[round(x0 + a * k, 1), round(y0 + b * k, 1)] for a, b in q], "screen": screen, "items": items}}]}


PHONE_OFF = {"effects": [{"phone": None}]}
T = lambda text, x, y, size=20, **k: {"text": text, "x": x, "y": y, "size": size, **k}
I = lambda sprite, x, y, h, **k: {"sprite": sprite, "x": x, "y": y, "h": h, **k}
STATUS = lambda t: [T(t, 60, 80, 20, align='center')]
clip = lambda id_, at, step, dur=None, **k: {"id": id_, "at": at, **({"dur": dur} if dur else {}), "step": step, **k}
pose = lambda p: {"pose": {"actor": "emera", "pose": p}}
shot = lambda x, y, h, z, move=0, fy=.5, **k: {"shot": {"x": x, "y": y, "h": h, "zoom": z, "frame_y": fy, "move": move, **k}}
POSES = lambda names: {n: {"atlas": CAST, "frames": [f'{CAST}__{n}'], "shadow": n.startswith(('phone', 'go'))} for n in names}

LIFTZ = 2.575
wide = lambda mv=0: shot(J(W / 2), 190, J(UP - H / 2), LIFTZ, mv)
near = lambda mv=0: shot(J(P(700)), EM["y"], 27, 4.1, mv, .5)
BUZZ = 17.0
ascent = {
    "format": "shadows2d.cinematic/1", "id": "cine_el_ascent", "title": "The lift: industry to farms", "room": "lift_shaft",
    "skippable": True, "actors": {"emera": {"ref": "hero"}},
    "poses": POSES(['phone_reach', 'phone_take', 'phone_read', 'phone_look_up', 'phone_dismiss', 'phone_lower']),
    "timeline": {"tracks": [
        {"id": "open", "kind": "transitions", "clips": [clip('open', 0, {"fade": {"to": 0, "duration": 1.4}}, 1.4),
            clip('to_restaurant', BUZZ + 12.8, {"transition": {"room": "uncle_pai", "spawn": "door", "cinematic": "cine_el_arrival",
                                                                "style": "fade", "fade": 1.3, "hold": .5, "fade_in": 1.1}})]},
        {"id": "camera", "kind": "camera", "clips": [
            clip('wide', 0, wide()),
            clip('push_in', BUZZ + .5, near(1.6), 1.6), clip('pull_back', BUZZ + 8.8, wide(2.4), 2.4)]},
        {"id": "emera", "kind": "actor", "clips": [
            clip('stand', 0, {"place": {"actor": "emera", **EM, "face": "right"}}),
            clip('reach', BUZZ + .5, pose('phone_reach'), .7), clip('take', BUZZ + 1.2, pose('phone_take'), .8),
            clip('read', BUZZ + 2.0, pose('phone_read'), 2.8), clip('look_up', BUZZ + 4.8, pose('phone_look_up'), 1.5),
            clip('dismiss', BUZZ + 6.3, pose('phone_dismiss'), 1.1), clip('lower', BUZZ + 7.4, pose('phone_lower'), 3.2)]},
        {"id": "sound", "kind": "audio", "clips": [clip('buzz', BUZZ, {"sfx": {"id": "phone_buzz"}})]},
        {"id": "phone", "kind": "gameplay", "clips": [
            clip('notice', BUZZ + 2.3, phone('ui_screen_lock', [
                T('4:48', 150, 150, 58, align='center', head=True), I('ui_missed_call', 62, 268, 44, at=.3),
                T('Evan', 96, 262, 23, at=.3), T('New voicemail', 96, 287, 18, color='#8fe6e2', at=.3)]), 4.6),
            clip('away', BUZZ + 7.0, PHONE_OFF)]},
        {"id": "climb", "kind": "props", "clips": [
            clip('gather', 0, climb('ramp'), RAMP), clip('cruise', RAMP, climb('cruise'), CRUISE),
            clip('settle', RAMP + CRUISE, climb('settle'), SETTLE)]},
        {"id": "light", "kind": "lighting", "clips": [
            clip('sunlight', 13.0, {"lighting": {"ambient": "#fff1d6", "t": 6}}, 6)]}]},
    "end": [{"set_flag": "el_lift_done"}],
    "notes": "The carriage and Emera are still in camera space; every scenery prop translates down (climb: gather, cruise, settle). "
             "She reads the notification and puts it away: the message is not played here. No lines, no player input.",
}

# ---------------------------------------------------------------------------------------------------------- Uncle Pai's
# Plate 1774x887 at 5 plate px per engine px: chair seats, table tops and the door agree with a 64 px Emera. Floor line y 560.
X = lambda px: round(px / 5 / K, 3)
Y = lambda py: round(190 + (py - 560) / 5 / K, 3)
U = lambda px: round(px / 5 / K, 3)        # a length
PW, PHT = 1774, 887
BASE = 574                                 # the booth table's foot


def table_prop(id_, spr, x, y, order, **k):
    """Something standing on the booth table: x, y = plate px of its base; order = paint order above the table foreground."""
    return {"id": id_, "sprite": spr, "atlas": PK, "pos": {"x": X(x), "y": Y(BASE)}, "elev": U(BASE - y), "depth_offset": 0,
            "sort_offset": round(4 + order * .1, 1), "solid": False, "hidden": True, **k}


def cut(id_, image, x, y, w, h, base, order):
    return {"id": id_, "pos": {"x": X(x + w / 2), "y": Y(base)}, "elev": U(base - (y + h)), "depth_offset": 0, "sort_offset": order, "solid": False,
            "composite": {"image": OUT + image, "columns": 1, "rows": 1, "width": U(w), "height": U(h), "smooth": True},
            "notes": "pixel-aligned foreground cut of the approved plate, so seated people are behind the table; nothing is drawn twice at another place"}


BOOTH = dict(x=1140, y=440, w=184, h=138)
FRONT = dict(x=715, y=500, w=236, h=170)
SEAT = {"x": X(1121), "y": Y(585)}         # her planted boots; the drawn hip then rests on the left booth seat
BOWL = (1219, 460)
SET = {'table_napkin': True, 'table_teapot': True, 'table_cup': True}
restaurant = {
    "id": "uncle_pai", "name": "Uncle Pai's", "size": {"w": X(PW), "h": 360}, "style": {"d": "painted", "grid": [1, 0]}, "hero_sprite": "emera_illustrated",
    "floor": {"top": 190, "bottom": Y(PHT), "walk_padding": 3},
    "camera": {"mode": "follow", "zoom": 3.1, "bounds": {"x": 0, "y": Y(0), "w": X(PW), "h": U(PHT)}, "outside_fill": "#0a0705"},
    "painted": {"image": SRC + "uncle_pai_restaurant_plate.png", "top": Y(0), "height": U(PHT), "smooth": True},
    "background": [], "spawns": {"door": {"x": X(1672), "y": Y(706)}, "booth": {"x": X(1140), "y": Y(650)}},
    "props": [
        cut('booth_table_fg', 'booth_table_foreground.png', **BOOTH, base=BASE, order=4),
        cut('front_table_fg', 'front_table_foreground.png', **FRONT, base=665, order=6),
        table_prop('table_napkin', 'up_napkin', 1174, 467, 1), table_prop('utensils', 'up_utensils', 1174, 468, 2), table_prop('chopsticks', 'up_chopsticks', 1174, 458.4, 2),
        table_prop('table_teapot', 'up_teapot', 1288, 459, 1), table_prop('table_cup', 'up_cup', 1268, 466, 3),
        table_prop('bowl_empty', 'up_bowl_empty', *BOWL, 4), table_prop('bowl_half', 'up_bowl_half', *BOWL, 5), table_prop('bowl_full', 'up_bowl_full', *BOWL, 6),
        {"id": "backpack", "sprite": "up_backpack", "atlas": PK, "pos": {"x": X(1030), "y": Y(604)}, "depth_offset": 0, "solid": False, "hidden": True,
         "notes": "beside her, on the floor against the booth; hidden the moment it is in her hand (go_take_bag)"}],
    "npcs": [
        {"id": "pai_cook", "character": "food_cart_cook", "name": "Cook", "pos": {"x": X(484), "y": Y(604)}, "facing": "right", "clip_below": Y(451)},
        {"id": "pai_reader", "character": "passenger_newspaper", "name": "Patron", "pos": {"x": X(912), "y": Y(674)}, "facing": "left", "scale": 1.1},
        {"id": "pai_phone", "character": "passenger_phone", "name": "Patron", "pos": {"x": X(766), "y": Y(676)}, "facing": "right", "scale": 1.1}],
    "exits": [], "colliders": [
        {"id": "counter", "x": 0, "y": 190, "w": X(625), "d": U(85), "h": 30}, {"id": "front_table", "x": X(665), "y": Y(575), "w": U(340), "d": U(110), "h": 20},
        {"id": "booth", "x": X(1005), "y": 190, "w": U(445), "d": U(25), "h": 20}, {"id": "right_table", "x": X(1285), "y": Y(600), "w": U(280), "d": U(92), "h": 20}],
    "triggers": [{"id": "booth_fallback", "area": {"x": X(1010), "y": Y(585), "w": U(270), "h": U(110)}, "on": "interact", "once": False, "label": "Sit down",
                  "if": {"not_flag": "el_message_heard"}, "effects": [{"cinematic": "cine_el_meal"}]},
                 {"id": "door_fallback", "area": {"x": X(1580), "y": Y(640), "w": U(180), "h": U(110)}, "on": "interact", "once": False, "label": "Leave",
                  "if": {"flag": "el_message_heard"}, "effects": [{"end_level": "skyway_bar"}]}],
    "lighting": {"ambient": "#d8c4b0", "influence": {"background": 0, "characters": 1, "props": .5, "foreground": 0}, "sources": [
        {"id": "booth_lamps", "at": {"x": X(1240), "y": 192, "h": 60}, "radius": 90, "color": "#ffca8a", "intensity": .34},
        {"id": "counter_lamps", "at": {"x": X(360), "y": 192, "h": 60}, "radius": 80, "color": "#ffc27a", "intensity": .34},
        {"id": "door_lamp", "at": {"x": X(1665), "y": 192, "h": 70}, "radius": 70, "color": "#ffca8a", "intensity": .34}]},
    "notes": "About 5 a.m., quiet: one cook, two patrons (existing cast). The plate's own booth, tables and chairs are the furniture; "
             "the modular furniture of the handoff board is not placed. Fallback triggers only matter if a cinematic is ever aborted.",
}
prop = lambda id_, v=True: {"prop": {"id": id_, "visible": v}}
laid = lambda bowl, bag=True: [prop(i) for i in SET] + [prop('utensils'), prop(bowl)] + ([prop('backpack')] if bag else [])
place = lambda p, **k: {"place": {"actor": "emera", **SEAT, "h": 0, "pose": p, "face": "right", **k}}
BOOTH_SHOT = dict(x=X(1165), y=Y(585), h=25)
booth_shot = lambda z, mv=0, dx=0: shot(BOOTH_SHOT['x'] + dx, BOOTH_SHOT['y'], BOOTH_SHOT['h'], z, mv, .47)

arrival = {
    "format": "shadows2d.cinematic/1", "id": "cine_el_arrival", "title": "Uncle Pai's: arrival", "room": "uncle_pai", "skippable": True,
    "actors": {"emera": {"ref": "hero"}}, "poses": {},
    "intro": [
        {"effects": [{"checkpoint": True}, {"set_flag": "el_arrived"}]},
        {"place": {"actor": "emera", "x": X(1672), "y": Y(706), "face": "left"}},
        shot(X(1350), Y(560), 20, 3.1, 0, .5), {"hold": .5},
        {"parallel": [
            [{"walk": {"actor": "emera", "x": X(1560), "y": Y(730), "speed": 62}}, {"walk": {"actor": "emera", "x": X(1170), "y": Y(728), "speed": 62}},
             {"walk": {"actor": "emera", "x": X(1138), "y": Y(650), "speed": 55, "face": "right"}}],
            [{"hold": .3}, shot(X(1000), Y(560), 20, 3.1, 4.0, .5, wait=True)]]},
        {"hold": .35}],
    "outro": [{"transition": {"cinematic": "cine_el_meal", "style": "dissolve", "fade": 1.1, "fade_in": 1.1}}],
    "notes": "Existing HD walk cycle (emera_illustrated, backpack on). The dissolve carries the order and the wait.",
}
spoon = lambda first=.6: [prop('utensils', False), prop('chopsticks'), pose('eat_dip'), {"hold": first}, pose('eat_raise'), {"hold": .5}, pose('eat_sip'), {"hold": .85}, pose('eat_swallow'), {"hold": .65}]
fade_bowl = lambda a, b: [prop(b), {"prop_move": {"id": a, "t": 1.0, "fade_from": 0, "hide": True}}]
meal = {
    "format": "shadows2d.cinematic/1", "id": "cine_el_meal", "title": "Uncle Pai's: soup, then the voicemail", "room": "uncle_pai", "skippable": True,
    "dialogue": "mr_voicemail", "start_node": "n1", "portraits": False,
    "actors": {"emera": {"ref": "hero"}},
    "poses": POSES(['eat_idle', 'eat_dip', 'eat_raise', 'eat_sip', 'eat_swallow', 'eat_rest', 'vm_reach', 'vm_read', 'vm_listen', 'vm_worry', 'vm_alarm', 'vm_lower']),
    "intro": [
        {"effects": [{"set_flag": "el_arrived"}]}, *laid('bowl_full'), place('eat_idle'), booth_shot(3.5), {"hold": 1.5}, booth_shot(4.3, 9),
        {"marker": "soup"}, *spoon(), *spoon(.5), *fade_bowl('bowl_full', 'bowl_half'),
        *spoon(.55), *fade_bowl('bowl_half', 'bowl_empty'), *spoon(.5),
        prop('chopsticks', False), prop('utensils'), pose('eat_idle'), {"hold": 1.5},
        {"marker": "voicemail"}, pose('vm_reach'), {"hold": 1.0}, pose('vm_read'), {"hold": .5},
        phone('ui_screen_voicemail', [
            T('VOICEMAIL', 150, 76, 21, align='center', head=True), T('Evan', 134, 150, 21), T('New', 134, 168, 14, color='#8fe6e2'),
            I('ui_play', 49, 242, 34, at=.9)]),
        {"hold": 2.6}, PHONE_OFF, pose('vm_listen'), booth_shot(5.0, 7, -4), {"hold": 1.1}],
    "cues": {
        "n1#2": [{"hold": .5}],
        "n2": [pose('vm_worry'), {"hold": .9}],
        "n2#2": [pose('vm_alarm'), {"hold": 1.1}]},
    "outro": [{"hold": 1.6}, pose('vm_lower'), {"hold": 2.4}, {"transition": {"cinematic": "cine_el_departure", "style": "cut"}}],
    "end": [{"set_flag": "el_message_heard"}],
    "notes": "The spoon is drawn into her hand, so the place setting shows chopsticks only while she holds it. Bowl states share one canvas and "
             "cross-fade. The message is the maintenance room's own dialogue from node n1 (n0 is the caller's side). No synthetic audio.",
}
departure = {
    "format": "shadows2d.cinematic/1", "id": "cine_el_departure", "title": "Uncle Pai's: she leaves", "room": "uncle_pai", "skippable": True,
    "actors": {"emera": {"ref": "hero"}}, "poses": POSES(['vm_lower', 'go_rise', 'go_take_bag', 'go_shoulder', 'go_adjust', 'go_step']),
    "intro": [
        *laid('bowl_empty'), place('vm_lower'), booth_shot(5.0, 0, -4), {"hold": .35},
        booth_shot(3.7, 1.3),
        {"move": {"actor": "emera", "x": X(1128), "y": Y(618), "t": .4, "pose": "go_rise"}}, {"hold": .55},
        prop('backpack', False), pose('go_take_bag'), {"hold": .7}, pose('go_shoulder'), {"hold": .6}, pose('go_adjust'), {"hold": .5},
        {"move": {"actor": "emera", "x": X(1150), "y": Y(655), "t": .22, "pose": "go_step", "ease": "linear"}}, pose(None),
        {"parallel": [
            [{"walk": {"actor": "emera", "x": X(1205), "y": Y(726), "speed": 100}}, {"walk": {"actor": "emera", "x": X(1575), "y": Y(728), "speed": 104}},
             {"walk": {"actor": "emera", "x": X(1690), "y": Y(700), "speed": 100, "face": "right"}}],
            [shot(X(1430), Y(560), 20, 3.1, 2.6, .5), {"hold": .75}, {"fade": {"to": 1, "duration": .9, "wait": True}}]]},
        {"hold": .25}],
    "end": [{"set_flag": "el_message_heard"}, {"set_flag": "el_left_restaurant"}, {"end_level": "skyway_bar"}],
    "notes": "Starts on the exact last frame of the meal (phone lowered), so the handoff's first departure cell (phone at her ear) is not used. "
             "The standalone backpack disappears on the frame it is drawn in her hand. The cut to the bar is a change of point of view.",
}
lift = {
    "id": "lift_shaft", "name": "Service lift", "size": {"w": J(W), "h": 360}, "style": {"d": "painted", "grid": [0, 0]}, "hero_sprite": "emera_illustrated",
    "floor": {"top": 190, "bottom": J(18) + 190, "walk_padding": 2},
    "camera": {"mode": "fixed", "zoom": LIFTZ, "bounds": {"x": 0, "y": round(190 - UP / K, 3), "w": J(W), "h": J(H)}, "outside_fill": "#0b1024"},
    "painted": {"image": OUT + "lift_backdrop.png", "top": round(190 - UP / K, 3), "height": J(H), "smooth": True},
    "background": [], "spawns": {"start": EM}, "props": props, "npcs": [], "exits": [],
    "colliders": [{"id": "gate_l", "x": 0, "y": 190, "w": J(P(230)), "d": 40, "h": 30}, {"id": "gate_r", "x": J(P(1500)), "y": 190, "w": J(P(172)), "d": 40, "h": 30}],
    "triggers": [{"id": "lift_fallback", "area": {"x": J(P(300)), "y": 190, "w": J(P(1100)), "h": 20}, "on": "interact", "once": False, "label": "Ride the lift", "effects": [{"cinematic": "cine_el_ascent"}]}],
    "lighting": {"ambient": "#b3bfe8", "influence": {"background": .55, "characters": 1, "props": 1, "foreground": 0}, "sources": [
        {"id": "panel_glow", "at": {"x": J(P(275)), "y": 192, "h": J(PH(560) - (H - UP))}, "radius": 34, "color": "#ffb45a", "intensity": .3}]},
    "notes": "Kit and plates of the approved lift handoff. Paint order (props are wall layer, in list order): far city, decks with a few workers and "
             "mechs, girders, farm and suns, floor divider, shaft rails and beams, carriage. Emera draws in front of all of it.",
}
level = {
    "format": "shadows2d.level/1", "id": ID, "title": "Haven: the lift and Uncle Pai's", "order": "6.35", "status": "draft",
    "summary": "After her shift Emera rides the lift up past the docking and processing decks to the farms, sees that Evan left a voicemail and saves it for "
               "later; over soup at Uncle Pai's she finally plays it, and leaves in a hurry.",
    "goal": "Ride up and get breakfast.",
    "player": {"party": ["emera"], "roster": "emera", "start_room": "lift_shaft", "start_spawn": "start", "hud": False, "disabled": ["attack", "offense", "board", "dash", "powers"]},
    "end": {"title": "Emera goes looking for Evan", "text": "Next: the Skyway Bar."},
    "notes": "Built by tools/layout_emera_lift_restaurant.py. Chapter 4 [C] beats, staged after the author's 2026-12-24 handoff. Scripted and skippable; no new lines.",
    "rooms": [lift, restaurant]}
EVENTS = [
    {"format": "shadows2d.event/1", "id": "el_ride", "on": {"room_enter": {"room": "lift_shaft"}}, "if": {"not_flag": "el_lift_done"}, "once": False,
     "steps": [{"play": {"cinematic": "cine_el_ascent"}}], "notes": "New game entry, hand-over from the bay, or a reload before the restaurant."},
    {"format": "shadows2d.event/1", "id": "el_resume_restaurant", "on": {"room_enter": {"room": "uncle_pai"}}, "if": {"all": [{"flag": "el_lift_done"}, {"not_flag": "el_arrived"}]}, "once": False,
     "steps": [{"play": {"cinematic": "cine_el_arrival"}}],
     "notes": "Only a reload of the restaurant checkpoint: in play the lift's transition starts the arrival itself, which sets el_arrived after saving."}]
FLAGS = [("el_lift_done", "Emera rode the lift past the farms and saw Evan's voicemail notification (not played)"),
         ("el_arrived", "Emera walked into Uncle Pai's (set after the restaurant checkpoint, so a reload replays the arrival)"),
         ("el_message_heard", "Emera heard Evan's voicemail after her soup"),
         ("el_left_restaurant", "Emera left Uncle Pai's to look for Evan (level complete)")]


def art():
    from PIL import Image, ImageDraw
    d = ROOT / OUT
    d.mkdir(parents=True, exist_ok=True)
    src = Image.open(ROOT / SRC / 'uncle_pai_restaurant_plate.png').convert('RGB')
    shapes = {  # plate px, outlines of the painted tables
        'booth_table_foreground.png': (BOOTH, [[(1146, 458.5), (1162.5, 445.5), (1296, 445.5), (1318, 458.5), (1318, 470), (1146, 470)], [(1222, 466), (1241.5, 466), (1241.5, 556), (1222, 556)],
                                               [(1219, 554), (1245.5, 554), (1245.5, 567), (1219, 567)], [(1193.5, 571), (1203, 565.5), (1220, 563), (1245, 563), (1262, 565), (1273, 571), (1273, 578), (1262, 581), (1205, 581), (1193.5, 578)]]),
        'front_table_foreground.png': (FRONT, [[(719, 519), (765, 512.5), (830, 508), (878, 510.5), (945, 522.5), (945, 537), (906, 543.5), (765, 543.5), (719, 531)], [(822, 540), (846, 540), (846, 648), (822, 648)],
                                               [(793, 656), (803, 649), (823, 645), (847, 645), (866, 649), (873, 655), (873, 661), (850, 666.5), (815, 666.5), (793, 661)]])}
    for name, (b, polys) in shapes.items():
        q = 8
        m = Image.new('L', (b['w'] * q, b['h'] * q))
        g = ImageDraw.Draw(m)
        for pl in polys:
            g.polygon([((x - b['x']) * q, (y - b['y']) * q) for x, y in pl], fill=255)
        im = src.crop((b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h'])).convert('RGBA')
        im.putalpha(m.resize((b['w'], b['h']), Image.BOX))
        im.save(d / name)
    pan = Image.open(ROOT / SRC / 'industrial_far_panorama.png').convert('RGB').resize((1, 523), Image.BOX)
    top, low = pan.getpixel((0, 40)), pan.getpixel((0, 515))
    w, h = 376, 212
    g = Image.new('RGB', (1, h))
    for y in range(h):
        u = min(1, y / (h * .55))
        g.putpixel((0, y), tuple(round(a + (c - a) * u) for a, c in zip(top, low)))
    g.resize((w, h)).save(d / 'lift_backdrop.png')


G = None


def main():
    global G
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    if '--art' in sys.argv:
        art()
    G = Guard(__file__)
    d = ROOT / 'content/levels' / ID
    for sub in ('cinematics', 'events'):
        (d / sub).mkdir(parents=True, exist_ok=True)
    G.write(d / f'{ID}.level.json', level, indent=1)
    for c in (ascent, arrival, meal, departure):
        G.write(d / 'cinematics' / f"{c['id']}.cinematic.json", c, indent=1)
    for e in EVENTS:
        G.write(d / 'events' / f"{e['id']}.event.json", e, indent=1)
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text(encoding='utf-8'))
    fl['flags'] = [f for f in fl['flags'] if not f['id'].startswith('el_')] + [{"id": i, "set_in": ID, "meaning": m} for i, m in FLAGS]
    G.write(fp, fl, indent=2, owns=lambda k: k.startswith('flag:el_'))
    G.finish()
    print(f"{ID}: 2 rooms, {len(props)} lift props ({len(moves)} moving), 4 cinematics, {len(EVENTS)} events, {len(FLAGS)} flags")


if __name__ == '__main__':
    main()
