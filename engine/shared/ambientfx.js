// AmbientFX: shared lightweight ambient emitter (Wilderness EDK, 2026-12-12). Rules: design/rules/ambient-effects.md.
// Pure module, inlined by tools/build_prototype.py at its /*@include*/ marker. The engine glue supplies the view rect,
// a sprite drawer and the clock; this file owns pooling, caps, seeded variation, culling and quality levels.
// Units: world px (the engine's logical px), seconds. Particles live in world x and screen-plane y (cosmetic only:
// never collide, never saved, reset on room entry). Presets are data (engine/shared/ambient_presets.json).
const AmbientFX=(()=>{
  const QUALITY={off:0,low:.5,high:1};
  function rng(seed){let s=(seed>>>0)||1;return()=>{s^=s<<13;s>>>=0;s^=s>>17;s^=s<<5;s>>>=0;return s/4294967296}}
  const glowCache={};
  // procedural glow: one cached radial gradient per colour/radius (no large sprite sheets; WLD_12 glows have no real alpha)
  function glow(col,r){const k=col+'|'+r;if(glowCache[k])return glowCache[k];const c=document.createElement('canvas'),R=Math.ceil(r*2);c.width=c.height=R*2;
    const g=c.getContext('2d'),gr=g.createRadialGradient(R,R,0,R,R,R);gr.addColorStop(0,col);gr.addColorStop(.25,col.replace(/[\d.]+\)$/,'.55)'));gr.addColorStop(1,col.replace(/[\d.]+\)$/,'0)'));
    g.fillStyle=gr;g.fillRect(0,0,R*2,R*2);return glowCache[k]=c}
  function create(spec,presets,seed,quality){
    const q=QUALITY[quality]??1,R=rng(seed||7),em=[];
    for(const e of (spec&&spec.emitters)||[]){const P={...(presets[e.preset]||{}),...e};if(!presets[e.preset]&&!e.kind)continue;
      em.push({P,acc:0,pool:[],live:0,cap:Math.max(0,Math.round((P.cap||12)*q)),rate:(P.rate||0)*q,burstT:P.burst_every?P.burst_every[0]+R()*(P.burst_every[1]-P.burst_every[0]):0})}
    const S={em,R,q,t:0,wind:(spec&&spec.wind&&spec.wind.x)||0,gust:0,gustT:spec&&spec.wind&&spec.wind.gust_every?spec.wind.gust_every[0]:0,stats:{live:0,spawned:0,culled:0}};
    function spawn(E,view,n){const P=E.P;for(let i=0;i<n;i++){if(E.live>=E.cap)return;let o=E.pool.find(o=>!o.on);if(!o){o={};E.pool.push(o)}
        const A=P.area_px,x0=A?A.x:view.x0-20,x1=A?A.x+A.w:view.x1+20,ya=A?A.y:view.y0,yb=A?A.y+A.h:view.y1;
        o.on=true;o.k=P.kind;o.x=x0+R()*(x1-x0);
        o.y=P.kind==='fall'?view.y0-10-R()*30:ya+R()*(yb-ya);
        o.life=o.max=P.life[0]+R()*(P.life[1]-P.life[0]);o.vx=(R()-.5)*2*(P.drift||4);o.vy=(P.fall||0)*(.75+R()*.5);
        o.rot=R()*6.283;o.vr=(R()-.5)*2*(P.spin||0);o.ph=R()*6.283;o.f=P.sprites&&P.sprites.length?P.sprites[Math.floor(R()*P.sprites.length)]:null;
        if(P.kind==='plume'){o.rot=0;o.vr=0;o.vy=-(P.rise||10)*(.8+R()*.4);o.f=null}   // plume: point emitter, frame sequence over the particle's life
        o.s=(P.size?P.size[0]+R()*(P.size[1]-P.size[0]):1);o.flip=R()<.5;E.live++;S.stats.spawned++}}
    function update(dt,view){S.t+=dt;if(!q)return;
      if(spec&&spec.wind&&spec.wind.gust_every){S.gustT-=dt;if(S.gustT<=0){S.gust=1;S.gustT=spec.wind.gust_every[0]+R()*(spec.wind.gust_every[1]-spec.wind.gust_every[0])}}
      S.gust=Math.max(0,S.gust-dt/1.6);const wind=S.wind*(1+S.gust*(((spec&&spec.wind)||{}).gust_mul||2.5));
      // emitters spawn per active screen; areas outside the view do not spawn (spawn culling)
      for(const E of em){const P=E.P,A=P.area_px;if(P.cond&&!P.cond())continue;
        const vis=!A||(A.x<view.x1&&A.x+A.w>view.x0);
        if(vis){if(P.kind==='wander'){if(E.live<E.cap)spawn(E,view,E.cap-E.live)}else{E.acc+=E.rate*dt;const n=Math.floor(E.acc);E.acc-=n;if(n)spawn(E,view,n)}
          if(P.burst_every&&(E.burstT-=dt)<=0){spawn(E,view,Math.round((P.burst||6)*q));E.burstT=P.burst_every[0]+R()*(P.burst_every[1]-P.burst_every[0])}
          if(S.gust>.95&&P.gust_burst)spawn(E,view,Math.round(P.gust_burst*q))}
        for(const o of E.pool){if(!o.on)continue;o.life-=dt;
          const off=o.x<view.x0-60||o.x>view.x1+60||o.y>view.y1+40;
          if(o.life<=0||off){o.on=false;E.live--;if(off)S.stats.culled++;continue}
          if(o.k==='fall'){o.x+=(o.vx+wind*(P.wind_k??1)+Math.sin(S.t*1.7+o.ph)*(P.sway||6))*dt;o.y+=o.vy*dt;o.rot+=o.vr*dt}
          else if(o.k==='plume'){const age=1-o.life/o.max;o.x+=(o.vx*age+wind*(P.wind_k??.8)*age)*dt;o.y+=o.vy*dt*(1-.5*age)}
          else if(o.k==='drift'){o.x+=(o.vx+wind*(P.wind_k??.6))*dt;o.y+=(o.vy+Math.sin(S.t*.9+o.ph)*(P.bob||3))*dt;o.rot+=o.vr*dt}
          else if(o.k==='wander'){o.ph+=dt*(.6+.4*Math.sin(o.max+S.t*.3));o.x+=Math.cos(o.ph*1.3+o.max)*(P.speed||8)*dt+wind*.15*dt;o.y+=Math.sin(o.ph)*(P.speed||8)*.6*dt;
            if(o.life<1.2&&o.life>0)o.life=Math.max(o.life,0)}}}
      S.stats.live=em.reduce((n,E)=>n+E.live,0)}
    // draw(ctx, sprite(f, x, y, size, rot, alpha, flip, anchor) -> bool); anchor 'bottom' = (x, y) is the frame's bottom centre
    function draw(ctx,sprite){if(!q)return;const sa=ctx.globalAlpha;
      for(const E of em){const P=E.P;for(const o of E.pool){if(!o.on)continue;
        const fadeIn=Math.min(1,(o.max-o.life)/.6),fadeOut=Math.min(1,o.life/(P.fade_out||1));let a=(P.alpha??1)*fadeIn*fadeOut;
        if(P.pulse)a*=.35+.65*Math.max(0,Math.sin(S.t*P.pulse+o.ph));
        if(a<=.01)continue;
        if(P.glow){const g=glow(P.glow,P.glow_r||6);ctx.globalAlpha=a;ctx.globalCompositeOperation='lighter';ctx.drawImage(g,o.x-g.width/2,o.y-g.height/2);ctx.globalCompositeOperation='source-over'}
        if(o.k==='plume'&&P.seq){const i=Math.min(P.seq.length-1,Math.floor((1-o.life/o.max)*P.seq.length));
          if(P.blend)ctx.globalCompositeOperation=P.blend;const ok=sprite(P.seq[i],o.x,o.y,o.s,0,a,o.flip,'bottom');if(P.blend)ctx.globalCompositeOperation='source-over';if(ok)continue}
        if(o.f&&sprite(o.f,o.x,o.y,o.s,o.rot,a,o.flip))continue;
        if(P.dot){ctx.globalAlpha=a;ctx.fillStyle=P.dot;const r=o.s;ctx.fillRect(o.x-r/2,o.y-r/2,r,r)}}}
      ctx.globalAlpha=sa}
    return{update,draw,stats:S.stats,quality:quality}}
  function quality(){let v=null;try{v=new URLSearchParams(location.search).get('ambient')}catch(e){}
    if(v==null)try{v=localStorage.getItem('s2d_ambient')}catch(e){}return v in QUALITY?v:'high'}
  return{create,quality,QUALITY}})();
