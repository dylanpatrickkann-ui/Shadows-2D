#!/usr/bin/env python3
"""Phase 7C change-impact report: the consequences of a proposed or completed change, short enough for an AI session.

    ./shadows impact [--base REV]            # the branch / working-tree diff
    ./shadows impact --files a b ...         # a proposed change (files you intend to touch)
    options: --detail (everything) --json

Reports: modified authoritative files; generated outputs that will change (build graph); engine subsystems and
definitions touched (symbol index); dependent content (quests, dialogues, levels that name a changed id); approved
constraints for the levels and subsystems involved; rebuild targets; required tests (tools/test_impact.py); migration
requirements (save format, removed ids or flags, schema changes); AI context packs to refresh; unresolved author
decisions touching the change. Facts only, from the repository's own registries.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
SAVE_SYMBOLS = {"serialize", "migrate", "migrateArts", "saveGame", "loadGame", "reset", "MIGRATIONS", "SAVE_KEY"}


def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def report(files=None, base=None):
    import build_graph as BG
    import test_impact as TI
    if files is None:
        files, base = TI.changed_files(base)
    status = {}
    if base:
        for line in git("diff", "--name-status", base).splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                status[parts[-1]] = parts[0][0]
    G = BG.Graph(ROOT, log=lambda *a, **k: None)
    gen_outputs = set()
    for t in G.T.values():
        for o in t.outputs:
            gen_outputs.add(o)
    authoritative = [f for f in files if f not in gen_outputs and not f.startswith(("build/", "ai_context/"))]
    generated_touched = [f for f in files if f in gen_outputs]
    targets, outputs = [], []
    for name, t in G.T.items():
        ins = set(BG.match(authoritative, [p for p in t.inputs if p != "@engine_assets"]) + BG.match(authoritative, t.tools))
        if "@engine_assets" in t.inputs:
            ins |= {f for f in authoritative if f.startswith("art/")}
        if ins:
            targets.append({"target": name, "kind": t.kind, "because": sorted(ins)[:4]})
            outputs += t.outputs
    ti = TI.impact(files, base)
    # dependent content: ids of changed content masters, searched in quests / dialogues / levels
    ids = {}
    for f in authoritative:
        m = re.match(r"content/.*/([a-z0-9_]+)\.(quest|dialogue|item|char|level|cinematic|event)\.json$", f)
        if m:
            ids[m.group(1)] = m.group(2)
    dependents = {}
    if ids:
        for p in list((ROOT / "content").rglob("*.json")):
            rel = str(p.relative_to(ROOT))
            if rel in authoritative or "/_" in rel:
                continue
            txt = p.read_text(encoding="utf-8", errors="replace")
            for i, kind in ids.items():
                if f'"{i}"' in txt:
                    dependents.setdefault(i, []).append(rel)
    levels = sorted({f.split("/")[2] for f in authoritative if f.startswith("content/levels/") and len(f.split("/")) > 3})
    chars = sorted({Path(f).name.split(".")[0] for f in authoritative if f.startswith("content/characters/")})
    # constraints and decisions
    import narrcore as N
    import narrative_context as NC
    ctx = N.Ctx()
    constraints, decisions = set(), []
    for lv in levels or [None]:
        rules, dec = NC._constraints(ctx, lv)
        for r in rules:
            if not lv or True:
                constraints.add(f"[{r['tag']}] {r['id']} ({r['source']})")
        for d in dec:
            lvls = (d.get("affects") or {}).get("levels") or []
            if not levels or (set(lvls) & set(levels)) or not lvls:
                decisions.append(f"{d['id']}: {d['question']}" + (" (THIS CHANGE'S LEVEL)" if set(lvls) & set(levels) else ""))
    S = json.loads((ROOT / "tools/subsystems.json").read_text())["subsystems"]
    for sid in ti["subsystems"]:
        for c in S.get(sid, {}).get("constraints", []):
            constraints.add(f"{sid}: {c}")
    # decisions.md mentions (A-numbers) in subsystem limitations / constraints (e.g. A10 for animation)
    for sid in ti["subsystems"]:
        for txt in S.get(sid, {}).get("constraints", []) + S.get(sid, {}).get("limitations", []):
            for a in re.findall(r"\bA\d+\b", txt):
                decisions.append(f"{a} (design/gdd/decisions.md): referenced by subsystem {sid}")
    # migrations
    mig = []
    touched_syms = set(ti["symbols"])
    if touched_syms & SAVE_SYMBOLS or any("MIGRATIONS" in s for s in touched_syms):
        mig.append("save format code changed (" + ", ".join(sorted(touched_syms & SAVE_SYMBOLS)) + "): bump content/campaigns save_version and add a MIGRATIONS entry if saved fields change")
    if "content/campaigns/book_one.campaign.json" in authoritative and re.search(r'save_version', git("diff", base or "HEAD", "--", "content/campaigns/book_one.campaign.json")):
        mig.append("save_version changed: the engine must migrate older saves (MIGRATIONS)")
    removed = [f for f, s in status.items() if s == "D" and f.startswith("content/")]
    if removed:
        mig.append(f"{len(removed)} content master(s) removed: saves, flags and references may name them ({', '.join(removed[:3])})")
    if "content/flags.json" in authoritative and base:
        d = git("diff", "-U0", base, "--", "content/flags.json")
        gone = re.findall(r'^-\s*"id": "([^"]+)"', d, re.M)
        if gone:
            mig.append(f"flags removed from flags.json: {', '.join(gone[:5])} (saved games may hold them)")
    if "tools/schemas.py" in authoritative:
        mig.append("schema changed: every existing master must still validate (python tools/validate.py)")
    # AI context packs
    packs = [f"ai_context/scenes/{lv}.md" for lv in levels] + [f"ai_context/characters/{c}.md" for c in chars] + [f"ai_context/engine/{s}.md" for s in ti["subsystems"]]
    if any(f.startswith(("design/rules/", "tools/task_routes.json", "CLAUDE.md")) for f in authoritative):
        packs.append("task briefings (tools/task_router.py) quote design/rules excerpts")
    out = {"format": "shadows2d.change_impact/1", "base": base, "files": len(files), "authoritative": authoritative, "generated_touched": generated_touched,
           "rebuild_targets": targets, "generated_outputs": sorted(set(outputs)), "subsystems": ti["subsystems"], "definitions": ti["symbols"],
           "dependent_content": dependents, "levels": levels, "characters": chars, "constraints": sorted(constraints), "tests": ti["tests"],
           "conservative_testing": ti["conservative"], "migrations": mig, "ai_context": sorted(set(packs)), "decisions": sorted(set(decisions))}
    return out


def summary(r):
    L = [f"Change impact ({r['files']} file(s){', base ' + r['base'][:9] if r.get('base') else ''})",
         f"- authoritative: {len(r['authoritative'])}" + (f" ({', '.join(r['authoritative'][:5])}{'…' if len(r['authoritative']) > 5 else ''})" if r["authoritative"] else ""),
         f"- rebuild: {', '.join(t['target'] for t in r['rebuild_targets']) or 'nothing'}",
         f"- subsystems: {', '.join(r['subsystems']) or 'none'}" + (f"; definitions: {', '.join(r['definitions'][:8])}{'…' if len(r['definitions']) > 8 else ''}" if r["definitions"] else ""),
         f"- dependent content: " + ("; ".join(f"{i} ← {len(v)} file(s)" for i, v in r["dependent_content"].items()) or "none found"),
         f"- levels: {', '.join(r['levels']) or 'none'}; characters: {', '.join(r['characters']) or 'none'}",
         f"- tests ({len(r['tests'])}{', conservative' if r['conservative_testing'] else ''}): " + ", ".join(t["id"] for t in r["tests"]),
         f"- migrations: " + ("; ".join(r["migrations"]) or "none detected"),
         f"- AI context to refresh: " + (", ".join(r["ai_context"][:6]) or "none"),
         f"- open decisions: " + ("; ".join(r["decisions"][:4]) or "none") + (f" (+{len(r['decisions']) - 4})" if len(r["decisions"]) > 4 else ""),
         f"- constraints: {len(r['constraints'])} (use --detail)"]
    return "\n".join(L)


def main(argv):
    js, detail = "--json" in argv, "--detail" in argv
    base = argv[argv.index("--base") + 1] if "--base" in argv else None
    files = None
    if "--files" in argv:
        files = [a for a in argv[argv.index("--files") + 1:] if not a.startswith("--")]
    r = report(files, base)
    if js:
        print(json.dumps(r, indent=1))
    else:
        print(summary(r))
        if detail:
            print("\nConstraints:\n" + "\n".join(f"  {c}" for c in r["constraints"]))
            print("\nTests:\n" + "\n".join(f"  {t['id']}: {t['command']}  — {t['why'][0]}" for t in r["tests"]))
            print("\nGenerated outputs:\n" + "\n".join(f"  {o}" for o in r["generated_outputs"]))
            print("\nDependent content:\n" + "\n".join(f"  {i}: {', '.join(v[:6])}" for i, v in r["dependent_content"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
