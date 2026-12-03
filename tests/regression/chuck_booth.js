// Every seated pose keeps visible boots and shares the standard booth furniture.
(()=>{
 const checks=[],ok=(name,v)=>checks.push({name,ok:!!v});
 for(const [key,count] of [['chuck',46],['chuck_diner',6]]){
  const meta=META[key],sheet=NSH[key];
  ok(key+' keeps its logical size at 4x density',meta.res===4&&meta.cell===112&&meta.ax===56&&meta.ay===108);
  ok(key+' loads every approved pose in both directions',meta.names.length===count&&meta.names.every(name=>
   sheet[name]?.length===2&&sheet[name].every(frame=>frame.res===4&&frame.width===448&&frame.height===448)));
  ok(key+' resolves all animation frames',Object.values(meta.anims).every(seq=>seq.length&&seq.every(name=>sheet[name])));
 }
 for(const lv of ['errand','breakfast']){
  HERO='evan';begin(lv);enter('diner');
  const n=room.npcs.find(n=>n.id==='chuck_at_booth'),b=room.props.find(p=>p.id===n.boothProp);
  ok(lv+': standard booth is an independent solid prop',b&&JSON.stringify(b.m)===JSON.stringify(PROPMAP['empty booth'])&&b.solid);
  ok(lv+': booth draws behind Chuck',b&&b.zf<n.z);
  for(const talking of [false,true])for(let i=0;i<META.chuck_diner.anims[talking?'talk':'idle'].length;i++){
   const A=META.chuck_diner,mode=talking?'talk':'idle',q=PROPR[A.seating.booth_cell],sc=b.m.s;
   t=i/A.fps[mode]+.001;dlg=talking?[{who:n.name,s:'Coffee?'}]:[];
   const x=b.cx-q[2]*sc/2+A.seating.anchor[0]*sc,y=sy(b.zf,b.elev||0)-q[3]*sc+A.seating.anchor[1]*sc;
   ctx.save();ctx.setTransform(1,0,0,1,64-x,96-y);ctx.clearRect(x-64,y-96,128,128);drawProp(b);
   const before=ctx.getImageData(36,92,56,5).data;
   ok(lv+': '+(talking?'talk':'idle')+' frame '+i,drawChuckInBooth(n,talking));
   const after=ctx.getImageData(36,92,56,5).data;
   let changed=0;for(let j=0;j<after.length;j+=4)if(Math.abs(before[j]-after[j])+Math.abs(before[j+1]-after[j+1])+Math.abs(before[j+2]-after[j+2])>20)changed++;
   ok(lv+': '+mode+' '+i+' has visible boots below the table',changed>8);ctx.restore();
  }
  ok(lv+': booth approach remains open',!blocker(jx(580),jz(275),0));
 }
 // The next chapter keeps the approved room and stages the actual conversation.
 const first=L1.rooms.find(r=>r.id==='diner'),next=L2.rooms.find(r=>r.id==='diner');
 ok('both chapters share diner furniture and framing',['size','floor','camera','background','props'].every(k=>JSON.stringify(first[k])===JSON.stringify(next[k])));
 const dt=1/60,advance=()=>{pressed={use:1};step(dt)},choose=i=>{pressed={pick:i};step(dt)};
 for(let branch=0;branch<3;branch++){
  HERO='evan';begin('breakfast');hitstop=0;keys={};pressed={};dlg=[];
  ok('arrival '+branch+': Evan starts standing',!activeHeroSeat());
  Object.assign(p,{x:jx(580),z:jz(275),y:0,vx:0,vz:0,on:true});step(dt);
  let guard=0;while(dlg.length&&!dlg[0].ch&&guard++<30)advance();
  ok('arrival '+branch+': all authored greeting choices remain available',dlg[0]?.ch?.length===3);
  choose(branch);guard=0;while(dlg.length&&!activeHeroSeat()&&guard++<30)advance();
  const seat=activeHeroSeat(),position=[p.x,p.z];
  ok('arrival '+branch+': greeting leads to Evan seated opposite Chuck',seat&&dlg[0].s==='How was your night?');
  ok('arrival '+branch+': seating leaves the walking position clear',!blocker(p.x,p.z,0));
  if(branch===0&&seat){
   const A=seat.atlas,P=seat.prop,F=META.chuck_diner.seating,q=PROPR[F.booth_cell],sc=P.m.s;
   const x=P.cx-q[2]*sc/2+A.seating.anchor[0]*sc,y=sy(P.zf,P.elev||0)-q[3]*sc+A.seating.anchor[1]*sc;
   ok('Evan faces Chuck across the table',A.seating.mirror&&A.seating.anchor[0]>F.anchor[0]&&heroKey()>P.zf);
   for(let i=0;i<A.anims.idle.length;i++){
    t=i/A.fps.idle+.001;ctx.save();ctx.setTransform(1,0,0,1,64-x,96-y);ctx.clearRect(x-64,y-96,128,128);drawProp(P);
    const before=ctx.getImageData(42,89,44,9).data;drawHero();const after=ctx.getImageData(42,89,44,9).data;
    let changed=0;for(let j=0;j<after.length;j+=4)if(Math.abs(before[j]-after[j])+Math.abs(before[j+1]-after[j+1])+Math.abs(before[j+2]-after[j+2])>20)changed++;
    ok('Evan seated pose '+i+' renders with visible boots',changed>8);ctx.restore();
   }
   const save=serialize();ok('seating is transient and leaves save coordinates walkable',!('heroSeat' in save)&&p.x===position[0]&&p.z===position[1]);
  }
  let seatedThroughout=true;guard=0;
  while(dlg.length&&guard++<300){if(!activeHeroSeat())seatedThroughout=false;if(dlg[0].ch)choose(0);else advance()}
  ok('arrival '+branch+': Evan remains seated through breakfast',seatedThroughout&&guard<300);
  ok('arrival '+branch+': breakfast retains its completion flags',S.flags.diner_breakfast_completed&&S.flags.l2_breakfast_done&&S.flags.afternoon_with_chuck_committed);
  ok('arrival '+branch+': conversation ends with Evan standing safely',!dlg.length&&!activeHeroSeat()&&!S.heroSeat&&p.x===position[0]&&p.z===position[1]);
  keys.left=true;for(let i=0;i<20;i++)step(dt);keys={};
  ok('arrival '+branch+': movement resumes after breakfast',p.x<position[0]);
  dlg=[];Object.assign(p,{x:jx(20),z:jz(275),y:0,vx:0,vz:0});
  for(let i=0;i<4;i++)step(dt);
  ok('arrival '+branch+': diner departure still reaches the park',LEVEL==='arkham'&&S.flags.l2_departed);
 }
 HERO='evan';begin('breakfast');dlg=[];talkTree('dlg_l2_server');
 ok('optional server conversation keeps Evan standing',!activeHeroSeat());
 dlg=[];return {checks};
})()
