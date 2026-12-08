#!/usr/bin/env python3
"""Compact narrative registry for the AI context (ai_context/registry/narrative.json) and the task router.

Phase 6A: flags (declared meaning, files that set / clear / check them) and dialogues (level, nodes, entry flags).
Phase 6B / 6C add quests, encounters, interactions and campaign units through the hooks below when those tools exist.
Everything is derived from the masters on each build; nothing here is authoritative.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402


def _short(files):
    return sorted({f.replace("content/levels/", "").replace("content/", "") for f in files})


def flags_block(ctx):
    import flagindex as FI
    idx = FI.Index(ctx)
    out = {}
    for f in sorted(set(idx.refs) | set(ctx.flag_decl)):
        if f.startswith(FI.NAMESPACED):
            continue
        x = idx.flag(f)
        rec = {"m": ((x["declaration"] or {}).get("meaning") or "")[:120]}
        if not x["declared"]:
            rec["undeclared"] = True
        if x["group"]:
            rec["g"] = x["group"]
        for k, key in (("s", "set_by"), ("x", "cleared_by"), ("c", "checked_by"), ("l", "listened_by")):
            if x[key]:
                rec[k] = _short(x[key])
        if x["engine"]:
            rec["engine"] = True
        out[f] = rec
    find = [f for f in idx.findings() if f["severity"] in ("error", "warning")]
    return out, find


def dialogues_block(ctx):
    out = {}
    for did, d in sorted(ctx.dialogues.items()):
        flags = sorted({v for e in d.get("entry", []) for k, v in N.cond_refs(e.get("if")) if k in ("flag", "not_flag")})
        sets = sorted({ef["set_flag"] for n in d.get("nodes", {}).values() for ef in (n.get("effects") or []) + [e for c in n.get("choices") or [] for e in c.get("effects") or []] if isinstance(ef, dict) and "set_flag" in ef})
        out[did] = {"level": ctx.dialogue_level.get(did), "nodes": len(d.get("nodes", {})), "entry_flags": flags, "sets": sets}
    return out


def registry(ctx=None):
    ctx = ctx or N.Ctx()
    flags, findings = flags_block(ctx)
    reg = {"format": "shadows2d.narrative_registry/1",
           "_notes": "Derived from content/ (flags.json stays the declaration). Keys: m meaning, g exclusive group, s set by, x cleared by, c checked by, "
                     "l event triggers; paths are relative to content/ (levels/ prefix dropped). Rules: design/rules/narrative.md.",
           "flags": flags, "flag_findings": findings, "dialogues": dialogues_block(ctx)}
    for hook in ("questfx", "campaignfx"):
        try:
            mod = __import__(hook)
        except ImportError:
            continue
        if hasattr(mod, "registry_block"):
            reg.update(mod.registry_block(ctx))
    return reg


# ---------------------------------------------------------------- task context packages and structured patches (Phase 6C)
# A package holds only what one narrative task needs (brief §18): source revision and hashes, the masters, ids that may be
# used, schemas, the condition / effect vocabulary, relevant flags, quest dependencies, approved constraints, ability
# availability, related rooms and cinematics, findings, missing requirements and a patch template. Replies come back as
# shadows2d.narrative_patch/1 and are checked against the revision they were written for.
import hashlib  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402

PATCH_FORMAT = "shadows2d.narrative_patch/1"
KINDS = ("dialogue", "quest", "encounter", "hub", "campaign")


def _git_head(root):
    import subprocess
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip() or None
    except OSError:
        return None


def _file_entry(ctx, p, role):
    raw = Path(p).read_bytes()
    return {"path": ctx.rel(p), "sha256": hashlib.sha256(raw).hexdigest(), "role": role, "bytes": len(raw)}


def _flags_for(ctx, flags):
    import flagindex as FI
    idx = FI.Index(ctx)
    out = {}
    for f in sorted(set(flags)):
        if f.startswith(FI.NAMESPACED):
            continue
        x = idx.flag(f)
        out[f] = {"declared": x["declared"], "meaning": (x["declaration"] or {}).get("meaning"), "group": x["group"], "set_by": x["set_by"][:6], "checked_by": x["checked_by"][:6]}
    return out


def _flags_in(o):
    out = set()
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("flag", "not_flag", "set_flag", "clear_flag") and isinstance(v, str):
                out.add(v)
            else:
                out |= _flags_in(v)
    elif isinstance(o, list):
        for x in o:
            out |= _flags_in(x)
    return out


def _abilities(ctx, chars):
    out = {}
    for c in chars:
        ch = ctx.characters.get(c) or {}
        out[c] = {"utilities": ch.get("utilities") or [], "art_requires_flag": ch.get("art_requires_flag"),
                  "story_grants": [{"flag": g.get("flag") or "on join", "abilities": g.get("abilities")} for g in ch.get("story_grants") or []]}
    return out


def _constraints(ctx, level=None):
    import campaignfx as CF
    rules = []
    p = ctx.root / CF.CONTINUITY
    if p.is_file():
        for R in N.jload(p)["rules"]:
            if R.get("levels") and level and level not in R["levels"]:
                continue
            rules.append({k: R[k] for k in ("id", "tag", "source", "kind", "note") if k in R})
    dec = [d for d in CF.read_decisions(ctx.root) if d.get("status") == "open"]
    return rules, dec


def package(kind, oid, ctx=None):
    """The task package as a dict (write it with write_package). kind: dialogue | quest | encounter | hub | campaign."""
    import dialoguefx as D
    import questfx as Q
    import worldfx as W
    import campaignfx as CF
    ctx = ctx or N.Ctx()
    V = N.vocab()
    files, flags, findings, missing, rooms, cines, chars = [], set(), [], [], [], [], set()
    level = None
    masters = {}
    if kind == "dialogue":
        d = ctx.dialogues[oid]
        level = ctx.dialogue_level.get(oid)
        files.append(_file_entry(ctx, ctx.dialogue_paths[oid], "master (edit)"))
        masters[oid] = d
        flags |= _flags_in(d)
        findings = D.validate(d, ctx, ctx.rel(ctx.dialogue_paths[oid]))
        chars |= {s.get("character") for s in (d.get("speakers") or {}).values() if s.get("character")}
        for lid, lv in ctx.levels.items():
            for r in lv.get("rooms") or []:
                if oid in json.dumps(r):
                    rooms.append({"level": lid, "room": r.get("id"), "npcs": [n.get("id") for n in r.get("npcs") or [] if n.get("dialogue") == oid]})
        cines = [c for c, cj in ctx.cinematics.items() if cj.get("dialogue") == oid]
        template = {"format": PATCH_FORMAT, "target": {"kind": "dialogue", "id": oid, "revision": files[0]["sha256"]},
                    "ops": [{"op": "set", "path": "/nodes/NODE_ID/lines", "value": ["…"]}], "notes": "or \"text\": the whole dialogue in text mode (design/rules/narrative.md)"}
    elif kind == "quest":
        q = ctx.quests[oid]
        level = (q.get("scope") or {}).get("level")
        files.append(_file_entry(ctx, ctx.quest_paths[oid], "master (edit)"))
        masters[oid] = q
        flags |= _flags_in(q)
        findings = Q.validate(q, ctx, ctx.rel(ctx.quest_paths[oid]))
        for did in (q.get("refs") or {}).get("dialogues") or []:
            if did in ctx.dialogues:
                files.append(_file_entry(ctx, ctx.dialogue_paths[did], "related dialogue (read)"))
                flags |= _flags_in(ctx.dialogues[did])
        for r in (q.get("refs") or {}).get("rooms") or []:
            rooms.append(r)
        cines = list((q.get("refs") or {}).get("cinematics") or [])
        chars |= {q.get("lead")} - {None}
        deps = [x for x in (Q.quest_effect_uses(ctx)) if x[2] == oid]
        masters["_uses"] = [{"file": f, "op": op} for f, op, _ in deps]
        if not deps and not (q.get("start") or {}).get("when"):
            missing.append("nothing starts this quest yet")
        template = {"format": PATCH_FORMAT, "target": {"kind": "quest", "id": oid, "revision": files[0]["sha256"]},
                    "ops": [{"op": "set", "path": "/stages/0/objectives/0/title", "value": "…"}]}
    elif kind in ("encounter", "hub"):
        lid, _, rid = oid.partition("/")
        level = lid
        lv = ctx.levels[lid]
        files.append(_file_entry(ctx, ctx.level_paths[lid], "level master (edit via room patch or Studio)"))
        sel = [r for r in lv.get("rooms") or [] if not rid or r.get("id") == rid]
        masters[lid] = {"player": lv.get("player"), "rooms": sel if kind == "encounter" else [{k: r.get(k) for k in ("id", "exits", "npcs", "triggers", "encounters", "interactions") if r.get(k)} for r in sel]}
        flags |= _flags_in(sel)
        findings = [f for f in W.check_level(lid, ctx) if not rid or f"{rid}/" in f["where"]]
        rooms = [{"level": lid, "room": r.get("id")} for r in sel]
        chars |= set((lv.get("player") or {}).get("party") or [])
        masters["_catalog"] = {k: v for k, v in W.catalog(ctx).items() if k in ("enemies", "ai_modules", "interactions")}
        masters["_exploration"] = W.exploration_points(lid, ctx, rid or None)
        for did in sorted({n.get("dialogue") for r in sel for n in r.get("npcs") or [] if n.get("dialogue")}):
            if did in ctx.dialogues:
                files.append(_file_entry(ctx, ctx.dialogue_paths[did], "dialogue in scope (read)"))
        template = {"format": "shadows2d.room_patch/1", "notes": "rooms change through tools/room_patch.py (room context export) or the Studio"} if kind == "encounter" else \
            {"format": PATCH_FORMAT, "target": {"kind": "quest", "id": "…", "revision": "…"}, "notes": "a hub is built from quests, dialogues and rooms: patch each master"}
    elif kind == "campaign":
        m = CF.model(ctx)
        masters["overview"] = CF.overview(m)
        masters["levels"] = {l: {"party": L["party"], "next": L["next"], "quests": L["quests"]} for l, L in m["levels"].items() if not L["test"]}
        if oid and oid != "all":
            masters["units"] = [u for u in m["units"] if str(u.get("act")) == oid or (u.get("unit_id") or "").startswith(oid)]
        for cid, p in ctx.campaign_paths.items():
            files.append(_file_entry(ctx, p, "campaign (read; locked)"))
        findings = CF.check_model(m, ctx)
        if not m["register"]["present"]:
            missing.append("production register design/gdd/production/units.csv is not on this branch (PR #16)")
        template = {"notes": "campaign order and unit status are author / register data: propose changes in prose"}
    else:
        raise ValueError(f"kind is one of {KINDS}")
    rules, decisions = _constraints(ctx, level)
    pkg = {"format": "shadows2d.narrative_context/1", "kind": kind, "id": oid, "source": {"git": _git_head(ctx.root), "files": files},
           "masters": masters, "schemas": {"dialogue": "shadows2d.dialogue/1 (design/rules/content-format.md, narrative.md)", "quest": "shadows2d.quest/1 (tools/schemas.py)",
                                           "patch": PATCH_FORMAT},
           "vocabulary": {"conditions": V["conditions"], "effects": sorted(V["effects"]), "quest_objective_types": sorted(Q.TYPES), "quest_states": Q.STATES},
           "ids": {"characters": sorted(chars), "abilities": _abilities(ctx, chars), "items": sorted(ctx.items), "speakers_in_level": sorted({s for d in ctx.dialogues.values() if ctx.dialogue_level.get(d["id"]) == level for s in d.get("speakers", {})}) if level else []},
           "flags": _flags_for(ctx, flags), "rooms": rooms, "cinematics": cines, "constraints": rules, "open_decisions": decisions,
           "findings": [f for f in findings if f.get("severity") != "info"], "missing": missing, "patch_template": template,
           "rules": ["ChatGPT authors text; it never sets combat numbers, rewards or economy values.", "Never promote [P] to canon; tag beats [C]/[A]/[P].",
                     "Reuse the flags listed here; declare any new flag in content/flags.json in the same patch.", "Do not reveal later-book information."]}
    return pkg


def write_package(pkg, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{pkg['kind']}__{pkg['id'].replace('/', '__')}__context.json"
    p.write_text(json.dumps(pkg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def _ptr(path):
    return [int(x) if x.isdigit() else x.replace("~1", "/").replace("~0", "~") for x in path.strip("/").split("/") if x != ""]


def apply_ops(doc, ops):
    """JSON-pointer ops: set (create or replace), add (append to a list with '-' or insert), remove."""
    import copy
    d = copy.deepcopy(doc)
    for op in ops:
        keys = _ptr(op["path"])
        if not keys:
            raise ValueError("an op needs a path below the root")
        cur = d
        for k in keys[:-1]:
            cur = cur[k]
        last = keys[-1]
        if op["op"] == "set":
            if isinstance(cur, list):
                cur[last] = op["value"]
            else:
                cur[last] = op["value"]
        elif op["op"] == "add":
            if isinstance(cur, list):
                cur.insert(len(cur) if last == "-" else last, op["value"])
            else:
                cur[last] = op["value"]
        elif op["op"] == "remove":
            del cur[last]
        else:
            raise ValueError(f"unknown op {op['op']!r}")
    return d


def check_patch(patch, ctx=None, current=None):
    """Validate a patch against the master's CURRENT revision; return the patched document and findings. Raises
    dialoguefx.Conflict when the master changed since the package was made."""
    import dialoguefx as D
    import questfx as Q
    ctx = ctx or N.Ctx()
    if patch.get("format") != PATCH_FORMAT:
        raise ValueError(f"format must be {PATCH_FORMAT}")
    t = patch.get("target") or {}
    kind, oid = t.get("kind"), t.get("id")
    if kind == "dialogue":
        cur = D.load(oid, ctx)
    elif kind == "quest":
        cur = Q.load(oid, ctx)
    else:
        raise ValueError("patches target a dialogue or a quest (rooms use shadows2d.room_patch/1)")
    if t.get("revision") != cur["revision"]:
        raise D.Conflict(f"{cur['path']} changed since this patch was written (revision {str(t.get('revision'))[:12]}… ≠ {cur['revision'][:12]}…): export a fresh context")
    base = current if current is not None else cur["document"]
    if "text" in patch and kind == "dialogue":
        doc = D.from_text(patch["text"], base)
    elif "document" in patch:
        doc = patch["document"]
    else:
        doc = apply_ops(base, patch.get("ops") or [])
    if doc.get("id") != oid:
        raise ValueError("a patch cannot change the id")
    if kind == "dialogue":
        F = D.validate(doc, ctx, cur["path"])
    else:
        ctx.quests[oid] = doc
        F = Q.validate(doc, ctx, cur["path"])
    changed = sorted({p for p in _diff_paths(base, doc)})
    return {"kind": kind, "id": oid, "path": cur["path"], "revision": cur["revision"], "document": doc, "findings": F, "changed": changed,
            "ok": not any(f["severity"] == "error" for f in F)}


def _diff_paths(a, b, path=""):
    if type(a) is not type(b):
        yield path or "/"
    elif isinstance(a, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                yield f"{path}/{k}"
            else:
                yield from _diff_paths(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list):
        if len(a) != len(b):
            yield path or "/"
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                yield from _diff_paths(x, y, f"{path}/{i}")
    elif a != b:
        yield path or "/"


def apply_patch(patch, ctx=None):
    import dialoguefx as D
    import questfx as Q
    ctx = ctx or N.Ctx()
    r = check_patch(patch, ctx)
    if not r["ok"]:
        raise ValueError("Not applied: " + "; ".join(f"[{f['code']}] {f['msg']}" for f in r["findings"] if f["severity"] == "error")[:600])
    ctx2 = N.Ctx(ctx.root)
    if r["kind"] == "dialogue":
        return {**r, **D.save(r["id"], r["document"], r["revision"], ctx2)}
    return {**r, **Q.save(r["id"], r["document"], r["revision"], ctx2)}


def handoff(kind, oid, task_id=None, ctx=None):
    """A shadows2d.handoff/1 skeleton for this task (design/infrastructure/handoffs.md), inputs hashed."""
    import handoff as HO
    ctx = ctx or N.Ctx()
    pkg = package(kind, oid, ctx)
    ttype = {"dialogue": "dialogue", "quest": "content_data", "encounter": "level_layout", "hub": "content_data", "campaign": "review"}[kind]
    path = HO.new(task_id or f"{kind}_{re.sub(r'[^a-z0-9_]', '_', oid)}", ttype, [f["path"] for f in pkg["source"]["files"]], root=ctx.root)
    h = json.loads(path.read_text(encoding="utf-8"))
    h["title"] = f"{kind} task: {oid}"
    h["summary"] = f"Narrative task on {kind} {oid}. Read the context package first; reply with a structured patch against the listed revision."
    h["scope"]["levels"] = sorted({r["level"] for r in pkg["rooms"] if r.get("level")})
    h["scope"]["rooms"] = sorted({r["room"] for r in pkg["rooms"] if r.get("room")})
    for i in h["inputs"]:
        i["role"] = next((f["role"] for f in pkg["source"]["files"] if f["path"] == i["path"]), "input")
    h["acceptance_tests"] += [{"id": "narrative_check", "command": (f"python tools/{'dialoguefx' if kind == 'dialogue' else 'questfx'}.py check {oid}" if kind in ("dialogue", "quest") else "python tools/worldfx.py check"), "expect": "OK"}]
    h["deliverables"] = [{"kind": PATCH_FORMAT if kind in ("dialogue", "quest") else "shadows2d.room_patch/1", "description": "a structured patch against the listed revision"}]
    h["open_decisions"] = [{"id": d["id"], "question": d["question"], "owner": "author"} for d in pkg["open_decisions"]]
    h["context"]["package"] = f"{kind}__{oid.replace('/', '__')}__context.json"
    h["context"]["read_first"] = sorted(set(h["context"]["read_first"]) | {"ai_context/registry/narrative.json"})
    path.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="narrative AI context packages, structured patches and handoffs (Phase 6C)")
    ap.add_argument("cmd", choices=["context", "patch", "handoff", "registry"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--out", default="build/ai_packages")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--task-id")
    a = ap.parse_args(argv)
    if a.cmd == "registry":
        r = registry()
        print(json.dumps({k: (len(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()}, indent=1))
        return 0
    if a.cmd == "context":
        kind, oid = a.args[0], (a.args[1] if len(a.args) > 1 else "all")
        p = write_package(package(kind, oid), N.ROOT / a.out)
        print(f"wrote {p.relative_to(N.ROOT)} ({p.stat().st_size:,} bytes)")
        return 0
    if a.cmd == "patch":
        import dialoguefx as D
        patch = json.loads(Path(a.args[0]).read_text(encoding="utf-8"))
        try:
            r = apply_patch(patch) if a.apply else check_patch(patch)
        except D.Conflict as e:
            print(f"CONFLICT: {e}")
            return 2
        for f in r["findings"]:
            if f["severity"] != "info":
                print(f"  {f['severity']:7} [{f['code']}] {f['msg']}")
        print(f"{r['path']}: {'applied' if a.apply else ('valid' if r['ok'] else 'NOT valid')}; changed {', '.join(r['changed']) or 'nothing'}")
        return 0 if r["ok"] else 1
    if a.cmd == "handoff":
        p = handoff(a.args[0], a.args[1], a.task_id)
        print(f"wrote {p.relative_to(N.ROOT)}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
