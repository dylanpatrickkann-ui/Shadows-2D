#!/usr/bin/env python3
"""The one place that knows which levels and artwork the game loads, and under which name (design/rules/art-registry.md).

    python tools/registry.py            # check and summary
    python tools/registry.py --free     # the next free kit number ("im")

Masters: content/level_registry.json (level exceptions) and art/registry.json (sheets, casts, kits, legacy names). The page
(tools/build_prototype.py), the Godot export (tools/godot/build_content.py), the room renderer, the Studio and the AI context all read
them through this module. New content registers itself:

  level   any content/levels/<id>/<id>.level.json
  cast    any art/atlases/prototype/atlas_meta.json entry with "chars" and "src"
  kit     any art/atlases/prototype/<name>.json with "frames", "atlas" and the next free "im"
"""
import copy
import json
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTO = "art/atlases/prototype/"


def _read(root, rel):
    return json.loads((Path(root) / rel).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- levels
@lru_cache(maxsize=4)
def level_files(root=ROOT):
    """{id: repo path} of every level, templates left out."""
    out = {}
    for f in sorted((Path(root) / "content/levels").glob("*/*.level.json")):
        if not f.name.startswith("_") and not f.parent.name.startswith("_"):
            out[json.loads(f.read_text(encoding="utf-8"))["id"]] = f.relative_to(root).as_posix()
    return out


def unlisted_levels(root=ROOT):
    """Level folders no constant of tools/proto_map.py names: the page gets them as a group (XLV)."""
    from proto_map import MAP
    named = {v[1] for v in MAP.values() if v[0] == "file"}
    return {i: f for i, f in level_files(root).items() if f not in named and not Path(f).parent.name.startswith("act2_")}


def level_settings(level, reg):
    """What the engines need to know about a level besides its rooms: one rule, then the level's exceptions."""
    P = level.get("player") or {}
    T = {"goal": P.get("goal_room") or P.get("start_room"), "start": P.get("start_room"), "spawn": P.get("start_spawn"), "goalText": level.get("goal"),
         "title": level.get("title"), "dis": P.get("disabled"), "party": P.get("party"), "hero": P.get("hero"), "roster": P.get("roster"),
         "leadRosters": P.get("lead_rosters"), "end": level.get("end"), "tracks": level.get("tracks"), "investigations": level.get("investigations"),
         "koText": P.get("knockout_text"), "showGoal": bool(P.get("show_goal")), "cine": P.get("hud") is False, "perc": level.get("perception"),
         "entryFrom": P.get("entry_from"), "appearance": P.get("appearance"), "drunk": P.get("status") == "drunk", "drunkBarks": P.get("drunk_barks"),
         "hudMarksSuffix": P.get("hud_marks_suffix"), "marks": P.get("marks"), "controlHints": P.get("control_hints")}
    own = reg["levels"].get(level["id"], {})
    T |= {k: v for k, v in own.items() if k != "style"}
    T["key"] = own.get("key", level["id"])
    return {k: v for k, v in T.items() if v is not None and v is not False}


def level_table(root=ROOT):
    """{id: settings} for the page; "style": per-room exceptions of the registry (the room's own "style" comes from its level)."""
    reg = _read(root, "content/level_registry.json")
    out = {}
    for i, f in level_files(root).items():
        out[i] = level_settings(_read(root, f), reg)
        if style := reg["levels"].get(i, {}).get("style"):
            out[i]["style"] = style
    return out


def page_levels(root=ROOT):
    return {"levels": level_table(root), "room_styles": _read(root, "content/level_registry.json")["room_styles"]}


def page_unlisted(root=ROOT):
    return {i: _read(root, f) for i, f in unlisted_levels(root).items()}


def page_unlisted_dialogue(root=ROOT):
    out = {}
    for f in unlisted_levels(root).values():
        for d in sorted((Path(root) / f).parent.glob("dialogue/*.dialogue.json")):
            J = json.loads(d.read_text(encoding="utf-8"))
            out[J["id"]] = {k: v for k, v in J.items() if k != "_layout"}
    return out


def level_key(level_id, root=ROOT):
    return _read(root, "content/level_registry.json")["levels"].get(level_id, {}).get("key", level_id)


def room_styles(level, reg):
    """{room: {"d": how its background is drawn, "grid": place on the minimap}}"""
    own = reg["levels"].get(level["id"], {}).get("style", {})
    out = {}
    for r in level["rooms"]:
        s = {"d": "res", "grid": [0, 0]} | reg["room_styles"].get(r["id"], {}) | (r.get("style") or {}) | own.get(r["id"], {})
        out[r["id"]] = {"d": s["d"], "grid": s["grid"]}
    return out


# ---------------------------------------------------------------- artwork
def art(root=ROOT):
    """art/registry.json plus the casts and kits that describe themselves. Image paths are repo paths."""
    R = _read(root, "art/registry.json")
    meta = _read(root, PROTO + "atlas_meta.json")
    here = {s["sheet"] for s in R["sheets"]} | {s["meta"] for s in R["late_sheets"].values()} | set(R["casts"])
    for k, m in meta.items():
        if k not in here and isinstance(m, dict) and m.get("chars") and m.get("src"):
            R["casts"][k] = m["src"] if "/" in m["src"] else PROTO + m["src"]
    known = {q["kit"] for q in R["kits"]}
    new = []
    for f in sorted((Path(root) / PROTO).glob("*.json")):
        if f.stem in known or f.stem in ("atlas_meta", "atlas_trim"):
            continue
        J = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(J, dict) and isinstance(J.get("im"), int) and J.get("atlas") and J.get("frames"):
            new.append((J["im"], {"kit": f.stem, "image": PROTO + J["atlas"], **({"anims": True} if J.get("anims") else {})}))
    for im, q in sorted(new, key=lambda n: (n[0], n[1]["kit"])):
        if im != len(R["kits"]):
            raise SystemExit(f"art/atlases/prototype/{q['kit']}.json: \"im\" is {im}, the next free kit number is {len(R['kits'])}")
        R["kits"].append(q)
    return R


def kit_data(root=ROOT, reg=None):
    """{kit: its json}; haven_env is the base every other kit adds to."""
    return {q["kit"]: _read(root, f"{PROTO}{q['kit']}.json") for q in (reg or art(root))["kits"]}


def page_art(root=ROOT):
    """The registry for the page: images as @asset: references, level names as the page's keys."""
    R = {k: v for k, v in art(root).items() if k not in ("_notes", "format")}
    tag = "@asset:".__add__
    for s in R["sheets"]:
        for k in ("image", "illustrated"):
            if k in s:
                s[k] = tag(s[k])
    for s in R["late_sheets"].values():
        s["src"] = tag(s["src"])
        if "levels" in s:
            s["levels"] = [level_key(i, root) for i in s["levels"]]
    R["casts"] = {k: tag(v) for k, v in R["casts"].items()}
    for q in R["kits"]:
        q["image"] = tag(q["image"])
    R["prop_board"]["image"] = tag(R["prop_board"]["image"])
    return R


def page_kits(root=ROOT):
    """Kit data for the page; the base kit and Alex's combat effects have constants of their own (HENV, ACFX)."""
    return {k: {a: J[a] for a in ("frames", "types", "facades", "floors", "anims") if a in J} for k, J in kit_data(root).items() if k not in ("haven_env", "alex_combat_fx")}


# ---------------------------------------------------------------- the same registrations, worked out for a runtime without the page
def _logical(m):
    """An atlas entry in logical pixels, as loadAtlas leaves it."""
    m = copy.deepcopy(m)
    r = m.get("res", 1)
    if r > 1:
        m["acell"], m["cell"] = m["cell"], m["cell"] / r
        for k in ("ax", "ay"):
            if k in m:
                m[k] = m[k] / r
        if m.get("cw"):
            m["acw"], m["cw"] = m["cw"], m["cw"] / r
    return m


def runtime_tables(root=ROOT, drafts=None):
    """levels, atlases (sheets with their grids), the name -> sheets lists (spr, nsh, ns, chk, castset), character meta and kit images."""
    R, reg = art(root), _read(root, "content/level_registry.json")
    M = {k: v for k, v in _read(root, PROTO + "atlas_meta.json").items()}
    atlases, sets = [], {"SPR": {}, "NSH": {}, "NS": {}, "CHK": {}, "CAST": {}}

    def load(m, image, into, skip=None):
        c = {"src": image, "cell": m.get("acell") or m["cell"], "cw": m.get("acw") or m.get("cw") or m.get("acell") or m["cell"], "res": m.get("res", 1), "cols": m["cols"],
             "names": m["names"], "skip": skip, "left": {}}
        for x in (m.get("chars") or {}).values():
            c["left"].update(x.get("left") or {})
        atlases.append(c)
        into.append(len(atlases) - 1)

    for s in R["sheets"]:
        m = _logical(s.get("grid") or M[s["sheet"]])
        if "grid" not in s:
            M[s["sheet"]] = m
        L = []
        if s.get("illustrated"):
            load(m, s["image"], L, list(m["illustrated"]["names"]))
            load(_logical(m["illustrated"]), s["illustrated"], L)
        else:
            load(m, s["image"], L)
        for a in s.get("as", []):
            o, k = a.split(".")
            sets[o][k] = L
        if s.get("cast"):
            for c, x in m["chars"].items():
                sets["NSH"][c] = L
                M[c] = {**x, "cell": m["cell"], "ax": m["ax"], "ay": m["ay"]}
    for k, q in R["companions"].items():
        h = M[q["hero"]]
        base = M[q["extends"]]["chars"][k] if q.get("extends") else {}
        M[k] = {**base, "anims": q["anims"], "fps": q["fps"], "source": q["source"], "cell": h["cell"], "ax": h["ax"], "ay": h["ay"]}
        sets["NSH"][k] = sets["SPR"][q["hero"]]
    for old, new in R["legacy_alias"].items():
        if old in M and old in sets["NSH"]:
            M[new], sets["NSH"][new] = M[old], sets["NSH"][old]
    for k, image in R["casts"].items():
        A = M[k]
        r = A.get("res", 1)
        L = sets["CAST"][k] = []
        for c, x in A["chars"].items():
            sets["NSH"][c] = L
            M[c] = {**x, "cell": A["cell"] / r, "cw": (A.get("cw") or A["cell"]) / r, "ax": A["ax"] / r, "ay": A["ay"] / r, "_cast": k}
    late = {}
    for k, s in R["late_sheets"].items():
        if s["meta"] not in late:   # one sheet may serve a hero and a story character
            late[s["meta"]] = M[s["meta"]] = _logical(M[s["meta"]])
        m = late[s["meta"]]
        if s["into"] == "SPR":
            L = sets["SPR"].setdefault(s.get("merge") or k, [])
        else:
            L = sets["NSH"][s["replaces"]] = sets["NSH"][s["meta"]] = []
            M[s["replaces"]] = m
        load(m, s["src"], L)
    for k, image in R["casts"].items():
        M[k] = _logical(M[k])
        load(M[k], image, sets["CAST"][k])
    keep = ("cell", "cw", "ax", "ay", "res", "anims", "fps", "hold_last", "no_mirror", "no_shadow", "restart_on_change", "role", "seating", "eye", "_cast")
    levels = {}
    for i, f in level_files(root).items():
        J = (drafts or {}).get(i) or _read(root, f)
        levels[i] = level_settings(J, reg) | {"styles": room_styles(J, reg)}
    kits = kit_data(root, R)
    anims = {}
    for q in R["kits"]:
        if q.get("anims"):
            anims |= kits[q["kit"]].get("anims") or {}
    return {"levels": levels, "atlases": atlases, "spr": sets["SPR"], "nsh": sets["NSH"], "ns": sets["NS"]["npc"], "chk": sets["CHK"]["chk"], "castset": sets["CAST"],
            "meta": {k: {f: m[f] for f in keep if f in m} for k, m in M.items() if isinstance(m, dict) and (m.get("anims") or m.get("cell") is not None)},
            "kit_images": [q["image"] for q in R["kits"]], "anims": anims, "propr": R["prop_board"]["cells"], "charmap": R["npc_cells"], "charname": R["npc_names"],
            "npcgest": R["npc_gestures"]}


def kit_frames(root=ROOT):
    """(frames with their kit's number, facades, floors, building types): the union the engines draw from; a later kit wins."""
    R = art(root)
    frames, facades, floors, types = {}, {}, {}, {}
    for im, q in enumerate(R["kits"]):
        J = _read(root, f"{PROTO}{q['kit']}.json")
        for k, f in J["frames"].items():
            frames[k] = {**f, "im": im}
        facades.update(J.get("facades") or {})
        floors.update(J.get("floors") or {})
        types.update(J.get("types") or {})
    return frames, facades, floors, types


def main():
    R = art()
    if "--free" in sys.argv:
        return print(len(R["kits"]))
    bad = [p for p in [s["image"] for s in R["sheets"]] + [s["src"] for s in R["late_sheets"].values()] + list(R["casts"].values()) + [q["image"].split("#")[0] for q in R["kits"]]
           if not (ROOT / p).is_file()]
    keys = [v["key"] for v in level_table().values()]
    bad += [f"level key {k} is used twice" for k in set(keys) if keys.count(k) > 1]
    bad += [f"content/level_registry.json names {i}, which has no level file" for i in _read(ROOT, "content/level_registry.json")["levels"] if i not in level_files()]
    for b in bad:
        print("ERROR", b)
    print(f"{len(keys)} levels ({len(unlisted_levels())} picked up from their folder), {len(R['sheets'])} sheets, {len(R['late_sheets'])} late sheets, {len(R['casts'])} casts, {len(R['kits'])} kits; "
          f"next free kit number {len(R['kits'])}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
