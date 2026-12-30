#!/usr/bin/env python3
"""shadows: the Shadows 2D development command line (one entry point for the existing tools).

    python tools/shadows.py <command> [options]        (or ./shadows / shadows.bat in the repo root)

    doctor                    dependency and repository health checks
    status                    build state, pending art, handoffs, open engineering tasks
    build [--full|--explain|--dry-run|--list|--deps T] [targets]   incremental build (tools/build_graph.py)
    test [--full] [--only NAME]                                    automated tests (records build/reports/test_report.json)
    validate [--strict|--todos]                                    content and schema validation (tools/validate.py)
    art import PACKAGE [--approve]     validate + stage an art package (zip or folder), then promote after review
    art propose MANIFEST               crop proposals + annotated overlays for a board manifest
    art approve PACKAGE_ID --yes       promote a staged package into the canonical runtime assets
    art audit                          missing, outdated, unintegrated and duplicate art
    art review [ATLAS…] [--anim]       visual quality-control report with contact sheets (tools/art_qc.py)
    room render LEVEL ROOM [-o PNG]    whole-room render (tools/render_room.py)
    room graph LEVEL                   room connectivity and broken exits (tools/room_graph.py)
    room patch check|apply PATCH       structured room patches (tools/room_patch.py)
    context [--check|--no-previews]    AI context generation (tools/build_ai_context.py)
    gallery [render|index|status] [--levels A,B] [--force|--full]   phone-friendly screenshots by level and room (tools/visual_review.py)
    handoff new|validate|complete|list structured AI handoff / completion manifests (tools/handoff.py)
    review                             consolidated development report (build/reports/dev_report.md)
    audit storage                      repository storage audit (no changes)
    clean [--dry-run|--apply]          remove reproducible generated artifacts (dry run by default)
    studio [--port N]                  launch the room editor / studio (Animation Workbench tab included)
    characters report|check|resolve    costume / animation / portrait / action coverage and art needed (tools/charfx.py)
    cinematics check|report|compile|context|patch   cinematic / event validation, coverage, compile, AI context, patches (tools/cinefx.py)
    scene write FILE|show ID|poses WHO|orphans LEVEL   a whole scene as text: dialogue, staging, quest steps (tools/screenplay.py)
    dress LEVEL ROOM --look L --put ...         a room's look from approved kits (tools/roomkit.py)
    generate place|level|redress|check|kinds    whole rooms, settlements and levels from approved kits (tools/worldgen.py)
    dialogue check|report|text|import|scene|new|preview|find   dialogue validation, text form, templates, headless preview (tools/dialoguefx.py)
    flags check|show|search|rename|report       global flag and reference index; safe renames (tools/flagindex.py)
    quest check|report|graph|journal|types      quest validation, graphs, journal preview, objective types (tools/questfx.py)
    world check|catalog|explore|template        encounters, interactions, exploration points, quest/encounter templates (tools/worldfx.py)
    campaign check|progress|simulate|graph|report|overview   campaign model, production status, continuity, progression tests (tools/campaignfx.py)
    task context --type T --id ID [--json] | types | measure   deterministic AI task briefing (tools/task_router.py)
    narrative context KIND ID | patch FILE [--apply] | handoff KIND ID   AI context packages, structured patches (tools/narrative_context.py)

Every command accepts --json (machine-readable output on stdout) and prints its run time. Commands that change files
support --dry-run. The standalone scripts keep working unchanged; this is a thin, documented front end.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
PY = sys.executable
JSON = False


def out(obj, text=None):
    if JSON:
        print(json.dumps(obj, indent=1, default=str))
    elif text is not None:
        print(text)


def run(cmd, check=False, quiet=False, **kw):
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=quiet, text=True, **kw)
    if check and r.returncode:
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(map(str, cmd))}" + (("\n" + (r.stdout or "") + (r.stderr or ""))[-2000:] if quiet else ""))
    return r, round(time.time() - t, 2)


# ---------------------------------------------------------------- doctor
def cmd_doctor(a):
    checks = []

    def add(name, ok, detail, level="error"):
        checks.append({"check": name, "ok": bool(ok), "level": "ok" if ok else level, "detail": detail})
    add("python >= 3.10", sys.version_info >= (3, 10), platform.python_version())
    for mod, need in (("PIL", "error"), ("numpy", "error"), ("scipy", "warning"), ("jsonschema", "warning"), ("playwright", "warning")):
        try:
            m = __import__(mod)
            add(f"module {mod}", True, getattr(m, "__version__", "installed"))
        except ImportError:
            add(f"module {mod}", False, "missing: pip install " + {"PIL": "pillow"}.get(mod, mod), need)
    try:
        from PIL import features
        add("Pillow WebP support", features.check("webp"), "webp")
    except ImportError:
        pass
    chrome = os.environ.get("CHROME_EXECUTABLE") or shutil.which("google-chrome") or shutil.which("chromium")
    add("Chrome/Chromium (browser tests)", bool(chrome), chrome or "not found (regression + editor e2e tests need it)", "warning")
    add("git", bool(shutil.which("git")), shutil.which("git") or "missing")
    add("node (JS syntax checks)", bool(shutil.which("node")), shutil.which("node") or "missing", "warning")
    free = shutil.disk_usage(ROOT).free / 1e9
    add("disk space", free > 5, f"{free:.1f} GB free", "warning")
    r, _ = run(["git", "status", "--porcelain"], quiet=True)
    dirty = [l for l in (r.stdout or "").splitlines() if l.strip()]
    add("working tree", True, f"{len(dirty)} changed file(s)" if dirty else "clean")
    for f in ("content/generated_ledger.json", "ai_context/INDEX.md", "engine/prototype/index.code.html", "art/atlases/prototype/atlas_meta.json"):
        add(f"present: {f}", (ROOT / f).is_file(), f)
    r, dt = run([PY, "tools/validate.py"], quiet=True)
    add("content validation", r.returncode == 0, (r.stdout or "").strip().splitlines()[-1] if r.stdout else r.stderr[-300:])
    r, _ = run([PY, "tools/build_ai_context.py", "--check"], quiet=True)
    add("AI context up to date", r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr) else "", "warning")
    import generated_guard as G
    led = G.load_ledger()["units"]
    edited = [f"{f}#{k}" for f in sorted({k.split('#')[0] for k in led}) for k, v in G.ownership(f).items() if v["state"] == "edited"]
    add("generated units edited by hand", not edited, f"{len(edited)} (adopt or port: tools/generated_guard.py)" if edited else "none", "warning")
    bad = [c for c in checks if not c["ok"] and c["level"] == "error"]
    out({"checks": checks, "ok": not bad}, "\n".join(f"{'OK  ' if c['ok'] else ('FAIL' if c['level'] == 'error' else 'WARN')}  {c['check']}: {c['detail']}" for c in checks)
        + f"\n\n{'healthy' if not bad else f'{len(bad)} problem(s)'}")
    return 1 if bad else 0


# ---------------------------------------------------------------- build
def cmd_build(a):
    from build_graph import Graph
    g = Graph(log=(lambda *x: None) if JSON else print)
    if a.list:
        rows = g.list()
        out(rows, "\n".join(f"{r['state']:12} {'auto ' if r['auto'] else 'manual'} {r['target']:38} {r['note']}" for r in rows)); return 0
    if a.deps:
        d = g.deps(a.deps)
        out(d, json.dumps(d, indent=1)); return 0
    rep = g.build(only=a.targets or None, full=a.full, dry_run=a.dry_run, explain=a.explain, downstream=a.downstream, include_art=not a.no_art)
    if not JSON:
        for r in rep["targets"]:
            extra = f" ({r['seconds']}s)" if "seconds" in r else ""
            print(f"{r['action']:5} {r['target']:38} {r['state']:9} {r['reason']}{extra}")
            if a.explain:
                print(f"        inputs {r['inputs']} files · tools {', '.join(r['tools'])} · after {', '.join(r['after']) or '—'}\n        → {', '.join(r['outputs']) or '(check only)'}")
        if rep["manual_stale"]:
            print("\nmanual art builders with changed inputs (review, then run): " + ", ".join(rep["manual_stale"]))
        print(f"\n{'dry run: ' if a.dry_run else ''}{len(rep['built'])} target(s) built, {len(rep['failed'])} failed in {rep['seconds']}s")
    else:
        out(rep)
    return 1 if rep["failed"] else 0


# ---------------------------------------------------------------- test
SUITES = [  # name, command, quick?
    ("validate", [PY, "tools/validate.py"], True),
    ("levels and artwork register themselves", [PY, "tests/registry/test_registry.py"], True),
    ("validator rules", [PY, "tests/validator/test_v4_rules.py"], True),
    ("painted camera bounds", [PY, "tests/validator/test_camera_painted_bounds.py"], True),
    ("ai context", [PY, "tests/ai_context/test_build_ai_context.py"], True),
    ("visual review gallery", [PY, "tests/ai_context/test_visual_review.py"], True),
    ("editor server", [PY, "-m", "unittest", "discover", "-s", "tools/room_editor", "-p", "test_*server.py"], True),
    ("pipeline (build graph, art, QC, handoffs, audit)", [PY, "-m", "unittest", "discover", "-s", "tests/pipeline", "-p", "test_*.py"], True),
    ("character framework", [PY, "tests/charfx/test_charfx.py"], True),
    ("sound registry", [PY, "tests/audio/test_audiofx.py"], True),
    ("cinematic director", [PY, "tests/cinefx/test_cinefx.py"], True),
    ("screenplays and room dressing", [PY, "tests/screenplay/test_screenplay.py"], True),
    ("world generator", [PY, "tests/worldgen/test_worldgen.py"], True),
    ("narrative (dialogue, flags, conformance)", [PY, "tests/narrative/test_narrative.py"], True),
    ("quests and world authoring", [PY, "tests/questfx/test_questfx.py"], True),
    ("Act II pure modules", ["node", "tests/act2/act2_modules_node.cjs"], True),
    ("campaign, progression, AI router", [PY, "tests/campaign/test_campaign.py"], True),   # compiler, templates, validation, patches, context packages   # conformance vectors (Python + engine runtime in node)
    ("room graph (all levels)", [PY, "-c", "import sys,subprocess,pathlib;sys.exit(max([subprocess.call([sys.executable,'tools/room_graph.py',p.parent.name],stdout=subprocess.DEVNULL) for p in pathlib.Path('content/levels').glob('*/*.level.json') if not p.parent.name.startswith('_')]))"], True),
    ("room renderer reads the engine", [PY, "tests/render_room/test_engine_contract.py"], True),
    ("room renderer", [PY, "tests/render_room/test_render_room.py"], False),
    ("fog", [PY, "tests/fog/test_fog.py"], False),
    ("editor e2e", [PY, "tools/room_editor/test_editor_e2e.py"], False),
    ("studio e2e", [PY, "tools/room_editor/test_studio_e2e.py"], False),
    ("animation workbench e2e", [PY, "tools/room_editor/test_workbench_e2e.py"], False),
    ("cinematic director e2e", [PY, "tools/room_editor/test_director_e2e.py"], False),
    ("dialogue editor e2e", [PY, "tools/room_editor/test_dialogue_e2e.py"], False),
    ("quest and encounter editor e2e", [PY, "tools/room_editor/test_quest_e2e.py"], False),
    ("campaign editor and playtest e2e", [PY, "tools/room_editor/test_campaign_e2e.py"], False),
    ("campaign progression search (all levels)", [PY, "tools/campaignfx.py", "simulate"], False),
    ("cross-system integration (Phase 6D: dialogue, quests, encounters, cinematics, saves, campaign, Studio round trip)", [PY, "tests/integration/test_phase6_integration.py"], False),
    ("engine regression", [PY, "tests/regression/harness.py", "run"], False),
    ("performance budgets and leaks", [PY, "tests/perf/check_performance.py"], False),
    ("campaign end to end (New Game to the end of Act I, keyboard only)", [PY, "tests/e2e/campaign.py"], False),
]


def cmd_test(a):
    rows = []
    for name, cmd, quick in SUITES:
        if a.only and a.only.lower() not in name.lower():
            continue
        if not a.full and not quick and not a.only:
            continue
        if not JSON:
            print(f"… {name}", flush=True)
        r, dt = run(cmd, quiet=True)
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-6:]
        fails = [l for l in ((r.stdout or "") + (r.stderr or "")).splitlines() if l.startswith(("FAIL", "  FAIL", "ERROR"))][:12]
        rows.append({"suite": name, "ok": r.returncode == 0, "exit": r.returncode, "seconds": dt, "failures": fails, "tail": tail})
        if not JSON:
            print(f"{'PASS' if r.returncode == 0 else 'FAIL'}  {name} ({dt}s)" + ("".join("\n      " + f for f in fails[:6]) if r.returncode else ""))
    rep = {"format": "shadows2d.test_report/1", "full": a.full, "when": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "git": run(["git", "rev-parse", "--short", "HEAD"], quiet=True)[0].stdout.strip(), "suites": rows}
    (ROOT / "build/reports").mkdir(parents=True, exist_ok=True)
    (ROOT / "build/reports/test_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    bad = [r for r in rows if not r["ok"]]
    out(rep, f"\n{len(rows) - len(bad)}/{len(rows)} suites passed (report: build/reports/test_report.json)")
    return 1 if bad else 0


# ---------------------------------------------------------------- passthroughs
def passthrough(cmd):
    r, dt = run(cmd)
    if not JSON:
        print(f"({dt}s)")
    return r.returncode


def cmd_validate(a):
    return passthrough([PY, "tools/validate.py"] + (["--strict"] if a.strict else []) + (["--todos"] if a.todos else []))


def cmd_gallery(a):
    return passthrough([PY, "tools/visual_review.py"] + (a.args or ["render"]))


def cmd_context(a):
    return passthrough([PY, "tools/build_ai_context.py"] + (["--check"] if a.check else []) + (["--no-previews"] if a.no_previews else [])
                       + (["--force"] if a.force else []))


def cmd_room(a):
    if a.action == "render":
        return passthrough([PY, "tools/render_room.py", a.args[0], a.args[1]] + a.args[2:])
    if a.action == "graph":
        return passthrough([PY, "tools/room_graph.py"] + a.args)
    if a.action == "patch":
        return passthrough([PY, "tools/room_patch.py"] + a.args)
    raise SystemExit("room render|graph|patch")


def cmd_characters(a):
    return passthrough([PY, "tools/charfx.py", a.action] + a.args + (["--json"] if JSON and a.action == "report" else []))


def cmd_cinematics(a):
    return passthrough([PY, "tools/cinefx.py", a.action] + a.args)


def cmd_scene(a):
    return passthrough([PY, "tools/screenplay.py", a.action] + a.args)


def cmd_dress(a):
    return passthrough([PY, "tools/roomkit.py"] + a.args)


def cmd_generate(a):
    return passthrough([PY, "tools/worldgen.py"] + a.args)


def cmd_dialogue(a):
    return passthrough([PY, "tools/dialoguefx.py", a.action] + a.args + (["--json"] if JSON and a.action == "check" else []))


def cmd_flags(a):
    return passthrough([PY, "tools/flagindex.py", a.action] + a.args + (["--json"] if JSON and a.action == "check" else []))


def cmd_quest(a):
    return passthrough([PY, "tools/questfx.py", a.action] + a.args + (["--json"] if JSON and a.action == "check" else []))


def cmd_world(a):
    return passthrough([PY, "tools/worldfx.py", a.action] + a.args + (["--json"] if JSON and a.action == "check" else []))


def cmd_campaign(a):
    return passthrough([PY, "tools/campaignfx.py", a.action] + a.args + (["--json"] if JSON and a.action in ("check", "simulate", "progress", "graph") else []))


def cmd_task(a):
    return passthrough([PY, "tools/task_router.py", a.action] + a.args + (["--json"] if JSON else []))


def cmd_narrative(a):
    return passthrough([PY, "tools/narrative_context.py", a.action] + a.args)


def cmd_studio(a):
    print(f"Studio: http://127.0.0.1:{a.port}  (Ctrl+C stops it)")
    return passthrough([PY, "tools/room_editor/server.py", "--port", str(a.port)])


def cmd_art(a):
    import art_ingest as AI
    if a.action == "import":
        rep = AI.import_package(a.args[0], approve=a.approve, dry_run=a.dry_run, force=a.force, log=(lambda *x: None) if JSON else print)
        out(rep, AI.summary(rep)); return 0 if rep["ok"] else 1
    if a.action == "approve":
        if not a.yes:
            raise SystemExit("approval replaces canonical runtime assets: add --yes after reviewing build/art_staging/<id>/REPORT.md")
        rep = AI.approve(a.args[0], log=(lambda *x: None) if JSON else print)
        out(rep, AI.summary(rep)); return 0 if rep["ok"] else 1
    if a.action == "propose":
        return passthrough([PY, "tools/build_board_atlas.py", "propose", a.args[0]])
    if a.action == "audit":
        rep = AI.audit()
        out(rep, AI.audit_text(rep)); return 0
    if a.action == "review":
        import art_qc as QC
        rep = QC.review(a.args or None, anim=a.anim, log=lambda *x: None)   # the summary is printed once, below
        out(rep, QC.summary(rep)); return 1 if rep["errors"] else 0
    raise SystemExit("art import|approve|propose|audit|review")


def cmd_handoff(a):
    import handoff as H
    return H.cli(a.action, a.args, json_out=JSON)


def cmd_review(a):
    import dev_report as D
    rep = D.build_report(run_tests=a.tests)
    out(rep, D.text(rep)); return 0


def cmd_audit(a):
    import repo_audit as R
    rep = R.audit()
    out(rep, R.text(rep)); return 0


def cmd_clean(a):
    import repo_audit as R
    rep = R.clean(apply=a.apply)
    out(rep, R.clean_text(rep)); return 0


def cmd_status(a):
    import dev_report as D
    rep = D.build_report(run_tests=False, quick=True)
    out(rep, D.status_text(rep)); return 0


def main(argv=None):
    global JSON
    ap = argparse.ArgumentParser(prog="shadows", description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n", 2)[2])
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="dependency and repository health checks")
    sub.add_parser("status", help="build state, pending art, handoffs, open tasks")
    b = sub.add_parser("build", help="incremental build")
    b.add_argument("targets", nargs="*"); b.add_argument("--full", action="store_true"); b.add_argument("--explain", action="store_true")
    b.add_argument("--dry-run", action="store_true"); b.add_argument("--list", action="store_true"); b.add_argument("--deps")
    b.add_argument("--downstream", action="store_true", help="with targets: also everything that depends on them")
    b.add_argument("--no-art", action="store_true", help="skip art targets (board atlases, portraits)")
    t = sub.add_parser("test", help="automated tests"); t.add_argument("--full", action="store_true"); t.add_argument("--only")
    v = sub.add_parser("validate", help="content validation"); v.add_argument("--strict", action="store_true"); v.add_argument("--todos", action="store_true")
    ar = sub.add_parser("art", help="art ingestion, audit and QC")
    ar.add_argument("action", choices=["import", "approve", "propose", "audit", "review"]); ar.add_argument("args", nargs="*")
    ar.add_argument("--approve", action="store_true"); ar.add_argument("--yes", action="store_true"); ar.add_argument("--dry-run", action="store_true")
    ar.add_argument("--force", action="store_true"); ar.add_argument("--anim", action="store_true")
    r = sub.add_parser("room", help="render, graph, patch"); r.add_argument("action", choices=["render", "graph", "patch"]); r.add_argument("args", nargs=argparse.REMAINDER)
    gl = sub.add_parser("gallery", help="visual review gallery"); gl.add_argument("args", nargs=argparse.REMAINDER)
    c = sub.add_parser("context", help="AI context"); c.add_argument("--check", action="store_true"); c.add_argument("--no-previews", action="store_true"); c.add_argument("--force", action="store_true")
    h = sub.add_parser("handoff", help="AI handoff/completion manifests"); h.add_argument("action", choices=["new", "validate", "complete", "list"]); h.add_argument("args", nargs="*")
    rv = sub.add_parser("review", help="consolidated development report"); rv.add_argument("--tests", action="store_true", help="also run the quick test suites")
    au = sub.add_parser("audit", help="repository audits"); au.add_argument("what", choices=["storage"])
    cl = sub.add_parser("clean", help="remove reproducible generated artifacts"); g = cl.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true", default=True); g.add_argument("--apply", action="store_true")
    s = sub.add_parser("studio", help="launch the room editor"); s.add_argument("--port", type=int, default=8765)
    ch = sub.add_parser("characters", help="character framework: coverage report, validation, one resolution")
    ch.add_argument("action", choices=["report", "check", "resolve"]); ch.add_argument("args", nargs="*")
    cn = sub.add_parser("cinematics", help="cinematic director: validation, coverage, compile, context package, patches")
    cn.add_argument("action", choices=["check", "report", "compile", "context", "patch", "handoff"]); cn.add_argument("args", nargs="*")
    sc = sub.add_parser("scene", help="whole scenes as text: dialogue, staging, quest steps (tools/screenplay.py)")
    sc.add_argument("action", choices=["write", "show", "poses", "orphans", "drafts"]); sc.add_argument("args", nargs=argparse.REMAINDER)
    dr = sub.add_parser("dress", help="dress a room from approved kits (tools/roomkit.py)")
    dr.add_argument("args", nargs=argparse.REMAINDER)
    ge = sub.add_parser("generate", help="generate rooms, settlements and levels (tools/worldgen.py)")
    ge.add_argument("args", nargs=argparse.REMAINDER)
    dl = sub.add_parser("dialogue", help="dialogue validation, text form, templates, preview (tools/dialoguefx.py)")
    dl.add_argument("action", choices=["check", "report", "text", "import", "scene", "new", "preview", "find"]); dl.add_argument("args", nargs=argparse.REMAINDER)
    fl = sub.add_parser("flags", help="global flag and reference index, safe renames (tools/flagindex.py)")
    fl.add_argument("action", choices=["check", "show", "search", "rename", "report"]); fl.add_argument("args", nargs=argparse.REMAINDER)
    qp = sub.add_parser("quest", help="quest validation, graph, journal, objective types (tools/questfx.py)")
    qp.add_argument("action", choices=["check", "report", "graph", "journal", "types"]); qp.add_argument("args", nargs=argparse.REMAINDER)
    wp = sub.add_parser("world", help="encounters, interactions, exploration, templates (tools/worldfx.py)")
    wp.add_argument("action", choices=["check", "catalog", "explore", "template"]); wp.add_argument("args", nargs=argparse.REMAINDER)
    cp = sub.add_parser("campaign", help="campaign model, status, continuity, progression tests (tools/campaignfx.py)")
    cp.add_argument("action", choices=["check", "progress", "simulate", "graph", "report", "overview"]); cp.add_argument("args", nargs=argparse.REMAINDER)
    tk = sub.add_parser("task", help="deterministic AI task briefing (tools/task_router.py)")
    tk.add_argument("action", choices=["context", "types", "measure"]); tk.add_argument("args", nargs=argparse.REMAINDER)
    nr = sub.add_parser("narrative", help="AI context packages, structured patches, handoffs (tools/narrative_context.py)")
    nr.add_argument("action", choices=["context", "patch", "handoff", "registry"]); nr.add_argument("args", nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)
    JSON = a.json
    t0 = time.time()
    fn = {"doctor": cmd_doctor, "status": cmd_status, "build": cmd_build, "test": cmd_test, "validate": cmd_validate, "art": cmd_art,
          "room": cmd_room, "context": cmd_context, "gallery": cmd_gallery, "handoff": cmd_handoff, "review": cmd_review, "audit": cmd_audit, "clean": cmd_clean,
          "studio": cmd_studio, "characters": cmd_characters, "cinematics": cmd_cinematics, "dialogue": cmd_dialogue, "scene": cmd_scene, "dress": cmd_dress, "generate": cmd_generate, "flags": cmd_flags, "quest": cmd_quest, "world": cmd_world, "campaign": cmd_campaign, "task": cmd_task, "narrative": cmd_narrative}[a.cmd]
    try:
        code = fn(a)
    except KeyboardInterrupt:
        code = 130
    print(f"[shadows {a.cmd}: {time.time() - t0:.1f}s]", file=sys.stderr)   # stderr: JSON on stdout stays clean
    return code or 0


if __name__ == "__main__":
    sys.exit(main())
