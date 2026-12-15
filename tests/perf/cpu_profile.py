#!/usr/bin/env python3
"""CPU profile (self time by function) of N frames of step()+draw() in one room or cinematic.
Usage: python tests/perf/cpu_profile.py <level_key> <room> [cinematic] [frames]"""
import json, os, sys
from collections import Counter
from pathlib import Path
from shutil import which
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tests" / "regression")); sys.path.insert(0, str(ROOT / "tools"))
import harness
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve
from playwright.sync_api import sync_playwright
lvl, room = sys.argv[1], sys.argv[2]
cine = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
N = int(sys.argv[4]) if len(sys.argv) > 4 else 120
src = (ROOT / "engine/prototype/index.html").read_text(encoding="utf-8").replace(harness.ANCHOR, harness.ANCHOR + harness.HOOK)
setup = f"""(()=>{{begin({json.dumps(lvl)});dlg=[];if(S.run)scriptCleanup();enter({json.dumps(room)});dlg=[];for(let i=0;i<3;i++)step(1/60);
 const c={json.dumps(cine)};if(c){{if(S.run)scriptCleanup();S.cineQ=null;if(!S.cine)startCine(c);for(let i=0;i<60&&S.cine;i++){{if(dlg.length&&!S.cine.block)pressed=dlg[0].ch?{{pick:0}}:{{use:1}};step(1/60)}}}}
 const a=performance.now();draw();return {{first_draw_ms:+(performance.now()-a).toFixed(1),cine:!!S.cine}}}})()"""
frames = f"""(()=>{{const a=performance.now();for(let i=0;i<{N};i++){{if(S.cine&&dlg.length&&!S.cine.block)pressed=dlg[0].ch?{{pick:0}}:{{use:1}};step(1/60);draw()}};return +((performance.now()-a)/{N}).toFixed(3)}})()"""
with serve(src) as srv, sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=which("google-chrome"), args=["--no-sandbox", *host_args(srv.port)])
    pg = br.new_page(); pg.route("http*://**", lambda r: r.abort()); pg.route("http://study.test/**", lambda r: r.continue_())
    pg.add_init_script(harness.SEED); pg.add_init_script(f"window.S2D_RENDER_SCALE={os.environ.get('S2D_RENDER_SCALE','2')};window.requestAnimationFrame=()=>0;")
    pg.goto(PAGE_URL, timeout=90_000); pg.wait_for_function("typeof window.__ev==='function'"); pg.evaluate(READY_HOOK)
    info = pg.evaluate("c=>window.__ev(c)", setup)
    cdp = pg.context.new_cdp_session(pg); cdp.send("Profiler.enable"); cdp.send("Profiler.setSamplingInterval", {"interval": 100}); cdp.send("Profiler.start")
    per = pg.evaluate("c=>window.__ev(c)", frames)
    prof = cdp.send("Profiler.stop")["profile"]; br.close()
nodes = {n["id"]: n for n in prof["nodes"]}; self_ = Counter()
dts = prof["timeDeltas"]; total = sum(dts)
for sid, d in zip(prof["samples"], dts):
    cf = nodes[sid]["callFrame"]; self_[f"{cf['functionName'] or '(anon)'}:{cf['lineNumber']}"] += d
print(json.dumps(info), "js ms/frame (step+draw, no raster):", per)
for k, v in self_.most_common(25): print(f"{v/total*100:5.1f}%  {k}")
if os.environ.get("INCL"):
    par = {c: n["id"] for n in prof["nodes"] for c in n.get("children", [])}; inc = Counter()
    for sid, d in zip(prof["samples"], dts):
        seen = set(); x = sid
        while x in nodes:
            nm = nodes[x]["callFrame"]["functionName"]
            if nm and nm not in seen: inc[nm] += d; seen.add(nm)
            x = par.get(x)
    print("inclusive:", [(k, round(v / total * 100, 1)) for k, v in inc.most_common(18)])
