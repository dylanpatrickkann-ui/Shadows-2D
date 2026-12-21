# Haven morning: the playable Evan section inside the opening, between "The Project" and Alex's alarm.
# Writes content/levels/haven_morning/ (level, dialogue/, cinematics/) and the hm_* flags; re-run after editing this file.
# Usage: python tools/layout_haven_morning.py
# Art: the approved package haven_opening_2026_12_19 (2026-12-19). The painted plates are drawn straight from art/source/ (one
# image per room, loaded with the room, never sliced); the civilian comes from haven_opening_civilian.
# Flow: opening (history reel) -> this level -> opening again from op_alarm (opening.level.json player.entry_from).
# Evan has not awakened: "powers" stay disabled, no Sanity, no story grants. Nothing carries over in either direction.
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'content/levels/haven_morning'
SRC = 'art/source/haven_opening_2026_12_19/'
K = 220 / 150                     # engine px per JSON px
PROPOSED = 'PROPOSED dialogue (2026-12-19 integration; README suggestions adapted): wording pending author review.'
SPK = {"evan": {"name": "Evan", "character": "evan"}, "civilian": {"name": "Man", "character": "tutorial_civilian", "portrait": False},
       "tough": {"name": "Street tough", "portrait": False}, "narrator": {"name": "", "character": "narrator"}}
F = lambda f: {"flag": f}
NF = lambda f: {"not_flag": f}
ALL = lambda *c: {"all": list(c)}
bark = lambda who, text: {"bark": {"speaker": who, "text": text}}
evan = lambda text: bark("evan", text)
hint = lambda text: bark("narrator", text)
hint_now = lambda text: {"bark": {"speaker": "narrator", "text": text, "now": True}}
GOAL = "Head to Alex's place."


class Plate:
    """A painted wide plate: `zoom` is the room camera zoom (the plate fills the 544 px screen height), `seam` the plate-pixel row
    where clear floor starts (below the wall, kerb and baked furniture). Floor depth 0 (JSON y 190) sits on the seam."""

    def __init__(self, image, w, seam, zoom, h=809):
        self.image, self.pw, self.ph, self.seam, self.zoom = image, w, h, seam, zoom
        self.s = 544 / zoom / h / K                # JSON px per plate px
        self.w = round(w * self.s, 3)
        self.top = round(190 - seam * self.s, 4)
        self.h = round(h * self.s, 4)
        self.bottom = round(190 + (h - seam) * self.s - 0.01, 3)

    def x(self, px):
        return round(px * self.s, 2)

    def y(self, py):
        return round(190 + (py - self.seam) * self.s, 2)

    def box(self, x0, x1, y0=None, y1=None):
        """Floor area from plate pixels; default depth: the strip in front of the wall."""
        y0 = 180 if y0 is None else self.y(y0)
        y1 = 190 + (self.bottom - 190) * .42 if y1 is None else self.y(y1)
        return {"x": self.x(x0), "y": round(y0, 2), "w": round((x1 - x0) * self.s, 2), "h": round(y1 - y0, 2)}


def room(id_, name, P, grid, *, spawns, exits=(), triggers=(), props=(), npcs=(), colliders=(), encounters=(), disabled=None, ambient=None, notes=""):
    r = {"id": id_, "name": name, "size": {"w": P.w, "h": 360}, "floor": {"top": 190, "bottom": P.bottom, "walk_padding": 3},
         "camera": {"mode": "follow", "zoom": P.zoom, "bounds": {"x": 0, "y": P.top, "w": P.w, "h": P.h}, "outside_fill": "#0b0910"},
         "lighting": "Painted plate with baked light.", "style": {"d": "painted", "grid": grid},
         "painted": {"image": SRC + P.image, "top": P.top, "height": P.h, "smooth": True},
         "spawns": {k: {"x": P.x(v[0]), "y": P.y(v[1])} for k, v in spawns.items()},
         "background": [], "props": list(props), "npcs": list(npcs), "colliders": list(colliders), "exits": list(exits),
         "triggers": list(triggers), "encounters": list(encounters)}
    if disabled is not None:
        r["disabled"] = disabled
    if ambient:
        r["ambient"] = ambient
    if notes:
        r["notes"] = notes
    return r


def door(id_, area, to, spawn, **k):
    return {"id": id_, "area": area, "to_room": to, "to_spawn": spawn, "kind": "door", **k}


def edge(P, id_, side, to, spawn, **k):
    w = 14
    return {"id": id_, "area": {"x": 0 if side == 'left' else round(P.w - w, 2), "y": 180, "w": w, "h": round(P.bottom - 180 + 10, 2)},
            "to_room": to, "to_spawn": spawn, "kind": "edge", **k}


def look(id_, area, label, effects, **k):
    return {"id": id_, "on": "interact", "once": False, "area": area, "label": label, "effects": effects, **k}


def npc(id_, who, P, px, py, facing, name, barks, **k):
    return {"id": id_, "character": who, "name": name, "pos": {"x": P.x(px), "y": P.y(py)}, "facing": facing, "anim": "idle", "barks": barks, **k}


def prop(id_, sprite, atlas, P, px, py, **k):
    return {"id": id_, "sprite": sprite, "atlas": atlas, "pos": {"x": P.x(px), "y": P.y(py)}, "solid": False, **k}


def collider(id_, P, x0, x1, y1, h, art):
    """Baked furniture that stands past the seam: blocks from the wall down to plate row y1."""
    return {"id": id_, "x": P.x(x0), "y": 186, "w": round((x1 - x0) * P.s, 2), "d": round(P.y(y1) - 186, 2), "h": h, "notes": art}


def dialogue(id_, title, nodes, notes=PROPOSED, entry=None):
    used = {n.get('speaker') for n in nodes.values()} | {c for n in nodes.values() for c in []}
    return {"format": "shadows2d.dialogue/1", "id": id_, "title": title, "speakers": {k: v for k, v in SPK.items() if k in used},
            "entry": entry or [{"node": next(iter(nodes))}], "nodes": nodes, "notes": notes}


def chain(*lines):
    """(key, speaker, text) in order."""
    return {k: {"speaker": who, "lines": [text], "next": lines[i + 1][0] if i + 1 < len(lines) else "@end"} for i, (k, who, text) in enumerate(lines)}


# ---------- plates (seam rows measured on the art) ----------
BED = Plate('evan_bedroom.png', 1942, 571, 3)
LIV = Plate('brewer_living_kitchen.png', 1942, 528, 3)
HAL = Plate('brewer_apartment_hallway.png', 1944, 524, 3)
PRO = Plate('haven_residential_promenade.png', 1942, 478, 1.5)
ROW = Plate('haven_residential_row.png', 1944, 484, 1.5)
COM = Plate('haven_commercial_block.png', 1942, 486, 1.5)
PRK = Plate('haven_civic_park.png', 1942, 476, 1.5)
SVC = Plate('haven_service_street.png', 1944, 482, 1.5)
HOME = ["attack", "powers", "board"]

# ---------- cinematic stills (16:9, same framing as the opening reel) ----------
CS = 544 / 941
CYB, CBASE = 330, 300 + (330 - 190) * K


def shot(px, py, zoom=1.0, move=None):
    v = {"x": round(px * CS / K, 2), "y": CYB, "h": round((CBASE - py * CS) / K, 2), "zoom": zoom}
    if move:
        v.update(move=move, ease="smooth")
    return {"shot": v}


def at(px, py):
    return {"x": round(px * CS / K, 1), "y": 300, "h": round((300 + 110 * K - py * CS) / K, 1)}


def still(id_, name, image, grid, lighting, triggers=()):
    w = round(1672 * CS / K, 2)
    return {"id": id_, "name": name, "size": {"w": w, "h": 360}, "floor": {"top": 300, "bottom": 340},
            "camera": {"mode": "fixed", "zoom": 1, "bounds": {"x": 0, "y": -14.5455, "w": w, "h": 370.9091}, "outside_fill": "#000000"},
            "lighting": lighting, "spawns": {"start": {"x": round(w / 2, 2), "y": 320}}, "background": [], "exits": [], "hide_hero": True,
            "style": {"d": "painted", "grid": grid}, "painted": {"image": SRC + image, "top": -14.5455, "height": 370.9091, "smooth": True},
            "props": [], "triggers": list(triggers), "npcs": []}


def morning_light(extra=()):
    """Subtle motion on a still whose light is baked: a breathing lamp, the aether tube on the sill and dust in the window light."""
    return {"ambient": "#ffffff", "influence": {"background": 0.2, "characters": 1, "props": 1, "foreground": 0.2}, "sources": [],
            "emissive": [
                {"id": "bedside_lamp", "at": at(75, 345), "color": "#ffc878", "radius": 34, "intensity": 0.22, "pulse": {"period": 4.2, "amount": 0.25}},
                {"id": "aether_tube", "at": at(1633, 365), "color": "#7fe4ff", "radius": 15, "intensity": 0.35, "pulse": {"period": 3.1, "amount": 0.35}},
                *extra],
            "atmosphere": {"dust": {"count": 34, "color": "#ffe9bd", "size": 1.2, "speed": 3, "alpha": 0.42, "lit": False}},
            "notes": "Presentation only; the plate's own light is kept. DRAFT values for author review."}


# ---------- rooms ----------
walk_in = {"id": "hm_controls", "on": "enter", "once": True, "area": {"x": 0, "y": 180, "w": 9999, "h": 999},
           "effects": [{"objective": GOAL}, hint("Move with {key:move}. {key:use} looks at things and opens doors.")]}

RES = "haven_residents_a"
ROOMS = [
    still("hm_wake", "Evan's room: waking", "opening_evan_wakes.png", [0, 1], morning_light(),
          [{"id": "hm_start", "on": "enter", "once": True, "area": {"x": 0, "y": 300, "w": 9999, "h": 40},
            "effects": [{"fade": {"to": 1, "duration": 0}}, {"cinematic": "cine_hm_wake"}]}]),
    still("hm_phone", "Evan's room: the phone", "opening_evan_checks_phone.png", [0, 1],
          morning_light([{"id": "phone_glow", "at": at(845, 500), "color": "#8fd8ff", "radius": 26, "intensity": 0.28, "pulse": {"period": 2.4, "amount": 0.3}}])),
    room("evan_bedroom", "Evan's room", BED, [0, 1], disabled=HOME,
         spawns={"start": (700, 650), "from_living": (1790, 620)},
         exits=[door("bedroom_to_living", BED.box(1705, 1890), "brewer_living", "from_bedroom")],
         triggers=[walk_in,
                   look("bedroom_desk", BED.box(1230, 1650), "Desk", [evan("Still not finished.")]),
                   look("bedroom_bed", BED.box(170, 610), "Bed", [evan("Five more minutes would've been nice.")]),
                   look("bedroom_window", BED.box(680, 1140), "Window", [evan("Clear morning. Good light, too.")])],
         colliders=[collider("clothes_pile", BED, 215, 435, 592, 4, "baked clothes pile")]),
    room("brewer_living", "Brewer apartment", LIV, [1, 1], disabled=HOME,
         spawns={"from_bedroom": (140, 590), "from_hallway": (1820, 590)},
         exits=[door("living_to_bedroom", LIV.box(55, 225), "evan_bedroom", "from_living"),
                door("living_to_hallway", LIV.box(1735, 1905), "brewer_hallway", "from_apartment")],
         triggers=[look("living_tv", LIV.box(420, 700), "Television", [evan("Nothing on. There's never anything on this early.")]),
                   look("living_table", LIV.box(965, 1215), "Table", [evan("Two mugs out. Dad's already gone.")]),
                   look("living_fridge", LIV.box(1570, 1680), "Icebox", [evan("Half a takeout box and some eggs. Breakfast can wait.")])],
         colliders=[collider("coffee_table", LIV, 486, 702, 537, 14, "baked coffee table")]),
    room("brewer_hallway", "Apartment hallway", HAL, [2, 1], disabled=HOME,
         spawns={"from_apartment": (160, 590), "from_street": (1755, 590)},
         exits=[door("hallway_to_apartment", HAL.box(75, 250), "brewer_living", "from_hallway"),
                door("hallway_elevator", HAL.box(1640, 1870), "haven_promenade", "from_building")],
         triggers=[look("hallway_mail", HAL.box(345, 505), "Mailboxes", [evan("Nothing for us.")]),
                   look("hallway_board", HAL.box(1075, 1260), "Notice board", [evan("Laundry room's out of order. Again.")])],
         notes="The elevator is a direct transition to the street (no elevator interior)."),
    room("haven_promenade", "Residential promenade", PRO, [0, 0],
         spawns={"from_building": (210, 530), "from_row": (1830, 600)},
         exits=[door("promenade_to_building", PRO.box(120, 300), "brewer_hallway", "from_street"), edge(PRO, "promenade_to_row", "right", "haven_row", "from_promenade")],
         triggers=[{"id": "promenade_checkpoint", "on": "enter", "once": True, "area": {"x": 0, "y": 180, "w": 9999, "h": 999}, "if": NF("hm_fight_done"), "effects": [{"checkpoint": True}]},
                   look("promenade_overlook", PRO.box(1440, 1700), "Overlook", [evan("Never gets old.")])],
         npcs=[npc("pro_umbrella", "resident_umbrella", PRO, 900, 560, "right", "Neighbor", ["They said rain. They always say rain."], wander=55),
               npc("pro_cane", "resident_cane", PRO, 1250, 520, "left", "Neighbor", ["Morning, Evan. Up early for once."])],
         props=[prop("pro_news", "hv_newspaper_stand", "haven_street_kit_atlas", PRO, 1170, 486)]),
    room("haven_row", "Residential row", ROW, [1, 0],
         spawns={"from_promenade": (110, 600), "from_commercial": (1830, 600)},
         exits=[edge(ROW, "row_to_promenade", "left", "haven_promenade", "from_row"), edge(ROW, "row_to_commercial", "right", "haven_commercial", "from_row")],
         triggers=[look("row_lockers", ROW.box(835, 945), "Parcel lockers", [evan("Nothing under Brewer.")]),
                   {"id": "row_shout", "once": True, "area": {"x": ROW.x(1480), "y": 180, "w": ROW.x(130), "h": 999}, "if": NF("hm_fight_done"), "effects": [evan("...Somebody's shouting.")]}],
         npcs=[npc("row_groceries", "resident_groceries_woman", ROW, 640, 590, "right", "Neighbor", ["The baker's only just opened. Go now, before the line."], wander=60),
               npc("row_headphones", "resident_headphones", ROW, 1240, 520, "left", "Commuter", ["Hm? Oh. Morning."])],
         props=[prop("row_bicycle", "hv_bicycle", "haven_street_kit_atlas", ROW, 1655, 487)]),
]

# ---------- the fight (design/rules/enemy-ai.md; looks: haven_street_tough_cast, A leads, B follows) ----------
BAG = (930, 560)
lesson = lambda flag, *do: [{"set_flag": flag}, *do]
TEACH_DODGE = lesson("hm_tut_combo", hint_now("He's winding up. {key:dash} with a direction to dodge, then hit back while he's off balance."), {"goto": "square_up"})
TEACH_TWO = lesson("hm_tut_two", {"bark": "Get him!"}, hint_now("Two of them now. Use the whole depth of the street so they can't get either side of you."))
SWUNG = [{"add": {"swings": 1}}]
LEADER = {"vars": {"got": 0, "swings": 0}, "attacks": {"jab": {"if": F("hm_tut_combo"), "active": {"on_start": SWUNG}},
                       "lunge": {"if": F("hm_tut_combo"), "weight": 4, "tell": {"stagger_immune": True}, "active": {"on_start": SWUNG}}},
          "add_reactions": [
              {"on": "hurt", "do": [{"add": {"got": 1}}]},
              {"on": "hurt", "if": ALL({"var_gte": {"got": 3}}, NF("hm_tut_combo")), "once": True, "do": TEACH_DODGE},
              {"on": "tick", "if": ALL({"fight_time_gte": 9}, NF("hm_tut_combo")), "once": True, "do": TEACH_DODGE},
              {"on": "player_evaded", "once": True, "do": [{"bark": "Hold still!"}]},
              {"on": "tick", "if": ALL(NF("hm_tut_two"), {"attacking": False}, {"any": [ALL({"hp_below": 0.55}, {"var_gte": {"swings": 1}}), {"hp_below": 0.25}]}), "once": True, "do": TEACH_TWO},
              {"on": "yield", "do": [{"set_flag": "hm_tut_combo"}, {"set_flag": "hm_tut_two"}, {"bark": "Okay! Okay, I'm done!"}]}]}
SECOND = {"engage": "watch", "fallback": "close_in",
          "states": {"watch": {"move": {"range": 235}, "exit_if": [{"if": F("hm_tut_two"), "to": "flank"}]}},
          "attacks": {"jab": {"if": F("hm_tut_two")}, "lunge": {"if": F("hm_tut_two"), "cooldown": 4}},
          "add_reactions": [{"on": "hurt", "if": NF("hm_tut_two"), "once": True, "do": TEACH_TWO},
                            {"on": "yield", "do": [{"bark": "He's crazy. I'm out of here!"}]}]}
P = COM
fight = {"id": "hm_street_fight", "auto_start": False, "lock_room": True,
         "anchors": {"escape": {"x": round(P.w + 42, 2), "y": P.y(640)}},
         "waves": [{"spawns": [{"id": "hm_leader", "enemy_type": "haven_tough", "render": {"char": "haven_tough_a"}, "pos": {"x": P.x(1060), "y": P.y(548)}, "ai": LEADER},
                               {"id": "hm_second", "enemy_type": "haven_tough", "render": {"char": "haven_tough_b"}, "pos": {"x": P.x(1230), "y": P.y(590)}, "ai": SECOND, "stats": {"hp_mult": 0.8}}]}],
         "reset_effects": [{"clear_flag": "hm_tut_combo"}, {"clear_flag": "hm_tut_two"}],
         "on_clear": [{"set_flag": "hm_fight_done"}, {"cinematic": "cine_hm_aftermath"}],
         "notes": "First fight of the game. The leader only crowds Evan until he has been hit three times (attack, combo) or 9 s pass, then steps back and commits to a long, readable lunge (dodge); the second joins once the leader has swung and is down to about half (positioning). Beaten toughs run; nobody dies."}
EVERYWHERE = {"x": 0, "y": 180, "w": 9999, "h": 999}
CORNER = [{"start_dialogue": "hm_corner"}]
ROOMS.append(room("haven_commercial", "Commercial block", P, [2, 0],
    spawns={"from_row": (150, 600), "from_park": (1740, 600), "from_service": (1640, 620)},
    exits=[edge(P, "commercial_to_row", "left", "haven_row", "from_commercial", locked_bark="I'm not leaving him to it.")],
    encounters=[fight],
    triggers=[
        {"id": "hm_fight_start", "on": "enter", "once": True, "area": EVERYWHERE, "if": NF("hm_fight_done"),
         "effects": [{"start_encounter": "hm_street_fight"},
                     {"script": [{"branch": {"if": NF("hm_intervened"), "then": [{"play": {"cinematic": "cine_hm_intervene"}}], "else": [hint("{key:attack} to strike, {key:dash} to dodge.")]}}]}],
         "notes": "One trigger on purpose: a knockout re-arms the trigger that started the encounter, and the talk is skipped on a retry."},
        {"id": "commercial_corner", "once": False, "area": {"x": round(P.w - 34, 2), "y": 180, "w": 34, "h": 999}, "if": F("hm_aftermath_done"), "effects": CORNER,
         "notes": "The way on: Alex's place, or an optional walk."},
        look("commercial_corner_again", {"x": round(P.w - 60, 2), "y": 180, "w": 60, "h": 999}, "Where to?", CORNER, **{"if": F("hm_aftermath_done")}),
        look("commercial_vending", P.box(1240, 1345), "Vending machine", [evan("Out of the good kind.")], **{"if": F("hm_aftermath_done")}),
        look("commercial_bakery", P.box(585, 690), "Bakery", [evan("Smells amazing. Maybe on the way back.")], **{"if": F("hm_aftermath_done")})],
    props=[prop("dropped_bag", "hv_grocery_bag", "haven_street_kit_atlas", P, *BAG, scale=1.5, **{"if": NF("hm_bag_taken")}),
           prop("dropped_parcel", "hv_small_parcel", "haven_street_kit_atlas", P, BAG[0] + 34, BAG[1] + 12, scale=1.5, **{"if": NF("hm_bag_taken")})],
    npcs=[npc("civ_held", "tutorial_civilian", P, 880, 540, "right", "Man", ["Please, just..."], **{"if": NF("hm_intervened")}) | {"anim": "startled"},
          npc("civ_hiding", "tutorial_civilian", P, 380, 500, "right", "Man", ["Look out!"],
              anim_states=[{"if": F("hm_tut_two"), "anim": "cower"}, {"if": F("hm_tut_combo"), "anim": "defensive"}],
              **{"if": ALL(F("hm_intervened"), NF("hm_fight_done"))}) | {"anim": "startled"},
          npc("civ_after", "tutorial_civilian", P, 380, 500, "right", "Man", ["Thanks again."], **{"if": ALL(F("hm_fight_done"), NF("hm_aftermath_done"))}),
          npc("com_shopper", "resident_groceries_man", P, 760, 560, "right", "Shopper", ["Saw the whole thing. Good on you, kid."], wander=50, **{"if": F("hm_aftermath_done")}),
          npc("com_scarf", "resident_teal_scarf", P, 1420, 530, "left", "Passerby", ["There's already a line at the bakery."], **{"if": F("hm_aftermath_done")})]))
ROOMS.append(room("haven_park", "Civic park", PRK, [3, 0],
    spawns={"from_commercial": (110, 600)},
    exits=[edge(PRK, "park_to_commercial", "left", "haven_commercial", "from_park")],
    triggers=[look("park_fountain", PRK.box(860, 1080), "Fountain", [evan("Somebody's thrown in a whole mark. Optimist.")]),
              look("park_bench", PRK.box(1480, 1640), "Sketch the skyline", [{"script": [
                  {"face": "left"}, {"pose": "sketch"}, {"wait": 2.6}, {"bark": {"speaker": "evan", "text": "The towers are easy. It's the clouds."}}, {"wait": 0.4}, {"pose": None}]}]),
              {"id": "park_corner", "once": False, "area": {"x": round(PRK.w - 34, 2), "y": 180, "w": 34, "h": 999}, "effects": [{"start_dialogue": "hm_corner_park"}]},
              look("park_corner_again", {"x": round(PRK.w - 60, 2), "y": 180, "w": 60, "h": 999}, "Where to?", [{"start_dialogue": "hm_corner_park"}])],
    npcs=[npc("park_musician", "street_musician", PRK, 1180, 505, "left", "Street musician", ["Requests are free. Tips aren't.", "This one's older than the city."]) | {"anim": "play_instrument"},
          npc("park_reader", "ambient_newspaper", PRK, 430, 505, "right", "Neighbor", ["Same headlines as yesterday."]),
          npc("park_phone", "resident_plum_coat", PRK, 730, 590, "right", "Neighbor", ["I come here before work. Best ten minutes of the day."])],
    ambient={"wind": {"x": 8}, "emitters": [{"preset": "pollen", "rate": 3, "cap": 16}]}, notes="Optional. No timer."))
ROOMS.append(room("haven_service", "Service street", SVC, [2, 1],
    spawns={"from_commercial": (110, 600)},
    exits=[edge(SVC, "service_to_commercial", "left", "haven_commercial", "from_service")],
    triggers=[look("service_cabinet", SVC.box(920, 1015), "Cabinet", [evan("Alex would have this open in about four seconds.")]),
              look("service_gap", SVC.box(1290, 1450), "View", [evan("Best view in the district, and it's between two drainpipes.")])],
    npcs=[npc("svc_worker", "municipal_maintenance_worker", SVC, 620, 540, "left", "Maintenance worker", ["Fans are older than I am. Don't lean on anything."]) | {"anim": "inspect_wrench"},
          npc("svc_construct", "maintenance_construct", SVC, 730, 560, "left", "Maintenance construct", ["Maintenance in progress. Please mind your step."])],
    notes="Optional side street; no fight."))

# ---------- dialogue ----------
go = lambda r, s: [{"script": [{"go": {"room": r, "spawn": s}}]}]
TO_ALEX = [{"script": [{"fade": {"to": 1, "duration": 0.9}}, {"wait": 1.0}, {"end_level": "opening"}]}]
DLG = [
    dialogue("hm_intervene", "Evan steps in", chain(
        ("demand", "tough", "Bag. Now. I'm not asking again."), ("plead", "civilian", "It's just groceries. Please."), ("hey", "evan", "Hey. Leave him alone."),
        ("walk_on", "tough", "Keep walking."), ("no", "evan", "Yeah. I don't think so."))),
    dialogue("hm_aftermath", "After the fight", chain(
        ("alright", "evan", "You alright?"), ("thanks", "civilian", "I think so. Yeah. Thank you."), ("careful", "evan", "Don't worry about it. Get home safe."),
        ("sleeping", "evan", "Alex won't be up for a while anyway. He always sleeps in."), ("kill_time", "evan", "Might as well kill some time."))),
    dialogue("hm_corner", "The corner by the shops", {"where": {"speaker": "narrator", "lines": ["*Alex's place is a few minutes from here. There's no hurry.*"], "choices": [
        {"text": "*Head to Alex's*", "next": "@end", "effects": TO_ALEX},
        {"text": "*Walk through the park*", "next": "@end", "effects": go("haven_park", "from_commercial")},
        {"text": "*Cut down the service street*", "next": "@end", "effects": go("haven_service", "from_commercial")},
        {"text": "*Stay around here*", "next": "@end"}]}}),
    dialogue("hm_corner_park", "The far side of the park", {"where": {"speaker": "narrator", "lines": ["*Alex's building is just past the park.*"], "choices": [
        {"text": "*Head to Alex's*", "next": "@end", "effects": TO_ALEX}, {"text": "*Stay a little longer*", "next": "@end"}]}}),
]

# ---------- cinematics ----------
QUAD = [[652, 66], [866, 66], [866, 451], [652, 451]]
DAD = {"quad": QUAD, "frame": "ui_screen_thread", "time": "06:24", "contact": "Dad",
       "messages": [{"from": "in", "text": "Breakfast tomorrow.", "at": 0.5}, {"from": "in", "text": "Don't forget.", "at": 1.5},
                    {"typing": "out", "at": 2.8, "until": 4.0}, {"from": "out", "text": "I remember.", "at": 4.0}]}
ALEX = {"quad": QUAD, "frame": "ui_screen_thread", "time": "06:25", "contact": "Alex",
        "messages": [{"typing": "out", "at": 0.5, "until": 1.9}, {"from": "out", "text": "heading over in a bit", "at": 1.9}]}


def cine(id_, room_id, **k):
    return {"format": "shadows2d.cinematic/1", "id": id_, "title": id_.replace('_', ' '), "room": room_id, "portraits": k.pop("portraits", False), "skippable": True, **k}


anim = lambda i, a: {"effects": [{"npc_anim": {"id": i, "anim": a}}]}
foe = lambda i, a=None, f=None: {"effects": [{"enemy_anim": {"id": i, "anim": a, **({"frame": f} if f is not None else {})}}]}
cs = lambda px, py, h, zoom, move=None: {"shot": {"x": P.x(px), "y": P.y(py), "h": h, "zoom": zoom, "frame_y": 0.42, **({"move": move, "ease": "smooth"} if move else {})}}
CINES = [
    cine("cine_hm_wake", "hm_wake", actors={"hero": {"ref": "hero"}},
         intro=[{"letterbox": True}, {"hold": 0.5}, shot(836, 470), shot(700, 430, 1.07, move=9), {"fade": {"to": 0, "duration": 2.4}}, {"hold": 6.2}],
         outro=[{"transition": {"room": "hm_phone", "spawn": "start", "cinematic": "cine_hm_phone", "style": "dissolve", "fade_in": 1.4}}], end=[],
         _notes="Evan wakes: opens from black, slow push, lamp and dust. Skip goes to the next shot, then to the playable bedroom."),
    cine("cine_hm_phone", "hm_phone", actors={"hero": {"ref": "hero"}},
         intro=[{"letterbox": True}, shot(836, 470), shot(900, 455, 1.05, move=14), {"hold": 2.0}, {"effects": [{"phone": DAD}]}, {"hold": 6.2},
                {"effects": [{"phone": ALEX}]}, {"hold": 4.6}, {"effects": [{"phone": None}]}, {"hold": 0.5}],
         outro=[{"transition": {"room": "evan_bedroom", "spawn": "start", "style": "fade", "fade": 0.8, "hold": 0.2, "fade_in": 0.9}}], end=[{"phone": None}],
         _notes="Runtime phone UI (haven_phone_ui) on the right of the plate. Chuck's reminder is the Sunday breakfast of Level 1; Alex doesn't answer."),
    cine("cine_hm_intervene", "haven_commercial", dialogue="hm_intervene", portraits=True,
         actors={"evan": {"ref": "hero"}, "civ": {"ref": "npc", "npc": "civ_held"}},
         intro=[{"letterbox": True}, cs(980, 560, 24, 2.2), {"hold": 0.9}],
         cues={"demand": [foe("hm_leader", "talk", 1)], "plead": [anim("civ_held", "defensive")], "hey": [foe("hm_leader"), cs(620, 560, 24, 2, 0.7), {"walk": {"actor": "evan", "x": P.x(700), "y": P.y(590), "speed": 95, "face": "right"}}],
               "walk_on": [foe("hm_leader", "talk", 0), foe("hm_second", "talk", 1), cs(900, 560, 24, 2, 0.5)],
               "no": [foe("hm_leader"), foe("hm_second")]},
         release={"x": P.x(700), "y": P.y(590), "face": "right"},
         end=[{"set_flag": "hm_intervened"}, hint("{key:attack} to strike. Keep hitting to chain a three-hit combo.")],
         _notes="The toughs are the encounter's own spawns (started by the same trigger); they stand still while the cinematic runs."),
    cine("cine_hm_aftermath", "haven_commercial", dialogue="hm_aftermath", portraits=True,
         actors={"evan": {"ref": "hero"}, "civ": {"ref": "npc", "npc": "civ_after"}},
         intro=[{"letterbox": True}, cs(820, 560, 24, 2, 0.8), {"walk": {"actor": "evan", "x": P.x(1060), "y": P.y(580), "speed": 95, "face": "left"}},
                anim("civ_after", "walk"), {"move": {"actor": "civ", "x": P.x(BAG[0] - 52), "y": P.y(BAG[1] - 4), "t": 2.8, "ease": "linear", "face": "right"}},
                anim("civ_after", "retrieve"), {"hold": 1.1}, {"effects": [{"set_flag": "hm_bag_taken"}]}, {"hold": 0.35}, anim("civ_after", "idle"), {"hold": 0.4}],
         cues={"thanks": [anim("civ_after", "thankful")],
               "sleeping": [anim("civ_after", "walk"), {"move": {"actor": "civ", "x": -30, "y": P.y(600), "t": 4.4, "ease": "linear", "face": "left"}}, cs(1060, 580, 24, 2, 0.8), {"hold": 0.5}]},
         end=[{"set_flag": "hm_bag_taken"}, {"set_flag": "hm_aftermath_done"}, {"objective": GOAL + " No rush."}, {"checkpoint": True}],
         _notes="Held reaction poses (retrieve, thankful), then the walk cycle. No timer follows."),
]

FLAGS = [
    ("hm_intervened", "cine_hm_intervene", "Evan has stepped in; a retry after a knockout skips the talk"),
    ("hm_tut_combo", "hm_street_fight", "Tutorial step: the leader has been hit three times (or 9 s passed) and starts swinging; cleared on a knockout"),
    ("hm_tut_two", "hm_street_fight", "Tutorial step: the second tough joins; cleared on a knockout"),
    ("hm_fight_done", "hm_street_fight", "The toughs have run off"),
    ("hm_bag_taken", "cine_hm_aftermath", "Presentation: the dropped groceries have been picked up"),
    ("hm_aftermath_done", "cine_hm_aftermath", "The civilian has left; free exploration and the way to Alex's are open"),
]
level = {"format": "shadows2d.level/1", "id": "haven_morning", "title": "Haven, early morning", "order": "0.5", "status": "draft",
         "summary": "The playable part of the opening. Evan wakes, gets Chuck's reminder about tomorrow's breakfast, messages Alex and walks through the district. He defends a man from two street toughs (combat tutorial), then has time to kill before Alex is up.",
         "goal": GOAL,
         "player": {"party": ["evan"], "hero": "evan", "start_room": "hm_wake", "start_spawn": "start", "goal_room": "haven_commercial", "disabled": ["powers", "board"],
                    "show_goal": True, "knockout_text": "Evan goes down... then gets back up. Not done yet."},
         "end": {"title": "Haven morning", "text": "(Fallback only: this section hands back to the opening.)"},
         "rooms": ROOMS,
         "notes": "Generated by tools/layout_haven_morning.py. Pre-Awakening: no powers, no Sanity. Nothing carries over to the opening or the prologue (LEVELS.morning.freshNext)."}

if __name__ == '__main__':
    (OUT / 'dialogue').mkdir(parents=True, exist_ok=True)
    (OUT / 'cinematics').mkdir(exist_ok=True)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    G = Guard(__file__)
    G.prune(list((OUT / 'dialogue').glob('*.json')) + list((OUT / 'cinematics').glob('*.json')))
    G.write(OUT / 'haven_morning.level.json', level, indent=1)
    for d in DLG:
        G.write(OUT / 'dialogue' / f"{d['id']}.dialogue.json", d, indent=1)
    for c in CINES:
        G.write(OUT / 'cinematics' / f"{c['id']}.cinematic.json", c, indent=1)
    fp = ROOT / 'content/flags.json'
    fl = json.loads(fp.read_text(encoding='utf-8'))
    fl['flags'] = [f for f in fl['flags'] if not f['id'].startswith('hm_')] + [{"id": i, "set_in": s, "meaning": m} for i, s, m in FLAGS]
    G.write(fp, fl, indent=2, owns=lambda k: k.startswith('flag:hm_'))
    G.finish()
    print(f"haven_morning: {len(ROOMS)} rooms, {len(DLG)} dialogues, {len(CINES)} cinematics, {len(FLAGS)} flags")
