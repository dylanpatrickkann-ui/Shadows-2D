// External artwork and the runtime asset manager (design/rules/asset-loading.md). Runs WITHOUT AM.pinAll, in a page whose
// requestAnimationFrame is stubbed: frames are driven through the engine's own loop() with synthetic timestamps, while
// real network loads land between frames. "Stall" times are real milliseconds spent on the loading gate; the driver runs
// faster than real time, so prefetch has less time here than in play (an upper bound).
(async()=>{
 const checks=[],ok=(name,v,got)=>checks.push({name,ok:!!v,...(v?{}:{got})});
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 let ts=performance.now();
 const settle=async(max=30000)=>{const t0=performance.now();while(AM.blocking()&&performance.now()-t0<max)await sleep(4);return Math.round(performance.now()-t0)};
 const castKey=k=>AM.key(LAZY_CASTS[k]),st=k=>AM.E.get(k)?.state||'unregistered';
 const frames=k=>Object.keys(CASTSET[k]||{}).filter(n=>!n.startsWith('__')).length;
 const mb=b=>Math.round(b/1e5)/10;
 const out={checks,timeline:[]};

 // ---- boot: shared set only (plus the default level's first room, built by the boot reset)
 await settle();
 const boot=AM.summary();
 out.boot={fetched:boot.stats.fetched,mb:mb(boot.stats.bytes),decoded_mb:mb(boot.decoded),shared:boot.scopes.shared};
 ok('boot: shared artwork ready, nothing missing',AM.sharedReady()&&!AM.missing.size,boot.missing);
 const strays=[...AM.E.values()].filter(e=>e.scope==='level'&&e.state==='ready'&&!AM.need.has(e.k)&&!AM.want.has(e.k)).map(e=>e.k);
 ok('boot: no level artwork beyond the first room and its neighbours',!strays.length,strays);
 ok('boot: Steamworks plates are not loaded',['01_station','02_entrance','03_observation_hallway','04_balcony'].every(n=>
   st('art/source/haven_steamworks_2026-12-04/backgrounds/'+n+'.png')!=='ready'));

 // ---- prologue: its casts load, Haven casts are released
 HERO='evan';begin('party');
 const tParty=await settle();
 out.party={stall_ms:tParty,decoded_mb:mb(AM.decoded())};
 ok('prologue: the living room\'s guests are loaded, the other rooms\' guests are on their way',st(castKey('prologue_guests_living'))==='ready'&&frames('prologue_guests_living')>0
   &&['prologue_guests_kitchen','prologue_guests_walkway'].every(k=>AM.want.has(castKey(k))&&st(castKey(k))!=='idle'));
 ok('prologue: Haven casts released and their frames dropped',['haven_residents_a','haven_vendors'].every(k=>AM.want.has(castKey(k))||(st(castKey(k))!=='ready'&&frames(k)===0)),
   ['haven_residents_a','haven_vendors'].map(k=>[st(castKey(k)),frames(k)]));
 ok('prologue: painted living room loaded',ROOMS[rk].painting?.image.naturalWidth>0);
 for(let i=0;i<120;i++){ts+=1000/60;loop(ts);if(i%10===0)await sleep(0)}
 ok('prologue: plays without missing or late artwork',!AM.missing.size&&!AM.late.size,[...AM.late]);

 // ---- Level 1: streets, then the breakfast cinematic and the whole Skyrail + Steamworks chain into Level 3
 HERO='evan';begin('errand');await settle();
 const releasedBefore=AM.stats.released;
 ok('Level 1: prologue casts released on the level change',['prologue_guests_living','prologue_guests_kitchen'].every(k=>st(castKey(k))!=='ready'&&frames(k)===0));
 enter('diner');const tDiner=await settle();
 const skyKey=KITS_12.find(q=>q.k==='skyrail_plates').a;
 ok('diner prefetches the Skyrail carriage for the cinematic that follows',AM.want.has(skyKey)||st(skyKey)==='ready',[...AM.want]);
 dlg=[];keys={};pressed={};hitstop=0;p.x=jx(390);p.z=jz(275);ts+=1000/60;loop(ts);p.x=jx(590);
 let last=rk,peak=AM.decoded(),stw=[],stallFrames=0,stallMs=0,loadingShown=false,guard=0,t0=performance.now();
 out.timeline.push({room:rk,ready_on_entry:!AM.blocking(),stall_ms:tDiner});
 while(LEVEL==='errand'&&guard++<30000){
  if(rk!==last){last=rk;out.timeline.push({room:rk,ready_on_entry:!AM.blocking(),stall_ms:0,want:AM.want.size})}
  pressed=dlg[0]?.ch&&!S.cine?.block?{pick:0}:dlg.length?{use:1}:{};
  ts+=1000/60;
  if(AM.blocking()){const s=performance.now();stallFrames++;loop(ts);loadingShown ||= AM.blockT>.25;await sleep(4);const d=performance.now()-s;stallMs+=d;out.timeline[out.timeline.length-1].stall_ms+=Math.round(d);continue}
  loop(ts);peak=Math.max(peak,AM.decoded());
  if(LEVEL==='errand')stw=Object.keys(S.flags).filter(f=>f.startsWith('stw_'));
  if(guard%4===0)await sleep(0);
 }
 const chain=['steamworks_train','steamworks_station','steamworks_entrance','steamworks_hallway','steamworks_balcony'];
 const seen=out.timeline.map(e=>e.room);
 out.chain={frames:guard,real_s:Math.round((performance.now()-t0)/100)/10,stall_frames:stallFrames,stall_ms:Math.round(stallMs),
   peak_decoded_mb:mb(peak),stw_flags:stw,level_after:LEVEL};
 ok('chain: diner → Skyrail → station → entrance → hallway → balcony in order',chain.every((r,i)=>seen.indexOf(r)>seen.indexOf(chain[i-1]||'diner')),seen);
 ok('chain: ends in Level 3 (Arkham Park)',LEVEL==='arkham',LEVEL);
 ok('chain: every Steamworks beat flag set',stw.length>=5,stw);
 ok('chain: every cinematic room was preloaded before entry (no loading screen)',out.timeline.filter(e=>chain.includes(e.room)).every(e=>e.ready_on_entry),
   out.timeline.filter(e=>chain.includes(e.room)&&!e.ready_on_entry).map(e=>e.room));
 ok('chain: loading screen never shown',!loadingShown);
 ok('chain: no missing or late artwork',!AM.missing.size&&!AM.late.size,[...AM.missing.keys(),...AM.late]);

 // ---- Level 3: Steamworks and Skyrail artwork released
 await settle();
 const stwKeys=[...AM.E.values()].filter(e=>/haven_steamworks_2026|steamworks_|skyrail_/.test(e.k)).map(e=>e.k);
 ok('Level 3: Skyrail and Steamworks artwork released',stwKeys.every(k=>st(k)!=='ready'),stwKeys.filter(k=>st(k)==='ready'));
 out.arkham={decoded_mb:mb(AM.decoded()),released:AM.stats.released-releasedBefore};

 // ---- budget: least recently used level artwork goes first; re-entering a room loads it again
 const budget=AM.budget;AM.budget=1;
 HERO='evan';begin('errand');await settle();
 const firstRoom=rk,firstNeeds=[...AM.need];
 enter('diner');await settle();enter('steamworks_station');await settle();
 ok('budget: rooms out of reach are released',firstNeeds.some(k=>st(k)!=='ready'),firstNeeds.map(k=>[k,st(k)]));
 enter(firstRoom);const tBack=await settle();
 ok('budget: returning reloads the room before play resumes',firstNeeds.every(k=>st(k)==='ready'),firstNeeds.map(k=>[k,st(k)]));
 out.budget={reload_ms:tBack};
 AM.budget=budget;

 // ---- missing artwork: reported with its path, drawn safely, flagged on screen
 const bad='@asset:art/atlases/prototype/__asset_loading_probe_missing.webp',im=AM.img(bad,'level');
 await AM.request(AM.entry(bad,'level'));
 ok('missing asset: reported with its path',AM.missing.has(AM.key(bad))&&AM.missing.get(AM.key(bad)).url.endsWith(AM.key(bad)));
 let threw=null;try{ctx.drawImage(im,0,0);drawAssetBadge();drawLoading()}catch(e){threw=e.name}
 ok('missing asset: drawing it and the badge does not throw',!threw,threw);
 AM.missing.delete(AM.key(bad));AM.E.delete(AM.key(bad));
 return out;
})()
