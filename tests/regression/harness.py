#!/usr/bin/env python3
"""Headless regression harness for engine/prototype/index.html (served with its external artwork).

Usage:
  python tests/regression/harness.py capture <index.html> <out.json>   # run probes, save results
  python tests/regression/harness.py compare <baseline.json> <new.json> # every baseline value must match
  python tests/regression/harness.py run                                # build current, compare to baseline.json,
                                                                        # then run the v4 acceptance probes

How it works: serves the page and the repo's artwork from a mocked test URL (tools/proto_serve.py), loads every asset, injects a test-only hook
(window.__ev = s => eval(s)) inside the engine's block scope, seeds Math.random, blocks network,
then evaluates probe.js (and v4_acceptance.js, book_one_combat.js, render_scale.js, level3.js, ..., level5_systems.js, menu.js, enemy_ai.js, fog.js, imperial.js, settlement.js) in headless Chrome. The shipped build is untouched.
"""
import json
import os
import sys
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ANCHOR = "reset();draw();requestAnimationFrame(loop);"
HOOK = "\nwindow.__ev=(s)=>eval(s);\n"
SEED = """(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"""


def run_probes(html_path, probes):
    from playwright.sync_api import sync_playwright
    src = Path(html_path).read_text(encoding="utf-8")
    if src.count(ANCHOR) != 1:
        raise SystemExit(f"hook anchor not found exactly once in {html_path}")
    src = src.replace(ANCHOR, ANCHOR + HOOK)
    errors, results = [], {}
    # The page and the repo's artwork are served by a local HTTP server (tools/proto_serve.py) and Chrome resolves
    # study.test to it, so the page keeps its mocked origin (localStorage) and loads its external artwork
    # (design/rules/asset-loading.md). Every other host is still blocked. Before the probes run, every asset is loaded
    # and pinned (AM.pinAll), so rooms enter synchronously exactly as with the old embedded build.
    sys.path.insert(0, str(ROOT / "tools"))
    from proto_serve import PAGE_URL, READY_HOOK, host_args, serve
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
                                args=["--no-sandbox", *host_args(srv.port)])
        page = br.new_page()
        page.route("http*://**", lambda r: r.abort())
        page.add_init_script(SEED)
        # Probes sample pixels in logical (960x544) coordinates, so they run at render scale 1 unless
        # S2D_RENDER_SCALE=2 is set (used to check that gameplay is identical at 2x). render_scale.js switches itself.
        page.add_init_script(f"window.S2D_RENDER_SCALE={int(os.environ.get('S2D_RENDER_SCALE', '1'))};")
        if os.environ.get('S2D_EVAN_2X'):   # run with the res-2 Evan atlas (render-scale.md)
            page.add_init_script(f"window.S2D_EVAN_2X={int(os.environ['S2D_EVAN_2X'])};")
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append("console.error: " + m.text) if m.type == "error" else None)
        page.route("http://study.test/**", lambda r: r.continue_())   # registered last, so it wins over the abort-all route
        page.goto(PAGE_URL, timeout=90_000)
        page.wait_for_function("typeof window.__ev==='function'")
        assets = page.evaluate(READY_HOOK)   # every asset loaded and pinned
        if assets["missing"] or srv.misses:
            errors.append(f"missing assets: {assets['missing'] or srv.misses}")
        for name in probes:
            code = (HERE / name).read_text(encoding="utf-8")
            try:
                results[name] = page.evaluate("c=>window.__ev(c)", code)
            except Exception as e:  # report, keep going
                results[name] = {"_error": str(e).splitlines()[0]}
        br.close()
    errors = [e for e in errors if "net::ERR" not in e and "Failed to load resource" not in e]
    return {"probes": results, "page_errors": errors}


# Canvases that are still referenced (WeakRefs, so counting keeps nothing alive): asset_streaming.js and tests/perf
COUNT_CANVASES = """(()=>{const L=new Set(),mk=document.createElement.bind(document);document.createElement=function(t,...a){const e=mk(t,...a);
 if(String(t).toLowerCase()==='canvas')L.add(new WeakRef(e));return e};
 const W=Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype,'width').get,H=Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype,'height').get;
 window.__canvases=()=>{let n=0,bytes=0;for(const r of L){const c=r.deref();if(!c){L.delete(r);continue}n++;bytes+=W.call(c)*H.call(c)*4}return{n,bytes}}})();"""


def run_asset_loading(html_path, probe="asset_loading.js"):
    """A probe in a fresh page that is NOT pinned (asset_loading.js: lazy loading, prefetch, release, diagnostics;
    asset_streaming.js: cinematics, budgets, failures, leaks)."""
    from playwright.sync_api import sync_playwright
    src = Path(html_path).read_text(encoding="utf-8").replace(ANCHOR, ANCHOR + HOOK)
    sys.path.insert(0, str(ROOT / "tools"))
    from proto_serve import PAGE_URL, host_args, serve
    console = []
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
                                args=["--no-sandbox", "--js-flags=--expose-gc", *host_args(srv.port)])
        page = br.new_page()
        page.set_default_timeout(600_000)
        page.route("http*://**", lambda r: r.abort())
        page.route("http://study.test/**", lambda r: r.continue_())
        page.add_init_script(SEED + COUNT_CANVASES)
        page.add_init_script("window.S2D_RENDER_SCALE=1;window.requestAnimationFrame=()=>0;")   # the probe drives loop()
        page.on("pageerror", lambda e: console.append("pageerror: " + str(e)))
        page.on("console", lambda m: console.append(m.type + ": " + m.text) if m.type in ("error", "warning") else None)
        import time
        t = time.time()
        page.goto(PAGE_URL, timeout=90_000)
        page.wait_for_function("typeof window.__ev==='function'")
        page_s = time.time() - t
        res = page.evaluate("c=>window.__ev(c)", (HERE / probe).read_text(encoding="utf-8"))
        br.close()
    res["page_load_s"] = round(page_s, 2)
    res["console"] = [c for c in console if "Failed to load resource" not in c and "willReadFrequently" not in c]
    expected = [c for c in res["console"] if "__asset_loading_probe_missing" in c]
    res["unexpected_console"] = [c for c in res["console"] if c not in expected]
    return res


def flatten(d, pre=""):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from flatten(v, f"{pre}.{k}" if pre else k)
    else:
        yield pre, d


def compare(base, new):
    """Baseline values that differ, minus those listed (with the same new value) in expected_changes.json."""
    b = dict(flatten(base["probes"].get("probe.js", {})))
    n = dict(flatten(new["probes"].get("probe.js", {})))
    allowed = {k: v for k, v in json.loads((HERE / "expected_changes.json").read_text()).items() if not k.startswith("_")}
    diffs, ok = [], []
    for k, v in b.items():
        got = n.get(k, "<missing>")
        if got == v:
            continue
        (ok if k in allowed and allowed[k]["new"] == got else diffs).append((k, v, got))
    return diffs, ok


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "capture":
        res = run_probes(sys.argv[2], ["probe.js"])
        Path(sys.argv[3]).write_text(json.dumps(res, indent=1, sort_keys=True))
        print(f"captured {sys.argv[3]}; page errors: {len(res['page_errors'])}")
        return
    if cmd == "compare":
        base, new = (json.loads(Path(p).read_text()) for p in sys.argv[2:4])
    else:
        sys.path.insert(0, str(ROOT / "tools"))
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_prototype.py")], check=True)
        base = json.loads((HERE / "baseline.json").read_text())
        new = run_probes(ROOT / "engine" / "prototype" / "index.html", ["probe.js", "v4_acceptance.js", "level3.js", "camera.js", "lighting.js", "level4.js", "level4_scene.js", "level5_systems.js", "menu.js", "level5.js", "prologue.js", "level6.js", "hospital_escape.js", "maintenance_room.js", "utilities.js", "utilities_batch2.js", "cover.js", "chuck_booth.js", "enemy_ai.js", "fog.js", "crown_reveal.js", "lobby_dressing.js", "cinematic.js", "book_one_combat.js", "render_scale.js", "gamepad.js", "charfx.js", "cinefx.js", "alex_combat_art.js", "imperial.js", "settlement.js", "boss_arena.js", "guardian_arena.js", "engine_perf.js", "lightfx.js", "cinematic_transitions.js", "alex_tank_top_bedroom.js", "haven_morning.js", "fangs_point.js", "bestiary_ai.js", "emera_lift_restaurant.js", "skyway_bar.js", "act2_systems.js", "act2_playthrough.js", "act2_campaign.js", "act2_boss_bot.js"])
        (ROOT / "build" / "regression_latest.json").write_text(json.dumps(new, indent=1, sort_keys=True))
    diffs, expected = compare(base, new)
    print(f"Regression: {len(dict(flatten(base['probes']['probe.js'])))} baseline values checked, "
          f"{len(diffs)} unexpected difference(s), {len(expected)} expected change(s)")
    for k, b, n in expected:
        print(f"  expected {k}: {b!r} -> {n!r}")
    for k, b, n in diffs:
        print(f"  DIFF {k}: baseline={b!r} new={n!r}")
    perr = new["page_errors"]
    print(f"Page errors: {len(perr)}")
    for e in perr[:20]:
        print("  ", e)
    failed = bool(diffs or perr)
    acc = new["probes"].get("v4_acceptance.js")
    if acc is not None:
        if "_error" in acc:
            print("Acceptance: probe crashed:", acc["_error"]); failed = True
        else:
            checks = acc["checks"]
            bad = [c for c in checks if not c["ok"]]
            print(f"Acceptance (spec v4 §10): {len(checks) - len(bad)}/{len(checks)} pass")
            for c in checks:
                print(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['name']}" + ("" if c["ok"] else f"  -> {c.get('got')}"))
            failed |= bool(bad)
    al = run_asset_loading(ROOT / "engine" / "prototype" / "index.html") if cmd == "run" else None
    if al is not None:
        (ROOT / "build" / "asset_loading_latest.json").write_text(json.dumps(al, indent=1))
        bad = [c for c in al["checks"] if not c["ok"]]
        print(f"Asset loading (external artwork): {len(al['checks']) - len(bad)}/{len(al['checks'])} pass")
        for c in al["checks"]:
            print(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['name']}" + ("" if c["ok"] else f"  -> {c.get('got')}"))
        print(f"  page {al['page_load_s']} s; boot {al['boot']}; chain {al.get('chain')}")
        for e in al["unexpected_console"][:10]:
            print("   console:", e)
        failed |= bool(bad) or bool(al["unexpected_console"])
    if cmd == "run":
        st = run_asset_loading(ROOT / "engine" / "prototype" / "index.html", "asset_streaming.js")
        bad = [c for c in st["checks"] if not c["ok"]]
        print(f"Asset streaming (budgets, failures, leaks): {len(st['checks']) - len(bad)}/{len(st['checks'])} pass")
        for c in st["checks"]:
            print(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['name']}" + ("" if c["ok"] else f"  -> {json.dumps(c.get('got'))[:900]}"))
        for e in st["unexpected_console"][:10]:
            print("   console:", e)
        failed |= bool(bad) or bool(st["unexpected_console"])
    l3 = new["probes"].get("level3.js")
    if l3 is not None:
        if "_error" in l3:
            print("Level 3: probe crashed:", l3["_error"]); failed = True
        else:
            bad = [c for c in l3["checks"] if not c["ok"]]
            print(f"Level 3 (Arkham Park): {len(l3['checks']) - len(bad)}/{len(l3['checks'])} pass")
            for c in l3["checks"]:
                print(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['name']}" + ("" if c["ok"] else f"  -> {c.get('got')}"))
            failed |= bool(bad)
    for probe, label in (("act2_campaign.js", "Act II campaign structure"), ("act2_boss_bot.js", "Act II bosses, ordinary inputs"), ("maintenance_room.js", "Maintenance room (approved art)"), ("emera_lift_restaurant.js", "Emera: lift and Uncle Pai's"), ("haven_morning.js", "Haven morning (playable opening)"), ("lobby_dressing.js", "Lobby dressing and flicker"), ("crown_reveal.js", "Crown tower reveal"), ("chuck_booth.js", "Chuck booth"), ("cover.js", "Market cover"), ("camera.js", "Camera and interior scale"), ("lighting.js", "Room lighting"), ("level4.js", "Level 4 bedroom"), ("level4_scene.js", "Level 4 scene pass"), ("level5_systems.js", "Level 5 scenery and perception"), ("menu.js", "Game menu"), ("level5.js", "Level 5: The Study"), ("prologue.js", "Prologue visual rebuild"), ("level6.js", "Interlude I + Level 6 opening"), ("hospital_escape.js", "Hospital escape + drone bay"), ("enemy_ai.js", "Enemy AI + boss"), ("fog.js", "Room fog"), ("cinematic.js", "Cinematics + dialogue portraits"), ("book_one_combat.js", "Book One reviewed combat"), ("render_scale.js", "Render scale 2x"), ("gamepad.js", "Gamepad"), ("charfx.js", "Character & animation framework"), ("cinefx.js", "Cinematic director & events"), ("alex_combat_art.js", "Alex combat art"), ("imperial.js", "Imperial EDK library"), ("settlement.js", "Settlement kit, Veraken, civilians"), ("boss_arena.js", "Boss training arena"), ("guardian_arena.js", "Guardian boss (arena)"), ("engine_perf.js", "Engine performance paths"), ("lightfx.js", "LightFX lighting and atmosphere"), ("cinematic_transitions.js", "Cinematic transitions between shots"), ("alex_tank_top_bedroom.js", "Alex bedroom outfit continuity"), ("fangs_point.js", "Fang's Point wrench beat (blocking)"), ("bestiary_ai.js", "Bestiary AI: allegiance, ambient, guard, vanish"), ("skyway_bar.js", "Skyway Bar conversation"), ("act2_systems.js", "Act II gameplay foundations"), ("act2_playthrough.js", "Act II arenas played by a bot")):
        cam = new["probes"].get(probe)
        if cam is None:
            continue
        if "_error" in cam:
            print(f"{label}: probe crashed:", cam["_error"]); failed = True
            continue
        bad = [c for c in cam["checks"] if not c["ok"]]
        print(f"{label}: {len(cam['checks']) - len(bad)}/{len(cam['checks'])} pass")
        for c in cam["checks"]:
            print(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['name']}" + ("" if c["ok"] else f"  -> {c.get('got')}"))
        failed |= bool(bad)
    bo = new["probes"].get("book_one_combat.js")
    if bo and "report" in bo:
        (ROOT / "build" / "book_one_combat_report.json").write_text(json.dumps(bo["report"], indent=1))
        print("  Book One playtest notes and art fallbacks: build/book_one_combat_report.json")
    for utility_probe in ("utilities.js", "utilities_batch2.js"):
        utilities = new["probes"].get(utility_probe)
        if utilities is None:
            continue
        if "_error" in utilities:
            print("Utilities: probe crashed:", utilities["_error"]); failed = True
        else:
            bad = [c for c in utilities["checks"] if not c["ok"]]
            print(f"Utilities: {len(utilities['checks']) - len(bad)}/{len(utilities['checks'])} pass")
            for c in bad:
                print("  FAIL", c["name"], c.get("got"))
            failed |= bool(bad)
    print("OK" if not failed else "FAILED")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

