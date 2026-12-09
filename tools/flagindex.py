#!/usr/bin/env python3
"""Shadows 2D global flag and reference index (Infrastructure Phase 6A). Rules: design/rules/narrative.md "Flags".

content/flags.json stays the ONE authoritative declaration of story flags. This tool derives (never stores) a
searchable index of every place a flag is declared, set, cleared, checked or listened for: dialogues, events, quests,
exits, triggers, NPCs, props, encounters, cinematics, character story grants and literal uses in the engine code.

    python tools/flagindex.py check                    findings (exit 1 on errors)
    python tools/flagindex.py show FLAG                every reference of one flag
    python tools/flagindex.py search TEXT              flags whose id or meaning contains TEXT
    python tools/flagindex.py rename OLD NEW [--apply] preview (default) or apply a safe rename across content
    python tools/flagindex.py report [--out DIR]       build/reports/flag_index.{json,md} (also an AI-context registry)

Findings: undeclared flags, references to flags nobody declares or sets, flags checked but never set, contradictory
requirements (flag X and not_flag X, two values of one exclusive group, has/not item), conditions that can never pass,
duplicate / near-duplicate ids, flags used outside their declared scope (`scope` on a declaration, optional:
{"levels": [...], "lead": id, "route": id}).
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
ENGINE = ROOT / "engine" / "prototype" / "index.code.html"
NAMESPACED = ("quest:", "utility:")   # engine-managed flag namespaces (quest runtime, utility state)
SET_KEYS = {"set_flag": "set"}
CLEAR_KEYS = {"clear_flag": "clear"}
CHECK_KEYS = {"flag": "check", "not_flag": "check", "art_requires_flag": "check", "story_flag": "check"}


def _kind_of(rel: str):
    for suf, kind in ((".dialogue.json", "dialogue"), (".event.json", "event"), (".quest.json", "quest"), (".cinematic.json", "cinematic"),
                      (".level.json", "level"), (".char.json", "character"), (".campaign.json", "campaign"), (".encounter.json", "encounter")):
        if rel.endswith(suf):
            return kind
    return "other"


def _context(kind, path):
    """Dependency class of a reference from its JSON path."""
    if kind != "level":
        return {"dialogue": "dialogue", "event": "event", "quest": "quest", "cinematic": "cinematic", "character": "story_grant"}.get(kind, kind)
    for part, ctx in (("/exits", "exit"), ("/interactions", "exit"), ("/encounters", "encounter"), ("/triggers", "trigger"), ("/npcs", "npc"),
                      ("/props", "prop"), ("/lighting", "light"), ("/player/appearance", "appearance"), ("/end", "level_end")):
        if part in path:
            return ctx
    return "level"


def _level_of(rel):
    m = re.match(r"content/levels/([^/]+)/", rel)
    return m.group(1) if m else None


def _walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.startswith("_"):
                continue
            yield path + "/" + k, k, v, o
            yield from _walk(v, path + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, f"{path}[{i}]")


class Index:
    def __init__(self, ctx: N.Ctx | None = None):
        self.ctx = ctx or N.Ctx()
        self.refs = {}         # flag -> [ref]
        self.conditions = []   # (rel, path, condition object) for contradiction checks
        self.files = {}        # rel -> (kind, level)
        self._scan()

    def add(self, flag, role, rel, path, kind, level, extra=None):
        self.refs.setdefault(flag, []).append({"role": role, "file": rel, "path": path, "kind": kind, "context": _context(kind, path), "level": level, **(extra or {})})

    def _scan(self):
        ctx, root = self.ctx, self.ctx.root
        for fid, d in ctx.flag_decl.items():
            self.add(fid, "declare", "content/flags.json", "/groups" if d.get("group") else "/flags", "flags", None,
                     {"meaning": d.get("meaning"), "set_in": d.get("set_in"), "group": d.get("group")})
        for p in sorted((root / "content").rglob("*.json")):
            if p.name.startswith("_") or p.name in ("flags.json", "generated_ledger.json"):
                continue
            rel = str(p.relative_to(root))
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            kind, level = _kind_of(rel), _level_of(rel)
            if kind == "dialogue":
                level = ctx.dialogue_level.get(data.get("id")) or level
            self.files[rel] = (kind, level)
            for path, k, v, parent in _walk(data):
                if k in ("if", "locked_if", "on_if", "when", "available_if", "complete_if", "fail_if", "requires") and isinstance(v, dict):
                    self.conditions.append((rel, path, v))
                if not isinstance(v, str):
                    continue
                if k == "flag" and path.endswith("/lockpick/flag"):   # the lockpick utility sets its door's unlock flag
                    self.add(v, "set", rel, path, kind, level)
                elif k in SET_KEYS:
                    self.add(v, "set", rel, path, kind, level)
                elif k in CLEAR_KEYS:
                    self.add(v, "clear", rel, path, kind, level)
                elif k in CHECK_KEYS:
                    role = "listen" if "/on" in path and kind == "event" else "check"
                    self.add(v, role, rel, path, kind, level)
            if kind == "character":
                for g in data.get("story_grants") or []:
                    if g.get("flag"):
                        self.add(g["flag"], "check", rel, "/story_grants", kind, level, {"grants": g.get("abilities")})
            if kind == "quest":
                self._scan_quest(data, rel, level)
        if ENGINE.is_file():
            code = ENGINE.read_text(encoding="utf-8")
            known = set(self.refs) | set(self.ctx.flag_decl)
            for m in re.finditer(r"S\.flags(?:\.([a-z][a-z0-9_]*)|\[['\"]([a-z][a-z0-9_]*)['\"]\])(\s*=(?!=))?", code):
                f = m.group(1) or m.group(2)
                self.add(f, "engine_set" if m.group(3) else "engine_check", "engine/prototype/index.code.html", f"@{code.count(chr(10), 0, m.start()) + 1}", "engine", None)
            for m in re.finditer(r"['\"]([a-z][a-z0-9_]{3,})['\"]", code):
                f = m.group(1)
                if f in known and not any(r["kind"] == "engine" and r["path"] == f"@{code.count(chr(10), 0, m.start()) + 1}" for r in self.refs.get(f, [])):
                    self.add(f, "engine", "engine/prototype/index.code.html", f"@{code.count(chr(10), 0, m.start()) + 1}", "engine", None)

    def _scan_quest(self, q, rel, level):
        """Quest runtime flags (namespaced, engine-managed) are indexed under the quest so renames and scope work."""
        qid = q.get("id")
        self.add(f"quest:{qid}:started", "quest_state", rel, "/", "quest", level)

    # ---------------------------------------------------------------- queries
    def flag(self, f):
        refs = self.refs.get(f, [])
        by = {}
        for r in refs:
            by.setdefault(r["role"], []).append(r)
        dec = self.ctx.flag_decl.get(f)
        deps = {}
        for r in refs:
            if r["role"] in ("check", "listen", "engine_check"):
                deps.setdefault(r["context"], []).append(r["file"])
        return {"id": f, "declared": bool(dec), "declaration": dec, "group": self.ctx.flag_group_of.get(f), "refs": refs,
                "set_by": sorted({r["file"] for r in by.get("set", []) + by.get("engine_set", [])}),
                "cleared_by": sorted({r["file"] for r in by.get("clear", [])}),
                "checked_by": sorted({r["file"] for r in by.get("check", []) + by.get("engine_check", [])}),
                "listened_by": sorted({r["file"] for r in by.get("listen", [])}),
                "engine": sorted({r["path"] for r in refs if r["kind"] == "engine"}),
                "dependencies": {k: sorted(set(v)) for k, v in deps.items()},
                "levels": sorted({r["level"] for r in refs if r["level"]}),
                "scope": (dec or {}).get("scope")}

    def search(self, text):
        t = text.lower()
        out = []
        for f in sorted(set(self.refs) | set(self.ctx.flag_decl)):
            if f.startswith(NAMESPACED):
                continue
            d = self.ctx.flag_decl.get(f) or {}
            if t in f.lower() or t in (d.get("meaning") or "").lower():
                out.append({"id": f, "meaning": d.get("meaning"), "declared": bool(d), "refs": len(self.refs.get(f, []))})
        return out

    # ---------------------------------------------------------------- findings
    def findings(self):
        F = []
        ctx = self.ctx

        def add(sev, code, flag, msg, where=None, heuristic=False):
            F.append({"severity": sev, "code": code, "flag": flag, "where": where or flag, "msg": msg, **({"heuristic": True} if heuristic else {})})
        for f, refs in sorted(self.refs.items()):
            if f.startswith(NAMESPACED):
                continue
            roles = {r["role"] for r in refs}
            content_roles = {r["role"] for r in refs if r["kind"] not in ("engine", "flags")}
            declared = f in ctx.flag_decl
            used = roles - {"declare"}
            if not declared and content_roles:
                files = sorted({r["file"] for r in refs if r["kind"] not in ("engine", "flags")})
                if content_roles & {"set", "clear"}:
                    add("warning", "undeclared_flag", f, f"set/used in content but not declared in content/flags.json ({', '.join(files[:3])})")
                else:
                    add("warning", "nonexistent_flag", f, f"checked but neither declared nor set anywhere ({', '.join(files[:3])})")
            setters = roles & {"set", "engine_set", "engine"}
            if declared and ({"check", "listen"} & roles) and not setters and not ctx.flag_decl[f].get("set_by_engine"):
                add("warning", "never_set", f, "checked but nothing in content or the engine sets it: those conditions can never pass")
            if declared and not used:
                add("info", "unused_declaration", f, "declared but not referenced anywhere")
            if declared and "set" in roles and not ({"check", "listen", "engine", "engine_check"} & roles):
                add("info", "never_checked", f, "set but never checked (a record of history; fine if intentional)")
            sc = (ctx.flag_decl.get(f) or {}).get("scope") or {}
            if sc.get("levels"):
                for r in refs:
                    if r["level"] and r["level"] not in sc["levels"]:
                        add("warning", "out_of_scope", f, f"used in {r['level']} ({r['file']}) but scoped to {', '.join(sc['levels'])}", r["file"])
        # duplicate / near-duplicate declarations
        try:
            decl = json.loads((ctx.root / "content/flags.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            decl = {"flags": [], "groups": []}
        seen = {}
        for f in decl.get("flags", []):
            if f["id"] in seen:
                add("error", "duplicate_declaration", f["id"], "declared twice in content/flags.json")
            seen[f["id"]] = 1
        for g in decl.get("groups", []):
            for v in g["values"]:
                fid = f"{g['id']}_{v}"
                if fid in seen:
                    add("error", "duplicate_declaration", fid, f"plain flag collides with group value {g['id']}={v}")
                seen[fid] = 1
        norm = {}
        for f in ctx.flag_decl:
            norm.setdefault(re.sub(r"[_\W]", "", f.lower()), []).append(f)
        for k, v in norm.items():
            if len(v) > 1:
                add("warning", "near_duplicate", v[0], f"ids differ only by underscores/case: {', '.join(v)}", heuristic=True)
        # contradictory / impossible conditions
        never = {x["flag"] for x in F if x["code"] in ("never_set", "nonexistent_flag")}
        for rel, path, c in self.conditions:
            for msg in contradictions(c, ctx):
                add("warning", "contradictory_condition", None, msg, f"{rel}{path}")
            for k, v in N.cond_refs(c):
                if k == "flag" and v in never and _required(c, k, v):
                    add("warning", "unreachable_condition", v, f"requires {v}, which is never set", f"{rel}{path}", heuristic=True)
        return F


def _required(c, key, val):
    """True when the leaf {key: val} must hold for `c` to pass (reached only through all, never through any/not)."""
    if not c:
        return False
    k, v = next(iter(c.items()))
    if k == key and v == val:
        return True
    if k == "all":
        return any(_required(x, key, val) for x in v)
    return False


def contradictions(c, ctx):
    """Requirements of one `all` that can never hold together."""
    out = []
    if not isinstance(c, dict) or not c:
        return out
    k, v = next(iter(c.items()))
    if k == "all":
        req = [next(iter(x.items())) for x in v if isinstance(x, dict) and x]
        flags = {b for a, b in req if a == "flag"}
        nots = {b for a, b in req if a == "not_flag"}
        items = {b for a, b in req if a == "has_item"}
        no_items = {b for a, b in req if a == "not_item"}
        for f in sorted(flags & nots):
            out.append(f"requires flag {f} and not_flag {f}")
        for i in sorted(items & no_items):
            out.append(f"requires has_item {i} and not_item {i}")
        groups = {}
        for f in flags:
            g = ctx.flag_group_of.get(f)
            if g:
                groups.setdefault(g, []).append(f)
        for g, fs in groups.items():
            if len(fs) > 1:
                out.append(f"requires two values of the exclusive group {g}: {', '.join(sorted(fs))}")
        gte = [b for a, b in req if a == "marks_gte"]
        lt = [b for a, b in req if a == "marks_lt"]
        if gte and lt and max(gte) >= min(lt):
            out.append(f"requires marks ≥ {max(gte)} and < {min(lt)}")
        for x in v:
            out += contradictions(x, ctx)
    elif k in ("any",):
        for x in v:
            out += contradictions(x, ctx)
    elif k == "not":
        out += contradictions(v, ctx)
    return out


# ---------------------------------------------------------------- rename
def rename(old, new, apply=False, ctx=None, revisions=None):
    """Rename a plain declared flag everywhere in content. Preview by default: the affected files, each occurrence and
    its JSON path, and every file's revision. With apply=True every file is checked against `revisions` (when given),
    rewritten atomically in its own formatting, and the declaration renamed. Engine code and generator-owned rooms are
    reported, never edited."""
    import dialoguefx as D
    ctx = ctx or N.Ctx()
    if not re.fullmatch(r"[a-z][a-z0-9_]*", new or ""):
        raise ValueError("flag ids are snake_case")
    if old in ctx.flag_group_of:
        raise ValueError(f"{old} is a value of the group {ctx.flag_group_of[old]}: rename the group value in content/flags.json")
    if new in ctx.flag_decl:
        raise ValueError(f"{new} is already declared")
    idx = Index(ctx)
    refs = idx.refs.get(old, [])
    if not refs:
        raise ValueError(f"no references to {old}")
    files = {}
    blockers = []
    for r in refs:
        if r["kind"] == "engine":
            blockers.append(f"engine code uses {old} at line {r['path'][1:]}: edit engine/prototype/index.code.html by hand")
            continue
        files.setdefault(r["file"], []).append(r["path"])
    plan = []
    for rel, paths in sorted(files.items()):
        p = ctx.root / rel
        raw = p.read_bytes()
        doc = json.loads(raw)
        style = D.file_style(raw)
        canonical = D.serialize(doc, style) == raw
        if not canonical:
            blockers.append(f"{rel} is not in canonical JSON form; rename it by hand")
        owner = _generated_owner(rel, paths, doc, old)
        if owner:
            blockers.append(f"{rel}: {owner}")
        plan.append({"file": rel, "revision": N.sha(raw), "occurrences": sorted(set(paths))})
    res = {"old": old, "new": new, "files": plan, "blockers": blockers, "applied": False}
    if not apply:
        return res
    if blockers:
        raise ValueError("Rename blocked: " + "; ".join(blockers))
    for row in plan:   # verify every revision first: all or nothing
        p = ctx.root / row["file"]
        cur = N.sha(p.read_bytes())
        want = (revisions or {}).get(row["file"], row["revision"])
        if cur != want:
            raise D.Conflict(f"{row['file']} changed since the preview; preview again")
    for row in plan:
        p = ctx.root / row["file"]
        raw = p.read_bytes()
        doc = _replace(json.loads(raw), old, new, row["file"].endswith("flags.json"))
        D.atomic_write(p, D.serialize(doc, D.file_style(raw)))
    res["applied"] = True
    return res


FLAG_VALUE_KEYS = set(SET_KEYS) | set(CLEAR_KEYS) | set(CHECK_KEYS)


def _replace(o, old, new, decl=False):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if isinstance(v, str) and v == old and (k in FLAG_VALUE_KEYS or (decl and k == "id")):
                out[k] = new
            else:
                out[k] = _replace(v, old, new, decl)
        return out
    if isinstance(o, list):
        return [_replace(x, old, new, decl) for x in o]
    return o


def _generated_owner(rel, paths, doc, flag):
    """Generator-owned units (content/generated_ledger.json) touched by the rename: a whole file, a flag declaration
    or the rooms that hold an occurrence. A generator would overwrite the rename, so it is blocked."""
    try:
        import generated_guard as G
        led = G.load_ledger().get("units", {})
    except Exception:
        return None
    hit = []
    if rel in led:
        hit.append(rel)
    if f"{rel}#flag:{flag}" in led:
        hit.append(f"{rel}#flag:{flag}")
    for pth in paths:
        m = re.match(r"/rooms\[(\d+)\]", pth)
        if m and isinstance(doc, dict):
            rid = (doc.get("rooms") or [{}] * (int(m.group(1)) + 1))[int(m.group(1))].get("id")
            if f"{rel}#room:{rid}" in led:
                hit.append(f"{rel}#room:{rid}")
    if hit:
        return f"generator-owned unit(s) {', '.join(sorted(set(hit)))} (tools/generated_guard.py): port the rename into the generator or adopt the unit"
    return None


# ---------------------------------------------------------------- report
def report(ctx=None):
    idx = Index(ctx)
    flags = []
    for f in sorted(set(idx.refs) | set(idx.ctx.flag_decl)):
        if f.startswith(NAMESPACED):
            continue
        x = idx.flag(f)
        flags.append({"id": f, "declared": x["declared"], "group": x["group"], "meaning": (x["declaration"] or {}).get("meaning"),
                      "set_by": x["set_by"], "cleared_by": x["cleared_by"], "checked_by": x["checked_by"], "listened_by": x["listened_by"],
                      "engine": bool(x["engine"]), "dependencies": sorted(x["dependencies"]), "levels": x["levels"]})
    F = idx.findings()
    counts = {}
    for f in F:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    return {"format": "shadows2d.flag_index/1", "flags": flags, "findings": F, "counts": counts}


def report_md(rep):
    c = rep["counts"]
    out = ["# Flag and reference index", "", f"{len(rep['flags'])} flags · errors {c.get('error', 0)} · warnings {c.get('warning', 0)} · info {c.get('info', 0)}", "",
           "Generated by `python tools/flagindex.py report`; the declarations stay in content/flags.json. Rules: design/rules/narrative.md.", "",
           "## Findings (errors and warnings)", "", "| severity | code | flag | where | message |", "|---|---|---|---|---|"]
    for f in rep["findings"]:
        if f["severity"] != "info":
            out.append(f"| {f['severity']} | {f['code']} | {f.get('flag') or ''} | {f['where']} | {f['msg']}{' (heuristic)' if f.get('heuristic') else ''} |")
    out += ["", "## Flags", "", "| flag | set by | checked by | levels |", "|---|---|---|---|"]
    for x in rep["flags"]:
        out.append(f"| {x['id']}{'' if x['declared'] else ' (undeclared)'} | {len(x['set_by'])} | {len(x['checked_by']) + len(x['listened_by'])} | {', '.join(x['levels'])} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["check", "show", "search", "rename", "report"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--out", default="build/reports")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        F = Index().findings()
        errs = [f for f in F if f["severity"] == "error"]
        if a.json:
            print(json.dumps(F, indent=1))
        else:
            for f in F:
                if f["severity"] != "info":
                    print(f"  {f['severity']:7} [{f['code']}] {f['where']}: {f['msg']}{' (heuristic)' if f.get('heuristic') else ''}")
            print(f"{len(errs)} error(s), {sum(f['severity'] == 'warning' for f in F)} warning(s), {sum(f['severity'] == 'info' for f in F)} info")
            print("OK" if not errs else "FAILED")
        return 1 if errs else 0
    if a.cmd == "show":
        print(json.dumps(Index().flag(a.args[0]), indent=1, ensure_ascii=False))
        return 0
    if a.cmd == "search":
        for r in Index().search(" ".join(a.args)):
            print(f"{r['id']:40} refs {r['refs']:3} {'' if r['declared'] else '(undeclared) '}{r['meaning'] or ''}")
        return 0
    if a.cmd == "rename":
        r = rename(a.args[0], a.args[1], apply=a.apply)
        print(json.dumps(r, indent=1))
        return 0
    if a.cmd == "report":
        rep = report()
        out = ROOT / a.out
        out.mkdir(parents=True, exist_ok=True)
        (out / "flag_index.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
        (out / "flag_index.md").write_text(report_md(rep), encoding="utf-8")
        print(f"wrote {a.out}/flag_index.{{json,md}}: {rep['counts']}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
