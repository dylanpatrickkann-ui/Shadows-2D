// ---------- engine-managed combat effects (CVFX) ----------
// Reusable, pooled effect objects that are never baked into character sprites (design/rules/combat-vfx.md).
// An effect plays an animated frame sequence (or a single static piece animated procedurally) from a packed frame set
// (shadows2d.packed_frames/1, loaded with loadPacked), at a world point or attached to the hero, an enemy, the ground
// under an actor, or a contact point. It owns its own clock (fps, loop, lifetime, fades), transform (scale, scale_x,
// rotation, mirroring), opacity and render layer ('back' = behind the actors, 'front' = over them). Spawns are triggered
// by animation-frame events (alex_combat.js) and by gameplay events the engine already raises (hits, kills, shots ending).
// Presentation only: CVFX reads game state, never writes it, and draws no random numbers from Math.random (its own
// deterministic stream), so the simulation is identical with and without it.
const CVFX=(()=>{
  const pool=[],live=[],MAXLIVE=64;let seed=0x2f6e2b1,spawned=0,culled=0,peak=0;
  const rnd=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return((seed>>>0)%100000)/100000};
  const sets={};                                   // name -> {frames: {...packed frames}, meta: json}
  function addSet(name,meta,frames){sets[name]={meta,frames}}
  function frameOf(set,n){const S_=sets[set];return S_&&S_.frames[n]||null}
  function ready(set){const S_=sets[set];if(!S_)return false;for(const k in S_.frames)return true;return false}
  function make(){return pool.pop()||{}}
  // o: {set, frames:[names] | frame:name, fps, loop, life, x, z, y, attach:{kind:'hero'|'enemy'|'ground'|'point', ent, dx, dy, point}, layer,
  //     scale, sx, rot, face, alpha, fade_in, fade_out, vx, vz, vy, spin, grow, frameFn(e)->index, drawFn(e), tag, follow_face}
  function spawn(o){if(!ready(o.set))return null;
    if(live.length>=MAXLIVE){const old=live.findIndex(e=>!e.keep);if(old<0)return null;kill(old)}   // cap: the oldest disposable effect yields
    const e=Object.assign(make(),{set:o.set,frames:o.frames||(o.frame?[o.frame]:[]),fps:o.fps||12,loop:!!o.loop,life:o.life??null,t:0,
      x:o.x||0,z:o.z||0,y:o.y||0,attach:o.attach||null,layer:o.layer||'front',scale:o.scale??1,sx:o.sx??1,rot:o.rot||0,face:o.face||1,
      alpha:o.alpha??1,fade_in:o.fade_in||0,fade_out:o.fade_out||0,vx:o.vx||0,vz:o.vz||0,vy:o.vy||0,spin:o.spin||0,grow:o.grow||0,
      frameFn:o.frameFn||null,drawFn:o.drawFn||null,tag:o.tag||'',keep:!!o.keep,dead:false,i:0,data:o.data||null,onEnd:o.onEnd||null});
    if(e.life==null)e.life=e.loop?1:e.frames.length/e.fps;
    live.push(e);spawned++;if(live.length>peak)peak=live.length;return e}
  function kill(i){const e=live[i];live.splice(i,1);if(e.onEnd)try{e.onEnd(e)}catch(err){}
    for(const k in e)delete e[k];pool.push(e)}
  function anchorOf(e){const A=e.attach;if(!A)return;const k=A.kind;
    if(k==='hero'){e.x=p.x+(A.dx||0)*p.face;e.z=p.z;e.y=p.y+(A.dy||0);if(A.follow_face!==false)e.face=p.face*(A.face||1)}
    else if(k==='enemy'){const t_=A.ent;if(!t_||t_.dead&&!A.keep_dead||!(room.enemies||[]).includes(t_)){e.life=Math.min(e.life,e.t+e.fade_out);e.attach=null;return}
      e.x=t_.x+(A.dx||0);e.z=t_.z;e.y=(A.ground?0:t_.y)+(A.dy||0)}
    else if(k==='ground'){const t_=A.ent||p;e.x=t_.x+(A.dx||0);e.z=t_.z;e.y=0}}
  function update(dt){for(let i=live.length-1;i>=0;i--){const e=live[i];e.t+=dt;anchorOf(e);
      if(!e.attach){e.x+=e.vx*dt;e.z+=e.vz*dt;e.y+=e.vy*dt}e.rot+=e.spin*dt;if(e.grow)e.scale*=1+e.grow*dt;
      const n=e.frames.length||1;e.i=e.frameFn?Math.max(0,Math.min(n-1,e.frameFn(e)|0)):(e.loop?Math.floor(e.t*e.fps)%n:Math.min(n-1,Math.floor(e.t*e.fps)));
      const off=typeof camX==='number'&&(e.x<camX-260||e.x>camX+LW()+260);   // offscreen cleanup (room-local x)
      if(e.t>=e.life||(off&&!e.keep)){if(off)culled++;kill(i)}}}
  function opacity(e){let a=e.alpha;if(e.fade_in>0)a*=Math.min(1,e.t/e.fade_in);if(e.fade_out>0)a*=Math.min(1,Math.max(0,(e.life-e.t)/e.fade_out));return a}
  function draw(layer){if(!live.length)return;ctx.save();ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
    for(const e of live){if(e.layer!==layer)continue;const a=opacity(e);if(a<=0.003)continue;
      if(e.drawFn){ctx.globalAlpha=a;ctx.setTransform(...baseT());e.drawFn(e);continue}
      const f=frameOf(e.set,e.frames[e.i]);if(!f)continue;const c=f[0];if(!c||!c.res)continue;const m=sets[e.set].meta.frames[e.frames[e.i]];
      ctx.globalAlpha=a;ctx.setTransform(...baseT());ctx.translate(e.x,sy(e.z,e.y));if(e.rot)ctx.rotate(e.rot*(e.face<0?-1:1));ctx.scale(e.scale*e.sx*(e.face<0?-1:1),e.scale);
      ctx.drawImage(c,m.ox,m.oy,m.w,m.h)}
    ctx.restore()}
  // the camera / render-scale transform active when draw() is entered (ctx.save keeps it; setTransform per effect restores it)
  let BT=null;const baseT=()=>BT;
  function drawLayer(layer){const M=ctx.getTransform();BT=[M.a,M.b,M.c,M.d,M.e,M.f];draw(layer)}
  // a packed frame drawn at an arbitrary transform (used by stretched effects such as the grasp tendril)
  function blit(set,name,x,y,rot,sx,s,face){const f=frameOf(set,name);if(!f||!f[0])return;const m=sets[set].meta.frames[name];
    ctx.save();ctx.translate(x,y);if(rot)ctx.rotate(rot);ctx.scale(sx*(face<0?-1:1),s);ctx.drawImage(f[0],m.ox,m.oy,m.w,m.h);ctx.restore()}
  function clear(tag){for(let i=live.length-1;i>=0;i--)if(!tag||live[i].tag===tag)kill(i)}
  function count(tag){let n=0;for(const e of live)if(!tag||e.tag===tag)n++;return n}
  return{addSet,spawn,update,drawLayer,clear,count,blit,rnd,ready,frameOf,
    stats:()=>({live:live.length,pooled:pool.length,spawned,culled,peak}),_live:live}})();
// packed, trimmed frames (shadows2d.packed_frames/1): each frame cut to its own canvas (.res = density) and mirrored on demand
function loadPacked(J,src,scope){const out={},mine={};if(!J||!J.frames)return out;let est=0;for(const n in J.frames){const f=J.frames[n],r=f.res||1;est+=Math.round(f.w*r)*Math.round(f.h*r)*4}
  AM.slice(src,scope,function*(im,e){const got={};for(const n in J.frames){const f=J.frames[n],r=f.res||1,w=Math.round(f.w*r),h=Math.round(f.h*r);
      const c=document.createElement('canvas');c.width=w;c.height=h;c.res=r;c.getContext('2d').drawImage(im,f.x,f.y,w,h,0,0,w,h);if(e)e.dec+=w*h*4;got[n]=mirrorPair(c,e);yield}for(const n in got)out[n]=mine[n]=got[n]},
    frameClear(out,mine),est);return out}
