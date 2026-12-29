#!/usr/bin/env python3
"""Shadows 2D campaign orchestration (Infrastructure Phase 6C): campaign model, production status, continuity checks and
deterministic progression testing. Rules: design/rules/narrative.md "Campaign".

    python tools/campaignfx.py check                     model + continuity findings (exit 1 on errors)
    python tools/campaignfx.py progress [--act N]        production status by act / route / hub (register + evidence)
    python tools/campaignfx.py simulate [LEVEL ...] [--max-states N] [--chain]   bounded progression search
    python tools/campaignfx.py graph [--json]            campaign graph (acts, routes, hubs, levels, quests, bosses)
    python tools/campaignfx.py report [--out DIR]        build/reports/campaign_{model,progress,continuity,progression}.{json,md}

Authority: the campaign roadmap and approved adaptation documents decide narrative order. The production register
(design/gdd/production/units.csv, PR #16) is read when it exists; nothing here invents units, resolves the open
decisions in design/gdd/production/open_decisions.json or turns a planning record into playable content. Playable order
comes from content/campaigns/*.campaign.json and the levels' own hand-overs (end_level).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402

ROOT = N.ROOT
REGISTER = "design/gdd/production/units.csv"
DECISIONS = "design/gdd/production/open_decisions.json"
CONTINUITY = "design/adaptation/continuity_rules.json"
# register status -> the Campaign Editor's indicators
INDICATOR = {"cut": "deferred", "planned": "planned", "designed": "planned", "briefed": "briefed", "registered": "implemented",
             "partial": "implemented", "built": "playable", "tested": "tested", "approved": "approved"}
INDICATORS = ["planned", "briefed", "implemented", "playable", "tested", "approved", "blocked", "deferred"]
FINISH = re.compile(r"complete level|finish level", re.I)


def _f(sev, code, where, msg, **kw):
    return {"severity": sev, "code": code, "where": where, "msg": msg, **kw}


# ---------------------------------------------------------------- inputs
def read_register(root=ROOT):
    p = Path(root) / REGISTER
    if not p.is_file():
        return None
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read_tracker(root=ROOT):
    p = Path(root) / "TRACKER.csv"
    if not p.is_file():
        return {}
    with p.open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def read_decisions(root=ROOT):
    p = Path(root) / DECISIONS
    return N.jload(p).get("decisions", []) if p.is_file() else []


def probes_by_level(root=ROOT):
    """Implementation evidence: which levels a regression probe exercises (tests/regression/*.js mention the level)."""
    out = {}
    e2e = Path(root) / "tests/e2e/routes.js"   # the end-to-end campaign player: every level it has a route for is played in full
    if e2e.is_file():
        for lid in re.findall(r"^    ([a-z][a-z0-9_]+): \{", e2e.read_text(encoding="utf-8"), re.M):
            out.setdefault(lid, set()).add("e2e")
    for p in sorted((Path(root) / "tests/regression").glob("*.js")):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for lid in re.findall(r"['\"]((?:level\d\w*|prologue_party|opening|hospital_awakening|haven_morning|maintenance_room|emera_drone_bay|emera_lift_restaurant|skyway_bar|fangs_point|interlude_\w+|act2_\w+))['\"]", txt):
            out.setdefault(lid, set()).add(p.name)
    return out


# ---------------------------------------------------------------- campaign model
def level_chain(ctx):
    """Playable order: each campaign's levels, then every end_level hand-over found in content (level -> next)."""
    hand = {}
    for lid, lv in ctx.levels.items():
        nexts = set()
        for m in re.finditer(r'"end_level":\s*"([a-z0-9_]+)"', json.dumps(lv)):
            nexts.add(m.group(1))
        nexts |= {n for n in [(lv.get("end") or {}).get("next")] if n}   # the completion card continues there
        for cid, c in ctx.cinematics.items():
            if ctx.rel(ctx.cinematic_paths[cid]).startswith(f"content/levels/{lid}/"):
                nexts |= set(re.findall(r'"end_level":\s*"([a-z0-9_]+)"', json.dumps(c)))
        for q in ctx.quests.values():   # a quest that ends its level when it is done
            if (q.get("scope") or {}).get("level") == lid:
                nexts |= set(re.findall(r'"end_level":\s*"([a-z0-9_]+)"', json.dumps(q)))
        for did, d in ctx.dialogues.items():
            if ctx.dialogue_level.get(did) == lid:
                nexts |= set(re.findall(r'"end_level":\s*"([a-z0-9_]+)"', json.dumps(d)))
        if nexts:
            hand[lid] = sorted(nexts)
    return hand


def model(ctx=None, root=None):
    ctx = ctx or N.Ctx(root)
    root = ctx.root
    reg = read_register(root)
    tr = read_tracker(root)
    probes = probes_by_level(root)
    decisions = read_decisions(root)
    hand = level_chain(ctx)
    camp_levels = {lv: cid for cid, c in ctx.campaigns.items() for lv in c.get("levels") or []}
    levels = {}
    for lid, lv in sorted(ctx.levels.items()):
        pl = lv.get("player") or {}
        levels[lid] = {"id": lid, "title": lv.get("title"), "region": region_of(ctx, lid), "order": lv.get("order"), "test": lid.startswith("test_"),
                       "party": pl.get("party") or [], "roster": pl.get("roster", "main"), "appearance": bool(pl.get("appearance")),
                       "rooms": len(lv.get("rooms") or []), "next": hand.get(lid, []), "campaign": camp_levels.get(lid),
                       "tracker": {k: (tr.get(lid) or {}).get(k) for k in ("written", "integrated", "tested")} if lid in tr else None,
                       "probes": sorted(probes.get(lid, [])),
                       "quests": sorted(q for q, d in ctx.quests.items() if (d.get("scope") or {}).get("level") == lid),
                       "bosses": sorted({sp.get("boss", {}).get("name") if isinstance(sp.get("boss"), dict) else sp.get("enemy_type")
                                         for r in lv.get("rooms") or [] for e in r.get("encounters") or [] for w in e.get("waves") or [] for sp in w.get("spawns") or [] if sp.get("boss")} - {None})}
    units = []
    if reg:
        for r in reg:
            ev = evidence(r, levels, tr)
            units.append({**{k: r.get(k) for k in ("seq", "unit_id", "act", "group", "lead", "kind", "role", "boss", "title", "design", "design_doc", "brief", "level_id", "status", "blockers", "notes")},
                          **ev, "decisions": [d["id"] for d in decisions if d.get("status") == "open" and _affects(d, r)]})
    # story power schedule: grant flag -> abilities per character (content/characters story_grants, applied part of GDD §6)
    powers = []
    for cid, c in sorted(ctx.characters.items()):
        for g in c.get("story_grants") or []:
            setters = []
            powers.append({"character": cid, "flag": g.get("flag"), "on": g.get("on"), "abilities": g.get("abilities") or [], "set_in": setters})
    import flagindex as FI
    idx = FI.Index(ctx)
    for p in powers:
        if p["flag"]:
            p["set_in"] = sorted({r["level"] or r["file"] for r in idx.refs.get(p["flag"], []) if r["role"] in ("set", "engine_set", "engine")})
    routes = {}
    for u in units:
        if u.get("lead") and u.get("act"):
            routes.setdefault(u["act"], {}).setdefault(u["lead"], []).append(u["unit_id"])
    return {"format": "shadows2d.campaign_model/1", "campaigns": {k: {"name": v.get("name"), "levels": v.get("levels"), "level_cap": v.get("level_cap"),
                                                                    "save_version": v.get("save_version")} for k, v in ctx.campaigns.items()},
            "register": {"present": reg is not None, "path": REGISTER, "units": len(units)},
            "levels": levels, "units": units, "routes": routes, "powers": powers,
            "decisions": decisions, "convergence": [u["unit_id"] for u in units if "/" in (u.get("lead") or "") or (u.get("kind") or "") == "group scene"]}


def _affects(d, r):
    a = d.get("affects") or {}
    uid = r.get("unit_id") or ""
    if a.get("units") and uid in a["units"]:
        return True
    if any(uid.startswith(p) for p in a.get("units_prefix") or []):
        return True
    if a.get("group_prefix") and (r.get("group") or "").startswith(a["group_prefix"]) and str(r.get("act")) == str(a.get("act", r.get("act"))):
        return True
    if r.get("level_id") and r["level_id"] in (a.get("levels") or []):
        return True
    return False


def evidence(u, levels, tr):
    """Production indicator from the register, corrected by implementation evidence (never upgraded past it)."""
    st = (u.get("status") or "planned").strip()
    ind = INDICATOR.get(st, "planned")
    lid = u.get("level_id") or ""
    lv = levels.get(lid)
    notes = []
    if ind in ("implemented", "playable", "tested") and not lv:
        notes.append(f"register says {st} but level {lid or '(none)'} is not in content/levels")
        ind = "briefed" if u.get("brief") else "planned"
    if lv and ind in ("planned", "briefed"):
        notes.append("level exists in content but the register is behind")
        ind = "implemented"
    if ind == "tested" and lv and not lv["probes"]:
        notes.append("register says tested but no regression probe exercises the level")
        ind = "playable"
    if (u.get("blockers") or "").strip() and ind not in ("deferred",):
        blocked = True
    else:
        blocked = False
    return {"indicator": ind, "blocked": blocked, "evidence_notes": notes}


def progress(m, act=None):
    rows = {}
    for u in m["units"]:
        if act and str(u.get("act")) != str(act):
            continue
        k = (u.get("act"), u.get("group"))
        r = rows.setdefault(k, {i: 0 for i in INDICATORS})
        r[u["indicator"]] += 1
        if u["blocked"]:
            r["blocked"] += 1
    return [{"act": k[0], "group": k[1], **v} for k, v in rows.items()]


def check_model(m, ctx):
    F = []
    if not m["register"]["present"]:
        F.append(_f("info", "no_register", REGISTER, "the production register is not on this branch (PR #16): unit status, routes and hubs are unknown; levels and content are still checked"))
    for cid, c in m["campaigns"].items():
        for lid in c["levels"] or []:
            if lid not in ctx.levels:
                F.append(_f("error", "campaign_level_missing", f"content/campaigns/{cid}.campaign.json", f"level {lid} does not exist"))
    for lid, L in m["levels"].items():
        for n in L["next"]:
            if n not in ctx.levels:
                F.append(_f("error", "handover_missing", lid, f"end_level hands over to {n}, which does not exist"))
    for cid, c in m["campaigns"].items():   # the campaign list is the play order: a gap in it is a dead end for the player
        seq = c["levels"] or []
        for i, (a, b) in enumerate(zip(seq, seq[1:])):
            nxt = set((m["levels"].get(a) or {}).get("next") or [])
            nxt |= {n for back in nxt & set(seq[:i]) for n in m["levels"][back]["next"]}   # an earlier level resumed on the way (the opening reel after Haven morning)
            if a in m["levels"] and b in m["levels"] and b not in nxt:
                F.append(_f("error", "campaign_break", a, f"nothing hands over to {b}, the next level of the {cid} campaign"))
    playable = {l for c in m["campaigns"].values() for l in c["levels"] or []}
    for lid, L in m["levels"].items():
        if not L["test"] and lid not in playable and not any(lid in x["next"] for x in m["levels"].values()):
            F.append(_f("info", "level_not_in_chain", lid, "not in a campaign's level list and no level hands over to it (reachable only from the title menu)"))
    for u in m["units"]:
        for n in u["evidence_notes"]:
            F.append(_f("warning", "register_evidence", u["unit_id"], n))
        if u["decisions"] and u["indicator"] not in ("planned", "deferred"):
            F.append(_f("warning", "open_decision", u["unit_id"], f"work progressed past planning while decisions are open: {', '.join(u['decisions'])}"))
    for q, d in ctx.quests.items():
        if d.get("status") == "planning" and (d.get("scope") or {}).get("level") in playable and d.get("mandatory"):
            F.append(_f("warning", "mandatory_planning_quest", q, "a mandatory quest of a playable level is still a planning record"))
    return F


# ---------------------------------------------------------------- continuity
def _player_text(ctx, level=None):
    """(file, text) of player-facing strings: dialogue lines and choices, NPC names, barks, notes, level titles / end text."""
    out = []
    for did, d in ctx.dialogues.items():
        if level and ctx.dialogue_level.get(did) not in (level if isinstance(level, (set, list)) else {level}):
            continue
        f = ctx.rel(ctx.dialogue_paths[did])
        for s in (d.get("speakers") or {}).values():
            out.append((f, s.get("name") or ""))
        for n in d.get("nodes", {}).values():
            for l in n.get("lines") or []:
                out.append((f, l if isinstance(l, str) else l.get("text", "")))
            for c in n.get("choices") or []:
                out.append((f, c.get("text", "")))
    for lid, lv in ctx.levels.items():
        if level and lid not in (level if isinstance(level, (set, list)) else {level}):
            continue
        f = ctx.rel(ctx.level_paths[lid])
        out.append((f, lv.get("title") or ""))
        for k in ("text", "title"):
            out.append((f, (lv.get("end") or {}).get(k) or ""))
        for r in lv.get("rooms") or []:
            out.append((f, r.get("name") or ""))
            for n in r.get("npcs") or []:
                out.append((f, n.get("name") or ""))
                for b in (n.get("barks") or []) + (n.get("idle_lines") or []):
                    out.append((f, b if isinstance(b, str) else json.dumps(b)))
            for i in r.get("interactions") or []:
                for t in (i.get("text") or []) + [i.get("label") or "", i.get("arrival_text") or ""]:
                    out.append((f, t))
            for t in r.get("triggers") or []:
                for ef in t.get("effects") or []:
                    if isinstance(ef, dict) and "bark" in ef:
                        out.append((f, (ef["bark"] or {}).get("text", "")))
    return out


def continuity(ctx=None, m=None):
    ctx = ctx or N.Ctx()
    m = m or model(ctx)
    rules = N.jload(ctx.root / CONTINUITY)["rules"] if (ctx.root / CONTINUITY).is_file() else []
    F = []
    book_one = set((ctx.campaigns.get("book_one") or {}).get("levels") or []) | {l for l in ctx.levels if not l.startswith("test_")}
    act_of = {u["level_id"]: int(u["act"]) for u in m["units"] if u.get("level_id") and str(u.get("act", "")).isdigit()}
    for R in rules:
        sev = "warning" if R.get("tag") in ("A", "C") else "info"
        k = R.get("kind")
        src = f"[{R.get('tag')}] {R.get('source')}"
        if k == "party_members":
            for lid in sorted(book_one):
                for c in (ctx.levels[lid].get("player") or {}).get("party") or []:
                    if c not in R["allowed"] and c not in R.get("vignette_allowed", []):
                        F.append(_f(sev, "party_not_allowed", lid, f"{c} is playable here; Book One leads are {', '.join(R['allowed'])} ({src})", rule=R["id"]))
        elif k == "vignette_no_combat":
            for lid in sorted(book_one):
                lv = ctx.levels[lid]
                party = set((lv.get("player") or {}).get("party") or [])
                if party and party <= set(R["characters"]) and any(r.get("encounters") for r in lv.get("rooms") or []):
                    F.append(_f(sev, "vignette_combat", lid, f"a vignette level for {', '.join(sorted(party))} has encounters ({src})", rule=R["id"]))
        elif k == "character_not_before":
            for lid in sorted(book_one):
                a = act_of.get(lid, 1)
                if a < R["act"]:
                    lv = ctx.levels[lid]
                    present = R["character"] in ((lv.get("player") or {}).get("party") or []) or any(n.get("character") == R["character"] for r in lv.get("rooms") or [] for n in r.get("npcs") or [])
                    if present:
                        F.append(_f(sev, "character_too_early", lid, f"{R['character']} appears in act {a}; first appearance is act {R['act']} ({src})", rule=R["id"]))
        elif k == "forbidden_text":
            lv_filter = set(R.get("levels") or [])
            if R.get("regions"):
                lv_filter |= {l for l in ctx.levels if region_of(ctx, l) in R["regions"] and not l.startswith("test_")}
                if not lv_filter:
                    continue
            if not lv_filter and R.get("campaign") == "book_one":
                lv_filter = book_one
            pat = re.compile(R["pattern"])
            hits = {}
            for f, t in _player_text(ctx, lv_filter or None):
                if t and pat.search(t):
                    hits.setdefault(f, []).append(t[:70])
            for f, ts in sorted(hits.items()):
                F.append(_f(sev, "forbidden_text", f, f"{len(ts)} player-facing string(s) match /{R['pattern']}/, e.g. “{ts[0]}” ({src})", rule=R["id"]))
        elif k == "power_gates":
            F += power_gate_findings(ctx, m, src, sev)
        elif k == "book_one_utilities":
            import worldfx as W
            for f in W.check_all(ctx):
                if f["code"] == "book_two_utility":
                    F.append(_f(sev, "book_two_utility", f["where"], f["msg"], rule=R["id"]))
    F += generic_continuity(ctx, m)
    return F


def region_of(ctx, level):
    """Region of a level (tools/ai_context_config.json "regions", the same table the AI context uses)."""
    try:
        cfg = N.jload(ctx.root / "tools/ai_context_config.json").get("regions") or {}
    except (OSError, ValueError):
        return None
    for r, c in cfg.items():
        if level in (c.get("levels") or []):
            return r
    return (ctx.levels.get(level) or {}).get("region")


def power_gate_findings(ctx, m, src, sev):
    """Content that needs a story-granted ability in a level where nothing can have set the grant flag yet."""
    F = []
    grants = {}
    for p in m["powers"]:
        for a in p["abilities"]:
            grants[a] = p
    order = _play_order(ctx, m)
    pos = {l: i for i, l in enumerate(order)}
    for lid in order:
        lv = ctx.levels[lid]
        for r in lv.get("rooms") or []:
            for P in r.get("props") or []:
                sk = P.get("sketch")
                if not isinstance(sk, dict):
                    continue
                need = sk.get("requires") or ("evan_sketch_platform" if sk.get("construct") in ("platform", "bridge", "steps") else "evan_sketch_creation")
                g = grants.get(need)
                if not g or not g["flag"]:
                    continue
                earlier = [l for l in g["set_in"] if l in pos and pos[l] <= pos[lid]]
                if not earlier:
                    F.append(_f(sev, "ability_before_unlock", f"{ctx.rel(ctx.level_paths[lid])}: {r.get('id')}/{P.get('id')}",
                                f"needs {need} (granted by {g['flag']}), which no earlier level sets ({src})", rule="story_powers_at_their_scene"))
        for c in (lv.get("player") or {}).get("party") or []:
            pass
    return F


def _play_order(ctx, m):
    order = []
    for c in m["campaigns"].values():
        for l in c["levels"] or []:
            if l in ctx.levels and l not in order:
                order.append(l)
    i = 0
    while i < len(order):
        for n in m["levels"].get(order[i], {}).get("next", []):
            if n in ctx.levels and n not in order:
                order.insert(i + 1, n)
        i += 1
    rest = sorted((l for l in ctx.levels if l not in order and not l.startswith("test_")), key=lambda l: (float(ctx.levels[l].get("order") or 99) if str(ctx.levels[l].get("order") or "").replace(".", "").isdigit() else 99, l))
    return order + rest


def generic_continuity(ctx, m):
    """Mechanical cross-references: dialogue -> events, cinematics -> actors, rewards that can repeat, quest items after cleanup."""
    F = []
    for did, d in ctx.dialogues.items():
        f = ctx.rel(ctx.dialogue_paths[did])
        conds = json.dumps([e.get("if") for e in d.get("entry") or []] + [c.get("if") for n in d.get("nodes", {}).values() for c in n.get("choices") or []])
        for nid, n in d.get("nodes", {}).items():
            lists = [("node", n.get("effects") or [])] + [(f"choice {i + 1}", c.get("effects") or []) for i, c in enumerate(n.get("choices") or [])]
            for where, effs in lists:
                keys = [next(iter(e)) for e in effs if isinstance(e, dict) and e]
                if any(k in ("add_marks", "give_item") for k in keys):
                    sets = [e["set_flag"] for e in effs if isinstance(e, dict) and "set_flag" in e]
                    if not sets:
                        F.append(_f("warning", "reward_unguarded", f"{f}: node {nid} {where}", "gives marks or an item and records nothing: replaying the conversation may pay again (check the entry rules)", heuristic=True))
                    elif not any(s in conds for s in sets):
                        F.append(_f("warning", "reward_can_repeat", f"{f}: node {nid} {where}", f"sets {', '.join(sets)} but no condition in this dialogue reads it: the reward may repeat", heuristic=True))
                for e in effs:
                    if isinstance(e, dict) and "event" in e and (e["event"] if isinstance(e["event"], str) else e["event"].get("id")) not in ctx.events:
                        F.append(_f("error", "unknown_event", f"{f}: node {nid}", f"event {e['event']} does not exist"))
    for q, d in ctx.quests.items():
        if d.get("status") == "planning":
            continue
        for it in d.get("items") or []:
            iid = it if isinstance(it, str) else it["id"]
            done = f"quest:{q}:done"
            for did, dd in ctx.dialogues.items():
                for nid, n in dd.get("nodes", {}).items():
                    for e in n.get("effects") or []:
                        if isinstance(e, dict) and (e.get("give_item") == iid or (isinstance(e.get("give_item"), dict) and e["give_item"].get("id") == iid)):
                            if f'"not_flag": "{d.get("start", {}).get("when", {}).get("flag", "")}"' not in json.dumps(dd.get("entry")) and not d.get("start"):
                                F.append(_f("info", "quest_item_source", f"{ctx.rel(ctx.dialogue_paths[did])}: node {nid}", f"gives {q}'s quest item {iid}: make sure it cannot be given again after completion ({done})", heuristic=True))
    try:
        import cinefx
        for f in cinefx.check_all(cinefx.Ctx()):
            if f["code"] in ("unknown_actor", "missing_actor", "actor_not_in_room"):
                F.append(_f("warning", "cinematic_actor", f["where"], f["msg"]))
    except Exception:
        pass
    return F


# ---------------------------------------------------------------- progression testing (bounded, deterministic)
class Sim:
    """Bounded breadth-first search over an abstraction of one level: the player's room, flags (quest state included),
    inventory ids, marks and party. Actions: exits (locked_if), area and interact triggers (if / once), NPC conversations
    (every choice path, conditions evaluated by narrcore = the engine's semantics), intro dialogues, utility interactions,
    encounter wins (on_clear), quest ticks and hooks after every action. Anything the model approximates (utility
    minigames, scripted movement, cinematics, timing) is listed as needing manual playtesting."""

    def __init__(self, ctx, level, start=None, max_states=20000, max_paths=64):
        import questfx as Q
        self.Q, self.ctx, self.level, self.lv = Q, ctx, level, ctx.levels[level]
        self.rooms = {r["id"]: r for r in self.lv.get("rooms") or []}
        self.max_states, self.max_paths = max_states, max_paths
        pl = self.lv.get("player") or {}
        cfg = dict(start or {})
        cfg.setdefault("party", pl.get("party") or [])
        cfg.setdefault("hero", (cfg["party"] or [None])[0])
        if pl.get("marks") is not None:
            cfg["marks"] = max(int(cfg.get("marks") or 0), int(pl["marks"]))
        self.start_cfg = cfg
        self.start_room = pl.get("start_room") or next(iter(self.rooms), None)
        self.relevant = self._relevant_flags()
        self.manual = set()
        self.dup_rewards = []
        self.tick_violations = []
        self.exit_open = {}

    def _relevant_flags(self):
        """Flags that can change behaviour: read by any condition in content, by the engine code, or by the quest
        runtime. Flags nobody reads (flavour records) are left out of the search key so equivalent states merge."""
        import flagindex as FI
        idx = FI.Index(self.ctx)
        rel = set()
        self.local_flags = set()
        for f, refs in idx.refs.items():
            readers = {r["file"] for r in refs if r["role"] in ("check", "listen", "engine", "engine_check")}
            setters = {r["file"] for r in refs if r["role"] == "set"}
            if not readers:
                continue
            # dialogue-local flags (set and read only inside one dialogue: "seen this line" variants) do not steer
            # progression; merging them keeps the search small (an approximation listed in the report)
            if len(readers) == 1 and readers == setters and next(iter(readers)).endswith(".dialogue.json") and self._local_safe(f, next(iter(readers))):
                self.local_flags.add(f)
                continue
            rel.add(f)
        for q in self.ctx.quests.values():
            for k, v in N.cond_refs(q.get("available_if")) + N.cond_refs((q.get("start") or {}).get("when")) + N.cond_refs(q.get("complete_if")) + N.cond_refs(q.get("fail_if")):
                if k in ("flag", "not_flag"):
                    rel.add(v)
            for s_ in q.get("stages") or [{"objectives": q.get("objectives") or []}]:
                for o in s_.get("objectives") or []:
                    for k, v in N.cond_refs(o.get("complete_if")):
                        if k in ("flag", "not_flag"):
                            rel.add(v)
                    if (o.get("target") or {}).get("flag"):
                        rel.add(o["target"]["flag"])
        return rel

    def _local_safe(self, f, rel):
        """A dialogue-local flag may be merged only when it hides nothing: the state-changing effects reachable in its
        dialogue are the same with the flag set and unset (other conditions treated as unknown)."""
        did = Path(rel).name.split(".")[0]
        d = self.ctx.dialogues.get(did)
        if not d:
            return False

        def ev(c, val):
            if not c:
                return {True}
            k, v = next(iter(c.items()))
            if k in ("flag", "not_flag") and v == f:
                return {val if k == "flag" else not val}
            if k == "all":
                sets = [ev(x, val) for x in v]
                return {all(t) for t in __import__("itertools").product(*sets)} if sets else {True}
            if k == "any":
                sets = [ev(x, val) for x in v]
                return {any(t) for t in __import__("itertools").product(*sets)} if sets else {False}
            if k == "not":
                return {not x for x in ev(v, val)}
            return {True, False}

        def effects(val):
            starts = []
            for e in d.get("entry") or []:   # first match wins: later rules are reachable only while no earlier one is certain
                r = ev(e.get("if"), val)
                if True in r:
                    starts.append(e["node"])
                if r == {True}:
                    break
            seen, stack, out = set(), starts, set()
            while stack:
                n = stack.pop()
                if n in seen or n not in d.get("nodes", {}):
                    continue
                seen.add(n)
                nd = d["nodes"][n]
                for ef in nd.get("effects") or []:
                    k = next(iter(ef), None)
                    if k and k not in ("bark", "anim", "npc_anim", "enemy_anim", "expression", "closeup", "hero_place", "objective") and ef.get("set_flag") != f:
                        out.add(json.dumps(ef, sort_keys=True))
                if nd.get("choices"):
                    for c in nd["choices"]:
                        if True in ev(c.get("if"), val):
                            for ef in c.get("effects") or []:
                                if ef.get("set_flag") != f:
                                    out.add(json.dumps(ef, sort_keys=True))
                            stack.append(c.get("next"))
                else:
                    stack.append(nd.get("next"))
            return out
        return effects(True) == effects(False)

    def _keep(self, f):
        return f.startswith(("quest:", "~enc:", "~won:", "~util:", "~telepathy:", "~charm:", "~seen:")) or f in self.relevant or (f.startswith("~trig:") and f[6:] in self.trig_relevant)

    @property
    def trig_relevant(self):
        if not hasattr(self, "_trel"):
            out = set()
            for r in self.rooms.values():
                for t in r.get("triggers") or []:
                    txt = json.dumps(t.get("effects") or t.get("do") or [])
                    if any(x in txt for x in ('"set_flag"', '"clear_flag"', '"give_item"', '"take_item"', '"add_marks"', '"transfer_marks"', '"go"', '"start_dialogue"', '"say"', '"quest"', '"end_level"', '"start_encounter"', '"todo"', '"cinematic"')):
                        out.add(t.get("id"))
            self._trel = out
        return self._trel

    @property
    def memories(self):
        if not hasattr(self, "_mem"):
            self._mem = {p.name.split(".")[0]: json.loads(p.read_text(encoding="utf-8")) for p in (Path(self.ctx.root) / "content/memories").glob("*.memory.json")}
        return self._mem

    # state helpers
    def key(self, room, st):
        return (room, frozenset(f for f in st.flags if self._keep(f)), tuple(sorted(i["id"] for i in st.inv)), st.marks, tuple(st.party))

    def host(self, st):
        H = self.Q.Host(st, self.ctx, level=self.level)
        run = H.run

        def ran(effects):   # a quest whose completion ends the level: the hand-over happens inside the quest runtime
            run(effects)
            if any(isinstance(e, dict) and "end_level" in e for e in effects or []):
                H.st.flags["~seen:@end"] = 1
        H.run = ran
        return H

    def settle(self, st, H, hooks=()):
        for t, d in hooks:
            self.Q.hook(t, d, H)
        self.Q.tick(H)

    def apply(self, effs, st, room, H, goal):
        """Apply effects like runEffects; returns (room, goal_reached). Scripts: instant steps, go, say."""
        for ef in effs or []:
            if not isinstance(ef, dict) or not ef:
                continue
            k, v = next(iter(ef.items()))
            if k == "end_level" or (k == "todo" and isinstance(v, str) and FINISH.search(v)):
                goal[0] = True
            elif k == "script":
                for step in v or []:
                    if not isinstance(step, dict) or not step:
                        continue
                    sk, sv = next(iter(step.items()))
                    if sk == "go" and isinstance(sv, dict) and sv.get("room") in self.rooms:
                        room = sv["room"]
                        self.settle(st, H, [("room_enter", {"room": room})])
                    elif sk == "say" and sv in self.ctx.dialogues:
                        paths = self.dialogue_paths(sv, st, H)
                        if paths:
                            st2 = paths[0][0]
                            st.flags, st.inv, st.marks = st2.flags, st2.inv, st2.marks
                            goal[0] = goal[0] or paths[0][1]
                            room = paths[0][2] or room
                    elif sk in N.EFFECT_KEYS or sk == "quest":
                        room = self.apply([step], st, room, H, goal)
                    elif sk in ("camera_reveal", "move_to", "walk_to", "wait", "pose", "face", "bark", "hide_below", "coast_stop", "hide_hero", "prop_move"):
                        continue
                    else:
                        self.manual.add(f"script step {sk}")
            elif k == "start_dialogue" and v in self.ctx.dialogues:
                paths = self.dialogue_paths(v, st, H)
                if paths:
                    st2, g2, r2 = paths[0]
                    st.flags, st.inv, st.marks = st2.flags, st2.inv, st2.marks
                    goal[0] = goal[0] or g2
                    room = r2 or room
                    if len(paths) > 1:
                        self.manual.add(f"chained dialogue {v} (first path only)")
            elif k == "start_encounter":
                st.flags[f"~enc:{v}"] = 1
            elif k == "memory" and v in self.memories:
                self.manual.add(f"memory {v} (modelled as read to the end)")
                room = self.apply(self.memories[v].get("effects"), st, room, H, goal)
            elif k == "cinematic":
                self.manual.add(f"cinematic {v if isinstance(v, str) else v.get('id')}")
                room = self.cinematic(v if isinstance(v, str) else (v or {}).get("id"), st, room, H, goal)
            else:
                N.apply_effects([ef], st, H, mode="sim")
                if k == "give_item":
                    self.Q.hook("item", {"item": v.get("id") if isinstance(v, dict) else v}, H)
                if k == "set_flag":
                    self.Q.hook("flag", {"flag": v}, H)
        return room

    def cinematic(self, cid, st, room, H, goal, depth=0):
        """Outcome of a cinematic: persistent effects in its staging, its dialogue (first path), its end effects, then the shot it cuts to
        (step "transition"). Staging and timing are not modelled."""
        cj = self.ctx.cinematics.get(cid)
        if not cj or depth > 40:
            return room
        inner, nxt = [], []

        def walk(o):
            if isinstance(o, list):
                for x in o:
                    walk(x)
            elif isinstance(o, dict):
                if isinstance(o.get("effects"), list):
                    inner.extend(e for e in o["effects"] if isinstance(e, dict) and next(iter(e), None) in ("set_flag", "clear_flag", "give_item", "take_item", "add_marks", "end_level"))
                if isinstance(o.get("transition"), dict):
                    nxt.append(o["transition"])
                for k, x in o.items():
                    if k not in ("effects", "transition", "end", "skip_end", "on_complete", "poses", "actors"):
                        walk(x)
        walk(cj)
        room = self.apply(inner, st, room, H, goal)
        busy = self.__dict__.setdefault("_talking", set())
        if cj.get("dialogue") in self.ctx.dialogues and not cj.get("attach") and cj["dialogue"] not in busy:   # attach: staged over a dialogue that is already running
            busy.add(cj["dialogue"])
            try:
                room = self.apply([{"start_dialogue": cj["dialogue"]}], st, room, H, goal)
            finally:
                busy.discard(cj["dialogue"])
        room = self.apply((cj.get("end") or []) + (cj.get("on_complete") or []), st, room, H, goal)
        for x in nxt:
            if x.get("room") in self.rooms:
                room = x["room"]
            if x.get("cinematic"):
                room = self.cinematic(x["cinematic"], st, room, H, goal, depth + 1)
        return room

    def dialogue_paths(self, did, st0, H0):
        """Every end state of one conversation (DFS over choices; bounded). Memoized per dialogue and state."""
        key = (did, frozenset(f for f in st0.flags if self._keep(f)), tuple(sorted(i["id"] for i in st0.inv)), st0.marks, tuple(st0.party))
        memo = self.__dict__.setdefault("_memo", {})
        if key not in memo:
            memo[key] = self._dialogue_paths(did, st0)
        return [(s.copy(), g, r) for s, g, r in memo[key]]

    def _dialogue_paths(self, did, st0):
        d = self.ctx.dialogues[did]
        out = []
        st = st0.copy()
        H = self.host(st)
        node, _ = N.entry_node(d, st, H)
        stack = [(node, st, 0, None, False)]
        while stack and len(out) < self.max_paths:
            node, st, depth, room, g0 = stack.pop()
            H = self.host(st)
            goal = [g0]
            while node and node != "@end" and depth < 60:
                depth += 1
                n = d["nodes"].get(node)
                if n is None:
                    break
                room = self.apply(n.get("effects"), st, room, H, goal)
                self.Q.hook("dialogue_node", {"dialogue": did, "node": node}, H)
                chs = [c for c in N.node_choices(n, st, H) if c["ok"]]
                if n.get("choices"):
                    if not chs:
                        break
                    for c in chs[1:]:
                        st2 = st.copy()
                        H2 = self.host(st2)
                        g2 = [goal[0]]
                        r2 = self.apply(c["effects"], st2, room, H2, g2)
                        stack.append((c["next"], st2, depth, r2, g2[0]))
                    room = self.apply(chs[0]["effects"], st, room, H, goal)
                    node = chs[0]["next"]
                else:
                    node = n.get("next")
            self.Q.tick(H)
            out.append((st, goal[0], room))
        if stack:
            self.manual.add(f"dialogue {did}: more than {self.max_paths} paths (bounded)")
        return out

    def actions(self, room, st):
        """[(label, function(st copy) -> (room, goal))]."""
        r = self.rooms[room]
        acts = []
        for e in r.get("exits") or []:
            to = e.get("to_room") or e.get("to")
            if to not in self.rooms:
                continue
            locked = e.get("locked_if")
            H = self.host(st)
            ok = not locked or not N.cond(locked, st, H)
            if e.get("lockpick") and not ok:
                acts.append((f"lockpick {e.get('id')}", self._lockpick(e)))
                self.manual.add(f"lockpick minigame on {e.get('id')} (modelled as success)")
            if ok:
                self.exit_open[e.get("id")] = True
                acts.append((f"exit {e.get('id')} -> {to}", self._go(to)))
            else:
                self.exit_open.setdefault(e.get("id"), False)
        for it in r.get("interactions") or []:   # door / stairs hotspots (content-format.md "Authored scene placement")
            if it.get("kind") == "note":
                continue
            for dst in it.get("destinations") or [it]:
                to = dst.get("to_room")
                if to in self.rooms and not (it.get("if") and not N.cond(it["if"], st, self.host(st))):
                    acts.append((f"{it.get('kind', 'door')} {it.get('id')} -> {to}", self._go(to)))
        for t in r.get("triggers") or []:
            tid = t.get("id")
            if t.get("once") and st.flags.get(f"~trig:{tid}"):
                continue
            if t.get("if") and not N.cond(t["if"], st, self.host(st)):
                continue
            acts.append((f"trigger {tid}", self._trigger(t)))
        for n in r.get("npcs") or []:
            if n.get("if") and not N.cond(n["if"], st, self.host(st)):
                continue
            if n.get("cinematic") in self.ctx.cinematics:
                acts.append((f"cinematic {n.get('cinematic')} ({n.get('id')})", self._cine_talk(n)))
            elif n.get("dialogue") in self.ctx.dialogues:
                acts.append((f"talk {n.get('id')}", self._talk(n)))
            for k in ("telepathy", "charm"):
                if isinstance(n.get(k), dict) and n[k].get("dialogue") in self.ctx.dialogues and not st.flags.get(f"~{k}:{n.get('id')}"):
                    acts.append((f"{k} {n.get('id')}", self._utility_dialogue(n, k)))
                    self.manual.add(f"{k} minigame on {n.get('id')} (modelled as success)")
            if n.get("cinematic"):
                self.manual.add(f"NPC cinematic {n.get('cinematic')} (dialogue and end effects modelled; staging not)")
        fm = r.get("first_magick")
        if fm and st.flags.get("mr_coached") and not st.flags.get("mr_awakened"):   # engine: hold U, then let go (step())
            acts.append(("first magick", lambda s, rm, c=fm["release"]: self._magick(c, s, rm)))
        for kind in ("minds", "trails"):   # act2-systems.md: read a mind, follow a trail
            for m in r.get(kind) or []:
                if m.get("effects") and not st.flags.get(f"~util:{m.get('id')}:{kind}") and not (m.get("if") and not N.cond(m["if"], st, self.host(st))):
                    acts.append((f"{kind[:-1]} {m.get('id')}", self._prop_utility({"id": m.get("id"), kind: m}, kind)))
                    self.manual.add(f"{kind[:-1]} {m.get('id')} (modelled as success)")
        for P in r.get("props") or []:
            if P.get("if") and not N.cond(P["if"], st, self.host(st)):
                continue
            for k in ("telekinesis", "strength", "repair", "arcane", "steal", "sketch", "scry"):
                if isinstance(P.get(k), dict) and not st.flags.get(f"~util:{P.get('id')}:{k}"):
                    acts.append((f"{k} {P.get('id')}", self._prop_utility(P, k)))
        for e in r.get("encounters") or []:
            active = st.flags.get(f"~enc:{e.get('id')}") or (e.get("auto_start") and not st.flags.get(f"~won:{e.get('id')}"))
            if active and not st.flags.get(f"~won:{e.get('id')}"):
                acts.append((f"win encounter {e.get('id')}", self._win(e)))
                self.manual.add(f"combat outcome of {e.get('id')} (modelled as a win; knockouts reset it)")
        return acts

    def _magick(self, cid, st, room):
        H = self.host(st)
        goal = [False]
        room = self.cinematic(cid, st, room, H, goal)
        self.settle(st, H)
        return [(room, st, goal[0])]

    def _go(self, to):
        def f(st, room):
            H = self.host(st)
            goal = [False]
            self.settle(st, H, [("room_enter", {"room": to})])
            r = self.rooms[to]
            if r.get("intro_dialogue") in self.ctx.dialogues and not st.flags.get(f"~seen:{to}"):
                st.flags[f"~seen:{to}"] = 1
                paths = self.dialogue_paths(r["intro_dialogue"], st, H)
                if paths:
                    st2, g, r2 = paths[0]
                    st.flags, st.inv, st.marks = st2.flags, st2.inv, st2.marks
                    goal[0] = g
                    if r2:
                        return [(r2, st, goal[0])]
            if self.lv.get("player", {}).get("goal_room") == to:
                goal[0] = True
            return [(to, st, goal[0])]
        return f

    def _trigger(self, t):
        def f(st, room):
            H = self.host(st)
            if t.get("once"):
                st.flags[f"~trig:{t.get('id')}"] = 1
            goal = [False]
            room2 = self.apply(t.get("effects") or t.get("do") or [], st, room, H, goal)
            self.Q.tick(H)
            return [(room2 or room, st, goal[0])]
        return f

    def _talk(self, n):
        def f(st, room):
            H = self.host(st)
            self.Q.hook("npc", {"npc": n.get("id")}, H)
            return [(r2 or room, s2, g) for s2, g, r2 in self.dialogue_paths(n["dialogue"], st, H)]
        return f

    def _cine_talk(self, n):
        def f(st, room):
            H = self.host(st)
            self.Q.hook("npc", {"npc": n.get("id")}, H)
            cj = self.ctx.cinematics[n["cinematic"]]
            did = cj.get("dialogue") or n.get("dialogue")
            outs = self.dialogue_paths(did, st, H) if did in self.ctx.dialogues else [(st, False, None)]
            res = []
            for s2, g, r2 in outs:
                H2 = self.host(s2)
                goal = [g]
                r3 = self.apply((cj.get("end") or []) + (cj.get("on_complete") or []), s2, r2 or room, H2, goal)
                self.Q.hook("cinematic_end", {"cinematic": n["cinematic"]}, H2)
                res.append((r3 or r2 or room, s2, goal[0]))
            return res
        return f

    def _utility_dialogue(self, n, k):
        def f(st, room):
            st.flags[f"~{k}:{n.get('id')}"] = 1
            H = self.host(st)
            N.apply_effects(n[k].get("effects"), st, H, mode="sim")
            self.Q.hook("utility", {"utility": k}, H)
            return [(r2 or room, s2, g) for s2, g, r2 in self.dialogue_paths(n[k]["dialogue"], st, H)]
        return f

    def _prop_utility(self, P, k):
        def f(st, room):
            st.flags[f"~util:{P.get('id')}:{k}"] = 1
            H = self.host(st)
            goal = [False]
            room2 = self.apply(P[k].get("effects") or [], st, room, H, goal)
            self.Q.hook("utility", {"utility": {"strength": "strength_utility"}.get(k, k)}, H)
            self.Q.tick(H)
            return [(room2 or room, st, goal[0])]
        return f

    def _lockpick(self, e):
        def f(st, room):
            st.flags[e["lockpick"]["flag"]] = 1
            self.Q.hook("utility", {"utility": "lockpick"}, self.host(st))
            return [(room, st, False)]
        return f

    def _win(self, e):
        def f(st, room):
            st.flags.pop(f"~enc:{e.get('id')}", None)
            st.flags[f"~won:{e.get('id')}"] = 1
            H = self.host(st)
            goal = [False]
            room2 = self.apply(e.get("on_clear") or [], st, room, H, goal)
            self.settle(st, H, [("encounter_clear", {"room": room, "encounter": e.get("id")})])
            return [(room2 or room, st, goal[0])]
        return f

    def run(self):
        st0 = N.State.from_config(self.start_cfg, self.ctx)
        H0 = self.host(st0)
        self.settle(st0, H0, [("level_start", {}), ("room_enter", {"room": self.start_room})])
        start = (self.start_room, st0)
        k0 = self.key(*start)
        parent = {k0: None}
        states = {k0: start}
        edges = {}
        goals = []
        q = deque([k0])
        truncated = False
        while q:
            k = q.popleft()
            room, st = states[k]
            for label, fn in self.actions(room, st):
                for room2, st2, goal in fn(st.copy(), room):
                    goal = goal or bool(st2.flags.get("~seen:@end"))
                    # quest ticks are idempotent: re-ticking a settled state changes nothing (save / reload consistency)
                    chk = st2.copy()
                    self.Q.tick(self.host(chk))
                    if chk.flags != st2.flags or chk.marks != st2.marks:
                        self.tick_violations.append(label)
                    k2 = self.key(room2, st2)
                    edges.setdefault(k, []).append((label, k2, goal))
                    if goal:
                        goals.append((k, label, k2))
                    near = (room2, k2[1], k2[2], k2[4])
                    if k2 not in parent:
                        same_but_richer = [x for x in states if (x[0], x[1], x[2], x[4]) == near and x[3] < k2[3]]
                        if same_but_richer and room2 == room and k2[1] == k[1] and k2[2] == k[2]:
                            self.dup_rewards.append({"action": label, "room": room, "marks": [k[3], k2[3]]})
                            continue
                        if len(states) >= self.max_states:
                            truncated = True
                            continue
                        parent[k2] = (k, label)
                        states[k2] = (room2, st2)
                        if not goal:
                            q.append(k2)
        self.states, self.edges, self.parent, self.goals, self.truncated, self.k0 = states, edges, parent, goals, truncated, k0
        self.frontier = set(q)
        return self

    def path_to(self, k):
        out = []
        while self.parent.get(k):
            k, label = self.parent[k][0], self.parent[k][1]
            out.append(label)
        return list(reversed(out))

    def report(self):
        goal_src = {g[0] for g in self.goals}
        can = set(goal_src) | {g[2] for g in self.goals}   # the end state itself is not a dead end
        rev = {}
        for a, outs in self.edges.items():
            for _, b, _g in outs:
                rev.setdefault(b, set()).add(a)
        stack = list(can)
        while stack:
            x = stack.pop()
            for y in rev.get(x, ()):
                if y not in can:
                    can.add(y)
                    stack.append(y)
        expanded = set(self.edges) | {k for k in self.states if k not in self.frontier}
        dead = [k for k in self.states if k not in can and k in expanded]
        res = {"level": self.level, "states": len(self.states), "truncated": self.truncated, "goal_reachable": bool(self.goals)}
        if self.goals:
            k, label, _ = min(self.goals, key=lambda g: len(self.path_to(g[0])))
            res["shortest_goal_path"] = self.path_to(k) + [label]
            res["verdict"] = "proven_reachable"
        else:
            res["verdict"] = "heuristic_unreached" if self.truncated else "proven_impossible"
        if self.goals and dead:
            ex = min(dead, key=lambda k: len(self.path_to(k)))
            res["softlocks"] = {"count": len(dead), "proven": not self.truncated, "example_path": self.path_to(ex), "example_room": self.states[ex][0],
                                "example_flags": sorted(f for f in ex[1] if not f.startswith("~"))[:20]}
        Q = self.Q
        mandatory = [q for q, d in self.ctx.quests.items() if (d.get("scope") or {}).get("level") == self.level and d.get("mandatory") and d.get("status", "implemented") == "implemented"]
        qres = {}
        for qid in [q for q, d in self.ctx.quests.items() if (d.get("scope") or {}).get("level") == self.level and d.get("status", "implemented") == "implemented"]:
            done = [k for k in self.states if f"quest:{qid}:done" in k[1]]
            goal_without = [g for g in self.goals if f"quest:{qid}:done" not in g[2][1]]
            qres[qid] = {"completable": bool(done), "mandatory": qid in mandatory, "path": self.path_to(min(done, key=lambda k: len(self.path_to(k)))) if done else None,
                         "level_ends_without_it": bool(goal_without)}
        res["quests"] = qres
        res["exits_never_open"] = sorted(e for e, ok in self.exit_open.items() if not ok)
        res["reward_duplication"] = self.dup_rewards[:10]
        res["tick_idempotence_violations"] = sorted(set(self.tick_violations))[:10]
        res["manual_playtest"] = sorted(self.manual)
        res["merged_local_flags"] = len(self.local_flags)
        return res


def simulate(ctx=None, levels=None, max_states=20000, chain=False):
    ctx = ctx or N.Ctx()
    m = model(ctx)
    order = levels or [l for l in _play_order(ctx, m) if not l.startswith("test_")]
    if chain and not levels:   # only what a player can reach: a retired level (level2_breakfast) has no place in the chain
        reach = {l for c in m["campaigns"].values() for l in c["levels"] or []} | {n for L in m["levels"].values() for n in L["next"]}
        order = [l for l in order if l in reach]
    out, carry = [], None
    for lid in order:
        if lid not in ctx.levels:
            out.append({"level": lid, "error": "unknown level"})
            continue
        start = None
        if chain and carry:
            start = carry
        s = Sim(ctx, lid, start, max_states=max_states).run()
        rep = s.report()
        out.append(rep)
        if chain and s.goals:   # representative route transition: carry the shortest goal state (flags, inventory, marks)
            k = min(s.goals, key=lambda g: len(s.path_to(g[0])))[2]
            st = s.states.get(k, (None, None))[1] or s.states[min(s.goals, key=lambda g: len(s.path_to(g[0])))[0]][1]
            carry = {"flags": [f for f in st.flags if not f.startswith("~")], "inventory": [i["id"] for i in st.inv], "marks": st.marks}
            rep["carried_to_next"] = {"flags": len(carry["flags"]), "inventory": carry["inventory"], "marks": carry["marks"]}
        else:
            carry = None
    return out


def progression_findings(results):
    F = []
    for r in results:
        lid = r.get("level")
        if r.get("error"):
            F.append(_f("error", "sim_error", lid, r["error"]))
            continue
        if r["verdict"] == "proven_impossible":
            F.append(_f("error", "goal_unreachable", lid, "the level's end cannot be reached in the model (exhaustive within the abstraction): softlock"))
        elif r["verdict"] == "heuristic_unreached":
            F.append(_f("warning", "goal_not_found", lid, f"no end found within {r['states']} states (search truncated): heuristic", heuristic=True))
        sl = r.get("softlocks")
        if sl:
            F.append(_f("error" if sl["proven"] else "warning", "softlock", lid,
                        f"{sl['count']} reachable state(s) from which the end can no longer be reached, e.g. in {sl['example_room']} after: {' → '.join(sl['example_path'][-6:])}",
                        **({} if sl["proven"] else {"heuristic": True})))
        for q, x in (r.get("quests") or {}).items():
            if not x["completable"]:
                F.append(_f("error" if x["mandatory"] else "warning", "quest_uncompletable", f"{lid}: {q}", "no reachable state completes this quest"))
            elif x["mandatory"] and x["level_ends_without_it"]:
                F.append(_f("warning", "mandatory_quest_skippable", f"{lid}: {q}", "the level can end with this mandatory quest incomplete"))
        for d in r.get("reward_duplication") or []:
            F.append(_f("warning", "reward_duplication", lid, f"repeating '{d['action']}' in {d['room']} pays again (marks {d['marks'][0]} → {d['marks'][1]})"))
        for a in r.get("tick_idempotence_violations") or []:
            F.append(_f("error", "quest_tick_not_idempotent", lid, f"after '{a}' a second quest tick changes state (reload would differ)"))
        for e in r.get("exits_never_open") or []:
            F.append(_f("info", "exit_never_opens", f"{lid}: {e}", "this locked exit never opens in the model", heuristic=True))
    return F


# ---------------------------------------------------------------- graph / registry
def graph(m):
    nodes, edges = [], []
    for cid, c in m["campaigns"].items():
        nodes.append({"id": f"campaign:{cid}", "kind": "campaign", "label": c["name"]})
        prev = f"campaign:{cid}"
        for lid in c["levels"] or []:
            edges.append({"from": prev, "to": f"level:{lid}", "kind": "order"})
            prev = f"level:{lid}"
    for lid, L in m["levels"].items():
        if L["test"]:
            continue
        nodes.append({"id": f"level:{lid}", "kind": "level", "label": L["title"] or lid, "party": L["party"], "quests": L["quests"], "bosses": L["bosses"],
                      "indicator": "tested" if L["probes"] else "playable" if L["campaign"] or any(lid in x["next"] for x in m["levels"].values()) else "implemented"})
        for n in L["next"]:
            edges.append({"from": f"level:{lid}", "to": f"level:{n}", "kind": "handover"})
        for q in L["quests"]:
            nodes.append({"id": f"quest:{q}", "kind": "quest", "label": q})
            edges.append({"from": f"level:{lid}", "to": f"quest:{q}", "kind": "contains"})
    for u in m["units"]:
        nodes.append({"id": f"unit:{u['unit_id']}", "kind": "unit", "label": u["title"], "act": u["act"], "lead": u["lead"], "group": u["group"], "role": u["role"],
                      "boss": u["boss"], "indicator": u["indicator"], "blocked": u["blocked"], "decisions": u["decisions"], "level": u["level_id"]})
        if u.get("level_id") and u["level_id"] in m["levels"]:
            edges.append({"from": f"unit:{u['unit_id']}", "to": f"level:{u['level_id']}", "kind": "built_as"})
    return {"nodes": nodes, "edges": edges}


def overview(m):
    """Compact campaign overview for AI retrieval (a few KB)."""
    lines = [f"campaign {k}: {', '.join(v['levels'] or [])} (cap {v['level_cap']})" for k, v in m["campaigns"].items()]
    lines.append("levels: " + "; ".join(f"{l}[{','.join(L['party'])}]→{','.join(L['next']) or '·'}" for l, L in m["levels"].items() if not L["test"]))
    if m["units"]:
        for row in progress(m):
            lines.append(f"act {row['act']} {row['group']}: " + ", ".join(f"{k} {v}" for k, v in row.items() if k in INDICATORS and v))
    else:
        lines.append("production register: not present on this branch (PR #16)")
    lines.append("open decisions: " + "; ".join(f"{d['id']} ({d['question'][:60]})" for d in m["decisions"] if d.get("status") == "open"))
    lines.append("story grants: " + "; ".join(f"{p['character']}:{p['flag'] or 'join'}→{'/'.join(p['abilities'])}@{','.join(p['set_in']) or 'unset'}" for p in m["powers"]))
    return "\n".join(lines)


def registry_block(ctx):
    m = model(ctx)
    return {"campaign_overview": overview(m), "campaign_levels": {l: {"party": L["party"], "next": L["next"], "quests": L["quests"]} for l, L in m["levels"].items() if not L["test"]}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["check", "progress", "simulate", "graph", "report", "overview"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--act")
    ap.add_argument("--max-states", type=int, default=20000)
    ap.add_argument("--chain", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default="build/reports")
    a = ap.parse_args(argv)
    ctx = N.Ctx()
    if a.cmd == "overview":
        print(overview(model(ctx)))
        return 0
    if a.cmd == "check":
        m = model(ctx)
        F = check_model(m, ctx) + continuity(ctx, m)
        errs = [f for f in F if f["severity"] == "error"]
        if a.json:
            print(json.dumps(F, indent=1, ensure_ascii=False))
        else:
            for f in F:
                if f["severity"] != "info":
                    print(f"  {f['severity']:7} [{f['code']}] {f['where']}: {f['msg']}{' (heuristic)' if f.get('heuristic') else ''}")
            print(f"{len(errs)} error(s), {sum(f['severity'] == 'warning' for f in F)} warning(s)")
            print("OK" if not errs else "FAILED")
        return 1 if errs else 0
    if a.cmd == "progress":
        m = model(ctx)
        rows = progress(m, a.act)
        if a.json:
            print(json.dumps(rows, indent=1))
        elif not m["register"]["present"]:
            print(f"production register {REGISTER} not found (PR #16 is not merged on this branch); level evidence only:")
            for l, L in m["levels"].items():
                if not L["test"]:
                    print(f"  {l:28} party {','.join(L['party']):16} probes {len(L['probes'])} quests {len(L['quests'])}")
        else:
            for r in rows:
                print(f"act {r['act']:2} {r['group']:28} " + " ".join(f"{k}:{r[k]}" for k in INDICATORS if r[k]))
        return 0
    if a.cmd == "simulate":
        res = simulate(ctx, a.args or None, a.max_states, a.chain)
        F = progression_findings(res)
        if a.json:
            print(json.dumps({"results": res, "findings": F}, indent=1, ensure_ascii=False))
        else:
            for r in res:
                print(f"{r.get('level'):28} {r.get('verdict', r.get('error'))} · {r.get('states', 0)} states{' (truncated)' if r.get('truncated') else ''}"
                      + (f" · {len(r['shortest_goal_path'])} steps" if r.get("shortest_goal_path") else ""))
            for f in F:
                if f["severity"] != "info":
                    print(f"  {f['severity']:7} [{f['code']}] {f['where']}: {f['msg']}")
        return 1 if any(f["severity"] == "error" for f in F) else 0
    if a.cmd == "graph":
        g = graph(model(ctx))
        print(json.dumps(g, indent=1) if a.json else f"{len(g['nodes'])} nodes, {len(g['edges'])} edges (use --json)")
        return 0
    if a.cmd == "report":
        m = model(ctx)
        out = ROOT / a.out
        out.mkdir(parents=True, exist_ok=True)
        cf = check_model(m, ctx) + continuity(ctx, m)
        res = simulate(ctx, None, a.max_states, chain=False)
        pf = progression_findings(res)
        (out / "campaign_model.json").write_text(json.dumps({"model": m, "graph": graph(m)}, indent=1, ensure_ascii=False, default=sorted), encoding="utf-8")
        (out / "campaign_continuity.json").write_text(json.dumps(cf, indent=1, ensure_ascii=False), encoding="utf-8")
        (out / "campaign_progression.json").write_text(json.dumps({"results": res, "findings": pf}, indent=1, ensure_ascii=False), encoding="utf-8")
        md = ["# Campaign report", "", "Generated by `python tools/campaignfx.py report` (design/rules/narrative.md \"Campaign\").", "", "## Overview", "", "```", overview(m), "```", "",
              "## Progression (bounded search)", "", "| level | verdict | states | steps | manual playtest items |", "|---|---|---|---|---|"]
        md += [f"| {r['level']} | {r.get('verdict', r.get('error'))} | {r.get('states', '')}{' (truncated)' if r.get('truncated') else ''} | {len(r.get('shortest_goal_path') or [])} | {len(r.get('manual_playtest') or [])} |" for r in res]
        md += ["", "## Findings", "", "| severity | code | where | message |", "|---|---|---|---|"]
        md += [f"| {f['severity']} | {f['code']} | {f['where']} | {f['msg']}{' (heuristic)' if f.get('heuristic') else ''} |" for f in cf + pf if f["severity"] != "info"]
        (out / "campaign_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"wrote {a.out}/campaign_report.md and campaign_*.json: {len(cf + pf)} findings")
        return 0


if __name__ == "__main__":
    sys.exit(main())
