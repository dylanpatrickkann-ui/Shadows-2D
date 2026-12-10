#!/usr/bin/env python3
"""Cinematic director and event scripting: compile, validate, report, context packages and patches.

Rules: design/rules/cinematics.md ("Event scripting and timelines"). Vocabulary (one source for the engine, this tool and
the Studio): engine/shared/cine_vocabulary.json. Runtime: engine/prototype/index.code.html (cineRun / cineExt / scriptStep
/ ev*). This module is the only interpreter of the authoring formats: tools/build_prototype.py injects what it compiles,
the Studio Cinematic Director compiles drafts through it, and tools/validate.py reports its findings.

Authoring formats compiled here into the engine's step lists (the engine never sees them):
  * timeline {tracks: [{id, kind, clips: [{id, at, dur, step, if, until, revert}]}], markers {name: s}}
  * templates content/cinematic_templates/*.cine_template.json (shadows2d.cine_template/1) + instance {template, params}
  * staging arrangements content/staging/*.staging.json (shadows2d.staging/1) + cinematic staging [...]
  * staging markers (cinematic markers {name: {x, y, h, face, zoom, frame_y, rel, dx, dy}}) and "to": marker
  * macro steps: enter, leave, camera_marker
Events (content/levels/<level>/events/*.event.json, shadows2d.event/1) are normalised (on -> [[trigger, params]], level).

CLI:
  python tools/cinefx.py check                     # findings (errors, warnings); exit 1 on errors
  python tools/cinefx.py report                    # build/reports/cinematic_coverage.{json,md}
  python tools/cinefx.py compile <cinematic id>    # the runtime JSON the engine receives (+ schedule)
  python tools/cinefx.py context <cinematic id> [--out f.zip]   # AI context package
  python tools/cinefx.py patch check|apply <patch.json>         # shadows2d.cinematic_patch/1
  python tools/cinefx.py handoff <cinematic id> <task id>       # design/handoffs/<task>.handoff.json + context zip
"""
import copy
import hashlib
import io
import json
import math
import os
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOCAB_PATH = ROOT / "engine/shared/cine_vocabulary.json"
LEVELS = ROOT / "content/levels"
TEMPLATES = ROOT / "content/cinematic_templates"
STAGING = ROOT / "content/staging"
EPS = 1e-6
MACROS = {"enter", "leave", "camera_marker"}           # compiled away here
COMPILED_KEYS = {"timeline", "markers", "staging", "template", "params"}   # authoring-only fields
REVERT = {"pose", "action", "light", "ambient", "fog", "prop", "hide", "show", "attach", "appearance", "expression",
          "letterbox", "portraits", "follow"}


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def vocab():
    if not hasattr(vocab, "v"):
        vocab.v = _load(VOCAB_PATH)
    return vocab.v


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()


def finding(sev, code, where, msg, heuristic=False, **kw):
    f = {"severity": sev, "code": code, "where": where, "msg": msg}
    if heuristic:
        f["heuristic"] = True
    f.update(kw)
    return f


def one(step):
    """(key, value) of a one-key step, or (None, None)."""
    if isinstance(step, dict) and len(step) == 1:
        return next(iter(step.items()))
    return None, None


# ------------------------------------------------------------------ repository context
class Ctx:
    """Everything the compiler and validator look up, loaded once."""

    def __init__(self):
        self.levels, self.level_dirs, self.dialogues, self.cinematics, self.events = {}, {}, {}, {}, {}
        self.cine_files, self.event_files = {}, {}
        for lf in sorted(LEVELS.glob("*/*.level.json")):
            if lf.name.startswith("_"):
                continue
            L = _load(lf)
            self.levels[L["id"]] = L
            self.level_dirs[L["id"]] = lf.parent
            for df in sorted((lf.parent / "dialogue").glob("*.dialogue.json")) if (lf.parent / "dialogue").is_dir() else []:
                d = _load(df)
                self.dialogues[d["id"]] = d
            for cf in sorted((lf.parent / "cinematics").glob("*.cinematic.json")) if (lf.parent / "cinematics").is_dir() else []:
                if cf.name.startswith("_"):
                    continue
                c = _load(cf)
                self.cinematics[c["id"]] = c
                self.cine_files[c["id"]] = (cf, L["id"])
            for ef in sorted((lf.parent / "events").glob("*.event.json")) if (lf.parent / "events").is_dir() else []:
                if ef.name.startswith("_"):
                    continue
                e = _load(ef)
                self.events[e["id"]] = e
                self.event_files[e["id"]] = (ef, L["id"])
        for df in sorted((ROOT / "content").rglob("*.dialogue.json")):
            if df.name.startswith("_"):
                continue
            d = _load(df)
            self.dialogues.setdefault(d["id"], d)
        self.templates = {t["id"]: t for t in (_load(f) for f in sorted(TEMPLATES.glob("*.cine_template.json")) if not f.name.startswith("_"))} if TEMPLATES.is_dir() else {}
        self.staging = {t["id"]: t for t in (_load(f) for f in sorted(STAGING.glob("*.staging.json")) if not f.name.startswith("_"))} if STAGING.is_dir() else {}
        self.meta = _load(ROOT / "art/atlases/prototype/atlas_meta.json")
        pp = ROOT / "art/atlases/prototype/portraits.json"
        self.portraits = _load(pp).get("chars", {}) if pp.exists() else {}
        d = lambda sub, suf: {x["id"]: x for x in (_load(f) for f in sorted((ROOT / "content" / sub).glob(f"*.{suf}.json")) if not f.name.startswith("_"))}
        self.costumes, self.actions = d("costumes", "costume"), d("actions", "action")
        self.paired, self.attachments = d("paired_actions", "paired"), d("attachments", "attachment")
        self.items, self.npcs, self.chars = d("items", "item"), d("npcs", "npc"), d("characters", "char")
        perc = ROOT / "content/rules/perception.presentation.json"
        self.cues = set((_load(perc).get("cues") or {}).keys()) if perc.exists() else set()
        fl = _load(ROOT / "content/flags.json")
        self.flags = {f["id"] for f in fl.get("flags", [])} | {f"{g['id']}_{v}" for g in fl.get("groups", []) for v in g["values"]}
        self._set_flags = None

    def frames(self, atlas):
        m = self.meta.get(atlas)
        if m:
            return set(m.get("names", []))
        for v in self.meta.values():
            if atlas in v.get("chars", {}):
                return set(v.get("names", []))
        return None

    def room(self, level_id, room_id):
        return next((r for r in (self.levels.get(level_id) or {}).get("rooms", []) if r.get("id") == room_id), None)

    def set_flags(self):
        """Flags some content can set (set_flag anywhere, flag groups, engine-set flags written into dialogue rules)."""
        if self._set_flags is None:
            s = set()
            for p in (ROOT / "content").rglob("*.json"):
                try:
                    txt = p.read_text(encoding="utf-8")
                except OSError:
                    continue
                s |= set(re.findall(r'"set_flag"\s*:\s*"([a-z0-9_]+)"', txt))
            cp = ROOT / "engine/prototype/index.code.html"
            code = cp.read_text(encoding="utf-8") if cp.is_file() else ""
            s |= set(re.findall(r"S\.flags(?:\.([a-z0-9_]+)|\['([a-z0-9_]+)'\])\s*=", code) and
                     [a or b for a, b in re.findall(r"S\.flags(?:\.([a-z0-9_]+)|\['([a-z0-9_]+)'\])\s*=", code)])
            self._set_flags = s
        return self._set_flags


# ------------------------------------------------------------------ templates and staging
PH = re.compile(r"\$\{([a-z][a-z0-9_]*)\}")


def substitute(o, params, used, missing):
    if isinstance(o, str):
        m = PH.fullmatch(o)
        if m:
            used.add(m.group(1))
            if m.group(1) in params:
                return copy.deepcopy(params[m.group(1)])
            missing.add(m.group(1))
            return o

        def r(mm):
            used.add(mm.group(1))
            if mm.group(1) not in params:
                missing.add(mm.group(1))
                return mm.group(0)
            return str(params[mm.group(1)])
        return PH.sub(r, o)
    if isinstance(o, list):
        return [substitute(x, params, used, missing) for x in o]
    if isinstance(o, dict):
        return {substitute(k, params, used, missing): substitute(v, params, used, missing) for k, v in o.items()}
    return o


def expand_template(doc, ctx, where="", out=None):
    """An instance {template, params, ...} -> a plain cinematic. Instance fields override the template body."""
    out = out if out is not None else []
    tid = doc.get("template")
    if not tid:
        return copy.deepcopy(doc)   # callers edit the result: never the cached master
    T = ctx.templates.get(tid)
    if not T:
        out.append(finding("error", "unknown_template", where, f"unknown template {tid!r}"))
        return {k: v for k, v in doc.items() if k not in ("template", "params")}
    decl = T.get("params", {})
    params = {k: v.get("default") for k, v in decl.items() if "default" in v}
    params.update(doc.get("params") or {})
    for k, v in decl.items():
        if v.get("req") and k not in (doc.get("params") or {}):
            out.append(finding("error", "template_param_missing", where, f"template {tid}: parameter {k!r} is required"))
    for k in doc.get("params") or {}:
        if k not in decl:
            out.append(finding("error", "template_param_unknown", where, f"template {tid}: no parameter {k!r}"))
    used, missing = set(), set()
    body = substitute(T.get("body", {}), params, used, missing)
    for m in sorted(missing):
        out.append(finding("error", "template_param_missing", where, f"template {tid}: placeholder ${{{m}}} has no value"))
    res = dict(body)
    for k, v in doc.items():
        if k in ("template", "params"):
            continue
        if k in ("actors", "poses", "markers", "speaker_shots") and isinstance(v, dict) and isinstance(res.get(k), dict):
            res[k] = {**res[k], **v}
        else:
            res[k] = v
    res["_template"] = tid
    return res


def check_template(T, where):
    """Templates take ids and positions as parameters; they never embed narrative outcomes or dialogue text."""
    out = []
    V = vocab()
    decl = set(T.get("params", {}))

    def walk(o, path, fx=False):   # fx: inside an effect list (effects step, script, end): persistent effects commit there
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("lines", "text"):
                    out.append(finding("error", "template_embeds_dialogue", where, f"{path}/{k}: templates reference dialogue by id; they never contain text"))
                if fx and (V["effects"].get(k) or {}).get("persistent") and not (isinstance(v, str) and PH.fullmatch(v)):
                    out.append(finding("error", "template_embeds_persistent_effect", where,
                                       f"{path}/{k}: a template may not embed a persistent effect ({k}); pass it as a parameter or put it in the instance's end"))
                walk(v, f"{path}/{k}", fx or k in ("effects", "script", "then") and isinstance(v, list) and k != "then")
        elif isinstance(o, list):
            for i, x in enumerate(o):
                walk(x, f"{path}/{i}", fx)
        elif isinstance(o, str):
            for m in PH.findall(o):
                if m not in decl:
                    out.append(finding("error", "template_param_undeclared", where, f"{path}: placeholder ${{{m}}} is not a declared parameter"))
    walk(T.get("body", {}), "body")
    for k in ("end", "skip_end"):
        if (T.get("body") or {}).get(k):
            out.append(finding("error", "template_embeds_outcome", where, f"body/{k}: completion effects belong to the instance"))
    return out


def resolve_markers(doc, ctx, where, out):
    """markers {name: {x, y, h, face, zoom, frame_y}|{rel, dx, dy, ...}} + staging arrangements -> absolute markers."""
    M = copy.deepcopy(doc.get("markers") or {})
    places = []
    for i, st in enumerate(doc.get("staging") or []):
        A = ctx.staging.get(st.get("arrangement"))
        if not A:
            out.append(finding("error", "unknown_staging", where, f"staging[{i}]: unknown arrangement {st.get('arrangement')!r}"))
            continue
        at = st.get("at")
        if isinstance(at, str):
            at = M.get(at)
            if at is None:
                out.append(finding("error", "unknown_marker", where, f"staging[{i}]: unknown marker {st.get('at')!r}"))
                continue
        at = at or {"x": 0, "y": 0}
        flip = -1 if st.get("flip") else 1
        prefix = st.get("prefix", A["id"])
        for role, R in A.get("roles", {}).items():
            face = R.get("face")
            if face and flip < 0:
                face = {"left": "right", "right": "left"}[face]
            M[f"{prefix}.{role}"] = {"x": at["x"] + flip * R.get("dx", 0), "y": at["y"] + R.get("dy", 0), "h": R.get("h", 0), **({"face": face} if face else {})}
        if A.get("camera"):
            c = A["camera"]
            M[f"{prefix}.camera"] = {"x": at["x"] + flip * c.get("dx", 0), "y": at["y"] + c.get("dy", 0), "h": c.get("h", 30),
                                     **{k: c[k] for k in ("zoom", "frame_y") if k in c}}
        for role, actor in (st.get("roles") or {}).items():
            if role not in A.get("roles", {}):
                out.append(finding("error", "staging_role_unknown", where, f"staging[{i}]: {A['id']} has no role {role!r}"))
                continue
            if actor not in (doc.get("actors") or {}):
                out.append(finding("error", "unknown_actor", where, f"staging[{i}]: role {role} -> unknown actor {actor!r}"))
            if st.get("place", True):
                m = M[f"{prefix}.{role}"]
                places.append({"place": {"actor": actor, "x": m["x"], "y": m["y"], **({"h": m["h"]} if m.get("h") else {}), **({"face": m["face"]} if m.get("face") else {})}})
    # relative markers (relative positioning), resolved in dependency order
    done, busy = {}, set()

    def res(name):
        if name in done:
            return done[name]
        m = M.get(name)
        if m is None:
            return None
        if "rel" not in m:
            done[name] = m
            return m
        if name in busy:
            out.append(finding("error", "marker_cycle", where, f"marker {name!r}: relative markers form a cycle"))
            return None
        busy.add(name)
        base = res(m["rel"])
        busy.discard(name)
        if base is None:
            out.append(finding("error", "unknown_marker", where, f"marker {name!r}: rel -> unknown marker {m['rel']!r}"))
            return None
        r = {**{k: v for k, v in base.items() if k not in ("x", "y")}, **{k: v for k, v in m.items() if k not in ("rel", "dx", "dy")},
             "x": base["x"] + m.get("dx", 0), "y": base["y"] + m.get("dy", 0)}
        done[name] = r
        return r
    for n in list(M):
        res(n)
    return done, places


# ------------------------------------------------------------------ macro steps and markers
def resolve_steps(steps, markers, where, out):
    """'to' markers, camera_marker, enter, leave -> engine steps. Recurses through flow steps."""
    res = []
    for st in steps or []:
        k, v = one(st)
        if k is None:
            out.append(finding("error", "bad_step", where, f"step {st!r} is not a one-key object"))
            continue
        if k in ("sequence",):
            res.append({k: resolve_steps(v, markers, where, out)})
            continue
        if k == "parallel":
            res.append({k: [resolve_steps(l, markers, where, out) for l in (v or [])]})
            continue
        if k == "branch" and isinstance(v, dict):
            res.append({k: {**v, **{b: resolve_steps(v.get(b), markers, where, out) for b in ("then", "else") if b in v}}})
            continue
        if isinstance(v, dict) and "to" in v and k in ("walk", "move", "place", "enter", "leave"):
            m = markers.get(v["to"])
            if m is None:
                out.append(finding("error", "unknown_marker", where, f"{k}: unknown marker {v['to']!r}"))
                v = {x: y for x, y in v.items() if x != "to"}
            else:
                v = {**{x: y for x, y in v.items() if x != "to"}, "x": m["x"], "y": m["y"]}
                if "h" in m and "h" not in v and k != "walk":
                    v["h"] = m["h"]
                if "face" in m and "face" not in v:
                    v["face"] = m["face"]
        if k == "camera_marker":
            m = markers.get(v.get("marker"))
            if m is None:
                out.append(finding("error", "invalid_camera_target", where, f"camera_marker: unknown marker {v.get('marker')!r}"))
                continue
            res.append({"shot": {"x": m["x"], "y": m["y"], "h": m.get("h", 30), **{x: m[x] for x in ("zoom", "frame_y") if x in m},
                                 **{x: v[x] for x in ("move", "ease", "wait") if x in v}}})
            continue
        if k == "enter":
            fr = v.get("from") or {}
            if isinstance(fr, str):
                fr = markers.get(fr) or {}
            res += [{"show": {"actor": v["actor"]}}, {"place": {"actor": v["actor"], "x": fr.get("x", 0), "y": fr.get("y", 0)}},
                    {"move": {x: y for x, y in v.items() if x != "from"} | {"t": v.get("t", 1)}}]
            continue
        if k == "leave":
            res += [{"move": {**v, "t": v.get("t", 1)}}, {"hide": {"actor": v["actor"]}}]
            continue
        res.append({k: v})
    return res


# ------------------------------------------------------------------ timeline
def step_time(k, v):
    """(blocking seconds or None when variable, nominal seconds) of a step as the engine runs it."""
    if k in ("wait", "hold"):
        return float(v), float(v)
    if k in ("move", "enter", "leave"):
        t = float(v.get("t", 0 if k == "move" else 1) or 0)
        return t, t
    if k in ("shot", "focus", "focus_between", "camera_marker", "restore_camera"):
        mv = float((v or {}).get("move", 0) or 0)
        return (mv if (v or {}).get("wait") else 0.0), mv
    if k == "shake":
        return (float(v.get("t", 0)) if v.get("wait") else 0.0), float(v.get("t", 0))
    if k == "fade":
        d = float(v.get("duration", 0) or 0)
        return (d if v.get("wait") else 0.0), d
    if k in ("walk", "path"):
        return None, 1.0
    if k in ("action", "paired"):
        return (None if v.get("wait") else 0.0), 0.0
    if k in ("wait_until",):
        return None, float(v.get("max", 0))
    if k in ("sequence", "parallel", "branch"):
        return None, 0.0
    return 0.0, 0.0


def revert_of(k, v):
    if k == "pose":
        return {"pose": {"actor": v["actor"], "pose": None}}
    if k == "action":
        return {"stop_action": {"actor": v.get("actor", "hero")}}
    if k == "light":
        return {"light": {"id": v["id"], "on": None}}
    if k == "ambient":
        return {"ambient": None}
    if k == "fog":
        return {"fog": {"alpha": 1}}
    if k == "prop":
        return {"prop": {"id": v["id"], "restore": True}}
    if k == "hide":
        return {"show": {"actor": v["actor"]}}
    if k == "show":
        return {"hide": {"actor": v["actor"]}}
    if k == "attach":
        return {"detach": {"actor": v["actor"], "attachment": v["attachment"]}}
    if k == "appearance":
        return {"appearance": {"actor": v["actor"], "restore": True}}
    if k == "expression":
        return {"expression": {"character": v["character"], "restore": True}}
    if k in ("letterbox", "portraits"):
        return {k: not v}
    if k == "follow":
        return {"restore_camera": {}}
    return None


def compile_timeline(tl, where="", out=None, preview=False):
    """timeline -> (steps, schedule). Dialogue clips are sync points: the clock stops at their start until the player
    has advanced through them, then resumes at start + nominal duration. Every other clip belongs to the segment it starts
    in; tracks become parallel lanes; gaps become waits; reverts ('until' a dialogue clip / revert with dur) are lanes of
    their own. Clips with 'if' become branches."""
    out = out if out is not None else []
    clips, track_of, order = {}, {}, {}
    for tr in tl.get("tracks") or []:
        for c in tr.get("clips") or []:
            cid = c.get("id")
            if not cid:
                out.append(finding("error", "clip_without_id", where, f"track {tr.get('id')}: every clip needs an id"))
                continue
            if cid in clips:
                out.append(finding("error", "duplicate_clip", where, f"clip id {cid!r} used twice"))
            clips[cid], track_of[cid] = c, tr
            order[cid] = len(order)
    tmarks = tl.get("markers") or {}
    start, busy = {}, set()

    def dur(c):
        k, v = one(c.get("step"))
        if "dur" in c:
            return float(c["dur"])
        return step_time(k, v)[1] if k else 0.0

    def st(cid):
        if cid in start:
            return start[cid]
        if cid in busy:
            out.append(finding("error", "clip_dependency_cycle", where, f"clip {cid}: 'after' dependencies form a cycle"))
            return 0.0
        busy.add(cid)
        c, at = clips[cid], clips[cid].get("at", 0)
        if isinstance(at, (int, float)):
            s = float(at)
        elif isinstance(at, dict) and "after" in at:
            ref = at["after"]
            if ref not in clips:
                out.append(finding("error", "unknown_clip", where, f"clip {cid}: after -> unknown clip {ref!r}"))
                s = 0.0
            else:
                s = st(ref) + dur(clips[ref]) + float(at.get("offset", 0))
        elif isinstance(at, dict) and "marker" in at:
            if at["marker"] not in tmarks:
                out.append(finding("error", "unknown_marker", where, f"clip {cid}: unknown timeline marker {at['marker']!r}"))
            s = float(tmarks.get(at["marker"], 0)) + float(at.get("offset", 0))
        else:
            out.append(finding("error", "bad_clip_time", where, f"clip {cid}: at must be seconds, {{after}} or {{marker}}"))
            s = 0.0
        busy.discard(cid)
        start[cid] = max(0.0, s)
        return start[cid]
    for cid in clips:
        st(cid)

    syncs = sorted((cid for cid, c in clips.items() if one(c.get("step"))[0] in ("dialogue", "sync")), key=lambda x: (start[x], x))
    for cid in syncs:
        if one(clips[cid]["step"])[0] == "dialogue" and track_of[cid].get("kind") != "dialogue":
            out.append(finding("error", "dialogue_outside_dialogue_track", where, f"clip {cid}: dialogue clips belong on a dialogue track"))
    # sync points: dialogue clips (wait for the player) and sync barriers (every lane finishes, then the timeline goes on)
    windows = [(start[c], start[c] + (dur(clips[c]) if one(clips[c]["step"])[0] == "dialogue" else 0.0), c) for c in syncs]
    barrier = {c for c in syncs if one(clips[c]["step"])[0] == "sync"}
    for (a0, a1, ca), (b0, b1, cb) in zip(windows, windows[1:]):
        if b0 < a1 - EPS:
            out.append(finding("error", "sync_overlap", where, f"dialogue clips {ca} and {cb} overlap"))

    def segment(t):
        """index of the segment a start time belongs to (segment i ends at sync i)."""
        for i, (s0, s1, c) in enumerate(windows):
            if (t < s0 - EPS) if c in barrier else (t <= s0 + EPS):
                return i
            if t < s1 - EPS:
                return ("inside", c)
        return len(windows)

    seg_start = [0.0] + [w[1] for w in windows]
    nominal = {}
    # entries: (segment, lane, start, step, cid, block)
    entries = []
    schedule = {}
    for cid, c in clips.items():
        if cid in syncs:
            schedule[cid] = {"start": round(start[cid], 4), "end": round(windows[syncs.index(cid)][1], 4), "sync": "barrier" if cid in barrier else "dialogue", "track": track_of[cid].get("id")}
            continue
        k, v = one(c.get("step"))
        if k is None:
            out.append(finding("error", "bad_step", where, f"clip {cid}: step must be a one-key object"))
            continue
        sg = segment(start[cid])
        if isinstance(sg, tuple):
            out.append(finding("error", "clip_in_sync_window", where,
                               f"clip {cid} starts inside dialogue clip {sg[1]} (it waits for the player); move it before or after"))
            continue
        blk, nom = step_time(k, v)
        d = float(c.get("dur", nom))
        lane = track_of[cid].get("id")
        step = {k: v}
        if c.get("if") is not None:
            step = {"branch": {"if": c["if"], "then": [step]}}
        entries.append((sg, lane, start[cid], step, cid, blk))
        nominal[cid] = d
        end = start[cid] + (blk if blk is not None else d)
        schedule[cid] = {"start": round(start[cid], 4), "end": round(max(end, start[cid] + d), 4), "segment": sg,
                         "track": lane, "variable": blk is None}
        if sg < len(windows) and end > windows[sg][0] + EPS and blk:
            out.append(finding("warning", "crosses_sync", where, f"clip {cid} runs past dialogue clip {windows[sg][2]}: the dialogue starts when it finishes", heuristic=True))
        # reverts: 'until' a dialogue clip (resume time), 'until': 'end', or revert: true with dur
        until, rv = c.get("until"), None
        if until is not None or c.get("revert"):
            rv = revert_of(k, v)
            if rv is None:
                out.append(finding("error", "cannot_revert", where, f"clip {cid}: {k} has no automatic revert"))
        if rv is not None:
            if until == "end":
                continue   # released by the cinematic's own restore at the end
            if until is not None:
                if until not in syncs:
                    out.append(finding("error", "unknown_clip", where, f"clip {cid}: until -> {until!r} is not a dialogue clip"))
                    continue
                w = windows[syncs.index(until)]
                rt = w[1]
                if rt < start[cid] - EPS:
                    out.append(finding("error", "until_before_start", where, f"clip {cid}: until {until} ends before the clip starts"))
                    continue
            else:
                rt = start[cid] + d
            rsg = segment(rt)
            if isinstance(rsg, tuple):
                rsg = syncs.index(rsg[1]) + 1
                rt = windows[rsg - 1][1]
            entries.append((rsg, lane + "#revert", rt, rv, cid + ":revert", 0.0))
            schedule[cid]["revert_at"] = round(rt, 4)
    if preview:   # Studio: '@seg<i>' markers at each segment start map the runtime clock to timeline time (playhead, scrub)
        for i, t0 in enumerate(seg_start):
            entries.append((i, "#markers", t0, {"marker": f"@seg{i}"}, f"marker:@seg{i}", 0.0))
    schedule["@segments"] = [{"marker": f"@seg{i}", "t": round(t0, 4), "after": windows[i - 1][2] if i else None,
                              "sync": ("barrier" if windows[i - 1][2] in barrier else "dialogue") if i else None} for i, t0 in enumerate(seg_start)]
    for name, mt in tmarks.items():
        sg = segment(float(mt))
        if isinstance(sg, tuple):
            out.append(finding("error", "marker_in_sync_window", where, f"timeline marker {name} is inside dialogue clip {sg[1]}"))
            continue
        entries.append((sg, "#markers", float(mt), {"marker": name}, "marker:" + name, 0.0))

    steps = []
    for i in range(len(windows) + 1):
        lanes = defaultdict(list)
        for e in sorted((e for e in entries if e[0] == i), key=lambda e: (e[1], e[2], order.get(e[4].split(":")[0], -1) if not e[4].startswith("marker:") else -1, e[4])):
            lanes[e[1]].append(e)
        built = []
        for lane, es in sorted(lanes.items()):
            cur, seq, prev = seg_start[i], [], None
            for (_, _, s, step, cid, blk) in es:
                gap = s - cur
                if gap < -EPS:
                    if prev is not None and blk is not None:
                        out.append(finding("error", "clip_overlap", where, f"track {lane}: clip {cid} starts before {prev} finishes"))
                    gap = 0.0
                if gap > EPS:
                    seq.append({"wait": round(gap, 4)})
                seq.append(step)
                # variable steps (walk, path, waited actions) block their lane for as long as they take: later clips on the
                # lane keep their offset from the step's nominal end
                cur = s + (blk if blk is not None else nominal.get(cid, 0.0))
                prev = cid
            built.append(seq)
        if len(built) == 1:
            steps += built[0]
        elif built:
            steps.append({"parallel": built})
        if i < len(windows) and windows[i][2] in barrier:
            continue   # a barrier emits nothing: the next segment starts when every lane of this one is done
        if i < len(windows):
            c = clips[windows[i][2]]
            ds = {"dialogue": one(c["step"])[1]}
            steps.append({"branch": {"if": c["if"], "then": [ds]}} if c.get("if") is not None else ds)
    return steps, schedule


# ------------------------------------------------------------------ compile a cinematic for the engine
def compile_cinematic(doc, ctx, where="", out=None, preview=False):
    """Authoring cinematic -> engine cinematic. Legacy cinematics come back unchanged (same dict)."""
    out = out if out is not None else []
    authoring = any(k in doc for k in COMPILED_KEYS) or _has_macros(doc)
    if not authoring:
        return doc, {}
    J = expand_template(doc, ctx, where, out)
    markers, places = resolve_markers(J, ctx, where, out)
    schedule = {}
    if J.get("timeline"):
        if J.get("intro"):
            out.append(finding("error", "timeline_and_intro", where, "a cinematic has either a timeline or intro steps, not both"))
        steps, schedule = compile_timeline(J["timeline"], where, out, preview)
        J["intro"] = steps
        if any(one((c or {}).get("step"))[0] == "dialogue" for tr in J["timeline"].get("tracks", []) for c in tr.get("clips", [])):
            J["auto_dialogue"] = False
    J["intro"] = places + resolve_steps(J.get("intro"), markers, where, out)
    for k in ("outro",):
        if k in J:
            J[k] = resolve_steps(J[k], markers, where, out)
    if "cues" in J:
        J["cues"] = {n: resolve_steps(s, markers, where, out) for n, s in J["cues"].items()}
    if "speaker_shots" in J:
        J["speaker_shots"] = {n: (resolve_steps([s], markers, where, out) or [s])[0] for n, s in J["speaker_shots"].items()}
    for k in COMPILED_KEYS:
        J.pop(k, None)
    J["_compiled"] = True
    segs = schedule.pop("@segments", []) if schedule else []
    return J, {"schedule": schedule, "markers": markers, "segments": segs}


def _has_macros(doc):
    found = []

    def w(o):
        if isinstance(o, dict):
            if len(o) == 1:
                k, v = next(iter(o.items()))
                if k in MACROS or (isinstance(v, dict) and "to" in v and k in ("walk", "move", "place")):
                    found.append(k)
            for v in o.values():
                w(v)
        elif isinstance(o, list):
            for x in o:
                w(x)
    w({k: doc.get(k) for k in ("intro", "outro", "cues", "speaker_shots")})
    return bool(found)


def runtime_cinematics(cines, ctx=None):
    """build_prototype.py hook (CINE): compile every authoring cinematic; legacy ones are passed through untouched."""
    if not any(any(k in c for k in COMPILED_KEYS) or _has_macros(c) for c in cines.values()):
        return cines
    ctx = ctx or Ctx()
    res = {}
    for cid, c in cines.items():
        J, _ = compile_cinematic(c, ctx, cid)
        res[cid] = J
    return res


def normalize_event(e, level_id):
    on = e.get("on") or {}
    trig = []
    for item in (on if isinstance(on, list) else [on]):
        for k, v in (item or {}).items():
            trig.append([k, v or {}])
    r = {k: v for k, v in e.items() if k not in ("format", "title", "on", "owns", "notes") and not k.startswith("_")}
    r["on"] = trig
    r["level"] = level_id
    return r


def runtime_events(events, ctx=None):
    """build_prototype.py hook (EVENTS): normalise triggers and tag the level from the folder."""
    if not events:
        return events
    ctx = ctx or Ctx()
    return {eid: normalize_event(e, ctx.event_files.get(eid, (None, None))[1]) for eid, e in events.items()}


# ------------------------------------------------------------------ validation
def _walk_steps(steps, fn, path):
    for i, st in enumerate(steps or []):
        k, v = one(st)
        p = f"{path}[{i}]"
        fn(k, v, p, st)
        if k == "sequence":
            _walk_steps(v, fn, p + ".sequence")
        elif k == "parallel":
            for j, l in enumerate(v or []):
                _walk_steps(l, fn, f"{p}.parallel[{j}]")
        elif k == "branch" and isinstance(v, dict):
            _walk_steps(v.get("then"), fn, p + ".then")
            _walk_steps(v.get("else"), fn, p + ".else")


def _params_ok(k, v, spec, where, p, out):
    ps = spec.get("params", {})
    if "_" in ps:
        t = ps["_"]["type"]
        if v is None and ps["_"].get("req") and k not in ("ambient", "end_paired"):
            out.append(finding("error", "missing_param", where, f"{p}: {k} needs a value"))
        if t == "number" and not isinstance(v, (int, float)):
            out.append(finding("error", "bad_param", where, f"{p}: {k} must be a number"))
        if t in ("steps",) and not isinstance(v, list):
            out.append(finding("error", "bad_param", where, f"{p}: {k} must be a list of steps"))
        if t == "lanes" and not (isinstance(v, list) and all(isinstance(l, list) for l in v)):
            out.append(finding("error", "bad_param", where, f"{p}: parallel needs a list of lanes (lists of steps)"))
        return
    if not isinstance(v, dict):
        out.append(finding("error", "bad_param", where, f"{p}: {k} takes an object"))
        return
    for name, d in ps.items():
        if d.get("req") and name not in v and not (name in ("x",) and "to" in v):
            out.append(finding("error", "missing_param", where, f"{p}: {k} needs {name!r}"))
    for name in v:
        if name not in ps and name not in ("restore", "note", "label"):
            out.append(finding("error", "unknown_param", where, f"{p}: {k} has no parameter {name!r}"))
    for name, d in ps.items():
        if name in v and d["type"] == "number" and not isinstance(v[name], (int, float)):
            out.append(finding("error", "bad_param", where, f"{p}: {k}.{name} must be a number"))
        if name in v and d["type"] == "dir" and v[name] not in ("left", "right"):
            out.append(finding("error", "bad_param", where, f"{p}: {k}.{name} must be left or right"))


def check_steps(steps, runner, where, path, env, out):
    """Vocabulary, parameters and references of a step list. env: {actors, poses, room, level, dialogue, ctx, markers}."""
    V = vocab()
    ctx = env["ctx"]

    def fn(k, v, p, st):
        if k is None:
            out.append(finding("error", "bad_step", where, f"{p}: a step is a one-key object"))
            return
        spec = V["steps"].get(k)
        if spec is None:
            if runner == "script" and k in V["effects"]:
                check_effect(k, v, where, p, env, out)
                return
            if k == "__ev_done":
                return
            out.append(finding("error", "unsupported_action", where, f"{p}: unknown step {k!r} (vocabulary: engine/shared/cine_vocabulary.json)"))
            return
        if runner == "script" and runner not in spec["runner"] and k in V["effects"]:
            check_effect(k, v, where, p, env, out)   # a script runs any effect as a step
            return
        if runner not in spec["runner"] and k not in MACROS:
            out.append(finding("error", "unsupported_action", where, f"{p}: {k} is not a {runner} step (runs in: {', '.join(spec['runner'])})"))
        if spec.get("support") == "no_backend":
            out.append(finding("warning", "unsupported_action", where, f"{p}: {k} is accepted and logged, but the engine has no audio bus yet (silent)", backend="audio"))
        _params_ok(k, v, spec, where, p, out)
        if not isinstance(v, dict):
            v = {"_": v}
        actors = env.get("actors")
        for name, d in spec.get("params", {}).items():
            val = v.get(name)
            if val is None:
                continue
            if d["type"] == "actor" and actors is not None and val not in actors and val != "hero":
                out.append(finding("error", "missing_actor", where, f"{p}: {k}.{name} -> unknown actor {val!r}"))
            if d["type"] == "marker" and val not in env.get("markers", {}):
                code = "invalid_camera_target" if k == "camera_marker" else "unknown_marker"
                out.append(finding("error", code, where, f"{p}: {k}.{name} -> unknown marker {val!r}"))
        if k in ("focus_between",) and actors is not None:
            for a in v.get("actors") or []:
                if a not in actors and a != "hero":
                    out.append(finding("error", "invalid_camera_target", where, f"{p}: focus_between -> unknown actor {a!r}"))
        if k == "pose" and v.get("pose") is not None and env.get("poses") is not None and v["pose"] not in env["poses"]:
            out.append(finding("error", "missing_animation", where, f"{p}: unknown cinematic pose {v['pose']!r}"))
        if k == "move" and v.get("pose") and env.get("poses") is not None and v["pose"] not in env["poses"]:
            out.append(finding("error", "missing_animation", where, f"{p}: unknown cinematic pose {v['pose']!r}"))
        if k == "action" and not v.get("restore"):
            if v.get("action") not in ctx.actions:
                out.append(finding("error", "missing_animation", where, f"{p}: unknown semantic action {v.get('action')!r} (content/actions)"))
            else:
                ch = env["character_of"](v.get("actor", "hero"))
                if ch and not env["action_ok"](ch, v["action"]):
                    out.append(finding("warning", "missing_animation", where, f"{p}: {ch} has no art that resolves action {v['action']!r} (charfx coverage)"))
        if k == "appearance" and not v.get("restore"):
            c = ctx.costumes.get(v.get("costume")) if v.get("costume") else None
            ch = env["character_of"](v.get("actor"))
            if v.get("costume") and not c:
                out.append(finding("error", "missing_appearance", where, f"{p}: unknown costume {v.get('costume')!r}"))
            elif c and ch and c["character"] != ch:
                out.append(finding("error", "missing_appearance", where, f"{p}: costume {c['id']} belongs to {c['character']}, not {ch}"))
            elif c:
                env.setdefault("appearances", []).append((c["id"], p))
        if k == "expression" and not v.get("restore"):
            ch, ex = v.get("character"), v.get("expression")
            if ex and ch and ex not in ctx.portraits.get(ch, {}):
                out.append(finding("warning", "missing_portrait", where, f"{p}: {ch} has no {ex!r} portrait (falls back to neutral)"))
        if k == "attach":
            A = ctx.attachments.get(v.get("attachment"))
            if not A:
                out.append(finding("error", "invalid_attachment", where, f"{p}: unknown attachment {v.get('attachment')!r}"))
            else:
                ch = env["character_of"](v.get("actor"))
                if ch and not env["anchor_ok"](ch, A):
                    out.append(finding("warning", "invalid_attachment_anchor", where,
                                       f"{p}: no measured {A.get('anchor')!r} anchor on {ch}'s costumes: the object is not drawn (anchors are measured, never guessed)"))
        if k in ("paired",):
            P = ctx.paired.get(v.get("id"))
            if not P:
                out.append(finding("error", "missing_animation", where, f"{p}: unknown paired action {v.get('id')!r}"))
            else:
                roles = set(P.get("participants") or {})
                for role, a in (v.get("actors") or {}).items():
                    if role not in roles:
                        out.append(finding("error", "bad_param", where, f"{p}: paired {P['id']} has no role {role!r}"))
                    if actors is not None and a not in actors and a != "hero":
                        out.append(finding("error", "missing_actor", where, f"{p}: paired role {role} -> unknown actor {a!r}"))
        room = env.get("room")
        if k in ("light",) and room is not None:
            ids = {s.get("id") for s in ((room.get("lighting") or {}) if isinstance(room.get("lighting"), dict) else {}).get("sources", [])}
            if v.get("id") not in ids:
                out.append(finding("error", "unknown_light", where, f"{p}: room {room.get('id')} has no light source {v.get('id')!r}"))
        if k in ("prop", "prop_frame") and room is not None and v.get("id") not in {q.get("id") for q in room.get("props", [])}:
            out.append(finding("error", "unknown_prop", where, f"{p}: room {room.get('id')} has no prop {v.get('id')!r}"))
        if k == "perception" and ctx.cues and v.get("cue") not in ctx.cues:
            out.append(finding("error", "unknown_cue", where, f"{p}: unknown perception cue {v.get('cue')!r}"))
        if k in ("transition", "go"):
            L = ctx.levels.get(env.get("level"))
            r = ctx.room(env.get("level"), v.get("room"))
            if r is None:
                out.append(finding("error", "invalid_room_transition", where, f"{p}: {k} -> room {v.get('room')!r} is not in level {env.get('level')}"))
            elif v.get("spawn") not in (r.get("spawns") or {}):
                out.append(finding("error", "invalid_room_transition", where, f"{p}: {k} -> room {r['id']} has no spawn {v.get('spawn')!r}"))
            del L
        if k == "dialogue":
            tree = v.get("tree") or env.get("dialogue")
            D = ctx.dialogues.get(tree)
            if not D:
                out.append(finding("error", "unresolved_dialogue_reference", where, f"{p}: no dialogue {tree!r} (set the cinematic's dialogue or tree)"))
            else:
                nodes = D.get("nodes", {})
                if v.get("node") is not None and v.get("node") not in nodes:
                    out.append(finding("error", "unresolved_dialogue_reference", where, f"{p}: dialogue {tree} has no node {v.get('node')!r}"))
                if v.get("until") and v["until"] not in nodes:
                    out.append(finding("error", "unresolved_dialogue_reference", where, f"{p}: dialogue {tree} has no node {v.get('until')!r} (until)"))
                elif v.get("until") and v.get("node") and v.get("node") in nodes and v["until"] not in reachable(nodes, v["node"]):
                    out.append(finding("warning", "unbounded_wait", where, f"{p}: node {v['until']!r} is not reachable from {v['node']!r}: the step waits until the conversation ends", heuristic=True))
        if k in ("play",) and v.get("cinematic") not in ctx.cinematics:
            out.append(finding("error", "unknown_cinematic", where, f"{p}: unknown cinematic {v.get('cinematic')!r}"))
        if k == "event" and v.get("_") not in ctx.events:
            out.append(finding("error", "unknown_event", where, f"{p}: unknown event {v.get('_')!r}"))
        if k == "say" and v.get("_") not in ctx.dialogues:
            out.append(finding("error", "unresolved_dialogue_reference", where, f"{p}: unknown dialogue {v.get('_')!r}"))
        if k == "branch":
            check_cond(v.get("if"), where, p + ".if", env, out)
            unreachable_branch(v.get("if"), where, p, env, out)
        if k == "wait_until":
            check_cond(v.get("if"), where, p + ".if", env, out)
        if k == "effects":
            for j, ef in enumerate(v.get("_") or []):
                ek, ev = one(ef)
                check_effect(ek, ev, where, f"{p}.effects[{j}]", env, out)
    _walk_steps(steps, fn, path)


def reachable(nodes, start):
    seen, todo = set(), [start]
    while todo:
        n = todo.pop()
        if n in seen or n not in nodes:
            continue
        seen.add(n)
        N = nodes[n]
        if isinstance(N.get("next"), str):
            todo.append(N["next"])
        for c in N.get("choices") or []:
            if isinstance(c.get("next"), str):
                todo.append(c["next"])
    return seen


def check_cond(c, where, p, env, out):
    V = vocab()
    if c is None:
        return
    if not isinstance(c, dict) or len(c) != 1:
        out.append(finding("error", "bad_condition", where, f"{p}: a condition is a one-key object"))
        return
    k, v = next(iter(c.items()))
    if k not in V["conditions"]:
        out.append(finding("error", "bad_condition", where, f"{p}: unknown condition {k!r}"))
    elif k in ("all", "any"):
        for i, x in enumerate(v or []):
            check_cond(x, where, f"{p}.{k}[{i}]", env, out)
    elif k == "not":
        check_cond(v, where, p + ".not", env, out)
    elif k in ("flag", "not_flag") and v not in env["ctx"].flags:
        out.append(finding("warning", "unknown_flag", where, f"{p}: flag {v!r} is not declared in content/flags.json"))
    elif k in ("money_gte", "money_lt"):
        _check_money(v, where, p + "." + k, out)


def _currencies():
    import json as _j
    try:
        return set(((_j.loads((ROOT / "content/rules/mechanics.rules.json").read_text()).get("currencies") or {}).get("list") or {}))
    except (OSError, ValueError):
        return {"dollars", "crowns"}


def _check_money(v, where, p, out):
    """Phase 7A wallets: {currency: integer} with registered currency ids (or a plain number = the local currency)."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return
    if not isinstance(v, dict) or not v:
        out.append(finding("error", "bad_money", where, f"{p}: give {{currency: amount}} (currencies: {', '.join(sorted(_currencies()))})"))
        return
    for c, n in v.items():
        if c not in _currencies():
            out.append(finding("error", "unknown_currency", where, f"{p}: unknown currency {c!r} (content/rules/mechanics.rules.json currencies)"))
        if not isinstance(n, int) or isinstance(n, bool):
            out.append(finding("error", "bad_money", where, f"{p}: amount for {c!r} must be an integer"))


def unreachable_branch(c, where, p, env, out):
    """Heuristic: a flag nothing sets makes 'flag' branches unreachable."""
    if not isinstance(c, dict) or len(c) != 1:
        return
    k, v = next(iter(c.items()))
    if k in ("flag", "not_flag") and v not in env["ctx"].set_flags():
        side = "then" if k == "flag" else "else"
        out.append(finding("warning", "unreachable_branch", where, f"{p}: no content sets flag {v!r}, so the {side} branch never runs", heuristic=True))


def check_effect(k, v, where, p, env, out):
    V = vocab()
    if k is None:
        out.append(finding("error", "bad_effect", where, f"{p}: an effect is a one-key object"))
        return
    if k not in V["effects"]:
        out.append(finding("error", "unsupported_action", where, f"{p}: unknown effect {k!r}"))
        return
    if V["effects"][k].get("support") == "no_backend":
        out.append(finding("warning", "unsupported_action", where, f"{p}: effect {k} has no engine handler yet"))
    ctx = env["ctx"]
    if k == "cinematic" and isinstance(v, str) and v not in ctx.cinematics:
        out.append(finding("error", "unknown_cinematic", where, f"{p}: unknown cinematic {v!r}"))
    if k in ("event", "cancel_event") and isinstance(v, str) and v not in ctx.events:
        out.append(finding("error", "unknown_event", where, f"{p}: unknown event {v!r}"))
    if k == "script" and isinstance(v, list):
        check_steps(v, "script", where, p + ".script", {**env, "actors": None, "poses": None}, out)
    if k in ("add_money", "take_money"):
        _check_money(v, where, f"{p}.{k}", out)
    if k == "follower" and not (isinstance(v, dict) and any(v.get(c) for c in ("add", "follow", "wait", "dismiss", "goto", "place"))):
        out.append(finding("error", "bad_follower", where, f"{p}: follower needs one of add / follow / wait / dismiss / goto / place (design/rules/followers.md)"))
    if k == "encounter" and not (isinstance(v, dict) and isinstance(v.get("reset") or v.get("clear"), str) and "/" in (v.get("reset") or v.get("clear"))):
        out.append(finding("error", "bad_encounter_effect", where, f"{p}: encounter needs {{reset|clear: \"room/id\"}}"))


def _actor_tools(doc, level_id, room, ctx):
    """character_of(actor key) and art checks for a cinematic's actors."""
    import charfx
    if not hasattr(_actor_tools, "lib"):
        _actor_tools.lib = charfx.Library()
    L = _actor_tools.lib
    L.diagnostics = []
    npcs = {n.get("id"): n for n in (room or {}).get("npcs", [])}
    hero = ((ctx.levels.get(level_id) or {}).get("player") or {}).get("party", [None])[0]

    def character_of(k):
        a = (doc.get("actors") or {}).get(k) if k else None
        if k == "hero" or (a and a.get("ref") == "hero"):
            return hero
        n = npcs.get(a.get("npc")) if a else npcs.get(k)
        if not n:
            return None
        actor = n.get("character") or n.get("sprite") or n.get("id")
        return L.identity_of(actor) or actor

    def action_ok(ch, action):
        for cid in L.by_char.get(ch, []):
            try:
                r = L.resolve_action(ch, cid, action, {})
            except Exception:
                continue
            if r and r.get("ok"):
                return True
        return not L.by_char.get(ch)   # characters without costumes are not judged here (charfx coverage owns that)

    def anchor_ok(ch, A):
        an = A.get("anchor")
        for cid in L.by_char.get(ch, []):
            c = ctx.costumes.get(cid) or {}
            if an in (c.get("anchors") or {}):
                return True
            for a in (c.get("animations") or {}).values():
                if isinstance(a, dict) and an in (a.get("anchors") or {}):
                    return True
        return False
    return character_of, action_ok, anchor_ok


def check_cinematic(cid, ctx, out=None):
    out = out if out is not None else []
    doc = ctx.cinematics[cid]
    f, level_id = ctx.cine_files[cid]
    where = str(f.relative_to(ROOT))
    if doc.get("template"):
        pass
    J, info = compile_cinematic(doc, ctx, where, out)
    room = ctx.room(level_id, J.get("room"))
    if room is None:
        return out   # validate.py reports the unknown room
    character_of, action_ok, anchor_ok = _actor_tools(J, level_id, room, ctx)
    env = {"ctx": ctx, "actors": set((J.get("actors") or {}).keys()), "poses": set((J.get("poses") or {}).keys()), "room": room,
           "level": level_id, "dialogue": J.get("dialogue"), "markers": (info or {}).get("markers") or J.get("markers") or {},
           "character_of": character_of, "action_ok": action_ok, "anchor_ok": anchor_ok}
    if doc.get("markers") or doc.get("staging"):
        env["markers"], _ = resolve_markers(doc if not doc.get("template") else expand_template(doc, ctx, where, []), ctx, where, [])
    lists = [("intro", J.get("intro")), ("outro", J.get("outro"))] + [(f"cues.{k}", v) for k, v in (J.get("cues") or {}).items()] \
        + [(f"speaker_shots.{k}", [v]) for k, v in (J.get("speaker_shots") or {}).items()]
    for label, steps in lists:
        check_steps(steps, "cinematic", where, label, env, out)
    for label in ("end", "skip_end"):
        for j, ef in enumerate(J.get(label) or []):
            ek, ev = one(ef)
            check_effect(ek, ev, where, f"{label}[{j}]", env, out)
    # ownership: actors/camera touched by more than one parallel lane at once
    ownership_checks(J.get("intro"), where, out)
    if doc.get("timeline"):
        timeline_ownership(doc["timeline"], (info or {}).get("schedule") or {}, where, out)
        cams = [t for t in doc["timeline"].get("tracks", []) if t.get("kind") == "camera"]
        if len(cams) > 1:
            out.append(finding("error", "conflicting_camera_tracks", where, f"{len(cams)} camera tracks: one camera track per cinematic"))
        kinds = vocab()["track_kinds"]
        for t in doc["timeline"].get("tracks", []):
            K = kinds.get(t.get("kind"))
            if not K:
                out.append(finding("error", "unknown_track_kind", where, f"track {t.get('id')}: unknown kind {t.get('kind')!r}"))
                continue
            for c in t.get("clips", []):
                k, _ = one(c.get("step"))
                spec = vocab()["steps"].get(k) or {}
                if k and (("steps" in K and k not in K["steps"]) or ("steps" not in K and spec.get("category") not in K["categories"] and spec.get("category") != "flow")):
                    out.append(finding("warning", "track_kind_mismatch", where, f"clip {c.get('id')}: {k} on a {t.get('kind')} track", heuristic=True))
                if c.get("if") is not None:
                    check_cond(c["if"], where, f"clip {c.get('id')}.if", env, out)
                    unreachable_branch(c["if"], where, f"clip {c.get('id')}", env, out)
    # persistent effects outside the outcome, and missing completion behaviour
    pers = []

    def fn(k, v, p, st):
        if k == "effects":
            for ef in v or []:
                ek, _ = one(ef)
                if (vocab()["effects"].get(ek) or {}).get("persistent"):
                    pers.append((p, ek))
    for label, steps in lists:
        _walk_steps(steps, fn, label)
    gated = J.get("once") or any(one(e)[0] in ("set_flag",) for e in (J.get("end") or []))
    if pers and not gated:
        for p, ek in pers:
            out.append(finding("warning", "possible_duplicate_persistent_effect", where,
                               f"{p}: persistent effect {ek} inside the staging of a replayable cinematic (no once, no end flag): it applies again on every replay", heuristic=True))
    if not J.get("end") and not J.get("skip_end") and not J.get("attach") and not J.get("once"):
        out.append(finding("warning", "missing_completion_behavior", where, "no end effects and not once: nothing records that it played (replays on every start)", heuristic=True))
    # assets: cinematic pose atlases (preloaded with the cinematic's room); appearance changes need prefetch
    prefetched = set()

    def pf(k, v, p, st):
        if k == "effects":
            for ef in v or []:
                ek, ev = one(ef)
                if ek == "prefetch_appearance":
                    prefetched.update([ev] if isinstance(ev, str) else (ev or []))
    for label, steps in lists:
        _walk_steps(steps, pf, label)
    for c, p in env.get("appearances", []):
        if c not in prefetched:
            out.append(finding("warning", "asset_requires_preload", where,
                               f"{p}: costume {c} changes mid-scene; add {{'effects': [{{'prefetch_appearance': '{c}'}}]}} earlier (or before the cinematic) so the art is decoded",
                               heuristic=True, asset=c))
    return out


def ownership_checks(steps, where, out):
    def touched(lane):
        acts, cam = set(), False

        def fn(k, v, p, st):
            nonlocal cam
            spec = vocab()["steps"].get(k) or {}
            if spec.get("category") == "camera":
                cam = True
            if isinstance(v, dict) and spec.get("category") == "actor" and k in ("move", "walk", "place", "path", "pose", "action", "enter", "leave"):
                acts.add(v.get("actor", "hero"))
        _walk_steps(lane, fn, "")
        return acts, cam

    def fn(k, v, p, st):
        if k != "parallel":
            return
        seen, cams = {}, []
        for j, lane in enumerate(v or []):
            a, c = touched(lane)
            for x in a:
                if x in seen and not lane_is_revert(lane):
                    out.append(finding("warning", "conflicting_actor_ownership", where, f"{p}: lanes {seen[x]} and {j} both drive actor {x!r}", heuristic=True))
                seen.setdefault(x, j)
            if c:
                cams.append(j)
        if len(cams) > 1:
            out.append(finding("warning", "conflicting_camera_tracks", where, f"{p}: lanes {cams} all move the camera", heuristic=True))
    _walk_steps(steps, fn, "intro")


def lane_is_revert(lane):
    return all(one(s)[0] in ("wait", "pose", "stop_action", "show", "hide", "light", "prop", "detach", "appearance", "expression", "ambient", "fog") for s in lane)


def timeline_ownership(tl, schedule, where, out):
    """Two tracks driving the same actor at overlapping times."""
    spans = defaultdict(list)
    for t in tl.get("tracks", []):
        for c in t.get("clips", []):
            k, v = one(c.get("step"))
            if k in ("move", "walk", "path", "enter", "leave", "action", "pose", "place") and isinstance(v, dict) and c.get("id") in schedule:
                s = schedule[c["id"]]
                spans[v.get("actor", "hero")].append((s["start"], max(s["end"], s["start"] + 1e-3), t.get("id"), c["id"]))
    for actor, xs in spans.items():
        xs.sort()
        for a, b in zip(xs, xs[1:]):
            if a[2] != b[2] and b[0] < a[1] - EPS:
                out.append(finding("error", "conflicting_actor_ownership", where, f"actor {actor!r}: clip {a[3]} (track {a[2]}) and {b[3]} (track {b[2]}) overlap"))


def check_event(eid, ctx, out=None):
    out = out if out is not None else []
    e = ctx.events[eid]
    f, level_id = ctx.event_files[eid]
    where = str(f.relative_to(ROOT))
    V = vocab()
    if e.get("format") != "shadows2d.event/1":
        out.append(finding("error", "bad_format", where, "format must be shadows2d.event/1"))
    on = e.get("on")
    trig = normalize_event(e, level_id)["on"]
    if not trig:
        out.append(finding("error", "missing_trigger", where, "an event needs an 'on' trigger (use {\"manual\": {}} for effect-only events)"))
    L = ctx.levels.get(level_id) or {}
    rooms = {r["id"]: r for r in L.get("rooms", [])}
    npcs = {n.get("id") for r in L.get("rooms", []) for n in r.get("npcs", [])}
    for k, p in trig:
        spec = V["triggers"].get(k)
        if not spec:
            out.append(finding("error", "unknown_trigger", where, f"on: unknown trigger {k!r}"))
            continue
        for key in p:
            if key not in spec["keys"] and key != "clear":
                out.append(finding("error", "bad_trigger", where, f"on.{k}: unknown key {key!r} (keys: {', '.join(spec['keys']) or 'none'})"))
        if k in ("room_enter", "area", "encounter_clear") and p.get("room") is not None and p["room"] not in rooms:
            out.append(finding("error", "bad_trigger", where, f"on.{k}: room {p['room']!r} is not in {level_id}"))
        if k == "area" and not (isinstance(p.get("area"), dict) and all(x in p["area"] for x in "xywh")):
            out.append(finding("error", "bad_trigger", where, "on.area: needs room and area {x, y, w, h}"))
        if k == "npc" and p.get("npc") not in npcs:
            out.append(finding("error", "bad_trigger", where, f"on.npc: no npc {p.get('npc')!r} in {level_id}"))
        if k == "dialogue_node":
            D = ctx.dialogues.get(p.get("dialogue"))
            if not D or p.get("node") not in D.get("nodes", {}):
                out.append(finding("error", "unresolved_dialogue_reference", where, f"on.dialogue_node: {p.get('dialogue')}#{p.get('node')} does not exist"))
        if k == "flag" and p.get("flag") not in ctx.flags:
            out.append(finding("warning", "unknown_flag", where, f"on.flag: {p.get('flag')!r} is not declared in content/flags.json"))
        if k == "item" and p.get("item") not in ctx.items:
            out.append(finding("warning", "bad_trigger", where, f"on.item: unknown item {p.get('item')!r}"))
        if k == "cinematic_end" and p.get("cinematic") not in ctx.cinematics:
            out.append(finding("error", "unknown_cinematic", where, f"on.cinematic_end: unknown cinematic {p.get('cinematic')!r}"))
        if k == "event_end" and p.get("event") not in ctx.events:
            out.append(finding("error", "unknown_event", where, f"on.event_end: unknown event {p.get('event')!r}"))
    if e.get("consume") and not any(k == "npc" for k, _ in trig):
        out.append(finding("error", "bad_param", where, "consume only applies to npc triggers"))
    if e.get("checkpoint") not in (None, "before", "after"):
        out.append(finding("error", "bad_param", where, "checkpoint is 'before' or 'after'"))
    for x in e.get("interrupt") or []:
        if x not in ("room_change",):
            out.append(finding("error", "bad_param", where, f"interrupt: unknown source {x!r} (room_change)"))
    env = {"ctx": ctx, "actors": None, "poses": None, "room": None, "level": level_id, "dialogue": None, "markers": {},
           "character_of": lambda k: None, "action_ok": lambda c, a: True, "anchor_ok": lambda c, a: True}
    check_cond(e.get("if"), where, "if", env, out)
    check_steps(e.get("steps"), "script", where, "steps", env, out)
    for label in ("on_complete", "on_cancel"):
        for j, ef in enumerate(e.get(label) or []):
            ek, ev = one(ef)
            check_effect(ek, ev, where, f"{label}[{j}]", env, out)
            if label == "on_cancel" and (V["effects"].get(ek) or {}).get("persistent"):
                out.append(finding("warning", "possible_duplicate_persistent_effect", where, f"on_cancel[{j}]: persistent effect on cancel", heuristic=True))
    repeat = e.get("once") is False
    if repeat and not (e.get("repeat") or {}).get("cooldown_s") and not (e.get("repeat") or {}).get("max") and not e.get("if"):
        out.append(finding("warning", "missing_completion_behavior", where, "once: false without repeat.cooldown_s, repeat.max or an 'if': it fires on every trigger", heuristic=True))
    pers = []

    def fn(k, v, p, st):
        if (V["effects"].get(k) or {}).get("persistent"):
            pers.append((p, k))
        if k == "effects":
            for ef in v or []:
                ek, _ = one(ef)
                if (V["effects"].get(ek) or {}).get("persistent"):
                    pers.append((p, ek))
    _walk_steps(e.get("steps"), fn, "steps")
    if pers and repeat:
        for p, k in pers:
            out.append(finding("warning", "possible_duplicate_persistent_effect", where, f"{p}: persistent {k} in the steps of a repeatable event (prefer on_complete with a gate)", heuristic=True))
    elif pers:
        for p, k in pers:
            out.append(finding("warning", "possible_duplicate_persistent_effect", where,
                               f"{p}: persistent {k} inside steps applies even if the event is later cancelled and re-run; on_complete applies exactly once", heuristic=True))
    plays = []
    _walk_steps(e.get("steps"), lambda k, v, p, st: plays.append(v.get("cinematic")) if k == "play" and isinstance(v, dict) else None, "steps")
    for c in plays:
        if c in ctx.cine_files and ctx.cine_files[c][1] != level_id:
            out.append(finding("error", "unknown_cinematic", where, f"play {c}: the cinematic belongs to level {ctx.cine_files[c][1]}"))
    return out


def check_all(ctx=None):
    ctx = ctx or Ctx()
    out = []
    for tid, T in sorted(ctx.templates.items()):
        out += check_template(T, f"content/cinematic_templates/{tid}.cine_template.json")
    for sid, A in sorted(ctx.staging.items()):
        if A.get("format") != "shadows2d.staging/1":
            out.append(finding("error", "bad_format", f"content/staging/{sid}.staging.json", "format must be shadows2d.staging/1"))
    for cid in sorted(ctx.cinematics):
        try:
            check_cinematic(cid, ctx, out)
        except Exception as e:   # a broken file is a finding, never a crash of validation
            out.append(finding("error", "check_failed", cid, f"{type(e).__name__}: {e}"))
    for eid in sorted(ctx.events):
        try:
            check_event(eid, ctx, out)
        except Exception as e:
            out.append(finding("error", "check_failed", eid, f"{type(e).__name__}: {e}"))
    return out


# ------------------------------------------------------------------ coverage report
COVERAGE_CODES = ["missing_actor", "missing_appearance", "missing_animation", "missing_portrait", "unsupported_action",
                  "invalid_attachment", "invalid_attachment_anchor", "invalid_camera_target", "unresolved_dialogue_reference",
                  "invalid_room_transition", "unreachable_branch", "conflicting_actor_ownership", "conflicting_camera_tracks",
                  "unbounded_wait", "missing_completion_behavior", "possible_duplicate_persistent_effect", "asset_requires_preload"]


def cine_assets(J, ctx):
    """Atlases a cinematic draws (poses) and costumes it switches to: what has to be decoded before it plays."""
    at = sorted({P.get("atlas") for P in (J.get("poses") or {}).values() if P.get("atlas")})
    cos = set()

    def fn(k, v, p, st):
        if k == "appearance" and isinstance(v, dict) and v.get("costume"):
            cos.add(v["costume"])
    for steps in [J.get("intro"), J.get("outro"), *(J.get("cues") or {}).values()]:
        _walk_steps(steps, fn, "")
    sheets = sorted({(ctx.costumes.get(c) or {}).get("sheet", {}).get("atlas") for c in cos} - {None})
    return {"pose_atlases": at, "costumes": sorted(cos), "costume_atlases": sheets}


def coverage(ctx=None):
    ctx = ctx or Ctx()
    F = check_all(ctx)
    rep = {"format": "shadows2d.cinematic_coverage/1", "vocabulary": str(VOCAB_PATH.relative_to(ROOT)),
           "counts": {"cinematics": len(ctx.cinematics), "events": len(ctx.events), "templates": len(ctx.templates), "staging": len(ctx.staging),
                      "errors": sum(f["severity"] == "error" for f in F), "warnings": sum(f["severity"] == "warning" for f in F)},
           "by_code": {c: [f for f in F if f["code"] == c] for c in COVERAGE_CODES},
           "findings": F, "cinematics": {}, "events": {}}
    sizes = _atlas_bytes(ctx)
    for cid in sorted(ctx.cinematics):
        J, info = compile_cinematic(ctx.cinematics[cid], ctx, cid, [])
        f, lv = ctx.cine_files[cid]
        a = cine_assets(J, ctx)
        steps = []
        for s in [J.get("intro"), J.get("outro"), *(J.get("cues") or {}).values()]:
            _walk_steps(s, lambda k, v, p, st: steps.append(k), "")
        rep["cinematics"][cid] = {"level": lv, "room": J.get("room"), "file": str(f.relative_to(ROOT)),
                                  "format": "timeline" if ctx.cinematics[cid].get("timeline") else ("template" if ctx.cinematics[cid].get("template") else "steps"),
                                  "dialogue": J.get("dialogue"), "actors": sorted((J.get("actors") or {}).keys()), "steps": dict(sorted(_count(steps).items())),
                                  "assets": a, "decoded_mb": round(sum(sizes.get(x, 0) for x in set(a["pose_atlases"] + a["costume_atlases"])) / 1e6, 1),
                                  "errors": sum(1 for x in F if x["where"].endswith(f.name) and x["severity"] == "error"),
                                  "warnings": sum(1 for x in F if x["where"].endswith(f.name) and x["severity"] == "warning")}
    for eid in sorted(ctx.events):
        f, lv = ctx.event_files[eid]
        rep["events"][eid] = {"level": lv, "file": str(f.relative_to(ROOT)), "on": normalize_event(ctx.events[eid], lv)["on"],
                              "once": ctx.events[eid].get("once", True)}
    return rep


def _count(xs):
    d = defaultdict(int)
    for x in xs:
        d[x] += 1
    return d


def _atlas_bytes(ctx):
    """Decoded RGBA bytes per atlas key at full resolution (no downsampling)."""
    import struct
    out = {}
    for k, m in ctx.meta.items():
        src = m.get("src")   # relative to art/atlases/prototype/ (atlas_meta.json)
        p = (ROOT / "art/atlases/prototype" / src).resolve() if src else ROOT / f"art/atlases/prototype/{k}_atlas.png"
        try:
            b = p.read_bytes()[:32]
            if b[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", b[16:24])
                out[k] = w * h * 4
                for c in m.get("chars", {}):
                    out[c] = w * h * 4
        except OSError:
            pass
    return out


def markdown(rep):
    L = ["# Cinematic coverage", "", f"Generated by `python tools/cinefx.py report`. Vocabulary: `{rep['vocabulary']}`.", "",
         f"{rep['counts']['cinematics']} cinematics, {rep['counts']['events']} events, {rep['counts']['templates']} templates, "
         f"{rep['counts']['staging']} staging arrangements. **{rep['counts']['errors']} errors**, {rep['counts']['warnings']} warnings "
         "(warnings marked *heuristic* are likely problems, not definite ones).", "", "## Findings by kind", ""]
    for c in COVERAGE_CODES:
        xs = rep["by_code"][c]
        L.append(f"### {c} ({len(xs)})")
        L += [f"- {'**error**' if x['severity'] == 'error' else 'warning'}{' *(heuristic)*' if x.get('heuristic') else ''}: `{x['where']}` {x['msg']}" for x in xs[:40]] or ["- none"]
        L.append("")
    other = [x for x in rep["findings"] if x["code"] not in COVERAGE_CODES]
    if other:
        L += ["## Other findings", ""] + [f"- {x['severity']}: `{x['where']}` ({x['code']}) {x['msg']}" for x in other] + [""]
    L += ["## Cinematics", "", "| id | level | room | format | actors | decoded MB | errors | warnings |", "|---|---|---|---|---|---|---|---|"]
    for cid, c in rep["cinematics"].items():
        L.append(f"| {cid} | {c['level']} | {c['room']} | {c['format']} | {', '.join(c['actors'])} | {c['decoded_mb']} | {c['errors']} | {c['warnings']} |")
    L += ["", "## Events", "", "| id | level | triggers | once |", "|---|---|---|---|"]
    for eid, e in rep["events"].items():
        L.append(f"| {eid} | {e['level']} | {', '.join(k for k, _ in e['on'])} | {e['once']} |")
    return "\n".join(L) + "\n"


def write_reports(out_dir=None):
    out_dir = Path(out_dir or ROOT / "build/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    rep = coverage()
    for name, data in (("cinematic_coverage.json", json.dumps(rep, indent=1, ensure_ascii=False) + "\n"), ("cinematic_coverage.md", markdown(rep))):
        tmp = out_dir / (name + ".tmp")
        tmp.write_text(data, encoding="utf-8")
        os.replace(tmp, out_dir / name)
    return rep


# ------------------------------------------------------------------ AI context package
def context_package(cid, ctx=None, annotated=None, findings=None):
    """Compact zip for ChatGPT: the cinematic, its room excerpt, actors and what they can do, dialogue references,
    flags, vocabulary, validation, missing assets, a staging screenshot (if given) and a patch template."""
    ctx = ctx or Ctx()
    if cid not in ctx.cinematics:
        raise KeyError(f"unknown cinematic {cid}")
    f, lv = ctx.cine_files[cid]
    raw = f.read_bytes()
    doc = ctx.cinematics[cid]
    out = []
    J, info = compile_cinematic(doc, ctx, cid, out)
    findings = findings if findings is not None else check_cinematic(cid, ctx, [])
    room = ctx.room(lv, J.get("room")) or {}
    character_of, action_ok, anchor_ok = _actor_tools(J, lv, room, ctx)
    actors = {}
    for k, a in (J.get("actors") or {}).items():
        ch = character_of(k)
        costumes = sorted(c for c, x in ctx.costumes.items() if x.get("character") == ch)
        actors[k] = {"ref": a, "character": ch, "costumes": costumes,
                     "semantic_actions": sorted(x for x in ctx.actions if ch and action_ok(ch, x)),
                     "portraits": sorted(ctx.portraits.get(ch, {}).keys()),
                     "paired_actions": sorted(p for p, P in ctx.paired.items() if any(((q or {}).get("character") == ch) for q in (P.get("participants") or {}).values()))}
    dlg = ctx.dialogues.get(J.get("dialogue")) if J.get("dialogue") else None
    flags_used = set()

    def wf(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("flag", "not_flag", "set_flag", "clear_flag") and isinstance(v, str):
                    flags_used.add(v)
                wf(v)
        elif isinstance(o, list):
            for x in o:
                wf(x)
    wf(doc)
    wf(dlg or {})
    V = vocab()
    used = set()
    for s in [J.get("intro"), J.get("outro"), *(J.get("cues") or {}).values()]:
        _walk_steps(s, lambda k, v, p, st: used.add(k), "")
    room_x = {k: room.get(k) for k in ("id", "name", "size", "floor", "camera", "spawns", "hero_scale", "lighting", "fog") if k in room}
    room_x["npcs"] = [{k: n.get(k) for k in ("id", "name", "character", "x", "y", "face", "sit", "cinematic") if k in n} for n in room.get("npcs", [])]
    room_x["props"] = [{k: n.get(k) for k in ("id", "sprite", "x", "y", "hidden", "anims") if k in n} for n in room.get("props", [])]
    meta = {"format": "shadows2d.cinematic_context/1", "cinematic": cid, "level": lv, "room": J.get("room"),
            "source": str(f.relative_to(ROOT)), "source_revision": sha(raw), "git_head": _git_head(),
            "authoring_format": "timeline" if doc.get("timeline") else ("template" if doc.get("template") else "steps"),
            "schedule": (info or {}).get("schedule") or {}, "markers": (info or {}).get("markers") or {}}
    files = {
        "context.json": meta,
        "cinematic.json": doc,
        "compiled.json": J,
        "room.json": room_x,
        "actors.json": actors,
        "dialogue.json": dlg or {},
        "flags.json": {"used": sorted(flags_used), "declared": sorted(flags_used & ctx.flags), "undeclared": sorted(flags_used - ctx.flags)},
        "vocabulary.json": {"steps": {k: V["steps"][k] for k in sorted(V["steps"]) if "cinematic" in V["steps"][k]["runner"]},
                            "track_kinds": V["track_kinds"], "conditions": V["conditions"],
                            "persistent_effects": sorted(k for k, x in V["effects"].items() if x.get("persistent"))},
        "camera.json": {"room_camera": room.get("camera"), "logical_size": [960, 544], "coords": "JSON x, floor y (design/rules/content-format.md)"},
        "props.json": room_x["props"],
        "validation.json": findings,
        "missing_assets.json": {"art_needed": {k: P["art_needed"] for k, P in (J.get("poses") or {}).items() if P.get("art_needed")},
                                "assets": cine_assets(J, ctx),
                                "findings": [x for x in findings if x["code"] in ("missing_animation", "missing_portrait", "missing_appearance", "invalid_attachment_anchor", "asset_requires_preload")]},
        "patch_template.json": {"format": "shadows2d.cinematic_patch/1", "cinematic": cid, "base_revision": sha(raw),
                                "ops": [{"op": "set_clip", "clip": "<clip id>", "set": {"at": 1.0, "dur": 2.0}}] if doc.get("timeline") else
                                [{"op": "set", "path": "/intro/0", "expect": (doc.get("intro") or [None])[0], "value": (doc.get("intro") or [None])[0]}]},
    }
    readme = f"""# Cinematic context: {cid}

Level `{lv}`, room `{J.get('room')}`. Source `{meta['source']}` at revision `{meta['source_revision'][:12]}`.

You can propose a complete cinematic (replace cinematic.json) or targeted changes as a patch
(`shadows2d.cinematic_patch/1`, see patch_template.json; ops: add_clip, remove_clip, set_clip, set_step, set_params,
move_clip, reorder, add_track, remove_track, set_marker, set). Keep `base_revision`: a patch made against another revision is
rejected unless every op carries `expect` values that still match.

Rules: use only steps in vocabulary.json and actors/actions/portraits in actors.json. Never invent dialogue text: reference
dialogue nodes in dialogue.json. Never add persistent effects (vocabulary.json persistent_effects) to staging; put outcomes in
`end`. Dialogue clips are sync points: the timeline waits for the player there. Coordinates: camera.json.
Open problems: validation.json and missing_assets.json.
"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        z.writestr("README.md", readme)
        if annotated:
            import base64
            ext = "jpg" if annotated.startswith("data:image/jpeg") else "png"
            z.writestr(f"staging.{ext}", base64.b64decode(annotated.split(",", 1)[-1]))
    return buf.getvalue()


def _git_head():
    try:
        import subprocess
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=5).stdout.strip() or None
    except Exception:
        return None


# ------------------------------------------------------------------ patches (shadows2d.cinematic_patch/1)
class PatchConflict(Exception):
    pass


def _clip_index(doc):
    idx = {}
    for ti, t in enumerate((doc.get("timeline") or {}).get("tracks", [])):
        for ci, c in enumerate(t.get("clips", [])):
            idx[c.get("id")] = (ti, ci)
    return idx


def _ptr(doc, path):
    parts = [p.replace("~1", "/").replace("~0", "~") for p in path.strip("/").split("/")] if path.strip("/") else []
    cur = doc
    for p in parts[:-1]:
        cur = cur[int(p)] if isinstance(cur, list) else cur[p]
    return cur, (parts[-1] if parts else None)


def _get(doc, path):
    o, k = _ptr(doc, path)
    if k is None:
        return o
    return o[int(k)] if isinstance(o, list) else o.get(k)


def apply_patch(doc, patch, current_revision):
    """Apply ops to a copy. Raises PatchConflict on a stale base revision (unless every op has a matching expect) or a
    failed expect. Unrelated content is untouched (ops address clips by id and paths explicitly)."""
    if patch.get("format") != "shadows2d.cinematic_patch/1":
        raise ValueError("format must be shadows2d.cinematic_patch/1")
    if patch.get("cinematic") != doc.get("id"):
        raise ValueError(f"patch is for {patch.get('cinematic')!r}, not {doc.get('id')!r}")
    ops = patch.get("ops") or []
    stale = patch.get("base_revision") != current_revision
    if stale and not all("expect" in o for o in ops):
        raise PatchConflict(f"base revision {str(patch.get('base_revision'))[:12]} is not the current revision {current_revision[:12]}; "
                            "export a fresh context or add expect values to every op")
    d = copy.deepcopy(doc)
    changes = []
    for i, o in enumerate(ops):
        op = o.get("op")
        idx = _clip_index(d)
        tracks = (d.get("timeline") or {}).get("tracks", [])

        def clip(cid):
            if cid not in idx:
                raise ValueError(f"op {i}: unknown clip {cid!r}")
            ti, ci = idx[cid]
            return tracks[ti]["clips"][ci]
        if "expect" in o and op != "set":
            cur = clip(o["clip"]) if "clip" in o else None
            exp = o["expect"]
            if cur is None or any(cur.get(k) != v for k, v in exp.items()):
                raise PatchConflict(f"op {i}: clip {o.get('clip')} changed since the patch was made (expect failed)")
        if op == "add_clip":
            t = next((t for t in tracks if t.get("id") == o.get("track")), None)
            if t is None:
                raise ValueError(f"op {i}: unknown track {o.get('track')!r}")
            if o["clip"].get("id") in idx:
                raise ValueError(f"op {i}: clip id {o['clip'].get('id')!r} exists")
            t.setdefault("clips", []).append(o["clip"])
        elif op == "remove_clip":
            ti, ci = idx.get(o["clip"], (None, None))
            if ti is None:
                raise ValueError(f"op {i}: unknown clip {o['clip']!r}")
            del tracks[ti]["clips"][ci]
        elif op == "set_clip":
            c = clip(o["clip"])
            for k, v in (o.get("set") or {}).items():
                if k in ("id", "step"):
                    raise ValueError(f"op {i}: set_clip cannot change {k} (use set_step)")
                if v is None:
                    c.pop(k, None)
                else:
                    c[k] = v
        elif op == "set_step":
            clip(o["clip"])["step"] = o["step"]
        elif op == "set_params":
            c = clip(o["clip"])
            k, v = one(c.get("step"))
            if not isinstance(v, dict):
                raise ValueError(f"op {i}: clip {o['clip']} step has no parameters")
            c["step"] = {k: {**v, **o.get("params", {})}}
            c["step"][k] = {a: b for a, b in c["step"][k].items() if b is not None}
        elif op == "move_clip":
            ti, ci = idx[o["clip"]]
            c = tracks[ti]["clips"].pop(ci)
            t = next((t for t in tracks if t.get("id") == o.get("track")), None)
            if t is None:
                raise ValueError(f"op {i}: unknown track {o.get('track')!r}")
            t.setdefault("clips", []).append(c)
        elif op == "reorder":
            t = next((t for t in tracks if t.get("id") == o.get("track")), None)
            ids = [c.get("id") for c in t.get("clips", [])] if t else []
            if not t or sorted(ids) != sorted(o.get("order", [])):
                raise ValueError(f"op {i}: reorder must list exactly the track's clips")
            by = {c["id"]: c for c in t["clips"]}
            t["clips"] = [by[x] for x in o["order"]]
        elif op == "add_track":
            d.setdefault("timeline", {}).setdefault("tracks", []).append(o["track"])
        elif op == "remove_track":
            d["timeline"]["tracks"] = [t for t in tracks if t.get("id") != o.get("track")]
        elif op == "set_marker":
            if o.get("value") is None:
                (d.get("markers") or {}).pop(o["name"], None)
            else:
                d.setdefault("markers", {})[o["name"]] = o["value"]
        elif op == "set":
            if "expect" in o and _get(d, o["path"]) != o["expect"]:
                raise PatchConflict(f"op {i}: {o['path']} changed since the patch was made (expect failed)")
            par, k = _ptr(d, o["path"])
            if k is None:
                raise ValueError("cannot replace the whole document with set")
            if isinstance(par, list):
                if k == "-":
                    par.append(o["value"])
                elif o.get("value") is None and o.get("remove"):
                    del par[int(k)]
                else:
                    par[int(k)] = o["value"]
            elif o.get("value") is None and o.get("remove"):
                par.pop(k, None)
            else:
                par[k] = o["value"]
        else:
            raise ValueError(f"op {i}: unknown op {op!r}")
        changes.append({"op": op, **{k: o[k] for k in ("clip", "track", "path", "name") if k in o}})
    return d, changes


def check_patch(patch, ctx=None, doc=None, revision=None):
    """Preview a patch: the patched document, its compile/validation findings and the change list. Nothing is written."""
    ctx = ctx or Ctx()
    cid = patch.get("cinematic")
    if doc is None:
        if cid not in ctx.cine_files:
            raise KeyError(f"unknown cinematic {cid}")
        f, _ = ctx.cine_files[cid]
        raw = f.read_bytes()
        doc, revision = json.loads(raw), sha(raw)
    new, changes = apply_patch(doc, patch, revision)
    ctx.cinematics[cid] = new
    try:
        F = check_cinematic(cid, ctx, [])
    finally:
        ctx.cinematics[cid] = doc
    return {"ok": not any(x["severity"] == "error" for x in F), "document": new, "changes": changes, "findings": F}


def save_cinematic(cid, document, revision, ctx=None):
    """Atomic, revision-checked write of a cinematic master (Studio save)."""
    ctx = ctx or Ctx()
    if cid not in ctx.cine_files:
        raise KeyError(f"unknown cinematic {cid}")
    if document.get("id") != cid:
        raise ValueError("the document id must not change")
    f, _ = ctx.cine_files[cid]
    cur = sha(f.read_bytes())
    if revision != cur:
        raise PatchConflict("the cinematic changed on disk since it was opened; reload and re-apply your edits")
    data = json.dumps(document, indent=1, ensure_ascii=False) + "\n"
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, f)
    return sha(data)


# ------------------------------------------------------------------ AI handoff (shadows2d.handoff/1, type "cinematic")
def handoff(cid, task_id, title=None, ctx=None):
    """Write design/handoffs/<task>.handoff.json for a cinematic task and its context package next to it. Inputs pin the
    cinematic, level and dialogue masters by sha256, so the completion's patch is checked against the same revision."""
    ctx = ctx or Ctx()
    f, lv = ctx.cine_files[cid]
    doc = ctx.cinematics[cid]
    ins = [f, ctx.level_dirs[lv] / f"{lv}.level.json"]
    if doc.get("dialogue"):
        ins += [p for p in (ctx.level_dirs[lv] / "dialogue").glob(f"{doc['dialogue']}.dialogue.json")]
    out_dir = ROOT / "design/handoffs"
    out_dir.mkdir(parents=True, exist_ok=True)
    zp = out_dir / f"{task_id}.context.zip"
    zp.write_bytes(context_package(cid, ctx))
    h = {"format": "shadows2d.handoff/1", "task_id": task_id, "type": "cinematic", "cinematic": cid, "assignee": "chatgpt",
         "title": title or f"Direct cinematic {cid}", "source_revision": {"git": _git_head() or "0000000"},
         "inputs": [{"path": str(p.relative_to(ROOT)), "sha256": sha(p.read_bytes()), "approval": "n/a"} for p in ins],
         "approval": {"art": "n/a", "narrative": "n/a"},
         "context": {"read_first": ["design/rules/cinematics.md"], "package": str(zp.relative_to(ROOT))},
         "requirements": ["Use only the vocabulary, actors, actions and portraits in the package", "Reference dialogue by node; never invent lines",
                          "Put outcomes in end; no persistent effects in staging"],
         "acceptance_tests": [{"id": "patch_applies", "check": "python tools/cinefx.py patch check <patch.json> exits 0"},
                              {"id": "validates", "check": "python tools/validate.py prints OK"},
                              {"id": "plays", "check": "Studio Director preview plays to the end with no runtime diagnostics"}],
         "deliverables": [{"kind": "cinematic_patch", "format": "shadows2d.cinematic_patch/1", "base_revision": sha(f.read_bytes())}]}
    hp = out_dir / f"{task_id}.handoff.json"
    hp.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return hp, zp


# ------------------------------------------------------------------ CLI
def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "check":
        F = check_all()
        for x in F:
            print(f"  {'ERROR' if x['severity'] == 'error' else 'warn '}: {x['where']}: [{x['code']}] {x['msg']}")
        e = sum(x["severity"] == "error" for x in F)
        print("OK" if not e else f"{e} error(s)")
        return 1 if e else 0
    if cmd == "report":
        rep = write_reports(argv[1] if len(argv) > 1 else None)
        print(f"build/reports/cinematic_coverage.json: {rep['counts']}")
        return 0
    if cmd == "compile":
        ctx = Ctx()
        out = []
        J, info = compile_cinematic(ctx.cinematics[argv[1]], ctx, argv[1], out)
        print(json.dumps({"compiled": J, **(info or {}), "findings": out}, indent=1, ensure_ascii=False))
        return 1 if any(x["severity"] == "error" for x in out) else 0
    if cmd == "context":
        data = context_package(argv[1])
        o = argv[argv.index("--out") + 1] if "--out" in argv else f"build/ai_context_packs/{argv[1]}__cinematic_context.zip"
        Path(o).parent.mkdir(parents=True, exist_ok=True)
        Path(o).write_bytes(data)
        print(f"wrote {o} ({len(data)} bytes)")
        return 0
    if cmd == "handoff" and len(argv) >= 3:
        hp, zp = handoff(argv[1], argv[2], argv[argv.index("--title") + 1] if "--title" in argv else None)
        print(f"wrote {hp.relative_to(ROOT)} and {zp.relative_to(ROOT)}")
        return 0
    if cmd == "patch" and len(argv) >= 3:
        patch = _load(argv[2])
        rep = check_patch(patch)
        for x in rep["findings"]:
            print(f"  {x['severity']}: [{x['code']}] {x['msg']}")
        print(json.dumps(rep["changes"], indent=1))
        if argv[1] == "apply":
            if not rep["ok"]:
                print("not applied: the patched cinematic has errors")
                return 1
            ctx = Ctx()
            f, _ = ctx.cine_files[patch["cinematic"]]
            save_cinematic(patch["cinematic"], rep["document"], sha(f.read_bytes()), ctx)
            print(f"applied to {f.relative_to(ROOT)}")
        return 0 if rep["ok"] else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main(sys.argv[1:]))
