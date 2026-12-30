#!/usr/bin/env python3
"""The current JavaScript engine as the reference ("oracle") for the experimental Godot runtime.

    python tools/godot/oracle.py tables                       # build/godot/page_tables.json: what the page registers, to check tools/registry.py against
    python tools/godot/oracle.py traces [level ...]           # tests/godot/golden/<level>.trace.json.gz
    python tools/godot/oracle.py arenas [name ...]            # tests/godot/golden/{foes,enc,systems}_*.trace.json.gz: every archetype, Act II encounter and objective
    python tools/godot/oracle.py geometry                     # tests/godot/golden/geometry.json.gz (every Act I room)
    python tools/godot/oracle.py frames [level|level__room]   # build/godot/frames_js/*.png (not committed)
    python tools/godot/oracle.py moments                      # build/godot/moments_js/*.png (not committed)
    python tools/godot/oracle.py perf [level ...]             # build/godot/perf_js.json (not committed)

The built page is loaded in headless Chrome exactly as tests/regression/harness.py does (same hook, same seeded Math.random)
and is only READ or played through its own input function. Nothing here changes engine/prototype.

tables    Levels, sheets, casts and kits as the running page registered them. tests/godot/test_godot.py --tables compares them with what
          tools/registry.py works out for Godot from the same masters.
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
   kit_images:ENVIMG().map(i=>AM.byImg.get(i)||null),anims:HANIM,propr:PROPR,charmap:CHARMAP,charname:CHARNAME,npcgest:NPCGEST,keyname:KEYNAME,frames:Object.fromEntries(Object.entries(HENV.frames).map(([n,f])=>[n,f.im||0])),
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
    with page(pin=False) as ev:
        dump(OUT / "page_tables.json", ev(TABLES))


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


# Arenas: encounters one after another ("segments") in one level, each fought by the same seeded fighter. A segment names a room and either one
# of its encounters or a list of spawns; "ops" are effects run at a step. The replay sets up exactly the same (tests/replay.gd _segment).
ARENA_RUN = r"""(async()=>{const A=%s,R=window.__REC;const k=LEVEL_BY_ID[A.level];HERO=A.hero;begin(k);
 const mix=(o,v)=>{for(const q in v)if(v[q]&&typeof v[q]==='object'&&!Array.isArray(v[q])&&o[q]&&typeof o[q]==='object')mix(o[q],v[q]);else o[q]=v[q]};mix(CINE,A.cines||{});mix(COSTUMES,A.costumes||{});if(A.look){cfxPrefetch(A.wear||[]);await AM.pinAll()}
 let b=A.seed;const r=()=>(b=(b*16807)%%2147483647)/2147483647,set=(q,v)=>{if(!!keys[q]!==!!v)press(q,v)};
 S.party=[A.hero];S.chars[A.hero]=newChar(A.hero);const ch=CH();for(const a of [...A.slots,...A.known])if(a)learn(HERO,a,'story');ch.loadout=[...A.slots];STAT=charStat(HERO);
 const seg=g=>{S.enc=null;S.run=null;S.cineQ=null;S.cine=null;CX=null;PC.fade=null;dlg=[];S.evQ=[];enter(g.room);dlg=[];S.run=null;S.cineQ=null;S.evQ=[];if(!g.keep){room.triggers=[];room.exits=[]}room.enemies=[];room.aiShots=[];room.aiZones=[];S.statusBy={};S.ctlImm=0;S.combatT=0;hitstop=0;
   const s=g.at?{x:jx(g.at[0]),z:jz(g.at[1])}:Object.values(room.spawns)[0];Object.assign(p,{x:s.x,z:s.z,y:0,vx:0,vz:0,vy:0,on:true,atk:null,dash:null,cast:null,inv:0,hurtT:0,hp:g.hp||STAT.maxHp,face:g.face||p.face});p.spawn={x:s.x,z:s.z,y:0};
   ch.cds={};ch.toggles={};ch.bd=0;ch.bdLock=0;ch.sanity=isWarlock(HERO)?100:0;ch.mana=CHARS[HERO].max_mana||0;S.dis=new Set(['board']);
   if(g.spawns){room.encounters=(room.encounters||[]).filter(e=>e.id!=='zz');room.encounters.push({id:'zz',ambient:!!g.ambient,waves:[{spawns:g.spawns}],...(g.resolution?{resolution:g.resolution}:{})})}
   for(const e of room.encounters||[])e.active=false;const id=g.spawns?'zz':g.enc;if(id)startEncounter(id,null);if(g.foe_hp)for(const e of room.enemies)if(!e.dead)e.hp=e.max=g.foe_hp;snapCam()};
 const n2=v=>Math.round(v*1000)/1000;
 /* fields, traps, watchers, followers, routes: numbers and names, compared one by one */
 const world=()=>{const A=room.a2||{fields:[],hazards:[],watch:{},plates:{}},b=v=>v?1:0;return [A.fields.map(f=>{const q=a2FieldPos(f);return [f.kind,n2(q.x),n2(q.z),n2(f.kind==='mist'?f.w:f.r),f.t===Infinity?-1:n2(f.t),b(a2FieldOn(f))]}),
   A.hazards.map(h=>[h.id,b(h.live>0),n2(h.clock),h.armed==null?-1:n2(h.armed),n2(Math.max(0,h.hitT))]),Object.keys(A.watch).map(w=>[w,n2(A.watch[w].v),n2(A.watch[w].t)]),Object.keys(A.plates).map(q=>[q,b(A.plates[q])]),b(S.inWard),b(S.inMist),b(heroSuppressed()),
   (room.props||[]).filter(P=>P.hid).map(P=>P.id||''),(S.followers||[]).map(f=>[f.id,f.state,f.room,n2(f.x),n2(f.z),f.face]),S.restrain?n2(S.restrain.t):-1,npcsHere().filter(n=>n.restrained).map(n=>n.id),Object.keys(S.allyCd||{}).map(a=>[a,n2(Math.max(0,S.allyCd[a]))]),
   S.routes?[S.routes.active,...Object.keys(S.routes.leads).map(l=>[l,S.routes.leads[l].hub,b(S.routes.leads[l].done),b(S.routes.leads[l].snap)])]:[],HERO,S.goal||'',CH().level,CH().pending,S.inv.map(i=>i.id),
   (m=>!m?[]:m.kind==='telepathy'?[m.kind,n2(m.pos),n2(m.start),n2(m.width)]:m.kind==='charm_result'?[m.kind,m.roll,b(m.success)]:m.kind==='repair'?[m.kind,m.selected,m.cells.map(c=>c.rotation),m.message]:m.kind==='arcane'?[m.kind,m.stage,m.selected,m.slots.map(v=>v||''),m.message]:m.kind==='scry'?[m.kind,n2(m.t),m.dir,n2(m.conf)]:[m.kind,m.id,m.i,n2(m.t),m.miss||0])(S.utilityModal),
   S.drill?[S.drill.D.id,S.drill.i,S.drill.n,n2(S.drill.t)]:[],b(S.blind),S.sense?[n2(S.sense.t),n2(S.sense.r)]:[],[...(S.memQ||[])],Object.values(S.strengthMash||{}).map(n2),(room.props||[]).filter(P=>P.strength||P.telekinesis).map(P=>[P.id,n2(P.cx),n2(P.zf)]),(T=>T?[T.dir,b(T.near),T.kind||'']:[])(a2Track())]};
 R.level=k;R.extra=()=>{const m=(S.statusBy||{})[HERO]||{};return [S.enc?S.enc.id+':'+n2(S.enc.rt||0)+':'+n2(S.enc.threat||0):'',Object.keys(m).map(i=>i+':'+n2(m[i].t)).join(),(room.aiShots||[]).length,(room.aiZones||[]).length,n2(CH().sanity),n2(CH().mana),CH().xp,toast.t>0?toast.s:'',S.marks,
   (room.enemies||[]).map(e=>[e.disp||'',Object.keys(e.status||{}).map(i=>i+':'+n2(e.status[i].t)).join(),e.hidden?1:0,e.emerge?1:0,e.absorb?n2(e.absorb.hp):0,e.guardHits||0,e.rally?1:0,e.fly?1:0,e.tgt?e.tgt.type+':'+(e.tgt.type==='npc'?e.tgt.o.id:room.enemies.indexOf(e.tgt.o)):''].join('|')),world()]};
 /* what people look like: the frame each shows, effects around Alex, held things, costumes, pairs, fog. Drawing chooses some of it. */
 const look=()=>{const L=ACOMBAT._st,b=L.frame,r0=window.__rng();L.frame=null;draw();window.__seed(r0);const shown=L.frame;if(shown==null)L.frame=b;const af=o=>{const F=o.act&&o.ctl&&o.ctl.frame();return F?o.act.costume+':'+F.name:''},P=S.pair;
   return [shown||'',L.ko?n2(L.ko.t):-1,CVFX._live.map(e=>[e.drawFn?'tendril':e.frames[e.i],n2(e.x),n2(e.z),n2(e.y),n2(e.scale),n2(e.rot),e.face,e.layer,n2(e.t),n2(e.life)]),af(p),npcsHere().map(n=>af(n)+(n.pairHidden?'hidden':'')),P?[P.id,n2(P.t)]:[],
     Object.keys(S.attach||{}).filter(q=>S.attach[q].length).map(q=>[q,...S.attach[q]]),Object.entries(S.appearance||{}),Object.entries(S.expr||{}),n2(PRES.fog),heroCostume()||'',p.act&&p.act.lock?1:0,Object.keys(LFX.ov).filter(q=>LFX.ov[q].v!=null&&!Array.isArray(LFX.ov[q].v)).sort().map(q=>[q,n2(LFX.ov[q].v)])]};
 const extra0=R.extra;if(A.look)R.extra=()=>[...extra0(),look()];
 let gi=-1,g=null,t0=0;const starts=[];
 for(let i=0;;i++){if(!g||i-t0>=(g.n||A.n)){if(++gi>=A.segments.length)break;g=A.segments[gi];t0=i;starts.push(i);for(const q in keys)if(keys[q])press(q,false);seg(g);if(gi===0)window.__seed(12345);R.on=true}
   for(const o of g.ops||[])if(o[0]===i-t0)runEffects(o[1]);
   const L=(room.enemies||[]).filter(e=>!e.dead&&(!g.passive)),e=L.length?L[Math.floor(i/240)%%L.length]:null;
   if(g.idle){for(const q of g.script||[])if(q[0]===i-t0)press(q[1],!!q[2])}else if(g.walk){const q=(i-t0)%%150;set('right',i-t0>4&&q<120);set('up',q>60&&q<75);set('down',q>90&&q<105);if((i-t0)%%97===60)press('dash',true)}else{if(i%%9===0){const near=e?Math.abs(e.x-p.x):0,q=r();set('left',e&&(near>90?e.x<p.x:q<.12));set('right',e&&(near>90?e.x>p.x:q>.88));set('up',e&&e.z<p.z-12);set('down',e&&e.z>p.z+12)}
   if(i%%5===0){const q=r();if(dlg.length)press('use',true);else if(q<.42)press('art'+(1+Math.floor(r()*6)),true);else if(q<.62)press('attack',true);else if(q<.66)press('jump',true);else if(q<.70)press('dash',true);else if(q<.71)press('toggle',true)}}
   step(1/30);for(const q of ['attack','jump','dash','toggle','use','art1','art2','art3','art4','art5','art6'])if(keys[q])press(q,false);if(!R.on||i===A.stop)break}
 R.on=false;return{starts,left:R.f&&LEVEL!==k?levelIdOf(LEVEL):null,keys:R.keys,rooms:R.rooms,lines:R.lines,cines:R.cines||[],flagsets:R.flagsets,barks:R.barks||[],states:R.st}})()"""
WARD_AI = re.compile(r'"(ward|in_ward|player_in_ward|has_ward|foreseen)":|"type": "to_ward"')     # recorded last, so earlier arenas keep their place
ARENA_HERO = {"evan": "arts_evan_shadow", "alex": "arts_alex_beast", "sophetia": "arts_sophetia_light"}


def arena_sets():
    """{name: {level, hero, n, segments}}: every archetype once, the test arenas, and every encounter of every Act II level"""
    import build_content
    data = build_content.build()
    L, foes = data["levels"], data["ENEMIES"]

    def wards(k, patch=None):
        import coverage
        coverage.D = data
        return bool(WARD_AI.search(json.dumps([coverage.enemy_ai(k, patch), patch])))
    out = {}
    kinds = sorted((k for k, v in foes.items() if v.get("ai")), key=wards)
    for i in range(0, len(kinds), 21):
        out[f"foes_{i // 21 + 1}"] = {"level": "test_enemy_ai", "hero": ["evan", "sophetia", "alex", "evan"][i // 21], "n": 270, "segments": [
            {"room": "ai_yard", "hp": 1e6, "spawns": [{"enemy_type": k, "pos": {"x": 560, "y": 290}}, {"enemy_type": k, "pos": {"x": 700, "y": 300}}]} for k in kinds[i:i + 21]]}
    for lv in sorted(L):
        if not lv.startswith("act2_") and lv != "test_act2_systems" and lv != "test_enemy_ai":
            continue
        segs = []
        for r in L[lv]["rooms"]:
            for en in r.get("encounters") or []:
                mobs = [(s["enemy_type"], s.get("ai")) for w in en["waves"] for s in w["spawns"]]
                if not (mobs or en.get("resolution")):
                    continue
                segs.append({"room": r["id"], "enc": en["id"], "hp": 0 if (en.get("resolution") or {}).get("type") else 1e6})
            if lv != "test_act2_systems" and any(r.get(q) for q in ("wards", "mist", "hazards", "stealth")) and not (r.get("stealth") or {}).get("only"):       # what the room itself does; "only" is the game's alone (DIVERGENCES.md)
                segs.append({"room": r["id"], "walk": True, "n": 600, "hp": 1e6, "ops": [[2, [{"quest": {"start": "act2_cm_mist"}}, {"quest": {"quest": "act2_cm_mist", "objective": "call"}}]]] if lv == "act2_couronne_mist" else []})
        if segs:
            hero = (L[lv].get("player") or {}).get("character") or "evan"
            out["enc_" + lv] = {"level": lv, "hero": hero if hero in ARENA_HERO else "evan", "n": 450, "segments": segs}
    # objectives, statuses, factions, quests and story effects on purpose
    st = list(data["STATUSES"]["statuses"])
    dummy = [{"id": "d", "enemy_type": "test_dummy", "pos": {"x": 560, "y": 290}}, {"id": "g", "enemy_type": "street_thug", "pos": {"x": 640, "y": 290}}]
    foe = lambda k, x, **o: {"enemy_type": k, "pos": {"x": x, "y": 290}, **o}   # noqa: E731
    three = [foe("swordsman", 420, ai={"use": ["faction_table"]}), foe("spearman", 480, ai={"use": ["faction_table"]}), foe("bandit", 640, ai={"use": ["faction_table"]}), foe("brigand", 700, ai={"use": ["faction_table"]}), foe("beyond_crawler", 820, ai={"use": ["faction_table"]})]
    res = lambda **o: {"room": "ai_yard", "spawns": [foe("street_thug", 600, id="a"), foe("street_thug", 700)], "resolution": o, "n": 420}   # noqa: E731
    systems = [
        {"room": "ai_yard", "spawns": dummy, "hp": 1e4, "foe_hp": 4000, "n": 900, "ops": [[5 + 40 * i, [{"status": {"apply": s, "duration": 1.6, "magnitude": .2}}, {"status": {"apply": s, "target": "d", "magnitude": .2, "duration": 1.6}}, {"status": {"apply": s, "target": "g", "duration": 1.6, "magnitude": .2}}]] for i, s in enumerate(st[:22])]},
        {"room": "ai_yard", "spawns": dummy, "hp": 30, "n": 300, "ops": [[5, [{"status": "burning"}, {"status": "poisoned"}, {"status": "bleeding"}]]]},      # knocked out by periodic damage
        {"room": "ai_yard", "spawns": dummy, "hp": 500, "n": 240, "ops": [[5, [{"status": "hexed"}, {"status": "slowed"}, {"status": "bound"}]], [40, [{"status": {"cure": {"tags": ["magical"]}}}]], [60, [{"status": {"cure": ["slowed"]}}]]]},
        {"room": "ai_yard", "spawns": three, "hp": 1e6, "n": 600, "idle": True},
        {"room": "ai_yard", "spawns": three, "hp": 1e6, "n": 600, "ops": [[3, [{"allegiance": {"from": "imperial", "toward": "outlaw", "is": "friendly"}}, {"allegiance": {"from": "outlaw", "toward": "haven_fugitive", "is": "neutral"}}]], [300, [{"allegiance": {"from": "imperial", "toward": "outlaw", "is": None}}]]]},
        res(type="survive", seconds=8, text="Hold"), res(type="survive", seconds=30, foe="a", hp_below=.5, ends="stay"), res(type="spar", foe="a", ends="stay"),
        res(type="escape", area={"x": 200, "y": 236, "w": 900, "h": 104}), res(type="escape", area={"x": 5000, "y": 236, "w": 10, "h": 10}, fail_after=5),
        res(type="defeat"), res(type="protect", seconds=6), {**res(type="survive", seconds=60), "hp": 20, "n": 500},
        {"room": "ai_yard", "n": 260, "ops": [[2, [{"set_flag": "arkham_delivery_started"}]], [30, [{"give_item": "arkham_sealed_parcel"}]], [60, [{"set_flag": "arkham_delivery_delivered"}]], [90, [{"set_flag": "arkham_delivery_complete"}]],
            [110, [{"quest": {"start": "act2_cm_mist"}}]], [120, [{"quest": {"quest": "act2_cm_mist", "objective": "dive"}}]], [125, [{"quest": {"quest": "act2_cm_mist", "objective": "tulio"}}]], [130, [{"quest": {"quest": "act2_cm_mist", "objective": "deal"}}]],
            [150, [{"encounter": {"clear": "ai_yard/ai_squad"}}]], [160, [{"start_encounter": "ai_squad"}]]]},
    ]
    for h in ("evan", "sophetia"):
        out[f"systems_{h}"] = {"level": "test_enemy_ai", "hero": h, "n": 300, "segments": systems}
    # the same story in the quests' own hub, where they start, progress and finish by themselves
    out["systems_hub"] = {"level": "level3_arkham_park", "hero": "evan", "n": 300, "segments": [{**systems[-1], "room": L["level3_arkham_park"]["rooms"][0]["id"], "ops": systems[-1]["ops"][:4]}]}
    out |= {k: {"level": "test_act2_systems", "hero": h, "n": 300, "segments": s, **(o[0] if o else {})} for k, (h, s, *o) in world_sets().items()}
    out |= {k: {"hero": h, "n": 300, "segments": s, **o} for k, (h, s, o) in look_sets().items()}
    for i, (k, v) in enumerate(out.items()):
        a = ARTS.get(ARENA_HERO.get(v["hero"])) or (0, 0, 0, [None] * 6, [])
        v |= {"seed": 501 + i, "slots": v.get("slots", a[3]), "known": v.get("known", a[4]) + v.get("extra", [])}
    return out


def world_sets():
    """Scenes for what a room, a watcher, a companion or a route does: {name: (hero, segments)}. script: [step, key, down]"""
    def keys(*L):              # "right 10 90": held from step 10 to 90; "attack 30": pressed once
        out = []
        for q in L:
            k, a, *b = q.split()
            out += [[int(a), k, 1], [int(b[0]) if b else int(a) + 1, k, 0]]
        return sorted(out, key=lambda q: (q[0], q[2]))

    def seg(room, x, y, n, *k, **o):
        return {"room": room, "at": [x, y], "n": n, "idle": True, "script": keys(*k), "face": 1, **o}
    add = lambda i, d, **o: {"follower": {"add": i, "distance": d, **o}}                                      # noqa: E731
    fight = {"room": "a2_objects", "enc": "object_fight", "hp": 1e6, "n": 700}
    entry = lambda h: {"level": "test_act2_systems", "cp": {"room": "a2_routes", "x": 160, "z": 90}, "goal": h + ": own place"}      # noqa: E731
    traps = [seg("a2_timestop", 260, 290, 330, "right 20 60", "right 90 140", "dash 150", "right 170 300"), seg("a2_precog", 180, 290, 500, "right 10 50", "right 120 200", "up 200 215", "right 230 330", "right 380 480"),
             seg("a2_shadowstep", 400, 290, 260, "right 5 20", "jump 100", "right 110 190"), seg("a2_scry", 740, 290, 260, "right 5 40", "right 150 220"), seg("a2_timestop", 300, 290, 400, hp=8)]
    escort = seg("a2_escort", 170, 290, 1000, "right 10 200", "attack 210", "right 260 620", "up 400 430", "right 700 990", keep=True)
    mind = [[2, [{"set_flag": "awakening_evan"}, {"set_flag": "power_telepathy_evan"}]]]
    drill = lambda room, enc, x, n: seg(room, x, 290, n, "toggle 6", *[f"attack {i}" for i in range(60, n, 34)], *[f"dash {i}" for i in range(75, n, 68)], ops=[[4, [{"start_encounter": enc}]]], hp=1e6)      # noqa: E731
    J = json.loads((ROOT / "content/levels/fangs_point/fangs_point.level.json").read_text(encoding="utf-8"))
    trunks = [(p["pos"]["x"], p["pos"]["y"] + 14) for r in J["rooms"] if r["id"] == "fp_checkpoint" for p in r["props"] if p.get("examine")]
    return {
        # Alex: smothered by a ward, helped by Rose, breaking things, restraining
        "world_alex": ("alex", [
            seg("a2_stealth", 405, 292, 220, "utility 10 30"), seg("a2_stealth", 408, 292, 260, "utility 10 58", "right 80 200"),
            seg("a2_stealth", 700, 300, 420, "left 10 40", "right 60 300"),
            seg("a2_ward", 590, 292, 420, "toggle 5", "right 10 45", "art1 60", "toggle 70", "attack 80", "art6 95", "right 120 200", "art6 230", "utility 250", ops=[[300, [{"ward": {"id": "x", "pos": {"x": 900, "y": 292}, "radius": 50, "duration_s": 2}}]], [390, [{"ward": {"remove": "gate_ward"}}]]]),
            seg("a2_ward", 300, 292, 900, "ally 115", "ally 360", "ally 620", "right 20 60", ops=[[5, [{"set_flag": "ally_rose_armed"}, add("rose", 60), {"start_encounter": "ward_pair"}]], [450, [{"set_flag": "veraken_chain"}, {"ally_action": "rose_covering_shot"}]]], hp=1e6),
            seg("a2_objects", 172, 300, 640, "attack 10", "attack 30", "attack 60", "right 100 290", "down 300 308", "right 320 330", ops=[[2, [{"set_flag": "awakening_alex"}]]]),
            seg("a2_objects", 470, 290, 300, "utility 20", "utility 90", "utility 100", "right 120 200", ops=[[2, [{"set_flag": "awakening_alex"}]]]),
            fight, seg("a2_objects", 838, 276, 200, "attack 10", "attack 30", "attack 50"), *traps[:3],
            seg("a2_kindred", 180, 290, 600, "right 10 90", "right 200 300", keep=True, ops=[[400, [{"mist_command": {"order": "release"}}]]])]),
        "world_restrain": ("alex", [seg("a2_stealth", 408, 292, 200, "utility 10 56")]),
        "world_late": ("alex", [seg("a2_stealth", 408, 292, 300, "utility 10 200"), seg("a2_stealth", 260, 250, 500, "right 200 330")]),
        "world_evan": ("evan", [*traps, seg("a2_mist", 500, 290, 1500, "right 10 60", "left 500 640"), escort, seg("a2_inquisitor", 300, 292, 5, ops=[]), {"room": "a2_inquisitor", "enc": "keeper", "hp": 1e6, "n": 900}]),
        "world_sophetia": ("sophetia", [seg("a2_mist", 700, 290, 900, "right 10 60", "left 400 640"), seg("a2_kindred", 180, 290, 500, "right 10 200", keep=True), traps[4], escort, {"room": "a2_ward", "enc": "ward_pair", "hp": 1e6, "n": 700}]),
        # what stops the world, and what only a trained eye or mind finds
        "world_minds": ("evan", [
            seg("a2_mind", 350, 296, 200, "utility 20", "utility 41", *[f"use {i}" for i in range(60, 200, 13)], ops=mind), seg("a2_mind", 350, 296, 60, "use 10", "utility 40", ops=mind),
            seg("a2_sketch", 300, 290, 260, "utility 20", "utility 60", "right 90 230"), seg("a2_precog", 180, 290, 300, "toggle 5", "right 10 50", "right 120 200"),
            {"room": "a2_spar", "enc": "pebble_drill", "hp": 1e6, "n": 900}, drill("a2_spar", "pebble_drill", 560, 1500), drill("a2_precog", "precog_archers", 1000, 1500)], {"extra": ["precognition", "evan_sketch_platform", "evan_sketch_creation"]}),
        "world_refused": ("evan", [seg("a2_mind", 350, 296, 200, "utility 20", "utility 60", "use 90", "use 110", "utility 130", "use 150", ops=mind)]),
        "world_sweep": ("alex", [seg("a2_sense", 240, 300, 900, "sense 10 700", "right 60 640", "sense 720 880", "right 730 860", ops=[[2, [{"set_flag": "awakening_alex"}, {"set_flag": "power_telepathy_send_alex"}, {"set_flag": "power_pull_alex"}]]], keep=True),
            seg("a2_sense", 960, 290, 120, "sense 10 110", "attack 20"), seg("a2_pull", 700, 290, 200, "right 10 180"), {"room": "a2_devour", "enc": "seven", "hp": 1e6, "n": 700},
            seg("a2_devour", 300, 290, 200, "use 80", "attack 120", ops=[[5, [{"memory": "act2_patchwork"}]]]), seg("a2_devour", 300, 290, 120, "inv 60", ops=[[5, [{"memory": "act2_patchwork"}]]])]),
        "world_glyphs": ("sophetia", [seg("a2_scry", 640, 270, 200, "use 5", "utility 10", "use 20", "utility 30", "utility 34", "use 40", "right 45", "right 50", "utility 55", "use 60", "use 90"),
               seg("a2_scry", 960, 290, 200, "utility 10", "use 30", "use 90", "utility 120", "inv 140"), seg("a2_scry", 1060, 290, 60, "utility 10")]
            + [seg("a2_scry", 360, 290, 260, *[f"use {i}" for i in range(20, 60, 12)], "right 70 100", *[f"use {i}" for i in range(110, 150, 12)], ops=[])]),
        "world_devour": ("alex", [{"room": "a1_road", "enc": "a1_q1_bandits", "hp": 1e6, "n": 700}], {"level": "act2_a1_alainne"}),
        "world_look": ("evan", [seg("fp_checkpoint", x, y, 60, "use 10", "use 30") for x, y in trunks], {"level": "fangs_point"}),
        **{f"use_{h}": (h, [seg("utility_yard", x, y, n, *k, **o) for x, y, n, k, o in L], {"level": "test_utilities"}) for h, L in {
            "gretta": [(310, 280, 200, ["right 10 190"], {}), (430, 280, 200, [f"utility {i}" for i in range(10, 90, 4)] + ["right 110 190"], {}), (350, 240, 120, ["down 10 110"], {})],
            "evan": [(260, 236, 200, ["utility 20", "utility 45", "use 80", "use 100", "use 120"], {"ops": mind}), (260, 236, 120, ["utility 10", "use 30", "use 60"], {"ops": mind}), (320, 280, 90, ["right 10 80"], {})],
            "tulio": [(260, 236, 260, ["use 10", "down 20", "use 30", "utility 60", "use 80", "use 100", "use 130", "use 150"], {}), (260, 236, 120, ["utility 10", "utility 40", "use 60"], {})],
            "emera": [(80, 240, 260, ["use 5", "use 15", "utility 25", "use 35", "utility 40", "right 45", "utility 50", "right 55", "utility 60", "left 62", "down 64", "up 66", "use 75", "use 100", "use 110", "utility 130"], {}), (80, 240, 60, ["utility 10", "inv 30"], {})],
            "sophetia": [(520, 236, 260, ["use 5", "use 15", "utility 25", "use 35", "utility 40", "utility 44", "use 50", "right 55", "utility 57", "right 60", "utility 65", "use 75", "use 90", "utility 110", "use 130"], {})],
            "veraken": [(310, 316, 120, ["use 10", "use 20", "utility 30", "utility 50"], {}), (260, 236, 120, ["utility 10", "utility 40", "use 60"], {})]}.items()},
        # followers under orders and through a door; then three leads who each keep their own place and pockets
        "world_company": ("evan", [
            seg("a2_escort", 300, 290, 900, "right 10 60", "right 300 420", "left 500 560", keep=True, ops=[[3, [add("ref_1", 40, transitions=True), add("ref_2", 70)]], [100, [{"follower": {"wait": "ref_1"}}]], [180, [{"follower": {"follow": "ref_1"}}]],
                [240, [{"follower": {"goto": "ref_2", "x": 520, "y": 330}}]], [430, [{"follower": {"goto": "ref_1", "marker": "wagons"}}]], [600, [{"follower": {"place": "ref_2", "x": 200, "y": 260}}]], [650, [{"follower": {"dismiss": "ref_2"}}]], [700, [add("ref_1", 50)]]]),
            seg("a2_mist", 60, 290, 200, "right 20 60"), seg("a2_escort", 500, 290, 200, "right 20 60"),
            seg("a2_routes", 200, 290, 400, ops=[[5, [{"route": {"begin": ["evan", "alex", "sophetia"], "hubs": 2, "entries": {h: entry(h) for h in ("evan", "alex", "sophetia")}}}, {"add_marks": 40}, {"give_item": "ichor_vial"}]],
                [40, [{"route": {"switch": "alex"}}]], [90, [{"add_marks": 7}, {"route": {"finish_hub": True}}]], [120, [{"route": {"switch": "sophetia"}}]], [170, [{"route": {"switch": "evan"}}]], [230, [{"route": {"finish_hub": True}}, {"route": {"finish_hub": True}}]], [260, [{"route": {"switch": "alex"}}]], [300, [{"route": {"switch": "evan"}}]], [330, [{"route": {"switch": "sophetia"}}, {"catch_up": {"id": "t", "level": 6}}, {"catch_up": {"id": "t", "level": 9}}]]])]),
    }


def look_sets():
    """Scenes for what people look like: Alex's combat drawings and his fall, actions, pairs, held things, costumes, fog, light zones.
    Every template of content/cinematic_templates that uses them is played with real people. {name: (hero, segments, options)}"""
    import cinefx
    ctx = cinefx.Ctx()

    def scene(room, actors, **o):
        return {"id": o.pop("id", "zz"), "name": "", "room": room, "actors": {k: {"ref": "hero"} if v == "hero" else {"ref": "npc", "npc": v} for k, v in actors.items()}, "letterbox": False, **o}

    def made(room, template, actors, **params):
        return cinefx.compile_cinematic({**scene(room, actors), "template": template, "params": params}, ctx, "zz")[0]
    seg = lambda room, x, y, n, *ops, k=(), **o: {"room": room, "at": [x, y], "n": n, "idle": True, "script": sorted([[int(q.split()[1]), q.split()[0], 1] for q in k] + [[int(q.split()[-1]) + (len(q.split()) == 2), q.split()[0], 0] for q in k], key=lambda q: (q[0], q[2])), "face": 1, "ops": [list(q) for q in ops], **o}      # noqa: E731
    two = [{"enemy_type": "street_thug", "pos": {"x": 640, "y": 290}}, {"enemy_type": "street_thug", "pos": {"x": 760, "y": 300}}]
    awake = [2, [{"set_flag": "awakening_alex"}]]
    fights = [{"room": "ai_yard", "spawns": two, "hp": 1e6, "foe_hp": 900, "n": 900}, {"room": "ai_yard", "spawns": two, "hp": 60, "foe_hp": 4000, "n": 700},
              seg("ai_yard", 400, 290, 260, awake, k=["attack 5", "attack 30", "attack 34", "attack 60", "attack 66", "attack 72", "right 120 150", "attack 160", "attack 166", "attack 172"]),
              *[seg("ai_yard", 400, 290, 260, awake, [4, [{"sanity": -q}]], k=["right 60 90", "art1 120", "jump 150"]) for q in (30, 55, 75, 95)]]
    out = {f"look_{q}": ("alex", fights, {"level": "test_enemy_ai", "slots": ARTS["arts_" + q][3], "known": ARTS["arts_" + q][4]}) for q in ("alex_beast", "alex_time")}
    out["look_sophetia"] = ("sophetia", [seg("ai_yard", 400, 290, 420, k=["art3 5", "art4 40", "art5 70", "art1 110", "art6 150", "art2 200", "attack 240", "attack 262", "attack 284"], spawns=two, hp=1e6, foe_hp=9000)], {"level": "test_enemy_ai"})
    # the wing: Evan, a nurse with one sheet, Alex as a companion who wears hero drawings
    W = "testing_wing"
    cines = {"zz_give": made(W, "receive_item", {"a": "hero", "b": "alex"}, actor="a", giver="b"), "zz_look": made(W, "examine_object_scene", {"a": "hero"}, actor="a", to_x=200, to_y=210),
             "zz_fall": made(W, "character_collapses", {"a": "alex"}, actor="a"), "zz_wake": made(W, "character_awakens", {"a": "alex"}, actor="a"),
             "zz_sit": {**made(W, "seated_conversation", {"a": "hero", "b": "alex"}, a="a", b="b"), "dialogue": "l5_tests_alex"},
             "zz_dress": made(W, "change_clothing", {"a": "alex"}, actor="a", costume="alex_tank_top"), "zz_dress_for_good": made(W, "change_clothing", {"a": "alex"}, actor="a", costume="alex_tank_top", persist=True),
             "zz_all": scene(W, {"a": "hero", "b": "alex", "c": "doctor_vitals"}, intro=[{"action": {"actor": "b", "action": "sit", "wait": True, "max": 1}}, {"expression": {"character": "alex", "expression": "smirk"}}, {"attach": {"actor": "a", "attachment": "water_bottle_held"}},
                 {"action": {"actor": "a", "action": "recoil", "wait": True}}, {"stop_action": {"actor": "b"}}, {"action": {"actor": "c", "action": "talk"}}, {"wait": .6}, {"expression": {"character": "alex", "restore": True}}, {"detach": {"actor": "a", "attachment": "water_bottle_held"}},
                 {"ambient": "#6070a0"}, {"appearance": {"actor": "b", "costume": "alex_tank_top"}}, {"wait": .3}, {"appearance": {"actor": "b", "restore": True}}, {"appearance": {"actor": "b", "costume": "evan_default"}}, {"wait": .2}])}
    act = lambda who, what, **o: {"action": {"actor": who, "action": what, **o}}      # noqa: E731
    out["look_people"] = ("evan", [
        seg(W, 160, 210, 420, [5, [act("hero", "inspect")]], [70, [act("hero", "kneel")]], [90, [act("hero", "recoil"), act("alex", "pick_up", target="hero", facing="target")]], [130, [{"stop_action": "hero"}, act("doctor_vitals", "talk")]],
            [160, [act("alex", "sit"), act("alex", "gesture")]], [200, [{"stop_action": {"actor": "alex"}}, act("hero", "talk", owner="me", expression="angry")]], [240, [act("hero", "cast", duration=.4)]], [300, [act("hero", "dance"), act("nobody", "talk")]], k=["right 20 60", "right 215 230", "jump 280"]),
        seg(W, 160, 210, 360, [5, [{"attach": {"actor": "hero", "attachment": "water_bottle_held"}}, {"attach": {"actor": "alex", "attachment": "evan_sketchpad"}}, act("alex", "talk", prop="haven_phone_held")]], [120, [{"stop_action": "alex"}]], [150, [{"detach": {"actor": "hero"}}]],
            [170, [act("hero", "inspect", prop="water_bottle_held")]], k=["right 20 60", "left 70 100"]),
        seg(W, 200, 215, 420, [5, [{"paired_action": {"id": "sit_together", "actors": {"left": "hero", "right": "alex"}}}]], [90, [{"end_paired_action": True}]], [110, [act("hero", "inspect")]], [200, [{"paired_action": {"id": "evan_alex_train_ride", "actors": {"evan": "hero", "alex": "alex"}, "anim": "jokes"}}]],
            [300, [{"paired_action": {"id": "sit_together", "actors": {"left": "hero", "right": "alex"}}}]], [340, [{"paired_action": {"id": "sit_together", "actors": {"left": "hero"}}}]], [350, [{"end_paired_action": True}]], k=["right 20 60", "right 210 280", "right 360 400"]),
        seg(W, 200, 215, 300, [5, [{"appearance": {"character": "alex", "costume": "alex_tank_top"}}, {"expression": {"character": "alex", "expression": "smirk"}}, {"prefetch_appearance": "alex_vitals"}]], [60, [{"appearance": {"character": "alex", "costume": "alex_vitals"}}]], [100, [act("alex", "sit")]],
            [150, [{"appearance": {"costume": "evan_vitals"}}]], [180, [{"appearance": {"actor": "alex", "costume": "evan_default"}}]], [210, [{"appearance": {"character": "alex"}}, {"expression": {"character": "alex"}}]]),
        seg(W, 160, 210, 300, [5, [{"script": [{"action": {"action": "inspect", "wait": True}}, {"action": {"actor": "alex", "action": "sit"}}, {"wait": .4}, {"paired_action": {"id": "sit_together", "actors": {"left": "hero", "right": "alex"}}}, {"wait": .5}, {"end_paired_action": True}]}]]),
        *[seg(W, 190, 212, n, [5, [{"cinematic": c}]], k=[f"use {i}" for i in range(60, n, 25)], keep=True) for c, n in (("zz_give", 200), ("zz_look", 260), ("zz_fall", 160), ("zz_wake", 200), ("zz_sit", 420), ("zz_dress", 120), ("zz_all", 260), ("zz_dress_for_good", 120))],
        seg(W, 190, 212, 200, [5, [{"cinematic": "zz_all"}]], k=["inv 20 90"], keep=True), seg("research_lounge", 100, 205, 30)],
        {"level": "level5_the_study", "wear": ["alex_tank_top", "alex_vitals", "evan_vitals"], "cines": cines, "costumes": {"evan_default": {"anchors": {"hand_r": [15, -44]}}, "alex_hoodie": {"anchors": {"hand_r": [14, -42]}}}})
    H = "hospital_subject_room"
    out["look_pair"] = ("evan", [
        seg(H, 120, 215, 400, [5, [{"paired_action": {"id": "evan_supports_alex", "actors": {"supporter": "hero", "supported": "alex_asleep"}}}]], [260, [{"end_paired_action": True}]], k=["right 20 90", "left 110 160", "right 280 330"]),
        seg(H, 120, 215, 300, [5, [{"cinematic": "zz_support"}]], keep=True), seg("hospital_corridor", 120, 210, 200, [5, [{"paired_action": {"id": "evan_alex_corridor_scene", "actors": {"supporter": "hero", "supported": "rose"}, "anim": "point"}}]], [90, [{"action": {"actor": "rose", "action": "use_item"}}]])],
        {"level": "hospital_awakening", "cines": {"zz_support": made(H, "paired_support", {"a": "hero", "b": "alex_asleep"}, supporter="a", supported="b", to_x=170, to_y=212, t=2)}})
    P = json.loads((ROOT / "content/levels/test_lighting/test_lighting.level.json").read_text(encoding="utf-8"))
    presets = [q for r in P["rooms"] if r["id"] == "magick_lab" for q in r["lighting"]["presets"]]
    out["look_light"] = ("evan", [seg("magick_lab", 300, 210, 60 * len(presets) + 120, *[[5 + 60 * i, [{"lighting": {"preset": q, "t": .6}}]] for i, q in enumerate(presets)], [60 * len(presets) + 10, [{"lighting": {"zone": "mist", "on": True, "wash": .6, "color": "#ff8040", "t": 0}}]],
        [60 * len(presets) + 60, [{"lighting": {"reset": True, "t": .5}}]], k=["right 30 200", "left 230 400"])], {"level": "test_lighting"})
    out["look_fog"] = ("evan", [seg("wild_mist", 500, 290, 260, [60, [{"cinematic": "zz_fog"}]], k=["right 5 50", "right 190 240"], keep=True)],
        {"level": "test_wilderness", "cines": {"zz_fog": scene("wild_mist", {"a": "hero"}, intro=[{"fog": {"alpha": 0}}, {"wait": 1}, {"fog": {"alpha": 1.4}}, {"wait": 1}])}})
    return {k: (h, s, {"look": True, **o}) for k, (h, s, o) in out.items()}


def do_arenas(names):
    for name, A in arena_sets().items():
        if names and name not in names and not any(name.startswith(q) for q in names):
            continue
        with page() as ev:
            ev(RECORDER)
            res = ev(ARENA_RUN % json.dumps(A))
        print(name, len(res["states"]), "steps,", len(A["segments"]), "segments", "LEFT FOR " + res["left"] if res["left"] else "", flush=True)
        dump(GOLD / f"{name}.trace.json.gz", {"level": A["level"], "whole": False, "dt": 1 / 30, "seed": 12345, "start": {"hero": A["hero"]}, "arena": A, "ended": A["level"], **res}, gz=True)


# moments of the arenas that show what a status, a barrier, a guard, a false image, an objective or a hidden enemy looks like
ARENA_SHOTS = {"systems_evan": [30, 215, 420, 660, 905, 1560, 3600, 4110, 4800], "foes_1": [], "enc_test_act2_systems": []}


def do_arena_shots(names):
    """build/godot/arena_js/<name>@<step>.png and arena.job.json for tests/shots.gd: the same step in both engines, to look at (not a test)"""
    import base64
    job, sets = [], arena_sets()
    (OUT / "arena_js").mkdir(parents=True, exist_ok=True)
    for q in names or [f"{k}@{i}" for k, L in ARENA_SHOTS.items() for i in L]:
        name, i = q.split("@")
        with page(scale=2) as ev:
            ev(RECORDER)
            ev(ARENA_RUN % json.dumps(sets[name] | {"stop": int(i)}))
            url = ev("(async()=>{const r=window.__rng();LFX.budget=HRS.budget=1e9;draw();await AM.pinAll();draw();draw();window.__seed(r);return cv.toDataURL('image/png')})()")
        (OUT / "arena_js" / f"{q}.png").write_bytes(base64.b64decode(url.split(",", 1)[1]))
        job.append({"name": q, "level": name, "replay": int(i)})
        (OUT / "arena.job.json").write_text(json.dumps(job))
        print("shot", q, flush=True)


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
 await AM.pinAll();LFX.budget=HRS.budget=1e9;draw();return cv.toDataURL('image/png')})()"""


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


STRIP = r"""(async()=>{const T=%s,every=%d,k=LEVEL_BY_ID[T.level],out=[];HERO=T.start.hero;begin(k);window.__seed(T.seed);let ki=0;await AM.pinAll();LFX.budget=HRS.budget=1e9; /* every tint and resample in the frame that needs it, however slow the machine */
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
    elif cmd == "arena_shots":
        do_arena_shots(rest)
    elif cmd == "arenas":
        do_arenas(rest)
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
    else:
        raise SystemExit(__doc__)
