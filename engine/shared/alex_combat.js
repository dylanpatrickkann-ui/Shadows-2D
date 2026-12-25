// ---------- Alex's combat art (ACOMBAT) ----------
// Maps the approved combat art (art/atlases/prototype/alex_combat*.json, tools/build_alex_combat.py) onto the gameplay
// phases the engine already runs, from content/presentation/alex_combat_art.json (ACP). Presentation only: it never
// changes a hitbox, a timing, a cost or a resource; the frame shown when damage lands is the strike frame because the
// frame lists are spread over the existing wind / act / rec phases. One exception is behaviour, not balance: the KO beat
// (ACP.states.knockdown.beat_s) delays the existing knocked-out handling so the knockdown plays; 0 turns it off.
// Effects go through CVFX (combat_vfx.js). Draws no Math.random numbers (CVFX.rnd is its own stream).
const ACOMBAT=(()=>{
  let F=null,FX=null;const st={tail:null,entry:null,evade:null,ko:null,rec:null,devour:null,hurt:null,fin:null,finN:0,atk:null,cast:null,
    inCombat:false,shots:new Map(),nextAmb:0,lastImpact:[],evN:0,trailT:0,lungeRef:null,pulses:0,tpRef:null,tpStreak:false,tpFrom:null,
    graspRef:null,mawRef:null,frame:null,castEnd:null};
  const A=()=>ACP.abilities||{},ST=()=>ACP.states||{};
  // The atlases are registered at boot without being fetched (scope 'level': tools and the harness load them with
  // AM.pinAll). A room prefetches them while Alex is the hero (AM.plan) and drawing him asks for them; they leave with him.
  const SRC_B='@asset:art/atlases/prototype/alex_combat_atlas.webp',SRC_F='@asset:art/atlases/prototype/alex_combat_fx_atlas.webp';
  if(ACX.frames){F=loadPacked(ACX,SRC_B,'level');FX=loadPacked(ACFX,SRC_F,'level');CVFX.addSet('fx',ACFX,FX)}
  const ents=F?[SRC_B,SRC_F].map(s=>AM.entry(s,'cached')):[];
  function ensure(){const now=performance.now();for(const e of ents){e.last=now;if(e.state==='idle')AM.request(e)}}
  const ready=()=>!!(F&&F.combat_idle0&&F.combat_idle0[0]);
  const outfitOk=sheet=>(ACP.outfits||['alex']).includes(sheet);
  const pick=(list,u)=>list[Math.max(0,Math.min(list.length-1,Math.floor(u*list.length)))];
  const nm=(anim,i)=>anim+i;
  // the hero_anim key of a cast: a modifier Alex has may name its own (shadow_claw -> claw_slash, alex_frenzy -> frenzy)
  function animKey(aid){const ch=CH();let k=artAnimKey(ABILITIES[aid]);for(const m of ch.mods||[]){const M=ABILITIES[m];if(M&&M.modifies===aid&&M.art&&M.art.hero_anim)k=typeof M.art.hero_anim==='object'?M.art.hero_anim[HERO]:M.art.hero_anim}return k}
  function phaseU(c){if(c.ph==='wind')return c.wind>0?c.t/c.wind:1;if(c.ph==='act')return c.act>0?(c.t-c.wind)/c.act:1;return c.rec>0?(c.t-c.wind-c.act)/c.rec:1}
  function startTail(anim,frames){if(frames&&frames.length)st.tail={anim,frames,t0:t}}
  const idle=(mv,inp)=>!mv&&!inp&&p.on&&!p.atk&&!p.cast&&!p.channel&&!p.lunge&&!p.tp&&!p.dash&&p.hurtT<=0;

  // ------------------------------------------------------------------ pose selection
  function pose(mv,inp){
    const S_=ST();for(const k of ['rec','tail','entry','evade','devour'])if(st[k]&&st[k].t0>t)st[k]=null;
    if(st.ko){const K=S_.knockdown;return nm(K.anim,pick(K.frames,Math.min(.999,st.ko.t/st.ko.T)))}
    if(st.rec){const R=S_.ground_recovery,el=t-st.rec.t0;if(el<R.duration_s&&!(inp&&el>R.hold_first_s)&&!p.atk&&!p.cast){const u=el<R.hold_first_s?0:(el-R.hold_first_s)/(R.duration_s-R.hold_first_s);return nm(R.anim,pick(R.frames,u))}st.rec=null}
    if(p.hurtT>0&&st.hurt){const H=st.hurt.heavy?S_.hit_heavy:S_.hit_light;return nm(H.anim,pick(H.frames,1-p.hurtT/st.hurt.T))}
    if(p.atk&&!p.atk.basic)return comboPose(p.atk);
    if(p.cast||p.lunge||p.tp)return castPose();
    if(p.dash||!p.on||mv)return(st.tail=null,st.devour=null,null);
    if(st.evade){const E=S_.evade,el=t-st.evade.t0;if(el<E.duration_s)return nm(st.evade.anim,pick(E.frames,el/E.duration_s));st.evade=null}
    if(inp){st.tail=null;st.devour=null}
    if(st.tail){const fps=S_.tail_fps||12,i=Math.floor((t-st.tail.t0)*fps);if(i<st.tail.frames.length)return nm(st.tail.anim,st.tail.frames[i]);st.tail=null}
    if(st.devour){const D=A().devour,el=t-st.devour.t0;if(el<D.duration_s)return nm(D.anim,pick(D.frames,el/D.duration_s));st.devour=null}
    if(dlg.length||p.pose)return null;
    if(st.entry){const E=st.entry.kind==='entry'?S_.combat_entry:S_.combat_exit,el=t-st.entry.t0;if(el<E.duration_s)return nm(E.anim,pick(E.frames,el/E.duration_s));st.entry=null}
    if(S.inCombat){const C=S_.combat_idle,k=Math.floor(t*C.fps)%10;return nm(C.anim,k<6?k:10-k)}
    const L=S_.low_sanity_idle;if(L&&isWarlock(HERO)&&artOpen(HERO)){const b=sanState(CH().sanity);if(b&&L.bands.includes(b.id))return nm(L.anim,Math.floor(t*L.fps)%6)}
    return null}
  function comboPose(a){const C=ACP.combo,fin=a.n===BC.hits.length-1;
    if(st.atk!==a){st.atk=a;st.tail=null;if(fin){const e=nearestEnemy(200,true),far=e&&Math.abs(e.x-p.x)>BC.hits[0].reach;st.fin=far?'front_kick':(st.finN++%2?'uppercut':'hook')}}
    const H=fin?{anim:st.fin,...C.finishers[st.fin]}:C.hits[Math.min(a.n,C.hits.length-1)];
    const w=ATK.wind,ac=ATK.act,r=ATK.rec,u=a.ph==='wind'?a.t/w:a.ph==='act'?(a.t-w)/ac:(a.t-w-ac)/r;
    st.castEnd={anim:H.anim,tail:H.tail};
    return nm(H.anim,pick(H[a.ph==='wind'?'wind':a.ph==='act'?'act':'rec'],u))}
  function castPose(){const c=p.cast,L=p.lunge;
    const aid=c?c.aid:(st.cast&&st.cast.aid),key=aid?animKey(aid):'lunge',M=A()[key];if(!M)return null;
    if(c&&st.cast!==c){st.cast=c;st.tail=null}
    st.castEnd={anim:M.tail&&M.tail.anim||M.anim,tail:M.tail&&M.tail.frames||M.tail};
    if(key==='frenzy')return frenzyPose(c,L,M);
    if(key==='shadow_step')return stepPose(c,M);
    if(!c)return nm(M.anim,(M.act||[0]).slice(-1)[0]);
    const u=phaseU(c);
    if(c.ph==='act'&&M.act_loop)return u<.25?nm(M.anim,M.act[0]):nm(M.act_loop.anim,Math.floor((t*M.act_loop.fps))%6);
    if(key==='lunge'&&c.ph==='act'){const hit=L&&L.sets.some(s=>s&&s.size);return nm(M.anim,hit||!L?M.act[1]:M.act[0])}
    const list=M[c.ph==='wind'?'wind':c.ph==='act'?'act':'rec']||M.act;return nm(M.anim,pick(list,u))}
  function frenzyPose(c,L,M){
    if(L&&L.held){const iv=L.T/L.pulses,k=Math.min(L.pulses-1,Math.floor((L.t-L.tc)/iv+1e-9)),u=((L.t-L.tc)-k*iv)/iv;return nm(M.clips[k%3],pick(M.strike,u))}
    if(L)return nm(M.approach.anim,pick(M.approach.frames,L.t/L.T));
    if(c&&c.ph==='wind')return nm(M.approach.anim,M.approach.frames[0]);
    return nm(M.rec.anim,M.rec.frames[0])}
  function stepPose(c,M){if(p.tp){const T=st.tpT||.2,u=1-p.tp.t/T;return nm(M.anim,u<M.transit_from?(u<M.transit_from/2?M.out[0]:M.out[1]):M.out[2])}
    return nm(M.anim,M.in[0])}

  // ------------------------------------------------------------------ events (frame / phase triggered effects)
  function castStart(c,key,M){
    if(key==='maw'){const Mw=M.maw,reach=c.hit.reach||2*TILE(),sc=reach*Mw.reach_fraction/ACFX.frames[Mw.anim+'3'].w,face=p.face,cref=c;
      CVFX.spawn({set:'fx',frames:[0,1,2,3,4,5].map(i=>Mw.anim+i),layer:'front',scale:sc,face,keep:true,tag:'maw',
        attach:{kind:'hero',dx:Mw.offset_tiles*TILE(),dy:30},life:9,
        frameFn:e=>{if(p.cast===cref){const u=phaseU(cref);if(cref.ph==='wind')return Mw.pre_frames[Math.min(3,Math.floor(u*4))];if(cref.ph==='act')return Mw.slam_frame;e.data=e.data||{t0:t};return 5}
          e.data=e.data||{t0:t};if(e.life>8)e.life=e.t+Mw.after_s;return 5}})}
    if(key==='shadow_step'){st.tpFrom={x:p.x,z:p.z,y:p.y};st.tpStreak=false;
      CVFX.spawn({set:'fx',frame:A().shadow_step.wisps,x:p.x,z:p.z,y:p.y+30,layer:'back',scale:.55,face:p.face,life:.5,fade_out:.35,vy:14,tag:'step'})}}
  function onHurt(e,mult,d){const H=ST().hit_heavy;st.hurt={T:Math.max(.05,p.hurtT),heavy:d>=STAT.maxHp*H.heavy_fraction_of_max_hp||mult>=H.heavy_multiplier};st.tail=null;st.entry=null}
  function onEvade(){const E=ST().evade;st.evade={anim:E.anims[st.evN++%E.anims.length],t0:t};st.tail=null}
  function onHit(e,h){if(HERO!=='alex'||!ready()||!h||!(ACP.impact.damage_types||[]).includes(h.damage_type))return;
    const I=ACP.impact;st.lastImpact=st.lastImpact.filter(x=>t-x<1);if(st.lastImpact.length>=I.max_per_s)return;st.lastImpact.push(t);
    CVFX.spawn({set:'fx',frames:[0,1,2,3,4,5].map(i=>I.anim+i),fps:I.fps,x:e.x,z:e.z,y:e.y+26,layer:'front',scale:I.scale,face:Math.sign(e.x-p.x)||p.face,tag:'impact'});
    const c=p.cast,key=c&&animKey(c.aid);const S_=key&&A()[key]&&A()[key].slash;
    if(S_)CVFX.spawn({set:'fx',frame:S_.piece,x:e.x,z:e.z,y:e.y+30,layer:'front',scale:S_.scale,face:p.face,life:S_.life_s,fade_out:S_.life_s*.6,tag:'slash'});
    const L=p.lunge;if(L&&L.pulses>1){const M=A().frenzy,k=Math.min(2,L.held?Math.floor((L.t-L.tc)/(L.T/L.pulses)+1e-9):0);
      CVFX.spawn({set:'fx',frame:M.slashes[k],x:e.x,z:e.z,y:e.y+30,layer:'front',scale:M.slash_scale[k],alpha:M.slash_alpha,face:p.face,life:.26,fade_out:.18,tag:'slash'})}}
  function onKill(e){if(HERO!=='alex'||!ready())return;const ch=CH();let dv=false;for(const k in ch.toggles){const a=ABILITIES[k];if(a&&a.on_kill&&animKey(k)==='devour')dv=true}if(!dv)return;
    const D=A().devour;if(!p.atk&&!p.cast&&!p.lunge&&!p.tp&&p.hurtT<=0)st.devour={t0:t};
    CVFX.spawn({set:'fx',frame:D.accent,x:e.x,z:e.z,y:e.y+30,layer:'front',scale:.5,face:Math.sign(p.x-e.x)||1,life:.45,fade_in:.06,fade_out:.25,tag:'devour'});
    for(let i=0;i<3;i++){const dx=p.x-e.x,dz=p.z-e.z,T=.45+i*.08;
      CVFX.spawn({set:'fx',frame:D.essence,x:e.x,z:e.z,y:e.y+24+i*6,vx:dx/T,vz:dz/T,vy:(30-e.y)/T,layer:'front',scale:.35,alpha:.8,face:Math.sign(dx)||1,life:T,fade_in:.08,fade_out:.15,tag:'devour'})}}
  function koBeat(){const K=ST().knockdown;if(HERO!=='alex'||!ready()||!K||!(K.beat_s>0)||st.ko)return false;
    st.ko={t:0,T:K.beat_s};p.inv=K.beat_s+.25;p.hurtT=K.beat_s;p.atk=null;p.cast=null;p.channel=null;p.lunge=null;p.tp=null;p.board=false;return true}

  // ------------------------------------------------------------------ per frame
  function update(dt){if(HERO!=='alex'){if(CVFX.count())CVFX.update(dt);return}ensure();
    if(st.ko){st.ko.t+=dt;p.vx=p.vz=0;if(st.ko.t>=st.ko.T){st.ko=null;knockedOut();if(ready())st.rec={t0:t}}}
    if(!ready()){CVFX.update(dt);return}
    // combat entry / exit (S.inCombat edges), only from a standing hero
    if(S.inCombat!==st.inCombat){st.inCombat=S.inCombat;const mv=Math.hypot(p.vx,p.vz)>20;if(!mv&&p.on&&!p.atk&&!p.cast)st.entry={kind:S.inCombat?'entry':'exit',t0:t}}
    // action ended this frame: queue its tail (recovery frames that play only while the player waits)
    if(!p.atk&&!p.cast&&!p.lunge&&!p.tp&&(st.atk||st.cast)&&st.castEnd){startTail(st.castEnd.anim,st.castEnd.tail);
      if(st.cast){const B=(ACP.sanity.bands||{}).lucid?.on_cast;if(B){const f=ACX.frames[st.frame]||{};const hd=f.hand||[20,-48];
        CVFX.spawn({set:'fx',frame:B.piece,x:p.x+p.face*hd[0],z:p.z,y:p.y-hd[1],layer:'front',scale:B.scale,alpha:B.alpha,face:p.face,life:B.life_s,fade_out:B.life_s*.7,vy:10,tag:'cast'})}}
      st.atk=null;st.cast=null;st.castEnd=null}
    if(p.cast&&st.castSeen!==p.cast){st.castSeen=p.cast;const k=animKey(p.cast.aid),M=A()[k];if(M)castStart(p.cast,k,M)}
    shots();lungeTrail(dt);stepEvents();grasp();ambient();
    CVFX.update(dt)}
  function shots(){const W=S.art;const now=new Set(W?W.shots:[]);
    for(const s of now)if(!st.shots.has(s)&&s.id==='shadow_bolt')st.shots.set(s,{t0:t});
    for(const [s,info] of st.shots)if(!now.has(s)){st.shots.delete(s);if(s.hits&&s.hits.size)continue;   // a hit spawned its impact (onHit)
      const P=A().bolt_cast.projectile;
      CVFX.spawn({set:'fx',frames:[3,4,5].map(i=>'fx_shadow_impact'+i),fps:14,x:s.x,z:s.z,y:s.y,layer:'front',scale:P.impact_scale*.8,face:Math.sign(s.vx)||1,tag:'impact'});
      CVFX.spawn({set:'fx',frame:P.trail,x:s.x,z:s.z,y:s.y,layer:'front',scale:.45,face:Math.sign(s.vx)||1,life:.45,fade_out:.35,vy:12,tag:'impact'})}}
  function drawShot(s){if(HERO!=='alex'||!ready()||s.id!=='shadow_bolt')return false;const P=A().bolt_cast.projectile,info=st.shots.get(s)||{t0:t};
    const i=Math.floor((t-info.t0)*P.fps)%6,face=s.vx<0?-1:1,ang=Math.atan2(s.vz*0.6,Math.abs(s.vx))*face;
    CVFX.blit('fx',P.anim+i,s.x,sy(s.z,s.y),ang,P.scale,P.scale,face);return true}
  function lungeTrail(dt){const L=p.lunge;if(!L){st.lungeRef=null;return}const M=A().lunge.trail;if(st.lungeRef!==L){st.lungeRef=L;st.trailT=0}
    if(L.held)return;st.trailT-=dt;if(st.trailT<=0){st.trailT=M.every_s;
      CVFX.spawn({set:'fx',frame:M.piece,x:p.x-p.face*10,z:p.z,y:p.y+34,layer:'back',scale:M.scale,face:p.face,life:M.life_s,fade_out:M.life_s*.8,alpha:.85,tag:'trail'})}}
  function stepEvents(){const T=p.tp,M=A().shadow_step;
    if(T&&st.tpRef!==T){st.tpRef=T;st.tpT=T.t}
    if(T&&!st.tpStreak&&1-T.t/(st.tpT||.2)>=M.transit_from&&st.tpFrom){st.tpStreak=true;const dx=T.x-st.tpFrom.x,dz=T.z-st.tpFrom.z,d=Math.hypot(dx,dz);
      if(d>4){const sc=Math.max(.4,Math.min(1.4,d/ACFX.frames[M.streak].w)),f=Math.sign(dx)||p.face;
        CVFX.spawn({set:'fx',frame:M.streak,x:(T.x+st.tpFrom.x)/2,z:(T.z+st.tpFrom.z)/2,y:p.y+30,layer:'back',scale:sc,sx:1,face:f,rot:Math.atan2(dz*.6,Math.abs(dx)),life:.32,fade_out:.25,tag:'step'})}}
    if(!T&&st.tpRef){st.tpRef=null;CVFX.spawn({set:'fx',frame:M.wisps,x:p.x,z:p.z,y:p.y+26,layer:'front',scale:.5,face:-p.face,life:.45,fade_out:.35,vy:10,tag:'step'})}}
  // Shadow Grasp: the tendril reaches from Alex's hand to each pulled enemy (range from the ability, not the sprite),
  // holds while the engine pulls the target in, and withdraws; a miss reaches the full range and withdraws.
  function grasp(){const c=p.cast;if(!c||!c.a||c.a.delivery!=='pull'||c.ph==='wind'||st.graspRef===c)return;st.graspRef=c;const G=A().tendril_grasp.tendril;
    let tg=(room.enemies||[]).filter(e=>!e.dead&&(e.pull||(e.deferred&&e.deferred.pull)));const miss=!tg.length;if(miss)tg=[null];
    const R=(c.a.pull&&c.a.pull.range_tiles||G.miss_range_tiles)*TILE();
    for(const e of tg){const o={x0:0,e,miss,t0:t,fx:p.x+p.face*R,fz:p.z,done:null};
      CVFX.spawn({set:'fx',frame:'fx_grasp_tendril0',layer:'front',keep:true,tag:'grasp',life:6,data:o,drawFn:ef=>drawTendril(ef,G)})}}
  function drawTendril(ef,G){const o=ef.data;if(HERO!=='alex'){ef.life=0;return}
    const fr=ACX.frames[st.frame]||ACX.frames.cast_clean3,hd=fr.hand||[30,-50],hx=p.x+p.face*hd[0],hy=sy(p.z,p.y)+hd[1];
    const e=o.e,holding=e&&!e.dead&&(e.pull||(e.deferred&&e.deferred.pull));
    const tx=e?e.x:o.fx,ty=e?sy(e.z,e.y+28):sy(o.fz,p.y+40);
    const el=t-o.t0;let ext=Math.min(1,el/G.extend_s);
    if(!holding&&(o.miss?el>G.extend_s:true)){if(o.done==null)o.done=t;ext=Math.max(0,1-(t-o.done)/G.retract_s);if(ext<=0){ef.life=0;return}}
    const dx=(tx-hx)*ext,dy=(ty-hy)*ext,d=Math.hypot(dx,dy);if(d<2)return;
    const L=ACFX.frames.fx_grasp_tendril0.length*.85,n=Math.max(1,Math.ceil(d/L)),seg=d/n,ang=Math.atan2(dy,dx),face=dx<0?-1:1;
    for(let i=0;i<n;i++){const u=i/n,wob=Math.sin(t*14+i*1.7)*1.2;
      CVFX.blit('fx','fx_grasp_tendril0',hx+dx*u,hy+dy*u+wob,face<0?ang-Math.PI:ang,seg/ACFX.frames.fx_grasp_tendril0.length*1.05,G.thickness,face)}
    if(holding||ext>=1)CVFX.blit('fx','fx_grasp_tendril1',hx+dx-Math.cos(ang)*8,hy+dy-Math.sin(ang)*8,face<0?ang-Math.PI:ang,.8,.8,face)}
  // Sanity: cosmetic manifestations by band (ACP.sanity), more frequent and more persistent as Sanity falls
  function ambient(){const SB=ACP.sanity&&ACP.sanity.bands;if(!SB||!isWarlock(HERO)||!artOpen(HERO)||dlg.length||S.cine||p.hidden||room.hideHero){return}
    const b=sanState(CH().sanity),B=b&&SB[b.id];if(!B||!B.max)return;
    if(B.persistent&&!CVFX.count('persist'))CVFX.spawn({set:'fx',frame:B.persistent,layer:'back',attach:{kind:'ground'},y:0,scale:.6,alpha:.55,face:p.face,life:2.6,fade_in:.4,fade_out:.6,spin:.4,tag:'persist'});
    if(t<st.nextAmb)return;const r=CVFX.rnd;st.nextAmb=t+B.interval_s[0]+(B.interval_s[1]-B.interval_s[0])*r();if(CVFX.count('ambient')>=B.max)return;
    const piece=B.pieces[Math.floor(r()*B.pieces.length)],sc=B.scale[0]+(B.scale[1]-B.scale[0])*r();
    let face=r()<.5?-1:1;if(B.stalk){const e=nearestEnemy(260,false);if(e)face=Math.sign(e.x-p.x)||face}
    const low=piece.endsWith('ground_eruption')||piece.endsWith('tendril_cluster');
    CVFX.spawn({set:'fx',frame:piece,attach:{kind:'hero',dx:(r()-.5)*36,dy:low?6+r()*10:18+r()*44,follow_face:false},face,layer:r()<.55?'back':'front',
      scale:sc,alpha:B.alpha,life:B.life_s,fade_in:.25,fade_out:B.life_s*.5,grow:.08,tag:'ambient'})}

  // ------------------------------------------------------------------ drawing
  function draw(sheet,mv,inp){if(HERO!=='alex'||!outfitOk(sheet))return false;ensure();if(!ready())return false;
    if(p.board||p.boardFx&&t-p.boardFx.t0<.4||(p.pose&&p.pose.hold)||room.skate)return false;
    const n=pose(mv,inp);if(!n)return false;const f=F[n],m=ACX.frames[n];if(!f||!m)return false;st.frame=n;
    const FX_=p.x,FY=sy(p.z,p.y),face=p.face>0?1:-1;
    if(p.inv>0&&!p.dash&&!st.ko&&Math.floor(t*16)%2)ctx.globalAlpha=.45;
    if(p.hideBelow){ctx.save();const yb=Math.round(sy(p.hideBelow.z,p.hideBelow.h));ctx.beginPath();ctx.rect(FX_-200,yb-400,400,400);ctx.clip()}
    ctx.save();ctx.translate(FX_,FY);paintedActorLight(FX_,FY-30);ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
    ctx.drawImage(f[face>0?0:1],face>0?m.ox:-(m.ox+m.w),m.oy);ctx.restore();if(p.hideBelow)ctx.restore();ctx.globalAlpha=1;return true}
  const active=()=>HERO==='alex'&&ready()&&outfitOk(heroSpriteKey());
  function roomReset(){CVFX.clear();st.shots.clear();st.tail=null;st.entry=null;st.evade=null;st.devour=null;st.graspRef=null;st.tpRef=null;st.rec=null;st.atk=null;st.cast=null;st.castEnd=null;st.hurt=null}
  const assets=()=>ents.map(e=>e.k);
  return{ensure,assets,ready,draw,update,drawShot,onHurt,onEvade,onHit,onKill,koBeat,roomReset,active,_st:st,pose}})();
