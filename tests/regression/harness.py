#!/usr/bin/env python3
"""Headless regression harness for engine/prototype/index.html.

Usage:
  python tests/regression/harness.py capture <index.html> <out.json>   # run probes, save results
  python tests/regression/harness.py compare <baseline.json> <new.json> # every baseline value must match
  python tests/regression/harness.py run                                # build current, compare to baseline.json,
                                                                        # then run the v4 acceptance probes

How it works: serves the page from a mocked test URL, injects a test-only hook
(window.__ev = s => eval(s)) inside the engine's block scope, seeds Math.random, blocks network,
then evaluates probe.js (and v4_acceptance.js, render_scale.js, level3.js, ..., level5_systems.js, menu.js, enemy_ai.js, fog.js) in headless Chrome. The shipped build is untouched.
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
    # The page is served by a local HTTP server and Chrome resolves study.test to it, so the page keeps its mocked
    # origin (and localStorage) while a large single-file build loads at file speed: routing a ~150 MB body through
    # route.fulfill grows superlinearly (89 MB: 48 s, 168 MB: 182 s). Every other request is still aborted.
    import http.server, threading
    body = src.encode("utf-8")

    class _Page(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Page)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
                                args=["--no-sandbox", f"--host-resolver-rules=MAP study.test 127.0.0.1:{srv.server_address[1]}"])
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
        url = "http://study.test/prototype/index.html"
        page.route(url, lambda r: r.continue_())   # registered last, so it wins over the abort-all route
        page.goto(url, timeout=90_000)
        page.wait_for_function("typeof window.__ev==='function'")
        page.wait_for_timeout(800)  # let embedded atlases decode
        for name in probes:
            code = (HERE / name).read_text(encoding="utf-8")
            try:
                results[name] = page.evaluate("c=>window.__ev(c)", code)
            except Exception as e:  # report, keep going
                results[name] = {"_error": str(e).splitlines()[0]}
        br.close()
    srv.shutdown()
    errors = [e for e in errors if "net::ERR" not in e and "Failed to load resource" not in e]
    return {"probes": results, "page_errors": errors}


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
        new = run_probes(ROOT / "engine" / "prototype" / "index.html", ["probe.js", "v4_acceptance.js", "level3.js", "camera.js", "lighting.js", "level4.js", "level4_scene.js", "level5_systems.js", "menu.js", "level5.js", "prologue.js", "level6.js", "hospital_escape.js", "utilities.js", "utilities_batch2.js", "cover.js", "chuck_booth.js", "enemy_ai.js", "fog.js", "crown_reveal.js", "lobby_dressing.js", "cinematic.js", "render_scale.js"])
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
    for probe, label in (("lobby_dressing.js", "Lobby dressing and flicker"), ("crown_reveal.js", "Crown tower reveal"), ("chuck_booth.js", "Chuck booth"), ("cover.js", "Market cover"), ("camera.js", "Camera and interior scale"), ("lighting.js", "Room lighting"), ("level4.js", "Level 4 bedroom"), ("level4_scene.js", "Level 4 scene pass"), ("level5_systems.js", "Level 5 scenery and perception"), ("menu.js", "Game menu"), ("level5.js", "Level 5: The Study"), ("prologue.js", "Prologue visual rebuild"), ("level6.js", "Interlude I + Level 6 opening"), ("hospital_escape.js", "Hospital escape + drone bay"), ("enemy_ai.js", "Enemy AI + boss"), ("fog.js", "Room fog"), ("cinematic.js", "Cinematics + dialogue portraits"), ("render_scale.js", "Render scale 2x")):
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

