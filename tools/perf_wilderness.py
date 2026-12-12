#!/usr/bin/env python3
"""Measure the Wilderness EDK demonstration rooms against comparable existing scenes (same headless Chrome, same render
scale and viewport): room asset bytes on disk, decoded texture memory of the room's needs, cold load time (room entry to
art ready), CPU frame time (step + draw, median / p95 over 300 frames), ambient emitter cost, missing and late assets.

    S2D_RENDER_SCALE=2 python tools/perf_wilderness.py [--imperial] [out.json]

Headless software rendering: absolute ms are not target-hardware numbers; compare rows with each other.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests' / 'regression'))
from harness import ANCHOR, HOOK, SEED  # noqa: E402
sys.path.insert(0, str(ROOT / 'tools'))
from proto_serve import PAGE_URL, host_args, serve  # noqa: E402

SCENES = [  # name, js to enter, notes
    ('wild_clearing', "HERO='evan';begin('wildtest');p.x=jx(600);p.z=jz(300)", 'Wilderness demo, set A, ambient high'),
    ('wild_clearing_ambient_off', "HERO='evan';begin('wildtest');p.x=jx(600);p.z=jz(300);__ambOff=true", 'same, emitters disabled'),
    ('wild_mist', "HERO='evan';begin('wildtest');enter('wild_mist');p.x=jx(500);p.z=jz(290)", 'Wilderness demo, set C, fog + fireflies + lighting'),
    ('baseline_residential_street', "HERO='evan';begin('errand')", 'Level 1 start (Haven street, recipe facade)'),
    ('baseline_arkham_boulevard', "HERO='evan';begin('arkham');enter('boulevard')", 'Level 3 exterior, zoom 1, 1440 wide'),
    ('baseline_skyrail_day', "HERO='evan';begin('skyrailtest')", 'Skyrail test: kit room with res-4 moving parallax layers'),
    ('baseline_l5_train', "HERO='evan';begin('l5test')", 'Level 5 systems test: animated background layers'),
]
IMPERIAL = [  # Imperial EDK validation rooms (--imperial; design/levels/imperial_edk/INTEGRATION.md)
    ('imp_scale', "HERO='evan';begin('imptest');p.x=jx(1000);p.z=jz(300)", 'Imperial scale room: fires, plumes, 4 lights'),
    ('imp_ostet_camp', "HERO='evan';begin('imptest');enter('imp_ostet_camp');p.x=jx(800);p.z=jz(300)", 'camp, wilderness backdrop, hazed clusters'),
    ('imp_garrison', "HERO='evan';begin('imptest');enter('imp_garrison');p.x=jx(700);p.z=jz(300)", 'palisade chain, tents, fires'),
    ('imp_tavern', "HERO='evan';begin('imptest');enter('imp_tavern');p.x=jx(400);p.z=jz(300)", 'interior zoom 2, lighting'),
    ('imp_abandoned', "HERO='evan';begin('imptest');enter('imp_abandoned');p.x=jx(600);p.z=jz(300)", 'ruins, no flame'),
    ('baseline_residential_street', "HERO='evan';begin('errand')", 'Level 1 start (Haven street, recipe facade)'),
    ('wild_clearing', "HERO='evan';begin('wildtest');p.x=jx(600);p.z=jz(300)", 'Wilderness demo, set A, ambient high'),
]
if '--imperial' in sys.argv:
    sys.argv.remove('--imperial')
    SCENES = IMPERIAL

MEASURE = """async (js)=>{
  const ev=window.__ev; ev('window.__ambOff=false');
  const t0=performance.now(); ev(js);
  const draw1=()=>{};
  // wait for the room's art (cold: this page has not fetched it yet), stepping like the real loop does
  while(ev('AM.blocking()')){await new Promise(r=>setTimeout(r,20)); if(performance.now()-t0>60000)break}
  const load=performance.now()-t0;
  ev('if(window.__ambOff){AMB={rk,fx:null}}');
  for(let i=0;i<30;i++)ev('step(1/60);draw()');             // warm caches (backdrop segments, tinted frames)
  const ft=[];let amb=0;
  for(let i=0;i<300;i++){const a=performance.now();ev('step(1/60);draw()');ft.push(performance.now()-a)}
  // emitter cost alone: update + draw of the ambient set, 300 frames
  const ab=performance.now();ev('if(room.ambient&&AMB.fx){for(let i=0;i<300;i++){updAmbient(1/60);ctx.save();drawAmbient();ctx.restore()}}');amb=(performance.now()-ab)/300;
  ft.sort((a,b)=>a-b);
  // draw alone (the part that scales with art), 60 frames
  const dw=performance.now();for(let i=0;i<60;i++)ev('draw()');const draw_ms=(performance.now()-dw)/60;
  const layers=ev('room.motion?room.motion.layers.length:0'),props=ev('(room.props||[]).length');
  const S=ev('AM.summary()'),need=S.need;
  const ents=need.map(k=>ev('(()=>{const e=AM.E.get('+JSON.stringify(k)+');return e?{k:e.k,bytes:e.bytes||0,dec:e.dec||0,state:e.state}:null})()')).filter(Boolean);
  return {room:ev('rk'),draw_ms,layers,props,load_ms:load,frame_med_ms:ft[150],frame_p95_ms:ft[285],ambient_ms:amb,
    ambient_live:ev('AMB.fx?AMB.fx.stats.live:0'),need:ents,need_bytes:ents.reduce((s,e)=>s+e.bytes,0),need_decoded:ents.reduce((s,e)=>s+e.dec,0),
    decoded_total:S.decoded,missing:S.missing,late:S.late}}"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'build/perf_wilderness.json'
    from playwright.sync_api import sync_playwright
    src = (ROOT / 'engine/prototype/index.html').read_text(encoding='utf-8').replace(ANCHOR, ANCHOR + HOOK)
    rows, errors = [], []
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME_EXECUTABLE', '/usr/bin/google-chrome'),
                                args=['--no-sandbox', *host_args(srv.port)])
        for name, js, notes in SCENES:
            # a fresh page per scene: cold HTTP cache and empty asset manager, so load time and memory are per room
            ctxb = br.new_context(viewport={'width': 1100, 'height': 900})
            page = ctxb.new_page()
            page.route('http*://**', lambda r: r.abort()); page.route('http://study.test/**', lambda r: r.continue_())
            page.add_init_script(SEED)
            page.add_init_script(f"window.S2D_RENDER_SCALE={int(os.environ.get('S2D_RENDER_SCALE', '2'))};")
            page.on('pageerror', lambda e: errors.append(f'{name}: {e}'))
            page.goto(PAGE_URL); page.wait_for_function("typeof window.__ev==='function'")
            page.wait_for_function("window.__ev('AM.sharedReady()')", timeout=120000)
            r = page.evaluate(MEASURE, js)
            r.update(scene=name, notes=notes)
            rows.append(r)
            print(f"{name:30s} room {r['room']:20s} load {r['load_ms']:7.0f} ms  frame med {r['frame_med_ms']:5.2f} p95 {r['frame_p95_ms']:5.2f} ms  "
                  f"draw {r['draw_ms']:5.2f} ms ({r['layers']} motion layers, {r['props']} props)  ambient {r['ambient_ms']:.3f} ms ({r['ambient_live']} live)  room art {r['need_bytes'] / 2**20:5.1f} MB file / "
                  f"{r['need_decoded'] / 2**20:6.1f} MB decoded  missing {len(r['missing'])} late {len(r['late'])}")
            ctxb.close()
        br.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'render_scale': int(os.environ.get('S2D_RENDER_SCALE', '2')), 'rows': rows, 'errors': errors}, indent=1))
    if errors:
        print('page errors:', errors)


if __name__ == '__main__':
    main()
