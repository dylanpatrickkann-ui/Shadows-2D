#!/usr/bin/env python3
"""Shadows 2D world authoring (Infrastructure Phase 6B): encounters, environmental / utility interactions, exploration
points and quest / encounter templates. Rules: design/rules/narrative.md "Encounters", "Interactions and exploration",
"Templates"; formats: design/rules/enemy-ai.md (encounters), design/rules/content-format.md (props, NPCs, exits).

    python tools/worldfx.py catalog                         enemies, behaviour modules, interaction kinds and who can use them
    python tools/worldfx.py check [LEVEL ...]               encounter / interaction findings (exit 1 on errors)
    python tools/worldfx.py explore LEVEL [ROOM]            exploration points (mandatory vs optional, requirements)
    python tools/worldfx.py template quest|encounter T --id ID [--param k=v ...]   instantiate a template (prints JSON)

Nothing here sets a combat number, a reward value or a narrative outcome: encounters reuse registered enemy types and
their own stats; templates carry TODO text, empty rewards and caller-supplied flags.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402

ROOT = N.ROOT
TEMPLATES = ROOT / "tools" / "world_templates.json"
BOOK_ONE_LEADS = {"evan", "alex", "sophetia"}
# interaction kinds that exist in the engine (UTIL_HANDLERS, useSketchSite, lockpick) and where they live
INTERACTIONS = {
    "telekinesis": {"on": "prop", "utility": "telekinesis", "schema": "prop_telekinesis"},
    "strength": {"on": "prop", "utility": "strength_utility", "schema": "prop_strength"},
    "repair": {"on": "prop", "utility": "repair", "schema": "prop_repair"},
    "arcane": {"on": "prop", "utility": "arcane", "schema": "prop_arcane"},
    "steal": {"on": "prop|npc", "utility": "steal", "schema": "prop_steal"},
    "sketch": {"on": "prop", "utility": None, "ability": ["evan_sketch_creation", "evan_sketch_platform"], "owners": ["evan"], "schema": "prop_sketch"},
    "telepathy": {"on": "npc", "utility": "telepathy", "schema": "npc_telepathy"},
    "charm": {"on": "npc", "utility": "charm", "schema": "npc_charm"},
    "lockpick": {"on": "exit", "utility": "lockpick", "schema": "lockpick"},
}
ENC_WHEN = {"alive_lte", "elapsed_gte", "wave_cleared", "boss_hp_below"}


def _f(sev, code, where, msg, **extra):
    return {"severity": sev, "code": code, "where": where, "msg": msg, **extra}


def owners(kind, ctx):
    I = INTERACTIONS[kind]
    if I.get("owners"):
        return list(I["owners"])
    return list((ctx.utilities.get(I["utility"]) or {}).get("owners") or [])


def catalog(ctx=None):
    ctx = ctx or N.Ctx()
    best = {}
    try:
        cat = N.jload(ROOT / "design/bestiary/enemy_catalog.json")
        for e in cat.get("entries") or []:
            if e.get("existing_engine_id"):
                best[e["existing_engine_id"]] = {"design_id": e.get("design_id"), "name": e.get("name"), "role": e.get("role"), "family": e.get("family")}
    except (OSError, ValueError):
        pass
    enemies = {k: {"name": v.get("name"), "status": v.get("status"), "ai": bool(v.get("ai")), "modules": (v.get("ai") or {}).get("use") or [],
                   "bestiary": best.get(k)} for k, v in sorted(ctx.enemies.items())}
    mods = sorted(p.name.split(".")[0] for p in (ctx.content / "ai").glob("*.ai.json") if not p.name.startswith("_"))
    kinds = {}
    for k, I in INTERACTIONS.items():
        ow = owners(k, ctx)
        kinds[k] = {"on": I["on"], "utility": I.get("utility"), "owners": ow, "book_one": bool(set(ow) & BOOK_ONE_LEADS),
                    "note": None if set(ow) & BOOK_ONE_LEADS else "Book Two onward (book-one-environmental-interactions.md [A]): dormant in Book One"}
    return {"enemies": enemies, "ai_modules": mods, "interactions": kinds, "templates": {t: {"title": v["title"], "params": v.get("params"), "available": v.get("available", True),
            "why": v.get("why")} for t, v in templates().items()}}


# ---------------------------------------------------------------- encounters
def check_encounter(enc, room, level, ctx, where):
    F = []
    W = (room.get("size") or {}).get("w")
    fl = room.get("floor") or {}
    y0, y1 = fl.get("top", 190), fl.get("bottom", 340)
    ids = set()
    if not enc.get("id"):
        F.append(_f("error", "encounter_id", where, "an encounter needs an id"))
    if not enc.get("waves"):
        F.append(_f("error", "no_waves", where, "an encounter needs at least one wave"))
    manual = set()
    for wi, wave in enumerate(enc.get("waves") or []):
        ww = f"{where}: wave {wi}"
        if wave.get("manual"):
            manual.add(wi)
        for k in (wave.get("when") or {}):
            if k not in ENC_WHEN and k not in set(N.vocab()["conditions"]):
                F.append(_f("error", "wave_when", ww, f"unknown wave condition {k!r} (enemy-ai.md: {', '.join(sorted(ENC_WHEN))} or a level condition)"))
        if "wave_cleared" in (wave.get("when") or {}) and wave["when"]["wave_cleared"] >= wi:
            F.append(_f("error", "wave_order", ww, "wave_cleared must name an earlier wave"))
        for si, sp in enumerate(wave.get("spawns") or []):
            sw = f"{ww} spawn {si}"
            et = sp.get("enemy_type")
            if et not in ctx.enemies:
                F.append(_f("error", "unknown_enemy", sw, f"enemy type {et!r} is not registered (content/enemies)"))
            if sp.get("id"):
                if sp["id"] in ids:
                    F.append(_f("error", "duplicate_spawn_id", sw, f"spawn id {sp['id']} is used twice"))
                ids.add(sp["id"])
            pos = sp.get("pos") or {}
            if not ({"x", "y"} <= set(pos)):
                F.append(_f("error", "spawn_pos", sw, "spawn needs pos {x, y}"))
            else:
                if W and not (0 <= pos["x"] <= W):
                    F.append(_f("warning", "spawn_outside", sw, f"x {pos['x']} is outside the room (0–{W})"))
                if not (y0 - 1 <= pos["y"] <= y1 + 1) and not sp.get("enter_from"):
                    F.append(_f("warning", "spawn_off_floor", sw, f"y {pos['y']} is off the walkable floor ({y0}–{y1})"))
            if sp.get("stats"):
                F.append(_f("info", "balance_value", sw, "per-spawn stats multipliers are balancing values (engineer / author only; never set by ChatGPT)"))
            if sp.get("face") and sp["face"] not in ("left", "right"):
                F.append(_f("error", "spawn_face", sw, "face is left or right"))
    for ri, r in enumerate(enc.get("reactions") or []):
        for d in r.get("do") or []:
            if isinstance(d, dict) and "spawn_wave" in d and d["spawn_wave"] not in manual:
                F.append(_f("warning", "spawn_wave_target", f"{where}: reaction {ri}", f"spawn_wave {d['spawn_wave']} is not a manual wave"))
    for m in manual:
        if not any(isinstance(d, dict) and d.get("spawn_wave") == m for r in enc.get("reactions") or [] for d in r.get("do") or []):
            F.append(_f("warning", "manual_wave_unused", f"{where}: wave {m}", "manual wave is never spawned by a reaction"))
    started = enc.get("auto_start") or _starts(enc.get("id"), room, level, ctx)
    if not started:
        F.append(_f("warning", "encounter_never_starts", where, "no auto_start and no start_encounter effect in this level"))
    if enc.get("lock_room") and not room.get("exits"):
        F.append(_f("info", "lock_without_exits", where, "lock_room on a room with no exits changes nothing"))
    for key in ("on_clear", "reset_effects"):
        for ef in enc.get(key) or []:
            if isinstance(ef, dict) and next(iter(ef), None) not in N.EFFECT_KEYS | {"quest"}:
                F.append(_f("error", "unknown_effect", f"{where}: {key}", f"unknown effect {next(iter(ef))!r}"))
    return F


def _starts(eid, room, level, ctx):
    txt = json.dumps(ctx.levels.get(level, {}))
    for d in ctx.dialogues.values():
        txt += json.dumps(d)
    return f'"start_encounter": "{eid}"' in txt


# ---------------------------------------------------------------- interactions
def interactions_of(room):
    """[(kind, holder kind, holder id, config, path)] for every utility / environmental interaction in a room."""
    out = []
    for i, P in enumerate(room.get("props") or []):
        for k in ("telekinesis", "strength", "repair", "arcane", "steal", "sketch"):
            if k in P:
                out.append((k, "prop", P.get("id"), P[k], f"props[{i}]"))
        if "examine" in P:
            out.append(("examine", "prop", P.get("id"), P["examine"], f"props[{i}]"))
    for i, n in enumerate(room.get("npcs") or []):
        for k in ("telepathy", "charm", "steal"):
            if k in n:
                out.append((k, "npc", n.get("id"), n[k], f"npcs[{i}]"))
    for i, e in enumerate(room.get("exits") or []):
        if e.get("lockpick"):
            out.append(("lockpick", "exit", e.get("id"), e["lockpick"], f"exits[{i}]"))
    for i, t in enumerate(room.get("triggers") or []):
        if t.get("interact") or t.get("label"):
            out.append(("interact", "trigger", t.get("id"), t, f"triggers[{i}]"))
    for i, t in enumerate(room.get("interactions") or []):
        out.append((t.get("kind", "interaction"), "interaction", t.get("id"), t, f"interactions[{i}]"))
    return out


def check_interactions(level, ctx):
    F = []
    lv = ctx.levels[level]
    party = set((lv.get("player") or {}).get("party") or [])
    campaign_levels = {l for c in ctx.campaigns.values() for l in c.get("levels") or []}
    book_one = level in campaign_levels or not level.startswith("test_")
    for room in lv.get("rooms") or []:
        for kind, holder, hid, cfg, path in interactions_of(room):
            if kind not in INTERACTIONS:
                continue
            w = f"{ctx.rel(ctx.level_paths[level])}: {room.get('id')}/{path} ({kind})"
            ow = set(owners(kind, ctx))
            if party and not (ow & party):
                F.append(_f("warning", "no_capable_character", w, f"no character in this level's party ({', '.join(sorted(party))}) can use {kind} (owners: {', '.join(sorted(ow))})"))
            if book_one and not level.startswith("test_") and not (ow & BOOK_ONE_LEADS):
                F.append(_f("warning", "book_two_utility", w, f"{kind} belongs to {', '.join(sorted(ow))}: Book Two onward (book-one-environmental-interactions.md [A]). Author decision needed for this Book One route"))
            if not hid:
                F.append(_f("error", "interaction_id", w, "utility targets need stable ids (state is recorded per id)"))
    return F


def exploration_points(level, ctx, room_id=None):
    """Every interactive point of a level (or one room) with what it needs and what it gives, classified as mandatory
    progression (its flag gates an exit or the level end) or optional exploration."""
    lv = ctx.levels[level]
    gating = set()
    for r in lv.get("rooms") or []:
        for e in r.get("exits") or []:
            for k, v in N.cond_refs(e.get("locked_if")):
                if k in ("not_flag", "flag"):
                    gating.add(v)
    for k, v in N.cond_refs((lv.get("player") or {}).get("goal_if")):
        gating.add(v)
    out = []
    for r in lv.get("rooms") or []:
        if room_id and r.get("id") != room_id:
            continue
        for kind, holder, hid, cfg, path in interactions_of(r):
            effs = []
            if isinstance(cfg, dict):
                effs = (cfg.get("effects") or []) + (cfg.get("do") or [])
            sets = [ef["set_flag"] for ef in effs if isinstance(ef, dict) and "set_flag" in ef]
            gives = [(ef["give_item"].get("id") if isinstance(ef["give_item"], dict) else ef["give_item"]) for ef in effs if isinstance(ef, dict) and "give_item" in ef]
            if kind == "lockpick":
                sets.append(cfg.get("flag"))
            pos = None
            src = r.get(path.split("[")[0]) or []
            obj = src[int(path.split("[")[1][:-1])] if src else {}
            if isinstance(obj, dict):
                pos = obj.get("pos") or (obj.get("area") and {"x": obj["area"]["x"] + obj["area"].get("w", 0) / 2, "y": obj["area"]["y"] + obj["area"].get("h", 0) / 2})
            needs = owners(kind, ctx) if kind in INTERACTIONS else []
            cond_ = isinstance(obj, dict) and (obj.get("if") or obj.get("locked_if"))
            out.append({"room": r.get("id"), "kind": kind, "holder": holder, "id": hid, "path": path, "pos": pos, "needs": needs,
                        "if": cond_ or None, "sets": [s for s in sets if s], "gives": gives,
                        "mandatory": bool(set(sets) & gating), "reward": bool(gives)})
    return out


def check_level(level, ctx):
    F = []
    lv = ctx.levels[level]
    for room in lv.get("rooms") or []:
        for i, enc in enumerate(room.get("encounters") or []):
            F += check_encounter(enc, room, level, ctx, f"{ctx.rel(ctx.level_paths[level])}: {room.get('id')}/encounters[{i}] {enc.get('id')}")
    F += check_interactions(level, ctx)
    return F


def check_all(ctx=None, levels=None):
    ctx = ctx or N.Ctx()
    F = []
    for lv in sorted(levels or ctx.levels):
        F += check_level(lv, ctx)
    return F


# ---------------------------------------------------------------- templates
def templates():
    return N.jload(TEMPLATES)["templates"]


def _subst(o, P):
    if isinstance(o, str):
        m = re.fullmatch(r"\$\{(\w+)\}", o)
        if m:
            return P.get(m.group(1))
        return re.sub(r"\$\{(\w+)\}", lambda m: str(P.get(m.group(1), m.group(0))), o)
    if isinstance(o, list):
        return [_subst(x, P) for x in o]
    if isinstance(o, dict):
        return {k: _subst(v, P) for k, v in o.items()}
    return o


def instantiate(tid, qid, params, ctx=None, kind=None):
    """A quest (or encounter) from a template. Objective ids are prefixed per instance only when they would collide; all
    `requires` follow the rename. Titles and journal text are TODO; rewards are empty; flags come from params."""
    ctx = ctx or N.Ctx()
    T = templates().get(tid)
    if not T:
        raise KeyError(f"unknown template {tid}")
    if not T.get("available", True):
        raise ValueError(f"template {tid} is not available: {T.get('why')}")
    if kind and T["kind"] != kind:
        raise ValueError(f"{tid} is a {T['kind']} template")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", qid or ""):
        raise ValueError("ids are snake_case")
    P = {"id": qid}
    for name, spec in (T.get("params") or {}).items():
        if name in params:
            P[name] = params[name]
        elif "default" in spec:
            P[name] = spec["default"]
        elif spec.get("required"):
            raise ValueError(f"template {tid} needs --param {name}=... ({spec.get('doc', '')})")
    body = _subst(copy.deepcopy(T["body"]), P)
    if T["kind"] == "encounter":
        body["id"] = qid
        return body
    if qid in ctx.quests or qid in ctx.items or qid in ctx.dialogues:
        raise ValueError(f"id {qid} is already used")
    q = {"format": "shadows2d.quest/1", "id": qid, "title": params.get("title") or "TODO title", "status": params.get("status", "planning"),
         "design": params.get("design", "P"), **({"lead": P["lead"]} if P.get("lead") else {}), **body,
         "rewards": [], "journal": {"summary": "TODO journal text"}, "notes": f"Created from quest template '{tid}'. Text is TODO; rewards are empty until authored."}
    # optional parameters left empty drop the objectives that need them (e.g. no alternative solution given)
    for st in q.get("stages") or []:
        st["objectives"] = [o for o in st.get("objectives") or [] if None not in [v for _, v in N.cond_refs(o.get("complete_if"))] and None not in (o.get("target") or {}).values()]
        groups = {}
        for o in st["objectives"]:
            if o.get("group"):
                groups.setdefault(o["group"], []).append(o)
        for g, m in groups.items():
            if len(m) == 1:
                m[0].pop("group")
    # integrity: objective ids unique, requirements remapped
    seen, ren = set(), {}
    for s in q.get("stages") or []:
        for o in s.get("objectives") or []:
            if o["id"] in seen:
                new = f"{o['id']}_{len(seen)}"
                ren[o["id"]] = new
                o["id"] = new
            seen.add(o["id"])
    for s in q.get("stages") or []:
        for o in s.get("objectives") or []:
            if o.get("requires"):
                o["requires"] = [ren.get(r, r) for r in o["requires"]]
    return q


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["catalog", "check", "explore", "template"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--id")
    ap.add_argument("--param", action="append", default=[])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ctx = N.Ctx()
    if a.cmd == "catalog":
        print(json.dumps(catalog(ctx), indent=1))
        return 0
    if a.cmd == "check":
        F = check_all(ctx, a.args or None)
        errs = [f for f in F if f["severity"] == "error"]
        if a.json:
            print(json.dumps(F, indent=1))
        else:
            for f in F:
                if f["severity"] != "info":
                    print(f"  {f['severity']:7} [{f['code']}] {f['where']}: {f['msg']}")
            print(f"{len(errs)} error(s), {sum(f['severity'] == 'warning' for f in F)} warning(s)")
            print("OK" if not errs else "FAILED")
        return 1 if errs else 0
    if a.cmd == "explore":
        print(json.dumps(exploration_points(a.args[0], ctx, a.args[1] if len(a.args) > 1 else None), indent=1))
        return 0
    if a.cmd == "template":
        if len(a.args) < 2 or not a.id:
            names = list(json.loads((ROOT / "tools/world_templates.json").read_text(encoding="utf-8"))["templates"])
            print("usage: shadows world template quest|encounter <template> --id <new id> [--param key=value ...]")
            print("templates: " + ", ".join(names))
            return 2
        params = {}
        for p in a.param:
            k, v = p.split("=", 1)
            try:
                params[k] = json.loads(v)
            except ValueError:
                params[k] = v
        try:
            doc = instantiate(a.args[1], a.id, params, ctx, a.args[0])
        except (KeyError, ValueError) as e:
            print("error: " + str(e).strip("'\""), file=sys.stderr)
            return 2
        print(json.dumps(doc, indent=1, ensure_ascii=False))
        return 0


if __name__ == "__main__":
    sys.exit(main())
