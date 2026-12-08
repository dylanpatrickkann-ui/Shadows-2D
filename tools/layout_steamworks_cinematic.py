#!/usr/bin/env python3
"""Skyrail + Steamworks cinematic rooms (2026-12-04 Haven Skyrail and Steamworks handoffs).

    python tools/layout_steamworks_cinematic.py

Writes (merging; other rooms are untouched):
  content/levels/level1_errand/level1_errand.level.json   rooms steamworks_train (Skyrail, day), steamworks_station,
                                                           steamworks_entrance, steamworks_hallway, steamworks_balcony
  content/levels/level1_errand/cinematics/steamworks_*.cinematic.json   the scripted sequence (one per shot room)
  content/levels/test_skyrail/test_skyrail.level.json      the reusable Skyrail carriage by day and by night (test level)

The whole train + Steamworks visit is a cutscene: the hero is hidden (rooms "hide_hero"), Evan and Chuck are the approved
paired composites, every room starts its cinematic on entry and hands over to the next with a fade. No dialogue exists
for these scenes yet: the beats are timed key poses, and each cinematic is ready to take a "dialogue" + "cues" block.

Skyrail carriage: plate drawn live at density 4 (418 x 235 logical), plate bottom 42.8 JSON px below the wall/floor line;
plate px -> JSON: x = px / 4 / K, y = PLATE_TOP + py / 4 / K. Exterior layers are clipped to the window masks (the plate's
transparent windows); night = dedicated night panorama + day sprites tinted at runtime (emissive kept), night airships
and skyline untinted.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K = 220 / 150
D = 4                                  # carriage plate px per logical px
PLATE_W, PLATE_H = 1672 / D, 941 / D   # logical
JUNCTION = 690 / D                     # wall/floor line in the plate (logical from the plate top)
FLOOR_FRONT = 880 / D
PLATE_BOTTOM = round(190 + (PLATE_H - JUNCTION) / K, 2)
PLATE_TOP = PLATE_BOTTOM - PLATE_H / K
r2 = lambda v: round(v, 2)
PX = lambda px: r2(px / D / K)                 # plate x px -> JSON x
PY = lambda py: r2(PLATE_TOP + py / D / K)     # plate y px -> JSON y


def rect(x0, y0, x1, y1):                      # plate px box -> mask rect (JSON; y = bottom)
    return {"x": PX(x0), "y": PY(y1), "w": PX(x1) - PX(x0), "h": r2((y1 - y0) / D / K)}


WINDOWS = [rect(64, 380, 337, 539), rect(390, 380, 667, 539), rect(1012, 380, 1284, 539), rect(1334, 380, 1609, 539),
           rect(792, 402, 829, 538), rect(847, 402, 884, 538)]


def layer(sprite, y, tf, *, gap=0, vx=0, phase=0, tint=None, alpha=None, cf=0):
    m = {"id": sprite + (f"_{phase}" if phase else ""), "mask": "windows", "travel_factor": tf, "camera_factor": cf}
    if gap: m["gap"] = gap
    if vx: m["velocity"] = {"x": vx, "y": 0}
    if phase: m["initial_phase"] = phase
    if tint: m["tint"] = tint
    if alpha is not None: m["alpha"] = alpha
    return {"sprite": sprite, "atlas": "skyrail_kit_atlas", "pos": {"x": 0, "y": r2(y)}, "motion": m}


def skyrail_room(rid, night=False, name="Skyrail carriage"):
    T = "night" if night else None
    win_bottom = PY(539)
    bg = [{"sprite": "sky_pano_night" if night else "sky_pano_day", "atlas": "skyrail_plates_atlas", "pos": {"x": 0, "y": r2(win_bottom + 26)},
           "motion": {"id": "panorama", "mask": "windows", "travel_factor": .015, "camera_factor": 0, "repeat_x": True}}]
    far = (["sky_sky_island_ring_night", "sky_skyline_night"] if night else ["sky_sky_island_ring_day", "sky_sky_islands_bridge_day", "sky_sky_island_small_day"])
    for i, s in enumerate(far):
        bg.append(layer(s, win_bottom - 8 - 6 * i, .04 + .01 * i, gap=260 + 90 * i, phase=120 * i))
    ships = ["sky_airship_liner_night", "sky_airship_ferry_night"] if night else ["sky_airship_liner_distant", "sky_airship_cargo_distant", "sky_airship_shuttle_day"]
    for i, s in enumerate(ships):
        bg.append(layer(s, win_bottom - 46 + 9 * i, .03, gap=420 + 170 * i, vx=(-5 if i % 2 == 0 else 4), phase=200 * i))
    clouds = [("sky_cloud_large", .1, 230), ("sky_cloud_low", .16, 300), ("sky_cloud_wisps", .24, 200), ("sky_cloud_thin", .3, 160)]
    for i, (s, tf, gap) in enumerate(clouds):
        bg.append(layer(s, win_bottom + 4 - 10 * i, tf, gap=gap, phase=70 * i, tint=T, alpha=.92))
    mids = [("sky_garden_tower_waterfall", .32, 340, 0), ("sky_residential_towers", .36, 420, 160), ("sky_garden_dome_waterfall", .4, 380, 260),
            ("sky_bridge_double", .5, 150, 60), ("sky_bridge_with_train", .55, 520, 300)]
    for s, tf, gap, ph in mids:
        bg.append(layer(s, win_bottom + 12, tf, gap=gap, phase=ph, tint=T))
    nears = [("sky_aether_pillar", 1.0, 210, 0), ("sky_bridge_pier", 1.1, 380, 90), ("sky_double_lamp", 1.2, 300, 150)]
    for s, tf, gap, ph in nears:
        bg.append(layer(s, win_bottom + 30, tf, gap=gap, phase=ph, tint=T))
    bg.append({"sprite": "sky_carriage", "atlas": "skyrail_plates_atlas", "pos": {"x": 0, "y": PLATE_BOTTOM}, "direct": True,
               "notes": "carriage plate, drawn live at density 4 above the exterior layers"})
    W = r2(PLATE_W / K)
    door_h = r2(104 / K)
    return {
        "id": rid, "name": name, "style": {"d": "kit", "grid": [5, 1]},
        "size": {"w": W, "h": 360},
        "floor": {"top": 190, "bottom": r2(190 + (FLOOR_FRONT - JUNCTION) / K)},
        "camera": {"mode": "fixed", "zoom": 2, "bounds": {"x": 0, "y": r2(PLATE_TOP), "w": W, "h": r2(PLATE_H / K)}, "outside_fill": "#07060c",
                   "notes": "whole carriage in frame at zoom 2 (density-4 plate lands 1:1 at 2x render)"},
        "background_motion": {"speed": 240, "in_dialogue": "move", "camera_anchor_x": r2(W / 2), "masks": {"windows": WINDOWS},
                              **({"night": {"color": "#16204a", "amount": .64, "keep_emissive": True}} if night else {}),
                              "notes": "back to front: panorama, far islands, air traffic (own drift, both directions), clouds, mid towers and bridges, near pillars; nearer = faster"},
        "lighting": {"ambient": "#6f6a86" if night else "#b9b2a8", "sources": [
            {"id": f"lamp_{i}", "at": {"x": PX(x), "y": 190, "h": r2((JUNCTION - 210 / D) / K)}, "radius": 50, "color": "#ffd9a0",
             "intensity": .55 if night else .35, "falloff": "smooth", "glow": .25} for i, x in enumerate((395, 838, 1280))]},
        "spawns": {"start": {"x": r2(W / 2), "y": 205}},
        "background": bg,
        "props": [{"id": "carriage_door", "sprite": "sky_door_open0", "atlas": "skyrail_kit_atlas", "layer": "wall", "pos": {"x": PX(838), "y": PY(672)},
                   "solid": False, "anim": "closed",
                   "anims": {"closed": {"frames": ["sky_door_open0"]}, "open": {"frames": [f"sky_door_open{i}" for i in range(6)], "fps": 8, "mode": "once"},
                             "close": {"frames": [f"sky_door_close{i}" for i in range(6)], "fps": 8, "mode": "once"}},
                   "notes": "canonical animated door over the painted central doorway (occludes it); open/close via prop_anim"}],
        "npcs": [],
        "hide_hero": True, "disabled": ["attack", "dash", "board", "powers"],
        "notes": "Skyrail carriage (approved 2026-12-04 pack). Reusable: day/night by panorama + tint; seats are painted (no extra seat props).",
        "_door_height": door_h,
    }


def seat(npc_id, char, plate_x, face, anim="idle", **k):
    return {"id": npc_id, "character": char, "name": k.pop("name", "Passenger"), "pos": {"x": PX(plate_x), "y": 191.5}, "facing": face, "anim": anim, **k}


def train_cast(room, pair_char="pair_evan_chuck_train", pair_anim="quiet_hangover"):
    room["npcs"] = [
        seat("pass_newspaper", "passenger_newspaper", 140, "right"),
        seat("pass_phone", "passenger_phone", 318, "left"),
        seat("evan_chuck_seated" if "chuck" in pair_char else "evan_alex_seated", pair_char, 560, "right", pair_anim, name="Evan" if "chuck" in pair_char else "Alex"),
        seat("pass_book", "passenger_book", 1018, "right"),
        seat("pass_window", "passenger_window", 1212, "left"),
        seat("pass_headphones", "passenger_headphones", 1370, "right"),
        seat("pass_worker", "passenger_worker", 1548, "left"),
        {"id": "conductor", "character": "transit_conductor", "name": "Conductor", "pos": {"x": PX(965), "y": 200}, "facing": "left", "anim": "idle"},
    ]
    return room


def painted(rid, name, image, w, h_json, floor, top=29, grid=(6, 1), hero_scale=1.43, zoom=1, notes=""):
    return {"id": rid, "name": name, "style": {"d": "painted", "grid": list(grid)}, "size": {"w": w, "h": top + h_json},
            "floor": {"top": floor[0], "bottom": floor[1], "walk_padding": 0},
            "camera": {"mode": "fixed", "zoom": zoom, "bounds": {"x": 0, "y": top, "w": w, "h": h_json}, "outside_fill": "#0b0910"},
            "painted": {"image": image, "top": top, "height": h_json, "lighting": False, "smooth": True},
            "hero_scale": hero_scale, "spawns": {"start": {"x": w / 2, "y": floor[1] - 10}}, "props": [], "npcs": [],
            "hide_hero": True, "disabled": ["attack", "dash", "board", "powers"], "notes": notes}


SRC = "art/source/haven_steamworks_2026-12-04/backgrounds/"


def build_rooms():
    train = train_cast(skyrail_room("steamworks_train", name="Skyrail to the Steamworks"))
    train["notes"] = "Sunday afternoon: Evan (hungover) and Chuck on the Skyrail. Cutscene room (steamworks_skyrail cinematic)."
    train.pop("_door_height")
    station = painted("steamworks_station", "Steamworks station", SRC + "01_station.png", 640, 360, (276, 371), grid=(6, 1),
                      notes="Grand concourse: bronze reliefs and flag. Wide establishing shot.")
    entrance = painted("steamworks_entrance", "Steamworks entrance", SRC + "02_entrance.png", 640, 360, (282, 371), grid=(7, 1),
                       notes="The entrance gate reveals the industrial hall.")
    hall_h = 300
    hallway = painted("steamworks_hallway", "Observation hallway", SRC + "03_observation_hallway.png", round(hall_h * 2172 / 724, 2), hall_h,
                      (262, 320), top=29, grid=(8, 1), notes="Ultrawide (3:1) source kept whole; the camera tracks across it.")
    bal_h = 340
    balcony = painted("steamworks_balcony", "Observation balcony", SRC + "04_balcony.png", round(bal_h * 1774 / 887, 2), bal_h, (300, 360),
                      top=29, grid=(9, 1), notes="Final balcony vista: dialogue, then the rear-view pair and a slow pullback.")
    for r in (station, entrance, hallway, balcony):
        r["camera"]["mode"] = "fixed"
    return train, station, entrance, hallway, balcony


def merge_rooms(path, rooms, after="steamworks_train"):
    sys.path.insert(0, str(ROOT / "tools"))
    s = path.read_text(encoding="utf-8")
    L = json.loads(s)
    ids = {r["id"] for r in rooms}
    keep = [r for r in L["rooms"] if r["id"] not in ids]
    i = next((k for k, r in enumerate(L["rooms"]) if r["id"] == after), len(L["rooms"]))
    out = keep[:i] + rooms + keep[i:]
    L["rooms"] = out
    G.write(path, L, indent=1, owns=lambda k: k in {"room:" + i for i in ids})


if __name__ == "__main__":
    import steamworks_staging as staging    # positions, props and cinematics (tools/steamworks_staging.py)
    from generated_guard import Guard       # ownership: never overwrite hand edits (tools/generated_guard.py)
    G = staging.G = Guard(__file__)
    rooms = build_rooms()
    staging.stage(rooms)
    merge_rooms(ROOT / "content/levels/level1_errand/level1_errand.level.json", list(rooms))
    staging.write_cinematics(ROOT)
    staging.write_test_level(ROOT, skyrail_room, train_cast)
    G.finish()
    print("rooms:", ", ".join(r["id"] for r in rooms))
