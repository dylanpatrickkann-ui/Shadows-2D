#!/usr/bin/env python3
"""In-game review captures of Alex's combat art (real engine, headless Chrome, render scale 2).

    python tools/build_prototype.py
    python tools/preview_alex_combat.py [--only NAME ...] [--face -1]

Stages every combat state and Art through the engine's own functions on the enemy-AI test level (aitest), steps the
game at 60 FPS and saves strips of consecutive frames (cropped around Alex and his effects) under
art/sheets/alex_combat/review/. Enemies are held still; gameplay values are not changed.
"""
import argparse
import base64
import io
import os
import sys
from pathlib import Path
from shutil import which

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402
OUT = ROOT / 'art/sheets/alex_combat/review'
ANCHOR = "reset();draw();requestAnimationFrame(loop);"
HOOK = "\nwindow.__ev=(s)=>eval(s);\n"
SEED = "(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"

PRELUDE = r"""
var DT=1/60;
var quiet=()=>{toast.t=0;banner=0;fade=0;};
var start=(face)=>{try{localStorage.removeItem(SAVE_KEY)}catch(e){};HERO='alex';begin('aitest');keys={};pressed={};quiet();bcur=null;bq=[];S.dis=new Set();
  S.flags.awakening_alex=1;S.flags.power_devour_alex=1;S.flags.power_chronokinesis_alex=1;S.flags.power_time_stop_alex=1;syncStoryGrants();
  room.enemies=[];room.aiShots=[];room.aiZones=[];S.art=null;S.freeze=null;p.x=room.w*.4;p.z=(zr()[0]+zr()[1])/2;p.y=0;p.vx=p.vz=0;p.on=true;p.face=face||1;p.inv=0;snapCam();};
var spawnE=(k,dx,dz)=>{const m={id:null,k,x:p.x+dx,z:p.z+(dz||0),x0:30,x1:room.w-30};initEnemy(m);m.hp=m.max=9999;m.x=p.x+dx;m.z=p.z+(dz||0);room.enemies.push(m);
  if(m.ai){aiGoto(m,m.ai.fallback||m.ai.engage);m.t=99;m.aggro=true;for(const k in m.ai.attacks)m.cds[k]=99;m.rcd={};for(let i=0;i<9;i++)m.rcd[i]=99}else{m.state='stall';m.t=99}return m};
var learnA=(...ids)=>{for(const a of ids)learn(HERO,a,'story')};
var slotA=aid=>{const ch=CH();ch.loadout[0]=aid;ch.cds[aid]=0;return 0};
var run=(n)=>{for(let i=0;i<n;i++){hitstop=0;while(dlg.length)dlg.shift();step(DT)}quiet()};
var hold=()=>{for(const e of room.enemies){if(e.ai){e.t=99;for(const k in e.ai.attacks)e.cds[k]=99}}};
var shot=()=>{quiet();dlg=[];draw();const a=cv.toDataURL('image/png');const h=p.hidden;p.hidden=true;const sv=CVFX._live.splice(0);draw();const b=cv.toDataURL('image/png');CVFX._live.push(...sv);p.hidden=h;draw();return a+'|'+b};
"""

E = "construct_drone"


def shots(face):
    f = face
    S = {}
    # (setup, [per-capture JS: advance + shot])
    seq = lambda n, every=2: [f"run({every});hold();shot()" for _ in range(n)]
    S['combat_entry_idle'] = (f"start({f});S.combatT=0;S.inCombat=false;run(2);spawnE('{E}',{f}*160);", seq(14, 3))
    S['combo_jab_cross_hook'] = (f"start({f});spawnE('{E}',{f}*40);S.combatT=9;run(40);ACOMBAT._st.finN=0;startAttack(0);", [f"if(p.atk)p.atk.queued=true;run(2);hold();shot()" for _ in range(24)])
    S['finisher_kick'] = (f"start({f});spawnE('{E}',{f}*62);S.combatT=9;run(40);ACOMBAT._st.finN=0;p.atk=null;startAttack(2);", seq(12, 2))
    S['finisher_uppercut'] = (f"start({f});spawnE('{E}',{f}*30);S.combatT=9;run(40);ACOMBAT._st.finN=1;startAttack(2);", seq(12, 2))
    S['hit_light'] = (f"start({f});const e=spawnE('{E}',{f}*30);S.combatT=9;run(30);Math.random=()=>.999;hurtPlayer(e,.2);", seq(10, 2))
    S['hit_heavy'] = (f"start({f});const e=spawnE('{E}',{f}*30);S.combatT=9;run(30);Math.random=()=>.999;hurtPlayer(e,1.6);", seq(10, 2))
    S['evade'] = (f"start({f});const e=spawnE('{E}',{f}*30);S.combatT=9;run(30);Math.random=()=>0;hurtPlayer(e,1);Math.random=()=>.5;", seq(10, 2))
    S['knockdown_recovery'] = (f"start({f});const e=spawnE('{E}',{f}*30);S.combatT=9;run(30);Math.random=()=>.999;p.hp=1;hurtPlayer(e,3);", seq(28, 4))
    for aid, extra, n, ev in (('shadow_strike', '', 14, 2), ('shadow_bolt', "learnA('shadow_bolt');", 18, 2), ('alex_shadow_grasp', "learnA('alex_shadow_grasp');", 18, 2),
                              ('alex_savage_rush', "learnA('alex_savage_rush');", 16, 2), ('alex_gnashing_maw', "learnA('alex_gnashing_maw');", 18, 2),
                              ('alex_shadow_step', '', 12, 2), ('time_stop', '', 14, 2)):
        dist = 230 if aid in ('shadow_bolt', 'alex_shadow_grasp') else 140 if aid == 'alex_savage_rush' else 50
        S[aid] = (f"start({f});{extra}spawnE('{E}',{f}*{dist});S.combatT=9;run(30);CH().sanity=100;useArt(slotA('{aid}'));", seq(n, ev))
    S['claw_form'] = (f"start({f});CH().mods.push('shadow_claw');spawnE('{E}',{f}*50);S.combatT=9;run(30);useArt(slotA('shadow_strike'));", seq(14, 2))
    S['frenzy'] = (f"start({f});learnA('alex_savage_rush','alex_frenzy');CH().mods.push('alex_frenzy');spawnE('{E}',{f}*90);S.combatT=9;run(30);useArt(slotA('alex_savage_rush'));", seq(22, 1))
    S['devour'] = (f"start({f});CH().toggles.devour=1;const e=spawnE('{E}',{f}*45);S.combatT=9;run(30);e.hp=1;artDamage(e,{{multiplier:1,damage_type:'physical'}});", seq(12, 3))
    for band, san in (('lucid', 90), ('strained', 55), ('fraying', 25), ('breaking', 5)):
        S['sanity_' + band] = (f"start({f});S.combatT=0;S.inCombat=false;CH().sanity={san};ACOMBAT._st.nextAmb=0;run(30);", seq(10, 18))
    return S


def crop_pair(a, b, pad=40):
    d = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).convert('L').point(lambda v: 255 if v > 12 else 0)
    return d.getbbox()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--face', type=int, default=1)
    ap.add_argument('--scale', type=int, default=2)
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    src = (ROOT / 'engine/prototype/index.html').read_text(encoding='utf-8').replace(ANCHOR, ANCHOR + HOOK)
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME_EXECUTABLE') or which('google-chrome') or which('chromium'),
                                args=['--no-sandbox', *host_args(srv.port)])
        page = br.new_page(viewport={'width': 1920, 'height': 1088})
        page.route('http*://**', lambda r: r.abort())
        page.add_init_script(SEED)
        page.add_init_script(f'window.S2D_RENDER_SCALE={args.scale};')
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.route('http://study.test/**', lambda r: r.continue_())
        page.goto(PAGE_URL, timeout=90_000)
        page.wait_for_function("typeof window.__ev==='function'")
        page.evaluate(READY_HOOK)
        for name, (setup, caps) in shots(args.face).items():
            if args.only and name not in args.only:
                continue
            page.evaluate("c=>window.__ev(c)", PRELUDE + "window.__n=0;" + setup)
            frames = []
            for c in caps:
                r = page.evaluate("c=>window.__ev(c)", PRELUDE + c)
                a, b = r.split('|')
                A = Image.open(io.BytesIO(base64.b64decode(a.split(',')[1])))
                B = Image.open(io.BytesIO(base64.b64decode(b.split(',')[1])))
                frames.append((A, crop_pair(A, B)))
            boxes = [bb for _, bb in frames if bb]
            if not boxes:
                print(name, 'no hero pixels found')
                continue
            x0 = min(b[0] for b in boxes) - 16
            y0 = min(b[1] for b in boxes) - 16
            x1 = max(b[2] for b in boxes) + 16
            y1 = max(b[3] for b in boxes) + 16
            w, h = x1 - x0, y1 - y0
            cols = min(len(frames), 8)
            rows = (len(frames) + cols - 1) // cols
            sheet = Image.new('RGB', (w * cols, h * rows), (0, 0, 0))
            dr = ImageDraw.Draw(sheet)
            for i, (A, _) in enumerate(frames):
                sheet.paste(A.crop((x0, y0, x1, y1)).convert('RGB'), ((i % cols) * w, (i // cols) * h))
                dr.text(((i % cols) * w + 4, (i // cols) * h + 4), str(i), fill=(255, 255, 0))
            suffix = '' if args.face == 1 else '_left'
            sheet.save(OUT / f'{name}{suffix}.webp', quality=82, method=4)
            print(name, sheet.size)
        br.close()
    if errors:
        print('PAGE ERRORS:', *errors[:10], sep='\n  ')
        sys.exit(1)


if __name__ == '__main__':
    main()
