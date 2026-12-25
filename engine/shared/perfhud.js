// ---------- developer performance overlay (PERFHUD) ----------
// F7, ?perf=1, or Testing & development > Performance overlay (remembered as s2d_perf). A DOM panel beside the canvas picture:
// it never draws into the game canvas, so screenshots and probes are unaffected, and it costs nothing while it is off.
// "est." values are the engine's own arithmetic (width x height x 4); "measured" values come from the browser.
const PERFHUD=(()=>{
  const N=180,KEY='s2d_perf',gap=new Float32Array(N),js=new Float32Array(N);let on=false,n=0,last=0,shown=0,el=null,txt=null,cg=null,acc={step:0,draw:0,f:0},raw=null;
  const MB=b=>(b/1e6).toFixed(b<1e7?1:0),pct=(a,q)=>{const c=Math.min(n,N),s=Array.from(a.subarray(0,c)).sort((x,y)=>x-y);return c?s[Math.min(c-1,Math.floor(q*c))]:0};
  const avg=a=>{const c=Math.min(n,N);let t=0;for(let i=0;i<c;i++)t+=a[i];return c?t/c:0},bar=(v,m)=>{const k=m?Math.max(0,Math.min(12,Math.round(v/m*12))):0;return'▮'.repeat(k)+'▯'.repeat(12-k)};
  const rate=(h,m)=>h+m?Math.round(h/(h+m)*100)+'%':'–';
  function sample(){const s=AM.stats,by={};let ready=0,busy=0,total=0;for(const e of AM.E.values()){total++;if(e.state==='ready')ready++;else if(e.state==='loading'||e.state==='queued')busy++;const q=by[e.scope]=by[e.scope]||[0,0];if(e.state==='ready'){q[0]++;q[1]+=e.dec}}
    const g=avg(gap),art=AM.decoded(),baked=roomCacheBytes()-HRS.bytes,f=Math.max(1,acc.f);
    return{fps:g?1000/g:0,frame_ms:g,frame_p95_ms:pct(gap,.95),frame_worst_ms:pct(gap,1),js_ms:avg(js),js_p95_ms:pct(js,.95),step_ms:acc.step/f,draw_ms:acc.draw/f,
      assets:{ready,busy,total,by},need:AM.need.size+AM.heroNeed.size,soon:AM.soon.size,want:AM.want.size,fetched_mb:s.bytes/1e6,
      est:{art,art_budget:AM.budget,art_peak:s.peakDecoded,baked,baked_budget:APOL.baked_mb*1e6,resample:HRS.bytes,resample_budget:HRS.max,tint:LFX.cacheBytes,tint_budget:APOL.tint_mb*1048576},
      hit:{art:rate(s.hits,s.fetched),resample:rate(HRS.hits,HRS.miss),tint:rate(LFX.stats.tinted-LFX.stats.built,LFX.stats.built)},
      stats:{...s},missing:AM.missing.size,late:AM.late.size,heap:performance.memory?performance.memory.usedJSHeapSize:null,level:levelIdOf(LEVEL),room:rk,policy:APOL.name}}
  function text(){const q=sample(),E=q.est,row=(k,v,m,h)=>k.padEnd(11)+bar(v,m)+' '+MB(v).padStart(5)+' / '+MB(m)+' MB'+(h?'  hit '+h:'');
    return[`${q.fps.toFixed(0)} FPS   frame ${q.frame_ms.toFixed(1)} ms   p95 ${q.frame_p95_ms.toFixed(1)}   worst ${q.frame_worst_ms.toFixed(0)}`,
      `script ${q.js_ms.toFixed(1)} ms (p95 ${q.js_p95_ms.toFixed(1)})   step ${q.step_ms.toFixed(2)}   draw ${q.draw_ms.toFixed(2)}`,
      `${q.level} / ${q.room}   policy ${q.policy}   render ${RS}x`,'',
      `assets ${q.assets.ready} loaded, ${q.assets.busy} loading, ${q.assets.total} known`,
      '  '+Object.entries(q.assets.by).map(([k,v])=>`${k} ${v[0]} (${MB(v[1])} MB)`).join('  '),
      `  room ${q.need}  cinematics ${q.soon}  ahead ${q.want}  over budget ${q.stats.skipped}`,'','decoded memory (est.)',
      row('art',E.art,E.art_budget,q.hit.art),row('rooms',E.baked,E.baked_budget),row('resample',E.resample,E.resample_budget,q.hit.resample),row('lit copies',E.tint,E.tint_budget,q.hit.tint),
      `peak art ${MB(E.art_peak)} MB   total ${MB(E.art+E.baked+E.resample+E.tint)} MB`,...(q.heap?[`script heap (measured) ${MB(q.heap)} MB`]:[]),'',
      `downloaded ${MB(q.stats.bytes)} MB (+${MB(q.stats.aheadBytes)} ahead)   released ${q.stats.released} (${q.stats.evicted} for budget)`,
      `retries ${q.stats.retries}   missing ${q.missing}   late ${q.late}`].join('\n')}
  function graph(){const w=cg.canvas.width,h=cg.canvas.height,c=Math.min(n,N);cg.clearRect(0,0,w,h);for(let i=0;i<c;i++){const j=(n-c+i)%N,v=gap[j],y=Math.min(h,v/50*h);cg.fillStyle=v>34?'#ff7a70':v>20?'#f0c070':'#7ad0b0';cg.fillRect(i*w/N,h-y,Math.max(1,w/N),y)}
    cg.fillStyle='rgba(255,255,255,.35)';cg.fillRect(0,h-16.7/50*h,w,1)}
  // step() and draw() are timed only while the overlay is on
  function hook(v){if(v&&!raw){raw={step,draw};step=function(dt){const a=performance.now();raw.step(dt);acc.step+=performance.now()-a};draw=function(){const a=performance.now();raw.draw();acc.draw+=performance.now()-a;acc.f++}}
    else if(!v&&raw){step=raw.step;draw=raw.draw;raw=null}}
  function set(v){on=!!v;hook(on);n=last=0;acc={step:0,draw:0,f:0};try{localStorage.setItem(KEY,on?'1':'0')}catch(e){}
    if(on&&!el){el=document.createElement('div');el.id='perfhud-panel';el.style.cssText='position:fixed;top:6px;right:6px;z-index:50;pointer-events:none;background:rgba(8,7,12,.86);color:#d8e6df;border:1px solid #3a3444;border-radius:6px;padding:8px 10px;font:11px/1.35 ui-monospace,Menlo,Consolas,monospace;white-space:pre;max-width:calc(100vw - 12px);overflow:hidden';
      const g=document.createElement('canvas');g.width=270;g.height=36;g.style.cssText='display:block;margin-bottom:6px;width:270px;height:36px';cg=g.getContext('2d');txt=document.createElement('div');el.append(g,txt);document.body.append(el)}
    if(el)el.hidden=!on;const b=document.getElementById('perfhud');if(b)b.textContent='Performance overlay: '+(on?'on':'off');if(on)txt.textContent=text()}
  // once per animation frame, at the end of loop(): ts is the frame's timestamp, t0 when its script started
  function frame(ts,t0){if(last){gap[n%N]=ts-last;js[n%N]=performance.now()-t0;n++}last=ts;if(ts-shown>250){shown=ts;txt.textContent=text();graph();acc={step:0,draw:0,f:0}}}
  function init(){let v=null;try{v=new URLSearchParams(location.search).get('perf')??localStorage.getItem(KEY)}catch(e){}
    addEventListener('keydown',e=>{if(e.code==='F7'){set(!on);e.preventDefault()}});const b=document.getElementById('perfhud');if(b)b.onclick=()=>set(!on);if(v==='1')set(true)}
  return{get on(){return on},set,frame,sample,init}})();
window.S2D_PERF=PERFHUD;
