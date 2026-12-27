#!/usr/bin/env python3
"""The current JavaScript engine as the reference ("oracle") for the experimental Godot runtime.

    python tools/godot/oracle.py tables                       # engine/godot/tables/engine_tables.json
    python tools/godot/oracle.py traces [level ...]           # tests/godot/golden/<level>.trace.json.gz
    python tools/godot/oracle.py geometry                     # tests/godot/golden/geometry.json.gz (every Act I room)
    python tools/godot/oracle.py frames [level|level__room]   # build/godot/frames_js/*.png (not committed)
    python tools/godot/oracle.py moments                      # build/godot/moments_js/*.png (not committed)
    python tools/godot/oracle.py perf [level ...]             # build/godot/perf_js.json (not committed)
    python tools/godot/oracle.py backdrops                    # engine/godot/data/backdrops/*.webp (not committed)

The built page is loaded in headless Chrome exactly as tests/regression/harness.py does (same hook, same seeded Math.random)
and is only READ or played through its own input function. Nothing here changes engine/prototype.

tables    What the runtime needs and content/ does not hold yet, because it is written as JavaScript in index.code.html:
          the level table, atlas registrations, kit image list, prop-board cells, room styles, legacy NPC names. The list is
          the migration's "move this into content/" backlog.
traces    The campaign player of tests/e2e/player.js plays a level at 30 steps/s through press(); inputs and the state after
          every step are recorded. engine/godot/tests replays the inputs and compares.
"""
import gzip
import json
import os
import re
import sys
from contextlib import contextmanager
from pathlib import Path
from shutil import which

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "regression")]
from harness import ANCHOR, HOOK, SEED  # noqa: E402
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402

PAGE = ROOT / "engine" / "prototype" / "index.html"
GOLD = ROOT / "tests" / "godot" / "golden"
OUT = ROOT / "build" / "godot"
CAMPAIGN = json.loads((ROOT / "content/campaigns/book_one.campaign.json").read_text(encoding="utf-8"))["levels"]
ATLAS_HOOK = "function loadAtlas(m,src,out={},skip,scope='shared'){"
ATLAS_LOG = ATLAS_HOOK + "(window.__atlas=window.__atlas||[]).push({m,src:String(src).replace(/^@asset:/,''),out,skip:skip?[...skip]:null});"


@contextmanager
def page(scale=1, pin=True, args=()):
    from playwright.sync_api import sync_playwright
    src = PAGE.read_text(encoding="utf-8")
    for anchor in (ANCHOR, ATLAS_HOOK):
        if src.count(anchor) != 1:
            raise SystemExit(f"anchor not found exactly once in {PAGE}: {anchor[:60]}")
    src = src.replace(ANCHOR, ANCHOR + HOOK).replace(ATLAS_HOOK, ATLAS_LOG)
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
                                args=["--no-sandbox", *host_args(srv.port), *args])
        pg = br.new_page(viewport={"width": 1960, "height": 1200})
        pg.set_default_timeout(1_800_000)
        pg.route("http*://**", lambda r: r.abort())
        pg.route("http://study.test/**", lambda r: r.continue_())
        # the page's own loop never runs: every step is taken by a probe
        pg.add_init_script(SEED.replace("(()=>{let s=12345;", "(()=>{let s=12345;window.__seed=v=>{s=v};window.__rng=()=>s;")
                           + f"window.S2D_RENDER_SCALE={scale};window.requestAnimationFrame=()=>0;")
        pg.on("pageerror", lambda e: print("page error:", e, file=sys.stderr))
        pg.goto(PAGE_URL)
        pg.wait_for_function("typeof window.__ev==='function'")
        if pin:
            pg.evaluate(READY_HOOK)
        yield lambda code: pg.evaluate("c=>window.__ev(c)", code)
        br.close()


def dump(path, value, gz=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    if gz:
        path.write_bytes(gzip.compress(text.encode(), 9, mtime=0))
    else:
        path.write_text(json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")


TABLES = r"""(()=>{
 for(const k in LAZY_SHEETS)ensureSheet(k,true);for(const c in LAZY_CASTS)regCast(c);
 const calls=window.__atlas,atlases=calls.map(c=>({src:c.src,cell:c.m.acell||c.m.cell,cw:c.m.acw||c.m.cw||c.m.acell||c.m.cell,res:c.m.res||1,cols:c.m.cols,names:c.m.names,skip:c.skip,
   left:Object.assign({},...Object.values(c.m.chars||{}).map(x=>x.left||{}))}));
 const sets=o=>{const r={};for(const k in o){const L=[];calls.forEach((c,i)=>{if(c.out===o[k])L.push(i)});if(L.length)r[k]=L}return r};
 const levels={};for(const id in LEVEL_BY_ID){const L=LEVELS[LEVEL_BY_ID[id]];if(!L)continue;const o={key:LEVEL_BY_ID[id]};for(const k in L)if(k!=='rooms'&&typeof L[k]!=='function'&&L[k]!==undefined&&L[k]!==null)o[k]=L[k];
   o.styles={};for(const r in L.rooms)o.styles[r]={d:L.rooms[r].d,grid:L.rooms[r].grid};levels[id]=o}
 const meta={};for(const k in META){const m=META[k];if(!m||typeof m!=='object'||Array.isArray(m)||(!m.anims&&m.cell==null))continue;const o={};for(const f of ['cell','cw','ax','ay','res','anims','fps','hold_last','no_mirror','no_shadow','restart_on_change','role','seating','eye'])if(m[f]!==undefined)o[f]=m[f];
   if(m._cast)o._cast=m._cast;meta[k]=o}
 return {levels,atlases,spr:sets(SPR),nsh:sets(NSH),ns:sets({npc:NS}).npc||[],chk:sets({chk:CHK}).chk||[],castset:sets(CASTSET),meta,
   kit_images:ENVIMG().map(i=>AM.byImg.get(i)||null),anims:HANIM,propr:PROPR,charmap:CHARMAP,charname:CHARNAME,npcgest:NPCGEST,keyname:KEYNAME,
   kit_im:KITQ.reduce((o,[c,n])=>{const f=HENV.frames[n];if(f)o[c]=f.im||0;return o},{}),
   k:{K,FY0,FT,D,W,H,FW,FD,AX,AY,CAM_HEADROOM,CAM_FOLLOW_BODY,CINE_SKIP_HOLD,CINE_WATCHDOG}}
})()"""

RECORDER = r"""(()=>{const R=window.__REC={on:false,f:0,keys:[],st:[],lines:[],flagsets:[]};
 const press0=press;press=function(k,down){if(R.on&&!!keys[k]!==!!down)R.keys.push([R.f,k,down?1:0]);return press0(k,down)};
 const idx=(L,v)=>{let i=L.indexOf(v);if(i<0){i=L.length;L.push(v)}return i};
 const q=v=>Number.isFinite(v)?Math.round(v*1e4)/1e4:null;
 const step0=step;step=function(dt){if(!R.on)return step0(dt);const s0=window.__rng();const key=LEVEL;step0(dt);
   // what the page's loop would do next: draw() settles the camera, moves ambient props and lets a dissolve take its snapshot
   if(running){updateAmbientProps();camFrame();if(CX&&CX.phase==='out'&&CX.want&&!CX.snap&&S.cine===CX.C)CX.snap={width:0,height:0}}
   const d=dlg[0],E=(room.enemies||[]).map(e=>[q(e.x),q(e.z),q(e.y),Math.round(e.hp*100)/100,e.dead?1:0,String(e.ai?(e.ph?e.atkId+':'+e.ph:e.st):e.state)]),N=npcsHere().map(n=>[n.id,q(n.x),q(n.z),n.face]);
   R.st.push([idx(R.rooms=R.rooms||[],R.level?rk:levelIdOf(LEVEL)+'/'+rk),q(p.x),q(p.z),q(p.y),q(p.vx),q(p.vz),q(p.vy),p.face,q(p.hp),q(camX),q(camY),q(V.zoom),q(t),
     d?idx(R.lines,(d.who||'')+'|'+d.s+'|'+(d.sel??'')):-1,S.cine?idx(R.cines=R.cines||[],S.cine.id):-1,idx(R.flagsets,Object.keys(S.flags).sort().join(',')),
     p.atk?p.atk.n+':'+p.atk.ph:'',p.dash?1:0,bcur?idx(R.barks=R.barks||[],bcur.s):-1,PC&&PC.fade?q(PC.fade.v):0,E,N,window.__rng(),...(R.extra?[R.extra()]:[])]);R.f++;
   if((R.level&&LEVEL!==R.level)||!running){R.on=false;R.ended=levelIdOf(LEVEL)}};
 return 1})()"""


def do_tables():
    from build_prototype import master_value
    from proto_map import MAP
    kits = []   # which image a kit's frames use is decided in the page: ask it about one frame of every kit
    for name, (kind, rel, *opt) in MAP.items():
        v = master_value(kind, rel, *opt) if kind == "file" else None
        if isinstance(v, dict) and isinstance(v.get("frames"), dict) and v["frames"]:
            kits.append([name, next(iter(v["frames"]))])
    with page(pin=False) as ev:
        dump(ROOT / "engine/godot/tables/engine_tables.json", ev(TABLES.replace("KITQ", json.dumps(kits))))


def bot_code():
    d = ROOT / "tests" / "e2e"
    routes = (d / "routes.js").read_text(encoding="utf-8")
    src = (d / "player.js").read_text(encoding="utf-8")
    # the player shakes itself loose with Math.random(): give it its own stream, so the recorded one is the game's alone
    own = "let __br=99;const __bot=()=>(__br=(__br*16807)%2147483647)/2147483647;"
    return src.replace("Math.random()", "__bot()").replace("const DT = 1 / 30,", own + "const DT = 1 / 30,", 1).replace("/*ROUTES*/", routes)


def do_traces(levels):
    """One trace per level (a fresh start, as from the Testing menu) and "act1": New Game to the end card in one run, which
    also covers what is carried from level to level."""
    for lv in levels or [*CAMPAIGN, "act1"]:
        whole = lv == "act1"
        with page() as ev:   # a page per level: no state survives from the level before
            ev(RECORDER)
            ev(bot_code())
            res = ev(r"""(async()=>{const id=%s,whole=%s,R=window.__REC,k=LEVEL_BY_ID[id];window.__seed(12345);const pl=LEVELS[k];HERO=pl.hero||(pl.party||['evan'])[0];
              begin(k);window.__seed(12345);R.level=whole?null:k;const start={hero:HERO,room:rk,x:p.x,z:p.z};R.on=true;
              const o={skip:false,drawEvery:1e9,patience:6,stopWhen:()=>!R.on||R.f>30*3600};let out=await BOT.play(o);
              // a completion card that leads on (the prologue's): press Continue, as tests/e2e/scenarios.py does
              while(whole&&!running&&LEVELS[LEVEL].end&&LEVELS[LEVEL].end.next&&!S.flags.act1_complete){R.keys.push([R.f,'continue_card',1]);continueCard();R.on=true;out=await BOT.play(o)}
              R.on=false;
              return {level:id,whole,dt:1/30,seed:12345,start,how:out.how,ended:R.ended||null,stuck:out.stuck?JSON.stringify(out.stuck).slice(0,400):null,ko:BOT.L.ko,
                keys:R.keys,rooms:R.rooms,lines:R.lines,cines:R.cines||[],flagsets:R.flagsets,barks:R.barks||[],
                fields:['room','x','z','y','vx','vz','vy','face','hp','camx','camy','zoom','t','line','cine','flags','atk','dash','bark','fade','enemies','npcs','rng'],states:R.st}})()""" % (json.dumps(CAMPAIGN[0] if whole else lv), json.dumps(whole)))
        print(f"{lv}: {len(res['states'])} steps, {res['how']}, ended in {res['ended']}, stuck={res['stuck']}")
        dump(GOLD / f"{lv}.trace.json.gz", res, gz=True)


# Arts: what the story playthrough never presses. A seeded random fighter per loadout, against tough enemies of the AI test level.
ARTS = {
    "arts_evan_shadow": ("evan", "ai_yard", "ai_squad", ["shadow_strike", "shadow_bolt", "evan_shadow_cleave", "evan_shadow_counter", "evan_shadow_lance", "evan_sketch_snare"], []),
    "arts_evan_sketch": ("evan", "ai_foundry", "ai_foreman", ["evan_sketch_ward", "evan_falling_weight", "shadow_strike", "evan_shadow_counter", "shadow_bolt", "evan_shadow_lance"],
                         ["shadow_blade", "evan_riposte", "evan_shadow_javelin", "evan_heavy_construction", "evan_clarity", "evan_quick_study", "evan_locking_lines", "evan_reinforced_lines"]),
    "arts_alex_beast": ("alex", "ai_yard", "ai_squad", ["shadow_strike", "alex_gnashing_maw", "alex_savage_rush", "alex_shadow_grasp", "alex_shadow_step", "shadow_bolt"],
                        ["shadow_claw", "alex_frenzy", "alex_many_hands", "alex_ambush", "devour", "alex_predatory_instinct", "alex_insatiable", "alex_ravenous_maw", "alex_seeking_bolt"]),
    "arts_alex_time": ("alex", "ai_foundry", "ai_foreman", ["alex_temporal_drag", "time_stop", "shadow_bolt", "alex_savage_rush", "shadow_strike", "alex_shadow_step"], ["alex_embrace_the_beyond", "alex_time_duration"]),
    "arts_sophetia_light": ("sophetia", "ai_yard", "ai_squad", ["sophetia_light_lance", "sophetia_crystalline_spears", "sophetia_aegis", "sophetia_mirror_ward", "sophetia_prism_beads", "sophetia_sanctuary"], ["sophetia_light_bolt"]),
    "arts_sophetia_veil": ("sophetia", "ai_yard", "ai_squad", ["sophetia_phantasmal_double", "sophetia_dispel", "sophetia_eclipse", "sophetia_light_lance", "sophetia_aegis", "sophetia_prism_beads"],
                           ["sophetia_light_bolt", "sophetia_focused_ray", "sophetia_layered_ward", "sophetia_hall_of_mirrors", "sophetia_prism_web", "sophetia_stolen_light", "sophetia_efficient_runes"]),
}
ARTS_RUN = r"""(()=>{const A=%s,R=window.__REC;const k=LEVEL_BY_ID.test_enemy_ai;HERO=A.hero;begin(k);
 S.party=[A.hero];S.chars[A.hero]=newChar(A.hero);const ch=CH();for(const a of [...A.slots,...A.known])learn(HERO,a,'story');ch.loadout=[...A.slots];STAT=charStat(HERO);
 enter(A.room);const s=Object.values(ROOMS[A.room].spawns)[0];Object.assign(p,{x:s.x,z:s.z,y:0,vx:0,vz:0,vy:0,on:true,hp:1e6});S.dis=new Set(['board']);dlg=[];S.run=null;S.cineQ=null;startEncounter(A.enc);
 for(const e of room.enemies){e.hp=e.max=3000}snapCam();
 window.__seed(12345);let b=A.seed;const r=()=>(b=(b*16807)%%2147483647)/2147483647;const held={};
 const set=(q,v)=>{if(!!keys[q]!==!!v)press(q,v)};R.level=k;R.extra=()=>{const W=S.art||{shots:[],fields:[],zones:[],barriers:[],decoys:[],prisms:[]};
   return [ch.sanity,ch.mana,p.cast?p.cast.aid+':'+p.cast.ph:'',W.shots.length,W.fields.length,W.zones.length,W.barriers.length,W.decoys.length,W.prisms.length,Object.keys(p.buffs||{}).join(),S.freeze?1:0,Object.keys(ch.toggles).length]};R.on=true;
 for(let i=0;i<A.n&&R.on;i++){const L=(room.enemies||[]).filter(e=>!e.dead),e=L.length?L[Math.floor(i/240)%%L.length]:null;
   if(i%%9===0){const near=e?Math.abs(e.x-p.x):0,q=r();set('left',e&&(near>90?e.x<p.x:q<.12));set('right',e&&(near>90?e.x>p.x:q>.88));set('up',e&&e.z<p.z-12);set('down',e&&e.z>p.z+12)}
   if(i%%5===0){const q=r();if(q<.42)press('art'+(1+Math.floor(r()*6)),true);else if(q<.62)press('attack',true);else if(q<.66)press('jump',true);else if(q<.70)press('dash',true);else if(q<.71)press('toggle',true)}
   step(1/30);for(const q of ['attack','jump','dash','toggle','art1','art2','art3','art4','art5','art6'])if(keys[q])press(q,false);
   if(i%%600===599){for(const e of room.enemies)if(!e.dead)e.hp=3000}}
 R.on=false;return{keys:R.keys,rooms:R.rooms,lines:R.lines,cines:R.cines||[],flagsets:R.flagsets,barks:R.barks||[],states:R.st}})()"""


# Experience, the level-up choice and the menu: a script of keys, one every fourth step.
GROWTH_RUN = r"""(()=>{const A=%s,R=window.__REC;const k=LEVEL_BY_ID.test_enemy_ai;HERO=A.hero;begin(k);
 S.party=[A.hero];S.chars[A.hero]=newChar(A.hero);const ch=CH();S.flags.awakening_evan=1;for(const a of [...A.slots,...A.known])learn(HERO,a,'story');ch.loadout=[...A.slots,null,null,null,null,null,null].slice(0,6);STAT=charStat(HERO);
 enter(A.room);const s=Object.values(ROOMS[A.room].spawns)[0];Object.assign(p,{x:s.x,z:s.z,y:0,vx:0,vz:0,vy:0,on:true,hp:100});S.dis=new Set(['board']);dlg=[];S.run=null;S.cineQ=null;snapCam();for(const i of A.items)addItem(i,ITEMS[i].name,'');grantXP(A.xp);
 window.__seed(12345);R.level=k;R.extra=()=>[ch.level,ch.pending,ch.xp,STAT.maxHp,STAT.atk,ch.learned.join(),ch.loadout.map(x=>x||'-').join(),S.invOpen?MENU.tab+':'+(MENU.sel[MENU.tab]||0):'',Object.values(ch.equip).map(x=>x||'-').join(),S.inv.map(i=>i.id+(i.qty||1)).join(),S.marks];R.on=true;
 for(let i=0;i<A.keys.length*4+30;i++){if(i%%4===0&&A.keys[i/4])press(A.keys[i/4],true);step(1/30);if(i%%4===0&&A.keys[i/4])press(A.keys[i/4],false)}
 R.on=false;return{keys:R.keys,rooms:R.rooms,lines:R.lines,cines:R.cines||[],flagsets:R.flagsets,barks:R.barks||[],states:R.st}})()"""


def do_growth():
    keys = ("use use  down use use  down down use down use use  down down use use use  "       # Body, Mind, the second Art, an Art
            "inv right right use down use alt_ right down use right down use down use down alt_ left left down use right right inv").replace("alt_", "attack").split()
    import build_content
    items = [{"id": k, **v} for k, v in build_content.value_of("ITEMS").items() if isinstance(v, dict)]
    A = {"hero": "evan", "room": "ai_yard", "enc": None, "slots": ["shadow_strike"], "known": [], "keys": keys, "xp": 700,
         "items": [i["id"] for i in items if i.get("equip") and (not i["equip"].get("who") or "evan" in i["equip"]["who"])][:3] + ["ichor_vial"]}
    with page() as ev:
        ev(RECORDER)
        res = ev(GROWTH_RUN % json.dumps(A))
    print("growth", len(res["states"]), "steps; end:", res["states"][-1][23])
    dump(GOLD / "growth_menu.trace.json.gz", {"level": "test_enemy_ai", "whole": False, "dt": 1 / 30, "seed": 12345, "start": {"hero": "evan"}, "growth": A, "ended": "test_enemy_ai", **res}, gz=True)


def do_arts(names):
    for i, (name, (hero, room, enc, slots, known)) in enumerate(ARTS.items()):
        if names and name not in names:
            continue
        arts = {"hero": hero, "room": room, "enc": enc, "slots": slots, "known": known, "seed": 77 + i, "n": 2400}
        with page() as ev:
            ev(RECORDER)
            res = ev(ARTS_RUN % json.dumps(arts))
        used = {}
        for s in res["states"]:
            a = s[23][2].split(":")
            if a[-1] == "act":
                used[a[0]] = used.get(a[0], 0) + 1
        print(name, len(res["states"]), "steps; cast:", used)
        dump(GOLD / f"{name}.trace.json.gz", {"level": "test_enemy_ai", "whole": False, "dt": 1 / 30, "seed": 12345, "start": {"hero": hero}, "arts": arts, "ended": "test_enemy_ai", **res}, gz=True)


GEOMETRY = r"""(()=>{const out={};const q=v=>Number.isFinite(v)?Math.round(v*1e4)/1e4:-1e9;
 for(const id of %s){const k=LEVEL_BY_ID[id];HERO=LEVELS[k].hero||(LEVELS[k].party||['evan'])[0];begin(k);const L=out[id]={};
  for(const r in ROOMS){dlg=[];S.run=null;S.cineQ=null;S.cine=null;CX=null;enter(r);dlg=[];S.run=null;S.cineQ=null;S.cine=null;camShot=null;const R=room,[z0,z1]=zr(),pts=[];let h=7;const rnd=()=>{h=(h*16807)%%2147483647;return h/2147483647};
   for(let i=0;i<120;i++){const x=rnd()*RW(),z=z0+rnd()*(z1-z0),y=[0,0,20,60][i%%4];p.x=x;p.z=z;p.y=y;const b=blocker(x,z,y);
     pts.push([q(x),q(z),y,b?R.blocks.indexOf(b):-1,q(groundAt(x,z,y)),q(topUnder(x,z)),q(camTarget()),q(camTargetY())])}
   L[r]={w:R.w,zr:[q(z0),q(z1)],floor:R.floorY.map(q),blocks:R.blocks.map(b=>[q(b.x),q(b.z),q(b.w),q(b.d),q(b.h),b.k]),props:R.props.map(P=>[P.id,q(P.cx),q(P.zf),q(P.elev),q(P.wy),q(P.sortOff||0),P.layer||'']),
     npcs:R.npcs.map(n=>[n.id,n.name,n.code,q(n.x),q(n.z),n.face]),spawns:Object.fromEntries(Object.entries(R.spawns).map(([a,s])=>[a,[q(s.x),q(s.z)]])),things:R.things.map(o=>[o.k,q(o.x),q(o.z),o.label||'']),pts}}}
 return out})()"""


def do_geometry():
    with page() as ev:
        dump(GOLD / "geometry.json.gz", ev(GEOMETRY % json.dumps(CAMPAIGN)), gz=True)


# World pass only (no HUD, labels, prompts or actors that move on their own), so a picture is a function of room, hero and time.
FRAME = r"""(async()=>{const id=%s,rn=%s,k=LEVEL_BY_ID[id];HERO=LEVELS[k].hero||(LEVELS[k].party||['evan'])[0];begin(k);
 const sp=Object.values(ROOMS[rn].spawns)[0];Object.assign(p,{x:sp.x,z:sp.z,y:0,vx:0,vz:0,vy:0,on:true});enter(rn);dlg=[];S.run=null;S.cineQ=null;S.cine=null;CX=null;S.phone=null;camShot=null;PC.fade=null;fade=0;banner=0;toast.t=0;bq=[];bcur=null;
 t=0;snapCam();await AM.pinAll();if(ROOMS[rn].motion)motionReset();
 drawUI=()=>{};flushUi=()=>{uiQ=[]};ui=()=>{};bubble=()=>{};lfxParticles=()=>{};drawAmbient=()=>{};drawUtilityWorld=()=>{};LFX.budget=1e9;HRS.budget=1e9;
 draw();draw();draw();return {x:p.x,z:p.z,url:cv.toDataURL('image/png')}})()"""


def do_frames(rooms):
    """The page's own picture of every Act I room (render scale 2), and the job file that draws the same states in Godot."""
    import base64
    levels = {lv: json.loads((ROOT / f"content/levels/{lv}/{lv}.level.json").read_text(encoding="utf-8")) for lv in CAMPAIGN}
    out, jobs = OUT / "frames_js", []
    out.mkdir(parents=True, exist_ok=True)
    with page(scale=2) as ev:
        for lv, J in levels.items():
            for r in J["rooms"]:
                name = f"{lv}__{r['id'].replace(',', '_')}"
                if rooms and name not in rooms and lv not in rooms:
                    continue
                q = ev(FRAME % (json.dumps(lv), json.dumps(r["id"])))
                (out / f"{name}.png").write_bytes(base64.b64decode(q["url"].split(",", 1)[1]))
                jobs.append({"name": name, "level": lv, "room": r["id"], "x": q["x"], "z": q["z"], "t": 0, "hide_ui": True})
    (OUT / "frames.job.json").write_text(json.dumps(jobs, indent=1))
    print(f"{len(jobs)} pictures in {out.relative_to(ROOT)}")


BACKDROP = r"""(async()=>{const id=%s,rn=%s,k=LEVEL_BY_ID[id];begin(k);enter(rn);await AM.pinAll();const R=room,bg=drawBg(rn),out={par:0,sky:null};
 const put=(im,k,sm)=>{const c=document.createElement('canvas');c.width=im.width/k*2;c.height=im.height/k*2;const g=c.getContext('2d');g.imageSmoothingEnabled=sm;g.imageSmoothingQuality='high';g.drawImage(im,0,0,c.width,c.height);return c.toDataURL('image/webp',1)};
 if(DAYFLOOR[R.d]&&R.d!=='diner'){const E=R.env&&R.env.sky;out.par=E?R.env.par:.25;out.sky=put(E?hSky(rn):skyFor(rn),1,true)}
 out.bg=put(bg,bg.res||1,false);return out})()"""


def do_backdrops():
    """Rooms whose backdrop is a drawing routine (facade recipes), not data the runtime can read: baked until the recipes are ported."""
    import base64
    tables = json.loads((ROOT / "engine/godot/tables/engine_tables.json").read_text(encoding="utf-8"))["levels"]
    out = ROOT / "engine/godot/data/backdrops"
    out.mkdir(parents=True, exist_ok=True)
    par = {}
    with page(scale=2) as ev:
        for lv in CAMPAIGN:
            J = json.loads((ROOT / f"content/levels/{lv}/{lv}.level.json").read_text(encoding="utf-8"))
            for r in J["rooms"]:
                if not r.get("painted") and tables[lv]["styles"][r["id"]]["d"] != "kit":
                    q = ev(BACKDROP % (json.dumps(lv), json.dumps(r["id"])))
                    (out / f"{lv}__{r['id']}.webp").write_bytes(base64.b64decode(q["bg"].split(",", 1)[1]))
                    if q["sky"]:        # moves at its own speed behind the street
                        (out / f"{lv}__{r['id']}__sky.webp").write_bytes(base64.b64decode(q["sky"].split(",", 1)[1]))
                    par[f"{lv}__{r['id']}"] = q["par"]
                    print("baked", lv, r["id"])
    (out / "parallax.json").write_text(json.dumps(par))


# The recorded inputs again, drawing every frame at render scale 2. Raster is asynchronous in Chrome: groups of 30 frames are
# timed up to a pixel read-back, so "frame" is an amortised mean and has no percentile.
PERF = r"""(async()=>{const T=%s,every=%d,k=LEVEL_BY_ID[T.level];HERO=T.start.hero;begin(k);window.__seed(T.seed);const R={};let ki=0,last=null,n=0,g=0,cur=null;
 const flush=()=>{ctx.getImageData(0,0,1,1)};
 const close=()=>{if(cur&&n){flush();cur.total+=performance.now()-g;cur.n+=n}n=0};
 for(let i=0;i<T.states.length;i++){while(ki<T.keys.length&&T.keys[ki][0]===i){press(T.keys[ki][1],T.keys[ki][2]===1);ki++}
  const a=performance.now();step(T.dt);const b=performance.now();if(LEVEL!==k||!running)break;
  if(rk!==last){close();last=rk;cur=R[rk]||(R[rk]={sim:0,draw:0,total:0,n:0,steps:0});draw();flush();g=performance.now();continue}
  cur.sim+=b-a;cur.steps++;if(i%%every)continue;if(!n)g=a;const c=performance.now();draw();cur.draw+=performance.now()-c;n++;if(n>=30){close();await new Promise(r=>setTimeout(r,0))}}
 close();return R})()"""


MOMENT = r"""(async()=>{const T=%s,N=%d,k=LEVEL_BY_ID[T.level];HERO=T.start.hero;begin(k);window.__seed(T.seed);let ki=0;
 for(let i=0;i<=N;i++){while(ki<T.keys.length&&T.keys[ki][0]===i){press(T.keys[ki][1],T.keys[ki][2]===1);ki++}
  step(T.dt);updateAmbientProps();camFrame();if(CX&&CX.phase==='out'&&CX.want&&!CX.snap&&S.cine===CX.C)CX.snap={width:0,height:0};if(i>N-12&&!CX){const r=window.__rng();draw();window.__seed(r)}}
 await AM.pinAll();draw();return cv.toDataURL('image/png')})()"""


def do_moments():
    """Both engines at the same step of a recorded playthrough, HUD and all (tests/godot/moments.json)."""
    import base64
    for m in json.loads((ROOT / "tests/godot/moments.json").read_text()):
        T = json.loads(gzip.decompress((GOLD / f"{m['level']}.trace.json.gz").read_bytes()))
        T = {k: T[k] for k in ("level", "start", "seed", "dt", "keys")}
        with page(scale=2) as ev:
            (OUT / "moments_js").mkdir(parents=True, exist_ok=True)
            (OUT / "moments_js" / f"{m['name']}.png").write_bytes(base64.b64decode(ev(MOMENT % (json.dumps(T), m["replay"])).split(",", 1)[1]))
        print("moment", m["name"], m["what"])


SAVES = r"""(()=>{const T=%s,k=LEVEL_BY_ID[T.level],out=[];HERO=T.start.hero;begin(k);window.__seed(T.seed);let ki=0,seen='';const q=v=>Math.round(v*1e4)/1e4;
 const real=saveGame,at=[];saveGame=function(){at.push(JSON.stringify(serialize()));return true};
 for(let i=0;i<T.n-1;i++){while(ki<T.keys.length&&T.keys[ki][0]===i){press(T.keys[ki][1],T.keys[ki][2]===1);ki++}step(T.dt);updateAmbientProps();camFrame();if(CX&&CX.phase==='out'&&CX.want&&!CX.snap&&S.cine===CX.C)CX.snap={width:0,height:0};if(LEVEL!==k||!running)break}
 for(const raw of [...new Set(at)]){loadGame(JSON.parse(raw));out.push({save:JSON.parse(raw),loaded:[levelIdOf(LEVEL),rk,q(p.x),q(p.z),q(p.hp),HERO,S.party.join(),Object.keys(S.flags).filter(f=>S.flags[f]).sort().join(),S.inv.map(i=>i.id).join(),S.marks,S.goal||'',CH().loadout.map(x=>x||'-').join(),q(CH().sanity),running?1:0]})}
 saveGame=real;return out})()"""


def do_saves():
    """Saves the page writes at its checkpoints, and what the page has after loading them (tests/saves.gd loads the same documents)."""
    out = []
    for lv in CAMPAIGN:
        T = json.loads(gzip.decompress((GOLD / f"{lv}.trace.json.gz").read_bytes()))
        T = {**{k: T[k] for k in ("level", "start", "seed", "dt", "keys")}, "n": len(T["states"])}
        with page() as ev:
            q = ev(SAVES % json.dumps(T))
        print("saves", lv, len(q), flush=True)
        out += q
    dump(GOLD / "saves.json.gz", out, gz=True)


STRIP = r"""(async()=>{const T=%s,every=%d,k=LEVEL_BY_ID[T.level],out=[];HERO=T.start.hero;begin(k);window.__seed(T.seed);let ki=0;await AM.pinAll();
 for(let i=0;i<T.n-1;i++){while(ki<T.keys.length&&T.keys[ki][0]===i){press(T.keys[ki][1],T.keys[ki][2]===1);ki++}
  step(T.dt);updateAmbientProps();camFrame();if(CX&&CX.phase==='out'&&CX.want&&!CX.snap&&S.cine===CX.C)CX.snap={width:0,height:0};if(LEVEL!==k||!running)break;
  if(i%%every===every-1&&!CX){const r=window.__rng();draw();await AM.pinAll();draw();window.__seed(r);out.push([i,cv.toDataURL('image/png')]);await new Promise(q=>setTimeout(q,0))}}
 return out})()"""


def do_strip(levels):
    """A frame of the page every 150 steps of each recording (build/godot/strip_js), and the job for tests/shots.gd that draws the same
    steps in Godot: tests/godot/test_godot.py --strip compares them."""
    import base64
    import shutil
    every, job = 150, []
    shutil.rmtree(OUT / "strip_js", ignore_errors=True)
    (OUT / "strip_js").mkdir(parents=True)
    for lv in levels or CAMPAIGN:
        T = json.loads(gzip.decompress((GOLD / f"{lv}.trace.json.gz").read_bytes()))
        T = {**{k: T[k] for k in ("level", "start", "seed", "dt", "keys")}, "n": len(T["states"])}
        with page(scale=2) as ev:
            for i, url in ev(STRIP % (json.dumps(T), every)):
                (OUT / "strip_js" / f"{lv}@{i}.png").write_bytes(base64.b64decode(url.split(",", 1)[1]))
                job.append({"name": f"{lv}@{i}", "level": lv, "replay": i})
        print("strip", lv, flush=True)
    (OUT / "strip.job.json").write_text(json.dumps(job))


def do_perf(levels):
    out = {}
    for lv in levels or ["haven_morning"]:
        T = json.loads(gzip.decompress((GOLD / f"{lv}.trace.json.gz").read_bytes()))
        T["states"] = [0] * len(T["states"])
        with page(scale=2) as ev:
            R = ev(PERF % (json.dumps(T), 1))
        out[lv] = {k: {"sim": round(v["sim"] / max(1, v["steps"]), 3), "draw_js": round(v["draw"] / max(1, v["n"]), 2), "frame": round(v["total"] / max(1, v["n"]), 2), "n": v["n"]} for k, v in R.items()}
        for k, v in out[lv].items():
            print(lv, k, v)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "perf_js.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "tables":
        do_tables()
    elif cmd == "traces":
        do_traces(rest)
    elif cmd == "growth":
        do_growth()
    elif cmd == "arts":
        do_arts(rest)
    elif cmd == "geometry":
        do_geometry()
    elif cmd == "moments":
        do_moments()
    elif cmd == "saves":
        do_saves()
    elif cmd == "strip":
        do_strip(rest)
    elif cmd == "perf":
        do_perf(rest)
    elif cmd == "frames":
        do_frames(rest)
    elif cmd == "backdrops":
        do_backdrops()
    else:
        raise SystemExit(__doc__)
