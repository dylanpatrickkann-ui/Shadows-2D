#!/usr/bin/env python3
"""Phase 7C test impact analysis: which tests a change can affect, and why.

    ./shadows test --changed [--base REV] [--explain]   # select from the working tree / branch diff, then run
    ./shadows test --impact <file> [<file> ...]          # select for named files, then run
    ./shadows test --subsystem <name>                    # every test of a subsystem (tools/subsystems.json)
    python tools/test_impact.py <files...> [--json]      # selection only

Sources: the build graph (generated outputs), the subsystem map (tools/subsystems.json), the symbol index (changed
lines -> changed definitions -> tests that reference them), and file-kind rules (content, schemas, build tools, Studio,
asset tools, tests). Conservative by design: a file nothing maps, a change outside any definition in the engine, or a
change to a shared, high fan-in interface (cond, runEffects, evHook, serialize, reset, enter, step, draw, loadAtlas, the
asset manager core) adds the broad suites (engine regression + integration). Targeted runs speed up development;
`./shadows test --full` remains the pre-merge gate.
"""
import json
import re
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
PY = sys.executable
SHARED_INTERFACES = {"cond", "runEffects", "evHook", "serialize", "migrate", "reset", "enter", "step", "draw", "loop", "loadAtlas",
                     "AM.request", "AM.start", "AM.release", "AM.evict", "AM.enterRoom", "AM.roomNeeds", "begin", "buildLevel", "questHost"}
FANIN_BROAD = 60      # callers above this make a definition a shared interface
# test id -> runnable command (suites by name run through ./shadows test --only)
CMD = {
    "regression": [PY, "tests/regression/harness.py", "run"],
    "phase6": [PY, "tests/integration/test_phase6_integration.py", "--no-studio"],
    "phase7a": [PY, "tests/integration/test_phase7a.py"],
    "phase7b": [PY, "tests/perf/test_phase7b.py"],
    "phase7b_quick": [PY, "tests/perf/test_phase7b.py", "--quick"],
    "phase7c": [PY, "tests/integration/test_phase7c.py"],
    "phase7c_quick": [PY, "tests/integration/test_phase7c.py", "--quick"],
    "validate": [PY, "tools/validate.py"],
    "validator": [PY, "tests/validator/test_v4_rules.py"],
    "camera_bounds": [PY, "tests/validator/test_camera_painted_bounds.py"],
    "ai_context": [PY, "tests/ai_context/test_build_ai_context.py"],
    "editor_server": [PY, "-m", "unittest", "discover", "-s", "tools/room_editor", "-p", "test_*server.py"],
    "pipeline": [PY, "-m", "unittest", "discover", "-s", "tests/pipeline", "-p", "test_*.py"],
    "charfx": [PY, "tests/charfx/test_charfx.py"],
    "cinefx": [PY, "tests/cinefx/test_cinefx.py"],
    "narrative": [PY, "tests/narrative/test_narrative.py"],
    "questfx": [PY, "tests/questfx/test_questfx.py"],
    "questfx_node": ["node", "tests/questfx/questfx_node.cjs"],
    "campaign": [PY, "tests/campaign/test_campaign.py"],
    "phase7_node": ["node", "tests/phase7/shared_modules_node.cjs"],
    "assetfx_node": ["node", "tests/phase7/assetfx_node.cjs"],
    "render_room": [PY, "tests/render_room/test_render_room.py"],
    "fog": [PY, "tests/fog/test_fog.py"],
    "studio_e2e": [PY, "tools/room_editor/test_studio_e2e.py"],
    "campaign_e2e": [PY, "tools/room_editor/test_campaign_e2e.py"],
    "dialogue_e2e": [PY, "tools/room_editor/test_dialogue_e2e.py"],
    "director_e2e": [PY, "tools/room_editor/test_director_e2e.py"],
    "quest_e2e": [PY, "tools/room_editor/test_quest_e2e.py"],
    "workbench_e2e": [PY, "tools/room_editor/test_workbench_e2e.py"],
    "editor_e2e": [PY, "tools/room_editor/test_editor_e2e.py"],
    "room_graph": [PY, "-c", "import sys,subprocess,pathlib;sys.exit(max([subprocess.call([sys.executable,'tools/room_graph.py',p.parent.name],stdout=subprocess.DEVNULL) for p in pathlib.Path('content/levels').glob('*/*.level.json') if not p.parent.name.startswith('_')]))"],
}
BROAD = ["regression", "phase6", "phase7a"]
STUDIO_MODULE_E2E = {"modules/campaign.js": "campaign_e2e", "modules/playtest": "campaign_e2e", "modules/dialogue": "dialogue_e2e", "modules/cinematics": "director_e2e",
                     "modules/quest": "quest_e2e", "modules/world": "quest_e2e", "modules/animation": "workbench_e2e", "bridge.js": "campaign_e2e"}
GENERATED = {"engine/prototype/index.html": ["regression"], "art/atlases/prototype/atlas_trim.json": ["phase7b_quick", "regression"],
             "content/generated_ledger.json": ["pipeline", "validate"]}
# test file -> the test id that runs it
FILE_TO_TEST = [("tests/regression/*.js", "regression"), ("tests/regression/*.py", "regression"), ("tests/integration/phase6_*", "phase6"),
                ("tests/integration/test_phase6_integration.py", "phase6"), ("tests/integration/phase7a_*", "phase7a"), ("tests/integration/test_phase7a.py", "phase7a"),
                ("tests/integration/*phase7c*", "phase7c"), ("tests/fixtures/states/*", "phase7c"), ("tests/fixtures/catalog.json", "phase7c_quick"), ("tests/fixtures/*", "phase7a"), ("tests/perf/*", "phase7b"), ("tests/phase7/assetfx_node.cjs", "assetfx_node"), ("tests/phase7/*", "phase7_node"), ("tests/questfx/*.py", "questfx"),
                ("tests/questfx/*.cjs", "questfx_node"), ("tests/questfx/vectors.json", "questfx"), ("tests/charfx/*", "charfx"), ("tests/cinefx/*", "cinefx"),
                ("tests/narrative/*", "narrative"), ("tests/campaign/*", "campaign"), ("tests/pipeline/*", "pipeline"), ("tests/ai_context/*", "ai_context"),
                ("tests/validator/test_v4_rules.py", "validator"), ("tests/validator/test_camera_painted_bounds.py", "camera_bounds"), ("tests/render_room/*", "render_room"),
                ("tests/fog/*", "fog"), ("tools/room_editor/test_studio_e2e.py", "studio_e2e"), ("tools/room_editor/test_campaign_e2e.py", "campaign_e2e"),
                ("tools/room_editor/test_dialogue_e2e.py", "dialogue_e2e"), ("tools/room_editor/test_director_e2e.py", "director_e2e"), ("tools/room_editor/test_quest_e2e.py", "quest_e2e"),
                ("tools/room_editor/test_workbench_e2e.py", "workbench_e2e"), ("tools/room_editor/test_editor_e2e.py", "editor_e2e"),
                ("tools/room_editor/test_*server.py", "editor_server"), ("tests/integration/*", "phase6")]
SUITE_TO_TEST = {"validate": "validate", "validator rules": "validator", "painted camera bounds": "camera_bounds", "ai context": "ai_context", "editor server": "editor_server",
                 "pipeline (build graph, art, QC, handoffs, audit)": "pipeline", "character framework": "charfx", "cinematic director": "cinefx",
                 "narrative (dialogue, flags, conformance)": "narrative", "quests and world authoring": "questfx", "campaign, progression, AI router": "campaign",
                 "phase 7 shared runtime modules (wallets, encounters, followers, quest additions; node)": "phase7_node",
                 "asset manager core (AssetFX extraction; node)": "assetfx_node",
                 "phase 7C engineering (symbols, test impact, change impact, packs, router, fixtures)": "phase7c_quick",
                 "phase 7B units (budgets, atlas audit, trim bounds, profiler aggregation)": "phase7b_quick", "room graph (all levels)": "room_graph"}


def test_of_file(rel):
    for pat, t in FILE_TO_TEST:
        if fnmatch(rel, pat):
            return t
    return None


def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def changed_files(base=None):
    base = base or (git("merge-base", "HEAD", "origin/main").strip() or "HEAD")
    files = set(git("diff", "--name-only", base).split()) | set(git("ls-files", "--others", "--exclude-standard").split())
    return sorted(f for f in files if f and not f.startswith(("build/", "ai_context/"))), base


def changed_lines(rel, base):
    """Changed line numbers of `rel` in the new version (from a zero-context diff); None = whole file (new / unknown)."""
    d = git("diff", "-U0", base, "--", rel)
    if not d:
        return None
    out = set()
    for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", d, re.M):
        a, n = int(m.group(1)), int(m.group(2) or 1)
        out.update(range(a, a + max(n, 1)))
    return out


def subsystems():
    return json.loads((ROOT / "tools/subsystems.json").read_text())


def _owns(s, rel):
    return any(rel == f or rel.startswith(f.rstrip("/") + "/") for f in s.get("files", []))


def impact(files, base=None, lines=None):
    """{tests: [{id, command, why: [..]}], conservative, unknown, subsystems, symbols}"""
    S = subsystems()["subsystems"]
    sel, unknown, subs, syms = {}, [], set(), set()

    def add(t, why):
        if t:
            sel.setdefault(t, []).append(why)
    idx = None
    for rel in files:
        mapped = False
        tt = test_of_file(rel)
        if tt:
            add(tt, f"{rel} is part of this test"); mapped = True
        for sid, s in S.items():
            if _owns(s, rel):
                subs.add(sid); mapped = True
                for q in s.get("quick", []):
                    add(SUITE_TO_TEST.get(q), f"{rel} belongs to subsystem {sid}")
                for t in s.get("tests", []):
                    add(test_of_file(t), f"{rel} belongs to subsystem {sid} ({t})")
        if (rel.endswith((".js", ".py")) or rel == "engine/prototype/index.code.html") and rel.startswith(("engine/", "tools/")):
            import symbols as Y
            idx = idx or Y.load()
            ch = (lines or {}).get(rel) if lines else changed_lines(rel, base) if base else None
            defs = [d for d in idx["definitions"] if d["file"] == rel]
            hit = [d for d in defs if ch is None or any(d["line"] <= x <= d.get("end", d["line"]) for x in ch)]
            if rel == "engine/prototype/index.code.html" and ch and len(hit) < 1:
                add("regression", f"{rel}: change outside any indexed definition (top-level code) → conservative"); unknown.append(rel)
            for d in hit if ch is not None else []:
                syms.add(d["name"])
                if d.get("subsystem"):
                    subs.add(d["subsystem"])
                    for q in S[d["subsystem"]].get("quick", []):
                        add(SUITE_TO_TEST.get(q), f"{d['name']} ({d['file']}:{d['line']}) is in subsystem {d['subsystem']}")
                    for t in S[d["subsystem"]].get("tests", []):
                        add(test_of_file(t), f"{d['name']} is in subsystem {d['subsystem']} ({t})")
                for t in Y.tests_for(idx, d["name"]):
                    add(test_of_file(t), f"{t} references {d['name']}")
                fan = len(Y.callers(idx, d["name"]))
                if len(d["name"]) > 2 and (d["name"] in SHARED_INTERFACES or fan > FANIN_BROAD):
                    for b in BROAD:
                        add(b, f"{d['name']} is a shared interface ({fan} references) → broad tests")
            if hit:
                mapped = True
            if rel == "engine/prototype/index.code.html" or rel.startswith("engine/shared/"):
                add("regression", f"{rel}: engine code (the engine regression suite covers every level)")
                mapped = True
        if rel.startswith("content/"):
            mapped = True
            add("validate", f"{rel}: content (validation must print OK)")
            if "/levels/" in rel:
                lvl = rel.split("/")[2]
                add("room_graph", f"{rel}: level rooms")
                add("regression", f"{rel}: the engine page injects level data ({lvl})")
                if "/dialogue/" in rel:
                    add("narrative", f"{rel}: dialogue"); add("campaign", f"{rel}: dialogue feeds campaign continuity")
                if "/cinematics/" in rel or "/events/" in rel:
                    add("cinefx", f"{rel}: cinematic / event")
            if rel.startswith("content/quests/"):
                add("questfx", f"{rel}: quest master"); add("campaign", f"{rel}: quest affects progression")
            if rel.startswith(("content/characters/", "content/abilities/", "content/trees/", "content/classes/", "content/rules/")):
                add("validator", f"{rel}: mechanics data"); add("regression", f"{rel}: v4 acceptance probes read it"); add("phase7a", f"{rel}: ability gates / wallets")
            if rel.startswith(("content/costumes/", "content/actions/", "content/paired_actions/", "content/attachments/")):
                add("charfx", f"{rel}: character framework data")
            if rel == "content/flags.json":
                add("narrative", "flags.json: flag index"); add("campaign", "flags.json: continuity")
        elif rel == "tools/schemas.py":
            mapped = True
            add("validator", "schemas changed"); add("validate", "schemas changed")
        elif rel.startswith("art/atlases/"):
            mapped = True
            add("regression", f"{rel}: runtime atlas"); add("render_room", f"{rel}: the Pillow renderer cuts atlases"); add("phase7b_quick", f"{rel}: trim bounds must be regenerated")
        elif rel.startswith("tools/room_editor/"):
            mapped = True
            add("editor_server", f"{rel}: Studio"); add("studio_e2e", f"{rel}: Studio end to end")
            for key, t in STUDIO_MODULE_E2E.items():   # a Studio panel has its own end-to-end suite
                if key in rel:
                    add(t, f"{rel}: its Studio panel's end-to-end suite")
        elif rel.startswith(("tools/art_", "tools/build_board_atlas", "tools/cut_", "tools/roomrender/", "tools/render_room")):
            mapped = True
            add("pipeline", f"{rel}: art pipeline"); add("render_room", f"{rel}: renderer / cutting")
        elif rel.startswith("design/") and rel.endswith(".md"):
            mapped = True
            if rel == "design/rules/content-format.md":
                add("ai_context", "content-format.md documents engine capabilities")
            elif rel.startswith("design/rules/"):
                add("ai_context", f"{rel}: rule docs feed the AI context and the subsystem packs")
        elif rel in ("CLAUDE.md", "README.md", "START_HERE.md") or rel.startswith(("design/infrastructure/", "design/handoffs/")):
            mapped = True
            add("ai_context", f"{rel}: AI context inputs")
            if rel.startswith("design/handoffs/"):
                add("pipeline", f"{rel}: handoff validation")
        if not mapped and rel in GENERATED:
            mapped = True
            for t in GENERATED[rel]:
                add(t, f"{rel} is generated (rebuilt from its sources; tests of its target)")
        if not mapped:
            unknown.append(rel)
    conservative = bool(unknown)
    if conservative:
        for t in BROAD + ["validate", "pipeline"]:
            add(t, "unmapped change (" + ", ".join(unknown[:3]) + ("…" if len(unknown) > 3 else "") + ") → conservative fallback")
    timing = {}
    tr = ROOT / "build/reports/test_report.json"
    if tr.is_file():
        for r in json.loads(tr.read_text()).get("suites", []):
            t = SUITE_TO_TEST.get(r["suite"])
            if t:
                timing[t] = r.get("seconds")
    show = lambda c: " ".join(["python" if x == PY else x for x in c])
    tests = [{"id": t, "command": show(CMD[t]), "why": sorted(set(w))[:6], "reasons": len(set(w)), "seconds": timing.get(t)} for t, w in sel.items() if t in CMD]
    order = {t: i for i, t in enumerate(CMD)}
    tests.sort(key=lambda x: order.get(x["id"], 99))
    return {"files": files, "tests": tests, "conservative": conservative, "unknown": unknown, "subsystems": sorted(subs), "symbols": sorted(syms)[:60]}


def for_subsystem(sid):
    S = subsystems()["subsystems"]
    if sid not in S:
        raise SystemExit(f"unknown subsystem {sid}: {', '.join(S)}")
    s = S[sid]
    sel = {}
    for q in s.get("quick", []):
        t = SUITE_TO_TEST.get(q)
        if t:
            sel.setdefault(t, []).append(f"quick suite of {sid}")
    for t in s.get("tests", []):
        tid = test_of_file(t)
        if tid:
            sel.setdefault(tid, []).append(f"{t} exercises {sid}")
    return {"files": [], "subsystems": [sid], "conservative": False, "unknown": [], "symbols": [],
            "tests": [{"id": t, "command": " ".join(["python" if x == PY else x for x in CMD[t]]), "why": w, "reasons": len(w)} for t, w in sel.items() if t in CMD]}


def text(r):
    L = [f"{len(r['tests'])} test command(s) for {len(r['files'])} changed file(s)" + (" — CONSERVATIVE: " + ", ".join(r["unknown"][:4]) if r["conservative"] else "")]
    if r["subsystems"]:
        L.append("subsystems: " + ", ".join(r["subsystems"]))
    for t in r["tests"]:
        L.append(f"- {t['id']}: {t['command']}" + (f"  (~{t['seconds']}s)" if t.get("seconds") else ""))
        for w in t["why"][:3]:
            L.append(f"    · {w}")
    return "\n".join(L)


def main(argv):
    js = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    if argv and argv[0] == "--subsystem":
        r = for_subsystem(argv[1])
    elif argv and argv[0] != "--changed":
        r = impact(argv)
    else:
        base = argv[argv.index("--base") + 1] if "--base" in argv else None
        files, base = changed_files(base)
        r = impact(files, base)
    print(json.dumps(r, indent=1) if js else text(r))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
