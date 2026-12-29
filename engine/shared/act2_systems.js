// Act II gameplay foundations (design/rules/act2-systems.md): engine glue for statuses, wards, Mist, traps, factions and
// targeting, followers and ally actions, stealth and restraint, mind sweep, tracking, scrying, investigations, memory dives,
// Precognition previews, drills, encounter objectives and routes. Inlined into the engine's block scope: it uses the engine's
// globals (S, p, room, sy, ...). Everything is opt-in room / encounter / enemy data; without it nothing here runs.
// Pure rules live in statusfx.js, factionfx.js, routefx.js, followfx.js, encounterfx.js.
const A2_KEYS=['wards','mist','hazards','plates','stealth','minds','trails','investigations','drills'];   // room master fields
const a2Raw=()=>room.act2||{};
const a2Rt=()=>room.a2||(room.a2={fields:[],hazards:[],plates:{},watch:{},fx:[],evT:0});
const a2Dist=(ax,az,bx,bz)=>Math.hypot(ax-bx,(az-bz)/ART.depth_scale);
const a2Rect=a=>({x:jx(a.x),z:jz(a.y),w:jx(a.w),d:jx(a.h)});
const a2In=(r,x,z)=>x>=r.x&&x<=r.x+r.w&&z>=r.z&&z<=r.z+r.d;
const a2Flag=(kind,id)=>'a2:'+levelIdOf(LEVEL)+':'+rk+':'+id+':'+kind;   // persistent outcomes, namespaced like utility flags
const a2Combat=()=>S.inCombat||hostileHere();
function a2Enter(){const D=a2Raw(),A=room.a2={fields:[],hazards:[],plates:{},watch:{},fx:[],evT:0};S.sense=null;S.restrain=null;S.blind=false;S.a2Pred=[];
  for(const w of D.wards||[])a2AddField({...w,x:jx(w.pos.x),z:jz(w.pos.y)});
  for(const m of D.mist||[]){const r=a2Rect(m.area);A.fields.push({...m,kind:'mist',shape:'rect',...r,x0:r.x,w0:r.w,t:Infinity})}
  for(const h of D.hazards||[])A.hazards.push({...h,...a2Rect(h.area),live:0,clock:0,armed:null,hitT:0});
  for(const n of room.npcs||[])if(n.restrain&&S.flags[utilityKey('restrained',n.id)])n.restrained=1}   // stays that way after a save is loaded

// ---------- status effects ----------
const a2StatusMap=id=>(S.statusBy||(S.statusBy={}))[id]||(S.statusBy[id]={});
const a2HeroCtx=()=>({warlock:isWarlock(HERO),mana:(CHARS[HERO].max_mana||0)>0,imm:S.ctlImm||0});
const a2FoeCtx=e=>{const d=ENEMIES[e.k]||{};return{warlock:false,eldritch:!!d.eldritch,mechanical:d.family==='construct',mana:!!d.uses_mana,boss:!!e.boss,imm:e.ctlImm||0,resist:k=>resistOf(e,k),immune:id=>(d.status_immune||[]).includes(id)}};
const A2_NOMODS=StatusFX.mods({statuses:{}},{},{});
const heroMods=()=>{const m=S&&S.statusBy&&S.statusBy[HERO];return m&&Object.keys(m).length?StatusFX.mods(STATUSES,m,a2HeroCtx()):A2_NOMODS};
const foeMods=e=>e&&e.status&&Object.keys(e.status).length?StatusFX.mods(STATUSES,e.status,a2FoeCtx(e)):A2_NOMODS;
// v: "id" or {apply:id, duration?, magnitude?}
function a2Apply(target,v){const o=typeof v==='string'?{apply:v}:v,id=o.apply,hero=target==='hero';
  const own=(STATUSES.statuses[id]||{}).owner;if(hero&&own&&own!==HERO)return{ok:false,reason:'not_owner'};
  const map=hero?a2StatusMap(HERO):(target.status||(target.status={})),r=StatusFX.apply(STATUSES,map,id,o,hero?a2HeroCtx():a2FoeCtx(target));
  if(r.ok&&!r.refreshed){const n=STATUSES.statuses[id],x=hero?p:target;pop(x.x,x.z,(hero?p.y+92:target.y+40),n.name,n.color||'#ddd');
    if(hero&&n.no_act){p.atk=null;p.cast=null;p.channel=null;p.dash=null}
    if(!hero&&n.no_act&&target.ai&&target.ph){target.ph=null;target.atkId=null;aiGoto(target,target.ai.engage||target.ai.start)}}
  return r}
function a2Statuses(list,target){for(const v of [].concat(list||[]))a2Apply(target,v)}
function a2TickStatus(dt){
  for(const id in S.statusBy||{})if(id!==HERO)StatusFX.tick(STATUSES,S.statusBy[id],dt,{warlock:isWarlock(id),mana:(CHARS[id].max_mana||0)>0},{});   // out of control: only the clock runs
  if(S.ctlImm>0)S.ctlImm-=dt;
  const m=S.statusBy&&S.statusBy[HERO];if(m&&Object.keys(m).length){let ko=false;
    StatusFX.tick(STATUSES,m,dt,a2HeroCtx(),{dot:(id,f)=>{if(S.debug&&S.debug.invuln)return;const d=Math.max(1,Math.round(STAT.maxHp*f));p.hp-=d;S.regenT=0;pop(p.x,p.z,p.y+70,'-'+d,STATUSES.statuses[id].color);if(p.hp<=0)ko=true},
      heal:f=>{p.hp=Math.min(STAT.maxHp,p.hp+STAT.maxHp*f)},sanity:v=>sanityChange(HERO,v,'external'),mana:f=>{const c=CH();c.mana=Math.max(0,c.mana-(CHARS[HERO].max_mana||0)*f)},
      expired:id=>{if((STATUSES.statuses[id].tags||[]).includes('hard_control'))S.ctlImm=STATUSES.post_control_immunity_s}});
    if(ko&&!ACOMBAT.koBeat())knockedOut()}
  if(S.freeze)return;   // enemies' timers and periodic damage wait for the thaw
  for(const e of [...(room.enemies||[])]){if(e.ctlImm>0)e.ctlImm-=dt;if(e.dead||!e.status||!Object.keys(e.status).length)continue;
    StatusFX.tick(STATUSES,e.status,dt,a2FoeCtx(e),{dot:(id,f)=>{if(e.dead||e.yielded)return;const d=Math.max(1,Math.round(e.max*f));e.hp-=d;pop(e.x,e.z,e.y+26,String(d),STATUSES.statuses[id].color);if(e.hp<=0)killEnemy(e)},
      heal:f=>{e.hp=Math.min(e.max,e.hp+e.max*f)},expired:id=>{if((STATUSES.statuses[id].tags||[]).includes('hard_control'))e.ctlImm=STATUSES.post_control_immunity_s}})}}

// ---------- the one place damage to an enemy is adjusted (absorb shields, damage types, exposure, illusions, spar floor) ----------
function a2FoeTakes(e,d,dtype,o){if(!d)return d;const def=ENEMIES[e.k]||{};
  if(e.illusion){e.hp=0;e.dead=true;e.deadT=1.4;e.gone=1;e.nonlethal=1;sparks(e.x,e.z,e.y+20,14,'#5a4a78');aiFire(e.illusionOf||e,'illusion_broken');return 0}
  const M=heroMods();if(!(o&&o.ally)){d*=M.damage_out;if(dtype==='physical')d*=M.physical_out;else{d*=M.magic_out;if(dtype==='eldritch')d*=M.eldritch_out}}
  const F=foeMods(e);d*=F.damage_in;if(dtype==='eldritch')d*=F.eldritch_in;
  if(def.damage_types&&def.damage_types[dtype]!=null)d*=def.damage_types[dtype];
  if(e.expose>1)d*=e.expose;
  d=Math.max(1,Math.round(d));
  if(dtype==='light')aiFire(e,'hurt_light');
  if(e.absorb&&e.absorb.hp>0){const a=Math.min(e.absorb.hp,d);e.absorb.hp-=a;d-=a;pop(e.x,e.z,e.y+44,'('+Math.round(a)+')','#a9c4dc');if(e.absorb.hp<=0){e.absorb=null;sparks(e.x,e.z,e.y+20,16,'#cfe2ff');aiFire(e,'barrier_broken')}}
  return d}

// ---------- ward fields, Mist volumes ----------
function a2AddField(w){const f={kind:'chain',shape:'circle',t:w.duration_s??Infinity,T:w.duration_s??Infinity,...w,r:jx(w.radius??w.r??90)};
  f.suppress=w.suppress??f.kind==='chain';a2Rt().fields.push(f);return f}
const a2FieldPos=f=>f.owner&&f.attached?{x:f.owner.x,z:f.owner.z}:{x:f.x,z:f.z};
const a2FieldOn=f=>f.t>0&&!(f.if&&!cond(f.if))&&!(f.owner&&(f.owner.dead||f.owner.yielded))&&!(f.disarm&&S.flags[f.disarm]);
function a2WardAt(x,z){for(const f of (room.a2&&room.a2.fields)||[])if(f.kind==='chain'&&a2FieldOn(f)){const q=a2FieldPos(f);if(a2Dist(x,z,q.x,q.z)<=f.r)return f}return null}
const heroSuppressed=()=>{if(!room||!room.a2||!room.a2.fields.length||!isWarlock(HERO))return false;const f=a2WardAt(p.x,p.z);return !!(f&&f.suppress)};
// a ward stops shadow magick at its edge; it never stops an ordinary object thrown by telekinesis (updateUtilityWorld is untouched)
const a2Warded=(x,z,dtype)=>dtype==='eldritch'&&!!a2WardAt(x,z);
function a2MistAt(x,z){for(const f of (room.a2&&room.a2.fields)||[])if(f.kind==='mist'&&a2FieldOn(f)&&a2In(f,x,z)&&!a2WardAt(x,z))return f;return null}
function a2TickFields(dt){const A=room.a2;if(!A)return;const heroWard=a2WardAt(p.x,p.z);
  for(const f of A.fields){if(f.t!==Infinity)f.t-=dt;
    if(f.kind==='chain'&&a2FieldOn(f)){const q=a2FieldPos(f);
      for(const e of room.enemies||[])if(!e.dead&&(ENEMIES[e.k]||{}).eldritch&&a2Dist(e.x,e.z,q.x,q.z)<=f.r){a2Quiet(e,'bound');
        if(f.beyond_hp_fraction_per_s){f.bT=(f.bT||0)+dt;if(f.bT>=1){f.bT-=1;e.hp-=Math.max(1,Math.round(e.max*f.beyond_hp_fraction_per_s));if(e.hp<=0)killEnemy(e)}}}}
    if(f.kind==='mist'&&f.speed&&a2FieldOn(f)){   // advancing front: grows from its own edge toward "toward"; a ward holds it back
      const dir=f.toward==='left'?-1:1,edge=dir>0?f.x+f.w:f.x,lim=f.limit!=null?jx(f.limit):(dir>0?room.w:0),step=jx(f.speed)*dt,held=A.fields.some(w=>w.kind==='chain'&&a2FieldOn(w)&&Math.abs(a2FieldPos(w).x-dir*(w.r+jx(ACT2R.mist.ward_margin_px))-edge)<=step*1.5+1);
      if(!held&&(dir>0?edge<lim:edge>lim)){f.w+=step;if(dir<0)f.x-=step}}}
  A.fields=A.fields.filter(f=>f.t>0);
  if(heroWard){const was=S.inWard;S.inWard=1;if(isWarlock(HERO)&&heroWard.suppress){a2Quiet('hero','bound');if(!was){toast={t:1.8,s:'The Chain smothers it.'};evHook('ward',{event:'enter'})}}
      if(heroWard.warlock_hp_fraction_per_s&&isWarlock(HERO)){S.wardT=(S.wardT||0)+dt;if(S.wardT>=1){S.wardT-=1;const d=Math.max(1,Math.round(STAT.maxHp*heroWard.warlock_hp_fraction_per_s));p.hp-=d;pop(p.x,p.z,p.y+70,'-'+d,'#e8d9a0');if(p.hp<=0){knockedOut();return}}}}
  else if(S.inWard){S.inWard=0;evHook('ward',{event:'leave'})}
  const mist=a2MistAt(p.x,p.z);if(!!mist!==!!S.inMist){S.inMist=mist?1:0;S.mistT=0;evHook('mist',{event:mist?'enter':'leave'})}
  if(mist&&!(isWarlock(HERO)&&mist.affects!=='all')){if((S.mistT=(S.mistT||0)-dt)<=0){S.mistT=ACT2R.mist.status_every_s;a2Statuses(mist.status||['dread'],'hero')}}}
// a short self-refreshing status (standing in a field): no popup spam
function a2Quiet(t_,id){const hero=t_==='hero',map=hero?a2StatusMap(HERO):(t_.status||(t_.status={}));StatusFX.apply(STATUSES,map,id,{duration:ACT2R.ward.bound_refresh_s},hero?a2HeroCtx():a2FoeCtx(t_))}
// authored order to the Beyond (a story beat, never an ability): creatures without "defies_warlocks" obey
function a2MistCommand(v){let n=0;for(const e of room.enemies||[]){if(e.dead||!(ENEMIES[e.k]||{}).eldritch||(v.target&&e.id!==v.target))continue;if(e.ai.defies_warlocks){aiFire(e,'command_refused',{order:v.order});continue}
    e.dispForce=v.order==='release'?null:'neutral';aiDispUpdate(e);if(v.order==='retreat'&&e.ai.states.flee)aiGoto(e,'flee');aiFire(e,'warlock_command',{order:v.order});n++}evHook('mist',{event:'command'});return n}

// ---------- environmental traps ----------
// {id, kind, area, cycle:{period_s, warn_s, active_s, phase_s}} or {trigger:"enter"|"flag:<id>", warn_s, active_s, once}; damage_fraction, status, hits:["hero","enemies"], magical, disarm:<flag>
const a2HazFlag=h=>h.disarm||a2Flag('disarmed',h.id);
const a2HazOff=h=>!!S.flags[a2HazFlag(h)]||(h.once&&!!S.flags[a2Flag('spent',h.id)])||(h.if&&!cond(h.if));
// seconds until it next hurts (0 = now, null = nothing coming)
function a2HazEta(h){if(a2HazOff(h))return null;if(h.cycle){const c=h.cycle,u=(h.clock+(c.phase_s||0))%c.period_s;return u<c.active_s?0:c.period_s-u}if(h.live>0)return 0;return h.armed!=null?Math.max(0,h.armed):null}
const a2HazWarn=h=>{const e=a2HazEta(h);return e!=null&&e>0&&e<=(h.cycle?h.cycle.warn_s:h.warn_s||0)};
function a2TickHazards(dt){const A=room.a2;if(!A)return;
  for(const h of A.hazards){if(a2HazOff(h)){h.live=0;h.armed=null;continue}const inside=a2In(h,p.x,p.z)&&p.y<(h.height??40);h.clock+=dt;if(h.hitT>0)h.hitT-=dt;
    if(h.cycle)h.live=a2HazEta(h)===0?1:0;
    else if(h.live>0){h.live-=dt;if(h.live<=0){h.live=0;if(h.once){S.flags[a2Flag('spent',h.id)]=1;runEffects(h.on_spent)}}}
    else if(h.armed!=null){h.armed-=dt;if(h.armed<=0){h.armed=null;h.live=h.active_s||.3;sparks(h.x+h.w/2,h.z+h.d/2,10,14);if(h.shake)quake(h.shake,.3);runEffects(h.on_trigger)}}
    else if(h.trigger==='enter'?inside&&(!h.rearm||!h.was):h.trigger&&h.trigger.startsWith('flag:')&&S.flags[h.trigger.slice(5)])h.armed=h.warn_s||0;
    h.was=inside;if(!(h.live>0)||h.hitT>0)continue;const hits=h.hits||['hero'];let hit=false;
    if(inside&&hits.includes('hero')&&!(p.inv>0||(p.dash&&p.dash.inv>0)||(p.tp&&p.tp.inv>0))){hit=true;a2Harm(h.damage_fraction||0,h.status,h.stagger_s);if(!room.a2||room.a2!==A)return}
    if(hits.includes('enemies'))for(const e of [...(room.enemies||[])])if(!e.dead&&!(e.invuln>0)&&!e.fly&&a2In(h,e.x,e.z)){hit=true;a2HarmFoe(e,h.damage_fraction||0,h.status,h.stagger_s)}
    if(hit)h.hitT=h.re_hit_s??ACT2R.hazard.re_hit_s}}
function a2Harm(f,status,stag){if(S.debug&&S.debug.invuln)return;if(f){const d=artAbsorb(artMitigate(Math.max(1,Math.round(STAT.maxHp*f*heroMods().damage_in)))).d;p.hp-=d;S.regenT=0;if(d)pop(p.x,p.z,p.y+70,'-'+d,'#ff7060')}
  p.inv=Math.max(p.inv,.5);sparks(p.x,p.z,p.y+30,8);if(stag){p.hurtT=stag;p.atk=null;p.cast=null;p.kbx=-p.face*80;p.kbz=0}if(p.hp<=0){knockedOut();return}a2Statuses(status,'hero')}
function a2HarmFoe(e,f,status,stag){if(f){const d=Math.max(1,Math.round(e.max*f*(e.boss?.25:1)));e.hp-=d;e.flash=.12;pop(e.x,e.z,e.y+26,String(d),'#ffd060')}if(e.hp<=0){S.noDevour=1;try{killEnemy(e)}finally{S.noDevour=0}return}if(stag)staggerEnemy(e,stag);a2Statuses(status,e)}

// ---------- breakable objects, remote levers, pressure plates ----------
// prop "breakable": {hits, effects, explode:{radius, damage_fraction, status, stagger_s}}; broken stays broken (utility flag "removed")
function a2Break(P,n=1){const B=P.breakable;if(!B||P.hid||utilityFlag('removed',P))return false;P.brk=(P.brk||0)+n;sparks(P.cx,P.zf,24,8,'#c8a878');if(P.brk<(B.hits||1))return true;
  S.flags[utilityKey('removed',P.id)]=1;P.hid=true;room.blocks=room.blocks.filter(b=>b.prop!==P);sparks(P.cx,P.zf,20,22,'#c8a878');runEffects(B.effects,P);evHook('prop',{prop:P.id,event:'broken'});
  const X=B.explode;if(X){quake(X.shake||5,.25);const r=jx(X.radius);if(a2Dist(p.x,p.z,P.cx,P.zf)<=r&&!(p.inv>0||(p.dash&&p.dash.inv>0)))a2Harm(X.damage_fraction||0,X.status,X.stagger_s);
    for(const e of [...(room.enemies||[])])if(!e.dead&&!(e.invuln>0)&&a2Dist(e.x,e.z,P.cx,P.zf)<=r)a2HarmFoe(e,X.damage_fraction||0,X.status,X.stagger_s);
    for(const q of room.props||[])if(q!==P&&q.breakable&&q.breakable.explode&&!q.hid&&a2Dist(q.cx,q.zf,P.cx,P.zf)<=r)a2Break(q,99)}
  return true}
const a2Breakables=()=>(room.props||[]).filter(P=>P.breakable&&!P.hid&&(!P.cond||cond(P.cond)));
function a2SwingProps(reach,depth=26){for(const P of a2Breakables()){const f=(P.cx-p.x)*p.face;if(f>-10&&f<reach+14&&Math.abs(P.zf-p.z)<depth+10&&p.y<50)a2Break(P)}}
function a2ShotProps(s){for(const P of a2Breakables())if(Math.abs(P.cx-s.x)<s.r+18&&Math.abs(P.zf-s.z)<s.r*.7+16){a2Break(P);s.left=0;return true}return false}
function a2TickPlates(){const A=room.a2;for(const q of a2Raw().plates||[]){const r=a2Rect(q.area),st=A.plates[q.id];
    const on=(a2In(r,p.x,p.z)&&p.y<4)||(room.props||[]).some(P=>!P.hid&&P.tags&&P.tags.includes('telekinesis')&&utilityFlag('placed',P)&&a2In(r,P.cx,P.zf))||room.blocks.some(b=>b.push&&a2In(r,b.x+b.w/2,b.z+b.d/2))||npcsHere().some(n=>n.follower&&a2In(r,n.x,n.z));
    if(on===!!st)continue;A.plates[q.id]=on;if(q.latch&&!on)continue;runEffects(on?q.on_press:q.on_release);evHook('prop',{prop:q.id,event:on?'pressed':'released'})}}

// ---------- factions, dynamic hostility, eligible targets ----------
// the enemy's own file says its faction; one spawn may say otherwise. Either can depend on conditions.
const a2Faction=e=>FactionFX.pick((e.spawnCfg||{}).faction||(ENEMIES[e.k]||{}).faction,cond);
const a2HeroSide=()=>FactionFX.heroFaction(FACTIONS,HERO,cond);
const a2ToHero=e=>FactionFX.towardHero(FACTIONS,a2Faction(e),HERO,{cond,story:S.allegiance,warlock:isWarlock(HERO),no_kin:(e.ai.targeting||{}).warlock_kin===false});
const a2Rel=(e,f)=>FactionFX.relation(FACTIONS,a2Faction(e),f,S.allegiance);
// people an enemy may go for: whoever the running encounter asks the player to keep safe
function a2Wards(){const R=S.enc&&S.enc.room===rk&&S.enc.resolution;if(!R||!R.npcs)return[];return npcsHere().filter(n=>R.npcs.includes(n.id))}
function a2PickTarget(e){const T=e.ai.targeting;if(!T||e.dead||e.yielded||e.illusion)return null;
  if(e.tgt&&(e.tgtT-=FDT)>0&&!(e.tgt.o.dead||e.tgt.o.yielded||e.tgt.o.hidden))return e.tgt;
  let best=null,bd=1e9;const see=jx(T.range??420),heroOk=a2ProvokedOrHostile(e);if(heroOk){bd=aiDist(e)}
  for(const n of a2Wards()){if(a2Rel(e,n.faction||'civilian')!=='hostile'&&!T.npcs)continue;const d=Math.hypot(n.x-e.x,n.z-e.z)*(T.prefer==='npc'?.4:1);if(d<Math.min(bd,see)){bd=d;best={type:'npc',o:n}}}
  if(T.enemies!==false)for(const o of room.enemies||[]){if(o===e||o.dead||o.yielded||o.hidden||a2Rel(e,a2Faction(o))!=='hostile')continue;const d=Math.hypot(o.x-e.x,o.z-e.z);if(d<Math.min(bd,see)){bd=d;best={type:'enemy',o}}}
  e.tgt=best;e.tgtT=.5;return best}
function a2ProvokedOrHostile(e){const T=S.proxyT;S.proxyT=null;try{return aiDispOf2(e)==='hostile'}finally{S.proxyT=T}}
const aiDispOf2=e=>e.ai.disposition?aiDispOf(e):'hostile';
// a hit meant for someone else: the person being protected gains threat, a rival enemy takes ordinary damage (no player credit)
function a2HitProxy(e,mult,q){const T=q||S.proxyT;if(!T||!e)return;
  if(T.type==='npc'){const n=T.o,R=S.enc&&S.enc.resolution;if(!R)return;let k=mult;for(const f of artWorld().fields)if(f.ally&&a2Dist(n.x,n.z,f.x,f.z)<=f.r)k*=1-(f.ally.damage_reduction||0);
    S.enc.threat=Math.min(1,(S.enc.threat||0)+(R.threat_per_hit??ACT2R.threat.per_hit)*k);if(S.enc.threat>=1-1e-9)S.enc.overrun=1;n.flash=.15;sparks(n.x,n.z,34,8,'#ff9070');pop(n.x,n.z,74,'!','#ff9070');return}
  const o=T.o;if(o.dead||o.invuln>0)return;const a=enemyStats(e),b=enemyStats(o),d=a2FoeTakes(o,dmgCalc(a.atk,mult,b.armor,a.pierce),'physical',{ally:1});if(!d)return;
  o.hp-=d;o.flash=.12;pop(o.x,o.z,o.y+26,String(d),'#b8b8b8');if(o.ai&&!o.aggro){o.tgt={type:'enemy',o:e};o.tgtT=1.5}
  if(o.hp<=0){o.killCredited=1;o.dead=true;o.deadT=0;o.intent=null;aiOnDeath(o)}else aiFire(o,'hurt',{damage:d})}
function a2ShotProxy(s){const T=s.px;if(!T||T.o.dead)return false;const o=T.o,y=T.type==='npc'?30:o.y;
  if(Math.abs(o.x-s.x)<s.r+12&&Math.abs(o.z-s.z)<s.r*.7+12&&Math.abs(y-s.y)<s.r+34){a2HitProxy(s.owner,s.mult,T);sparks(s.x,s.z,s.y,6,s.col);s.life=0;return true}return false}

// ---------- followers (engine/shared/followfx.js; design/rules/followers.md) ----------
// S.followers holds the records (saved); the NPC object lives in ROOMS[f.room].npcs, so drawing, talk and cinematics apply.
// folSync() is the only code that moves NPC objects between rooms. The presentational NPC field "follow" is separate.
function folBlocked(x,z){const[z0,z1]=zr();return x<FW||x>RW()-FW||z<z0||z>z1||!!blocker(x,z,0)}
const folLeader=()=>({x:p.x,z:p.z,face:p.face,room:rk});
const folEnv=dt=>({blocked:folBlocked,dt:dt||1/60,cond:c=>cond(c)});
const folNpc=f=>((ROOMS[f.room]||{}).npcs||[]).find(n=>n.id===f.id&&n.follower);
function folSync(){for(const f of S.followers||[]){
    for(const k in ROOMS){const R=ROOMS[k];if(R.npcs&&R.npcs.some(n=>n.id===f.id&&(k!==f.room||!n.follower)))R.npcs=R.npcs.filter(n=>n.id!==f.id||(k===f.room&&n.follower))}
    const R=ROOMS[f.room];if(!R)continue;R.npcs=R.npcs||[];let n=R.npcs.find(n=>n.id===f.id);
    if(!n){n=JSON.parse(JSON.stringify(f.tpl));n.follower=true;delete n.wr;delete n.home;R.npcs.push(n)}
    n.x=f.x;n.z=f.z;n.face=f.face}}
function folMarkerAt(R,v){const m=v.marker!=null?((R.markers||{})[v.marker]||(R.spawns||{})[v.marker]):null;
  if(m)return{x:m.x,z:m.z,marker:v.marker};if(v.x!=null)return{x:jx(v.x),z:v.y!=null?jz(v.y):p.z,marker:null};return null}
function folEffect(v){const L=S.followers||(S.followers=[]);
  if(v.add){const id=v.add;let f=L.find(x=>x.id===id);
    if(!f){let at=null,src=null;for(const k in ROOMS){const n=(ROOMS[k].npcs||[]).find(n=>n.id===id);if(n&&(!src||k===rk)){src=n;at={room:k,x:n.x,z:n.z,face:n.face||1}}}
      if(!src){cineDiag('follower_missing',{npc:id});return false}
      const tpl=JSON.parse(JSON.stringify(src));delete tpl.follower;
      f=FollowFX.make(id,tpl,at,{distance:v.distance!=null?v.distance*K:null,speed:v.speed!=null?v.speed*K:null,transitions:v.transitions,if:v.if||null});L.push(f)}
    else{if(v.distance!=null)f.dist=v.distance*K;if(v.transitions!=null)f.transitions=v.transitions;FollowFX.command(f,'follow')}
    folSync();evHook('follower',{npc:id,event:'add'});return true}
  const cmd=['dismiss','wait','follow','goto','place'].find(c=>v[c]!=null),id=v[cmd],f=L.find(x=>x.id===id);
  if(!f){cineDiag('follower_missing',{npc:id,command:cmd});return false}
  if(cmd==='goto'||cmd==='place'){const r=v.room||(cmd==='goto'?f.room:rk),R=ROOMS[r],d=R&&folMarkerAt(R,v);if(!d){cineDiag('follower_bad_destination',v);return false}
    FollowFX.command(f,cmd,{room:r,x:d.x,z:d.z,marker:d.marker})}
  else FollowFX.command(f,cmd);
  folSync();evHook('follower',{npc:id,event:cmd});return true}
function folOnEnter(from,to){const L=S.followers;if(!L||!L.length||S.folInit||from==null||from===to||!ROOMS[from])return;
  const res=FollowFX.transition(L,from,to,folLeader(),folEnv());folSync();
  for(const r of res){if(r.moved)evHook('follower_arrive',{npc:r.id,room:to});else evHook('follower',{npc:r.id,event:'separated'})}}
function updFollowerRecords(dt){const L=S.followers;if(!L||!L.length||S.preview)return;const ld=folLeader(),env=folEnv(dt);
  for(const f of L){if(f.room!==rk||f.state==='dismissed')continue;let n=folNpc(f);if(!n){folSync();n=folNpc(f);if(!n)continue}
    if(n.x!==f.x||n.z!==f.z){f.x=n.x;f.z=n.z}   // a cinematic, a script or the Studio moved the NPC object: its result wins
    if(FollowFX.reunite(f,ld))evHook('follower',{npc:f.id,event:'reunite'});
    const e=FollowFX.step(f,ld,env);n.x=f.x;n.z=f.z;n.face=f.face;n.walking=e.walking?1:0;if(n.flash>0)n.flash-=dt;
    if(e.arrived)evHook('follower_arrive',{npc:f.id,room:rk,...(typeof e.arrived==='string'?{marker:e.arrived}:{})});
    const ms=room.markers||{};let at=null;for(const m in ms)if(Math.hypot(ms[m].x-f.x,ms[m].z-f.z)<=28*K/1.2){at=m;break}
    if(at!==f.at){f.at=at;if(at&&f.state==='follow')evHook('follower_arrive',{npc:f.id,room:rk,marker:at})}}}

// ---------- ally actions (content/ally_actions/): authored help that never switches control ----------
const a2AllyNpc=a=>npcsHere().find(n=>(n.actor===a.actor||n.id===a.actor)&&!n.restrained);
const a2AllyReady=a=>(!a.requires||cond(a.requires))&&!(((S.allyCd||{})[a.id]||0)>0)&&!!a2AllyNpc(a);
const a2AllyPrompt=()=>Object.values(ALLYACT).find(a=>a.trigger.type==='prompt'&&a2AllyReady(a)&&a2AllyTarget(a));
const a2Casting=e=>e.ai&&e.ph==='tell'&&((e.ai.attacks[e.atkId]||{}).magical||(e.ai.attacks[e.atkId]||{}).interruptible);
function a2AllyTarget(a){const n=a2AllyNpc(a);if(!n)return null;if(a.effect.type==='ward')return n;const r=jx(ACT2R.ally.range_px),L=(room.enemies||[]).filter(e=>!e.dead&&!e.yielded&&!(e.invuln>0)&&e.aggro!==false&&(e.disp||'hostile')==='hostile'&&Math.hypot(e.x-n.x,e.z-n.z)<=r);
  L.sort((x,y)=>(a.prefer==='casting'?(a2Casting(y)?1:0)-(a2Casting(x)?1:0):0)||Math.hypot(x.x-n.x,x.z-n.z)-Math.hypot(y.x-n.x,y.z-n.z));return L[0]||null}
function allyAtk(id){const lv=CH().level,c=S.chars[id];return c?charStat(id).atk:derive(baseOf(id,lv,{}),lv).atk}
function a2AllyAct(id,cue){const a=ALLYACT[id];if(!a||!a2AllyReady(a)||S.dis.has('offense'))return false;const n=a2AllyNpc(a),e=a2AllyTarget(a);if(!e)return false;(S.allyCd||(S.allyCd={}))[id]=a.trigger.cooldown_s||0;
  const X=a.effect;if(a.bark)n.bub={s:a.bark,t:2};
  if(X.type==='ward'){a2AddField({...X.ward,owner:n,attached:true,ally:true,suppress:X.ward.suppress});evHook('ally',{ally:id});return true}
  n.face=Math.sign(e.x-n.x)||n.face;const es=enemyStats(e),was=a2Casting(e);let d=a2FoeTakes(e,aiGuardDmg(e,dmgCalc(allyAtk(a.actor),X.multiplier??1,es.armor,0),n.x,'physical'),'physical',{ally:1});
  a2Rt().fx.push({k:'tracer',x0:n.x+n.face*12,y0:sy(n.z,40),x1:e.x,y1:sy(e.z,e.y),t:.14,T:.14});e.hp-=d;e.flash=.12;if(d)pop(e.x,e.z,e.y+26,String(d),'#9fd0ff');sparks(e.x,e.z,e.y,8);
  if(X.interrupts&&was)a2Interrupt(e,'ally');
  if(e.hp<=0&&!e.dead){S.noDevour=1;try{killEnemy(e)}finally{S.noDevour=0}}else if(!e.dead)aiHurt(e,d);evHook('ally',{ally:id});return true}
function a2Interrupt(e,by){if(!e.ph)return false;e.ph=null;e.atkId=null;aiGoto(e,e.ai.stagger.state);e.t=.6;pop(e.x,e.z,e.y+52,'Interrupted','#e8f0ff');aiFire(e,'interrupted',{by});return true}

// ---------- stealth and non-lethal restraint ----------
// room stealth: {watchers:[{ref:"npc:<id>"|"enemy:<id>", range, suspicion_s, recovery_s, turn_s, patrol:[x0,x1,speed]}], hide:[{x,y,w,h}], on_spotted:[effects], reset:true}
const a2Watcher=w=>{const[k,id]=w.ref.split(':');const o=k==='npc'?npcsHere().find(n=>n.id===id):(room.enemies||[]).find(e=>e.id===id);return o&&!o.dead&&!o.yielded&&!o.restrained?o:null};
const a2Hidden=()=>!p.dash&&!p.atk&&!p.cast&&(((a2Raw().stealth||{}).hide)||[]).some(h=>a2In(a2Rect(h),p.x,p.z));
function a2Sees(o,w){const C=ACT2R.stealth,dx=p.x-o.x,dz=p.z-o.z,d=Math.hypot(dx,dz);if(S.freeze)return false;if(d<jx(C.close_px)&&dx*o.face>=0)return true;if(a2Hidden())return false;
  return dx*o.face>0&&Math.abs(dz)<Math.abs(dx)*(w.slope??C.arc_slope)&&d<jx(w.range??C.range)&&!solids().some(b=>b.h>=40&&sightCrossesBlock(o.x,o.z,dx,dz,b))}
function a2TickStealth(dt){const D=a2Raw().stealth;if(!D)return;const A=room.a2,C=ACT2R.stealth;
  for(const w of D.watchers||[]){const o=a2Watcher(w),st=A.watch[w.ref]||(A.watch[w.ref]={v:0,t:0,cool:0});if(!o){st.v=0;continue}st.t+=dt;if(st.cool>0)st.cool-=dt;
    if(w.turn_s&&st.t>=w.turn_s&&!(st.v>0)){st.t=0;o.face=-o.face}
    if(w.patrol&&!(st.v>.3)){const[a,b,sp]=w.patrol;o.walking=1;o.x+=o.face*jx(sp||40)*dt;if(o.x>=jx(b)){o.x=jx(b);o.face=-1}else if(o.x<=jx(a)){o.x=jx(a);o.face=1}}else if(w.patrol)o.walking=0;
    st.sees=a2Sees(o,w);st.v=Math.max(0,Math.min(1,st.v+(st.sees?dt/(w.suspicion_s??C.suspicion_s):-dt/(w.recovery_s??C.recovery_s))));
    if(st.v>=1&&!(st.cool>0)){st.cool=C.alert_hold_s;S.restrain=null;evHook('stealth',{event:'spotted',watcher:w.ref});if(o.ai){o.dispForce='hostile';aiDispUpdate(o);aiAggro(o)}
      runEffects(D.on_spotted);if(D.reset){for(const k in A.watch)A.watch[k].v=0;p.x=p.spawn.x;p.z=p.spawn.z;p.vx=p.vz=0;snapCam();toast={t:2.2,s:'Spotted. Back to the way in.'};return}}}}
// restraint: from behind, unseen, hold U; let go between hold_s and limit_s. It can never kill.
function a2RestrainTarget(){const C=ACT2R.restrain;if(!C.owners.includes(HERO)||S.dis.has('restrain')||p.y>8)return null;const ok=o=>o&&!o.dead&&!o.yielded&&!o.restrained&&Math.abs(o.x-p.x)<jx(C.reach_px)&&Math.abs(o.z-p.z)<22&&(p.x-o.x)*o.face<0;
  const n=npcsHere().find(n=>n.restrain&&ok(n)&&!S.flags[utilityKey('restrained',n.id)]),e=(room.enemies||[]).find(e=>e.spawnCfg&&e.spawnCfg.restrain&&ok(e)&&!e.aggro);return n||e||null}
function a2RestrainStart(){if(S.restrain||a2Combat())return false;const o=a2RestrainTarget();if(!o)return false;S.restrain={o,t:0};p.vx=p.vz=0;p.face=Math.sign(o.x-p.x)||p.face;return true}
function a2TickRestrain(dt){const R=S.restrain;if(!R)return;const C=ACT2R.restrain,cfg=R.o.restrain||(R.o.spawnCfg||{}).restrain||{};if(p.hurtT>0||p.dash){a2RestrainEnd(false);return}
  R.t+=dt;const need=cfg.hold_s??C.hold_s,lim=cfg.limit_s??C.limit_s;if(R.t>=lim){R.late=true;a2RestrainEnd(true,cfg)}else if(!keys.utility)a2RestrainEnd(R.t>=need,cfg)}
function a2RestrainEnd(ok,cfg){const R=S.restrain,o=R.o;S.restrain=null;cfg=cfg||{};
  if(!ok){toast={t:1.4,s:'He breaks free.'};for(const w of (a2Raw().stealth||{}).watchers||[])if(a2Watcher(w)===o)(room.a2.watch[w.ref]||(room.a2.watch[w.ref]={t:0,cool:0})).v=1;if(o.ai)aiAggro(o);evHook('restrain',{target:o.id,event:'escaped'});return}
  o.restrained=1;o.walking=0;if(o.ai){o.dead=true;o.deadT=0;o.nonlethal=1;o.intent=null;o.killCredited=1}else S.flags[utilityKey('restrained',o.id)]=1;
  runEffects(cfg.effects);if(R.late)runEffects(cfg.on_late);evHook('restrain',{target:o.id,event:R.late?'late':'released'})}

// ---------- mind sweep, supernatural tracking ----------
// room minds: [{id, pos|npc, kind:"human"|"warlock"|"mist"|"repel"|"animal", effects}] + living enemies; trails: [{id, points:[{x,y}], if, effects}] seen only while sensing
const a2SenseOk=()=>{const C=ACT2R.sense;return isWarlock(HERO)&&(CHARS[HERO].utilities||[]).includes(C.utility)&&artOpen(HERO)&&!powersBlocked()&&!((CHARS[HERO].utility_requires||{})[C.utility]&&!S.flags[CHARS[HERO].utility_requires[C.utility]])&&!(C.blocked_in_combat&&a2Combat())};
function a2Minds(){const out=[],D=a2Raw();for(const m of D.minds||[]){if(m.if&&!cond(m.if))continue;const n=m.npc&&npcsHere().find(q=>q.id===m.npc);if(m.npc&&!n)continue;out.push({...m,x:n?n.x:jx(m.pos.x),z:n?n.z:jz(m.pos.y)})}
  for(const e of room.enemies||[]){if(e.dead||(ENEMIES[e.k]||{}).family==='construct')continue;out.push({id:null,x:e.x,z:e.z,kind:(ENEMIES[e.k]||{}).eldritch?'mist':(ENEMIES[e.k]||{}).family==='beast'?'animal':'human'})}return out}
const a2Noise=()=>Math.min(1,((a2Raw().minds||{}).noise||0)+(room.act2&&room.act2.sense_noise||0)+(a2MistAt(p.x,p.z)?.5:0));
function a2TickSense(dt){if(!keys.sense||!a2SenseOk()||p.atk||p.cast||p.dash||p.hurtT>0||S.restrain){S.sense=null;return}
  const Q=S.sense||(S.sense={t:0});Q.t+=dt;const R=jx(ACT2R.sense.radius_px)*(1-a2Noise());Q.r=R*Math.min(1,Q.t/.5);
  for(const m of a2Minds()){if(!m.id||a2Dist(m.x,m.z,p.x,p.z)>Q.r||Q.t<ACT2R.sense.reveal_s)continue;const f=a2Flag('sensed',m.id),near=m.kind==='repel'&&a2Dist(m.x,m.z,p.x,p.z)<=jx(m.range??ACT2R.sense.repel_px);
    if(!S.flags[f]){S.flags[f]=1;runEffects(m.effects);evHook('sense',{mind:m.id})}
    if(near){S.sense=null;p.hurtT=.3;p.kbx=(Math.sign(p.x-m.x)||-1)*90;p.kbz=0;toast={t:2,s:'Something pushes back.'};return}}
  for(const T of a2Raw().trails||[]){if(T.if&&!cond(T.if))continue;const f=a2Flag('trail',T.id),i=S.flags[f]||0;if(i>=T.points.length||Q.t<ACT2R.sense.reveal_s)continue;const q=T.points[i];
    if(a2Dist(jx(q.x),jz(q.y),p.x,p.z)<=jx(ACT2R.tracking.near_px)){S.flags[f]=i+1;evHook('trail',{trail:T.id,point:i+1});if(i+1===T.points.length)runEffects(T.effects)}}}
// bearing toward another room: breadth-first over the exits, never the exact spot (a general direction, not a marker)
function a2Bearing(to,marker){if(to===rk){const R=ROOMS[rk],m=marker&&((R.markers||{})[marker]||(R.spawns||{})[marker]);return m?{x:m.x,z:m.z,rooms:0}:null}
  const seen=new Set([rk]);let q=(room.exits||[]).map(x=>[x.to_room,x]);for(let n=1;q.length;n++){const nx=[];for(const[r,first]of q){if(r===to)return{x:jx(first.area.x+first.area.w/2),z:jz(first.area.y+first.area.h/2),rooms:n};if(seen.has(r)||!ROOMS[r])continue;seen.add(r);for(const x of ROOMS[r].exits||[])nx.push([x.to_room,first])}q=nx}return null}
const a2Track=()=>{const L=LEVELS[LEVEL].tracks||[];for(const T of L){if(T.owner&&T.owner!==HERO)continue;if(T.if&&!cond(T.if))continue;const B=a2Bearing(T.room,T.marker);if(B)return{...T,...B,dir:Math.sign(B.x-p.x)||1,near:B.rooms===0&&a2Dist(B.x,B.z,p.x,p.z)<jx(ACT2R.tracking.near_px)}}return null};

// ---------- scrying, investigations, memory dives (utility popups: the world waits) ----------
const a2ScryProp=()=>HERO!=='sophetia'?null:(room.props||[]).filter(P=>P.scry&&!P.hid&&(!P.cond||cond(P.cond))&&Math.hypot(P.cx-p.x,P.zf-p.z)<80*K&&p.y<40)[0]||null;
function a2StartScry(P){const Y=P.scry,D=ACT2R.scry.devices[Y.device];if(!D){return false}if(D.requires&&!S.flags[D.requires]){toast={t:1.8,s:"She hasn't learned to read this one."};return true}
  const B=Y.target?a2Bearing(Y.target.room,Y.target.marker):null,conf=Math.max(0,Math.min(1,(Y.confidence??.6)-(Y.noise||0)));
  S.utilityModal={kind:'scry',P,t:0,dir:Y.direction||(B?(B.x>=P.cx?'right':'left'):'still'),conf};p.vx=p.vz=0;return true}
function a2FinishScry(){const m=S.utilityModal;S.utilityModal=null;const Y=m.P.scry,f=a2Flag('scried',m.P.id),first=!S.flags[f];S.flags[f]=1;if(first)runEffects(Y.effects);evHook('scry',{prop:m.P.id});
  const set=Y.set;if(set&&first){const need=set.of,done=Object.keys(S.flags).filter(k=>k.startsWith('a2:scryset:'+set.id+':')).length+1;S.flags['a2:scryset:'+set.id+':'+rk+'/'+m.P.id]=1;if(done>=need)runEffects(set.effects)}}
// clues: effect {clue:{investigation, id}}; the level's investigations {id:{title, clues:[ids], need, effects}}
const a2Inv=id=>(LEVELS[LEVEL].investigations||{})[id];
const a2Clues=id=>{const I=a2Inv(id);return I?I.clues.filter(c=>S.flags['clue:'+id+':'+c]):[]};
function a2Clue(v){const I=a2Inv(v.investigation);if(!I||!I.clues.includes(v.id)||S.flags['clue:'+v.investigation+':'+v.id])return false;S.flags['clue:'+v.investigation+':'+v.id]=1;const n=a2Clues(v.investigation).length,need=I.need??I.clues.length;
  toast={t:2.4,s:(I.title||'Investigation')+': '+Math.min(n,need)+' of '+need};evHook('clue',{investigation:v.investigation,clue:v.id});if(n===need){S.flags['clue:'+v.investigation+':solved']=1;runEffects(I.effects)}return true}
// memory dives: {memory:id}. Skippable; the outcome is the same either way and is committed once.
function a2Memory(id){const M=MEMORIES[id];if(!M||S.utilityModal)return false;S.utilityModal={kind:'memory',id,i:0,t:0,pos:0};dlg=[];p.vx=p.vz=0;return true}
function a2MemoryDone(){const m=S.utilityModal;S.utilityModal=null;const k='memory:'+m.id;if(!S.flags[k]){S.flags[k]=1;runEffects(MEMORIES[m.id].effects)}evHook('memory',{memory:m.id})}
function a2UpdateModal(dt){const m=S.utilityModal;m.t+=dt;const go=pressed.use||pressed.utility||pressed.jump||pressed.attack;
  if(m.kind==='scry'){if(go&&m.t>=ACT2R.scry.settle_s)a2FinishScry();else if(pressed.inv)S.utilityModal=null;return}
  const F=MEMORIES[m.id].fragments,f=F[m.i];m.pos=(m.t*.55)%1;if(pressed.inv){a2MemoryDone();return}
  if(go&&m.t>.25){if(f.focus&&Math.abs(m.pos-.5)>.2){m.miss=(m.miss||0)+1;m.t=0;if(m.miss<2)return}m.miss=0;m.t=0;if(++m.i>=F.length)a2MemoryDone()}}
// Devour's stolen memories: a spawn may carry devour_memory; shown once, after the fight, only for a kill Devour consumed
function a2Devoured(e){const M=(e.spawnCfg||{}).devour_memory;evHook('devour',{enemy:e.k,spawn:e.id||null});if(M&&MEMORIES[M]&&!S.flags['memory:'+M]&&!(S.memQ||[]).includes(M))(S.memQ||(S.memQ=[])).push(M)}
// scripted Devour (A1 opening): takes one named, already spawned enemy; works at any health or build, grants nothing else
function a2ScriptedDevour(id){const e=(room.enemies||[]).find(q=>q.id===id&&!q.dead);if(!e||HERO!=='alex')return false;const a=effAbility('devour');e.killCredited=1;e.dead=true;e.deadT=0;e.intent=null;aiOnDeath(e);
  sparks(e.x,e.z,e.y,26,'#7a1020');p.hp=Math.min(STAT.maxHp,p.hp+STAT.maxHp*a.on_kill.heal_fraction_of_max);sanityChange(HERO,a.on_kill.sanity_self,'self');a2Devoured(e);return true}

// ---------- Precognition: evasion tracking, deflecting, previews ----------
// "Reveals attacks; it is not automatic evasion": nothing here moves the hero. Evades and deflects only report events (drills).
function a2Evaded(e,how){const pc=!!precogToggle();evHook('evade',{how,foreseen:pc});if(e)e._a2ev=t;for(const D of (S.drill?[S.drill]:[]))if(D.step.kind==='evade'&&(!D.step.foreseen||pc))a2DrillCount(D)}
function a2TickEvades(){const A=a2Rt();for(const e of room.enemies||[]){if(!e.ai)continue;const was=e._a2ph;e._a2ph=e.ph;if(was==='active'&&e.ph!=='active'&&!e.dead){const a=e.ai.attacks[e._a2atk];
      if(e._a2hit!==1&&a&&a.active&&(a.active.hit||(a.active.events||[]).some(h=>h.multiplier!=null))&&(e._a2ev??-9)<t-.5&&e._a2near)a2Evaded(e,'step')}
    if(e.ph==='active'){if(was!=='active'){e._a2hit=0;e._a2atk=e.atkId;e._a2near=0}if(aiDist(e)<150)e._a2near=1}}
  for(const s of room.aiShots||[]){const d=Math.hypot(s.x-p.x,s.z-p.z);s._m=Math.min(s._m??1e9,d);if(!s._e&&s._m<jx(ACT2R.precognition.evade_window_px)&&d>s._m+26){s._e=1;a2Evaded(s.owner,'shot')}}}
// a projectile marked deflect can be struck out of the air by a basic attack while Precognition is on (the pebble drill)
function a2Deflect(){const C=ACT2R.deflect;for(const s of room.aiShots||[]){if(!s.deflect||s.life<=0)continue;const f=(s.x-p.x)*p.face;if(f<-6||f>C.reach_px||Math.abs(s.z-p.z)>C.depth_px||(s.deflect==='foreseen'&&!precogToggle()))continue;
    s.life=0;sparks(s.x,s.z,s.y,12,'#e8e8f0');pop(p.x,p.z,p.y+84,'Deflect','#d9c8ff');evHook('deflect',{});if(s.owner&&!s.owner.dead)aiFire(s.owner,'shot_deflected');if(S.drill&&S.drill.step.kind==='deflect')a2DrillCount(S.drill);return true}return false}
function a2TickPrecog(){const pc=precogToggle();S.a2Pred=[];if(!pc||!room.a2)return;const lead=pc.predict.lead_s*ACT2R.precognition.environment_lead_scale,R=pc.predict.radius_tiles*TILE();
  for(const h of room.a2.hazards){const e=a2HazEta(h);if(e!=null&&e<=lead&&a2Dist(h.x+h.w/2,h.z+h.d/2,p.x,p.z)<=R+h.w/2)S.a2Pred.push({h,eta:e})}
  for(const w of (a2Raw().stealth||{}).watchers||[]){const o=a2Watcher(w),st=room.a2.watch[w.ref];if(o&&w.turn_s&&st&&w.turn_s-st.t<=lead&&Math.hypot(o.x-p.x,o.z-p.z)<=R)S.a2Pred.push({turn:o,eta:w.turn_s-st.t})}}

// ---------- training drills ----------
// room drills: [{id, title, blindfold, steps:[{kind:"evade"|"deflect"|"hit"|"parry"|"survive", n, seconds, foreseen, objective}], on_start, on_step, on_done}]
function a2Drill(v){if(v==='stop'||v===null){S.drill=null;S.blind=false;return true}const D=(a2Raw().drills||[]).find(d=>d.id===v);if(!D)return false;S.drill={D,i:0,step:D.steps[0],n:0,t:0};S.blind=!!D.blindfold;runEffects(D.on_start);return true}
function a2DrillCount(Q){Q.n++;if(Q.n>=(Q.step.n||1))a2DrillNext(Q)}
function a2DrillNext(Q){const D=Q.D;evHook('drill',{drill:D.id,step:Q.i});if(++Q.i>=D.steps.length){S.drill=null;S.blind=false;S.flags[a2Flag('drilled',D.id)]=1;runEffects(D.on_done);return}Q.step=D.steps[Q.i];Q.n=0;Q.t=0;runEffects(D.on_step)}
function a2TickDrill(dt){const Q=S.drill;if(!Q)return;Q.t+=dt;if(Q.step.kind==='survive'&&Q.t>=Q.step.seconds)a2DrillNext(Q)}

// ---------- encounter objectives (encounter "resolution"; design/rules/act2-systems.md "Objectives") ----------
// {type: defeat|survive|protect|escort|escape|investigate|spar, seconds, foe, hp_below, npcs, marker, area, investigation, trainer, or_defeat, text, ends:"leave"|"yield"|"stay", on_resolve, on_fail}
const A2_RES=['defeat','survive','protect','escort','escape','investigate','spar'];
const a2Foe=(en,R)=>en.mobs.find(e=>R.foe?e.id===R.foe:e.boss)||en.mobs[0];
function a2EncTick(en){const R=en.resolution;if(!R||!R.type)return false;const dt=FDT,foe=(R.hp_below!=null||R.type==='spar')&&a2Foe(en,R),low=foe&&(foe.dead||foe.hp<=foe.max*(R.hp_below??.3));en.rt=(en.rt||0)+dt;
  const clear=en.mobs.every(e=>e.dead)&&!encPending(en),npcs=()=>npcsHere().filter(n=>(R.npcs||[]).includes(n.id));
  if(R.npcs){en.threat=Math.max(0,(en.threat||0)-(R.threat_recover_per_s??ACT2R.threat.recover_per_s)*dt);if(en.overrun){en.overrun=0;a2EncFail(en,R.fail_text||'Too close. Again.');return true}}
  if(R.fail_after&&en.rt>=R.fail_after){a2EncFail(en,R.fail_text||'Too slow. Again.');return true}
  let done=null;
  if(R.type==='survive'){if(en.rt>=R.seconds)done='time';else if(low)done='hp';else if(clear&&R.or_defeat!==false)done='defeat'}
  else if(R.type==='spar'){if(low)done='touch'}
  else if(R.type==='protect'){if(R.seconds&&en.rt>=R.seconds)done='time';else if(clear)done='defeat'}
  else if(R.type==='escort'){const m=(room.markers||{})[R.marker];if(m&&npcs().filter(n=>Math.hypot(n.x-m.x,n.z-m.z)<=jx(R.radius??46)).length>=(R.need??R.npcs.length))done='arrived'}
  else if(R.type==='escape'){if(inArea(R.area))done='escaped'}
  else if(R.type==='investigate'){if(S.flags['clue:'+R.investigation+':solved'])done='solved'}
  else return false;
  if(done)a2EncResolve(en,done);return true}
function a2EncResolve(en,how){if(S.enc!==en)return;const R=en.resolution,ends=R.ends||'leave';
  for(const e of en.mobs){if(e.dead)continue;e.ph=null;e.atkId=null;e.intent=null;if(ends==='stay'){e.dispForce='neutral';e.disp='neutral';e.aggro=false;e.hp=Math.max(1,e.hp);const s=e.ai&&(e.ai.states.stand_easy?'stand_easy':e.ai.start);if(s)aiGoto(e,s)}else if(ends==='yield'&&ENEMIES[e.k].defeat)yieldEnemy(e);else AI_ACTS.leave(e)}
  room.aiShots=[];room.aiZones=[];S.enc=null;en.active=false;en.how=how;EncounterFX.clear(en,en.room,encHost());encFire(en,'clear');runEffects(en.on_clear);runEffects(R.on_resolve);evHook('encounter_clear',{room:en.room,encounter:en.id})}
// failure is a retry, never a death on screen: the fight re-arms like a knockout
function a2EncFail(en,text){const R=en.resolution||{};artClearRoom();artHeroClear();p.hp=STAT.maxHp;fade=1;a2EncAbort(en);runEffects(R.on_fail);if(S.statusBy)S.statusBy[HERO]={};respawn(text);evHook('encounter_fail',{room:en.room,encounter:en.id})}
function a2EncAbort(en){const R_=ROOMS[en.room];R_.enemies=R_.enemies.filter(e=>!en.mobs.includes(e));R_.aiShots=[];R_.aiZones=[];if(R_.a2)R_.a2.fields=R_.a2.fields.filter(f=>!f.owner);en.active=false;en.threat=0;if(en.trig){en.trig.fired=false;en.trig.inside=false}S.enc=null;if((en.resolution||{}).trainer){S.drill=null;S.blind=false}if(en.reset_effects)runEffects(en.reset_effects)}
const a2Sparring=e=>{const en=S.enc,R=en&&en.resolution;return R&&R.type==='spar'&&a2Foe(en,R)===e?en:null};
// resolution.trainer: the spawn who runs a lesson. A blow that would finish them is a touch and the lesson goes on, so a drill can always be completed.
const a2Trainer=e=>{const en=S.enc,R=en&&en.resolution;return !!(R&&R.trainer&&e.id===R.trainer&&en.mobs.includes(e))};
let A2EH=null;const encHost=()=>A2EH||(A2EH={get flags(){return S.flags},get level(){return levelIdOf(LEVEL)},set:f=>{S.flags[f]=1;evHook('flag',{flag:f})},clear:f=>{delete S.flags[f]},
  runEffects:l=>runEffects(l),active:(r,id)=>!!(S.enc&&S.enc.room===r&&S.enc.id===id),get debug(){return S.debug&&S.debug.encounters}});

// ---------- routes: three campaigns that keep their own place (engine/shared/routefx.js) ----------
function a2Route(v){
  if(v.begin){S.routes=RouteFX.make(v.begin,{order:v.order,hubs:v.hubs});S.routes.active=HERO;S.routes.entries=JSON.parse(JSON.stringify(v.entries||{}));
    for(const l in S.routes.entries){const E=S.routes.entries[l],r=E.pockets&&S.rosters&&S.rosters[E.pockets];if(r)Object.assign(E,{inv:r.inv||[],marks:r.marks||0,earned:r.earned||0})}return true}   // "pockets": the group whose belongings that lead brings from before the routes opened
  const R=S.routes;if(!R)return false;
  if(v.finish_hub){const who=v.finish_hub===true?HERO:v.finish_hub,r=RouteFX.finishHub(R,who);if(r.done&&who===HERO)R.leads[who].pockets=JSON.parse(JSON.stringify({inv:S.inv,marks:S.marks,earned:S.earned||0,roster:S.roster}));evHook('route',{event:'hub'});return r.ok}
  if(v.switch){if(!RouteFX.canPlay(R,v.switch)||v.switch===HERO||S.run||S.cine||a2Combat())return false;S.routeTo=v.switch;return true}return false}
// runs between frames: a switch replaces the whole level state, so it never happens inside an effect list
function a2RouteSwitch(){const to=S.routeTo;S.routeTo=null;const R=S.routes;S.cp={room:rk,x:p.x,z:p.z};const now=serialize();if(!R.leads[HERO].done)RouteFX.store(R,HERO,now);R.active=to;now.routes=JSON.parse(JSON.stringify(R));
  const sv=RouteFX.resume(R,to,now,(R.entries||{})[to]);if(!sv)return false;const ok=loadGame(sv);if(ok){fade=1;saveGame();evHook('route',{event:'switch',lead:to})}return ok}
// one-time catch-up to the bottom of a level band (GDD §7, G6): never above it, choices stay with the player
function a2CatchUp(v){const k='catchup:'+HERO+':'+v.id;if(S.flags[k])return false;S.flags[k]=1;const ch=CH(),to=Math.min(v.level,CAMPAIGN.level_cap);if(ch.level>=to)return false;ch.pending+=to-ch.level;ch.level=to;ch.xp=0;refreshStat();return true}

// ---------- effects, conditions, saves ----------
const A2_FX={
  status:v=>{const tg=v.target&&v.target!=='hero'?(room.enemies||[]).find(e=>e.id===v.target):'hero';if(!tg)return;if(v.cure){StatusFX.cure(STATUSES,tg==='hero'?a2StatusMap(HERO):(tg.status||{}),Array.isArray(v.cure)?{ids:v.cure}:v.cure)}else a2Apply(tg,v)},
  ward:v=>{if(v.remove){a2Rt().fields=a2Rt().fields.filter(f=>f.id!==v.remove);return}a2AddField({...v,x:jx(v.pos.x),z:jz(v.pos.y)})},
  allegiance:v=>{const L=FactionFX.set(FACTIONS,S.allegiance,v);if(L)S.allegiance=L;else cineDiag('allegiance_unknown',v)},
  mist_command:v=>a2MistCommand(v), ally_action:v=>a2AllyAct(v,true), clue:v=>a2Clue(v), memory:v=>{(S.memQ||(S.memQ=[])).push(v)},
  devour:v=>a2ScriptedDevour(v), drill:v=>a2Drill(v), blindfold:v=>{S.blind=!!v}, route:v=>a2Route(v), catch_up:v=>a2CatchUp(v),
  follower:v=>folEffect(v), encounter:v=>EncounterFX.effect(v,ROOMS,encHost())};
const A2_CD={
  follower:v=>FollowFX.cond(v,S.followers||[],folLeader()), encounter:v=>EncounterFX.cond(v,ROOMS,encHost()), route:v=>RouteFX.cond(S.routes,v),
  status:v=>!!((S.statusBy||{})[HERO]||{})[v], suppressed:v=>heroSuppressed()===!!v, in_mist:v=>!!a2MistAt(p.x,p.z)===!!v,
  relation:v=>FactionFX.relation(FACTIONS,v.from,v.toward||a2HeroSide(),S.allegiance)===v.is, clues_gte:v=>a2Clues(v.investigation).length>=v.n, hero:v=>[].concat(v).includes(HERO)};
// statuses keep their remaining time through saves and level changes (author, 2026-12-28); a knockout still clears them
const a2HeldStatuses=m=>{const o={};for(const id in m||{}){if(!CHARS[id])continue;for(const k in m[id]){const s=m[id][k];if(STATUSES.statuses[k]&&s&&s.t>0)(o[id]=o[id]||{})[k]={t:s.t,T:s.T||s.t,acc:s.acc||0,mag:s.mag??1}}}return o};
const a2Saved=()=>({...(Object.keys(a2HeldStatuses(S.statusBy)).length?{statuses:a2HeldStatuses(S.statusBy)}:{}),...(S.followers&&S.followers.length?{followers:FollowFX.save(S.followers)}:{}),...(S.allegiance&&S.allegiance.length?{allegiance:S.allegiance}:{}),...(S.routes?{routes:S.routes}:{})});
// followers: a loaded save puts them where they stood; a hand-over brings only those allowed to travel; others are reported
function a2Restore(carry,at,start){S.followers=[];S.statusBy=a2HeldStatuses(carry&&carry.statuses);S.allegiance=JSON.parse(JSON.stringify((carry&&carry.allegiance)||[]));S.routes=carry&&carry.routes?JSON.parse(JSON.stringify(carry.routes)):null;
  for(const f0 of (carry&&carry.followers)||[]){const f={...f0,stuck:0};if(carry.restore){if(ROOMS[f.room])S.followers.push(f);else cineDiag('follower_lost_room',{npc:f.id,room:f.room})}
    else if(f.state==='follow'&&f.transitions===true){f.room=start;f.x=at.x-f.dist;f.z=at.z;S.followers.push(f)}
    else if(f.state!=='dismissed')cineDiag('follower_left_behind',{npc:f.id,level:carry.from})}}

// ---------- per frame ----------
function updAct2(dt){if(!room.a2)a2Enter();const A=room.a2;
  for(const f of A.fx)f.t-=dt;A.fx=A.fx.filter(f=>f.t>0);for(const k in S.allyCd||{})if(S.allyCd[k]>0)S.allyCd[k]-=dt;
  a2TickRestrain(dt);a2TickSense(dt);
  if(!S.freeze){a2TickFields(dt);if(room.a2!==A)return;a2TickHazards(dt);if(room.a2!==A)return;a2TickStealth(dt);a2TickEvades();a2TickDrill(dt)}
  a2TickPlates();a2TickStatus(dt);a2TickPrecog();updFollowerRecords(dt);
  if(S.memQ&&S.memQ.length&&!a2Combat()&&!S.run&&!S.cine&&!dlg.length&&!S.utilityModal)a2Memory(S.memQ.shift())}

// ---------- enemy AI components (merged into the AI tables; reference design/rules/enemy-ai.md "Act II components") ----------
const AI_MOVES_A2={
  // circles at range around the target at flying height; "sweep" crosses overhead
  orbit:(e,m,dt)=>{const a=(e.orb=(e.orb??(e.seed||0))+dt*(m.rate??.7)),r=m.range??170;aiStepTo(e,p.x+Math.cos(a)*r,Math.max(zr()[0],Math.min(zr()[1],p.z+Math.sin(a)*(m.depth??36))),aiSpd(e,m,120),dt)},
  // stays between the ally it protects (spawn id in "ally", else the nearest) and the target
  shield_line:(e,m,dt)=>{const L=aiAllies(e),o=L.find(q=>q.id===m.ally)||L.sort((a,b)=>Math.hypot(a.x-e.x,a.z-e.z)-Math.hypot(b.x-e.x,b.z-e.z))[0];if(!o){AI_MOVES.approach(e,m,dt);return}const k=m.at??.4;aiStepTo(e,o.x+(p.x-o.x)*k,o.z+(p.z-o.z)*k,aiSpd(e,m,90),dt)},
  // returns to the middle of its own ward
  to_ward:(e,m,dt)=>{const f=a2Rt().fields.find(q=>q.owner===e&&!q.attached);if(f)aiStepTo(e,f.x,f.z,aiSpd(e,m,90),dt);else AI_MOVES.approach(e,m,dt)}};
const AI_CONDS_A2={
  in_ward:(e,v)=>!!a2WardAt(e.x,e.z)===!!v, player_in_ward:(e,v)=>!!a2WardAt(p.x,p.z)===!!v, has_ward:(e,v)=>a2Rt().fields.some(f=>f.owner===e)===!!v,
  airborne:(e,v)=>!!e.fly===!!v, target_is:(e,v)=>(S.proxyT?S.proxyT.type:'hero')===v, ally_hp_below:(e,v)=>aiAllies(e).some(o=>o.hp<o.max*v),
  has_status:(e,v)=>!!(e.status||{})[v], player_status:(e,v)=>!!((S.statusBy||{})[HERO]||{})[v], has_barrier:(e,v)=>!!(e.absorb&&e.absorb.hp>0)===!!v,
  relation_to_hero:(e,v)=>a2ToHero(e)===v, foreseen:(e,v)=>!!precogToggle()===!!v};
const a2Support=(e,v)=>{const L=aiAllies(e).filter(o=>Math.hypot(o.x-e.x,o.z-e.z)<=(v.range??400)&&!o.illusion&&(!v.ally||o.id===v.ally));L.sort((a,b)=>a.hp/a.max-b.hp/b.max);return v.all?L:L.slice(0,v.count||1)};
const AI_ACTS_A2={
  status:(e,v)=>a2Apply('hero',v), self_status:(e,v)=>a2Apply(e,v), expose:(e,v)=>{e.expose=v||1},
  ward:(e,v)=>{if(v===false){a2Rt().fields=a2Rt().fields.filter(f=>f.owner!==e);return}const a=aiAnchor(e,v.at||'self')||e;a2AddField({kind:'chain',...v,x:a.x,z:a.z,owner:e,attached:!!v.attached})},
  barrier:(e,v)=>{e.absorb={hp:e.max*(v.hp_fraction??.15),max:e.max*(v.hp_fraction??.15),t:v.duration_s??6}},
  shield_ally:(e,v)=>{for(const o of a2Support(e,v))o.absorb={hp:o.max*(v.hp_fraction??.15),max:o.max*(v.hp_fraction??.15),t:v.duration_s??6}},
  heal_ally:(e,v)=>{for(const o of a2Support(e,v))o.hp=Math.min(o.max,o.hp+o.max*(v.fraction??.1))},
  rally:(e,v)=>{for(const o of a2Support(e,{...v,all:1})){o.rally={t:v.duration_s??6,speed:v.speed_mult??1.15,rate:v.rate_mult??1.3};aiFire(o,'rallied')}},
  order:(e,v)=>{for(const o of a2Support(e,{...v,all:1}))aiFire(o,'order',{order:v.order})},
  fly:(e,v)=>{e.fly=v!==false;e.ty=e.fly?(v.hover_y??e.ai.hover_y??70):(e.ai.center_y??36);aiFire(e,e.fly?'took_off':'landed')},
  illusions:(e,v)=>{if(e.illusion)return;for(let i=0;i<(v.count??2);i++){const m={id:null,k:e.k,x:e.x+(i%2?1:-1)*(v.spread??90)*(1+(i>>1)),z:e.z+(i%2?18:-18),x0:30,x1:room.w-30};initEnemy(m,{...(e.spawnCfg||{}),boss:null,start_state:null});m.illusion=1;m.illusionOf=e;m.hp=m.max=1;m.boss=null;m.illT=v.duration_s??5;aiClamp(m);room.enemies.push(m);aiAggro(m)}},
  end_illusions:(e,v)=>{if(e.illusion)return;for(const o of room.enemies)if(o.illusionOf===e&&!o.dead){o.dead=true;o.deadT=9;o.gone=1}}};
Object.assign(AI_MOVES,AI_MOVES_A2);Object.assign(AI_CONDS,AI_CONDS_A2);Object.assign(AI_ACTS,AI_ACTS_A2);
// per enemy, before its AI runs: timed support effects. Returns false while it can't act.
function a2FoePre(e,dt){if(e.absorb&&(e.absorb.t-=dt)<=0)e.absorb=null;if(e.rally&&(e.rally.t-=dt)<=0)e.rally=null;if(e.illusion&&!e.dead&&(e.illT-=dt)<=0){e.dead=true;e.deadT=9;e.gone=1}return !foeMods(e).no_act}

// ---------- drawing ----------
const a2Sketch=(x0,y0,x1,y1,seed)=>{const n=5;ctx.beginPath();for(let i=0;i<=n;i++){const u=i/n,j=i&&i<n?Math.sin(seed*7.3+i*2.7+Math.floor(t*8)*1.9)*1.6:0;ctx[i?'lineTo':'moveTo'](x0+(x1-x0)*u,y0+(y1-y0)*u+j)}ctx.stroke()};
function a2Ellipse(x,z,r){ctx.beginPath();ctx.ellipse(x,sy(z,0),r,r*ART.depth_scale,0,0,7)}
function drawAct2Floor(){const A=room.a2;if(!A)return;ctx.save();
  for(const f of A.fields){if(!a2FieldOn(f))continue;if(f.kind==='chain'){const q=a2FieldPos(f),a=Math.min(1,f.t===Infinity?1:f.t/.4);ctx.globalAlpha=.16*a;ctx.fillStyle='#f0e2a8';a2Ellipse(q.x,q.z,f.r);ctx.fill();ctx.globalAlpha=.85*a;ctx.strokeStyle='#e8d9a0';ctx.lineWidth=2;
      const n=Math.max(12,Math.round(f.r/7));for(let i=0;i<n;i++){const u=(i/n)*Math.PI*2+t*.12;ctx.beginPath();ctx.ellipse(q.x+Math.cos(u)*f.r,sy(q.z+Math.sin(u)*f.r*ART.depth_scale,0),6,i%2?2.2:3.6,Math.atan2(Math.cos(u)*ART.depth_scale,-Math.sin(u)),0,7);ctx.stroke()}}
    else if(f.kind==='mist'){for(let i=0;i<Math.ceil(f.w/46);i++)for(let j=0;j<3;j++){const u=i*46+23+Math.sin(t*.6+i+j*2)*14,x=f.x+Math.min(f.w,u),z=f.z+f.d*(j+.5)/3;if(a2WardAt(x,z))continue;ctx.globalAlpha=.26;ctx.fillStyle=['#a4a0c4','#b89cb4','#9cb8bc'][(i+j)%3];for(let q=0;q<2;q++){ctx.beginPath();ctx.ellipse(x+q*12,sy(z,10+q*24+Math.sin(t+i+q)*6),46-q*14,18-q*3,Math.sin(t*.4+i)*.12,0,7);ctx.fill()}}}}
  for(const h of A.hazards){const off=a2HazOff(h),warn=a2HazWarn(h),y0=sy(h.z,0),y1=sy(h.z+h.d,0),C={fire:'#ff8a3c',steam:'#d8dce0',electric:'#8fd0ff',toxic:'#6fc25a',collapse:'#b8a080',falling:'#b8a080',magic:'#b07ad0'}[h.kind]||'#d0a060';
    if(h.concealed&&!off&&!warn&&!(h.live>0)&&!(h.magical&&HERO==='sophetia'))continue;   // Arcane reading: Sophetia sees magical traps
    ctx.globalAlpha=off?.12:h.live>0?.6:warn?.35+.2*Math.sin(t*18):.16;ctx.fillStyle=C;ctx.fillRect(h.x,y0,h.w,y1-y0);ctx.globalAlpha=off?.25:.8;ctx.strokeStyle=C;ctx.lineWidth=1.5;ctx.setLineDash(off?[2,6]:[]);ctx.strokeRect(h.x,y0,h.w,y1-y0);ctx.setLineDash([]);
    if(h.live>0){ctx.globalAlpha=.7;for(let i=0;i<Math.ceil(h.w/16);i++){const x=h.x+8+i*16,hh=18+18*Math.abs(Math.sin(t*9+i*1.7));if(h.kind==='electric'){ctx.beginPath();ctx.moveTo(x,y1);ctx.lineTo(x+5,y1-hh*.5);ctx.lineTo(x-3,y1-hh*.6);ctx.lineTo(x+3,y1-hh);ctx.stroke()}else{ctx.beginPath();ctx.ellipse(x,(y0+y1)/2-hh/2,6,hh/2,0,0,7);ctx.fill()}}}}
  for(const q of a2Raw().plates||[]){const r=a2Rect(q.area),on=A.plates[q.id];ctx.globalAlpha=.8;ctx.fillStyle=on?'#c8b070':'#6a6258';ctx.fillRect(r.x,sy(r.z,0),r.w,r.d);ctx.strokeStyle='#2a241e';ctx.strokeRect(r.x,sy(r.z,0),r.w,r.d)}
  for(const P of room.props||[]){if(!P.a2box||P.hid||(P.cond&&!cond(P.cond)))continue;const x=P.cx,y=sy(P.zf,P.elev||0),w=P.breakable||P.telekinesis?30:26,h=P.telekinesis&&P.telekinesis.activate?34:26;   // explicit placeholder: a labelled box until approved art is placed
    ctx.globalAlpha=.95;ctx.fillStyle=P.breakable&&P.breakable.explode?'#7a4030':'#7a6a50';ctx.fillRect(x-w/2,y-h,w,h);ctx.strokeStyle='#e0d0a8';ctx.lineWidth=1;ctx.setLineDash([4,3]);ctx.strokeRect(x-w/2+.5,y-h+.5,w-1,h-1);ctx.setLineDash([]);ctx.font='600 10px Barlow, sans-serif';ctx.textAlign='center';ctx.fillStyle='rgba(12,9,18,.7)';const tw=ctx.measureText(P.label||P.id).width+6;ctx.fillRect(x-tw/2,y-h-14,tw,12);ctx.fillStyle='#efe6dc';ctx.fillText(P.label||P.id,x,y-h-5)}
  for(const h of (a2Raw().stealth||{}).hide||[]){const r=a2Rect(h);ctx.globalAlpha=.32;ctx.fillStyle='#06040c';ctx.fillRect(r.x,sy(r.z,0),r.w,r.d)}
  for(const T of a2Raw().trails||[]){if(!S.sense||(T.if&&!cond(T.if)))continue;const i0=S.flags[a2Flag('trail',T.id)]||0;T.points.forEach((q,i)=>{if(i>i0)return;ctx.globalAlpha=i<i0?.35:.6+.3*Math.sin(t*6);ctx.fillStyle='#c0304a';ctx.beginPath();ctx.ellipse(jx(q.x),sy(jz(q.y),2),9,4,0,0,7);ctx.fill()})}
  ctx.restore()}
function drawAct2Front(){const A=room.a2;if(!A)return;ctx.save();
  for(const f of A.fx)if(f.k==='tracer'){ctx.globalAlpha=f.t/f.T;ctx.strokeStyle='#ffe9b0';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(f.x0,f.y0);ctx.lineTo(f.x1,f.y1);ctx.stroke()}
  for(const e of room.enemies||[]){if(e.dead)continue;const Y=sy(e.z,e.y);if(e.absorb){ctx.globalAlpha=.35+.4*e.absorb.hp/e.absorb.max;ctx.strokeStyle='#a9c4ff';ctx.lineWidth=2.5;ctx.beginPath();ctx.ellipse(e.x,Y,30,44,0,0,7);ctx.stroke()}
    if(e.rally){ctx.globalAlpha=.8;ctx.fillStyle='#ffd060';ctx.fillRect(e.x-6,Y-52,12,3);ctx.fillRect(e.x-1.5,Y-57,3,12)}
    if(e.illusion){ctx.globalAlpha=.55+.25*Math.sin(t*20+e.x);ctx.strokeStyle='#8a7ab0';ctx.setLineDash([3,5]);ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(e.x,sy(e.z,0),20,7,0,0,7);ctx.stroke();ctx.setLineDash([])}   // the consistent cue: a false image has a broken outline and no shadow of its own
    const ids=Object.keys(e.status||{});ids.forEach((id,i)=>a2Icon(id,e.x-(ids.length-1)*7+i*14,Y-62))}
  drawPrecogPreview();
  for(const w of (a2Raw().stealth||{}).watchers||[]){const o=a2Watcher(w),st=A.watch[w.ref];if(!o||!st)continue;const x=o.x,y=sy(o.z,86);if(st.v>0||a2Dist(o.x,o.z,p.x,p.z)<jx(260)){const r=jx(w.range??ACT2R.stealth.range);ctx.globalAlpha=st.sees?.2:.1;ctx.fillStyle=st.sees?'#ff7040':'#ffe9b0';ctx.beginPath();ctx.moveTo(o.x,sy(o.z,30));ctx.lineTo(o.x+o.face*r,sy(o.z,0)-34);ctx.lineTo(o.x+o.face*r,sy(o.z,0)+34);ctx.fill()}
    if(st.v>0){ctx.globalAlpha=1;ctx.fillStyle='#120a16';ctx.fillRect(x-16,y,32,5);ctx.fillStyle=st.v>.66?'#ff5030':'#ffc050';ctx.fillRect(x-15,y+1,30*st.v,3)}}
  ctx.restore()}
// Precognition previews in Evan's pencil line: base = that something is coming and when; Foresight (show_areas) keeps the paths and areas
function drawPrecogPreview(){const pc=precogToggle();if(!pc&&!S.blind)return;ctx.save();ctx.strokeStyle='#d8d4e4';ctx.lineWidth=1.4;
  for(const q of S.a2Pred||[]){ctx.globalAlpha=ACT2R.precognition.ghost_alpha+.3;if(q.h){const h=q.h,y0=sy(h.z,0),y1=sy(h.z+h.d,0);a2Sketch(h.x,y0,h.x+h.w,y0,1);a2Sketch(h.x+h.w,y0,h.x+h.w,y1,2);a2Sketch(h.x+h.w,y1,h.x,y1,3);a2Sketch(h.x,y1,h.x,y0,4);for(let i=1;i<4;i++)a2Sketch(h.x+h.w*i/4-8,y1,h.x+h.w*i/4+8,y0,4+i);a2Clock(h.x+h.w/2,y0-14,q.eta)}
    else{const o=q.turn;a2Sketch(o.x,sy(o.z,60),o.x-o.face*34,sy(o.z,60),6);a2Clock(o.x,sy(o.z,100),q.eta)}}
  for(const e of S.predicted||[]){if(e.dead||!e.intent)continue;const a=e.ai&&e.ai.attacks[e.atkId||''],mv=a&&a.active&&a.active.move,u=Math.max(0,Math.min(1,1-e.intent.eta/.9)),lean=e.face*(mv?26:12)*(.3+.7*u);
    ctx.globalAlpha=ACT2R.precognition.ghost_alpha;const X=e.x+lean,Y=sy(e.z,e.fly?e.y:0),h=(aiLook(e)||{}).h||60,w=((aiLook(e)||{}).w||26)*.5;   // the pencilled next pose, a beat ahead of the body
    a2Sketch(X-w,Y,X-w*.6,Y-h*.55,e.seed||1);a2Sketch(X+w,Y,X+w*.6,Y-h*.55,(e.seed||1)+1);a2Sketch(X-w,Y-h*.45,X+w,Y-h*.8,(e.seed||1)+2);a2Sketch(X+w*.4,Y-h*.75,X+e.face*(w+16),Y-h*.7,(e.seed||1)+3);ctx.beginPath();ctx.arc(X,Y-h*.92,w*.5,0,7);ctx.stroke();a2Clock(X,Y-h-16,e.intent.eta);
    if(pc&&pc.predict.show_areas&&mv&&mv.type==='dash'){const d=(mv.speed||300)*((a.active&&a.active.duration)||.3),dx=p.x-e.x,dz=p.z-e.z,m=Math.hypot(dx,dz)||1;ctx.setLineDash([5,4]);a2Sketch(e.x,sy(e.z,0),e.x+dx/m*d,sy(e.z+dz/m*d*.7,0),9);ctx.setLineDash([])}}
  ctx.restore()}
function a2Clock(x,y,eta){const u=Math.max(0,Math.min(1,eta/1.2));ctx.save();ctx.globalAlpha=.9;ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,7,-Math.PI/2,-Math.PI/2+Math.PI*2*(1-u));ctx.stroke();ctx.restore()}
function drawBlindfold(){if(!S.blind)return;ctx.save();ctx.globalAlpha=.9;ctx.fillStyle='#07060a';ctx.fillRect(camX-60,camY-60,LW()+120,LH()+120);ctx.globalAlpha=1;ctx.save();ctx.filter='grayscale(1) contrast(1.5) brightness(1.2)';ctx.globalAlpha=.6;drawHero();ctx.restore();ctx.lineWidth=1.4;
  ctx.strokeStyle='#e4e0f0';for(const s of room.aiShots||[]){ctx.beginPath();ctx.arc(s.x,sy(s.z,s.y),s.r,0,7);ctx.stroke();a2Sketch(s.x,sy(s.z,s.y),s.x+s.vx*.16,sy(s.z+s.vz*.16,s.y),5)}drawPrecogPreview();ctx.restore()}
function drawSense(){const Q=S.sense;if(!Q)return;ctx.save();ctx.globalAlpha=.62;ctx.fillStyle='#05040c';ctx.fillRect(camX-60,camY-60,LW()+120,LH()+120);ctx.globalAlpha=.4;ctx.strokeStyle='#8a5a78';ctx.lineWidth=1.5;ctx.beginPath();ctx.ellipse(p.x,sy(p.z,20),Q.r,Q.r*.5,0,0,7);ctx.stroke();
  for(const m of a2Minds()){if(a2Dist(m.x,m.z,p.x,p.z)>Q.r)continue;const x=m.x,y=sy(m.z,44),f=.75+.25*Math.sin(t*7+m.x);ctx.globalAlpha=f;
    if(m.kind==='mist'){ctx.fillStyle='#8d8aa8';for(let i=0;i<9;i++)ctx.fillRect(x+Math.sin(i*9.1+Math.floor(t*14))*12,y+Math.cos(i*5.3+Math.floor(t*14))*12,2,2);continue}
    const red=m.kind==='warlock'||m.kind==='repel',g=ctx.createRadialGradient(x,y,0,x,y,16);g.addColorStop(0,red?'#ff4050':m.kind==='animal'?'#b8d8a0':'#ffe0a0');g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,16,0,7);ctx.fill();
    if(red){ctx.strokeStyle='#ff4050';ctx.lineWidth=1.5;for(let i=0;i<4;i++){const a=i*Math.PI/4;ctx.beginPath();ctx.moveTo(x-Math.cos(a)*10,y-Math.sin(a)*10);ctx.lineTo(x+Math.cos(a)*10,y+Math.sin(a)*10);ctx.stroke()}}}
  ctx.restore()}
function a2Icon(id,x,y){const d=STATUSES.statuses[id];if(!d)return;ctx.save();ctx.globalAlpha=1;ctx.fillStyle='rgba(12,9,18,.85)';ctx.beginPath();ctx.arc(x,y,7,0,7);ctx.fill();ctx.strokeStyle=ctx.fillStyle=d.color;ctx.lineWidth=1.5;ctx.beginPath();
  switch(d.icon){case'drop':ctx.moveTo(x,y-5);ctx.quadraticCurveTo(x+5,y+2,x,y+4);ctx.quadraticCurveTo(x-5,y+2,x,y-5);ctx.fill();break;case'flame':ctx.moveTo(x,y-5);ctx.quadraticCurveTo(x+6,y+1,x+1,y+4);ctx.quadraticCurveTo(x-6,y+3,x-2,y-1);ctx.closePath();ctx.fill();break;
    case'bolt':ctx.moveTo(x+1,y-5);ctx.lineTo(x-3,y+1);ctx.lineTo(x+1,y);ctx.lineTo(x-1,y+5);ctx.stroke();break;case'chain':ctx.ellipse(x-2,y,3,2,0,0,7);ctx.stroke();ctx.beginPath();ctx.ellipse(x+2,y,3,2,0,0,7);ctx.stroke();break;
    case'eye':ctx.ellipse(x,y,5,3,0,0,7);ctx.stroke();ctx.fillRect(x-1,y-1,2,2);break;case'up':ctx.moveTo(x-4,y+2);ctx.lineTo(x,y-4);ctx.lineTo(x+4,y+2);ctx.stroke();break;case'down':ctx.moveTo(x-4,y-2);ctx.lineTo(x,y+4);ctx.lineTo(x+4,y-2);ctx.stroke();break;default:ctx.rect(x-3,y-3,6,6);ctx.stroke()}ctx.restore()}
const a2EncText=(en,R)=>R.text||{survive:'Hold out',protect:'Keep them safe',escort:'Get them across',escape:'Get out',investigate:'Look for clues',spar:'Sparring'}[R.type]||'';
function drawAct2Ui(){ctx.save();ctx.textAlign='left';ctx.font='600 13px Barlow, sans-serif';
  const map=(S.statusBy||{})[HERO]||{};Object.keys(map).forEach((id,i)=>{const x=30+i*26,y=H-26,s=map[id];a2Icon(id,x,y);ctx.strokeStyle=STATUSES.statuses[id].color;ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,10,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.max(0,s.t/s.T));ctx.stroke()});
  const line=(s,f,col,y)=>{const w=Math.max(180,ctx.measureText(s).width+28),x=W/2-w/2;ctx.fillStyle='rgba(12,9,18,.82)';ctx.fillRect(x,y,w,f==null?24:32);ctx.fillStyle='#efe6dc';ctx.textAlign='center';ctx.fillText(s,W/2,y+16);if(f!=null){ctx.fillStyle='#2a1f30';ctx.fillRect(x+10,y+22,w-20,5);ctx.fillStyle=col;ctx.fillRect(x+10,y+22,(w-20)*Math.max(0,Math.min(1,f)),5)}};
  const en=S.enc,R=en&&en.room===rk&&en.resolution;let y=76;
  if(R&&R.type&&R.type!=='defeat'){const left=R.type==='survive'||(R.type==='protect'&&R.seconds)?Math.max(0,R.seconds-(en.rt||0)):R.fail_after?Math.max(0,R.fail_after-(en.rt||0)):null;let s=a2EncText(en,R);if(left!=null)s+='  '+Math.floor(left/60)+':'+String(Math.ceil(left%60)%60).padStart(2,'0');if(R.type==='investigate'){const I=a2Inv(R.investigation);s+='  '+a2Clues(R.investigation).length+' / '+(I?(I.need??I.clues.length):'?')}
    line(s,R.npcs?en.threat||0:null,'#ff7040',y);y+=38}
  if(S.drill){const Q=S.drill,s=Q.step;line((Q.D.title?Q.D.title+': ':'')+({evade:'evade',deflect:'deflect',hit:'land a hit',parry:'parry',survive:'hold on'}[s.kind])+'  '+(s.kind==='survive'?Math.ceil(s.seconds-Q.t)+' s':Q.n+' / '+(s.n||1)),null,null,y);y+=30}
  if(S.restrain){const C=ACT2R.restrain,cfg=S.restrain.o.restrain||(S.restrain.o.spawnCfg||{}).restrain||{},n=cfg.hold_s??C.hold_s,l=cfg.limit_s??C.limit_s,w=200,x=W/2-w/2,yy=H-120;ctx.fillStyle='rgba(12,9,18,.85)';ctx.fillRect(x-8,yy-22,w+16,40);ctx.fillStyle='#2a1f30';ctx.fillRect(x,yy,w,8);ctx.fillStyle='#7fae84';ctx.fillRect(x+w*n/l,yy,w*(1-n/l),8);ctx.fillStyle='#efe6dc';ctx.fillRect(x+w*Math.min(1,S.restrain.t/l)-1,yy-3,3,14);ctx.textAlign='center';ctx.fillText('Hold, then let go in time',W/2,yy-7)}
  const T=a2Track();if(T&&!S.run&&!S.cine){const a=.45+.45*(T.confidence??.7)*(.6+.4*Math.sin(t*3)),x=W/2+T.dir*150,yy=54;ctx.globalAlpha=a;ctx.strokeStyle=T.kind==='pull'?'#c0304a':'#f4f0e0';ctx.lineWidth=3;ctx.beginPath();if(T.near)ctx.arc(W/2,yy,9,0,7);else{ctx.moveTo(x-T.dir*10,yy-9);ctx.lineTo(x,yy);ctx.lineTo(x-T.dir*10,yy+9)}ctx.stroke();ctx.globalAlpha=1}
  if(running&&!S.run&&!S.cine&&!dlg.length&&!S.utilityModal){const h=[];const q=a2AllyPrompt();if(q)h.push(kp('R','R3')+'  '+(CHARS[q.actor]||{name:q.actor}).name+': '+q.name);if(!S.restrain&&!a2Combat()&&a2RestrainTarget())h.push('Hold '+kp('U',G(7))+'  Restrain');const Y=a2ScryProp();if(Y)h.push(kp('U',G(7))+'  Scry');ctx.textAlign='right';h.forEach((s,i)=>{const w=ctx.measureText(s).width+18,yy=H-64-i*28;ctx.fillStyle='rgba(12,9,18,.82)';ctx.fillRect(W-24-w,yy-16,w,23);ctx.fillStyle='#efe6dc';ctx.fillText(s,W-33,yy)})}
  ctx.restore()}
function drawAct2Modal(){const m=S.utilityModal;ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle=m.kind==='memory'?'rgba(6,4,12,.94)':'rgba(8,8,14,.86)';ctx.fillRect(0,0,W,H);ctx.textAlign='center';
  if(m.kind==='scry'){const u=Math.min(1,m.t/ACT2R.scry.settle_s),cx=W/2,cy=H/2-10;LightMagic.bowl(ctx,cx,cy,150,t,u,m.dir,m.conf);ctx.fillStyle='#f4f0e0';ctx.font='600 20px Barlow, sans-serif';ctx.fillText(u<1?'The water stirs.':m.dir==='still'?'Nothing answers.':'The light leans '+m.dir+(m.conf<.4?', barely.':m.conf<.75?', unsteadily.':'.'),cx,cy+140);if(u>=1){ctx.font='15px Barlow, sans-serif';ctx.fillText(kp('Press E','Press '+G(0)),cx,cy+168)}}
  else{const F=MEMORIES[m.id].fragments,f=F[m.i],a=Math.min(1,m.t/.5),own=MEMORIES[m.id].source==='devour'?'#c0304a':'#cfc8e8';ctx.globalAlpha=.35;ctx.strokeStyle=own;for(let i=0;i<7;i++){ctx.beginPath();ctx.arc(W/2+Math.sin(t*.3+i)*60,H/2+Math.cos(t*.25+i*2)*30,60+i*34,t*.1+i,t*.1+i+1.8);ctx.stroke()}ctx.globalAlpha=a;ctx.fillStyle='#efe6dc';ctx.font='italic 24px Barlow, sans-serif';wrap(f.text,620).forEach((l,i)=>ctx.fillText(l,W/2,H/2-10+i*32));
    if(f.focus){ctx.fillStyle='#241c30';ctx.fillRect(W/2-140,H/2+70,280,10);ctx.fillStyle=own;ctx.fillRect(W/2-56,H/2+70,112,10);ctx.fillStyle='#fff';ctx.fillRect(W/2-140+280*m.pos-2,H/2+66,4,18)}
    ctx.globalAlpha=.75;ctx.font='14px Barlow, sans-serif';ctx.fillText(kp('E  next     Esc  skip',G(0)+'  next     '+G(1)+'  skip'),W/2,H-50)}
  ctx.restore()}
