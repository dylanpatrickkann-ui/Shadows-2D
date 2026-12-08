#!/usr/bin/env python3
"""Character & animation framework: resolution rules, validation and coverage reports (shadows2d.charfx/1).

The runtime lives in engine/shared/charfx.js (engine, Studio workbench). This module mirrors its resolution rules for
the validator, the coverage reports and the AI context; tests/charfx/vectors.json is the conformance suite both
implementations pass (tests/charfx/test_charfx.py, tests/charfx/charfx_node.cjs). Rules: design/rules/character-appearance.md.

Usage:
  python tools/charfx.py report [--json] [--out build/reports]   # coverage reports (character_coverage.json / .md)
  python tools/charfx.py check                                    # validation only (also run by tools/validate.py)
  python tools/charfx.py resolve <costume> <animation>            # one resolution, with diagnostics
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
META_PATH = ROOT / "art" / "atlases" / "prototype" / "atlas_meta.json"
PORT_PATH = ROOT / "art" / "atlases" / "prototype" / "portraits.json"
ATLAS_DIR = ROOT / "art" / "atlases" / "prototype"

PRIORITY = {"idle": 0, "locomotion": 0, "interaction": 10, "emote": 15, "combat": 20, "cast": 20, "reaction": 30,
            "cinematic": 40, "incapacitated": 50, "death": 60}
DEFAULT_FPS = {"hero": 7, "npc": 4, "cast": 4}
FALLBACKS = ("idle", "hold", "none", "error")
SHEET_KINDS = ("hero", "npc", "cast")
ROLES = ("playable", "npc", "scene", "combined")
# Animations the engine itself plays for a controlled hero (drawHeroUnscaled): implemented-content requirements.
ENGINE_HERO = ["idle", "walk", "run", "jump", "land", "talk", "hurt"]
ENGINE_NPC = ["idle"]
NAME_RUN = re.compile(r"^([a-z].*?[a-z_])(\d+)$")
# Pose names the engine draws without an animation of that name (drawHeroUnscaled): reported as runtime fallbacks.
ENGINE_POSES = {"collapsed": "engine placeholder: land0 laid on the floor until collapse art exists"}


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _dir(sub, suffix):
    d = CONTENT / sub
    if not d.exists():
        return {}
    out = {}
    for f in sorted(d.glob(f"*.{suffix}.json")):
        if f.name.startswith("_"):
            continue
        j = _load(f)
        out[j["id"]] = j
    return out


# ---------------------------------------------------------------- unified animation metadata
def normalize_anim(aid, raw, ctx=None):
    ctx = ctx or {}
    fps = raw.get("fps") or ctx.get("fps") or DEFAULT_FPS[ctx.get("kind") or "hero"]
    base, dur, holds = 1000 / fps, raw.get("durations"), raw.get("hold_frames") or {}
    frames = []
    for i, fr in enumerate(raw.get("frames") or []):
        o = {"f": fr} if isinstance(fr, str) else dict(fr)
        if o.get("ms") is None:
            o["ms"] = dur[i] if dur and i < len(dur) and dur[i] is not None else base
        if str(i) in holds or i in holds:
            o["ms"] += holds.get(str(i), holds.get(i, 0))
        frames.append(o)
    hold = bool(raw["hold_last"]) if raw.get("hold_last") is not None else bool(ctx.get("hold_last"))
    loop = bool(raw["loop"]) if raw.get("loop") is not None else not (hold or raw.get("once"))
    pr = raw.get("priority")
    return {
        "id": aid, "frames": frames, "loop": loop, "hold_last": hold, "speed": raw.get("speed") or 1,
        "mirror": raw.get("mirror") or ("never" if ctx.get("no_mirror") else "auto"),
        "interruptible": bool(raw["interruptible"]) if raw.get("interruptible") is not None else True,
        "priority": pr if isinstance(pr, (int, float)) else PRIORITY.get(pr, 0),
        "on_complete": raw.get("on_complete") or ("hold" if hold else "loop" if loop else "restore"),
        "markers": raw.get("markers") or {}, "anchors": raw.get("anchors") or {}, "attachments": raw.get("attachments"),
        "total_ms": sum(f["ms"] for f in frames), "logical_scale": 1 / (ctx.get("res") or 1),
        "source": raw.get("source") or ctx.get("source") or "authored",
    }


def sheet_anims(meta, actor=None, kind=None):
    out = {}
    A = (meta.get("chars") or {}).get(actor) or {} if actor else meta
    fps, hold, nm, ns = A.get("fps") or {}, A.get("hold_last") or [], A.get("no_mirror"), A.get("no_shadow") or []
    res = meta.get("res") or 1
    k = kind or ("cast" if actor else "hero")

    def mk(aid, frames, derived):
        return normalize_anim(aid, {"frames": frames, "fps": fps.get(aid)}, {
            "kind": k, "hold_last": aid in hold, "res": res, "no_mirror": nm is True or (isinstance(nm, list) and aid in nm),
            "no_shadow": aid in ns, "source": "legacy:names" if derived else "legacy:anims"})
    if not actor and k == "hero":
        groups = defaultdict(list)
        for n in meta.get("names") or []:
            m = NAME_RUN.match(n)
            groups[m.group(1).rstrip("_") if m else n].append(n)
        for aid, fr in groups.items():
            out[aid] = mk(aid, sorted(fr, key=lambda s: int((re.search(r"\d+$", s) or [0])[0] or 0)), True)
    for aid, fr in (A.get("anims") or {}).items():
        out[aid] = mk(aid, fr, False)
    return out


# ---------------------------------------------------------------- library
class Library:
    def __init__(self, META=None, COSTUMES=None, ACTIONS=None, PAIRED=None, ATTACH=None, PORT=None, CHARS=None):
        self.META = META if META is not None else _load(META_PATH)
        self.COSTUMES = COSTUMES if COSTUMES is not None else _dir("costumes", "costume")
        self.ACTIONS = ACTIONS if ACTIONS is not None else _dir("actions", "action")
        self.PAIRED = PAIRED if PAIRED is not None else _dir("paired_actions", "paired")
        self.ATTACH = ATTACH if ATTACH is not None else _dir("attachments", "attachment")
        self.PORT = PORT if PORT is not None else (_load(PORT_PATH) if PORT_PATH.exists() else {})
        self.CHARS = CHARS if CHARS is not None else _dir("characters", "char")
        self.by_char, self.actors, self.sheets, self.diagnostics, self._seen = defaultdict(list), {}, {}, [], set()
        for cid, c in self.COSTUMES.items():
            self.by_char[c["character"]].append(cid)
            for a in (c.get("legacy") or {}).get("actors") or []:
                self.actors[a] = {"character": c["character"], "costume": cid}

    def diag(self, d):
        key = "|".join(str(d.get(k)) for k in ("code", "costume", "anim", "action", "character", "attachment", "paired"))
        if key not in self._seen:
            self._seen.add(key)
            self.diagnostics.append(d)
        return d

    # the runtime sheet of a costume
    def sheet_of(self, cid):
        if cid in self.sheets:
            return self.sheets[cid]
        c = self.COSTUMES.get(cid)
        if not c:
            return None
        s = c.get("sheet") or {}
        kind, meta = s.get("kind") or "hero", self.META.get(s.get("atlas"))
        r = {"costume": cid, "kind": kind, "atlas": s.get("atlas"), "actor": s.get("actor"), "anims": {}, "frames": set(),
             "present": bool(meta), "res": 1, "cell": None, "anchor": None}
        if meta:
            res = meta.get("res") or 1
            r["res"] = res
            r["cell"] = [(meta.get("cw") or meta["cell"]) / res, meta["cell"] / res]
            r["anchor"] = [meta["ax"] / res, meta["ay"] / res]
            r["frames"].update(meta.get("names") or [])
            r["anims"].update(sheet_anims(meta, s.get("actor"), kind))
            for m in s.get("merge") or []:
                mm = self.META.get(m)
                if mm:
                    r["frames"].update(mm.get("names") or [])
                    r["anims"].update(sheet_anims(mm, None, "hero"))
        for aid, a in (c.get("animations") or {}).items():
            base = r["anims"].get(aid)
            raw = {"frames": a} if isinstance(a, list) else {**a, "frames": a.get("frames") or ([f["f"] for f in base["frames"]] if base else [])}
            if base and not isinstance(a, list) and not a.get("fps") and not a.get("durations") and not a.get("frames"):
                raw["durations"] = [f["ms"] for f in base["frames"]]
            # an override of a legacy animation keeps its legacy playback (hold_last, mirror, timing) unless it says otherwise
            r["anims"][aid] = normalize_anim(aid, raw, {"kind": kind, "res": r["res"], "source": "costume",
                                                        "hold_last": bool(base and base["hold_last"]), "no_mirror": bool(base and base["mirror"] == "never")})
        self.sheets[cid] = r
        return r

    def identity_of(self, actor):
        if actor in self.actors:
            return self.actors[actor]["character"]
        return actor if actor in self.CHARS or actor in self.by_char else None

    def default_costume(self, character):
        ids = self.by_char.get(character) or []
        return next((i for i in ids if self.COSTUMES[i].get("default")), ids[0] if ids else None)

    def resolve_costume(self, character, state=None):
        state = state or {}
        own = lambda i: i in self.COSTUMES and self.COSTUMES[i]["character"] == character
        if state.get("costume"):
            if own(state["costume"]):
                return state["costume"]
            self.diag({"code": "unknown_costume", "severity": "error", "character": character, "costume": state["costume"]})
        if state.get("outfit"):
            for k in self.by_char.get(character) or []:
                if (self.COSTUMES[k].get("legacy") or {}).get("outfit") == state["outfit"]:
                    return k
        a = state.get("actor")
        if a and a in self.actors and self.actors[a]["character"] == character:
            return self.actors[a]["costume"]
        return self.default_costume(character)

    def _found(self, sh, aid):
        a = sh and sh["anims"].get(aid)
        if a and a["frames"] and all(f["f"] in sh["frames"] or not sh["present"] for f in a["frames"]):
            return a
        return None

    def resolve_animation(self, cid, aid, strict=False):
        out = {"ok": False, "anim": None, "costume": cid, "via": None, "requested": aid, "diagnostics": []}
        c = self.COSTUMES.get(cid)
        if not c:
            out["diagnostics"].append(self.diag({"code": "unknown_costume", "severity": "error", "costume": cid, "anim": aid}))
            return out
        own = self.sheet_of(cid)
        a = self._found(own, aid)
        if a:
            return {**out, "ok": True, "anim": a, "via": "own"}
        sub = (c.get("substitute") or {}).get(aid)
        if sub and sub != aid:
            a = self._found(own, sub)
            if a:
                return {**out, "ok": True, "anim": a, "via": "substitute", "substitute": sub}
        for inh in c.get("inherits") or []:
            if aid not in (inh.get("animations") or []):
                continue
            p = self.COSTUMES.get(inh.get("from"))
            if not p or p["character"] != c["character"]:
                out["diagnostics"].append(self.diag({"code": "invalid_inheritance", "severity": "error", "costume": cid, "anim": aid, "from": inh.get("from")}))
                continue
            a = self._found(self.sheet_of(inh["from"]), aid)
            if a:
                return {**out, "ok": True, "anim": a, "costume": inh["from"], "via": "inherit", "from": inh["from"]}
        out["diagnostics"].append(self.diag({"code": "missing_animation", "severity": "warn", "costume": cid, "character": c["character"], "anim": aid}))
        if strict:
            return out
        policy = (c.get("fallback") or {}).get("missing_animation") or "idle"
        if policy == "idle" and aid != "idle":
            a = self._found(own, "idle")
            if a:
                return {**out, "ok": True, "anim": a, "via": "fallback", "fallback": "idle"}
        if policy == "hold":
            return {**out, "ok": True, "anim": None, "via": "fallback", "fallback": "hold", "hold": True}
        if policy == "error":
            out["diagnostics"].append(self.diag({"code": "missing_animation_fatal", "severity": "error", "costume": cid, "anim": aid}))
        return out

    def costume_animations(self, cid):
        c, own, out = self.COSTUMES.get(cid), self.sheet_of(cid), {}
        if not c or not own:
            return out
        for aid in own["anims"]:
            out[aid] = {"via": "own", "costume": cid}
        for k, v in (c.get("substitute") or {}).items():
            if k not in out and v in own["anims"]:
                out[k] = {"via": "substitute", "costume": cid, "substitute": v}
        for inh in c.get("inherits") or []:
            p = inh.get("from") in self.COSTUMES and self.sheet_of(inh["from"])
            for aid in inh.get("animations") or []:
                if aid not in out and p and aid in p["anims"] and self.COSTUMES[inh["from"]]["character"] == c["character"]:
                    out[aid] = {"via": "inherit", "costume": inh["from"]}
        return out

    def resolve_action(self, character, cid, action, params=None):
        params = params or {}
        A, c = self.ACTIONS.get(action), self.COSTUMES.get(cid)
        out = {"ok": False, "action": action, "character": character, "costume": cid, "anim": None, "via": None, "diagnostics": []}
        if not A:
            out["diagnostics"].append(self.diag({"code": "unknown_action", "severity": "error", "action": action, "character": character}))
            return out
        if not c:
            out["diagnostics"].append(self.diag({"code": "unknown_costume", "severity": "error", "costume": cid, "action": action}))
            return out
        m = (c.get("actions") or {}).get(action)
        spec = {"anim": m} if isinstance(m, str) else m
        tries = [spec["anim"]] if spec else (A.get("candidates") if A.get("candidates") is not None else [action])
        for aid in tries:
            r = self.resolve_animation(cid, aid, strict=True)
            if r["ok"]:
                kind = params.get("kind") or A.get("kind") or "one_shot"
                return {**out, "ok": True, "anim": r["anim"], "animId": aid, "via": "costume" if spec else "candidate",
                        "source": r["via"], "sourceCostume": r["costume"], "kind": kind}
        out["diagnostics"].append(self.diag({"code": "unresolved_action", "severity": "warn", "action": action, "character": character, "costume": cid, "tried": tries}))
        out["fallback"] = A.get("fallback") or "skip"
        return out

    def paired_plan(self, pid, bindings, anim_id=None):
        P, out = self.PAIRED.get(pid), {"ok": False, "id": pid, "participants": [], "combined": None, "diagnostics": []}
        if not P:
            out["diagnostics"].append(self.diag({"code": "unknown_paired_action", "severity": "error", "paired": pid}))
            return out
        bindings = bindings or {}
        for role in P["participants"]:
            if not bindings.get(role):
                out["diagnostics"].append(self.diag({"code": "unbound_role", "severity": "error", "paired": pid, "role": role}))
                return out
        rep = set((P.get("combined") or {}).get("represents") or P["participants"]) if P.get("mode") == "combined" else set()
        for role, R in P["participants"].items():
            tr = (P.get("tracks") or {}).get(role) or {}
            cid = R.get("costume") or self.default_costume(R["character"])
            anim = None
            if role not in rep:
                r = (self.resolve_action(R["character"], cid, tr["action"]) if tr.get("action")
                     else self.resolve_animation(cid, (tr.get("animations") or {}).get(anim_id) or tr.get("anim") or anim_id or "idle", strict=True))
                if not r["ok"]:
                    out["diagnostics"] += r["diagnostics"]
                    return out
                anim = r["anim"]
            out["participants"].append({"role": role, "actor": bindings[role], "character": R["character"], "costume": cid,
                                        "hidden": role in rep, "anim": anim, "offset": tr.get("offset") or [0, 0]})
        if P.get("mode") == "combined":
            C = P["combined"]
            aid = (C.get("animations") or {}).get(anim_id or "idle") or anim_id or "idle"
            r = self.resolve_animation(C["costume"], aid, strict=True)
            if not r["ok"]:
                out["diagnostics"] += r["diagnostics"]
                return out
            out["combined"] = {"costume": C["costume"], "anim": r["anim"], "animId": aid}
        out["ok"] = True
        return out

    def resolve_portrait(self, character, cid, expression=None, override=None):
        c = self.COSTUMES.get(cid) if cid else None
        P = (c or {}).get("portraits") or {}
        s = ((self.PORT or {}).get("chars") or {}).get(P.get("set") or character)
        if not s:
            return None
        e, fb = override or expression or None, P.get("fallback") or "character_default"

        def pick(k, named):
            v = s.get(k) if k else None
            return {"key": k, "entry": v} if v and (named or not v.get("explicit")) else None
        r = e and P.get("map") and pick(P["map"].get(e), True)
        if r:
            return r
        if P.get("prefix"):
            r = pick(P["prefix"] + (e or "neutral"), True)
            if r:
                return r
        if fb == "none":
            return None
        if fb == "costume_neutral":
            return pick(P["prefix"] + "neutral", False) if P.get("prefix") else pick("neutral", False)
        r = e and pick(e, True)
        return r or pick("neutral", False)


# ---------------------------------------------------------------- validation
def _kit_frames():
    out = {}
    for f in ATLAS_DIR.glob("*.json"):
        if f.name in ("atlas_meta.json", "portraits.json"):
            continue
        try:
            j = _load(f)
        except Exception:
            continue
        fr = j.get("frames") if isinstance(j, dict) else None
        if isinstance(fr, dict):
            out[f.stem] = set(fr)
    return out


def check(lib=None, levels=None):
    """Returns (errors, warnings). Rules: design/rules/character-appearance.md "Validation"."""
    L = lib or Library()
    err, warn = [], []
    known_chars = set(L.CHARS) | set(_dir("npcs", "npc"))
    levels = levels if levels is not None else {p.parent.name for p in (CONTENT / "levels").glob("*/*.level.json")}
    kits = _kit_frames()
    defaults = defaultdict(list)
    actor_owner = {}
    for cid, c in sorted(L.COSTUMES.items()):
        where = f"content/costumes/{cid}.costume.json"
        ch = c.get("character")
        if ch not in known_chars:
            err.append(f"{where}: character '{ch}' is not a character or npc id")
        if c.get("default"):
            defaults[ch].append(cid)
        role = c.get("role")
        if role not in ROLES:
            err.append(f"{where}: role must be one of {', '.join(ROLES)}")
        s = c.get("sheet") or {}
        if s.get("kind") not in SHEET_KINDS:
            err.append(f"{where}: sheet.kind must be one of {', '.join(SHEET_KINDS)}")
        meta = L.META.get(s.get("atlas"))
        if not meta:
            err.append(f"{where}: sheet.atlas '{s.get('atlas')}' is not in atlas_meta.json")
        elif s.get("actor") and s["actor"] not in (meta.get("chars") or {}):
            err.append(f"{where}: sheet.actor '{s['actor']}' is not an actor of {s['atlas']}")
        elif s.get("kind") == "cast" and not s.get("actor"):
            err.append(f"{where}: a cast sheet needs sheet.actor")
        for m in s.get("merge") or []:
            if m not in L.META:
                err.append(f"{where}: sheet.merge '{m}' is not in atlas_meta.json")
        if role == "combined" and len(c.get("represents") or []) < 2:
            err.append(f"{where}: a combined costume lists the characters it represents (represents: [>=2])")
        for a in (c.get("legacy") or {}).get("actors") or []:
            if a in actor_owner:
                err.append(f"{where}: legacy actor '{a}' already bound to {actor_owner[a]}")
            actor_owner[a] = cid
        pol = (c.get("fallback") or {}).get("missing_animation", "idle")
        if pol not in FALLBACKS:
            err.append(f"{where}: fallback.missing_animation must be one of {', '.join(FALLBACKS)}")
        own = L.sheet_of(cid)
        for k, v in (c.get("substitute") or {}).items():
            if v not in own["anims"]:
                err.append(f"{where}: substitute {k} -> '{v}' is not an animation of this costume's own sheet")
        seen_from = set()
        for inh in c.get("inherits") or []:
            src = inh.get("from")
            p = L.COSTUMES.get(src)
            if not p:
                err.append(f"{where}: inherits from unknown costume '{src}'")
                continue
            if p["character"] != ch:
                err.append(f"{where}: inherits from '{src}' of another character ({p['character']})")
            anims = inh.get("animations")
            if not isinstance(anims, list) or not anims or "*" in anims:
                err.append(f"{where}: inherits from '{src}' must list animations explicitly (no '*')")
                continue
            ps = L.sheet_of(src)
            for a in anims:
                if a not in ps["anims"]:
                    err.append(f"{where}: inherits '{a}' from '{src}', which has no such animation")
            if not inh.get("scale_verified") and (ps["kind"] != own["kind"] or (ps["cell"] and own["cell"] and abs(ps["cell"][1] - own["cell"][1]) > 1)):
                err.append(f"{where}: inherits from '{src}' across sheet kind/logical cell ({own['kind']} {own['cell']} vs {ps['kind']} {ps['cell']}); add scale_verified with a reason after a visual check")
            if not inh.get("reason"):
                warn.append(f"{where}: inherits from '{src}' without a reason (why is it visually compatible?)")
            seen_from.add(src)
        # inheritance cycles
        stack, node, guard = [], cid, set()
        for inh in c.get("inherits") or []:
            if any(i.get("from") == cid for i in (L.COSTUMES.get(inh.get("from")) or {}).get("inherits") or []):
                err.append(f"{where}: inheritance cycle with '{inh.get('from')}'")
        for act, spec in (c.get("actions") or {}).items():
            if act not in L.ACTIONS:
                err.append(f"{where}: action '{act}' is not a semantic action (content/actions/)")
                continue
            anim = spec if isinstance(spec, str) else (spec or {}).get("anim")
            if not L.resolve_animation(cid, anim, strict=True)["ok"]:
                err.append(f"{where}: action '{act}' -> '{anim}' does not resolve in this costume")
        P = c.get("portraits") or {}
        if P.get("fallback", "character_default") not in ("character_default", "costume_neutral", "none"):
            err.append(f"{where}: portraits.fallback must be character_default, costume_neutral or none")
        pset = P.get("set")
        if pset and pset not in ((L.PORT or {}).get("chars") or {}):
            warn.append(f"{where}: portrait set '{pset}' has no portraits yet")
        if P.get("prefix") and pset in ((L.PORT or {}).get("chars") or {}) and P["prefix"] + "neutral" not in L.PORT["chars"][pset]:
            err.append(f"{where}: portraits.prefix '{P['prefix']}' has no '{P['prefix']}neutral' portrait")
        for h in c.get("held_objects") or []:
            if h not in L.ATTACH:
                err.append(f"{where}: held object '{h}' is not an attachment (content/attachments/)")
        for lv in (c.get("availability") or {}).get("levels") or []:
            if lv not in levels:
                err.append(f"{where}: availability level '{lv}' does not exist")
        for aid, a in (c.get("animations") or {}).items():
            fr = a if isinstance(a, list) else a.get("frames") or []
            for f in fr:
                n = f if isinstance(f, str) else f.get("f")
                if own["present"] and n not in own["frames"]:
                    err.append(f"{where}: animation '{aid}' frame '{n}' is not in the sheet")
            if isinstance(a, dict) and a.get("switch_to") and a["switch_to"] not in L.COSTUMES:
                err.append(f"{where}: animation '{aid}' switch_to unknown costume '{a['switch_to']}'")
    for ch, ids in defaults.items():
        if len(ids) > 1:
            err.append(f"character '{ch}' has several default costumes: {', '.join(ids)}")
    for ch in L.by_char:
        if not defaults.get(ch) and any(L.COSTUMES[i].get("role") in ("playable", "npc") for i in L.by_char[ch]):
            warn.append(f"character '{ch}' has costumes but no default costume")
    for aid, A in sorted(L.ACTIONS.items()):
        where = f"content/actions/{aid}.action.json"
        if A.get("kind", "one_shot") not in ("one_shot", "loop", "hold"):
            err.append(f"{where}: kind must be one_shot, loop or hold")
        pr = A.get("priority", "interaction")
        if not isinstance(pr, (int, float)) and pr not in PRIORITY:
            err.append(f"{where}: priority '{pr}' unknown ({', '.join(PRIORITY)})")
        if A.get("paired") and A["paired"] not in L.PAIRED:
            err.append(f"{where}: paired '{A['paired']}' is not a paired action")
    for pid, P in sorted(L.PAIRED.items()):
        where = f"content/paired_actions/{pid}.paired.json"
        parts = P.get("participants") or {}
        if len(parts) < 2:
            err.append(f"{where}: needs at least two participants")
        for role, R in parts.items():
            if R.get("character") not in known_chars:
                err.append(f"{where}: participant '{role}' character '{R.get('character')}' unknown")
            if R.get("costume") and (R["costume"] not in L.COSTUMES or L.COSTUMES[R["costume"]]["character"] != R.get("character")):
                err.append(f"{where}: participant '{role}' costume '{R['costume']}' is not a costume of {R.get('character')}")
        mode = P.get("mode")
        if mode not in ("combined", "tracks"):
            err.append(f"{where}: mode must be combined or tracks")
        if mode == "combined":
            C = P.get("combined") or {}
            cc = L.COSTUMES.get(C.get("costume"))
            if not cc or cc.get("role") != "combined":
                err.append(f"{where}: combined.costume '{C.get('costume')}' must be a costume with role 'combined'")
            else:
                chars = {parts[r]["character"] for r in C.get("represents") or parts if r in parts}
                if not chars <= set(cc.get("represents") or []):
                    err.append(f"{where}: combined costume represents {cc.get('represents')}, not {sorted(chars)}")
                for k, a in (C.get("animations") or {}).items():
                    if not L.resolve_animation(C["costume"], a, strict=True)["ok"]:
                        err.append(f"{where}: combined animation {k} -> '{a}' does not resolve in {C['costume']}")
            for r in C.get("represents") or []:
                if r not in parts:
                    err.append(f"{where}: combined.represents role '{r}' is not a participant")
            if C.get("anchor_role") and C["anchor_role"] not in parts:
                err.append(f"{where}: combined.anchor_role '{C['anchor_role']}' is not a participant")
        if mode == "tracks":
            for role, tr in (P.get("tracks") or {}).items():
                if role not in parts:
                    err.append(f"{where}: track '{role}' is not a participant")
                    continue
                R = parts[role]
                cid = R.get("costume") or L.default_costume(R["character"])
                if tr.get("action"):
                    if not L.resolve_action(R["character"], cid, tr["action"])["ok"]:
                        err.append(f"{where}: track '{role}' action '{tr['action']}' does not resolve for {cid}")
                elif not L.resolve_animation(cid, tr.get("anim") or "idle", strict=True)["ok"]:
                    err.append(f"{where}: track '{role}' animation '{tr.get('anim')}' does not resolve for {cid}")
        for role in P.get("restore") or {}:
            if role not in parts:
                err.append(f"{where}: restore role '{role}' is not a participant")
    for aid, A in sorted(L.ATTACH.items()):
        where = f"content/attachments/{aid}.attachment.json"
        sp = A.get("sprite")
        if A.get("mode") != "baked":
            if not sp:
                err.append(f"{where}: an overlay attachment needs sprite {{kit, frame}} (or mode 'baked')")
            elif sp.get("kit") in kits and sp.get("frame") not in kits[sp["kit"]]:
                err.append(f"{where}: sprite frame '{sp.get('frame')}' is not in {sp.get('kit')}")
            elif sp.get("kit") not in kits:
                err.append(f"{where}: sprite kit '{sp.get('kit')}' not found in art/atlases/prototype/")
        if A.get("owner") and A["owner"] not in known_chars:
            err.append(f"{where}: owner '{A['owner']}' unknown")
    return err, warn


# ---------------------------------------------------------------- content usage (implemented content only)
def _walk(o, fn, path=""):
    if isinstance(o, dict):
        fn(o, path)
        for k, v in o.items():
            if not k.startswith("_"):
                _walk(v, fn, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            _walk(v, fn, f"{path}[{i}]")


def content_usage(L):
    """What implemented content asks of characters: NPC anims, hero poses, semantic actions, cinematic frames."""
    use = {"npc": [], "hero": [], "actions": [], "paired": [], "appearance": [], "attach": [], "cinematic_frames": [], "expressions": defaultdict(set)}
    # expressions are keyed (level, character): a costume only answers for the levels it appears in
    for lf in sorted(CONTENT.glob("levels/*/*.level.json")):
        lv = lf.parent.name
        J = _load(lf)
        npc_actor = {}
        for r in J.get("rooms") or []:
            for n in r.get("npcs") or []:
                a = n.get("character")
                npc_actor[n.get("id")] = a
                for k in ("anim", "walk_anim"):
                    if n.get(k):
                        use["npc"].append({"level": lv, "room": r.get("id"), "actor": a, "anim": n[k], "npc": n.get("id")})
                for st in n.get("anim_states") or []:
                    if st.get("anim"):
                        use["npc"].append({"level": lv, "room": r.get("id"), "actor": a, "anim": st["anim"], "npc": n.get("id")})

        def fn(o, path, lv=lv, npc_actor=npc_actor, hero=True):
            for k, v in o.items():
                if not hero and k in ("pose", "move_to", "hero_place", "anim"):
                    continue   # cinematic pose steps name cinematic poses (checked below), not animations
                if k == "pose" and isinstance(v, (str, dict)) and "/npcs" not in path:
                    name = v if isinstance(v, str) else v.get("name")
                    if name:
                        use["hero"].append({"level": lv, "anim": name, "where": path})
                elif k in ("move_to", "hero_place") and isinstance(v, dict) and v.get("pose"):
                    use["hero"].append({"level": lv, "anim": v["pose"], "where": path + "/" + k})
                elif k == "anim" and isinstance(v, dict) and v.get("name") and (not v.get("target") or v.get("target") in ("hero",)):
                    use["hero"].append({"level": lv, "anim": v["name"], "where": path})
                elif k == "npc_anim" and isinstance(v, dict):
                    use["npc"].append({"level": lv, "actor": npc_actor.get(v.get("id")), "anim": v.get("anim"), "npc": v.get("id"), "where": path})
                elif k == "action" and isinstance(v, dict) and v.get("action"):
                    use["actions"].append({"level": lv, **{x: v.get(x) for x in ("actor", "action", "character", "costume")}, "where": path})
                elif k == "paired_action" and isinstance(v, dict):
                    use["paired"].append({"level": lv, "id": v.get("id"), "anim": v.get("anim"), "where": path})
                elif k == "appearance" and isinstance(v, dict) and v.get("costume"):
                    use["appearance"].append({"level": lv, "character": v.get("character"), "costume": v["costume"], "where": path})
                elif k == "attach" and isinstance(v, dict):
                    use["attach"].append({"level": lv, "attachment": v.get("attachment"), "actor": v.get("actor"), "where": path})
        _walk(J, fn)
        for df in sorted(lf.parent.glob("dialogue/*.dialogue.json")) + sorted(lf.parent.glob("**/*.dialogue.json")):
            D = _load(df)
            sp = D.get("speakers") or {}

            def dfn(o, path, sp=sp):
                if isinstance(o.get("expression"), str):
                    who = o.get("speaker")
                    s = sp.get(who) if isinstance(sp.get(who), dict) else {}
                    ch = (s or {}).get("character") or who
                    use["expressions"][(lv, L.identity_of(ch) or ch)].add(o["expression"])
            _walk(D, dfn)
            _walk(D, lambda o, p, lv=lv, npc_actor=npc_actor: fn(o, p))
        for cf in sorted(lf.parent.glob("cinematics/*.cinematic.json")):
            C = _load(cf)
            for pid, P in (C.get("poses") or {}).items():
                use["cinematic_frames"].append({"level": lv, "cinematic": C["id"], "pose": pid, "atlas": P.get("atlas"),
                                                "frames": P.get("frames") or [], "art_needed": P.get("art_needed")})
            _walk(C, lambda o, p: fn(o, p, hero=False))
    return use


# ---------------------------------------------------------------- coverage report
def _decoded_bytes(atlas_key, META):
    from build_prototype import image_size   # header-only image size (no imaging library)
    m = META.get(atlas_key) or {}
    src = m.get("src")
    if not src:
        return None
    p = ATLAS_DIR / src
    if not p.exists():
        return None
    w, h = image_size(p)
    return w * h * 4


def coverage(L=None):
    L = L or Library()
    sys.path.insert(0, str(ROOT / "tools"))
    use = content_usage(L)
    rep = {"format": "shadows2d.character_coverage/1", "_notes": "Generated by tools/charfx.py report. 'content' = required by implemented "
           "content (levels, scripts, cinematics, engine hero states); 'speculative' = semantic actions and portraits no content uses yet.",
           "characters": {}, "costumes": {}, "actions": {}, "paired": {}, "attachments": {}, "issues": defaultdict(list), "memory": {}}
    hero_frames_by_level = defaultdict(set)
    for cid, c in sorted(L.COSTUMES.items()):
        sh = L.sheet_of(cid)
        have = L.costume_animations(cid)
        role = c.get("role")
        engine_req = ENGINE_HERO if role == "playable" else ENGINE_NPC if role == "npc" else []
        content_req = sorted({u["anim"] for u in use["npc"] if u.get("actor") in ((c.get("legacy") or {}).get("actors") or []) or u.get("actor") == (c.get("sheet") or {}).get("actor")})
        fallbacks, missing_content = [], []
        for a in sorted(set(engine_req) | set(content_req)):
            r = L.resolve_animation(cid, a)
            if r["via"] in ("fallback",) or (not r["ok"]):
                missing_content.append(a)
                if r["ok"]:
                    fallbacks.append({"anim": a, "fallback": r.get("fallback")})
            elif r["via"] in ("substitute", "inherit"):
                fallbacks.append({"anim": a, "via": r["via"], "to": r.get("substitute") or r.get("from")})
        P = c.get("portraits") or {}
        pset = ((L.PORT or {}).get("chars") or {}).get(P.get("set") or c["character"]) or {}
        lvls = (c.get("availability") or {}).get("levels") or []
        exprs_used = sorted({e for (lv, ch), es in use["expressions"].items() if ch == c["character"] and lv in lvls for e in es})
        port_missing = [e for e in exprs_used if not L.resolve_portrait(c["character"], cid, e)
                        or (L.resolve_portrait(c["character"], cid, e) or {}).get("key") not in (e, (P.get("prefix") or "") + e)]
        actions = {}
        for aid in sorted(L.ACTIONS):
            r = L.resolve_action(c["character"], cid, aid)
            actions[aid] = r.get("animId") if r["ok"] else None
        anchors_missing = []
        for h in c.get("held_objects") or []:
            A = L.ATTACH.get(h) or {}
            if A.get("mode") == "baked":
                continue
            if A.get("anchor") not in (c.get("anchors") or {}) and not any(A.get("anchor") in (a.get("anchors") or {}) for a in sh["anims"].values()):
                anchors_missing.append({"attachment": h, "anchor": A.get("anchor")})
        status = str((c.get("art") or {}).get("status") or "")
        pending = []
        if (c.get("art") or {}).get("visual_debt"):
            pending.append(c["art"]["visual_debt"])
        if any(s in status for s in ("provisional", "candidate", "approved_source")):
            pending.append(f"art status '{status}'")
        rep["costumes"][cid] = {
            "character": c["character"], "name": c.get("name"), "role": role, "default": bool(c.get("default")),
            "sheet": {**{k: v for k, v in (c.get("sheet") or {}).items() if not k.startswith("_")}, "present": sh["present"],
                      "logical_cell": sh["cell"], "res": sh["res"]},
            "animations": {a: v["via"] if v["via"] == "own" else f"{v['via']}:{v.get('substitute') or v['costume']}" for a, v in sorted(have.items())},
            "required": {"engine": engine_req, "content": content_req},
            "missing_required": missing_content, "runtime_fallbacks": fallbacks,
            "portraits": {"set": P.get("set") or c["character"], "prefix": P.get("prefix"), "fallback": P.get("fallback", "character_default"),
                          "available": sorted(k for k in pset if not P.get("prefix") or k.startswith(P["prefix"])) if pset else [],
                          "expressions_used_by_dialogue": exprs_used, "missing_for_used_expressions": port_missing},
            "actions": actions, "missing_anchors": anchors_missing, "pending_art": pending,
            "levels": (c.get("availability") or {}).get("levels") or [],
            "art": {k: v for k, v in (c.get("art") or {}).items() if not k.startswith("_")},
        }
        for a in missing_content:
            rep["issues"]["missing_required_animation"].append({"costume": cid, "anim": a, "kind": "engine" if a in engine_req else "content"})
        for f in fallbacks:
            rep["issues"]["runtime_fallback"].append({"costume": cid, **f})
        for m in anchors_missing:
            rep["issues"]["missing_anchor"].append({"costume": cid, **m})
        for e in port_missing:
            rep["issues"]["missing_portrait"].append({"costume": cid, "expression": e, "kind": "content"})
        if role in ("playable", "npc", "scene") and pset and P.get("fallback") == "none":
            rep["issues"]["missing_portrait"].append({"costume": cid, "expression": "*", "kind": "speculative",
                                                      "note": "costume shows no portrait (fallback none); outfit portraits would be new art"})
        for p in pending:
            rep["issues"]["pending_art"].append({"costume": cid, "note": p})
        if not sh["present"]:
            rep["issues"]["invalid_atlas_reference"].append({"costume": cid, "atlas": (c.get("sheet") or {}).get("atlas")})
        for lv in (c.get("availability") or {}).get("levels") or []:
            if role in ("playable", "scene", "combined"):
                hero_frames_by_level[lv] |= sh["frames"] | set(have)
    # hero poses used by levels that no costume available there can play (frame names count: legacy single-frame poses)
    for u in use["hero"]:
        if u["anim"] in ENGINE_POSES:
            rep["issues"]["runtime_fallback"].append({"level": u["level"], "anim": u["anim"], "fallback": ENGINE_POSES[u["anim"]], "where": u["where"]})
        elif u["anim"] not in hero_frames_by_level.get(u["level"], set()):
            rep["issues"]["content_animation_unavailable"].append({**u, "kind": "hero_pose",
                                                                   "note": "no costume available in this level has it (may be an uncostumed hero sheet)"})
    # semantic actions
    used_actions = {u["action"] for u in use["actions"]}
    for aid, A in sorted(L.ACTIONS.items()):
        res = {cid: rep["costumes"][cid]["actions"][aid] for cid in rep["costumes"]}
        resolved = sorted(k for k, v in res.items() if v)
        rep["actions"][aid] = {"name": A.get("name"), "kind": A.get("kind"), "priority": A.get("priority"),
                               "resolved_for": resolved, "used_by_content": aid in used_actions,
                               "requirement": "content" if aid in used_actions else "speculative"}
        if not resolved and A.get("paired") in L.PAIRED:
            rep["actions"][aid]["resolved_for"] = [f"paired:{A['paired']}"]
        elif not resolved:
            rep["issues"]["unresolved_semantic_action"].append({"action": aid, "requirement": rep["actions"][aid]["requirement"],
                                                                "note": "no costume has art for it" + ("" if not A.get("paired") else f"; played as paired action {A['paired']}")})
    for u in use["actions"]:
        ch = u.get("character") or L.identity_of(u.get("actor") or "") or u.get("actor")
        cid = u.get("costume") or L.default_costume(ch)
        if not cid or not L.resolve_action(ch, cid, u["action"])["ok"]:
            rep["issues"]["unresolved_semantic_action"].append({**u, "requirement": "content"})
    for pid, P in sorted(L.PAIRED.items()):
        C = P.get("combined") or {}
        rep["paired"][pid] = {"mode": P.get("mode"), "participants": {r: v.get("character") for r, v in (P.get("participants") or {}).items()},
                              "combined_costume": C.get("costume"), "animations": sorted((C.get("animations") or {}).keys()) or sorted((P.get("tracks") or {}).keys()),
                              "used_by_content": any(u.get("id") == pid for u in use["paired"])}
    for aid, A in sorted(L.ATTACH.items()):
        rep["attachments"][aid] = {"anchor": A.get("anchor"), "mode": A.get("mode", "overlay"),
                                   "costumes": sorted(c for c, v in L.COSTUMES.items() if aid in (v.get("held_objects") or [])) or (["*"] if A.get("any_costume") else []),
                                   "used_by_content": any(u.get("attachment") == aid for u in use["attach"])}
    # cinematics referencing frames their atlas lacks, and temporary fallbacks still in use (art_needed)
    for u in use["cinematic_frames"]:
        m = L.META.get(u["atlas"])
        names = set()
        if m:
            names |= set(m.get("names") or [])
            if (m.get("illustrated") or {}).get("names"):
                names |= set(m["illustrated"]["names"])
        else:
            for k, mm in L.META.items():
                if isinstance(mm, dict) and u["atlas"] in (mm.get("chars") or {}):
                    ch = mm["chars"][u["atlas"]]
                    names |= set(mm.get("names") or []) | {f for fr in (ch.get("anims") or {}).values() for f in fr} | set(ch.get("anims") or {})
        bad = [f for f in u["frames"] if f not in names]
        if not names:
            rep["issues"]["invalid_atlas_reference"].append({"cinematic": u["cinematic"], "pose": u["pose"], "atlas": u["atlas"]})
        elif bad:
            rep["issues"]["cinematic_animation_unavailable"].append({**{k: u[k] for k in ("level", "cinematic", "pose", "atlas")}, "frames": bad})
        if u.get("art_needed"):
            rep["issues"]["cinematic_fallback_in_use"].append({**{k: u[k] for k in ("level", "cinematic", "pose")}, "art_needed": u["art_needed"]})
    # deprecated ids: costume "deprecated" maps, and content still using them
    for cid, c in L.COSTUMES.items():
        for old, new in (c.get("deprecated") or {}).items():
            rep["issues"]["deprecated_animation"].append({"costume": cid, "anim": old, "replacement": new,
                                                         "still_used": [u for u in use["npc"] + use["hero"] if u.get("anim") == old]})
    # memory: decoded size of each costume's atlases, and per level (shared atlases counted once)
    atlas_mb = {}
    for cid, c in L.COSTUMES.items():
        s = c.get("sheet") or {}
        for a in [s.get("atlas")] + list(s.get("merge") or []):
            if a and a not in atlas_mb:
                b = _decoded_bytes(a, L.META)
                atlas_mb[a] = round(b / 1048576, 2) if b else None
    per_level = defaultdict(set)
    for cid, c in L.COSTUMES.items():
        s = c.get("sheet") or {}
        for lv in (c.get("availability") or {}).get("levels") or []:
            per_level[lv] |= {a for a in [s.get("atlas")] + list(s.get("merge") or []) if a}
    rep["memory"] = {"_notes": "Decoded RGBA size of the atlases costumes use (full approved resolution; nothing is downsampled). "
                     "Level totals count a shared atlas once. Cast atlases are shared by many actors and released with their level.",
                     "atlas_decoded_mb": atlas_mb,
                     "levels": {lv: {"atlases": sorted(v), "decoded_mb": round(sum(atlas_mb.get(a) or 0 for a in v), 2)} for lv, v in sorted(per_level.items())}}
    for cid, c in L.COSTUMES.items():
        rep["characters"].setdefault(c["character"], {"costumes": [], "default": None})
        rep["characters"][c["character"]]["costumes"].append(cid)
        if c.get("default"):
            rep["characters"][c["character"]]["default"] = cid
    rep["issues"] = {k: v for k, v in sorted(rep["issues"].items())}
    rep["summary"] = {k: len(v) for k, v in rep["issues"].items()}
    rep["summary"]["costumes"] = len(L.COSTUMES)
    rep["summary"]["semantic_actions"] = len(L.ACTIONS)
    rep["summary"]["paired_actions"] = len(L.PAIRED)
    rep["summary"]["attachments"] = len(L.ATTACH)
    return rep


def art_needed(rep):
    """What artwork to generate, without downloading any sprite sheet (for ChatGPT / the AI context)."""
    out = []
    for i in rep["issues"].get("missing_required_animation", []):
        c = rep["costumes"][i["costume"]]
        out.append({"kind": "animation", "character": c["character"], "costume": i["costume"], "animation": i["anim"],
                    "requirement": i["kind"], "sheet": c["sheet"].get("atlas"), "logical_cell": c["sheet"].get("logical_cell"),
                    "reference": c["art"].get("source") or c["art"].get("request")})
    for i in rep["issues"].get("cinematic_fallback_in_use", []):
        out.append({"kind": "cinematic_pose", "cinematic": i["cinematic"], "pose": i["pose"], "requirement": "content", "art_needed": i["art_needed"]})
    for i in rep["issues"].get("missing_portrait", []):
        c = rep["costumes"][i["costume"]]
        out.append({"kind": "portrait", "character": c["character"], "costume": i["costume"], "expression": i["expression"], "requirement": i["kind"]})
    for i in rep["issues"].get("missing_anchor", []):
        out.append({"kind": "anchor_data", "costume": i["costume"], "attachment": i["attachment"], "anchor": i["anchor"], "requirement": "speculative",
                    "note": "measure hand/back anchors on the approved frames (data, not new art)"})
    for i in rep["issues"].get("unresolved_semantic_action", []):
        if i.get("requirement") == "content":
            out.append({"kind": "action_animation", **i})
    return out


def markdown(rep):
    s = rep["summary"]
    L = ["# Character & costume coverage", "", "Generated by `python tools/charfx.py report` (do not edit). Rules: `design/rules/character-appearance.md`.",
         "'content' = needed by implemented content or by the engine's hero states; 'speculative' = nothing uses it yet.", "",
         "## Summary", "", "| what | n |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in s.items()]
    L += ["", "## Costumes", "", "| costume | character | role | sheet | animations | missing (content) | fallbacks | portraits |", "|---|---|---|---|---|---|---|---|"]
    for cid, c in rep["costumes"].items():
        sh = c["sheet"]
        L.append(f"| `{cid}`{' (default)' if c['default'] else ''} | {c['character']} | {c['role']} | {sh.get('atlas')}{'.' + sh['actor'] if sh.get('actor') else ''} "
                 f"| {len(c['animations'])} | {', '.join(c['missing_required']) or '—'} | {', '.join(f.get('anim') + '→' + str(f.get('to') or f.get('fallback')) for f in c['runtime_fallbacks']) or '—'} "
                 f"| {c['portraits']['set']}{' ' + c['portraits']['prefix'] + '*' if c['portraits']['prefix'] else ''} ({c['portraits']['fallback']}) |")
    L += ["", "## Semantic actions", "", "| action | requirement | resolves for |", "|---|---|---|"]
    for aid, a in rep["actions"].items():
        L.append(f"| `{aid}` | {a['requirement']} | {', '.join(a['resolved_for']) or '**none**'} |")
    L += ["", "## Paired actions", "", "| id | mode | participants | costume | animations |", "|---|---|---|---|---|"]
    for pid, p in rep["paired"].items():
        L.append(f"| `{pid}` | {p['mode']} | {', '.join(f'{r}={c}' for r, c in p['participants'].items())} | {p['combined_costume'] or '—'} | {', '.join(p['animations'])} |")
    L += ["", "## Issues", ""]
    for k, v in rep["issues"].items():
        L.append(f"### {k} ({len(v)})")
        for i in v[:60]:
            L.append("- " + ", ".join(f"{a}={json.dumps(b, ensure_ascii=False) if not isinstance(b, str) else b}" for a, b in i.items()))
        if len(v) > 60:
            L.append(f"- … {len(v) - 60} more (see JSON)")
        L.append("")
    L += ["## Art needed (generate from these, not from the sheets)", ""]
    for a in art_needed(rep):
        L.append("- " + ", ".join(f"{k}={v}" for k, v in a.items() if v is not None))
    L += ["", "## Memory (decoded, full resolution)", "", "| level | atlases | MB |", "|---|---|---|"]
    for lv, m in rep["memory"]["levels"].items():
        L.append(f"| {lv} | {', '.join(m['atlases'])} | {m['decoded_mb']} |")
    return "\n".join(L) + "\n"


def write_reports(out_dir=None):
    out = Path(out_dir or ROOT / "build" / "reports")
    out.mkdir(parents=True, exist_ok=True)
    rep = coverage()
    rep["art_needed"] = art_needed(rep)
    (out / "character_coverage.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=sorted) + "\n", encoding="utf-8")
    (out / "character_coverage.md").write_text(markdown(rep), encoding="utf-8")
    return rep, out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "report"
    if cmd == "check":
        e, w = check()
        for x in w:
            print("  warn :", x)
        for x in e:
            print("  ERROR:", x)
        print("OK" if not e else f"{len(e)} error(s)")
        return 1 if e else 0
    if cmd == "resolve":
        L = Library()
        r = L.resolve_animation(argv[2], argv[3])
        print(json.dumps({k: v for k, v in r.items() if k != "anim"} | {"frames": [f["f"] for f in (r["anim"] or {}).get("frames", [])]}, indent=1))
        return 0 if r["ok"] else 1
    out = None
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    rep, d = write_reports(out)
    if "--json" in argv:
        print(json.dumps(rep["summary"], indent=1))
    else:
        print(f"Wrote {d / 'character_coverage.json'} and .md: " + ", ".join(f"{k} {v}" for k, v in rep["summary"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
