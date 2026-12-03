#!/usr/bin/env python3
"""DEV ONLY (needs Playwright + Chromium): compare tools/render_room.py with the real engine, full room.

    python tools/render_room_parity.py <level> <room> [--seated] [--keep DIR]
    python tools/render_room_parity.py --all [--keep DIR]

Draws the room in the real engine with its canvas enlarged to the whole room (camera rooms: bounds x zoom; legacy
rooms: max(room width, 960) x 544 with the parallax sky pinned to camera x=0, as render_room.py does), with HUD and
play-state overlays off, the hero at the same spawn and height, and dancers at their first-frame facing. Then renders
the same room with render_room.py and prints the share of pixels that differ by more than 16/255. Use it after engine
changes to catch drift between the engine and the Pillow port. The engine is loaded through the room editor's
preview builder (tools/room_editor/server.py), plus the level's LEVELS style options so backdrops match the game.
Exit 1 if any room is above --tolerance (percent of pixels off by more than 16/255, default 0.25).
"""
import argparse
import base64
import json
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import render_room  # noqa: E402
import render_room_browser as browser  # noqa: E402
from roomrender.engine import Engine  # noqa: E402

HOOK = r"""
window.__fullRoom=(o)=>{
  const src=roomEditor.srcRoom();
  // the editor builds levels without the LEVELS style options; rebuild this room the way the game does
  if(o.style&&Object.keys(o.style).some(k=>k!=='grid')){const R=buildLevel(roomEditor.source,{style:{[rk]:o.style}})[rk];ROOMS[rk]=R;room=R;}
  const sp=room.spawns[o.spawn];
  if(o.hideHero||!sp)p.hidden=true;else{p.x=sp.x;p.z=sp.z;p.y=Math.max(0,topUnder(p.x,p.z));}
  if(o.seat){S.heroSeat=room.heroSeating.dialogue;dlg=[{who:'',s:'...'}];}
  room.npcs.forEach((n,i)=>{if(n.dance){const j=(src.npcs||[])[i];n.face=j&&j.facing==='right'?1:-1;}});
  if(o.fog)room.fog=roomFog({fog:o.fog,floor:src.floor});
  S.drunk=false;t=o.time;ui=()=>{};drawUI=()=>{};drawUtilityModal=()=>{};drawCineFade=()=>{};drawSanityFx=()=>{};
  drawUtilityWorld=()=>{};drawPerception=()=>{};roomEditor.guides=false;
  const C=room.camCfg;
  if(o.camera){cv.width=W;cv.height=H;snapCam();if(o.camX!=null){camX=o.camX;camRoom=rk;}}
  else if(C){cv.width=Math.ceil((C.b.x1-C.b.x0)*C.zoom);cv.height=Math.ceil((C.b.y1-C.b.y0)*C.zoom);snapCam();}
  else{cv.width=Math.max(Math.ceil(room.w),W);cv.height=H;if(room.env&&room.env.sky)room.env.par=1;
       for(const k in skyCache)delete skyCache[k];camX=0;camY=0;camRoom=rk;}
  for(const k in bgCache)delete bgCache[k];
  draw();
  return cv.toDataURL('image/png');
};
"""
DINER_TINT = "ctx.fillStyle='rgba(255,190,110,.07)';ctx.fillRect(0,0,W,H)"


def engine_capture(page_src, doc, room, opts):
    from playwright.sync_api import sync_playwright
    errors = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        try:
            page = br.new_page()
            page.add_init_script(browser.INIT)
            page.on('pageerror', lambda e: errors.append(str(e)))

            def route(req):
                u = urlparse(req.request.url)
                if u.netloc != 'room.test':
                    return req.abort()
                if u.path == '/':
                    return req.fulfill(status=200, content_type='text/html', body=page_src)
                path = (ROOT / unquote(u.path[len('/repo/'):])).resolve()
                if path.is_relative_to(ROOT) and path.is_file():
                    return req.fulfill(path=str(path))
                errors.append('missing ' + u.path)
                req.abort()
            page.route('**/*', route)
            page.goto('http://room.test/', wait_until='load')
            page.wait_for_function("typeof window.__fullRoom==='function'")
            page.evaluate('a=>window.roomEditor.load(...a)', [doc, room])
            page.evaluate("""async()=>{let c=-1;while(c!==window.__images.length){c=window.__images.length;
                await Promise.all(window.__images.map(im=>im.decode()));}}""")
            url = page.evaluate('o=>window.__fullRoom(o)', opts)
            page.evaluate("""async()=>{await Promise.all(window.__images.map(im=>im.decode()));}""")
            url = page.evaluate('o=>window.__fullRoom(o)', opts)  # again, now that every lazy image is decoded
        finally:
            br.close()
    if errors:
        raise RuntimeError('; '.join(errors))
    import io
    return Image.open(io.BytesIO(base64.b64decode(url.split(',', 1)[1]))).convert('RGB')


def compare(level, room, seated=False, keep=None, src=None, fog=None, camera=False, time=0.0):
    out_new = Path(keep or '/tmp') / ('%s_%s_pillow.png' % (level, room.replace(',', '_')))
    path, r = render_room.render(level, room, out_new, seated=seated, fog=fog, camera=camera, time=time)
    fog = render_room.load_fog(fog)
    doc = json.loads(render_room.level_path(level).read_text(encoding='utf-8'))
    E = Engine()
    style = E.level_style(E.level_constant(render_room.level_path(level))).get(room, {})
    ref = engine_capture(src, doc, room, {'spawn': r.spawn, 'time': time, 'seat': seated, 'hideHero': r.p.hidden,
                                          'style': style, 'fog': fog, 'camera': camera,
                                          'camX': r.camX if camera else None})
    if keep:
        ref.save(Path(keep) / ('%s_%s_engine.png' % (level, room.replace(',', '_'))))
    a = np.asarray(ref).astype(int)
    b = np.asarray(Image.open(path).convert('RGB')).astype(int)
    if a.shape != b.shape:
        return None, 'size engine %s vs pillow %s' % (a.shape[:2], b.shape[:2])
    d = np.abs(a - b).max(axis=2)
    return float((d > 16).mean() * 100), 'max diff %d' % d.max()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('level', nargs='?')
    ap.add_argument('room', nargs='?')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--seated', action='store_true')
    ap.add_argument('--keep', help='Directory to keep both PNGs')
    ap.add_argument('--fog', help='Room "fog" object (JSON file or inline) applied to the room in both renderers')
    ap.add_argument('--camera', action='store_true', help='Compare the 960x544 camera frame at the hero instead of the whole room')
    ap.add_argument('--time', type=float, default=0)
    ap.add_argument('--tolerance', type=float, default=.25,
                    help='Max %% of pixels off by >16/255 (default .25: nearest-neighbour seams on non-integer sprite scales and fallback-font text)')
    a = ap.parse_args()
    src = browser.preview_source().replace('window.__captureRoom=', HOOK + '\nwindow.__captureRoom=')
    # compares against the Pillow port at game scale: browser.INIT pins render scale 1 (cv.width = logical size here)
    # the engine tints only the 960x544 screen rect; the full-room canvas must be tinted whole, like the screen
    src = src.replace(DINER_TINT, "ctx.fillStyle='rgba(255,190,110,.07)';ctx.fillRect(0,0,cv.width,cv.height)")
    if a.keep:
        Path(a.keep).mkdir(parents=True, exist_ok=True)
    jobs = []
    if a.all:
        for f in sorted((ROOT / 'content/levels').glob('*/*.level.json')):
            if not f.parent.name.startswith('_'):
                jobs += [(f.parent.name, r['id']) for r in json.loads(f.read_text(encoding='utf-8'))['rooms']]
    elif a.level and a.room:
        jobs = [(a.level, a.room)]
    else:
        ap.error('give <level> <room> or --all')
    bad = 0
    for level, room in jobs:
        try:
            pct, info = compare(level, room, a.seated, a.keep, src, fog=a.fog, camera=a.camera, time=a.time)
        except Exception as e:  # report and continue
            pct, info = None, 'error: %s' % e
        flag = 'OK ' if pct is not None and pct <= a.tolerance else 'BAD'
        bad += flag == 'BAD'
        print('%s %-24s %-24s %s %s' % (flag, level, room, '-' if pct is None else '%.3f%%' % pct, info), flush=True)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
