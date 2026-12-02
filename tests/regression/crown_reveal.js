// Real trigger, cinematic framing, input lock, completion/save and reentry.
(()=>{
 const checks=[],ok=(name,v,got)=>checks.push({name,ok:!!v,got:v?undefined:got});const dt=1/60;
 HERO='evan';begin('arkham');keys={};pressed={};enter('boulevard');
 Object.assign(p,{x:jx(1120),z:jz(270),y:0,on:true,vx:0,vz:0,vy:0});snapCam();
 toast.t=banner=fade=0;dlg=[];bcur=null;bq=[];updTriggers();
 ok('approach starts scripted reveal',!!S.run);
 const x=p.x,z=p.z,groundY=camY;keys={right:true,up:true};pressed={inv:true,jump:true,use:true,utility:true};step(dt);
 ok('camera detaches and ignores movement and inventory',!!camShot&&!!S.run&&!S.invOpen&&p.x===x&&p.z===z);
 for(let i=0;i<480;i++)step(dt);
 ok('camera reaches crown while player stays on pavement',camY<-2200&&p.x===x&&p.z===z,{camY,x:p.x,z:p.z});
 const topY=camY;for(let i=0;i<30;i++)step(dt);
 ok('holds at crown and clamps within painted bounds',Math.abs(topY-camY)<1&&camY>=room.camCfg.b.y0,camY);
 for(let i=0;i<360;i++)step(dt);
 ok('returns to Evan before the mutter',Math.abs(camY-groundY)<1&&!camShot,camY);
 ok('records reveal and Evan comments on crown and emptiness',S.flags.l3_crown_seen&&((bcur?.s||'')+bq.map(b=>b.s).join(' ')).includes('crown'));
 for(let i=0;i<600&&S.run;i++)step(dt);
 ok('script ends and restores normal player control',!S.run&&!p.kin&&!camShot);
 const old=p.x;keys={left:true};for(let i=0;i<20;i++)step(dt);ok('movement works after return',p.x<old);keys={};
 const saved=serialize();ok('saved progress remembers reveal without transient camera',saved.flags.l3_crown_seen&&!saved.camShot&&!saved.run);
 enter('tower_lobby');enter('boulevard');Object.assign(p,{x:jx(1120),z:jz(270),y:0});updTriggers();
 ok('reentry does not replay completed reveal',!S.run&&!camShot);
 // Interrupted shots must not trap the camera in another room.
 S.flags.l3_crown_seen=0;room.triggers.find(q=>q.id==='arkham_crown_reveal').inside=false;updTriggers();step(dt);enter('outskirts');snapCam();
 ok('room changes clear camera override',!camShot&&camY===0);
 return {checks};
})()
