// Every seated pose keeps visible boots and shares the standard booth furniture.
(()=>{
 const checks=[],ok=(name,v)=>checks.push({name,ok:!!v});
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
 dlg=[];return {checks};
})()
