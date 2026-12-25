"""End-to-end test of the Studio Animation Workbench (headless Chromium, temporary repo copy).

    python tools/room_editor/test_workbench_e2e.py
    EDITOR_SCREENSHOT=/tmp/wb python tools/room_editor/test_workbench_e2e.py   # also writes screenshots

Phase 4 acceptance test 13: the workbench previews actual runtime behaviour. It must load the engine's own runtime
(engine/shared/charfx.js, byte for byte), and its resolutions must equal the engine's (tools/charfx.py mirrors the
same rules and is compared here too): costume animation lists, inheritance/substitution/fallback, frame timing and
stepping, mirroring, portraits, attachments with missing-anchor diagnostics, paired plans, coverage warnings.
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
from test_editor_e2e import check, free_port, stage, RESULTS  # noqa: E402
import charfx  # noqa: E402

SHOT = os.environ.get("EDITOR_SCREENSHOT")


def main():
    from playwright.sync_api import sync_playwright
    tmp = stage()
    (tmp / "ai_context").symlink_to(ROOT / "ai_context", target_is_directory=True)
    port = free_port()
    srv = subprocess.Popen([sys.executable, str(tmp / "tools/room_editor/server.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        base = f"http://127.0.0.1:{port}"
        served = urllib.request.urlopen(base + "/shared/charfx.js").read()
        check("workbench is served the engine runtime itself (byte-identical)", served == (ROOT / "engine/shared/charfx.js").read_bytes())
        lib = json.loads(urllib.request.urlopen(base + "/api/charfx/library").read())
        check("library endpoint lists the real costumes", "alex_hoodie" in lib["COSTUMES"] and "evan_supports_alex" in lib["PAIRED"])
        try:
            urllib.request.urlopen(urllib.request.Request(base + "/api/charfx/library", headers={"Host": "evil.example"}))
            check("rejects non-local Host", False)
        except urllib.error.HTTPError as e:
            check("rejects non-local Host", e.code == 403)
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox"])
            page = br.new_page(viewport={"width": 1500, "height": 1000})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(base + "/")
            page.wait_for_function("window.Studio && Studio.animation && Studio.animation.ready === true", timeout=60000)
            page.click("#tabs button[data-tab=animation]")
            E = lambda js: page.evaluate(js)
            py = charfx.Library()
            # resolution parity with the engine rules (Python mirror) for every costume and animation the workbench lists
            mism = E("""(() => { const W = Studio.animation, out = {};
                for (const c in W.data.COSTUMES) out[c] = Object.fromEntries(Object.entries(CharFX.costumeAnimations(W.lib, c)).map(([a, v]) => [a, v.via]));
                return out; })()""")
            bad = [(c, a) for c, m in mism.items() for a, v in m.items() if py.costume_animations(c).get(a, {}).get("via") != v]
            check("workbench animation lists equal the engine rules for every costume", not bad and len(mism) == len(py.COSTUMES), bad[:5])
            # Alex: costume switch, inherited/fallback resolution, frame stepping, timing, mirroring, portraits
            s = E("Studio.animation.select({character: 'alex', costume: 'alex_tank_top', anim: 'dress', playing: false})")
            page.wait_for_timeout(400)
            info = E("Studio.animation.lastInfo")
            check("frame timing shows the dress animation at its legacy fps (4 fps = 250 ms)", "250" in info.get("frame timing", "") and "holds last" in info.get("playback", ""), info)
            i1 = E("Studio.animation.stepFrame(1)"); i2 = E("Studio.animation.stepFrame(1)")
            check("frame stepping advances one frame at a time", i2 == (i1 + 1) % 6, [i1, i2])
            E("Studio.animation.select({face: -1})")
            check("mirroring preview", E("Studio.animation.lastDraw.face") == -1)
            E("Studio.animation.select({face: 1, expr: 'smirk'})")
            check("outfit portrait resolves through the costume", E("Studio.animation.lastPortrait") == "tank_top_smirk")
            E("Studio.animation.select({costume: 'alex_hospital_gown', anim: 'cast'})")
            r = E("({via: Studio.animation.lastDraw.via, costume: Studio.animation.lastDraw.costume})")
            check("hospital costume asked for cast shows its own fallback, never hoodie frames", r == {"via": "fallback", "costume": "alex_hospital_gown"}, r)
            check("the hospital costume shows its own portrait for the same expression", E("Studio.animation.lastPortrait") == "hospital_smirk", E("Studio.animation.lastPortrait"))
            # attachments: missing anchors are reported, not guessed
            E("Studio.animation.select({costume: 'alex_hoodie', anim: 'idle', attach: 'ichor_vial_held'})")
            q = E("Studio.animation.lastAttachment")
            check("attachment preview reports the missing hand anchor", q and not q["ok"] and q["diagnostics"][0]["code"] == "missing_anchor", q)
            # paired preview: combined sprite drawn once; tracks synchronized from one clock
            E("Studio.animation.select({attach: '', paired: 'evan_supports_alex', pairedAnim: 'walk'})")
            plan = E("({ok: Studio.animation.lastPlan.ok, hidden: Studio.animation.lastPlan.participants.map(p => p.hidden), n: Studio.animation.lastPlan.combined.anim.frames.length})")
            check("paired preview: combined Evan+Alex walk, both participants represented", plan == {"ok": True, "hidden": [True, True], "n": 6}, plan)
            E("Studio.animation.select({paired: 'sit_together', pairedAnim: 'idle'})")
            check("paired preview: synchronized tracks resolve per character", E("Studio.animation.lastPlan.ok && !Studio.animation.lastPlan.combined"))
            E("Studio.animation.select({paired: ''})")
            # coverage warnings for a costume with missing gameplay animations
            E("Studio.animation.select({character: 'rose', costume: 'rose_hospital', anim: 'idle'})")
            page.wait_for_function("Studio.animation.coverage", timeout=30000)
            E("Studio.animation.select({})")
            w = E("Studio.animation.lastWarnings")
            check("coverage warnings shown (Rose disguise lacks talk/hurt)", any("missing (content)" in x and "talk" in x for x in w), w)
            # scale comparison and measured height
            E("Studio.animation.select({character: 'alex', costume: 'alex_hoodie', anim: 'idle', compare: 'evan_default'})")
            page.wait_for_timeout(600)
            E("Studio.animation.select({})")
            mh = E("Studio.animation.lastInfo['measured height']")
            check("measured logical height of Alex (~66 px) next to the recorded value", mh and "recorded 66" in mh, mh)
            px = E("(() => { const c = document.querySelector('canvas.workbench'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] && (d[i-3] + d[i-2] + d[i-1]) > 120) n++; return n; })()")
            check("frames are drawn on the canvas", px > 500, px)
            if SHOT:
                Path(SHOT).mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(Path(SHOT) / "animation_workbench.png"))
                page.locator("canvas.workbench").screenshot(path=str(Path(SHOT) / "workbench_canvas.png"))
                E("Studio.animation.select({compare: '', paired: 'evan_supports_alex', pairedAnim: 'walk', onion: false})"); page.wait_for_timeout(500)
                page.locator("canvas.workbench").screenshot(path=str(Path(SHOT) / "workbench_paired.png"))
                E("Studio.animation.select({paired: '', character: 'alex', costume: 'alex_tank_top', anim: 'dress', onion: true, playing: false})"); E("Studio.animation.stepFrame(1)"); page.wait_for_timeout(300)
                page.locator("canvas.workbench").screenshot(path=str(Path(SHOT) / "workbench_onion.png"))
            check("no page errors", not errors, errors)
            br.close()
        check("workbench never writes content", not subprocess.run(["git", "status", "--porcelain", "content"], cwd=tmp, capture_output=True, text=True).stdout.strip()
              if (tmp / ".git").exists() else True)
    finally:
        srv.terminate()
    fails = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
