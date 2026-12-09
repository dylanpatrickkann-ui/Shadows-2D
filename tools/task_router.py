#!/usr/bin/env python3
"""Deterministic AI task router (Infrastructure Phase 6C): a short, task-specific briefing instead of a repository walk.

    python tools/task_router.py context --type quest --id arkham_last_mile [--json]
    python tools/task_router.py types
    python tools/task_router.py measure [--json]     briefing size vs. the manual context-gathering workflow

No LLM, API, vector database or service: a routing table (tools/task_routes.json), the AI-context pipeline's derived
registries (tools/narrative_context.py, flag index, quest / dialogue / world findings) and section excerpts of the rule
documents. Output: authoritative files, applicable project rules, schemas, reusable capabilities, related examples,
dependencies, CLI commands, required tests, deliverables, known open decisions and files that must not be modified.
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
ROUTES = ROOT / "tools" / "task_routes.json"
EXCERPT_CHARS = 1400


def routes():
    return N.jload(ROUTES)


def section(path, heading, root=ROOT, limit=EXCERPT_CHARS):
    """The text under one markdown heading (until the next heading of the same or higher level), trimmed."""
    p = root / path
    if not p.is_file():
        return None
    lines = p.read_text(encoding="utf-8").splitlines()
    start, level = None, None
    for i, l in enumerate(lines):
        m = re.match(r"^(#+)\s+(.*)$", l)
        if m and (heading is None or m.group(2).strip().lower().startswith(heading.lower())):
            start, level = i, len(m.group(1))
            break
    if start is None:
        return None
    out = []
    for l in lines[start + 1:]:
        m = re.match(r"^(#+)\s", l)
        if m and len(m.group(1)) <= level:
            break
        out.append(l)
    txt = "\n".join(out).strip()
    return txt if len(txt) <= limit else txt[:limit].rsplit("\n", 1)[0] + "\n…(truncated: read the section for the rest)"


def _fill(s, v):
    return re.sub(r"\{(\w+)\}", lambda m: str(v.get(m.group(1), m.group(0))), s)


def _vars(kind, oid, ctx):
    v = {"id": oid or ""}
    if kind == "dialogue" and oid in ctx.dialogues:
        v["dialogue_path"] = ctx.rel(ctx.dialogue_paths[oid])
        v["level"] = ctx.dialogue_level.get(oid) or ""
    if kind == "quest" and oid in ctx.quests:
        v["quest_path"] = ctx.rel(ctx.quest_paths[oid])
        v["level"] = ((ctx.quests[oid].get("scope") or {}).get("level")) or ""
    if kind in ("encounter", "room_layout", "exploration") and oid:
        lid, _, rid = oid.partition("/")
        v["level"], v["room"] = lid, rid
    if kind == "cinematic" and oid in ctx.cinematics:
        v["cinematic_path"] = ctx.rel(ctx.cinematic_paths[oid])
    if kind == "bug" and oid in ctx.level_paths:
        v["level"] = oid
    if kind == "cinematic" and oid in ctx.cinematics:
        v["level"] = ctx.rel(ctx.cinematic_paths[oid]).split("/")[2] if ctx.rel(ctx.cinematic_paths[oid]).startswith("content/levels/") else ""
    if v.get("level") in ctx.level_paths:
        v["level_path"] = ctx.rel(ctx.level_paths[v["level"]])
    return v


def specifics(kind, oid, ctx):
    """Dependencies, findings and open decisions for this id, from the derived registries (compact)."""
    import narrative_context as NC
    out = {}
    try:
        if kind in ("dialogue", "quest", "campaign", "hub") or (kind in ("encounter", "room_layout", "exploration") and oid and "/" in oid):
            pkg = NC.package("encounter" if kind in ("room_layout", "exploration") else kind, oid or "all", ctx)
            out["dependencies"] = {"flags": {f: {"set_by": len(x["set_by"]), "checked_by": len(x["checked_by"]), "declared": x["declared"]} for f, x in pkg["flags"].items()},
                                   "rooms": pkg["rooms"], "cinematics": pkg["cinematics"], "characters": pkg["ids"]["characters"]}
            out["findings"] = [f"{f['severity']} [{f['code']}] {f['msg']}" for f in pkg["findings"]][:12]
            out["missing"] = pkg["missing"]
            out["open_decisions"] = [f"{d['id']}: {d['question']}" for d in pkg["open_decisions"]]
            out["constraints"] = [f"[{r['tag']}] {r['id']} ({r['source']})" for r in pkg["constraints"]][:10]
    except Exception as e:   # unknown id etc.: the generic briefing still helps
        out["note"] = f"no id-specific context: {e}"
    # Every briefing names the open author decisions and the approved continuity constraints (a handful of lines), so no
    # task type loses them to save context; decisions that affect this task's own level are marked.
    if "open_decisions" not in out or "constraints" not in out:
        try:
            level = _vars(kind, oid, ctx).get("level") or None
            rules, dec = NC._constraints(ctx, level)
            def mark(d):
                lv = (d.get("affects") or {}).get("levels") or []
                return ("THIS LEVEL: " if level and level in lv else "") + f"{d['id']}: {d['question']}"
            out.setdefault("open_decisions", sorted((mark(d) for d in dec), key=lambda x: not x.startswith("THIS LEVEL")))
            out.setdefault("constraints", [f"[{r['tag']}] {r['id']} ({r['source']})" for r in rules][:10])
            if level and "dependencies" not in out:
                quests = sorted(q for q, d in ctx.quests.items() if (d.get("scope") or {}).get("level") == level)
                cines = sorted(c for c, p in ctx.cinematic_paths.items() if f"/levels/{level}/" in str(p))
                out["dependencies"] = {"level": level, "quests": quests, "cinematics": cines}
        except Exception as e:
            out.setdefault("note", f"no decision context: {e}")
    return out


def briefing(kind, oid=None, ctx=None):
    ctx = ctx or N.Ctx()
    R = routes()
    if kind not in R["types"]:
        raise SystemExit(f"--type is one of {', '.join(R['types'])}")
    T, C = R["types"][kind], R["common"]
    v = _vars(kind, oid, ctx)
    files = [_fill(f, v) for f in T.get("files", [])]
    files = [f for f in files if "{" not in f]
    rule_refs = T.get("rules", []) + C.get("rules", [])
    excerpts = {}
    for ref in rule_refs:
        path, _, head = ref.partition("#")
        txt = section(path, head or None, ctx.root)
        if txt:
            excerpts[ref] = txt
    b = {"format": "shadows2d.task_briefing/1", "type": kind, "id": oid, "title": T.get("title"),
         "authoritative_files": files, "project_rules": C.get("project_rules", []), "rule_excerpts": excerpts,
         "schemas": T.get("schemas", []), "capabilities": T.get("capabilities", []), "examples": T.get("examples", []),
         "commands": [_fill(c, v) for c in T.get("commands", [])], "tests": [_fill(t, v) for t in T.get("tests", [])],
         "deliverables": T.get("deliverables", []), "never_modify": C.get("never_modify", []) + T.get("never_modify", []),
         **specifics(kind, oid, ctx)}
    return b


def text(b):
    out = [f"# Task briefing: {b['title']} ({b['type']}{' · ' + b['id'] if b.get('id') else ''})", ""]

    def block(title, items):
        if items:
            out.append(f"## {title}")
            out.extend(f"- {x}" for x in items)
            out.append("")
    block("Authoritative files", b["authoritative_files"])
    block("Project rules", b["project_rules"])
    block("Schemas", b["schemas"])
    block("Reusable capabilities", b["capabilities"])
    block("Examples", b["examples"])
    d = b.get("dependencies") or {}
    if d:
        out.append("## Dependencies")
        if d.get("flags"):
            out.append("- flags: " + ", ".join(f"{f}{'' if x['declared'] else ' (undeclared)'} (set {x['set_by']}, read {x['checked_by']})" for f, x in d["flags"].items()))
        if d.get("level"):
            out.append(f"- level: {d['level']}")
        for k in ("rooms", "quests", "cinematics", "characters"):
            if d.get(k):
                out.append(f"- {k}: " + ", ".join(json.dumps(x) if isinstance(x, dict) else str(x) for x in d[k]))
        out.append("")
    block("Current findings", b.get("findings"))
    block("Missing requirements", b.get("missing"))
    block("Approved constraints", b.get("constraints"))
    block("Known open decisions (do not resolve)", b.get("open_decisions"))
    block("Commands", b["commands"])
    block("Required tests", b["tests"])
    block("Expected deliverables", b["deliverables"])
    block("Do not modify", b["never_modify"])
    if b["rule_excerpts"]:
        out.append("## Rule excerpts")
        for ref, txt in b["rule_excerpts"].items():
            out += [f"### {ref}", txt, ""]
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- measurement
MANUAL = {   # what an assistant reads without the router for each representative task (whole documents + masters)
    "dialogue": ["CLAUDE.md", "README.md", "design/rules/content-format.md", "design/rules/narrative.md", "design/rules/cinematics.md", "content/flags.json", "{dialogue_path}", "{level_path}"],
    "quest": ["CLAUDE.md", "README.md", "design/rules/content-format.md", "design/rules/narrative.md", "design/rules/book-one-quest-items.md", "content/flags.json", "{quest_path}", "{level_path}"],
    "encounter": ["CLAUDE.md", "README.md", "design/rules/enemy-ai.md", "design/rules/content-format.md", "design/bestiary/enemy_catalog.json", "{level_path}"],
    "campaign": ["CLAUDE.md", "README.md", "design/gdd/README.md", "design/gdd/campaign_map.md", "design/gdd/decisions.md", "design/book_one_campaign_roadmap.md", "content/campaigns/book_one.campaign.json"],
    "room_layout": ["CLAUDE.md", "README.md", "design/rules/content-format.md", "design/rules/render-scale.md", "tools/room_editor/README.md", "{level_path}"],
    "exploration": ["CLAUDE.md", "README.md", "design/rules/content-format.md", "design/rules/narrative.md", "design/rules/book-one-environmental-interactions.md", "design/rules/utilities-alpha.md", "{level_path}"],
    "cinematic": ["CLAUDE.md", "README.md", "design/rules/cinematics.md", "design/rules/character-appearance.md", "engine/shared/cine_vocabulary.json", "{cinematic_path}"],
    "character_art": ["CLAUDE.md", "README.md", "art/README.md", "design/rules/character-appearance.md", "design/rules/content-format.md"],
    "art_integration": ["CLAUDE.md", "README.md", "art/README.md", "design/infrastructure/art_packages.md", "design/rules/asset-loading.md"],
    "bug": ["CLAUDE.md", "README.md", "design/rules/content-format.md", "design/rules/asset-loading.md", "{level_path}"],
    "engine_mechanic": ["CLAUDE.md", "README.md", "design/rules/content-format.md", "design/rules/render-scale.md", "design/rules/asset-loading.md", "design/rules/narrative.md"],
    "infrastructure": ["CLAUDE.md", "README.md", "design/infrastructure/production_pipeline.md", "design/infrastructure/handoffs.md"],
}
SAMPLES = [("dialogue", "arkham_kit_dialogue"), ("quest", "arkham_last_mile"), ("encounter", "test_enemy_ai/ai_yard"), ("campaign", "all"),
           ("room_layout", "level3_arkham_park/boulevard"), ("exploration", "test_utilities/utility_yard"), ("cinematic", "prologue_rooftop_sit"),
           ("character_art", "evan"), ("art_integration", "haven_cast"), ("bug", "level6_infiltration"), ("engine_mechanic", "follower"),
           ("infrastructure", "build_graph")]


def measure(ctx=None):
    ctx = ctx or N.Ctx()
    rows = []
    for kind, oid in SAMPLES:
        b = text(briefing(kind, oid, ctx))
        v = _vars(kind, oid, ctx)
        manual = 0
        for f in MANUAL[kind]:
            p = ctx.root / _fill(f, v)
            if p.is_file():
                manual += p.stat().st_size
        rows.append({"type": kind, "id": oid, "briefing_bytes": len(b.encode("utf-8")), "manual_bytes": manual,
                     "ratio": round(len(b.encode("utf-8")) / manual, 3) if manual else None, "approx_tokens": len(b) // 4, "manual_tokens": manual // 4})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["context", "types", "measure"])
    ap.add_argument("--type")
    ap.add_argument("--id")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "types":
        for k, t in routes()["types"].items():
            print(f"{k:16} {t['title']}")
        return 0
    if a.cmd == "measure":
        rows = measure()
        if a.json:
            print(json.dumps(rows, indent=1))
        else:
            for r in rows:
                print(f"{r['type']:10} {r['id']:28} briefing {r['briefing_bytes']:7,} B (~{r['approx_tokens']:,} tokens) vs manual {r['manual_bytes']:8,} B (~{r['manual_tokens']:,} tokens): {r['ratio']:.1%}")
        return 0
    if not a.type:
        raise SystemExit("--type is required")
    b = briefing(a.type, a.id)
    print(json.dumps(b, indent=1, ensure_ascii=False) if a.json else text(b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
