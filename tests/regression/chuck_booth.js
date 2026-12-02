// Chuck keeps seven seated animations while sharing the standard booth furniture.
(()=>{
 const checks=[],ok=(name,v)=>checks.push({name,ok:!!v});
 for(const lv of ['errand','breakfast']){
  HERO='evan';begin(lv);enter('diner');
  const n=room.npcs.find(n=>n.id==='chuck_at_booth'),b=room.props.find(p=>p.id===n.boothProp);
  ok(lv+': standard booth is an independent solid prop',b&&JSON.stringify(b.m)===JSON.stringify(PROPMAP['empty booth'])&&b.solid);
  ok(lv+': booth draws behind Chuck',b&&b.zf<n.z);
  for(const talking of [false,true])for(let i=0;i<(talking?3:4);i++){
   t=i/(talking?5:.8)+.001;dlg=talking?[{who:n.name,s:'Coffee?'}]:[];
   ok(lv+': '+(talking?'talk':'idle')+' frame '+i,drawChuckInBooth(n,talking));
  }
  ok(lv+': booth approach remains open',!blocker(jx(580),jz(275),0));
 }
 dlg=[];return {checks};
})()
