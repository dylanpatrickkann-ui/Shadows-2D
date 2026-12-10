#!/usr/bin/env python3
"""Shadows 2D narrative core (Infrastructure Phase 6): one content index and one headless mirror of the engine's
condition / effect semantics for the narrative tools (dialogue, flags, quests, campaign, progression tests).

Rules: design/rules/narrative.md. The ENGINE is the authority: `cond` and `runEffects` in
engine/prototype/index.code.html and the quest runtime engine/shared/questfx.js. This module mirrors them for offline
checks; tests/narrative/vectors.json is the conformance suite both must pass (tests/narrative/narrative_node.cjs runs
the engine's own functions in node). Nothing here keeps a second narrative state: state is the engine's state shape
(flags, inventory, marks, party, per-character Sanity), and quest progress lives in namespaced flags
(`quest:<id>:...`, see tools/questfx.py), exactly as the engine stores it in saves.

Studio previews do NOT use this mirror: they run the engine's own functions inside the preview page (bridge.js). The
mirror serves the CLI, the validators and the progression simulator, where no browser runs.
"""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"
VOCAB = ROOT / "engine" / "shared" / "cine_vocabulary.json"

# Effects the dialogue sandbox applies to its private copy of the state (so later branches of the same conversation
# see them); every other persistent effect is listed as "would run", never applied. Mirrors SANDBOX_APPLY in the
# engine (runEffects, S.preview.sandbox).
SANDBOX_APPLY = {"set_flag", "clear_flag", "give_item", "take_item", "add_marks", "transfer_marks", "add_money", "take_money", "sanity", "objective", "quest", "expression"}
# Non-persistent effects that would start something outside the conversation: listed, not run, in a dialogue preview.
SANDBOX_LIST_ONLY = {"script", "cinematic", "event", "cancel_event", "start_encounter", "end_level", "checkpoint"}


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def vocab():
    return jload(VOCAB)


# ---------------------------------------------------------------- content index
class Ctx:
    """Read-only index of the narrative content. Cheap enough to rebuild per request (Studio) or per CLI run."""

    def __init__(self, root: Path | None = None):
        self.root = Path(root or ROOT)
        c = self.root / "content"
        self.content = c
        fl = jload(c / "flags.json") if (c / "flags.json").is_file() else {"flags": [], "groups": []}
        self.flag_decl = {}       # id -> declaration record (meaning, set_in, scope ...)
        self.flag_group_of = {}   # expanded flag -> group id
        for f in fl.get("flags", []):
            self.flag_decl[f["id"]] = f
        for g in fl.get("groups", []):
            for v in g["values"]:
                fid = f'{g["id"]}_{v}'
                self.flag_decl[fid] = {**g, "id": fid, "group": g["id"], "value": v}
                self.flag_group_of[fid] = g["id"]
        self.groups = {g["id"]: g for g in fl.get("groups", [])}
        self.levels, self.level_paths, self.level_dirs = {}, {}, {}
        for p in sorted((c / "levels").glob("*/*.level.json")):
            if p.name.startswith("_"):
                continue
            d = jload(p)
            self.levels[d["id"]] = d
            self.level_paths[d["id"]] = p
            self.level_dirs[d["id"]] = p.parent
        self.dialogues, self.dialogue_paths, self.dialogue_level = {}, {}, {}
        for p in sorted(c.rglob("*.dialogue.json")):
            if p.name.startswith("_"):
                continue
            d = jload(p)
            self.dialogues[d["id"]] = d
            self.dialogue_paths[d["id"]] = p
            parts = p.relative_to(c).parts
            self.dialogue_level[d["id"]] = parts[1] if parts[0] == "levels" else None
        self.scene_txt = {p.name.split(".")[0]: p for p in sorted(c.rglob("*.scene.txt")) if not p.name.startswith("_")}

        def typed(sub, suffix):
            out, paths = {}, {}
            for p in sorted(c.rglob(f"*.{suffix}.json")):
                if p.name.startswith("_"):
                    continue
                if sub and not p.is_relative_to(c / sub) and suffix not in ("event", "cinematic", "quest"):
                    continue
                d = jload(p)
                out[d["id"]] = d
                paths[d["id"]] = p
            return out, paths
        self.items, _ = typed("items", "item")
        self.characters, _ = typed("characters", "char")
        self.npcs, _ = typed("npcs", "npc")
        self.enemies, _ = typed("enemies", "enemy")
        self.utilities, _ = typed("utilities", "utility")
        self.abilities, _ = typed("abilities", "ability")
        self.events, self.event_paths = typed(None, "event")
        self.cinematics, self.cinematic_paths = typed(None, "cinematic")
        self.quests, self.quest_paths = typed(None, "quest")
        self.campaigns, self.campaign_paths = typed("campaigns", "campaign")
        self.costumes, _ = typed("costumes", "costume")

    # helpers ---------------------------------------------------------------
    def rel(self, p):
        return str(Path(p).relative_to(self.root))

    def room(self, level, room_id):
        for r in (self.levels.get(level) or {}).get("rooms", []):
            if r.get("id") == room_id:
                return r
        return None

    def warlocks(self):
        return {k for k, v in self.characters.items() if v.get("class") == "warlock"}

    def npc_ids(self):
        out = set(self.npcs)
        for lv in self.levels.values():
            for r in lv.get("rooms", []):
                out |= {n.get("id") for n in r.get("npcs", []) if n.get("id")}
        return out

    def speakers(self):
        out = {"narrator"} | set(self.characters) | set(self.npcs)
        for n in self.npcs.values():
            out |= set(n.get("aliases") or [])
        for d in self.dialogues.values():
            out |= set(d.get("speaker_aliases") or [])
        return out


# ---------------------------------------------------------------- state (the engine's state shape, headless)
@dataclass
class State:
    flags: dict = field(default_factory=dict)        # flag -> 1 (engine: S.flags)
    inv: list = field(default_factory=list)          # [{id, qty?, rewards?}] (engine: S.inv)
    marks: int = 0                                   # engine: S.marks = the LOCAL currency balance (legacy marks; D2 wallets)
    wallet: dict = field(default_factory=dict)       # engine: S.wallet, the other currencies (Phase 7A; local one lives in marks)
    local: str = "dollars"                           # engine: S.cur (level currency; registry default)
    followers: list = field(default_factory=list)    # engine: S.followers records ({id, state, room}); sim only reads them
    earned: int = 0
    party: list = field(default_factory=list)        # engine: S.party (the level's story party)
    hero: str | None = None                          # engine: HERO (the controlled character)
    sanity: dict = field(default_factory=dict)       # character -> Sanity (warlocks only)
    goal: str | None = None
    abilities: dict = field(default_factory=dict)    # character -> [ability ids learned] (story grants / playtest)
    warlocks: set = field(default_factory=lambda: {"evan", "alex"})
    log: list = field(default_factory=list)          # applied / suppressed effects (preview and simulation reports)

    @classmethod
    def from_config(cls, cfg: dict, ctx: Ctx | None = None):
        cfg = cfg or {}
        party = list(cfg.get("party") or ([cfg["hero"]] if cfg.get("hero") else []))
        hero = cfg.get("hero") or (party[0] if party else None)
        inv = []
        for it in cfg.get("inventory") or []:
            inv.append(dict(it) if isinstance(it, dict) else {"id": it})
        st = cls(flags={f: 1 for f in cfg.get("flags") or []}, inv=inv, marks=int(cfg.get("marks") or 0), party=party, hero=hero,
                 sanity=dict(cfg.get("sanity") or {}), abilities={k: list(v) for k, v in (cfg.get("abilities") or {}).items()})
        if ctx is not None:
            st.warlocks = ctx.warlocks()
        for q, s in (cfg.get("quests") or {}).items():   # quest states as the engine stores them (namespaced flags)
            import questfx
            questfx.force_state(st, q, s, ctx)
        return st

    def copy(self):
        return copy.deepcopy(self)

    def snapshot(self):
        return {"flags": sorted(self.flags), "inv": [dict(i) for i in self.inv], "marks": self.marks, "party": list(self.party),
                "hero": self.hero, "sanity": dict(self.sanity)}

    def has(self, item):
        return any(i["id"] == item for i in self.inv)


# ---------------------------------------------------------------- conditions (mirror of engine cond())
def cond(c, st: State, ctx: Ctx | None = None) -> bool:
    if not c:
        return True
    k, v = next(iter(c.items()))
    if k == "flag":
        return bool(st.flags.get(v))
    if k == "not_flag":
        return not st.flags.get(v)
    if k == "marks_gte":
        return st.marks >= v
    if k == "marks_lt":
        return st.marks < v
    if k == "inventory_empty":
        return (len(st.inv) == 0) == v
    if k == "has_item":
        return st.has(v)
    if k == "not_item":
        return not st.has(v)
    if k == "in_party":
        return v in st.party
    if k == "all":
        return all(cond(x, st, ctx) for x in v)
    if k == "any":
        return any(cond(x, st, ctx) for x in v)
    if k == "not":
        return not cond(v, st, ctx)
    if k == "sanity_lte":
        return st.hero in st.warlocks and st.sanity.get(st.hero, 100) <= v
    if k in ("quest", "objective"):
        import questfx
        return questfx.cond(k, v, st, ctx)
    if k in ("money_gte", "money_lt"):   # Phase 7A wallets (engine/shared/walletfx.js cond)
        m = {st.local: v} if isinstance(v, (int, float)) else (v or {})
        bal = lambda c: st.marks if c == st.local else int(st.wallet.get(c, 0))
        return all(bal(c) >= n for c, n in m.items()) if k == "money_gte" else all(bal(c) < n for c, n in m.items())
    if k == "follower":   # engine/shared/followfx.js cond; the simulator has no positions: "with_leader" = same room as recorded
        f = next((x for x in st.followers if x.get("id") == v.get("id")), None)
        if not f:
            return v.get("state") == "none"
        if v.get("state") is not None and f.get("state") not in (v["state"] if isinstance(v["state"], list) else [v["state"]]):
            return False
        if v.get("with_leader") is not None and (f.get("state") != "dismissed" and f.get("room") in (None, st.flags.get("~room"))) != bool(v["with_leader"]):
            return False
        return True
    return True   # engine: unknown keys pass (the validator reports them)


def explain(c, st: State, ctx: Ctx | None = None) -> dict:
    """Why a condition passes or fails: a tree whose leaves name the state they read. Same verdicts as cond()."""
    if not c:
        return {"ok": True, "why": "no condition"}
    k, v = next(iter(c.items()))
    if k in ("all", "any"):
        kids = [explain(x, st, ctx) for x in v]
        ok = all(x["ok"] for x in kids) if k == "all" else any(x["ok"] for x in kids)
        n = sum(x["ok"] for x in kids)
        return {"ok": ok, "cond": {k: "…"}, "why": f"{k}: {n}/{len(kids)} true", "children": kids}
    if k == "not":
        kid = explain(v, st, ctx)
        return {"ok": not kid["ok"], "cond": {"not": "…"}, "why": "not: inner is " + ("true" if kid["ok"] else "false"), "children": [kid]}
    ok = cond(c, st, ctx)
    why = {
        "flag": lambda: f"flag {v} is {'set' if st.flags.get(v) else 'not set'}",
        "not_flag": lambda: f"flag {v} is {'set' if st.flags.get(v) else 'not set'}",
        "has_item": lambda: f"{v} {'in' if st.has(v) else 'not in'} inventory",
        "not_item": lambda: f"{v} {'in' if st.has(v) else 'not in'} inventory",
        "inventory_empty": lambda: f"inventory has {len(st.inv)} item(s)",
        "marks_gte": lambda: f"marks {st.marks} (needs ≥ {v})",
        "marks_lt": lambda: f"marks {st.marks} (needs < {v})",
        "in_party": lambda: f"party is {', '.join(st.party) or '(empty)'}",
        "sanity_lte": lambda: (f"{st.hero} Sanity {st.sanity.get(st.hero, 100)} (needs ≤ {v})" if st.hero in st.warlocks else f"{st.hero} is not a warlock"),
    }.get(k)
    if k in ("quest", "objective"):
        import questfx
        txt = questfx.explain_leaf(k, v, st, ctx)
    else:
        txt = why() if why else f"unknown condition key {k!r} (the engine treats it as true)"
    return {"ok": ok, "cond": c, "why": txt}


def cond_refs(c, out=None):
    """Every (key, value) leaf of a condition (flags, items, quests ...)."""
    out = [] if out is None else out
    if not c or not isinstance(c, dict):
        return out
    for k, v in c.items():
        if k in ("all", "any"):
            for x in v:
                cond_refs(x, out)
        elif k == "not":
            cond_refs(v, out)
        else:
            out.append((k, v))
    return out


# ---------------------------------------------------------------- effects (headless mirror, state effects only)
def apply_effects(effects, st: State, ctx: Ctx | None = None, mode: str = "sim", src=None):
    """Apply a list of effects to `st`.

    mode "sim": the progression simulator: every state effect applies; presentation effects are logged.
    mode "sandbox": the dialogue preview: SANDBOX_APPLY effects apply to this private copy; anything that would start
    something outside the conversation is listed (st.log) and not run.
    """
    for ef in effects or []:
        if not isinstance(ef, dict) or not ef:
            continue
        k, v = next(iter(ef.items()))
        if mode == "sandbox" and (k in SANDBOX_LIST_ONLY or (PERSISTENT.get(k) and k not in SANDBOX_APPLY)):
            st.log.append({"would_run": ef})
            continue
        if k == "set_flag":
            st.flags[v] = 1
            sync_story_grants(st, ctx)
        elif k == "clear_flag":
            st.flags.pop(v, None)
        elif k == "give_item":
            iid = v.get("id") if isinstance(v, dict) else v
            reward = v.get("reward") if isinstance(v, dict) else None
            add_item(st, iid, reward)
        elif k == "take_item":
            iid = v.get("id") if isinstance(v, dict) else v
            st.inv = [i for i in st.inv if i["id"] != iid]
        elif k == "add_marks":
            st.marks += v
            st.earned += v
        elif k == "transfer_marks":
            st.marks += v
        elif k in ("add_money", "take_money"):   # Phase 7A wallets: atomic take, no conversion
            m = {st.local: v} if isinstance(v, (int, float)) else dict(v or {})
            bal = lambda c: st.marks if c == st.local else int(st.wallet.get(c, 0))
            sign = -1 if k == "take_money" else 1
            if all(bal(c) + sign * n >= 0 or (k == "add_money" and n >= 0) for c, n in m.items()):
                for c, n in m.items():
                    if c == st.local:
                        st.marks += sign * n
                    else:
                        st.wallet[c] = bal(c) + sign * n
        elif k == "follower":   # record state transitions only (no positions in the simulator)
            fid = next((v.get(c) for c in ("add", "follow", "wait", "dismiss", "goto", "place") if isinstance(v, dict) and v.get(c)), None)
            if fid:
                f = next((x for x in st.followers if x["id"] == fid), None)
                if v.get("add"):
                    if not f:
                        st.followers.append({"id": fid, "state": "follow", "room": None})
                    else:
                        f["state"] = "follow"
                elif f:
                    f["state"] = {"follow": "follow", "wait": "wait", "dismiss": "dismissed", "goto": "goto", "place": "wait"}[next(c for c in ("follow", "wait", "dismiss", "goto", "place") if v.get(c))]
        elif k == "sanity":
            if st.hero in st.warlocks:
                st.sanity[st.hero] = max(0, min(100, st.sanity.get(st.hero, 100) + (v or 0)))
        elif k == "objective":
            st.goal = v
        elif k == "quest":
            import questfx
            questfx.effect(v, st, ctx, mode=mode)
            continue
        elif k == "script":   # a script's instant effect steps still change state when it runs (sim only)
            if mode == "sim":
                apply_effects([s for s in v if isinstance(s, dict) and next(iter(s), None) in EFFECT_KEYS], st, ctx, mode)
        st.log.append({"applied" if k in SANDBOX_APPLY or mode == "sim" else "presentation": ef})
    return st


EFFECT_KEYS = set()
PERSISTENT = {}


def _load_effect_keys():
    try:
        V = vocab()["effects"]
        EFFECT_KEYS.update(V.keys())
        PERSISTENT.update({k: bool(v.get("persistent")) for k, v in V.items()})
    except Exception:   # pragma: no cover
        pass


_load_effect_keys()


def add_item(st: State, iid, reward=None):
    """Mirror of the engine's addItem (stack identities via `rewards`)."""
    cur = next((i for i in st.inv if i["id"] == iid), None)
    if reward:
        if cur is None:
            st.inv.append({"id": iid, "rewards": [reward]})
        elif reward not in (cur.get("rewards") or []):
            cur["qty"] = (cur.get("qty") or 1) + 1
            cur["rewards"] = (cur.get("rewards") or []) + [reward]
    elif cur is None:
        st.inv.append({"id": iid})


def sync_story_grants(st: State, ctx: Ctx | None):
    """Mirror of syncStoryGrants: party members learn the abilities their story grant flags unlock."""
    if ctx is None:
        return
    for cid in st.party:
        for g in (ctx.characters.get(cid) or {}).get("story_grants") or []:
            on = (g.get("on") == "join") if g.get("flag") is None else bool(st.flags.get(g["flag"]))
            if on:
                have = st.abilities.setdefault(cid, [])
                for a in g.get("abilities") or []:
                    if a not in have:
                        have.append(a)


# ---------------------------------------------------------------- dialogue walking (mirror of regDialogue/enterNode)
def entry_node(dlg: dict, st: State, ctx=None):
    """(node id, explanation rows) for the dialogue's entry rules: first match wins (engine TREES[id].start)."""
    rows, chosen = [], None
    for e in dlg.get("entry") or []:
        ex = explain(e.get("if"), st, ctx) if e.get("if") else {"ok": True, "why": "unconditional"}
        rows.append({"node": e.get("node"), "if": e.get("if"), "ok": ex["ok"], "explain": ex, "chosen": False})
        if ex["ok"] and chosen is None:
            chosen = e.get("node")
            rows[-1]["chosen"] = True
    return chosen, rows


def node_choices(node: dict, st: State, ctx=None):
    out = []
    for i, ch in enumerate(node.get("choices") or []):
        ex = explain(ch.get("if"), st, ctx) if ch.get("if") else {"ok": True, "why": "unconditional"}
        out.append({"index": i, "text": ch.get("text"), "next": ch.get("next"), "ok": ex["ok"], "explain": ex, "effects": ch.get("effects") or []})
    return out
