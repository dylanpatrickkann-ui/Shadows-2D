#!/usr/bin/env python3
"""In-game review media for Rose's HD art (real engine, headless Chrome, render scale 2).

    python tools/build_prototype.py
    python tools/preview_rose_hd.py [--only NAME ...]

Loads the built engine/prototype/index.html with the regression harness hook, stages each shot through the engine's own
functions (begin, enter, step, drawHero) and writes art/sheets/rose_hd/review/:
  <clip>.gif            close-up movement loops at their real timing (walk both ways, jump, crouch, interlude phone
                        sequence, hospital actions, escape gestures)
  <still>.png           full 1920x1088 frames at gameplay scale (rooms, dialogue box with portrait)
  rose_hd_review.mp4    every clip in sequence (H.264), for one-pass review
Shots are art reviews of the live renderer: positions, poses and flags are staged; gameplay values are not changed.
"""
import argparse
import base64
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import which

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402
OUT = ROOT / 'art/sheets/rose_hd/review'
ANCHOR = "reset();draw();requestAnimationFrame(loop);"
HOOK = "\nwindow.__ev=(s)=>eval(s);\n"
SEED = "(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"
FPS = 30

PRELUDE = r"""
var DT=1/60;
var quiet=()=>{toast.t=0;banner=0;fade=0;if(typeof PC!=='undefined'&&PC)PC.fade=null;};
var startLevel=(lv,hero)=>{try{localStorage.removeItem(SAVE_KEY)}catch(e){};if(hero)HERO=hero;begin(lv);keys={};pressed={};quiet();bcur=null;bq=[];S.run=null;dlg=[];};
var goRoom=(id,spawn)=>{const sp=ROOMS[id].spawns[spawn];Object.assign(p,{x:sp.x,z:sp.z,y:0,vx:0,vz:0,vy:0,on:true});enter(id);S.run=null;dlg=[];snapCam();quiet();};
var cap=()=>{quiet();draw();const a=cv.toDataURL('image/jpeg',.92);const h=p.hidden;p.hidden=true;draw();const b=cv.toDataURL('image/jpeg',.92);p.hidden=h;return a+'|'+b;};
var capNpc=(id)=>{dlg=[];S.run=null;quiet();draw();const a=cv.toDataURL('image/jpeg',.92);const n=room.npcs.find(q=>q.id===id);const x=n.x;n.x+=1e5;draw();const b=cv.toDataURL('image/jpeg',.92);n.x=x;return a+'|'+b;};
var still=()=>{quiet();draw();return cv.toDataURL('image/png');};
var steps=(n)=>{for(let i=0;i<n;i++){dlg=[];S.run=null;step(DT);}dlg=[];};   // staged: entry scripts and barks are skipped
var posePlay=(n,i,fps)=>{p.pose={n,t:(i+.1)/fps,hold:1,once:true};p.vx=p.vz=0;};
"""


def pose_seq(anims, rose_fps):
    """JS snippets drawing each frame of a pose sequence, repeated to keep its real duration at FPS."""
    out = []
    for a, n in anims:
        f = rose_fps[a]
        for i in range(n):
            out += [f"posePlay('{a}',{i},{f});cap()"] * max(1, round(FPS / f))
    return out


def clips(meta):
    rf = {**meta['rose']['fps']}
    hf = {**meta['rose_hospital']['fps']}
    ra = {**meta['rose']['anims'], **meta['rose_actions']['anims'], **meta['rose_interlude']['anims']}
    ha = meta['rose_hospital']['anims']
    C = {}
    walk = lambda d: [f"keys={{{d}:true}};steps(2);cap()" for _ in range(48)]
    C['pilot_walk_both_ways'] = ("startLevel('infil','rose');goRoom('medical_plaza','from_station');p.x+=20;steps(2);", walk('right') + ["keys={};steps(20);cap()"] * 8 + walk('left') + ["keys={};steps(2);cap()"] * 8)
    C['pilot_idle'] = ("startLevel('infil','rose');goRoom('medical_plaza','from_station');p.x+=60;p.face=1;", ["steps(2);cap()"] * 42)
    C['pilot_jump'] = ("startLevel('infil','rose');goRoom('medical_plaza','from_station');p.x+=60;p.face=1;steps(4);",
                       ["steps(2);cap()"] * 6 + ["keys={jump:true};pressed={jump:1};steps(2);cap()"] + ["keys={};steps(2);cap()"] * 26 + ["keys={};steps(2);cap()"] * 10)
    C['pilot_crouch_stealth'] = ("startLevel('infil','rose');goRoom('medical_plaza','from_station');p.x+=60;p.face=1;",
                                 pose_seq([('crouch_idle', 6), ('crouch_walk', 8), ('crouch_walk', 8), ('stealth_stop', 4), ('listen', 4), ('alert', 4), ('low_cover', 4), ('stealth_interact', 2)], rf))
    C['pilot_lockpick_investigation'] = ("startLevel('infil','rose');goRoom('medical_plaza','from_station');p.x+=60;p.face=1;",
                                         pose_seq([('lockpick_ready', 4), ('lockpick_loop', 8), ('lockpick_loop', 8), ('lockpick_recover', 4), ('read', 8), ('retrieve', 6), ('examine', 2)], rf))
    C['interlude_phone_sequence'] = ("startLevel('interlude','rose');goRoom('haven_dock_alcove','rail');p.face=1;",
                                     pose_seq([('wind', 8), ('phone_answer', 4), ('phone_talk', 7), ('phone_talk', 7), ('phone_listen', 5), ('phone_listen', 5),
                                               ('phone_end', 4), ('gesture', 6), ('phone_throw', 5), ('exhale', 4), ('reaction', 4), ('turn', 5)], rf))
    C['pilot_talk_command'] = ("startLevel('infil','rose');goRoom('medical_plaza','from_station');p.x+=60;p.face=1;",
                               pose_seq([('talk', 6), ('talk', 6), ('command', 4)], {**rf, 'command': 4}))
    C['hospital_walk_both_ways'] = ("startLevel('infil','rose');goRoom('staff_corridor','reception');p.x+=30;steps(2);", walk('right') + ["keys={};steps(20);cap()"] * 8 + walk('left') + ["keys={};steps(2);cap()"] * 8)
    C['hospital_jump'] = ("startLevel('infil','rose');goRoom('staff_corridor','reception');p.x+=40;p.face=1;steps(4);",
                          ["steps(2);cap()"] * 6 + ["keys={jump:true};pressed={jump:1};steps(2);cap()"] + ["keys={};steps(2);cap()"] * 26 + ["keys={};steps(2);cap()"] * 10)
    hseq = [('idle', 7), ('crouch_idle', 3), ('crouch_walk', 6), ('crouch_walk', 6), ('listen', 2), ('staff_pass', 6), ('retrieve', 3), ('read_manifest', 3), ('restore_manifest', 3),
            ('photograph', 7), ('take_vial', 4), ('lockpick_ready', 3), ('lockpick_loop', 4), ('lockpick_loop', 4), ('lockpick_recover', 4)]
    C['hospital_actions'] = ("startLevel('infil','rose');goRoom('staff_corridor','reception');p.x-=10;p.face=1;",
                             pose_seq(hseq, {a: hf.get(a, 7 if a not in ('idle',) else 5) for a, _ in hseq}))
    esc = []
    for a, secs in [('idle', 1), ('look', 1.2), ('hip', 1), ('beckon', 1.2), ('tool', 2), ('gesture', 1), ('talk', 2), ('walk', 1)]:
        for k in range(round(secs * FPS)):
            esc.append(f"(()=>{{const n=room.npcs.find(q=>q.id==='rose');n.anim='{a}';n.animT=t-{k / FPS:.4f};return capNpc('rose')}})()")
    C['escape_gestures'] = ("startLevel('awakening');goRoom('hospital_corridor','from_room');{const n=room.npcs.find(q=>q.id==='rose');p.x=n.x-70;p.z=n.z;p.face=1;snapCam()}", esc)
    return C


def stills():
    S = {}
    S['still_station_gameplay'] = "startLevel('infil','rose');goRoom('new_innsmouth_station','from_train');p.x+=110;p.face=1;steps(30);still()"
    S['still_deck_wind'] = "startLevel('interlude','rose');goRoom('haven_dock_alcove','rail');p.face=1;posePlay('wind',3,6);still()"
    S['still_hospital_lobby'] = "startLevel('infil','rose');goRoom('research_lobby','from_plaza');p.x+=30;p.face=1;steps(30);still()"
    S['still_escape_corridor'] = "startLevel('awakening');goRoom('hospital_corridor','from_room');{const n=room.npcs.find(q=>q.id==='rose');p.x=n.x-70;p.z=n.z;p.face=1;n.anim='beckon';snapCam()};still()"
    S['dialogue_neutral'] = "startLevel('interlude','rose');goRoom('haven_dock_alcove','rail');p.face=1;posePlay('phone_talk',2,5);dlg=[{who:'Rose',s:'Good enough, I guess. Were you able to get the staff passes?'}];quiet();draw();cv.toDataURL('image/png')"
    S['dialogue_profile_left'] = "startLevel('infil','rose');goRoom('research_lobby','from_plaza');p.x+=30;p.face=-1;steps(10);dlg=[{who:'Rose',s:'Not without Durran\\'s pass.',pe:'profile_left'}];quiet();draw();cv.toDataURL('image/png')"
    S['dialogue_profile_right'] = "startLevel('infil','rose');goRoom('research_lobby','from_plaza');p.x+=30;p.face=1;steps(10);dlg=[{who:'Rose',s:'Perfect.',pe:'profile_right'}];quiet();draw();cv.toDataURL('image/png')"
    S['dialogue_with_cap'] = "startLevel('infil','rose');goRoom('new_innsmouth_station','from_train');p.x+=40;steps(10);dlg=[{who:'Rose',s:'Alright, Durran. Let\\'s see what you\\'ve got for me.',pe:'with_cap'}];quiet();draw();cv.toDataURL('image/png')"
    return S


def decode(d):
    return Image.open(io.BytesIO(base64.b64decode(d.split(',', 1)[1]))).convert('RGB')


def crop_box(boxes, size, pad):
    """A box around the hero over the whole clip (where the frame differs with the hero hidden), widescreen 1.25:1."""
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max((x1 - x0) / 1.25, y1 - y0) / 2 + pad
    W, H = size
    half = min(half, H / 2, W / 2.5)
    cx, cy = min(max(cx, half * 1.25), W - half * 1.25), min(max(cy, half), H - half)
    return tuple(round(v) for v in (cx - half * 1.25, cy - half, cx + half * 1.25, cy + half))


def run(only, video=False):
    from playwright.sync_api import sync_playwright
    import json
    meta = json.loads((ROOT / 'art/atlases/prototype/atlas_meta.json').read_text())
    html = (ROOT / 'engine/prototype/index.html').read_text(encoding='utf-8')
    if html.count(ANCHOR) != 1:
        raise SystemExit('engine anchor not found; rebuild with tools/build_prototype.py')
    html = html.replace(ANCHOR, ANCHOR + HOOK)
    OUT.mkdir(parents=True, exist_ok=True)
    chrome = os.environ.get('CHROME_EXECUTABLE') or which('google-chrome') or which('chromium')
    with serve(html) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=chrome, args=['--no-sandbox', *host_args(srv.port)])
        errors = []

        def open_page():   # a fresh page per clip: every asset is pinned, so one long session runs out of memory
            page = br.new_page(viewport={'width': 1280, 'height': 800})
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.route('http*://**', lambda r: r.abort())
            page.add_init_script(SEED)
            page.add_init_script('window.S2D_RENDER_SCALE=2;')
            page.route('http://study.test/**', lambda r: r.continue_())
            page.goto(PAGE_URL, timeout=120_000)
            page.wait_for_function("typeof window.__ev==='function'")
            page.evaluate(READY_HOOK)
            return page
        page = open_page()
        ev = lambda code: page.evaluate('c=>window.__ev(c)', PRELUDE + code)
        for name, code in stills().items():
            if only and name not in only:
                continue
            decode(ev(code)).save(OUT / f'{name}.png')
            print(f'{name}.png')
        page.close()
        for name, (setup, frames) in clips(meta).items():
            if only and name not in only:
                continue
            page = open_page()
            ev(setup)
            raw, boxes = [], []          # keep JPEG bytes and the hero's box only (full frames would exhaust memory)
            for code in frames:
                full, bare = ev(code).split('|')
                a_im, b_im = decode(full), decode(bare)
                boxes.append(ImageChops.difference(a_im, b_im).convert('L').point(lambda v: 255 if v > 14 else 0).getbbox())
                raw.append(full)
            page.close()
            box = crop_box([b for b in boxes if b], a_im.size, 90)
            side = 540
            close = []
            for full in raw:
                im = decode(full).crop(box)
                im = im.resize((round(side * im.width / im.height), side), Image.LANCZOS)
                ImageDraw.Draw(im).text((10, 8), name.replace('_', ' '), fill=(240, 230, 210))
                close.append(im)
            del raw
            (OUT / f'{name}.gif').unlink(missing_ok=True)
            gif = [im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS) for im in close[::2]]   # 15 fps, 360 px tall
            gif[0].save(OUT / f'{name}.gif', save_all=True, append_images=gif[1:], duration=round(2000 / FPS), loop=0)
            vd = OUT / '.frames' / name
            vd.mkdir(parents=True, exist_ok=True)
            for i, im in enumerate(close):
                im.save(vd / f'{i:05d}.jpg', quality=90)
            print(f'{name}.gif ({len(close)} frames)')
        if errors:
            print('page errors:', errors[:5], file=sys.stderr)
        br.close()
    if (not only or video) and which('ffmpeg') and (OUT / '.frames').is_dir():   # every clip in sequence at 30 fps, from the close-up frames of this run
        import shutil
        names = [n for n in clips(meta) if (OUT / '.frames' / n).is_dir()]
        with tempfile.TemporaryDirectory() as td:
            i, W = 0, max(Image.open(next((OUT / '.frames' / n).iterdir())).width for n in names)
            for n in names:
                for f in sorted((OUT / '.frames' / n).iterdir()):
                    im = Image.open(f)
                    canvas = Image.new('RGB', (W + W % 2, 540), (12, 10, 16))
                    canvas.paste(im, ((W - im.width) // 2, 0))
                    canvas.save(f'{td}/{i:05d}.jpg', quality=92)
                    i += 1
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{td}/%05d.jpg', '-c:v', 'libx264', '-preset', 'veryfast',
                            '-crf', '20', '-pix_fmt', 'yuv420p', str(OUT / 'rose_hd_review.mp4')], check=True)
        shutil.rmtree(OUT / '.frames')
        print('rose_hd_review.mp4')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--video', action='store_true', help='also assemble rose_hd_review.mp4 from the clips rendered so far')
    a = ap.parse_args()
    run(set(a.only or []), a.video)
