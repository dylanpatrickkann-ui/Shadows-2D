// LightFX: dynamic lighting and atmosphere (2026-12-16). Rules and format: design/rules/room-lighting.md.
// Inlined into the engine's scope by tools/build_prototype.py at its /*@include*/ marker, after the room-lighting core
// (roomLight, lightOn, lightFlicker, lcv/lctx). Uses the engine's globals (room, V, ctx, t, p, sy, w2s, ...).
//
// Two application models, chosen per room by the data:
//  - screen (rooms without "influence", every room authored before 2026-12-16): one light map multiplied over the whole
//    world pass after it is drawn. Unchanged, except that the map gains gradients, shapes, pulses, negative lights,
//    attached lights and caching.
//  - layered ("influence" present): the light map is multiplied over the BACKGROUND only, at influence.background
//    (0 = painted plates with baked light stay as painted). Characters and props are lit one by one: each is sampled at
//    its position (same ambient, lights and falloff as the map) and drawn through a tinted copy of its frame
//    (multiply; a capped screen lift where lights exceed full brightness). Copies are cached by frame and quantised tint.
// After the world pass (both models): zones (desaturate / darken / tint / suppress), emissive glow (selective bloom),
// atmosphere (dust that brightens inside light, embers, light shafts, a gradient). Haze and contact shadows are drawn
// with the background. Everything is cosmetic: no collision, flags, saves or simulation change.
const LFX={fresh:0,   // the first frames of a room build all their tints (up to 60 ms): nobody shows unlit for a moment
  spent:0,budget:4,last:new Map(),q:'high',stats:{lights:0,culled:0,tinted:0,built:0,zones:0,parts:0,ms:0},ov:{},tw:[],ver:0,mapKey:null,tint:null,
  cache:new Map(),cacheBytes:0,ids:new WeakMap(),nid:1,parts:null,dlgTree:null,dlgOn:null,glow:{},soft:{},beam:null};
LFX.q=(()=>{const ok=v=>v==='off'||v==='low'||v==='high';let v=null;
  try{v=new URLSearchParams(location.search).get('lighting')}catch(e){}
  if(!ok(v))v=window.S2D_LIGHT_QUALITY;if(!ok(v))try{v=localStorage.getItem('s2d_light_quality')}catch(e){}
  return ok(v)?v:'high'})();
const LQ=()=>LFX.q==='off'?0:LFX.q==='low'?1:2;
function lfxSetQuality(q){if(q!=='off'&&q!=='low'&&q!=='high')return;LFX.q=q;try{localStorage.setItem('s2d_light_quality',q)}catch(e){}
  LSCALE=q==='high'?4:8;LFX.mapKey=null;lfxCacheClear();LFX.parts=null}
const lfxClamp=(v,a,b)=>v<a?a:v>b?b:v;
const lfxMix=(a,b,u)=>Array.isArray(a)?a.map((x,i)=>x+(b[i]-x)*u):a+(b-a)*u;
const lfxEase=(e,u)=>e==='linear'?u:e==='in'?u*u:e==='out'?1-(1-u)*(1-u):u*u*(3-2*u);
const lfxRgb=c=>'rgb('+c.map(v=>Math.round(255*lfxClamp(v,0,1)))+')';
const lfxRgba=(c,a)=>'rgba('+c.map(v=>Math.round(255*lfxClamp(v,0,1)))+','+lfxClamp(a,0,1).toFixed(3)+')';
function lfxPulse(P,time=t){if(!P)return 1;const per=Math.max(.05,P.period??2),a=lfxClamp(P.amount??.3,0,1),ph=time*2*Math.PI/per+(P.phase||0);
  const w=P.wave==='square'?(Math.sin(ph)>=0?1:-1):Math.sin(ph);return 1-a*(.5+.5*w)}

// ---------- parsing (called from roomLight) ----------
const lfxAff=a=>({background:a?.background??1,characters:a?.characters??1,props:a?.props??a?.characters??1});
// position of a light / emissive / zone: a prop (offset "at"), an authored point, or an entity ("attach")
function lfxPlace(s,R){const P=s.prop?R.props.find(q=>q.id===s.prop):null,o=s.at||{};
  if(s.attach)return{attach:s.attach,ox:(o.x||0)*K,oh:(o.h||0)*K,x:0,z:0,h:0};
  const jxp=(P?P.jxp:0)+(o.x||0),jyp=(P?P.jyp:0)+(o.y||0),tb=P&&P.top?propBase(P,R):null;
  return{x:tb?tb.x+(o.x||0)*K:jx(jxp),z:tb?0:jz(jyp),h:tb?FT-(tb.y-(o.h||0)*K):(o.h||0)*K}}
function lfxParse(c,R,cfg){
  for(let i=0;i<cfg.sources.length;i++){const s=(c.sources||[])[i],L=cfg.sources[i];
    if(s.attach)Object.assign(L,lfxPlace(s,R));
    L.shape=s.shape||(s.direction!=null?'cone':'radial');L.dir=(s.direction??90)*Math.PI/180;L.cone=(s.angle??70)*Math.PI/180;
    L.pulse=s.pulse||null;L.aff=lfxAff(s.affects);L.neg=!!s.negative;L.base=s.enabled===false?0:1;L.anim=!!(L.flicker||L.pulse||L.attach)}
  cfg.ai=c.ambient_intensity??1;
  cfg.grad=c.gradient?{top:hexRgb(c.gradient.top||'#ffffff'),bottom:hexRgb(c.gradient.bottom||'#ffffff'),from:c.gradient.from??0,to:c.gradient.to??1}:null;
  if(c.influence){cfg.layered=true;cfg.softEdges=!!c.soft_edges;cfg.inf={background:c.influence.background??1,characters:c.influence.characters??1,props:c.influence.props??(c.influence.characters??1),
    foreground:c.influence.foreground??(c.influence.background??1)}}
  const sh=c.shadows;cfg.shadows=sh?{opacity:sh.opacity??.48,width:sh.width??1,depth:sh.depth??.3,softness:sh.softness??.55,color:hexRgb(sh.color||'#000000'),
    dir:sh.direction||'none',len:sh.length??.35,props:(sh.props||[]).map(q=>({...q}))}:null;
  cfg.emissive=(c.emissive||[]).map(e=>({id:e.id,...lfxPlace(e,R),col:hexRgb(e.color||'#ffffff'),i:e.intensity??1,r:(e.radius??10)*K,core:e.core??.35,
    pulse:e.pulse||null,flicker:e.flicker||null,on_if:e.on_if||null,base:e.enabled===false?0:1,depth:e.depth||'front'}));
  cfg.zones=(c.zones||[]).map(z=>({id:z.id,...(z.global?{global:true,x:0,z:0,h:0}:lfxPlace(z,R)),r:(z.radius??80)*K,aspect:z.aspect??.6,
    desaturate:z.desaturate||0,darken:z.darken||0,tint:z.tint?hexRgb(z.tint):null,tint_amount:z.tint_amount??.35,mode:z.mode==='hue'?'hue':'color',wash:z.wash||0,wash_color:hexRgb(z.wash_color||'#c8ccd4'),
    pulse:z.pulse||null,on_if:z.on_if||null,base:z.enabled===false?0:1}));
  const A=c.atmosphere||{};
  cfg.atmo={haze:A.haze?{col:hexRgb(A.haze.color||'#b8c0cc'),far:A.haze.far??.25,near:A.haze.near??0,top:A.haze.top??(A.haze.far??.25)}:null,
    dust:A.dust?{n:A.dust.count??40,col:hexRgb(A.dust.color||'#fff4dc'),size:A.dust.size??1.4,speed:A.dust.speed??6,alpha:A.dust.alpha??.55,lit:A.dust.lit!==false,
      area:A.dust.area?(()=>{const a=A.dust.area,z=jz(a.y??190),y0=sy(z,(a.h1??120)*K),y1=sy(z,(a.h0??0)*K);return{x:jx(a.x),y:y0,w:jx(a.w),h:Math.max(1,y1-y0)}})():null}:null,
    embers:(A.embers||[]).map(e=>({...lfxPlace(e,R),rate:e.rate??6,col:hexRgb(e.color||'#ffb04a'),rise:(e.rise??40)*K,spread:(e.spread??10)*K,life:e.life??1.6,size:e.size??1.2,kind:e.kind||'ember',on_if:e.on_if||null})),
    shafts:(A.shafts||[]).map(s=>({...lfxPlace(s,R),w:(s.width??40)*K,len:(s.length??260)*K,ang:(s.angle??15)*Math.PI/180,col:hexRgb(s.color||'#fff1d0'),a:s.alpha??.18,sway:s.sway??.25,on_if:s.on_if||null})),
    bloom:A.bloom?.amount??1,gradient:A.gradient?{top:hexRgb(A.gradient.top||'#000000'),ta:A.gradient.top_alpha??0,bottom:hexRgb(A.gradient.bottom||'#000000'),ba:A.gradient.bottom_alpha??0}:null};
  cfg.presets=c.presets||{};cfg.during=c.during_dialogue||null;
  cfg.anim=cfg.sources.some(L=>L.anim);cfg._lfx=1;return cfg}

// ---------- overrides and transitions (effect / script / dialogue / cinematic "lighting") ----------
// A path names one value: ambient, ambient_intensity, gradient.top|bottom, light.<id>.on|intensity|color|radius,
// zone.<id>.on|desaturate|darken|tint_amount, emissive.<id>.on|intensity|color. LFX.ov holds the current value of every
// overridden path with its scope (room, dialogue, cinematic); LFX.tw the running tweens. Room change clears both.
const lfxFind=(arr,id)=>(arr||[]).find(q=>q.id===id);
function lfxBase(path){const C=room.lightCfg;if(!C)return null;const[a,id,k]=path.split('.');
  if(a==='ambient')return PRES.ambient||C.ambient;if(a==='ambient_intensity')return C.ai;
  if(a==='gradient')return C.grad?C.grad[id]:[1,1,1];
  if(a==='influence')return C.inf?C.inf[id]:null;
  const o=lfxFind(a==='light'?C.sources:a==='zone'?C.zones:C.emissive,id);if(!o)return null;
  if(k==='on')return a==='light'?(lightOn(o)?o.base:0):(o.base&&(!o.on_if||cond(o.on_if))?1:0);
  return {intensity:o.i,color:o.col??o.tint,radius:o.r/K,desaturate:o.desaturate,darken:o.darken,tint_amount:o.tint_amount,wash:o.wash}[k]??null}
function lfxGet(path,base){const o=LFX.ov[path];return o?o.v:base}
function lfxTarget(path,to,dur,ease,scope){const from=lfxGet(path,lfxBase(path));if(from==null||to==null)return;
  LFX.tw=LFX.tw.filter(w=>w.path!==path);
  if(!(dur>0)){LFX.ov[path]={v:to,scope};LFX.ver++;return}
  LFX.ov[path]={v:from,scope};LFX.tw.push({path,from,to,d:dur,t:0,ease,scope})}
function lfxTargets(o,scope,dur,ease){const C=room.lightCfg;if(!C||!o)return;
  const col=v=>typeof v==='string'?hexRgb(v):v;
  if(o.ambient)lfxTarget('ambient',col(o.ambient),dur,ease,scope);
  if(o.ambient_intensity!=null)lfxTarget('ambient_intensity',+o.ambient_intensity,dur,ease,scope);
  if(o.influence&&C.inf)for(const k in o.influence)lfxTarget('influence.'+k,+o.influence[k],dur,ease,scope);
  if(o.gradient){if(o.gradient.top)lfxTarget('gradient.top',col(o.gradient.top),dur,ease,scope);if(o.gradient.bottom)lfxTarget('gradient.bottom',col(o.gradient.bottom),dur,ease,scope)}
  const one=(kind,id,v)=>{if(!v)return;
    if(v.on!=null)lfxTarget(kind+'.'+id+'.on',v.on?1:0,dur,ease,scope);
    for(const k of ['intensity','radius','desaturate','darken','tint_amount','wash'])if(v[k]!=null)lfxTarget(kind+'.'+id+'.'+k,+v[k],dur,ease,scope);
    if(v.color)lfxTarget(kind+'.'+id+'.color',col(v.color),dur,ease,scope)};
  for(const[kind,key]of[['light','lights'],['zone','zones'],['emissive','emissives']])for(const id in (o[key]||{}))one(kind,id,o[key][id]);
  if(o.light)one('light',o.light,o);if(o.zone)one('zone',o.zone,o);if(o.emissive)one('emissive',o.emissive,o)}
function lfxApply(v,scope='room'){const C=room&&room.lightCfg;if(!C||!v){if(v)lfxDiag('no_lighting',{room:rk});return}
  const dur=v.t??v.duration??.8,ease=v.ease||'smooth';
  if(v.reset){lfxReset(v.reset===true?null:v.reset,dur,ease);return}
  if(v.preset){const P=C.presets[v.preset];if(!P){lfxDiag('preset_missing',{room:rk,preset:v.preset});return}lfxTargets(P,scope,dur,ease)}
  lfxTargets(v,scope,dur,ease)}
// back to the room's authored values (all scopes, or one), as a transition unless dur is 0
function lfxReset(scope,dur=0,ease='smooth'){for(const path of Object.keys(LFX.ov)){const o=LFX.ov[path];if(scope&&o.scope!==scope)continue;
    const base=lfxBase(path);if(!(dur>0)||base==null){delete LFX.ov[path];LFX.tw=LFX.tw.filter(w=>w.path!==path);continue}
    LFX.tw=LFX.tw.filter(w=>w.path!==path);LFX.tw.push({path,from:o.v,to:base,d:dur,t:0,ease,scope:o.scope,del:true})}LFX.ver++}
function lfxRoomEnter(){LFX.fresh=2;LFX.ov={};LFX.tw=[];LFX.ver++;LFX.mapKey=null;LFX.parts=null;LFX.dlgOn=null}
function lfxDiag(code,o){try{console.warn('[lighting] '+code+' '+JSON.stringify(o||{}))}catch(e){}}
function lfxUpdate(dt){const C=room&&room.lightCfg;if(!C)return;
  if(C.during){const tr=dlg.length?LFX.dlgTree:null,want=tr?(C.during[tr]||C.during[String(tr).replace(/^dlg_/,'')]||C.during['*']||null):null,key=want?tr:null;   // tree ids are 'dlg_<dialogue id>' at run time
    if(key!==LFX.dlgOn){LFX.dlgOn=key;if(want)lfxApply({...(typeof want==='string'?{preset:want}:want)},'dialogue');else lfxReset('dialogue',(C.during.release_t??1));}}
  if(!LFX.tw.length)return;
  for(const w of LFX.tw){w.t=Math.min(w.d,w.t+dt);const u=lfxEase(w.ease,w.t/w.d);LFX.ov[w.path]={v:lfxMix(w.from,w.to,u),scope:w.scope};if(w.t>=w.d&&w.del)delete LFX.ov[w.path]}
  LFX.tw=LFX.tw.filter(w=>w.t<w.d);LFX.ver++}

// ---------- effective values ----------
function lfxEntity(ref){if(!ref)return null;if(ref==='hero')return{x:p.x,z:p.z,y:p.y||0};const[k,id]=ref.split(':');
  if(k==='npc'){const n=npcsHere().find(q=>q.id===id);return n&&!n.hidden&&!n.cineHid?{x:n.x,z:n.z,y:n.y||0}:null}
  if(k==='enemy'){const e=(room.enemies||[]).find(q=>q.id===id&&!q.dead);return e?{x:e.x,z:e.z,y:e.y||0}:null}
  if(k==='prop'){const P=(room.props||[]).find(q=>q.id===id);return P&&!P.hid?{x:P.cx,z:P.zf,y:P.elev||0}:null}
  return null}
// world-space point (x, screen-plane y) of a placed thing; null when its entity is gone
function lfxXY(L){if(L.attach){const e=lfxEntity(L.attach);return e?{x:e.x+L.ox,y:sy(e.z,e.y+L.oh)}:null}return{x:L.x,y:sy(L.z,L.h)}}
function lfxSrc(L){const id='light.'+L.id+'.',w=lfxGet(id+'on',lightOn(L)?L.base:0);
  return{w,i:lfxGet(id+'intensity',L.i)*lightFlicker(L)*lfxPulse(L.pulse),col:lfxGet(id+'color',L.col),r:lfxGet(id+'radius',L.r/K)*K}}
function lfxAmbient(){const C=room.lightCfg,a=lfxGet('ambient',PRES.ambient||C.ambient),ai=lfxGet('ambient_intensity',C.ai);return a.map(v=>v*ai)}
function lfxGradAt(y){const C=room.lightCfg;if(!C.grad)return null;const b=V.cfg?V.cfg.b:{y0:0,y1:H},y0=b.y0+(b.y1-b.y0)*C.grad.from,y1=b.y0+(b.y1-b.y0)*C.grad.to,u=lfxClamp((y-y0)/Math.max(1,y1-y0),0,1);
  return lfxMix(lfxGet('gradient.top',C.grad.top),lfxGet('gradient.bottom',C.grad.bottom),u)}
function lfxFall(L,d){return L.fall==='linear'?1-d:(1-d*d)*(1-d*d)}
// how much of one light reaches a world point (0..1), with its shape
function lfxReach(L,P,r,x,y){const dx=x-P.x,dy=(y-P.y)/(L.aspect||1),d=Math.hypot(dx,dy)/r;if(d>=1)return 0;let f=lfxFall(L,d);
  if(L.shape==='cone'&&d>1e-3){let a=Math.atan2(dy,dx)-L.dir;a=Math.atan2(Math.sin(a),Math.cos(a));const h=L.cone/2,e=Math.abs(a);f*=e<h*.8?1:e>h?0:1-(e-h*.8)/(h*.2)}
  return f}
// light reaching a character or prop: ambient (with gradient) + sources, negative lights subtract (multiply)
function lfxSample(x,y,kind){const C=lfxNorm(room.lightCfg),amb=lfxAmbient(),g=lfxGradAt(y),out=g?amb.map((v,i)=>v*g[i]):amb.slice();let neg=1;
  for(const L of C.sources){const s=lfxSrc(L);if(s.w<=0||s.r<=0)continue;const P=lfxXY(L);if(!P)continue;const f=lfxReach(L,P,s.r,x,y);if(f<=0)continue;
    const k=s.w*s.i*f*(L.aff[kind]??1);if(L.neg)neg*=1-lfxClamp(k,0,1);else for(let i=0;i<3;i++)out[i]+=s.col[i]*k}
  return out.map(v=>v*neg)}

// ---------- light map ----------
// Built at 1/LSCALE of the viewport (4 high, 8 low). Rebuilt only when the camera, an override or an animated light
// changes (LFX.mapKey). kind 'bg' scales every source by its affects.background (layered rooms).
function lfxBuildMap(kind){const C=lfxNorm(room.lightCfg),w=Math.ceil(V.vw/LSCALE),h=Math.ceil(V.vh/LSCALE);
  const key=[kind,w,h,V.ox,V.oy,V.zoom,V.vx,V.vy,LFX.ver,PRES.ambient,JSON.stringify(PRES.lights),C.sources.map(L=>(lightOn(L)?1:0)+','+L.x+','+L.z+','+L.h+','+L.r+','+L.i+','+L.col).join(';'),C.ambient.join(),C.ai,C.anim?t:0,LSCALE].join('|');   // flags (on_if) and edited values included
  if(key===LFX.mapKey&&lcv.width===w&&lcv.height===h)return lcv;LFX.mapKey=key;LFX.stats.maps=(LFX.stats.maps||0)+1;
  if(lcv.width!==w||lcv.height!==h){lcv.width=w;lcv.height=h}
  lctx.setTransform(1,0,0,1,0,0);lctx.globalCompositeOperation='source-over';const amb=lfxAmbient();
  if(C.grad){const b=V.cfg?V.cfg.b:{y0:0,y1:H},y0=w2s(0,b.y0+(b.y1-b.y0)*C.grad.from).y,y1=w2s(0,b.y0+(b.y1-b.y0)*C.grad.to).y,g=lctx.createLinearGradient(0,(y0-V.vy)/LSCALE,0,(y1-V.vy)/LSCALE);
    const top=lfxGet('gradient.top',C.grad.top),bot=lfxGet('gradient.bottom',C.grad.bottom);g.addColorStop(0,lfxRgb(amb.map((v,i)=>v*top[i])));g.addColorStop(1,lfxRgb(amb.map((v,i)=>v*bot[i])));lctx.fillStyle=g}
  else lctx.fillStyle=lfxRgb(amb);
  lctx.fillRect(0,0,w,h);let n=0,cul=0;const negs=[],rects=[];LFX.rects=rects;LFX.ambFill=C.grad?null:lfxRgb(amb);
  lctx.globalCompositeOperation='lighter';
  for(const L of C.sources){const s=lfxSrc(L);if(s.w<=0||s.r<=0)continue;const P=lfxXY(L);if(!P)continue;
    const sp=w2s(P.x,P.y),rr=s.r*V.zoom/LSCALE,cx=(sp.x-V.vx)/LSCALE,cy=(sp.y-V.vy)/LSCALE,ry=rr*(L.aspect||1);
    if(cx+rr<0||cx-rr>w||cy+ry<0||cy-ry>h){cul++;continue}   // offscreen: culled
    if(L.neg){negs.push([L,s,cx,cy,rr]);continue}
    const k=s.w*s.i*(kind==='bg'?L.aff.background:1);if(k<=0)continue;n++;rects.push([cx-rr-1,cy-ry-1,cx+rr+1,cy+ry+1]);
    lctx.save();lctx.translate(cx,cy);lctx.scale(1,L.aspect||1);
    if(L.shape==='cone'){lctx.beginPath();lctx.moveTo(0,0);lctx.arc(0,0,rr,L.dir-L.cone/2,L.dir+L.cone/2);lctx.closePath();lctx.clip()}
    const g=lctx.createRadialGradient(0,0,0,0,0,rr);
    for(let q=0;q<=8;q++){const u=q/8,f=lfxFall(L,u);g.addColorStop(u,lfxRgb(s.col.map(v=>Math.min(1,v*k*f))))}
    lctx.fillStyle=g;lctx.fillRect(-rr,-rr,2*rr,2*rr);lctx.restore()}
  // negative lights: pull the map toward black (suppression; Alex's shadow, the Mist eating lamplight)
  lctx.globalCompositeOperation='multiply';
  for(const[L,s,cx,cy,rr]of negs){const k=lfxClamp(s.w*s.i*(kind==='bg'?L.aff.background:1),0,1);if(k<=0)continue;n++;rects.push([cx-rr-1,cy-rr*(L.aspect||1)-1,cx+rr+1,cy+rr*(L.aspect||1)+1]);
    lctx.save();lctx.translate(cx,cy);lctx.scale(1,L.aspect||1);const g=lctx.createRadialGradient(0,0,0,0,0,rr);
    for(let q=0;q<=8;q++){const u=q/8,v=1-k*lfxFall(L,u);g.addColorStop(u,lfxRgb([v,v,v]))}
    lctx.fillStyle=g;lctx.fillRect(-rr,-rr,2*rr,2*rr);lctx.restore()}
  lctx.globalCompositeOperation='source-over';LFX.stats.lights=n;LFX.stats.culled=cul;return lcv}
function lfxMultiply(alpha){if(alpha<=0)return;const m=lfxBuildMap(room.lightCfg.layered?'bg':'all');
  ctx.save();ctx.setTransform(1,0,0,1,0,0);const[x,y,cw,ch]=lightRect();ctx.beginPath();ctx.rect(x,y,cw,ch);ctx.clip();
  ctx.globalCompositeOperation='multiply';ctx.globalAlpha=Math.min(1,alpha);lfxCompose(m);ctx.restore()}
// Multiply the light map over the view (caller sets clip, composite and alpha). Upscaling the whole low-resolution map
// with filtering is the expensive part (14 ms vs 3 ms for a flat fill, headless software raster, render scale 2): outside
// the lights' rectangles the map is the flat ambient colour, so that part is one plain fill and only the (merged) light
// rectangles are upscaled from the map. Rooms with an ambient gradient, or lights covering most of the view, upscale
// the whole map as before.
function lfxCompose(m){const w=m.width,h=m.height,full=()=>{ctx.imageSmoothingEnabled=true;ctx.drawImage(m,0,0,w,h,V.vx,V.vy,w*LSCALE,h*LSCALE)};
  if(LFX.forceFull||!LFX.ambFill||!LFX.rects)return full();
  const R=LFX.rects.map(r=>[Math.max(0,Math.floor(r[0])),Math.max(0,Math.floor(r[1])),Math.min(w,Math.ceil(r[2])),Math.min(h,Math.ceil(r[3]))]).filter(r=>r[2]>r[0]&&r[3]>r[1]);
  for(let merged=true;merged;){merged=false;for(let i=0;i<R.length&&!merged;i++)for(let j=i+1;j<R.length;j++){const a=R[i],b=R[j];
      if(a[0]<=b[2]&&b[0]<=a[2]&&a[1]<=b[3]&&b[1]<=a[3]){R[i]=[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[2],b[2]),Math.max(a[3],b[3])];R.splice(j,1);merged=true;break}}}
  if(R.reduce((s,r)=>s+(r[2]-r[0])*(r[3]-r[1]),0)>w*h*.6)return full();
  const X=v=>V.vx+v*LSCALE,Y=v=>V.vy+v*LSCALE;ctx.beginPath();ctx.rect(V.vx,V.vy,w*LSCALE,h*LSCALE);
  for(const r of R)ctx.rect(X(r[2]),Y(r[1]),-(r[2]-r[0])*LSCALE,(r[3]-r[1])*LSCALE);   // holes (opposite winding)
  ctx.fillStyle=LFX.ambFill;ctx.fill('evenodd');ctx.imageSmoothingEnabled=true;
  for(const r of R)ctx.drawImage(m,r[0],r[1],r[2]-r[0],r[3]-r[1],X(r[0]),Y(r[1]),(r[2]-r[0])*LSCALE,(r[3]-r[1])*LSCALE)}

// ---------- background stage: after the room's backdrop, before contact shadows and the depth-sorted entities ----------
function lfxBgStage(){const C=room.lightCfg;if(!C)return;const t0=performance.now();
  if(C.layered){const a=lfxGet('influence.background',C.inf.background);if(a>.02&&(LQ()>1||a>=.5))lfxMultiply(a)}   // low quality: weak background lighting skipped (a full-screen composite)
  if(C.atmo.haze&&LQ()>0)lfxHaze(C.atmo.haze);
  if(C.shadows&&LQ()>0)for(const q of C.shadows.props){const P=(room.props||[]).find(o=>o.id===q.prop);if(P&&!P.hid)lfxShadow(P.cx,P.zf,0,(q.w??30)/2,(q.d??8)/2,q.opacity??null,P.elev||0,'props')}
  LFX.stats.ms+=performance.now()-t0}
// depth haze: strongest at the back plane (and above it), fading toward the front of the floor
function lfxHaze(Z){const g=ctx.createLinearGradient(0,0,0,FT+D);g.addColorStop(0,lfxRgba(Z.col,Z.top));g.addColorStop(FT/(FT+D),lfxRgba(Z.col,Z.far));g.addColorStop(1,lfxRgba(Z.col,Z.near));
  ctx.save();ctx.fillStyle=g;const b=V.cfg?V.cfg.b:{x0:0,x1:Math.max(W,RW()),y0:0,y1:H};ctx.fillRect(b.x0,Math.min(0,b.y0),b.x1-b.x0,Math.max(H,b.y1)-Math.min(0,b.y0));ctx.restore()}

// ---------- contact shadows ----------
// Soft elliptical shadow at the feet: a cached radial sprite, flattened by floor perspective, fading and shrinking with
// height above the ground; with direction "lights" it leans away from the strongest nearby light. Returns false when the
// room does not use soft shadows (the caller then draws its own ellipse as before).
function lfxSoftSprite(soft,col){const k=Math.round(soft*10)+'|'+col;if(LFX.soft[k])return LFX.soft[k];const c=document.createElement('canvas');c.width=c.height=64;
  const g=c.getContext('2d'),gr=g.createRadialGradient(32,32,0,32,32,32),inner=lfxClamp(1-soft,0,.95);
  gr.addColorStop(0,col.replace('A','1'));gr.addColorStop(inner,col.replace('A','.85'));gr.addColorStop(1,col.replace('A','0'));g.fillStyle=gr;g.fillRect(0,0,64,64);return LFX.soft[k]=c}
function lfxShadow(x,z,groundY,rx,ry,alpha,elev,kind='characters'){const C=room&&room.lightCfg,S_=C&&C.shadows;if(!S_||LQ()===0)return false;
  const lift=Math.max(0,elev||0),a=(alpha??S_.opacity)*(1-Math.min(.8,lift/140)),wx=rx*S_.width*(1-Math.min(.5,lift/180));if(a<=.01)return true;
  let ox=0,stretch=1;
  if(S_.dir==='lights'){let best=0,bx=0;for(const L of C.sources){const s=lfxSrc(L);if(s.w<=0||L.neg)continue;const P=lfxXY(L);if(!P)continue;
      const f=lfxReach(L,P,s.r,x,sy(z,groundY))*s.w*s.i;if(f>best){best=f;bx=P.x}}
    if(best>.05){const d=Math.sign(x-bx)||1;ox=d*wx*S_.len*Math.min(1,best);stretch=1+S_.len*Math.min(1,best)}}
  const cy=sy(z,groundY),spr=lfxSoftSprite(S_.softness,'rgba('+S_.color.map(v=>Math.round(v*255))+',A)'),
    w=wx*2*stretch,h=Math.max(3,wx*2*S_.depth*(ry/Math.max(1,rx))/.29);   // flattened by the floor's perspective (depth: height/width of a 14x4 hero ellipse = .29)
  ctx.save();ctx.globalAlpha*=a;LFX.raw(spr,0,0,64,64,x+ox-w/2,cy-h/2,w,h);ctx.restore();return true}

// ---------- characters and props: per-entity tint (layered rooms) ----------
const LFX_Q=40;   // tint quantisation steps per channel (cache key): 2.5% steps, under visible banding on sprites, and flickering lamps do not rebuild every frame
function lfxTintFor(x,y,kind){const C=room.lightCfg;if(!C||!C.layered||LQ()===0)return null;const inf=lfxGet('influence.'+kind,C.inf[kind]??1);if(inf<=0)return null;
  const v=lfxSample(x,y,kind).map(c=>1+(c-1)*inf),q=c=>Math.round(lfxClamp(c,0,1)*LFX_Q)/LFX_Q,mul=v.map(q);
  const over=Math.min(.35,Math.max(0,(v[0]+v[1]+v[2])/3-1)),scr=over>.01?v.map(c=>Math.round(lfxClamp((c-1)*.5,0,.35)*LFX_Q)/LFX_Q):null;
  if(mul.every(c=>c>=1)&&!scr)return null;return{mul,scr,k:mul.join(',')+(scr?'+'+scr.join(','):'')}}
function lfxCacheClear(){LFX.cache.clear();LFX.cacheBytes=0;LFX.last.clear()}
function lfxImgId(im){let i=LFX.ids.get(im);if(!i){i=LFX.nid++;LFX.ids.set(im,i)}return i}
function lfxTinted(im,a,T){const ir=im.res||1;let sx,sy_,sw,sh,dx,dy,dw,dh;
  if(a.length===2){sx=0;sy_=0;sw=im.width;sh=im.height;dx=a[0];dy=a[1];dw=sw/ir;dh=sh/ir}
  else if(a.length===4){sx=0;sy_=0;sw=im.width;sh=im.height;[dx,dy,dw,dh]=a}else[sx,sy_,sw,sh,dx,dy,dw,dh]=a;
  if(!(sw>0&&sh>0)||sw*sh/((im.rs||1)**2)>1.5e6)return LFX.di(im,...a);   // backdrop-sized: lit by the map instead (a copy resampled for the render scale counts at 1x, so a room is lit alike at 1x and 2x)
  const src=lfxImgId(im)+'|'+sx+','+sy_+','+sw+','+sh,key=src+'|'+T.k;let c=LFX.cache.get(key);
  if(c){LFX.cache.delete(key);LFX.cache.set(key,c)}
  else if(LFX.spent>=LFX.budget){const o=LFX.last.get(src);LFX.stats.deferred=(LFX.stats.deferred||0)+1;if(o&&LFX.cache.has(o))c=LFX.cache.get(o);else return LFX.di(im,...a)}   // build budget spent: the frame's previous tint (or untinted) until the next frame
  else{const t0=performance.now();c=document.createElement('canvas');c.width=Math.max(1,Math.ceil(sw));c.height=Math.max(1,Math.ceil(sh));const g=c.getContext('2d');
    g.drawImage(im,sx,sy_,sw,sh,0,0,sw,sh);
    if(room.lightCfg.softEdges)for(let i=0;i<4;i++)g.drawImage(c,0,0);   // lighting.soft_edges (opt-in: it doubles the build cost of a tint): soft edges made solid first; 'multiply' over a half-clear pixel would mix in the light colour itself (pale fringe, chalky smoke); the last step restores the real alpha
    g.globalCompositeOperation='multiply';g.fillStyle=lfxRgb(T.mul);g.fillRect(0,0,c.width,c.height);
    if(T.scr){g.globalCompositeOperation='screen';g.fillStyle=lfxRgb(T.scr);g.fillRect(0,0,c.width,c.height)}
    g.globalCompositeOperation='destination-in';g.drawImage(im,sx,sy_,sw,sh,0,0,sw,sh);
    c.res=im.res;LFX.cache.set(key,c);LFX.cacheBytes+=c.width*c.height*4;LFX.stats.built++;LFX.spent+=performance.now()-t0;
    const max=(LQ()>1?APOL.tint_mb:APOL.tint_mb/2)*1048576;for(const[k2,c2]of LFX.cache){if(LFX.cacheBytes<=max)break;LFX.cache.delete(k2);LFX.cacheBytes-=c2.width*c2.height*4}}
  LFX.last.set(src,key);LFX.stats.tinted++;return LFX.di(c,0,0,sw,sh,dx,dy,dw,dh)}
// install the hook once: every image drawn while LFX.tint is set (one entity's turn in the depth-sorted pass) is tinted
LFX.di=ctx.drawImage;LFX.raw=(...a)=>LFX.di(...a);
ctx.drawImage=(im,...a)=>{const T=LFX.tint;return T&&im&&im.width>0?lfxTinted(im,a,T):LFX.di(im,...a)};
// the depth-sorted entity pass. Entries carry L:[x, world y, kind] (kind characters|props) when they can be lit.
function lfxDrawList(list){const C=room.lightCfg,on=C&&C.layered&&LQ()>0;if(!on){for(const d of list)d.f();return}
  for(const d of list){LFX.tint=d.L?lfxTintFor(d.L[0],d.L[1],d.L[2]):null;try{d.f()}finally{LFX.tint=null}}}
// foreground art (drawn after the entities) takes the ambient at the screen's centre, at influence.foreground
function lfxForeground(f){const C=room&&room.lightCfg;if(!C||!C.layered||LQ()===0)return f();const inf=C.inf.foreground;
  if(inf<=0)return f();const a=lfxAmbient(),q=c=>Math.round(lfxClamp(1+(c-1)*inf,0,1)*LFX_Q)/LFX_Q,mul=a.map(q);
  LFX.tint=mul.every(c=>c>=1)?null:{mul,scr:null,k:'fg'+mul.join(',')};try{return f()}finally{LFX.tint=null}}

// ---------- after the world pass: zones, emissive glow, atmosphere ----------
function lfxPost(){const C=room&&room.lightCfg;if(!C)return;const t0=performance.now(),q=LQ();
  if(q>0)lfxZones(C);lfxEmissive(C);if(q>0){lfxShafts(C);lfxParticles(C)}
  if(C.atmo.gradient&&q>0){const G=C.atmo.gradient;ctx.save();ctx.setTransform(1,0,0,1,0,0);const g=ctx.createLinearGradient(0,V.vy,0,V.vy+V.vh);
    g.addColorStop(0,lfxRgba(G.top,G.ta));g.addColorStop(1,lfxRgba(G.bottom,G.ba));ctx.fillStyle=g;const[x,y,w,h]=lightRect();ctx.fillRect(x,y,w,h);ctx.restore()}
  LFX.stats.ms+=performance.now()-t0}
// zones: screen-space colour operations inside a soft ellipse (or the whole view): desaturate (Evan's graphite magick,
// the Mist), darken (suppression), tint (unnatural colour). One composited fill per operation; offscreen zones skipped.
function lfxZoneW(Z){const id='zone.'+Z.id+'.';return lfxGet(id+'on',Z.base&&(!Z.on_if||cond(Z.on_if))?1:0)*lfxPulse(Z.pulse)}
function lfxZones(C){let n=0;for(const Z of C.zones){const w=lfxZoneW(Z);if(w<=.005)continue;const id='zone.'+Z.id+'.';
    const ops=[['saturation',lfxGet(id+'desaturate',Z.desaturate),[.5,.5,.5]],['multiply',lfxGet(id+'darken',Z.darken),[0,0,0]],[Z.mode,Z.tint?lfxGet(id+'tint_amount',Z.tint_amount):0,lfxGet(id+'color',Z.tint)],['source-over',lfxGet(id+'wash',Z.wash),Z.wash_color]];   // wash: a diffuse veil (the Mist: less contrast and visibility)
    let fill,cx,cy,rr;
    if(Z.global){ctx.save();ctx.setTransform(1,0,0,1,0,0);const[x,y,cw,ch]=lightRect();ctx.beginPath();ctx.rect(x,y,cw,ch);ctx.clip()}
    else{const P=lfxXY(Z);if(!P)continue;const s=w2s(P.x,P.y);rr=Z.r*V.zoom;cx=s.x;cy=s.y;if(cx+rr<V.vx||cx-rr>V.vx+V.vw||cy+rr*Z.aspect<V.vy||cy-rr*Z.aspect>V.vy+V.vh)continue;
      ctx.save();ctx.setTransform(1,0,0,1,0,0);const[x,y,cw,ch]=lightRect();ctx.beginPath();ctx.rect(x,y,cw,ch);ctx.clip();ctx.translate(cx,cy);ctx.scale(1,Z.aspect)}
    n++;
    for(const[op,amt,col]of ops){const a=lfxClamp(amt*w,0,1);if(a<=.003||!col)continue;ctx.globalCompositeOperation=op;
      if(Z.global){ctx.fillStyle=lfxRgba(col,a);ctx.fillRect(V.vx,V.vy,V.vw,V.vh)}
      else{const g=ctx.createRadialGradient(0,0,0,0,0,rr);g.addColorStop(0,lfxRgba(col,a));g.addColorStop(.55,lfxRgba(col,a*.75));g.addColorStop(1,lfxRgba(col,0));ctx.fillStyle=g;ctx.fillRect(-rr,-rr,2*rr,2*rr)}}
    ctx.restore()}LFX.stats.zones=n}
function lfxGlow(col,soft){const k=col+'|'+soft;if(LFX.glow[k])return LFX.glow[k];const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),gr=g.createRadialGradient(32,32,0,32,32,32);
  gr.addColorStop(0,'rgba('+col+',1)');gr.addColorStop(soft,'rgba('+col+',.45)');gr.addColorStop(1,'rgba('+col+',0)');g.fillStyle=gr;g.fillRect(0,0,64,64);return LFX.glow[k]=c}
// emissive surfaces: glow drawn additively after lighting so a lamp, sign or eye stays luminous in the dark. The
// legacy per-light "glow" is drawn here too. atmosphere.bloom.amount scales every glow (0 = none).
function lfxEmissive(C){const b=C.atmo.bloom;if(b<=0)return;ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalCompositeOperation='lighter';
  const dot=(P,col,r,a,core)=>{const s=w2s(P.x,P.y),R=r*V.zoom;if(s.x+R<V.vx||s.x-R>V.vx+V.vw||s.y+R<V.vy||s.y-R>V.vy+V.vh)return;
    ctx.globalAlpha=lfxClamp(a*b,0,1);LFX.raw(lfxGlow(col.map(v=>Math.round(15*lfxClamp(v,0,1))*17).join(','),core),0,0,64,64,s.x-R,s.y-R,2*R,2*R)};
  if(C.layered)for(const L of C.sources)if(L.glow>0&&!L.neg){   // screen-model rooms draw the per-light glow in applyLighting (unchanged)
    const s=lfxSrc(L);if(s.w<=0)continue;const P=lfxXY(L);if(P)dot(P,s.col,6,L.glow*s.w*lightFlicker(L)*lfxPulse(L.pulse),.3)}
  for(const E of C.emissive){const id='emissive.'+E.id+'.',w=lfxGet(id+'on',E.base&&(!E.on_if||cond(E.on_if))?1:0);if(w<=0)continue;const P=lfxXY(E);if(!P)continue;
    const i=lfxGet(id+'intensity',E.i)*w*lfxPulse(E.pulse)*(E.flicker?lightFlicker(E):1),col=lfxGet(id+'color',E.col);
    dot(P,col,E.r,i,E.core);if(LQ()>1)dot(P,col,E.r*2.6,i*.35,.15)}   // wide soft halo on high quality
  ctx.restore()}
// light shafts: soft additive beams (cached gradient), slowly breathing
function lfxBeam(){if(LFX.beam)return LFX.beam;const c=document.createElement('canvas');c.width=64;c.height=256;const g=c.getContext('2d');
  const v=g.createLinearGradient(0,0,0,256);v.addColorStop(0,'rgba(255,255,255,1)');v.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=v;g.fillRect(0,0,64,256);
  g.globalCompositeOperation='destination-in';const h=g.createLinearGradient(0,0,64,0);h.addColorStop(0,'rgba(0,0,0,0)');h.addColorStop(.5,'rgba(0,0,0,1)');h.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=h;g.fillRect(0,0,64,256);return LFX.beam=c}
function lfxShafts(C){if(!C.atmo.shafts.length)return;const B=lfxBeam();ctx.save();ctx.globalCompositeOperation='screen';
  for(const s of C.atmo.shafts){if(s.on_if&&!cond(s.on_if))continue;const P=lfxXY(s);if(!P)continue;const a=s.a*(1-s.sway*(.5+.5*Math.sin(t*.6+P.x*.01)));if(a<=0)continue;
    // tinted beam: colour fill through the cached alpha shape (one small scratch per colour)
    const k='beam|'+s.col.join(',');let T=LFX.glow[k];if(!T){T=document.createElement('canvas');T.width=64;T.height=256;const g=T.getContext('2d');g.drawImage(B,0,0);g.globalCompositeOperation='source-in';g.fillStyle=lfxRgb(s.col);g.fillRect(0,0,64,256);LFX.glow[k]=T}
    ctx.save();ctx.translate(P.x,P.y);ctx.rotate(s.ang);ctx.globalAlpha=a;LFX.raw(T,0,0,64,256,-s.w/2,0,s.w,s.len);ctx.restore()}
  ctx.restore()}
// particles: dust motes (brighter inside light), embers and sparks. World space, culled to the view, capped by quality.
function lfxParticles(C){const A=C.atmo;if(!A.dust&&!A.embers.length)return;const q=LQ(),R=LFX.parts&&LFX.parts.rk===rk?LFX.parts:(LFX.parts={rk,dust:[],emb:[],seed:1,acc:A.embers.map(()=>0),tl:t});
  const rnd=()=>{R.seed=(R.seed*16807)%2147483647;return R.seed/2147483647},dt=Math.max(0,Math.min(.1,t-R.tl));R.tl=t;
  const vx0=(V.vx-V.ox)/V.zoom,vx1=(V.vx+V.vw-V.ox)/V.zoom,vy0=(V.vy-V.oy)/V.zoom,vy1=(V.vy+V.vh-V.oy)/V.zoom;
  ctx.save();ctx.globalCompositeOperation='lighter';let n=0;
  if(A.dust){const D_=A.dust,want=Math.round(D_.n*(q>1?1:.5)),ar=D_.area||{x:vx0,y:vy0,w:vx1-vx0,h:vy1-vy0};
    while(R.dust.length<want)R.dust.push({x:ar.x+rnd()*ar.w,y:ar.y+rnd()*ar.h,ph:rnd()*6.28,s:.6+rnd()*.8});R.dust.length=want;
    const dotc=lfxGlow(D_.col.map(v=>Math.round(v*255)).join(','),.25);
    for(const m of R.dust){m.x+=Math.sin(t*.3+m.ph)*D_.speed*.4*dt+D_.speed*.15*dt;m.y+=Math.cos(t*.23+m.ph*1.7)*D_.speed*.3*dt;
      if(m.x>ar.x+ar.w)m.x-=ar.w;if(m.x<ar.x)m.x+=ar.w;if(m.y>ar.y+ar.h)m.y-=ar.h;if(m.y<ar.y)m.y+=ar.h;
      if(m.x<vx0||m.x>vx1||m.y<vy0||m.y>vy1)continue;
      const lum=D_.lit?Math.max(0,(lfxSample(m.x,m.y,'characters').reduce((a,b)=>a+b,0)/3)-.35)*1.4:1,al=D_.alpha*lum*(.6+.4*Math.sin(t*1.3+m.ph));if(al<=.02)continue;
      ctx.globalAlpha=lfxClamp(al,0,1);const r=D_.size*m.s;LFX.raw(dotc,0,0,64,64,m.x-r*2,m.y-r*2,r*4,r*4);n++}}
  A.embers.forEach((E,i)=>{if(E.on_if&&!cond(E.on_if))return;const P=lfxXY(E);if(!P)return;R.acc[i]+=E.rate*(q>1?1:.5)*dt;
    while(R.acc[i]>=1&&R.emb.length<160){R.acc[i]--;R.emb.push({x:P.x+(rnd()-.5)*E.spread,y:P.y,vx:(rnd()-.5)*E.spread*.6,vy:-E.rise*(.5+rnd()*.7),life:E.life*(.6+rnd()*.6),t:0,E})}});
  for(const m of R.emb){m.t+=dt;const E=m.E,g=E.kind==='spark'?140:-6;m.vy+=g*dt;m.vx*=1-.8*dt;m.x+=(m.vx+Math.sin(m.t*6+m.y)*4)*dt;m.y+=m.vy*dt;
    if(m.x<vx0||m.x>vx1||m.y<vy0||m.y>vy1)continue;const u=m.t/m.life,al=(1-u)*(E.kind==='spark'?1:.85);if(al<=0)continue;
    ctx.globalAlpha=al;const r=E.size*(E.kind==='spark'?.8:1)*(1-u*.5);LFX.raw(lfxGlow(E.col.map(v=>Math.round(v*255)).join(','),.3),0,0,64,64,m.x-r*2.5,m.y-r*2.5,r*5,r*5);n++}
  R.emb=R.emb.filter(m=>m.t<m.life);ctx.restore();LFX.stats.parts=n}

// ---------- debug overlay (inside drawCamDebug, world transform) ----------
function lfxDebug(){const C=room.lightCfg;if(!C)return;ctx.setLineDash([3,3]);
  for(const L of C.sources){const P=lfxXY(L);if(!P)continue;const s=lfxSrc(L);ctx.strokeStyle=L.neg?'#6fa8ff':s.w>0?'#ffd795':'#776655';
    if(L.attach){const e=lfxEntity(L.attach);if(e){ctx.beginPath();ctx.moveTo(P.x,P.y);ctx.lineTo(e.x,sy(e.z,e.y));ctx.stroke()}}
    if(L.shape==='cone'){ctx.beginPath();ctx.moveTo(P.x,P.y);ctx.lineTo(P.x+Math.cos(L.dir-L.cone/2)*s.r,P.y+Math.sin(L.dir-L.cone/2)*s.r*(L.aspect||1));ctx.moveTo(P.x,P.y);ctx.lineTo(P.x+Math.cos(L.dir+L.cone/2)*s.r,P.y+Math.sin(L.dir+L.cone/2)*s.r*(L.aspect||1));ctx.stroke()}}
  for(const Z of C.zones){if(Z.global)continue;const P=lfxXY(Z);if(!P)continue;ctx.strokeStyle=lfxZoneW(Z)>0?'#c58cff':'#5a4a66';ctx.beginPath();ctx.ellipse(P.x,P.y,Z.r,Z.r*Z.aspect,0,0,7);ctx.stroke()}
  ctx.setLineDash([]);for(const E of C.emissive){const P=lfxXY(E);if(!P)continue;ctx.strokeStyle='#ff8de0';ctx.beginPath();ctx.moveTo(P.x-3,P.y);ctx.lineTo(P.x+3,P.y);ctx.moveTo(P.x,P.y-3);ctx.lineTo(P.x,P.y+3);ctx.stroke()}
  for(const s of C.atmo.shafts){const P=lfxXY(s);if(!P)continue;ctx.strokeStyle='#fff1d0';ctx.beginPath();ctx.moveTo(P.x,P.y);ctx.lineTo(P.x+Math.sin(-s.ang)*s.len,P.y+Math.cos(s.ang)*s.len);ctx.stroke()}}
function lfxDebugText(){const C=room.lightCfg;if(!C)return'';const s=LFX.stats;
  return `light ${C.layered?'layered':'screen'} q:${LFX.q} lights ${s.lights} culled ${s.culled} zones ${s.zones} parts ${s.parts} tinted ${s.tinted} built ${s.built} cache ${(LFX.cacheBytes/1048576).toFixed(1)}MB lfx ${s.ms.toFixed(2)}ms ov ${Object.keys(LFX.ov).length} tw ${LFX.tw.length}`}
// configs built by hand (tests, tools) may lack the LightFX fields: fill the neutral defaults once
function lfxNorm(C){if(!C||C._lfx)return C;C._lfx=1;C.sources=C.sources||[];C.ambient=C.ambient||[1,1,1];C.ai=C.ai??1;C.grad=C.grad||null;
  for(const L of C.sources){L.aff=L.aff||lfxAff(null);if(L.base==null)L.base=1;L.shape=L.shape||'radial';if(L.aspect==null)L.aspect=1;if(L.h==null)L.h=0;if(L.i==null)L.i=1;L.fall=L.fall||'smooth';L.col=L.col||[1,1,1]}
  C.zones=C.zones||[];C.emissive=C.emissive||[];C.atmo=C.atmo||{haze:null,dust:null,embers:[],shafts:[],bloom:1,gradient:null};C.presets=C.presets||{};C.during=C.during||null;
  C.anim=C.sources.some(L=>L.flicker||L.pulse||L.attach);return C}
function lfxFrame(){const s=LFX.stats;s.tinted=0;s.built=0;s.ms=0;s.zones=0;s.parts=0;s.deferred=0;LFX.spent=LFX.fresh-->0?-60:0;if(LFX.last.size>4096)LFX.last.clear();if(room&&room.lightCfg)lfxNorm(room.lightCfg)}
