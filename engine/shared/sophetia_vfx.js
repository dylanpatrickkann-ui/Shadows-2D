// Sophetia presentation layer (approved 2026-12-10/11 art: art/requests/sophetia_illustrated_2026_12_10.board_atlas.json,
// design/infrastructure/sophetia_art_integration.md). Rendering only: every function here reads gameplay state (shots,
// beams, fields, prisms, shields, decoys, buffs) that the Arts code already owns and never decides damage, range,
// connectivity or timing. Inlined by tools/build_prototype.py at its /*@include*/ marker; engine globals in scope.
//
// Options (no gameplay effect): ?vfx_reduced_flash=1 / localStorage s2d_vfx_reduced_flash=1 (no bursts or flashes,
// softer impacts) and ?vfx_reduced_motion=1 / s2d_vfx_reduced_motion=1 (no beam scrolling, no spin or pulse).
const SVFX_OPT=(()=>{const q=k=>{let v=null;try{v=new URLSearchParams(location.search).get(k)}catch(e){}if(v==null)try{v=localStorage.getItem('s2d_'+k)}catch(e){}return v==='1'||v==='true'};
  return {reducedFlash:q('vfx_reduced_flash'),reducedMotion:q('vfx_reduced_motion')}})();
window.S2D_VFX=SVFX_OPT;
// Measured casting-hand points (logical px from the feet anchor, right-facing; costume sophetia_robes "anchors").
const SOPH_ANCHOR=()=>((typeof COSTUMES!=='undefined'&&COSTUMES.sophetia_robes&&COSTUMES.sophetia_robes.anchors)||{});
const sophPt=(name,dflt)=>{const a=SOPH_ANCHOR()[name]||dflt;return{x:p.x+p.face*a[0],y:sy(p.z,p.y)+a[1]}};
// transient visual events (impacts, bursts, shatters); cleared with the room's Arts state, never saved
let SVFX=[];
function sophVfx(k,x,z,y,o){if(HERO!=='sophetia'&&!(o&&o.any))return;SVFX.push({k,x,z,y,t:0,...(o||{})})}
function sophVfxClear(){SVFX=[]}
function sophVfxUpdate(dt){if(!SVFX.length)return;for(const v of SVFX)v.t+=dt;SVFX=SVFX.filter(v=>v.t<(v.T||.45))}
// kit animation frames: <prefix>_0.._n as packed by the kit (sophetia_fx im 25, sophetia_arts_fx im 26)
const SVFX_N={};
function svfxCount(pre){if(SVFX_N[pre]==null){let n=0;while(HENV.frames[pre+'_'+n])n++;SVFX_N[pre]=n}return SVFX_N[pre]}
function svfxFrame(pre,i){const n=svfxCount(pre);return n?pre+'_'+Math.max(0,Math.min(n-1,i)):null}
// draw a kit frame centred on (x, y) at s x its logical size; flip mirrors it; squash flattens it onto the floor plane
function svfxDraw(id,x,y,o){const f=id&&HF(id);if(!f)return false;const im=ENVIMG()[f.im||0];if(!im||!im.naturalWidth)return false;
  o=o||{};const s=o.s||1,r=f.res||1,w=f.w*s*(o.sx||1),h=f.h*s*(o.squash||1);ctx.save();ctx.globalAlpha*=o.a??1;if(o.add)ctx.globalCompositeOperation='lighter';
  ctx.translate(Math.round(x),Math.round(y));if(o.rot)ctx.rotate(o.rot);if(o.flip)ctx.scale(-1,1);
  const sm=ctx.imageSmoothingEnabled;ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
  ctx.drawImage(im,f.x,f.y,f.w*r,f.h*r,-w/2,-h*(o.oy??.5),w,h);ctx.imageSmoothingEnabled=sm;ctx.restore();return true}
// keep the effect atlases (and the beam pieces) fetched while Sophetia is in control: prefetch, never blocking
const SBEAMIM=AM.img('@asset:art/atlases/prototype/sophetia_beam_atlas.webp','level');
function sophPrefetch(){for(const q of KITS_12)if(q.k==='sophetia_fx'||q.k==='sophetia_arts_fx'){AM.want.add(q.a);const e=AM.E.get(q.a);if(e&&e.state==='idle')AM.request(e)}
  const b=AM.E.get(AM.key('@asset:art/atlases/prototype/sophetia_beam_atlas.webp'));if(b){AM.want.add(b.k);if(b.state==='idle')AM.request(b)}}
// hero sheets: lazy hero atlas + merged ability poses; scene gestures only when a pose step needs them
function sophSheets(){if(HERO!=='sophetia')return;ensureSheet('sophetia');ensureSheet('sophetia_arts');if(p.pose||p.act)ensureSheet('sophetia_scenes');sophPrefetch()}
// A frame slot an animation lists but the atlas does not hold (idle4-6, ring_cast0-3) resolves to the animation's entry
// for that slot (atlas_meta "slot_alias"): no duplicated cells, no new art.
function heroSlotAlias(m,out){if(!m||!m.slot_alias)return;for(const a in m.anims||{})m.anims[a].forEach((f,k)=>{const n=a+k;
  if(!m.names.includes(n)&&!Object.prototype.hasOwnProperty.call(out,n))Object.defineProperty(out,n,{get(){return out[f]},enumerable:false,configurable:true})})}
// --- hero frame selection helpers (drawHeroUnscaled): only for sheets that hold the frames, so other heroes are untouched
// Light Bolt (basic): prepare / gather during the wind-up, release on the shot, follow-through and recover in recovery.
function sophBasicPose(SS,a){const B=a.basic,key=artAnimKey(B);if(!key||!SS[key+'0'])return null;const w=B.cast_s||.1,tt=a.t;
  let i;if(tt<w)i=tt<w/2?1:2;else if(tt<w+.05)i=3;else i=(tt-w-.05)/Math.max(.05,(B.interval_s||.65)-w-.05)<.5?4:5;return key+i}
// weak physical fallback (powers off): windup, then shove (hits 1, 3) or swat (hit 2), then recover
function sophPhysicalPose(SS,a){if(!SS.physical_fallback0)return null;const ph=a.ph||'wind';
  return 'physical_fallback'+(ph==='wind'?1:ph==='act'?(a.n===1?3:2):4)}
// Arts by phase (atlas_meta art_timing "phase"): the source poses spread over wind-up / active / recovery instead of a
// fixed 12 fps; channels play the opening poses, then hold sustain/strain (slow, no flicker under reduced motion).
function sophArtPose(SS,key){const m=META[HERO]||{};if(m.art_timing!=='phase'||!key||!SS[key+'0'])return null;const n=frameCount(SS,key);
  if(p.channel){const c=p.channel;if(c.t<.25)return key+Math.min(n-1,Math.floor(c.t/.25*3));return key+Math.min(n-1,SVFX_OPT.reducedMotion?3:3+(Math.floor(c.t*3)%2))}
  const c=p.cast;if(!c)return null;const W=c.wind||.0001,A=c.act||0,R=c.rec||0,tt=c.t;let u;
  if(tt<W)u=tt/W*.5;else if(tt<W+A)u=.5+(tt-W)/Math.max(A,1e-4)*.17;else u=.67+(tt-W-A)/Math.max(R,1e-4)*.33;
  return key+Math.min(n-1,Math.floor(u*n))}
function sophDashPose(SS){if(!SS.dash0||!p.dash)return null;const T=p.dash.T0||.16;return 'dash'+(1+Math.min(3,Math.floor((1-p.dash.t/T)*4)))}
// --- effects drawn around the hero, before (rear) and after (front) the sorted actors
function sophRear(){if(HERO!=='sophetia')return;const sh=p.shield;if(sh&&sh.id==='sophetia_aegis')drawAegis(sh,.32)}
function drawAegis(sh,alpha){const age=sh.T0!=null?sh.T0-sh.t:9,X=p.x,Y=sy(p.z,p.y)-34;let i;
  if(age<.3)i=Math.floor(age/.3*3);else i=2;const fade=Math.min(1,sh.t/.35),br=SVFX_OPT.reducedMotion?1:.92+.08*Math.sin(t*2.2);
  svfxDraw(svfxFrame('fx_aegis_shell',i),X,Y,{s:.95,a:alpha*fade*br*(.55+.45*sh.hp/sh.max)})}
function sophFront(){const A=S.art;if(HERO!=='sophetia')return;
  // Aegis front layer, Mirror Ward surface, Stolen Light charge, casting glows
  const sh=p.shield;if(sh&&sh.id==='sophetia_aegis')drawAegis(sh,.62);
  if(p.reflect){const R=p.reflect,age=R.T0!=null?R.T0-R.t:9,i=age<.3?Math.floor(age/.3*3):2,hit=SVFX.find(v=>v.k==='mirror_reflect');
    const X=p.x+p.face*24,Y=sy(p.z,p.y)-38;svfxDraw(hit?(hit.t<.12?'fx_mirror_impact_0':'fx_mirror_reflect_0'):svfxFrame('fx_mirror_surface',i),X,Y,{s:.62,flip:p.face<0,a:Math.min(1,R.t/.3)})}
  const B=heroBuffs();if(B.stolen_light){const q=sophPt('onyx_hand',[16,-34]),pulse=SVFX_OPT.reducedMotion?.6:.5+.12*Math.sin(t*1.6);
    svfxDraw(svfxFrame('fx_onyx_ring_absorb',3),q.x,q.y,{s:.42,a:pulse})}
  if(p.atk&&p.atk.basic&&p.atk.basic.id==='sophetia_light_bolt'){const a=p.atk,w=a.basic.cast_s||.1,q=sophPt(a.t<w?'sun_ring_gather':'sun_ring_release',[19,-51]);
    const i=a.t<w?Math.floor(a.t/w*2):a.t<w+.06?2:3,al=a.t<w+.06?1:Math.max(0,1-(a.t-w-.06)/.25);svfxDraw(svfxFrame('fx_sun_ring_glow',i),q.x,q.y,{s:.5,flip:p.face<0,a:al*(SVFX_OPT.reducedFlash?.6:1)})}
  const c=p.cast;if(c&&c.a&&artAnimKey(c.a)==='onyx_absorb'){const tot=(c.wind||0)+(c.act||0)+(c.rec||0)||.5,q=sophPt('onyx_raise',[22,-51]);
    svfxDraw(svfxFrame('fx_onyx_ring_absorb',Math.floor(c.t/tot*6)),q.x,q.y,{s:.7})}
  if(c&&c.a&&c.a.id==='sophetia_crystalline_spears'&&c.t<(c.wind||.2)){const q=sophPt('spear_hands',[32,-51]);svfxDraw(svfxFrame('fx_crystal_spear_form',Math.floor(c.t/(c.wind||.2)*4)),q.x,q.y,{s:.6,flip:p.face<0})}}
// projectile sprites (Light Bolt, Crystal Spears) and reflected shots; false = keep the engine's own drawing
function sophShot(s){const Y=sy(s.z,s.y),ang=Math.atan2(s.vz,s.vx);
  if(s.id==='sophetia_light_bolt')return svfxDraw(svfxFrame('fx_light_bolt',SVFX_OPT.reducedMotion?2:1+Math.floor((s.t||0)*16)%3),s.x,Y,{s:.72,rot:ang});
  if(s.id==='sophetia_crystalline_spears')return svfxDraw(svfxFrame('fx_crystal_spear',SVFX_OPT.reducedMotion?1:Math.floor((s.t||0)*14)%4),s.x,Y,{s:.62,rot:ang});
  if(s.reflected&&HERO==='sophetia'){ctx.save();ctx.strokeStyle='rgba(255,236,176,.55)';ctx.lineWidth=3;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(s.x,Y);ctx.lineTo(s.x-s.vx*.05,Y-s.vz*.05);ctx.stroke();
    ctx.strokeStyle='rgba(255,252,236,.9)';ctx.lineWidth=1;ctx.stroke();ctx.restore();return false}
  return false}
// world effects on the floor plane: Sanctuary seal, Eclipse dome, prism beads + vector rays
function sophField(f){if(f.id==='sophetia_sanctuary'){const age=f.T-f.t,Y=sy(f.z,0),s=2*f.r/((HF('fx_sanctuary_runes_0')||{w:120}).w*.9);
    let i=age<.45?Math.floor(age/.45*3):f.t<.4?5:3;const fade=f.t<.4?f.t/.4:1;
    svfxDraw(svfxFrame('fx_sanctuary_runes',i),f.x,Y,{s,squash:ART.depth_scale,a:.85*fade});
    if(age>=.45&&f.t>=.4){const pul=SVFX_OPT.reducedMotion?.22:.18+.06*Math.sin(t*1.4);svfxDraw(svfxFrame('fx_sanctuary_runes',4),f.x,Y,{s:s*.75,oy:.82,a:pul})}return true}
  if(f.id==='sophetia_eclipse'){const age=f.T-f.t,Y=sy(f.z,0),s=2*f.r/((HF('fx_eclipse_dome_0')||{w:120}).w*.85);
    const i=age<.25?0:age<.5?1:age<.8?2:f.t<.35?5:f.t<.7?4:3,fade=f.t<.35?f.t/.35:1;svfxDraw(svfxFrame('fx_eclipse_dome',i),f.x,Y,{s,squash:ART.depth_scale*1.1,a:.9*fade});return true}
  return false}
function sophPrism(P){const age=P.age||0,fade=Math.min(1,P.t/.3),rm=SVFX_OPT.reducedMotion;ctx.save();ctx.globalAlpha=.9*fade;ctx.lineCap='round';
  // rays follow the gameplay segments (every bead pair); continuous strokes from bead centre to bead centre
  for(let i=0;i<P.beads.length;i++)for(let j=i+1;j<P.beads.length;j++){const a=P.beads[i],b=P.beads[j],x0=a.x,y0=sy(a.z,24),x1=b.x,y1=sy(b.z,24);
    ctx.strokeStyle='rgba(255,206,120,.28)';ctx.lineWidth=7;ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.stroke();
    ctx.strokeStyle='rgba(255,250,232,.92)';ctx.lineWidth=1.6;ctx.stroke();
    if(!SVFX_OPT.reducedFlash){const g=ctx.createLinearGradient(x0,y0,x1,y1),ph=rm?0:(age*.35)%1;g.addColorStop(0,'rgba(255,140,170,0)');g.addColorStop(Math.max(0,ph-.1),'rgba(150,200,255,0)');
      g.addColorStop(ph,'rgba(180,220,255,.22)');g.addColorStop(Math.min(1,ph+.1),'rgba(255,190,140,0)');g.addColorStop(1,'rgba(255,140,170,0)');ctx.strokeStyle=g;ctx.lineWidth=3.5;ctx.stroke()}}
  ctx.restore();
  for(const b of P.beads){svfxDraw(svfxFrame('fx_prism_bead',rm?2:Math.floor(age*6)%4),b.x,sy(b.z,24),{s:.32,a:fade});
    if(age<.3&&!SVFX_OPT.reducedFlash)svfxDraw(svfxFrame('fx_prism_burst',Math.floor(age/.3*4)),b.x,sy(b.z,24),{s:.55})}}
// Light Lance / Focused Ray: the approved modular beam (emitter, tiled body, end cap). Length and angle come from the
// gameplay beam's endpoints; the cap shows a hit only where the gameplay scan stopped on a solid (b.contact).
const SBEAM_SCALE=.115;   // logical px per beam source px (body about 16 px thick); presentation choice, see the report
function sophBeam(b,state,progress){const F=SBEAM.frames;if(!F||!SBEAMIM.naturalWidth)return false;const s=SBEAM_SCALE,q=sophPt('beam_emitter',[31,-52]);
  const ox=q.x,oy=q.y,tx=b.x1,ty=sy(b.z1,0)+(oy-sy(p.z,p.y)),dx=tx-ox,dy=ty-oy,len=Math.hypot(dx,dy)*Math.max(0,Math.min(1,progress)),ang=Math.atan2(dy,dx);
  const dr=(f,x,y,sx,sy_)=>ctx.drawImage(SBEAMIM,f.x,f.y,f.w,f.h,x-f.ax*sx,y-f.ay*sy_,f.w*sx,f.h*sy_);
  ctx.save();ctx.translate(ox,oy);ctx.rotate(ang);const sm=ctx.imageSmoothingEnabled;ctx.imageSmoothingEnabled=true;
  if(state!=='charge'&&len>0){const cap=F[state==='release'?'dissipate':b.contact&&progress>=1?(state==='fire'?'impact':'impact_sustain'):'tip'];
    const csx=Math.min(s,len/Math.max(1,cap.ax)),capStart=len-cap.ax*csx,bodyEnd=Math.min(len,capStart+24*csx),per=F.body.w*s;
    const ph=SVFX_OPT.reducedMotion?0:((t*140*s%per)+per)%per;
    if(bodyEnd>0){ctx.save();ctx.beginPath();ctx.rect(0,-F.body.ay*s,bodyEnd,F.body.h*s);ctx.clip();for(let x=ph-per;x<bodyEnd;x+=per)dr(F.body,x,0,s,s);ctx.restore()}
    dr(cap,len,0,csx,s)}
  dr(F[state==='charge'?'emitter_charge':'emitter_idle'],0,0,s,s);ctx.imageSmoothingEnabled=sm;ctx.restore();return true}
function sophBeams(){const A=S.art;if(HERO!=='sophetia')return false;const C=p.channel,last=C&&C.lastBeam;let drew=false;
  if(C&&C.a&&C.a.beam&&last){ctx.save();ctx.globalAlpha=SVFX_OPT.reducedFlash?.8:1;drew=sophBeam(last,'sustain',Math.min(1,C.t/.12));ctx.restore()}
  if(A)for(const b of A.beams){if(C&&b===last)continue;const age=.12-b.t;ctx.save();ctx.globalAlpha=b.t<.05?b.t/.05:1;
    if(sophBeam(b,b.t<.05?'release':'fire',Math.min(1,age/.04)))drew=true;ctx.restore()}
  if(p.cast&&p.cast.a&&p.cast.a.beam&&p.cast.ph==='wind'){const q=sophPt('beam_emitter',[31,-52]),F=SBEAM.frames;
    if(F&&SBEAMIM.naturalWidth){const f=F.emitter_charge,s=SBEAM_SCALE;ctx.drawImage(SBEAMIM,f.x,f.y,f.w,f.h,q.x-f.ax*s,q.y-f.ay*s,f.w*s,f.h*s)}}
  return drew}
// transient impacts and bursts; unraveled targets
function sophEvents(){for(const v of SVFX){const Y=sy(v.z,v.y);
    if(v.k==='light_bolt_impact')svfxDraw(svfxFrame('fx_light_bolt_impact',Math.floor(v.t/.3*4)),v.x,Y,{s:.6,a:SVFX_OPT.reducedFlash?.5:1});
    else if(v.k==='spear_impact')svfxDraw(svfxFrame('fx_crystal_spear_impact',Math.floor(v.t/.3*4)),v.x,Y,{s:.5,a:SVFX_OPT.reducedFlash?.5:1});
    else if(v.k==='dispel_burst')svfxDraw(svfxFrame('fx_dispel_burst',Math.floor(v.t/.4*4)),v.x,Y,{s:.75,add:!SVFX_OPT.reducedFlash,a:SVFX_OPT.reducedFlash?.6:.9});
    else if(v.k==='aegis_hit')svfxDraw('fx_aegis_impact_0',p.x,sy(p.z,p.y)-34,{s:.95,a:(1-v.t/.2)*(SVFX_OPT.reducedFlash?.4:.8)});
    else if(v.k==='aegis_shatter')svfxDraw(svfxFrame('fx_ward_shatter',Math.floor(v.t/.45*2)),v.x,Y,{s:.95,a:1-v.t/.45})}
  for(const e of room.enemies||[])if(e.vuln&&!e.dead&&HERO==='sophetia')svfxDraw(svfxFrame('fx_unraveled_vulnerability',SVFX_OPT.reducedMotion?0:Math.floor(t*6)%4),e.x,sy(e.z,e.y)-40,{s:.5,add:true,a:.85})}
// Phantasmal Double: Sophetia's own current frame at the decoy position, translucent and cool-shifted (no baked duplicate)
function sophDecoy(d){if(HERO!=='sophetia'||!SPR.sophetia?.idle0)return false;const sv={x:p.x,z:p.z},sa=ctx.globalAlpha;ctx.save();
  ctx.globalAlpha=SVFX_OPT.reducedMotion?.42:.38+.06*Math.sin(t*3+d.ox);ctx.filter='brightness(1.25) saturate(.55) hue-rotate(-12deg)';p.x=d.x;p.z=d.z;
  try{drawHeroUnscaled()}finally{p.x=sv.x;p.z=sv.z;ctx.restore();ctx.globalAlpha=sa}return true}
// impact of a Light Bolt / Crystal Spear (on an enemy or a solid): a short visual burst at the contact point
function sophShotImpact(s){if(s.id==='sophetia_light_bolt')sophVfx('light_bolt_impact',s.x,s.z,s.y,{T:.3});else if(s.id==='sophetia_crystalline_spears')sophVfx('spear_impact',s.x,s.z,s.y,{T:.3})}
