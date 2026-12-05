#!/usr/bin/env python3
"""In-game review captures for Alex's illustrated package (real engine, headless Chrome).

    python tools/build_prototype.py
    python tools/preview_alex_illustrated.py [--only NAME ...] [--scale 1|2]

Loads the built engine/prototype/index.html with the regression harness hook, stages each shot through the engine's own
functions (begin, enter, script runner, step) and saves the canvas as PNG under art/sheets/alex_illustrated/review/.
Motion shots are saved as short GIF strips sampled from consecutive game steps. Shots are art reviews of the live
renderer: positions, poses and flags are staged; gameplay values are not changed.
"""
import argparse
import base64
import io
import os
import sys
from pathlib import Path
from shutil import which

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402
OUT = ROOT / 'art/sheets/alex_illustrated/review'
ANCHOR = "reset();draw();requestAnimationFrame(loop);"
HOOK = "\nwindow.__ev=(s)=>eval(s);\n"
SEED = "(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"

# Shared helpers evaluated in the engine scope before each shot.
PRELUDE = r"""
var DT=1/60;
var quiet=()=>{toast.t=0;banner=0;fade=0;};
var startLevel=(lv,hero)=>{try{localStorage.removeItem(SAVE_KEY)}catch(e){};if(hero)HERO=hero;begin(lv);keys={};pressed={};quiet();bcur=null;bq=[];};
var flags=(...f)=>{for(const k of f)S.flags[k]=1;};
var goRoom=(id,spawn)=>{const sp=ROOMS[id].spawns[spawn];Object.assign(p,{x:sp.x,z:sp.z,y:0,vx:0,vz:0,vy:0,on:true});enter(id);snapCam();quiet();};
var at=(X,Y,face)=>{p.x=jx(X);p.z=jz(Y);p.vx=p.vz=0;if(face)p.face=face;snapCam();};
var pose=(n,tt,once)=>{p.pose={n,t:tt||0,hold:1,once:!!once};};
var run=(n)=>{for(let i=0;i<n;i++)step(DT);quiet();};
var focus=null;   // an NPC id: the close-up follows that NPC instead of the hero
var shot=()=>{dlg=[];bcur=null;bq=[];quiet();draw();const a=cv.toDataURL('image/png');let b;
  if(focus){const n=room.npcs.find(q=>q.id===focus);const x=n.x;n.x+=1e5;draw();b=cv.toDataURL('image/png');n.x=x}
  else{const h=p.hidden;p.hidden=true;draw();b=cv.toDataURL('image/png');p.hidden=h}
  draw();return a+'|'+b;};
"""


def shots():
    """name -> (setup JS, list of frame JS snippets). Each frame snippet runs after setup and returns a capture."""
    S = {}
    # Level 4: bedroom beats in the tank-top outfit, then the hoodie and the escape.
    S['l4_bedroom_tank_top'] = ("startLevel('sneak','alex');at(60,216,1);", ["shot()"])
    S['l4_stereo'] = ("startLevel('sneak','alex');", [f"at(82.5,216.5,-1);pose('stereo',{i/2.5});shot()" for i in range(6)])
    S['l4_bodyspray'] = ("startLevel('sneak','alex');flags('l4_stereo_inspected','l4_bedroom_window_open');",
                         [f"at(21.82,207.73,1);pose('bodyspray',{i/4},1);shot()" for i in range(6)])
    S['l4_dress'] = ("startLevel('sneak','alex');flags('l4_stereo_inspected','l4_bedroom_window_open','l4_darcy_interrupt_complete','l4_evan_message_read');",
                     [f"at(85.9,218.6,1);pose('dress',{i/4},1);shot()" for i in range(6)] +
                     ["flags('l4_hoodie_collected');p.pose=null;at(85.9,218.6,1);shot()"])
    S['l4_carry'] = ("startLevel('sneak','alex');flags('l4_stereo_inspected','l4_evan_message_read','l4_hoodie_collected','l4_board_collected');goRoom('upstairs_hallway','from_alex');",
                     ["at(60,215,1);shot()"] + [f"at(60,215,1);p.anim={k};p.vx=60;shot()" for k in (0, 2, 4, 6)])
    S['l4_window'] = ("startLevel('sneak','alex');flags('l4_stereo_inspected','l4_evan_message_read','l4_hoodie_collected','l4_board_collected','l4_bedroom_window_open');",
                      [f"at(33.41,199.55,-1);pose('window',{i/5},1);shot()" for i in range(6)])
    S['l4_ladder'] = ("startLevel('sneak','alex');flags('l4_bedroom_escaped','l4_hoodie_collected','l4_board_collected');goRoom('fire_escape','window');",
                      [f"at(121.36,198.18,-1);p.y={h}*K;pose('ladder',{i/6});shot()" for i, h in enumerate([50, 46, 42, 38, 35, 32])])
    S['l4_dumpster'] = ("startLevel('sneak','alex');flags('l4_bedroom_escaped','l4_hoodie_collected','l4_board_collected');goRoom('fire_escape','window');",
                        ["at(121.36,198.18,-1);p.y=31.36*K;pose('dump_drop');shot()",
                         "at(121.36,200.91,-1);p.y=27.27*K;pose('dump_lid');shot()",
                         "flags('l4_dumpster_collapsed');at(121.36,200.91,-1);p.y=12*K;pose('dump_fall');{const P=room.props.find(q=>q.id==='story_dumpster');p.hideBelow={z:P.zf,h:32.73*K}};shot()",
                         "p.hideBelow=null;at(121.36,200.91,-1);p.y=0;pose('dump_hands');shot()",
                         "at(121.36,200.91,-1);p.y=0;pose('dump_peek');shot()",
                         "p.hideBelow=null;at(125.45,210.45,-1);p.y=20.45*K;pose('dump_crawl');shot()",
                         "at(132.27,217.27,-1);p.y=0;pose('dump_step');shot()",
                         "at(132.27,217.27,1);p.y=0;pose('dump_brush');shot()"])
    S['l4_skate'] = ("startLevel('sneak','alex');flags('l4_dumpster_sequence_complete','l4_bedroom_escaped','l4_hoodie_collected','l4_board_collected');goRoom('alley_residential','from_escape');",
                     ["at(40,215,1);pose('board_set',0,1);shot()", "at(40,215,1);pose('board_set',0.3,1);shot()",
                      "p.pose=null;S.flags.l4_skate_started=1;p.board=true;at(60,215,1);keys={right:true};run(40);shot()",
                      "keys={right:true};run(10);shot()", "keys={};run(30);shot()",
                      "keys={jump:true};pressed={jump:1};run(8);shot()", "keys={};run(6);shot()"])
    S['l4_lookback'] = ("startLevel('sneak','alex');flags('l4_dumpster_sequence_complete','l4_skate_started','l4_bedroom_escaped','l4_hoodie_collected','l4_board_collected');goRoom('opening_street','from_service');p.board=true;",
                        [f"at(120,215,1);pose('lookback',{i/3},1);shot()" for i in range(6)])
    # Prologue party (hoodie default): standing, walking, casting and a dialogue gesture.
    S['prologue_hoodie'] = ("startLevel('party','alex');",
                            ["shot()", "keys={right:true};run(14);shot()", "keys={};run(30);pose('cast',0.35);shot()"])
    # Hospital: paired support walk (hero sprite) and the Alex NPC rise poses.
    S['hospital_pair'] = ("startLevel('awakening');",
                          ["(()=>{const id=Object.keys(ROOMS).find(k=>ROOMS[k].heroSprite==='evan_alex_hospital');const sp=Object.keys(ROOMS[id].spawns)[0];goRoom(id,sp);return shot()})()",
                           "keys={right:true};run(10);shot()", "run(10);shot()", "run(10);shot()"])
    S['hospital_subject_room'] = ("startLevel('awakening');flags('he_awake');run(240);focus='alex_asleep';",
                                  ["shot()", "flags('he_alex_fell','he_alex_up');focus='alex_up';run(2);shot()",
                                   "flags('he_cabinet_open');focus='alex_cabinet';run(2);shot()",
                                   "(()=>{const n=room.npcs.find(q=>q.id==='alex_cabinet');n.anim='loot';n.animT=t-1;return shot()})()",
                                   "(()=>{const n=room.npcs.find(q=>q.id==='alex_cabinet');n.anim='walk';n.walking=true;return shot()})()"])
    # Level 5 group session: Alex's vial beat.
    S['l5_vial'] = ("startLevel('study');goRoom('group_testing',Object.keys(ROOMS.group_testing.spawns)[0]);flags('l5_group_entered','l5_group_seated');run(5);focus='alex';{const n=room.npcs.find(q=>q.id==='alex');p.x=n.x-70;p.z=n.z;snapCam()}",
                    ["(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='snicker';n.animT=t;return shot()})()",
                     "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='vial_inspect';n.animT=t;return shot()})()",
                     "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='vial_drink';n.animT=t-2;return shot()})()",
                     "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='vial_after';n.animT=t-3;return shot()})()"])
    # Evan comparison at the intended camera scale (Level 4 street corner camera; Evan NPC beside Alex).
    S['compare_evan'] = ("startLevel('study');goRoom('new_innsmouth_station',Object.keys(ROOMS.new_innsmouth_station.spawns)[0]);run(2);",
                         ["(()=>{const n=room.npcs.find(q=>q.id==='alex');p.x=n.x+34;p.z=n.z;p.face=-1;snapCam();return shot()})()",
                          "(()=>{const n=room.npcs.find(q=>q.id==='alex');p.x=n.x+34;p.z=n.z;p.face=-1;n.walking=true;snapCam();return shot()})()"])
    # 2026-12-04 additional hoodie clips
    S['prologue_drunk_walk'] = ("startLevel('party','alex');",
                                [f"p.vx=80;p.anim={i / .75:.3f};shot()" for i in range(7)])
    S['hit_stagger'] = ("startLevel('party','alex');", [f"p.hurtT={.32 * (1 - (i + .5) / 6):.4f};shot()" for i in range(6)])
    S['standing_turn'] = ("startLevel('party','alex');p.face=-1;", [f"p.turnFx={{t0:t-{i / 8 + .01:.3f},to:-1}};p.face=-1;shot()" for i in range(6)] + ["p.turnFx=null;p.face=-1;shot()"])
    for clip in ('instability', 'pickup', 'getup'):
        S[f'clip_{clip}'] = ("startLevel('party','alex');", [f"pose('{clip}',{i / 5 + .01:.3f},1);shot()" for i in range(6)])
    S['l5_study_collapse'] = ("startLevel('study');goRoom('group_testing',Object.keys(ROOMS.group_testing.spawns)[0]);flags('l5_group_entered','l5_group_seated');run(5);focus='alex';{const n=room.npcs.find(q=>q.id==='alex');p.x=n.x-70;p.z=n.z;snapCam()}",
                              ["(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='seat';n.animT=t;return shot()})()",
                               "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='vial_after';n.animT=t-5;return shot()})()",
                               "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='slump';n.animT=t;return shot()})()",
                               "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='slump';n.animT=t-1;return shot()})()",
                               "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='floor';n.animT=t;return shot()})()",
                               "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='floor';n.animT=t-.8;return shot()})()",
                               "(()=>{const n=room.npcs.find(q=>q.id==='alex');n.anim='floor';n.animT=t-3;return shot()})()"])
    return S


def run(only, scale, shot_set=None, out=None):
    from playwright.sync_api import sync_playwright
    html = (ROOT / 'engine/prototype/index.html').read_text(encoding='utf-8')
    if html.count(ANCHOR) != 1:
        raise SystemExit('engine anchor not found; rebuild with tools/build_prototype.py')
    html = html.replace(ANCHOR, ANCHOR + HOOK)
    OUT = out or globals()['OUT']
    OUT.mkdir(parents=True, exist_ok=True)
    chrome = os.environ.get('CHROME_EXECUTABLE') or which('google-chrome') or which('chromium')
    written = []
    with serve(html) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=chrome, args=['--no-sandbox', *host_args(srv.port)])
        for name, (setup, frames) in (shot_set or shots()).items():
            if only and name not in only:
                continue
            page = br.new_page(viewport={'width': 1280, 'height': 800})
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.route('http*://**', lambda r: r.abort())
            page.add_init_script(SEED)
            page.add_init_script(f'window.S2D_RENDER_SCALE={scale};')
            page.route('http://study.test/**', lambda r: r.continue_())   # page + repo artwork (tools/proto_serve.py)
            page.goto(PAGE_URL, timeout=120_000)
            page.wait_for_function("typeof window.__ev==='function'")
            page.evaluate(READY_HOOK)                                     # all artwork loaded and pinned
            page.evaluate('c=>window.__ev(c)', PRELUDE + setup)
            page.wait_for_timeout(1200)          # lazily loaded outfit/scene atlases decode
            images, boxes = [], []
            for code in frames:
                data = page.evaluate('c=>window.__ev(c)', PRELUDE + code)
                full, bare = [Image.open(io.BytesIO(base64.b64decode(d.split(',', 1)[1]))).convert('RGB') for d in data.split('|')]
                images.append(full)
                boxes.append(ImageChops.difference(full, bare).convert('L').point(lambda v: 255 if v > 12 else 0).getbbox())
            boxes = [b for b in boxes if b]
            if boxes:                            # close-up around the hero (where the frame differs with the hero hidden)
                x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
                x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                half = max(x1 - x0, y1 - y0) / 2 + 60 * scale
                crop = tuple(round(v) for v in (cx - half, cy - half, cx + half, cy + half))
                close = [im.crop(crop) for im in images]
                tw = 360
                sheet = Image.new('RGB', (tw * len(close), tw))
                for i, im in enumerate(close):
                    sheet.paste(im.resize((tw, tw), Image.LANCZOS), (i * tw, 0))
                sheet.save(OUT / f'{name}_closeup.png')
            if errors:
                print(name, 'page errors:', errors[:3], file=sys.stderr)
            if len(images) == 1:
                path = OUT / f'{name}.png'
                images[0].save(path)
            else:
                path = OUT / f'{name}.gif'
                small = [im.resize((im.width // 2, im.height // 2), Image.LANCZOS) for im in images]   # whole frame at half size
                small[0].save(path, save_all=True, append_images=small[1:], duration=320, loop=0)
                strip = Image.new('RGB', (images[0].width * len(images) // 2, images[0].height // 2))
                for i, im in enumerate(images):
                    strip.paste(im.resize((im.width // 2, im.height // 2)), (i * im.width // 2, 0))
                strip.save(OUT / f'{name}_strip.png')
            written.append(path)
            page.close()
        br.close()
    for p in written:
        print(p.relative_to(ROOT))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--scale', type=int, default=2)
    a = ap.parse_args()
    run(set(a.only or []), a.scale)
