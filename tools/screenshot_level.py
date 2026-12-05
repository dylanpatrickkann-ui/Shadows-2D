#!/usr/bin/env python3
"""Headless screenshots of the prototype for review (not a test). Each shot is JS evaluated inside the engine scope
(same hook as tests/regression/harness.py), followed by a canvas capture.

    python tools/screenshot_level.py <shots.json> <out_dir>

shots.json: [{"name": "hallway", "js": "HERO='alex';begin('sneak');...", "frames": 30}]  ("frames": steps simulated
at 1/60 s after the JS, with draw()). Output: <out_dir>/<name>.png at the canvas size: 960x544, or 1920x1088 with
S2D_RENDER_SCALE=2 in the environment. Generated; not committed.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests' / 'regression'))
from harness import ANCHOR, HOOK, SEED  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools'))
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402


def main():
    shots = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    src = (ROOT / 'engine/prototype/index.html').read_text(encoding='utf-8').replace(ANCHOR, ANCHOR + HOOK)
    errors = []
    # the page loads its artwork at run time, so it is served with the repo (tools/proto_serve.py)
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME_EXECUTABLE', '/usr/bin/google-chrome'),
                                args=['--no-sandbox', *host_args(srv.port)])
        page = br.new_page(viewport={'width': 1100, 'height': 900})
        page.route('http*://**', lambda r: r.abort()); page.route('http://study.test/**', lambda r: r.continue_())
        page.add_init_script(SEED)
        page.add_init_script(f"window.S2D_RENDER_SCALE={int(os.environ.get('S2D_RENDER_SCALE', '1'))};")
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(PAGE_URL); page.wait_for_function("typeof window.__ev==='function'")
        missing = page.evaluate(READY_HOOK)['missing'] + srv.misses
        if missing:
            errors.append(f'missing assets: {missing}')
        for s in shots:
            js = s['js'] + f";for(let i=0;i<{s.get('frames', 2)};i++){{step(1/60)}};draw();cv.toDataURL()"
            url = page.evaluate("c=>window.__ev(c)", js)
            import base64
            (out / f"{s['name']}.png").write_bytes(base64.b64decode(url.split(',', 1)[1]))
            print('wrote', s['name'])
        br.close()
    if errors:
        print('page errors:', errors)


if __name__ == '__main__':
    main()
