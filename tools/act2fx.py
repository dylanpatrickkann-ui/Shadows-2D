#!/usr/bin/env python3
"""Checks for the Act II gameplay foundations (design/rules/act2-systems.md): statuses, factions, tuning, ally actions, memories,
room systems (wards, mist, hazards, plates, stealth, minds, trails, drills), breakable / scry / restrain fragments, encounter
objectives, persistence, tracks and investigations. validate.py runs check_all(); `python tools/act2fx.py` prints the findings,
`python tools/act2fx.py report` lists what uses each system.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = {"defeat", "survive", "protect", "escort", "escape", "investigate", "spar"}
PERSIST = {"once", "repeatable", "resettable", "permanent"}
HAZARD_KINDS = {"fire", "steam", "electric", "toxic", "collapse", "falling", "magic"}
MIND_KINDS = {"human", "warlock", "mist", "repel", "animal"}
DRILL_KINDS = {"evade", "deflect", "hit", "parry", "survive"}
FX_KINDS = {"shot", "ward"}
BOOK_ONE_LEADS = {"evan", "alex", "sophetia"}
SYSTEM_KEYS = ("wards", "mist", "hazards", "plates", "stealth", "minds", "trails", "drills", "markers")


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def _walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)


def rect_ok(a):
    return isinstance(a, dict) and all(isinstance(a.get(k), (int, float)) for k in "xywh") and a["w"] > 0 and a["h"] > 0


def check_all(docs=None):
    """docs: [(rel, type, data)] as validate.py builds them (None = read content/)."""
    E = []
    if docs is None:
        kinds = {"enemy": "enemy", "ai": "ai_module", "level": "level", "ally": "ally_action", "memory": "memory", "dialogue": "dialogue"}
        docs = [(p.relative_to(ROOT), kinds[p.name.split(".")[-2]], json.loads(p.read_text(encoding="utf-8")))
                for p in sorted((ROOT / "content").rglob("*.json")) if len(p.name.split(".")) > 2 and p.name.split(".")[-2] in kinds and not p.name.startswith("_")]
    ST, FA, SY = load("content/rules/status_effects.statuses.json"), load("content/rules/factions.factions.json"), load("content/rules/act2_systems.systems.json")
    status, factions = set(ST["statuses"]), set(FA["factions"])
    needs_mag = {k for k, v in ST["statuses"].items() if v.get("needs_magnitude")}
    enemies = {d["id"] for _, t, d in docs if t == "enemy"}
    memories = {d["id"] for _, t, d in docs if t == "memory"}
    allies = {d["id"] for _, t, d in docs if t == "ally_action"}
    chars = {p.name.split(".")[0] for p in (ROOT / "content/characters").glob("*.char.json")}

    def st(v, w):
        for x in v if isinstance(v, list) else [v]:
            i = x if isinstance(x, str) else (x or {}).get("apply")
            if i not in status:
                E.append(f"{w}: unknown status {i!r}")
            elif i in needs_mag and not (isinstance(x, dict) and x.get("magnitude")):
                E.append(f"{w}: status {i!r} needs a magnitude (its source sets it)")

    for sid, d in ST["statuses"].items():
        if d.get("then") and d["then"] not in status:
            E.append(f"statuses.{sid}: then -> unknown status {d['then']!r}")
        if not d.get("needs_magnitude") and not (d.get("duration_s") or 0) > 0:
            E.append(f"statuses.{sid}: needs duration_s")
    rel = {"hostile", "neutral", "friendly", "afraid"}
    for a, row in FA["relations"].items():
        for b, r in row.items():
            if a not in factions or b not in factions or r not in rel:
                E.append(f"factions.relations.{a}.{b}: unknown faction or relation {r!r}")
    for h, d in FA["heroes"].items():
        for f in [d["default"], *[x["is"] for x in d.get("rules", [])]]:
            if h not in chars or f not in factions:
                E.append(f"factions.heroes.{h}: unknown hero or faction {f!r}")

    def faction(v, where):       # a name, or {default, rules: [{if, is}]}
        if isinstance(v, dict) and not (set(v) <= {"default", "rules"} and v.get("default") and all(set(x) == {"if", "is"} for x in v.get("rules", []))):
            E.append(f"{where}: a faction is a name or {{default, rules: [{{if, is}}]}}")
            return
        for f in [v] if isinstance(v, str) else [v["default"], *[x["is"] for x in v.get("rules", [])]] if isinstance(v, dict) else [v]:
            if f not in factions:
                E.append(f"{where}: unknown faction {f!r}")

    for rel_, t, d in docs:
        if t == "enemy" and d.get("faction") is not None:
            faction(d["faction"], f"{rel_}: faction")
        if t in ("enemy", "ai_module"):
            for x in _walk(d):
                for k in ("projectile", "zone", "hit"):
                    if isinstance(x.get(k), dict) and x[k].get("status") is not None:
                        st(x[k]["status"], f"{rel_}: {k}.status")
                for k in ("self_status",):
                    if k in x:
                        st(x[k], f"{rel_}: {k}")
        if t == "ally_action":
            if d.get("format") != "shadows2d.ally_action/1" or d.get("actor") not in chars:
                E.append(f"{rel_}: format shadows2d.ally_action/1 and a known actor are required")
            if d.get("actor") in BOOK_ONE_LEADS:
                E.append(f"{rel_}: a playable lead is never an ally action's actor (one lead at a time)")
            if (d.get("effect") or {}).get("type") not in FX_KINDS or (d.get("trigger") or {}).get("type") not in ("prompt", "cue"):
                E.append(f"{rel_}: effect.type is one of {sorted(FX_KINDS)}, trigger.type prompt or cue")
            if not d.get("requires"):
                E.append(f"{rel_}: needs requires (the story condition that lets this ally act)")
        if t == "memory" and (d.get("format") != "shadows2d.memory/1" or not d.get("fragments") or not all(f.get("text") for f in d["fragments"])):
            E.append(f"{rel_}: format shadows2d.memory/1 with fragments that have text")
        if t != "level":
            for x in _walk(d) if t == "dialogue" else ():
                _effects(x, E, str(rel_), status, needs_mag, factions, memories, allies, {}, st)
            continue
        inv = d.get("investigations") or {}
        rooms = {r["id"]: r for r in d["rooms"]}
        for i, I in inv.items():
            if not I.get("clues") or (I.get("need") or len(I["clues"])) > len(I["clues"]):
                E.append(f"{rel_}: investigations.{i}: clues, and need <= their number")
        for T in d.get("tracks") or []:
            r = rooms.get(T.get("room"))
            if not r or (T.get("marker") and T["marker"] not in {**(r.get("markers") or {}), **(r.get("spawns") or {})}):
                E.append(f"{rel_}: tracks.{T.get('id')}: unknown room or marker")
        for r in d["rooms"]:
            w = f"{rel_}: {r['id']}"
            for k in ("mist", "hazards", "plates"):
                for h in r.get(k) or []:
                    if not rect_ok(h.get("area")):
                        E.append(f"{w}/{k}.{h.get('id')}: needs area {{x, y, w, h}}")
                    if h.get("status") is not None:
                        st(h["status"], f"{w}/{k}.{h.get('id')}")
            for h in r.get("hazards") or []:
                hw = f"{w}/hazards.{h.get('id')}"
                if h.get("kind") not in HAZARD_KINDS:
                    E.append(f"{hw}: kind one of {sorted(HAZARD_KINDS)}")
                c = h.get("cycle")
                if not c and not h.get("trigger"):
                    E.append(f"{hw}: needs a cycle or a trigger")
                if c and not (0 < c["active_s"] < c["period_s"] and 0 < c["warn_s"] <= c["period_s"] - c["active_s"]):
                    E.append(f"{hw}: cycle needs 0 < active_s < period_s and a warning that fits before it")
                if not c and not (h.get("warn_s") or 0) > 0:
                    E.append(f"{hw}: every trap warns first: warn_s > 0")
            for x in r.get("wards") or []:
                if not (x.get("pos") and (x.get("radius") or 0) > 0):
                    E.append(f"{w}/wards.{x.get('id')}: needs pos and radius")
            ids = {f"npc:{n['id']}" for n in r.get("npcs") or []} | {f"enemy:{s.get('id')}" for e in r.get("encounters") or [] for v in e["waves"] for s in v["spawns"]}
            for x in (r.get("stealth") or {}).get("watchers") or []:
                if x.get("ref") not in ids:
                    E.append(f"{w}/stealth: watcher {x.get('ref')!r} is neither an NPC nor a spawn of this room")
            for m in r.get("minds") or []:
                if m.get("kind") not in MIND_KINDS or not (m.get("pos") or f"npc:{m.get('npc')}" in ids):
                    E.append(f"{w}/minds.{m.get('id')}: kind one of {sorted(MIND_KINDS)}, and pos or a known npc")
            for q in r.get("drills") or []:
                if not q.get("steps") or any(s.get("kind") not in DRILL_KINDS for s in q["steps"]):
                    E.append(f"{w}/drills.{q.get('id')}: steps of kind {sorted(DRILL_KINDS)}")
            for P in r.get("props") or []:
                Y = P.get("scry")
                if Y and (Y.get("device") not in SY["scry"]["devices"] or (Y.get("target") and Y["target"].get("room") not in rooms)):
                    E.append(f"{w}/props.{P.get('id')}: scry.device one of {sorted(SY['scry']['devices'])}, target.room in this level")
                X = (P.get("breakable") or {}).get("explode")
                if X and X.get("status") is not None:
                    st(X["status"], f"{w}/props.{P.get('id')}.explode")
            for e in r.get("encounters") or []:
                ew = f"{w}/encounters.{e.get('id')}"
                if e.get("persistence") is not None and e["persistence"] not in PERSIST:
                    E.append(f"{ew}: persistence one of {sorted(PERSIST)} (absent = legacy)")
                if e.get("rewards") and not e.get("persistence"):
                    E.append(f"{ew}: rewards need persistence, or a revisit could not know they were paid")
                for v in e["waves"]:
                    for s in v["spawns"]:
                        if s.get("faction") is not None:
                            faction(s["faction"], f"{ew}: spawn {s.get('id') or s['enemy_type']}")
                        if s.get("devour_memory") and s["devour_memory"] not in memories:
                            E.append(f"{ew}: devour_memory -> unknown memory {s['devour_memory']!r}")
                R = e.get("resolution")
                if not R:
                    continue
                t_ = R.get("type")
                if t_ not in RES:
                    E.append(f"{ew}: resolution.type one of {sorted(RES)}")
                    continue
                npcs = {n["id"] for q in d["rooms"] for n in q.get("npcs") or []}
                spawns = {s.get("id") for v in e["waves"] for s in v["spawns"]}
                if t_ == "survive" and not (R.get("seconds") or 0) > 0:
                    E.append(f"{ew}: survive needs seconds")
                if t_ in ("protect", "escort") and (not R.get("npcs") or not set(R["npcs"]) <= npcs):
                    E.append(f"{ew}: {t_} needs npcs that exist in this level")
                if t_ == "escort" and R.get("marker") not in (r.get("markers") or {}):
                    E.append(f"{ew}: escort needs a marker of this room")
                if t_ == "escape" and not rect_ok(R.get("area")):
                    E.append(f"{ew}: escape needs an area")
                if t_ == "investigate" and R.get("investigation") not in inv:
                    E.append(f"{ew}: unknown investigation {R.get('investigation')!r}")
                starts_drill = any("drill" in x and x["drill"] != "stop" for q in e.get("reactions") or [] if q.get("on") == "start" for x in q.get("do") or [])
                if t_ == "investigate" and starts_drill and not R.get("trainer"):
                    E.append(f"{ew}: a drill encounter needs resolution.trainer (otherwise knocking the teacher out ends the lesson for good)")
                if R.get("trainer") and R["trainer"] not in spawns:
                    E.append(f"{ew}: trainer {R['trainer']!r} is not a spawn of this encounter")
                if R.get("foe") and R["foe"] not in spawns:
                    E.append(f"{ew}: foe {R['foe']!r} is not a spawn of this encounter")
                if t_ == "spar" and not 0 < (R.get("hp_below") or 0) < 1:
                    E.append(f"{ew}: spar needs hp_below between 0 and 1 (nobody dies in training)")
        for x in _walk(d):
            _effects(x, E, str(rel_), status, needs_mag, factions, memories, allies, inv, st)
    return E


def _effects(x, E, w, status, needs_mag, factions, memories, allies, inv, st):
    if isinstance(x.get("status"), dict) and x["status"].get("apply"):
        st(x["status"], f"{w}: status effect")
    if isinstance(x.get("allegiance"), dict) and not {x["allegiance"].get("from"), x["allegiance"].get("toward")} <= factions:
        E.append(f"{w}: allegiance names an unknown faction")
    if isinstance(x.get("memory"), str) and x["memory"] not in memories:
        E.append(f"{w}: unknown memory {x['memory']!r}")
    if isinstance(x.get("ally_action"), str) and x["ally_action"] not in allies:
        E.append(f"{w}: unknown ally action {x['ally_action']!r}")
    c = x.get("clue")
    if isinstance(c, dict) and inv and c.get("id") not in (inv.get(c.get("investigation")) or {}).get("clues", []):
        E.append(f"{w}: clue {c} is not listed in its investigation")


def report():
    for p in sorted((ROOT / "content/levels").glob("*/*.level.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for r in d["rooms"]:
            used = [k for k in SYSTEM_KEYS if r.get(k)] + [f"{e['id']}:{e['resolution']['type']}" for e in r.get("encounters") or [] if e.get("resolution")]
            if used:
                print(f"{d['id']}/{r['id']}: {', '.join(used)}")


if __name__ == "__main__":
    if sys.argv[1:] == ["report"]:
        report()
    else:
        F = check_all()
        print("\n".join(F) or "OK")
        sys.exit(1 if F else 0)
