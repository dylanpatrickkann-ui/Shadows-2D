/* Shadows 2D asset manager core (Phase 7C extraction of the engine's AM; design/rules/asset-loading.md).
 *
 * Moved out of engine/prototype/index.code.html unchanged in behaviour: entries and scopes, the fetch queue (need first,
 * maxActive concurrent), decode-before-ready, release, holds, budget eviction (level assets LRU, then cached sheets of
 * characters outside the party), the profiler counters / event log / rows, policy and summary. The engine supplies its
 * globals as hooks and adds the parts that read game data (roomNeeds, enterLevel, enterRoom, lateFrame, lateSheet,
 * category, pinAll) with Object.assign, so `AM` keeps one object and one API. Inlined by tools/build_prototype.py at
 * "@include engine/shared/assetfx.js"; node tests in tests/phase7/assetfx_node.cjs drive it with fake images.
 *
 * Hooks: base (asset URL prefix), info (path -> [bytes, w, h]), makeImage(), now(), extraDecoded() (bytes held outside
 * entries, e.g. the frame-trim LRU), cachedOwner(key) (character owning a cached sheet), party() (story party ids),
 * trim (frame trim policy default), log(msg) (missing-asset report; console.error by default).
 */
const AssetFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.asset_manager/1';
  function create(o) {
    const H = Object.assign({ base: '', info: {}, makeImage: () => new Image(), now: () => performance.now(), extraDecoded: () => 0,
      cachedOwner: () => null, party: () => [], trim: false, log: m => console.error(m) }, o || {});
    const AM = {hooks: H,
E:new Map(),
byImg:new Map(),
queue:[],
active:0,
maxActive:6,
need:new Set(),
want:new Set(),
  pinned:false,
budget:256e6,
missing:new Map(),
late:new Set(),
level:null,
room:null,
blockT:0,
  stats:{requested:0,fetched:0,bytes:0,released:0,peakDecoded:0,errors:0,hits:0,misses:0,dedup:0,reloads:0,protected:0},
  RANK:{shared:0,cached:1,level:2},
  key(p){return String(p).replace(/^@asset\:/,'')},
  url(p){return this.hooks.base+this.key(p)},
  entry(p,scope){const k=this.key(p);let e=this.E.get(k);
    if(!e){const I=this.hooks.info[k];e={k,scope:scope||'shared',state:'idle',kind:null,img:null,bytes:I?I[0]:0,w:I?I[1]:0,h:I?I[2]:0,dec:0,last:0,
      slicers:[],clears:[],waits:[],by:null,
      // Phase 7B profile (cheap counters; the event log only while AM.P.on): load/decode ms, loads (>1 = re-fetch), hits, owners
      pf:{loads:0,hits:0,misses:0,releases:0,errors:0,loadMs:0,decodeMs:0,firstAt:null,readyAt:null,resident:0,owners:new Set(),first:null,peakDec:0}};
      this.E.set(k,e)}
    else if(scope&&this.RANK[scope]<this.RANK[e.scope])e.scope=scope;
    return e},
  // A persistent <img> whose pixels the manager loads and releases (kits, painted plates, portraits). Same object always.
  img(p,scope='shared'){const e=this.entry(p,scope);if(!e.img){e.kind='img';e.img=this.hooks.makeImage();e.img.decoding='async';this.byImg.set(e.img,e.k)}
    if(e.scope==='shared')this.request(e);return e.img},
  // A sliced atlas (loadAtlas): fn(img) cuts frames when pixels arrive, clear() drops them on release. The source image is
  // not kept after slicing: the frame canvases are what the game draws.
  slice(p,scope,fn,clear){const e=this.entry(p,scope);const was=e.kind;e.kind='slice';e.slicers.push(fn);if(clear)e.clears.push(clear);
    // already sliced, or only prefetched into the HTTP cache: fetch again (from cache) and cut
    if(e.state==='ready'&&(was==='slice'||was==='prefetch'))this.request(e,true);else if(e.scope==='shared'||e.scope==='cached')this.request(e);return e},
  request(e,force){if(typeof e==='string')e=this.entry(e,'level');e.last=this.hooks.now();const P=e.pf,own=(this.level||'boot')+'/'+(this.room||'-');
    P.owners.add(own);if(!P.first)P.first=own;if(P.firstAt==null)P.firstAt=e.last;
    if(!force&&(e.state==='ready'||e.state==='loading'||e.state==='queued'||e.state==='error')){if(e.state==='ready'){P.hits++;this.stats.hits++}else this.stats.dedup++;this.log('hit',e);return this.done(e)}
    P.misses++;this.stats.misses++;e.state='queued';this.stats.requested++;this.queue.push(e);this.log('queue',e);this.pump();return this.done(e)},
  done(e){return e.state==='ready'||e.state==='error'?Promise.resolve(e):new Promise(r=>e.waits.push(r))},
  pump(){while(this.active<this.maxActive&&this.queue.length){
    // rooms being entered (AM.need) jump the queue; prefetches and boot extras follow
    let i=this.queue.findIndex(q=>this.need.has(q.k));if(i<0)i=0;const e=this.queue.splice(i,1)[0];if(e.state!=='queued')continue;this.start(e)}},
  start(e){this.active++;e.state='loading';const im=e.kind==='img'?e.img:this.hooks.makeImage();const url=this.url(e.k);const t0=this.hooks.now();let t1=t0;e.pf.loads++;this.log('load',e);
    const fin=ok=>{this.active--;const t2=this.hooks.now();if(ok){e.w=im.naturalWidth;e.h=im.naturalHeight;this.stats.fetched++;this.stats.bytes+=e.bytes;
        if(e.kind==='slice'){e.dec=0;for(const fn of e.slicers)fn(im,e);im.onload=im.onerror=null;im.removeAttribute('src')}else e.dec=e.kind==='img'?e.w*e.h*4:0;
        e.state='ready';e.pf.loadMs+=t1-t0;e.pf.decodeMs+=this.hooks.now()-t1;e.pf.readyAt=this.hooks.now();e.pf.peakDec=Math.max(e.pf.peakDec,e.dec);
        if(e.pf.loads>1)this.stats.reloads++;this.log('ready',e,{ms:Math.round(this.hooks.now()-t0)});this.noteDecoded()}
      else{e.state='error';e.pf.errors++;this.stats.errors++;if(e.kind==='img')im.removeAttribute('src');this.log('error',e);this.report(e,url)}
      const w=e.waits;e.waits=[];w.forEach(r=>r(e));this.pump()};
    im.onload=()=>{t1=this.hooks.now();(im.decode?im.decode():Promise.resolve()).catch(()=>{}).then(()=>fin(true))};im.onerror=()=>fin(false);im.src=url},
  release(e){if(this.pinned||e.scope!=='level'||e.state!=='ready')return false;
    if(this.held(e.k)){this.stats.protected++;this.log('protect',e);return false}   // Phase 7B: never unload what an owner still holds
    if(e.kind==='img')e.img.removeAttribute('src');else for(const c of e.clears)c();
    if(e.pf.readyAt!=null)e.pf.resident+=this.hooks.now()-e.pf.readyAt;e.pf.readyAt=null;e.pf.releases++;this.log('release',e);
    e.state='idle';e.dec=0;this.stats.released++;return true},
  // ---- Phase 7B: explicit ownership. hold(owner, keys) protects assets from release until unhold(owner); owners are
  // 'cine:<id>' (a running cinematic and its hand-off rooms), 'transition' (the room being entered), or tool/Studio ids.
  holds:new Map(),
  hold(owner,keys){const s=this.holds.get(owner)||new Set();for(const k of keys||[])s.add(this.key(k));this.holds.set(owner,s);return s.size},
  unhold(owner){const had=this.holds.delete(owner);if(had)this.evict();return had},
  held(k){for(const s of this.holds.values())if(s.has(k))return true;return false},
  // ---- Phase 7B profiler: AM.P.on enables a bounded event log (ring of 600); counters are always kept (cheap)
  P:{on:false,log:[],max:600,t0:0,marks:[]},
  log(ev,e,x){const P=this.P;if(!P.on)return;P.log.push({t:Math.round(this.hooks.now()-P.t0),ev,k:e.k,lv:this.level,rm:this.room,...(x||{})});if(P.log.length>P.max)P.log.shift()},
  profile(on){this.P.on=!!on;this.P.t0=this.hooks.now();this.P.log=[];this.P.marks=[];this.stats.peakDecoded=this.decoded();return this.P.on},
  mark(name,x){this.P.marks.push({t:Math.round(this.hooks.now()-this.P.t0),name,decoded:this.decoded(),...(x||{})});if(this.P.marks.length>400)this.P.marks.shift()},
  // per-asset rows: estimated decoded bytes (w*h*4 for images, cut canvases for atlases); NOT measured GPU or process memory
  profileRows(){const now=this.hooks.now(),out=[];for(const e of this.E.values()){const P=e.pf;
    out.push({id:e.k,source:e.k,scope:e.scope,category:this.category(e),state:e.state,w:e.w,h:e.h,encoded_bytes:e.bytes,est_decoded_bytes:e.dec,
      est_full_decode_bytes:e.w*e.h*4,load_ms:Math.round(P.loadMs),decode_ms:Math.round(P.decodeMs),loads:P.loads,hits:P.hits,misses:P.misses,releases:P.releases,
      errors:P.errors,duplicate_loads:Math.max(0,P.loads-1),first_needed_by:P.first,owners:[...P.owners].slice(0,12),owner_count:P.owners.size,
      held_by:[...this.holds].filter(([o,s])=>s.has(e.k)).map(([o])=>o),in_need:this.need.has(e.k),in_want:this.want.has(e.k),
      resident_ms:Math.round(P.resident+(P.readyAt!=null?now-P.readyAt:0)),last_used_ms_ago:e.last?Math.round(now-e.last):null,peak_est_decoded_bytes:P.peakDec})}
    return out},
  decoded(){let d=0;for(const e of this.E.values())d+=e.dec;return d+(this.hooks.extraDecoded()||0)},
   // + the frame-trim full-cell LRU (Phase 7B)
  noteDecoded(){const d=this.decoded();if(d>this.stats.peakDecoded)this.stats.peakDecoded=d;
    if(d>this.budget&&!this.pinned&&!this.evictQ){this.evictQ=1;setTimeout(()=>{this.evictQ=0;this.evict()},0)}},
   // Phase 7B: a finished load can push memory over budget between room entries
  report(e,url){const where=(this.level||'boot')+(this.room?'/'+this.room:'');if(!this.missing.has(e.k))this.missing.set(e.k,{url,where,scope:e.scope});
    this.hooks.log('[assets] missing '+e.k+' (fetched '+url+', needed by '+where+', scope '+e.scope+'). Check the path, run tools/build_prototype.py, and serve the repo root over HTTP (python -m http.server).')},
  ready(keys){for(const k of keys){const e=this.E.get(k);if(e&&e.state!=='ready'&&e.state!=='error')return false}return true},
  sharedReady(){for(const e of this.E.values())if(e.scope==='shared'&&e.state!=='ready'&&e.state!=='error')return false;return true},
  blocking(){return !this.sharedReady()||!this.ready(this.need)},
  progress(){let a=0,b=0;for(const e of this.E.values()){if(!(e.scope==='shared'||this.need.has(e.k)))continue;const s=e.bytes||1;b+=s;if(e.state==='ready'||e.state==='error')a+=s}return b?a/b:1},
  // Release level assets: everything outside this level's needs after a level change; least recently used beyond budget.
  evict(){if(this.pinned)return;const keep=q=>this.need.has(q)||this.want.has(q)||this.held(q);
    if(this.levelSwitch){this.levelSwitch=false;for(const e of this.E.values())if(e.scope==='level'&&!keep(e.k))this.release(e)}
    let d=this.decoded();if(d<=this.budget)return;
    const c=[...this.E.values()].filter(e=>e.scope==='level'&&e.state==='ready'&&!keep(e.k)).sort((a,b)=>a.last-b.last);
    for(const e of c){if(d<=this.budget)break;if(this.release(e))d-=e.dec||0;d=this.decoded()}
    // Phase 7B bounded cache: over budget, "cached" sheets whose character is not in the story party go next (LRU).
    // Shared assets are never evicted; a cached sheet of a party member is never evicted.
    if(d<=this.budget||!this.policy.evict_cached)return;
    const party=new Set(this.hooks.party()||[]),owner=k=>this.hooks.cachedOwner(k);
    const cc=[...this.E.values()].filter(e=>e.scope==='cached'&&e.state==='ready'&&!keep(e.k)&&owner(e.k)&&!party.has(owner(e.k))).sort((a,b)=>a.last-b.last);
    for(const e of cc){if(d<=this.budget)break;if(this.releaseCached(e))d=this.decoded()}},
  // cached sheets release like level ones (frames dropped; ensureSheet re-requests); never while held
  releaseCached(e){if(this.pinned||e.scope!=='cached'||e.state!=='ready'||this.held(e.k))return false;e.scope='level';const ok=this.release(e);e.scope='cached';return ok},
  // Phase 7B loading policy (design/rules/asset-loading.md "Policy"): measured defaults, all configurable at run time
  policy:{prefetch_depth:2,evict_cached:true,prefetch_cap_mb:null,trim_frames:!!H.trim},
  summary(){const by={};for(const e of this.E.values()){const s=by[e.scope]=by[e.scope]||{count:0,bytes:0,ready:0,decoded:0};s.count++;s.bytes+=e.bytes;
      if(e.state==='ready'){s.ready++;s.decoded+=e.dec}}
    return {base:this.hooks.base,scopes:by,decoded:this.decoded(),peakDecoded:this.stats.peakDecoded,missing:[...this.missing.keys()],late:[...this.late],stats:{...this.stats},level:this.level,room:this.room,need:[...this.need],want:[...this.want]}},
  // engine-provided in the game (asset path / registration); a plain default for tools and tests
  category(e){return /portrait/.test(e.k)?'portrait':e.kind==='slice'?'atlas':e.kind==='img'?'kit':'other'}};
    return AM;
  }
  return { VERSION, create };
})();
if (typeof module !== 'undefined') module.exports = AssetFX;
