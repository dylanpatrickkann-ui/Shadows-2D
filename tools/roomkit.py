#!/usr/bin/env python3
"""Room dressing: give a greybox room a look from approved kits, by name, in one command.

    python tools/roomkit.py act2_alainne_inn ai_room --look timber --put imp_set_bed@420,224 imp_set_washstand@250,216 --lamp 300,214,70,190 --ambient "#6d6684"
    python tools/roomkit.py act2_couronne_mist cm_slums --look street --put imp_set_weathered_dwelling@180,240 ... --lamp ...
    python tools/roomkit.py --list imp_set_        # approved frames with their size in room px

Looks: timber (plank walls, beams and floor: tavern, inn, shack), street (paved ground, night sky, hills behind), field (grass), keep (leave
the background). A command replaces what an earlier one put into the room (ids <room>_set_*) and the greybox walls; people, story props,
triggers and exits stay. Everything is ordinary room data and can be moved in the room editor afterwards.
--put sprite@x,y[,height above the floor][*scale][!] (! mirrors it); --lamp x,y,h,radius[,intensity][,#color].
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
K = 22 / 15                       # engine px to a room px
WALL, BEAM = 316.6, 292           # room px between two plank walls, two beams
SKY = [("rocky_mountains", 138, .82), ("rolling_hills", 150, .68), ("deciduous_treeline", 168, .5), ("conifer_treeline", 192, .35)]


def put(rid, i, text):
    m = re.match(r"^([a-z0-9_]+)@(-?[\d.]+),(-?[\d.]+)(?:,(-?[\d.]+))?(?:\*([\d.]+))?(!?)$", text)
    if not m:
        raise SystemExit(f"cannot read --put {text}")
    P = {"id": f"{rid}_set_{i}", "sprite": m[1], "pos": {"x": float(m[2]), "y": float(m[3])}, "solid": False}
    P["pos"] = {k: int(v) if v == int(v) else v for k, v in P["pos"].items()}
    if m[4]:
        P["elev"] = float(m[4])
    if m[5]:
        P["scale"] = float(m[5])
    if m[6]:
        P["flip_x"] = True
    return P


def dress(room, look="keep", pieces=(), lamps=(), ambient=None, sky="a", ground=None, notes=""):
    """Changes the room in place."""
    rid, w = room["id"], room["size"]["w"]
    room["props"] = [p for p in room.get("props", []) if not p["id"].startswith((f"{rid}_bg_", f"{rid}_set_"))]
    new = []
    if look == "timber":
        room["background"] = [{"sprite": "tsd_floor", "floor": True}]
        room.pop("background_motion", None)
        for i in range(int(w // WALL) + 2):
            new.append({"id": f"{rid}_set_wall{i}", "sprite": "tsd_wall", "pos": {"x": round(161.3 + i * WALL, 1), "y": 191}, "depth_offset": 0, "solid": False, "layer": "wall"})
        for i in range(int(w // BEAM) + 2):
            new.append({"id": f"{rid}_set_beam{i}", "sprite": "tsd_beam", "pos": {"x": 149 + i * BEAM, "y": 112}, "depth_offset": 0, "solid": False, "layer": "wall"})
        room["floor"] = {"top": 190, "bottom": 340, "walk_top": 242}
        room["camera"] = {**room["camera"], "zoom": 1.5, "bounds": {"x": 0, "y": 96, "w": w, "h": 264}, "outside_fill": "#0a0709"}
    elif look in ("street", "field"):
        room["background"] = [{"sprite": f"wld_sky_{sky}", "pos": {"x": 0, "y": 190}, "repeat_x": True}] + [
            {"sprite": f"wld_px_{sky}_{n}", "pos": {"x": 0, "y": y}, "motion": {"id": f"px_{sky}_{i + 1}", "travel_factor": 0, "camera_factor": c, "repeat_x": True}} for i, (n, y, c) in enumerate(SKY)] + [
            {"sprite": ground or ("wld_ground_gravel" if look == "street" else "wld_ground_grass"), "floor": True},
            {"sprite": "wld_decal_trail_dirt", "pos": {"x": 0, "y": 306}, "repeat_x": True}]
        room["background_motion"] = {"speed": 0, "in_dialogue": "move", "notes": "parallax only (camera_factor)"}
        room["camera"] = {**room["camera"], "zoom": 1.4}
    new += [put(rid, i, q) for i, q in enumerate(pieces)]
    room["props"] = new + room["props"]
    if lamps or ambient:
        S = []
        for i, q in enumerate(lamps):
            v = q.split(",") if isinstance(q, str) else [str(x) for x in q]
            col = next((x for x in v if x.startswith("#")), "#ffbf73")
            v = [float(x) for x in v if not x.startswith("#")]
            S.append({"id": f"lamp_{i}", "at": {"x": v[0], "y": v[1], "h": v[2]}, "radius": v[3], "color": col, "intensity": v[4] if len(v) > 4 else .85, "falloff": "smooth", "glow": .5, "flicker": {"amount": .1, "speed": 5, "seed": i + 1}})
        room["lighting"] = {"ambient": ambient or "#7d7488", "influence": {"background": 1, "characters": .6, "props": 1, "foreground": 1}, "sources": S, "notes": "DRAFT."}
    if notes:
        room["notes"] = notes
    return room


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level", nargs="?")
    ap.add_argument("room", nargs="?")
    ap.add_argument("--look", default="keep", choices=["timber", "street", "field", "keep"])
    ap.add_argument("--put", nargs="*", default=[])
    ap.add_argument("--lamp", nargs="*", default=[])
    ap.add_argument("--ambient")
    ap.add_argument("--sky", default="a", choices=["a", "b", "c"])
    ap.add_argument("--ground")
    ap.add_argument("--list")
    a = ap.parse_args()
    import registry
    have = registry.kit_frames()[0]
    if a.list is not None:
        for n, f in have.items():
            if n.startswith(a.list):
                print(f"{n:44} {f['w'] / K:5.0f} x {f['h'] / K:.0f}")
        return 0
    bad = [q for q in a.put if q.split("@")[0] not in have]
    if bad:
        raise SystemExit("no such approved frame: " + ", ".join(bad))
    f = ROOT / f"content/levels/{a.level}/{a.level}.level.json"
    L = json.loads(f.read_text(encoding="utf-8"))
    dress(next(r for r in L["rooms"] if r["id"] == a.room), a.look, a.put, a.lamp, a.ambient, a.sky, a.ground)
    f.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{a.room}: {len(a.put)} pieces, {len(a.lamp)} lamps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
