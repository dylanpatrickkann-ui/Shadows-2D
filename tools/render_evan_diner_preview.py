#!/usr/bin/env python3
"""Render the Evan/Chuck seating trial without changing gameplay masters."""
import base64
import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from room_editor.server import preview

REQUEST = ROOT / "art/requests/evan_diner_preview.json"
OUT = ROOT / "art/sheets/evan_diner_trial"

SETUP = """
HERO='evan';begin('breakfast');enter('diner');MENU.screen=null;dlg=[];
window.__dinerTrial={config:__CONFIG__};
window.__dinerTrial.frames=loadAtlas({cell:160,cols:4,names:['seat0','seat1','seat2','seat3']},'/repo/art/sheets/evan_diner_trial/evan_seated_trial_atlas.png');
window.__dinerTrial.originalHero=drawHero;
drawHero=function(){
 const D=window.__dinerTrial,C=D.config,P=room.props.find(p=>p.id===C.booth);
 if(!P)return D.originalHero();
 const frame=D.frames['seat'+(Math.floor(t*C.fps)%C.frames.length)];if(!frame)return;
 const seat=META.chuck_diner.seating,q=PROPR[seat.booth_cell],sc=P.m.s;
 const left=P.cx-q[2]*sc/2,top=sy(P.zf,P.elev||0)-q[3]*sc;
 ctx.save();paintedActorLight(P.cx,top+30);
 ctx.drawImage(frame[1],Math.round(left+C.anchor[0]*sc-C.ax),Math.round(top+C.anchor[1]*sc-C.ay));ctx.restore();
 for(const[x,y,w,h]of seat.foreground)ctx.drawImage(PIM,q[0]+x,q[1]+y,w,h,Math.round(left+x*sc),Math.round(top+y*sc),Math.round(w*sc),Math.round(h*sc));
};
{const P=room.props.find(p=>p.id===window.__dinerTrial.config.booth);
 p.x=P.cx;p.z=P.zf+20;p.y=0;p.hidden=true;S.run={q:[],cur:null,t:0};snapCam();}
"""

INIT = """
window.requestAnimationFrame=()=>0;window.__images=[];
const Original=window.Image;
window.Image=class extends Original{constructor(...args){super(...args);window.__images.push(this)}};
let seed=12345;Math.random=()=>((seed=(seed*1103515245+12345)%2147483648)/2147483648);
"""


def main():
    config = json.loads(REQUEST.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    source = ROOT / config["source_atlas"]
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))[config["source_meta"]]
    atlas = Image.open(source).convert("RGBA")
    cell = config["cell"]
    mask = Image.new("L", (cell, cell))
    ImageDraw.Draw(mask).polygon([tuple(p) for p in config["chair_removal_polygon"]], fill=255)
    derived = Image.new("RGBA", (len(config["frames"]) * cell, cell))
    clean = config["chair_armrest_cleanup"]
    rx, ry, rw, rh = clean["rect"]
    for index, frame in enumerate(config["frames"]):
        number = meta["names"].index(frame)
        x, y = (number % meta["cols"]) * cell, (number // meta["cols"]) * cell
        image = atlas.crop((x, y, x + cell, y + cell))
        image.putalpha(ImageChops.multiply(image.getchannel("A"), mask))
        pixels = np.array(image)
        region = pixels[ry:ry+rh, rx:rx+rw, :3].astype(np.int16)
        chair = (region.mean(-1) > clean["min_mean_rgb"]) & ((region.max(-1) - region.min(-1)) < clean["max_channel_spread"])
        pixels[ry:ry+rh, rx:rx+rw, 3][chair] = 0
        derived.paste(Image.fromarray(pixels), (index * cell, 0))
    derived.save(OUT / "evan_seated_trial_atlas.png", optimize=True)
    config["source_sha256"] = original_hash
    config["base_revision"] = os.environ.get("GITHUB_SHA", "local")
    (OUT / "placement.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    html = preview()
    hook = "reset();draw();requestAnimationFrame(loop);"
    if html.count(hook) != 1:
        raise RuntimeError("Renderer hook changed")
    html = html.replace(hook, "reset();window.__ev=s=>eval(s);")
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME_EXECUTABLE", "/usr/bin/google-chrome"),
            args=["--no-sandbox"])
        try:
            page = browser.new_page(viewport={"width": 1100, "height": 900})
            page.add_init_script(INIT)
            page.on("pageerror", lambda e: errors.append(str(e)))

            def route(request):
                url = urlparse(request.request.url)
                if url.netloc == "room.test" and url.path == "/":
                    request.fulfill(status=200, content_type="text/html", body=html)
                elif url.netloc == "room.test" and url.path.startswith("/repo/"):
                    path = (ROOT / unquote(url.path[6:])).resolve()
                    if path.is_relative_to(ROOT) and path.is_file():
                        request.fulfill(path=str(path))
                    else:
                        errors.append("Missing preview asset: " + url.path)
                        request.abort()
                else:
                    request.abort()

            page.route("**/*", route)
            page.goto("http://room.test/", wait_until="load")
            page.wait_for_function("typeof window.__ev==='function'")
            page.evaluate("source=>window.__ev(source)", SETUP.replace("__CONFIG__", json.dumps(config)))
            page.evaluate("""async()=>{
              let count=-1;
              while(count!==window.__images.length){
                count=window.__images.length;
                await Promise.all(window.__images.map(image=>image.decode()));
              }
            }""")
            for index in range(len(config["frames"])):
                expression = "t=" + str(index / config["fps"] + .01) + ";draw();cv.toDataURL('image/png')"
                data = page.evaluate("source=>window.__ev(source)", expression)
                (OUT / ("scene" + str(index) + ".png")).write_bytes(base64.b64decode(data.split(",", 1)[1]))
            check_expression = "({frames:Object.keys(window.__dinerTrial.frames).length,booth:!!room.props.find(p=>p.id===window.__dinerTrial.config.booth),chuck:!!room.npcs.find(n=>n.id==='chuck_at_booth')})"
            checks = page.evaluate("source=>window.__ev(source)", check_expression)
            if errors or checks["frames"] != len(config["frames"]) or not checks["booth"] or not checks["chuck"]:
                raise RuntimeError(json.dumps({"checks": checks, "errors": errors}))
        finally:
            browser.close()
    frames = [
        Image.open(OUT / ("scene" + str(i) + ".png")).convert("RGB")
        .crop((320, 135, 650, 330)).resize((660, 390), Image.Resampling.NEAREST)
        for i in range(len(config["frames"]))
    ]
    frames[0].save(OUT / "seated_trial.gif", save_all=True, append_images=frames[1:],
                   duration=round(1000/config["fps"]), loop=0, disposal=2, optimize=True)
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original_hash
    report = {"checks": checks, "page_errors": errors, "source_unchanged": True}
    (OUT / "render_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (OUT / "README.md").write_text(
        "# Evan opposite Chuck: seating trial\n\n"
        "Existing four-frame Study sitting animation, mirrored onto the right-hand booth seat.\n"
        "The Study chair is masked out and the booth table is drawn in front of Evan.\n"
        "His Study hair and clothes remain provisional. Gameplay and hero masters are unchanged.\n\n"
        "Regenerate with python tools/render_evan_diner_preview.py (Pillow, NumPy, Playwright).\n"
        "The exact source, mask and seat settings are in art/requests/evan_diner_preview.json.\n"
        "scene0.png is the full game render; seated_trial.gif is the four-pose close-up.\n"
        "Source hash and browser checks are recorded alongside the preview.\n",
        encoding="utf-8")
    print("OK: four seated poses rendered; source unchanged; no browser page errors")


if __name__ == "__main__":
    main()
