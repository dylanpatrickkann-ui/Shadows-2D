// Optional flicker uses the existing room-lighting pass; lobby progression remains accessible.
(()=>{
 const checks=[],ok=(name,v)=>checks.push({name,ok:!!v});HERO='evan';begin('arkham');S.flags.l3_crown_seen=1;enter('tower_lobby');
 const lights=room.lightCfg.sources;ok('two local sconce lights on the painted plate',lights.length===2&&room.painting.lighting);
 ok('lighting without flicker stays steady',lightFlicker({})===1);
 for(const L of lights){const vals=Array.from({length:120},(_,i)=>lightFlicker(L,i/60));ok('sconce intensity varies within authored limits',Math.max(...vals)-Math.min(...vals)>.03&&vals.every(v=>v>=1-L.flicker.amount&&v<=1));ok('flicker is deterministic',lightFlicker(L,.57)===lightFlicker(L,.57));}
 ok('sconces use independent flicker phases',lightFlicker(lights[0],1)!==lightFlicker(lights[1],1));
 ok('reading furniture, litter and the weathered fixtures (mailboxes, directory, intercom; 2026-12-05) are atlas-backed',room.props.length===12&&room.props.every(P=>HF(P.env)));
 ok('newspapers are attached to the side table',room.props.find(P=>P.id==='lobby_newspaper').top.of==='lobby_reading_table');
 Object.assign(p,{x:jx(80),z:jz(220),y:0,vx:0,vz:0});S.atDoor=room.exits.find(e=>e.id==='tower_out');S.atInspect=null;use();ok('left vestibule returns to boulevard',rk==='boulevard');
 enter('tower_lobby');const stairs=room.exits.find(e=>e.id==='tower_stairs');Object.assign(p,{x:jx(615),z:jz(220),y:0,vx:0,vz:0});takeExit(stairs);ok('stairs still reach Tim apartment',rk==='tim_apartment');
 return {checks};
})()
