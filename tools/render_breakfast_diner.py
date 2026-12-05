#!/usr/bin/env python3
"""Capture the playable diner breakfast, advancing its authored dialogue."""
import base64
import contextlib
import json
import os
import sys
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402
OUT = ROOT / "art/sheets/level2_diner"
INIT = """
window.requestAnimationFrame=()=>0;
let seed=12345;Math.random=()=>((seed=(seed*1103515245+12345)%2147483648)/2147483648);
"""
SETUP = """(()=>{
 HERO='evan';begin('errand');enter('diner');MENU.screen=null;dlg=[];keys={};pressed={};
 Object.assign(p,{x:jx(580),z:jz(275),y:0,vx:0,vz:0,on:true});step(1/60);
 const advance=()=>{pressed={use:1};step(1/60)};
 let guard=0;while(!dlg[0]?.ch&&guard++<150)advance();
 if(dlg[0]?.ch?.length!==3)throw Error('Missing breakfast greeting choices');
 pressed={pick:1};step(1/60);guard=0;
 while(dlg.length&&dlg[0].node!=='night'&&guard++<30)advance();
 step(1/60);
 if(!S.cine?.propFrame?.includes_hero)throw Error('Breakfast did not reach the approved seating');
 return {level:LEVEL,room:rk,line:dlg[0].s,seated:p.hidden,walkable:!blocker(p.x,p.z,0)};
})()"""


def main():
    source = (ROOT / "engine/prototype/index.html").read_text(encoding="utf-8")
    hook = "reset();draw();requestAnimationFrame(loop);"
    if source.count(hook) != 1:
        raise RuntimeError("Game capture hook changed")
    source = source.replace(hook, "reset();window.__ev=s=>eval(s);")
    errors = []
    OUT.mkdir(parents=True, exist_ok=True)
    with contextlib.ExitStack() as stack, sync_playwright() as pw:
        srv = stack.enter_context(serve(source))   # page + repo artwork over local HTTP (tools/proto_serve.py)
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
            args=["--no-sandbox", *host_args(srv.port)])
        try:
            page = browser.new_page(viewport={"width": 1100, "height": 900})
            page.add_init_script(f"window.S2D_RENDER_SCALE={int(os.environ.get('S2D_RENDER_SCALE', '1'))};")  # 1920x1088 with S2D_RENDER_SCALE=2
            page.add_init_script(INIT)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("**/*", lambda request: request.abort())
            page.route("http://study.test/**", lambda request: request.continue_())
            page.goto(PAGE_URL, wait_until="load")
            page.wait_for_function("typeof window.__ev==='function'")
            missing = page.evaluate(READY_HOOK)["missing"] + srv.misses
            if missing:
                errors.append(f"missing assets: {missing}")
            checks = page.evaluate("s=>window.__ev(s)", SETUP)
            page.evaluate("""()=>window.__ev('Promise.all([PIM,...ENVIMG(),room.props.find(p=>p.composite).composite.image].map(image=>image.decode()))').then(()=>true)""")
            data = page.evaluate("s=>window.__ev(s)", "t=.01;draw();cv.toDataURL('image/png')")
            (OUT / "breakfast.png").write_bytes(base64.b64decode(data.split(",", 1)[1]))
            if errors or not checks["walkable"]:
                raise RuntimeError(json.dumps({"checks": checks, "page_errors": errors}))
        finally:
            browser.close()
    report = {"checks": checks, "page_errors": errors,
              "renderer": "Playable engine; authored greeting advanced to the night node; no sprite overrides."}
    (OUT / "render_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (OUT / "README.md").write_text(
        "# Breakfast with Dad\n\n"
        "The approved diner and opposite booth seats in the playable breakfast conversation.\n"
        "Regenerate after building the game with `python tools/render_breakfast_diner.py`.\n"
        "The capture advances the real greeting dialogue and uses the gameplay renderer.\n",
        encoding="utf-8")
    print("OK: live diner breakfast rendered with Evan seated opposite Chuck")


if __name__ == "__main__":
    main()
