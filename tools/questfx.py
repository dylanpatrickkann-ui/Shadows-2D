#!/usr/bin/env python3
"""Shadows 2D quest framework (Infrastructure Phase 6B): Python mirror of engine/shared/questfx.js, quest validation,
journal preview, graphs and the CLI. Rules: design/rules/narrative.md "Quests"; approved framework:
design/rules/book-one-quest-items.md [A rules].

    python tools/questfx.py check [ID ...]          validate quest masters (exit 1 on errors)
    python tools/questfx.py report [--out DIR]      build/reports/quest_report.{json,md}
    python tools/questfx.py graph ID [--mermaid]    stages, objectives, dependencies and alternatives
    python tools/questfx.py journal [--state CFG]   journal rows for a configured state (Python mirror)
    python tools/questfx.py types                   objective types the engine supports, and what each needs

Quest state is stored ONLY in namespaced story flags (`quest:<id>:...`, see engine/shared/questfx.js), so the existing
save, checkpoint and roster code keeps it; there is no second progression store. tests/questfx/vectors.json holds this
mirror and the engine runtime to the same results.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402

ROOT = N.ROOT
FORMAT = "shadows2d.quest/1"
STATES = ["unavailable", "available", "active", "ready", "completed", "failed", "archived"]
CATEGORIES = ["main", "side", "hidden", "companion", "bounty"]
STATUSES = ["implemented", "planning"]   # planning records are never injected into the game
# objective types: the engine mechanic each relies on (only mechanics that exist), what the target needs, and how it
# completes on its own. Types with no automatic completion need complete_if, on, or an explicit quest effect.
TYPES = {
    "talk": {"mechanic": "NPC conversation (evNpc) / dialogue node (evHook dialogue_node)", "target": ["npc|dialogue"], "auto": "on"},
    "reach": {"mechanic": "room entry (evHook room_enter)", "target": ["room"], "auto": "on"},
    "inspect": {"mechanic": "interact trigger / note setting a flag", "target": [], "auto": None},
    "discover": {"mechanic": "discovery flag", "target": ["flag"], "auto": "cond"},
    "acquire": {"mechanic": "inventory (has_item)", "target": ["item"], "auto": "cond"},
    "deliver": {"mechanic": "dialogue take_item + flag or quest effect", "target": ["item", "npc"], "auto": None},
    "use_utility": {"mechanic": "exploration utility success (evHook utility)", "target": ["utility"], "auto": "on"},
    "defeat": {"mechanic": "encounter clear (evHook encounter_clear)", "target": ["room"], "auto": "on"},
    "clear_encounter": {"mechanic": "encounter clear (evHook encounter_clear)", "target": ["room"], "auto": "on"},
    "survive": {"mechanic": "encounter clear (waves with when: elapsed_gte)", "target": ["room"], "auto": "on"},
    "activate": {"mechanic": "interact trigger / utility state flag", "target": [], "auto": None},
    "repair": {"mechanic": "repair utility state (utility:...:repaired) - Book Two utility", "target": [], "auto": None},
    "complete_dialogue": {"mechanic": "dialogue node reached (evHook dialogue_node)", "target": ["dialogue"], "auto": "on"},
    "complete_cinematic": {"mechanic": "cinematic end (evHook cinematic_end)", "target": ["cinematic"], "auto": "on"},
    "complete_quest": {"mechanic": "another quest's state", "target": ["quest"], "auto": "cond"},
    "condition": {"mechanic": "any condition", "target": [], "auto": None},
    "escort": {"mechanic": "follower arrival (evHook follower_arrive; engine/shared/followfx.js)", "target": ["npc", "room"], "auto": "on"},
    "protect": {"mechanic": "encounter clear while the follower is with the leader (guard; no NPC health exists)", "target": ["npc", "room"], "auto": "on"},
}
# requested but NOT exposed: no engine mechanic exists yet (design/rules/narrative.md "Unsupported objective types")
UNSUPPORTED = {}   # Phase 7A: escort and protect are supported through the follower framework
TRIGGERS = ["room_enter", "npc", "dialogue_node", "flag", "item", "encounter_clear", "utility", "cinematic_end", "event_end", "follower_arrive"]   # objectives use complete_quest for other quests
REWARD_EFFECTS = {"give_item", "add_marks", "transfer_marks", "xp", "set_flag", "objective", "quest", "bark"}   # values are authored, never defaulted
BOOK_ONE_LEADS = {"evan", "alex", "sophetia"}


def K(q, k):
    return f"quest:{q}:{k}"


# ---------------------------------------------------------------- runtime mirror (engine/shared/questfx.js)
def quests_of(ctx, runtime=True):
    qs = (ctx.quests if ctx else {}) or {}
    return {k: v for k, v in qs.items() if not runtime or v.get("status", "implemented") == "implemented"}


def stages_of(q):
    return q.get("stages") or [{"id": "main", "objectives": q.get("objectives") or []}]


def all_objectives(q):
    out = []
    for si, s in enumerate(stages_of(q)):
        for o in s.get("objectives") or []:
            out.append({"stage": s.get("id"), "si": si, **o})
    return out


def trigger_of(o):
    if o.get("on"):
        return o["on"]
    t, typ = o.get("target") or {}, o.get("type")
    enc = lambda: ["encounter_clear", {"room": t["room"], **({"encounter": t["encounter"]} if t.get("encounter") else {})}] if t.get("room") else None
    dn = lambda: ["dialogue_node", {"dialogue": t["dialogue"], **({"node": t["node"]} if t.get("node") else {})}] if t.get("dialogue") else None
    return {"talk": lambda: ["npc", {"npc": t["npc"]}] if t.get("npc") else dn(),
            "reach": lambda: ["room_enter", {"room": t["room"], **({"level": t["level"]} if t.get("level") else {})}] if t.get("room") else None,
            "use_utility": lambda: ["utility", {"utility": t["utility"]}] if t.get("utility") else None,
            "defeat": enc, "clear_encounter": enc, "survive": enc, "complete_dialogue": dn,
            "complete_cinematic": lambda: ["cinematic_end", {"cinematic": t["cinematic"]}] if t.get("cinematic") else None,
            "escort": lambda: ["follower_arrive", {"npc": t["npc"], "room": t["room"], **({"marker": t["marker"]} if t.get("marker") else {})}] if t.get("npc") and t.get("room") else None,
            "protect": enc}.get(typ, lambda: None)()


def guard_of(o):
    """A trigger completes the objective only while this holds (`while`, or protect's follower-with-leader guard)."""
    if o.get("while"):
        return o["while"]
    t = o.get("target") or {}
    if o.get("type") == "protect" and t.get("npc"):
        return {"follower": {"id": t["npc"], "with_leader": True}}
    return None


def cond_of(o):
    if o.get("complete_if"):
        return o["complete_if"]
    t, typ = o.get("target") or {}, o.get("type")
    if typ == "discover" and t.get("flag"):
        return {"flag": t["flag"]}
    if typ == "acquire" and t.get("item"):
        return {"has_item": t["item"]}
    if typ == "complete_quest" and t.get("quest"):
        return {"quest": {"id": t["quest"], "state": "completed"}}
    return None


class Host:
    """The mirror's view of the engine host H over a narrcore.State."""

    def __init__(self, st: N.State, ctx=None, quests=None, level=None, runtime=True):
        self.st, self.ctx = st, ctx
        self.quests = quests if quests is not None else quests_of(ctx, runtime)
        self.level = level
        self.events = []

    def on(self, f):
        return bool(self.st.flags.get(f))

    def set(self, f):
        self.st.flags[f] = 1

    def clear(self, f):
        self.st.flags.pop(f, None)

    def cond(self, c):
        return N.cond(c, self.st, self)

    def run(self, effects):
        if effects:
            N.apply_effects(effects, self.st, self, mode="sim")

    def party_ok(self, q):
        return not q.get("lead") or not self.st.party or q["lead"] in self.st.party

    def notify(self, kind, data):
        self.events.append({"kind": kind, **data})

    # narrcore asks the ctx for quests when it evaluates quest conditions
    @property
    def characters(self):
        return self.ctx.characters if self.ctx else {}


def _host(st, ctx):
    if isinstance(ctx, Host):
        return ctx
    return Host(st, ctx)


def obj_done(H, q, oid):
    return H.on(K(q["id"], "obj:" + oid))


def stage_satisfied(H, q, s):
    groups = {}
    for o in s.get("objectives") or []:
        if o.get("group"):
            groups.setdefault(o["group"], []).append(o)
            continue
        if not o.get("optional") and not obj_done(H, q, o["id"]):
            return False
    return all(any(obj_done(H, q, o["id"]) for o in g) for g in groups.values())


def current_stage(H, q):
    S = stages_of(q)
    for i, s in enumerate(S):
        if not stage_satisfied(H, q, s):
            return i
    return len(S)


def required_done(H, q):
    return current_stage(H, q) >= len(stages_of(q))


def objective_open(H, q, o):
    if obj_done(H, q, o["id"]) or o["si"] > current_stage(H, q):
        return False
    if any(not obj_done(H, q, r) for r in o.get("requires") or []):
        return False
    if o.get("group"):
        st = stages_of(q)[o["si"]]
        if any(x.get("group") == o["group"] and x["id"] != o["id"] and obj_done(H, q, x["id"]) for x in st.get("objectives") or []):
            return False
    return True


def state(qid, H):
    q = H.quests.get(qid)
    if not q:
        return "unavailable"
    for k, s in (("archived", "archived"), ("done", "completed"), ("failed", "failed")):
        if H.on(K(qid, k)):
            return s
    if H.on(K(qid, "active")):
        return "ready" if required_done(H, q) and q.get("turn_in") else "active"
    if q.get("available_if") and not H.cond(q["available_if"]):
        return "unavailable"
    return "available"


def start(qid, H):
    q = H.quests.get(qid)
    if not q or state(qid, H) != "available":
        return False
    H.set(K(qid, "active"))
    H.notify("quest", {"quest": qid, "state": "active"})
    H.run(q.get("on_start"))
    progress(H, q)
    return True


def complete_objective(qid, oid, H, force=False):
    q = H.quests.get(qid)
    if not q or state(qid, H) not in ("active", "ready"):
        return False
    o = next((x for x in all_objectives(q) if x["id"] == oid), None)
    if not o or obj_done(H, q, oid):
        return False
    if not force and not objective_open(H, q, o):
        return False
    H.set(K(qid, "obj:" + oid))
    H.notify("objective", {"quest": qid, "objective": oid})
    H.run(o.get("on_complete"))
    if o.get("group"):
        for x in all_objectives(q):
            if x.get("group") == o["group"] and x["id"] != oid and x.get("on_skip"):
                H.run(x["on_skip"])
    return True


def _has(H, iid):
    return H.st.has(iid)


def cleanup(H, q):
    for it in q.get("items") or []:
        iid = it if isinstance(it, str) else it["id"]
        to = isinstance(it, dict) and it.get("transfer_to")
        if to and to in H.quests and state(to, H) not in ("completed", "failed", "archived"):
            continue
        if isinstance(it, dict) and it.get("evidence") and _has(H, iid):
            H.set(K(q["id"], "ev:" + iid))
        if _has(H, iid):
            H.st.inv = [i for i in H.st.inv if i["id"] != iid]


def complete(qid, H, force=False):
    q = H.quests.get(qid)
    if not q or state(qid, H) not in ("active", "ready"):
        return False
    if not force and not required_done(H, q):
        return False
    H.set(K(qid, "done"))
    cleanup(H, q)
    if not H.on(K(qid, "paid")):
        H.set(K(qid, "paid"))
        H.run(q.get("rewards"))
    n = 1
    while H.on(K(qid, f"run:{n}")):
        n += 1
    H.set(K(qid, f"run:{n}"))
    H.run(q.get("on_complete"))
    H.notify("quest", {"quest": qid, "state": "completed"})
    return True


def fail(qid, H):
    q = H.quests.get(qid)
    if not q or not q.get("can_fail") or state(qid, H) not in ("active", "ready"):   # failure only where designed
        return False
    H.set(K(qid, "failed"))
    cleanup(H, q)
    H.run(q.get("on_fail"))
    H.notify("quest", {"quest": qid, "state": "failed"})
    return True


def archive(qid, H):
    if state(qid, H) not in ("completed", "failed"):
        return False
    H.set(K(qid, "archived"))
    return True


def reset(qid, H):
    q = H.quests.get(qid)
    if not q or not q.get("repeatable") or state(qid, H) not in ("completed", "archived"):
        return False
    runs = 0
    while H.on(K(qid, f"run:{runs + 1}")):
        runs += 1
    mx = (q["repeatable"] or {}).get("max") if isinstance(q["repeatable"], dict) else None
    if mx and runs >= mx:
        return False
    for f in list(H.st.flags):
        if f.startswith(K(qid, "")) and not re.search(r":run:\d+$", f) and ":ev:" not in f:
            H.clear(f)
    return True


def progress(H, q):
    if not H.party_ok(q):
        return
    if state(q["id"], H) not in ("active", "ready"):
        return
    if q.get("fail_if") and H.cond(q["fail_if"]):
        fail(q["id"], H)
        return
    for o in all_objectives(q):   # objective-level failure / retry (Phase 7A; engine questfx.js progress())
        if not o.get("fail_if"):
            continue
        rk = K(q["id"], "retry:" + o["id"])
        if not objective_open(H, q, o) or not H.cond(o["fail_if"]):
            if H.on(rk):
                H.clear(rk)
            continue
        if H.on(rk):
            continue
        H.set(rk)
        H.notify("objective_failed", {"quest": q["id"], "objective": o["id"], "retry": bool(o.get("retry"))})
        H.run(o.get("on_fail"))
        if not o.get("retry") and fail(q["id"], H):
            return
    changed, guard = True, 0
    while changed and guard < 32:
        changed, guard = False, guard + 1
        for o in all_objectives(q):
            c = cond_of(o)
            if c and objective_open(H, q, o) and H.cond(c):
                complete_objective(q["id"], o["id"], H)
                changed = True
    if not q.get("turn_in") and required_done(H, q) and (not q.get("complete_if") or H.cond(q["complete_if"])):
        complete(q["id"], H)


def tick(H):
    for qid, q in H.quests.items():
        if (q.get("start") or {}).get("when") and H.party_ok(q) and state(qid, H) == "available" and H.cond(q["start"]["when"]):
            start(qid, H)
        progress(H, q)


def hook(typ, data, H):
    data = {"level": H.level, **(data or {})}
    for qid, q in H.quests.items():
        if not H.party_ok(q) or state(qid, H) not in ("active", "ready"):
            continue
        for o in all_objectives(q):
            tr = trigger_of(o)
            g = guard_of(o)
            if tr and tr[0] == typ and all(data.get(k) == v for k, v in (tr[1] or {}).items()) and objective_open(H, q, o) and (not g or H.cond(g)):
                complete_objective(qid, o["id"], H)
        progress(H, q)


# ---------------------------------------------------------------- narrcore hooks (conditions / effects)
def _H(st, ctx):
    if isinstance(ctx, Host):
        ctx.st = st
        return ctx
    return Host(st, ctx if isinstance(ctx, N.Ctx) else None)


def cond(k, v, st, ctx=None):
    H = _H(st, ctx)
    if k == "quest":
        s, want = state(v.get("id"), H), v.get("state", "completed")
        return s in want if isinstance(want, list) else s == want
    if k == "objective":
        q = H.quests.get(v.get("quest"))
        d = bool(q) and obj_done(H, q, v.get("id"))
        return (not d) if v.get("done") is False else d
    return True


def explain_leaf(k, v, st, ctx=None):
    H = _H(st, ctx)
    if k == "quest":
        want = v.get("state", "completed")
        return f"quest {v.get('id')} is {state(v.get('id'), H)} (needs {' or '.join(want) if isinstance(want, list) else want})"
    q = H.quests.get(v.get("quest"))
    return f"objective {v.get('quest')}/{v.get('id')} is {'done' if q and obj_done(H, q, v.get('id')) else 'not done'}"


def effect(v, st, ctx=None, mode="sim"):
    H = _H(st, ctx)
    if not isinstance(v, dict):
        return False
    if v.get("start"):
        return start(v["start"], H)
    if v.get("objective"):
        return complete_objective(v.get("quest"), v["objective"], H, bool(v.get("force")))
    if v.get("complete"):
        return complete(v["complete"], H, bool(v.get("force")))
    if v.get("fail"):
        return fail(v["fail"], H)
    if v.get("archive"):
        return archive(v["archive"], H)
    if v.get("reset"):
        return reset(v["reset"], H)
    return False


def force_state(st, qid, s, ctx=None):
    H = _H(st, ctx)
    q = H.quests.get(qid)
    if not q:
        return False
    for f in list(st.flags):
        if f.startswith(K(qid, "")):
            st.flags.pop(f)
    if s in ("available", "unavailable"):
        return True
    H.set(K(qid, "active"))
    if s in ("ready", "completed", "archived", "failed"):
        objs = all_objectives(q)
        for o in objs:
            if not o.get("optional") and (not o.get("group") or not any(x.get("group") == o["group"] and x["id"] < o["id"] for x in objs)):
                H.set(K(qid, "obj:" + o["id"]))
    if s in ("completed", "archived"):
        for k in ("done", "paid", "run:1"):
            H.set(K(qid, k))
    if s == "archived":
        H.set(K(qid, "archived"))
    if s == "failed":
        H.set(K(qid, "failed"))
    return True


def objectives(qid, H):
    q = H.quests.get(qid)
    if not q:
        return []
    return [{"id": o["id"], "stage": o["stage"], "title": o.get("title") or o["id"], "type": o.get("type"), "optional": bool(o.get("optional")),
             "group": o.get("group"), "done": obj_done(H, q, o["id"]), "open": objective_open(H, q, o)} for o in all_objectives(q)]


def summary(H):
    out = []
    for qid, q in H.quests.items():
        s = state(qid, H)
        if q.get("category") == "hidden" and s in ("available", "unavailable"):
            continue
        out.append({"id": qid, "title": q.get("title") or qid, "state": s, "lead": q.get("lead"), "category": q.get("category") or "side",
                    "objectives": objectives(qid, H),
                    "evidence": [i["id"] for i in q.get("items") or [] if isinstance(i, dict) and i.get("evidence") and H.on(K(qid, "ev:" + i["id"]))]})
    return out


def journal(H):
    """Journal text as the game would group it (Active / Completed / Failed), with the authored journal strings."""
    rows = {"Active": [], "Completed": [], "Failed": []}
    for r in summary(H):
        q = H.quests[r["id"]]
        j = q.get("journal") or {}
        if r["state"] in ("active", "ready"):
            rows["Active"].append({**r, "text": j.get("summary", ""), "ready": r["state"] == "ready"})
        elif r["state"] in ("completed", "archived"):
            rows["Completed"].append({**r, "text": j.get("completed") or j.get("summary", "")})
        elif r["state"] == "failed":
            rows["Failed"].append({**r, "text": j.get("failed") or j.get("summary", "")})
    return rows


# ---------------------------------------------------------------- validation
def _f(sev, code, where, msg):
    return {"severity": sev, "code": code, "where": where, "msg": msg}


def check_effect(v, ctx):
    F = []
    if not isinstance(v, dict) or not v:
        return [_f("error", "quest_effect", "", "a quest effect is {start|objective+quest|complete|fail|archive|reset: id}")]
    keys = set(v) - {"force", "quest"}
    if len(keys) != 1 or not keys <= {"start", "objective", "complete", "fail", "archive", "reset"}:
        return [_f("error", "quest_effect", "", f"bad quest effect {v!r}")]
    k = next(iter(keys))
    qid = v.get("quest") if k == "objective" else v[k]
    q = (ctx.quests or {}).get(qid)
    if not q:
        return [_f("error", "unknown_quest", "", f"quest {qid!r} is not registered")]
    if k == "objective" and v["objective"] not in {o["id"] for o in all_objectives(q)}:
        F.append(_f("error", "unknown_objective", "", f"quest {qid} has no objective {v['objective']!r}"))
    if k == "fail" and not q.get("can_fail"):
        F.append(_f("error", "fail_not_designed", "", f"quest {qid} has no designed failure (can_fail)"))
    return F


def _walk_effects(effects):
    for ef in effects or []:
        if isinstance(ef, dict):
            yield ef
            k, v = next(iter(ef.items()))
            if k == "script" and isinstance(v, list):
                yield from _walk_effects([s for s in v if isinstance(s, dict)])


def validate(q, ctx=None, path=None):
    ctx = ctx or N.Ctx()
    w = path or q.get("id", "?")
    F = []
    planning = q.get("status") == "planning"
    refsev = "warning" if planning else "error"
    if q.get("format") != FORMAT:
        F.append(_f("error", "format", w, f"format must be {FORMAT}"))
    if q.get("status", "implemented") not in STATUSES:
        F.append(_f("error", "status", w, f"status is one of {STATUSES}"))
    if q.get("design") not in ("A", "C", "P", None):
        F.append(_f("error", "design_tag", w, "design is A, C or P"))
    if q.get("design") == "P" and not planning:
        F.append(_f("warning", "proposal_implemented", w, "a [P] proposal is marked implemented: confirm author approval"))
    if q.get("category", "side") not in CATEGORIES:
        F.append(_f("error", "category", w, f"category is one of {CATEGORIES}"))
    lead = q.get("lead")
    if lead and lead not in ctx.characters:
        F.append(_f(refsev, "unknown_lead", w, f"lead {lead!r} is not a character"))
    camp = (q.get("scope") or {}).get("campaign")
    if lead and camp == "book_one" and lead not in BOOK_ONE_LEADS:
        F.append(_f("warning", "book_one_lead", w, f"{lead} is not a Book One lead (D1: Evan, Alex, Sophetia)"))
    lvl = (q.get("scope") or {}).get("level")
    if lvl and lvl not in ctx.levels:
        F.append(_f(refsev, "unknown_level", w, f"scope level {lvl!r} does not exist"))
    objs = all_objectives(q)
    if not objs:
        F.append(_f("error", "no_objectives", w, "a quest needs at least one objective"))
    ids = [o.get("id") for o in objs]
    for oid in {x for x in ids if ids.count(x) > 1}:
        F.append(_f("error", "duplicate_objective", w, f"objective id {oid!r} is used twice"))
    known = set(ids)
    for o in objs:
        ow = f"{w}: objective {o.get('id')}"
        if not re.fullmatch(r"[a-z][a-z0-9_]*", o.get("id") or ""):
            F.append(_f("error", "objective_id", ow, "objective ids are snake_case"))
        typ = o.get("type")
        if typ in UNSUPPORTED:
            F.append(_f("error", "unsupported_type", ow, f"objective type {typ!r} is not supported: {UNSUPPORTED[typ]}"))
            continue
        if typ not in TYPES:
            F.append(_f("error", "unknown_type", ow, f"unknown objective type {typ!r} (see ./shadows quest types)"))
            continue
        for r in o.get("requires") or []:
            if r not in known:
                F.append(_f("error", "unknown_requirement", ow, f"requires unknown objective {r!r}"))
            else:
                ro = next(x for x in objs if x["id"] == r)
                if ro["si"] > o["si"]:
                    F.append(_f("error", "requirement_later_stage", ow, f"requires {r}, which is in a later stage"))
        trig, c = trigger_of(o), cond_of(o)
        if not trig and not c and not o.get("by_effect"):
            F.append(_f("error" if not planning else "warning", "no_completion", ow,
                        "no way to complete: give complete_if, on, a target the type derives from, or by_effect: true (a quest effect completes it)"))
        if trig and trig[0] not in TRIGGERS:
            F.append(_f("error", "unknown_trigger", ow, f"unknown trigger {trig[0]!r} (one of {', '.join(TRIGGERS)})"))
        t = o.get("target") or {}
        F += _check_target(t, ow, ctx, refsev, lvl)
        if typ in ("escort", "protect") and not t.get("npc"):
            F.append(_f("error", "missing_follower", ow, f"{typ} needs target.npc: the follower (design/rules/followers.md)"))
        if o.get("fail_if"):
            F += _check_conds(o["fail_if"], ow, ctx, refsev)
            if not o.get("retry") and not q.get("can_fail"):
                F.append(_f("error", "fail_not_designed", ow, "objective fail_if without retry fails the quest: set can_fail (only where designed) or retry: true"))
        if o.get("retry") and not o.get("fail_if"):
            F.append(_f("warning", "retry_without_failure", ow, "retry has no effect without fail_if"))
        if typ == "repair" or (trig and trig[0] == "utility" and (t.get("utility") in ("repair", "strength", "charm", "steal", "lockpick"))):
            if camp == "book_one":
                F.append(_f("warning", "book_two_utility", ow, "Book Two utility in a Book One quest (book-one-environmental-interactions.md: dormant in Book One)"))
        F += _check_conds(c, ow, ctx, refsev)
        for ef in _walk_effects(o.get("on_complete")):
            F += _check_eff(ef, ow, ctx)
    # cycles in requires
    adj = {o["id"]: list(o.get("requires") or []) for o in objs}
    seen, stack = set(), set()

    def dfs(n):
        if n in stack:
            return True
        if n in seen:
            return False
        seen.add(n)
        stack.add(n)
        cyc = any(dfs(m) for m in adj.get(n, []) if m in adj)
        stack.discard(n)
        return cyc
    if any(dfs(n) for n in adj):
        F.append(_f("error", "requirement_cycle", w, "objective requirements form a cycle: the quest can never finish"))
    # alternatives: a group must have at least two members
    for s in stages_of(q):
        groups = {}
        for o in s.get("objectives") or []:
            if o.get("group"):
                groups.setdefault(o["group"], []).append(o["id"])
        for g, m in groups.items():
            if len(m) < 2:
                F.append(_f("warning", "single_alternative", w, f"group {g} has one member: alternatives need two or more"))
    if (q.get("fail_if") or q.get("on_fail")) and not q.get("can_fail"):
        F.append(_f("error", "fail_not_designed", w, "failure conditions need can_fail: true (failure only where explicitly designed)"))
    for key in ("available_if", "complete_if", "fail_if"):
        F += _check_conds(q.get(key), f"{w}: {key}", ctx, refsev)
    F += _check_conds((q.get("start") or {}).get("when"), f"{w}: start.when", ctx, refsev)
    for ef in _walk_effects(q.get("rewards")):
        k = next(iter(ef))
        if k not in REWARD_EFFECTS:
            F.append(_f("error", "reward_effect", f"{w}: rewards", f"{k!r} is not a reward effect ({', '.join(sorted(REWARD_EFFECTS))})"))
        F += _check_eff(ef, f"{w}: rewards", ctx)
    for key in ("on_start", "on_complete", "on_fail"):
        for ef in _walk_effects(q.get(key)):
            F += _check_eff(ef, f"{w}: {key}", ctx)
    for it in q.get("items") or []:
        iid = it if isinstance(it, str) else (it or {}).get("id")
        rec = ctx.items.get(iid)
        if not rec:
            F.append(_f(refsev, "unknown_item", f"{w}: items", f"quest item {iid!r} is not registered"))
        elif rec.get("kind") not in ("key", "quest", None):
            F.append(_f("warning", "item_kind", f"{w}: items", f"{iid} is kind {rec.get('kind')!r}: only key/quest items are removed on completion (personal items and collectibles are not quest items)"))
        if isinstance(it, dict) and it.get("transfer_to") and it["transfer_to"] not in ctx.quests:
            F.append(_f(refsev, "unknown_quest", f"{w}: items", f"transfer_to {it['transfer_to']!r} is not a quest"))
    ti = q.get("turn_in")
    if ti:
        if ti.get("dialogue") and ti["dialogue"] not in ctx.dialogues:
            F.append(_f(refsev, "unknown_dialogue", f"{w}: turn_in", f"dialogue {ti['dialogue']!r} does not exist"))
        if not planning and not _completes_somewhere(q["id"], ctx):
            F.append(_f("error", "turn_in_unreachable", f"{w}: turn_in", "a turn-in quest needs a {\"quest\": {\"complete\": id}} effect somewhere (dialogue, event, trigger)"))
    for g in q.get("givers") or []:
        if g.get("dialogue") and g["dialogue"] not in ctx.dialogues:
            F.append(_f(refsev, "unknown_dialogue", f"{w}: givers", f"dialogue {g['dialogue']!r} does not exist"))
    if not planning and not q.get("start", {}).get("when") and not _starts_somewhere(q["id"], ctx):
        F.append(_f("error", "never_started", w, "nothing starts this quest: give start.when or a {\"quest\": {\"start\": id}} effect"))
    refs = q.get("refs") or {}
    for d in refs.get("dialogues") or []:
        if d not in ctx.dialogues:
            F.append(_f(refsev, "unknown_dialogue", f"{w}: refs", f"dialogue {d!r} does not exist"))
    for e in refs.get("events") or []:
        if e not in ctx.events:
            F.append(_f(refsev, "unknown_event", f"{w}: refs", f"event {e!r} does not exist"))
    for c in refs.get("cinematics") or []:
        if c not in ctx.cinematics:
            F.append(_f(refsev, "unknown_cinematic", f"{w}: refs", f"cinematic {c!r} does not exist"))
    for e in refs.get("encounters") or []:
        r = ctx.room(e.get("level"), e.get("room"))
        if r is None or (e.get("id") and e["id"] not in {x.get("id") for x in r.get("encounters", [])}):
            F.append(_f(refsev, "unknown_encounter", f"{w}: refs", f"encounter {e} does not exist"))
    for e in refs.get("rooms") or []:
        if ctx.room(e.get("level"), e.get("room")) is None:
            F.append(_f(refsev, "unknown_room", f"{w}: refs", f"room {e} does not exist"))
    if q.get("repeatable") and not isinstance(q["repeatable"], (bool, dict)):
        F.append(_f("error", "repeatable", w, "repeatable is true/false or {max}"))
    return F


def _check_target(t, w, ctx, sev, lvl):
    F = []
    if t.get("npc") and t["npc"] not in ctx.npc_ids() and t["npc"] not in ctx.characters:
        F.append(_f(sev, "unknown_npc", w, f"npc {t['npc']!r} is not placed in any room"))
    if t.get("item") and t["item"] not in ctx.items:
        F.append(_f(sev, "unknown_item", w, f"item {t['item']!r} is not registered"))
    if t.get("dialogue") and t["dialogue"] not in ctx.dialogues:
        F.append(_f(sev, "unknown_dialogue", w, f"dialogue {t['dialogue']!r} does not exist"))
    elif t.get("dialogue") and t.get("node") and t["node"] not in ctx.dialogues[t["dialogue"]].get("nodes", {}):
        F.append(_f(sev, "unknown_node", w, f"dialogue {t['dialogue']} has no node {t['node']!r}"))
    if t.get("cinematic") and t["cinematic"] not in ctx.cinematics:
        F.append(_f(sev, "unknown_cinematic", w, f"cinematic {t['cinematic']!r} does not exist"))
    if t.get("utility") and t["utility"] not in ctx.utilities and t["utility"] not in ("sketch",):
        F.append(_f(sev, "unknown_utility", w, f"utility {t['utility']!r} is not registered"))
    if t.get("quest") and t["quest"] not in ctx.quests:
        F.append(_f(sev, "unknown_quest", w, f"quest {t['quest']!r} is not registered"))
    if t.get("flag") and t["flag"] not in ctx.flag_decl:
        F.append(_f("warning", "undeclared_flag", w, f"flag {t['flag']!r} is not declared"))
    if t.get("room"):
        lv = t.get("level") or lvl
        r = ctx.room(lv, t["room"]) if lv else None
        if lv and r is None:
            F.append(_f(sev, "unknown_room", w, f"room {t['room']!r} is not in {lv}"))
        elif r is not None and t.get("encounter") and t["encounter"] not in {e.get("id") for e in r.get("encounters", [])}:
            F.append(_f(sev, "unknown_encounter", w, f"room {t['room']} has no encounter {t['encounter']!r}"))
    return F


def _check_conds(c, w, ctx, sev):
    F = []
    keys = set(N.vocab()["conditions"]) | {"quest", "objective"}
    for k, v in N.cond_refs(c):
        if k not in keys:
            F.append(_f("error", "unknown_condition", w, f"unknown condition {k!r}"))
        elif k in ("flag", "not_flag") and v not in ctx.flag_decl and not str(v).startswith(("utility:", "quest:")):
            F.append(_f("warning", "undeclared_flag", w, f"flag {v!r} is not declared in content/flags.json"))
        elif k in ("has_item", "not_item") and v not in ctx.items:
            F.append(_f(sev, "unknown_item", w, f"item {v!r} is not registered"))
        elif k == "quest" and (v or {}).get("id") not in ctx.quests:
            F.append(_f(sev, "unknown_quest", w, f"quest {(v or {}).get('id')!r} is not registered"))
        elif k == "quest" and (v or {}).get("state") and not set([v["state"]] if isinstance(v["state"], str) else v["state"]) <= set(STATES):
            F.append(_f("error", "quest_state", w, f"unknown quest state {v['state']!r} ({', '.join(STATES)})"))
    return F


def _check_eff(ef, w, ctx):
    k, v = next(iter(ef.items()))
    if k == "quest":
        return [{**x, "where": w} for x in check_effect(v, ctx)]
    if k in ("set_flag", "clear_flag") and v not in ctx.flag_decl:
        return [_f("warning", "undeclared_flag", w, f"flag {v!r} is not declared in content/flags.json")]
    if k in ("give_item", "take_item"):
        iid = v.get("id") if isinstance(v, dict) else v
        if iid not in ctx.items:
            return [_f("warning", "unknown_item", w, f"item {iid!r} is not registered")]
    if k not in N.EFFECT_KEYS and k != "quest":
        return [_f("error", "unknown_effect", w, f"unknown effect {k!r}")]
    return []


def quest_effect_uses(ctx):
    """Every {"quest": ...} effect in content: [(file, op, quest id)]."""
    out = []
    for p in sorted(ctx.content.rglob("*.json")):
        if p.name.startswith("_") or p.name in ("flags.json", "generated_ledger.json"):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue

        def walk(o):
            if isinstance(o, dict):
                if len(o) == 1 and isinstance(o.get("quest"), dict):
                    v = o["quest"]
                    for op in ("start", "complete", "fail", "archive", "reset"):
                        if v.get(op):
                            out.append((ctx.rel(p), op, v[op]))
                    if v.get("objective"):
                        out.append((ctx.rel(p), "objective", v.get("quest")))
                for x in o.values():
                    walk(x)
            elif isinstance(o, list):
                for x in o:
                    walk(x)
        walk(d)
    return out


_USES = {}


def _uses(ctx):
    key = id(ctx)
    if key not in _USES:
        _USES.clear()
        _USES[key] = quest_effect_uses(ctx)
    return _USES[key]


def _starts_somewhere(qid, ctx):
    return any(op == "start" and q == qid for _, op, q in _uses(ctx))


def _completes_somewhere(qid, ctx):
    return any(op == "complete" and q == qid for _, op, q in _uses(ctx))


def check_all(ctx=None, ids=None):
    ctx = ctx or N.Ctx()
    F = []
    for qid in sorted(ids or ctx.quests):
        q = ctx.quests[qid]
        p = ctx.quest_paths[qid]
        F += validate(q, ctx, ctx.rel(p))
        if p.name.split(".")[0] != qid:
            F.append(_f("error", "file_name", ctx.rel(p), "file name must be <id>.quest.json"))
    # quest effects in content that name unknown quests / objectives
    for f, op, qid in _uses(ctx):
        if qid not in ctx.quests:
            F.append(_f("error", "unknown_quest", f, f"{op} names unknown quest {qid!r}"))
        elif ctx.quests[qid].get("status") == "planning":
            F.append(_f("error", "planning_reference", f, f"{op} names {qid}, a planning record (planning quests never reach the game)"))
    return F


# ---------------------------------------------------------------- load / save (revision-checked, atomic)
def load(qid, ctx=None):
    ctx = ctx or N.Ctx()
    p = ctx.quest_paths.get(qid)
    if p is None:
        raise KeyError(f"unknown quest {qid}")
    raw = p.read_bytes()
    return {"id": qid, "path": ctx.rel(p), "revision": N.sha(raw), "document": json.loads(raw)}


def save(qid, document, revision, ctx=None):
    import dialoguefx as D
    ctx = ctx or N.Ctx()
    p = ctx.quest_paths.get(qid)
    if p is None:
        raise KeyError(f"unknown quest {qid}")
    if document.get("id") != qid:
        raise ValueError("the quest id cannot change here")
    raw = p.read_bytes()
    if N.sha(raw) != revision:
        raise D.Conflict("Quest changed on disk since it was opened. Reload, then re-apply your edits.")
    if json.loads(raw) == document:
        return {"revision": revision, "unchanged": True, "findings": validate(document, ctx, ctx.rel(p))}
    ctx.quests[qid] = document
    _USES.clear()
    F = validate(document, ctx, ctx.rel(p))
    errs = [f for f in F if f["severity"] == "error"]
    if errs:
        raise ValueError("Not saved: " + "; ".join(f"[{f['code']}] {f['msg']}" for f in errs[:6]))
    if N.sha(p.read_bytes()) != revision:
        raise D.Conflict("Quest changed during validation. Source unchanged.")
    data = D.serialize(document, D.file_style(raw))
    D.atomic_write(p, data)
    return {"revision": N.sha(data), "findings": F}


def create(document, ctx=None):
    import dialoguefx as D
    ctx = ctx or N.Ctx()
    qid = document.get("id")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", qid or ""):
        raise ValueError("ids are snake_case")
    d = ctx.content / "quests"
    d.mkdir(exist_ok=True)
    p = d / f"{qid}.quest.json"
    if p.exists() or qid in ctx.quests:
        raise ValueError(f"quest {qid} exists")
    F = [f for f in validate(document, ctx) if f["severity"] == "error"]
    if F:
        raise ValueError("Not created: " + "; ".join(f"[{f['code']}] {f['msg']}" for f in F[:6]))
    D.atomic_write(p, D.serialize(document, {"indent": 1, "newline": True, "ascii": False}))
    return load(qid, N.Ctx(ctx.root))


# ---------------------------------------------------------------- graph
def graph(q):
    """{nodes, edges} for the Studio graph and the CLI (stages, objectives, requirements, alternatives)."""
    nodes, edges = [{"id": "@start", "kind": "start", "label": q.get("title") or q["id"]}], []
    prev = ["@start"]
    for si, s in enumerate(stages_of(q)):
        sid = f"stage:{s.get('id')}"
        nodes.append({"id": sid, "kind": "stage", "label": s.get("title") or s.get("id"), "si": si})
        for p in prev:
            edges.append({"from": p, "to": sid, "kind": "stage"})
        tails = []
        for o in s.get("objectives") or []:
            oid = f"obj:{o['id']}"
            nodes.append({"id": oid, "kind": "objective", "label": o.get("title") or o["id"], "type": o.get("type"), "optional": bool(o.get("optional")),
                          "group": o.get("group"), "si": si, "trigger": trigger_of(o), "cond": cond_of(o)})
            if o.get("requires"):
                for r in o["requires"]:
                    edges.append({"from": f"obj:{r}", "to": oid, "kind": "requires"})
            else:
                edges.append({"from": sid, "to": oid, "kind": "alt" if o.get("group") else "contains"})
            if not o.get("optional"):
                tails.append(oid)
        prev = tails or [sid]
    end = "@turn_in" if q.get("turn_in") else "@complete"
    nodes.append({"id": end, "kind": "end", "label": "turn in" if q.get("turn_in") else "complete"})
    for p in prev:
        edges.append({"from": p, "to": end, "kind": "stage"})
    return {"nodes": nodes, "edges": edges}


def mermaid(q):
    g = graph(q)
    out = ["flowchart LR"]
    for n in g["nodes"]:
        lab = (n["label"] + (f" ({n['type']})" if n.get("type") else "") + (" [optional]" if n.get("optional") else "") + (f" [alt {n['group']}]" if n.get("group") else "")).replace('"', "'")
        out.append(f'  {re.sub(r"[^A-Za-z0-9_]", "_", n["id"])}["{lab}"]')
    for e in g["edges"]:
        arrow = "-.->" if e["kind"] in ("alt",) else "-->"
        out.append(f'  {re.sub(r"[^A-Za-z0-9_]", "_", e["from"])} {arrow} {re.sub(r"[^A-Za-z0-9_]", "_", e["to"])}')
    return "\n".join(out)


# ---------------------------------------------------------------- reports / registry
def report(ctx=None):
    ctx = ctx or N.Ctx()
    F = check_all(ctx)
    rows = []
    for qid, q in sorted(ctx.quests.items()):
        rows.append({"id": qid, "title": q.get("title"), "status": q.get("status", "implemented"), "design": q.get("design"), "lead": q.get("lead"),
                     "category": q.get("category", "side"), "mandatory": bool(q.get("mandatory")), "level": (q.get("scope") or {}).get("level"),
                     "stages": len(stages_of(q)), "objectives": len(all_objectives(q)), "items": [i if isinstance(i, str) else i["id"] for i in q.get("items") or []],
                     "rewards": len(q.get("rewards") or []), "turn_in": bool(q.get("turn_in"))})
    c = {}
    for f in F:
        c[f["severity"]] = c.get(f["severity"], 0) + 1
    return {"format": "shadows2d.quest_report/1", "quests": rows, "findings": F, "counts": c}


def registry_block(ctx):
    rows = {}
    for qid, q in sorted(ctx.quests.items()):
        rows[qid] = {"t": q.get("title"), "status": q.get("status", "implemented"), "d": q.get("design"), "lead": q.get("lead"),
                     "cat": q.get("category", "side"), "level": (q.get("scope") or {}).get("level"), "mandatory": bool(q.get("mandatory")),
                     "obj": [f"{o['id']}:{o.get('type')}" + ("?" if o.get("optional") else "") + (f"|{o['group']}" if o.get("group") else "") for o in all_objectives(q)],
                     "items": [i if isinstance(i, str) else i["id"] for i in q.get("items") or []]}
    return {"quests": rows, "quest_objective_types": {k: v["mechanic"] for k, v in TYPES.items()}, "quest_unsupported": UNSUPPORTED}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["check", "report", "graph", "journal", "types"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--mermaid", action="store_true")
    ap.add_argument("--state")
    ap.add_argument("--out", default="build/reports")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ctx = N.Ctx()
    if a.cmd == "check":
        F = check_all(ctx, a.args or None)
        errs = [f for f in F if f["severity"] == "error"]
        if a.json:
            print(json.dumps(F, indent=1))
        else:
            for f in F:
                print(f"  {f['severity']:7} [{f['code']}] {f['where']}: {f['msg']}")
            print(f"{len(a.args) or len(ctx.quests)} quest(s): {len(errs)} error(s)")
            print("OK" if not errs else "FAILED")
        return 1 if errs else 0
    if a.cmd == "report":
        rep = report(ctx)
        out = ROOT / a.out
        out.mkdir(parents=True, exist_ok=True)
        (out / "quest_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
        md = ["# Quest report", "", f"{len(rep['quests'])} quests · {rep['counts']}", "", "| quest | status | design | lead | level | objectives | turn-in |", "|---|---|---|---|---|---|---|"]
        md += [f"| {r['id']} | {r['status']} | {r['design'] or ''} | {r['lead'] or ''} | {r['level'] or ''} | {r['objectives']} | {'yes' if r['turn_in'] else ''} |" for r in rep["quests"]]
        md += ["", "| severity | code | where | message |", "|---|---|---|---|"] + [f"| {f['severity']} | {f['code']} | {f['where']} | {f['msg']} |" for f in rep["findings"]]
        (out / "quest_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"wrote {a.out}/quest_report.{{json,md}}: {rep['counts']}")
        return 0
    if a.cmd == "graph":
        q = ctx.quests[a.args[0]]
        print(mermaid(q) if a.mermaid else json.dumps(graph(q), indent=1))
        return 0
    if a.cmd == "journal":
        cfg = json.loads(Path(a.state).read_text()) if a.state else {}
        st = N.State.from_config(cfg, ctx)
        H = Host(st, ctx)
        tick(H)
        print(json.dumps(journal(H), indent=1, ensure_ascii=False))
        return 0
    if a.cmd == "types":
        for k, v in TYPES.items():
            print(f"{k:20} {v['mechanic']}  target: {', '.join(v['target']) or '-'}  completes: {v['auto'] or 'complete_if / on / quest effect'}")
        for k, v in UNSUPPORTED.items():
            print(f"{k:20} NOT SUPPORTED: {v}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
