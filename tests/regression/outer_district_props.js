// Authored prop integration: moving inspection target and unchanged sparse population.
(()=>{
 const checks=[],ok=(name,v)=>checks.push({name,ok:!!v});HERO='evan';begin('arkham');keys={};pressed={};dlg=[];S.atInspect=null;S.atDoor=null;
 const bot=room.props.find(P=>P.id==='outskirts_maintenance');
 ok('district retains one human NPC',npcsHere().length===1);
 ok('six new street props use actual atlas frames',room.props.filter(P=>P.env?.startsWith('ni_')).length===6&&room.props.filter(P=>P.env?.startsWith('ni_')).every(P=>HF(P.env)));
 t=0;updateAmbientProps();const x0=bot.cx;t=22.5;updateAmbientProps();const x1=bot.cx;
 ok('construct slowly travels 120 level units in 22.5 seconds',Math.abs(x1-x0-jx(120))<.01);
 Object.assign(p,{x:x0,z:bot.zf,y:0});ok('inspection does not linger at old position',!propInReach(bot));
 Object.assign(p,{x:x1,z:bot.zf,y:0});use();
 ok('E at moving construct opens Evan inspection',dlg.some(line=>line.who==='Evan'&&/maintaining the outer districts/.test(line.s)&&/hardly anyone/.test(line.s)));
 dlg=[];enter('boulevard');enter('outskirts');t=45;updateAmbientProps();
 ok('construct remains present after backtracking',room.props.includes(bot)&&Math.abs(bot.cx-x0)<.01);
 ok('nine litter clusters are non-solid and use packed debris frames',room.props.filter(P=>P.env?.startsWith('debris_')).length===9&&room.props.filter(P=>P.env?.startsWith('debris_')).every(P=>!P.solid&&HF(P.env)));
 return {checks};
})()
