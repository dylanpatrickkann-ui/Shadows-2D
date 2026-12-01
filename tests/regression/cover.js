// Real engine cover collision and landing probes.
(()=>{
  const checks=[],ok=(name,value)=>checks.push({name,ok:!!value});
  HERO='evan';begin('errand');enter('market_crossing');
  const cover=room.blocks.filter(b=>b.blocksDrone);
  ok('two authored crate stacks block drone charges',cover.length===2);
  for(const b of cover){
    const x=b.x+b.w/2,z=b.z+b.d/2;
    ok('crate has a standable top',groundAt(x,z,b.h+5)===b.h);
    Object.assign(p,{x,z,y:b.h+20,vy:-50,vx:0,vz:0,on:false});
    for(let i=0;i<30;i++)step(1/60);
    ok('Evan lands on crate',Math.abs(p.y-b.h)<1&&p.on);
    const e={k:'construct_drone',x:b.x-35,z,x0:0,x1:room.w};
    initEnemy(e);Object.assign(e,{x:b.x-35,z,y:36,state:'charge',t:1,cvx:370,cvz:0});
    const hp=p.hp;updDrone(e,.2);
    ok('charge stops before cover and stalls',e.state==='stall'&&e.x<b.x);
    ok('cover collision does not hurt Evan',p.hp===hp);
    e.x=b.x-35;e.z=z;e.y=b.h+10;e.state='charge';e.t=1;
    ok('charge above cover clears it',!moveDroneCharge(e,.2)&&e.x>b.x);
  }
  return {checks};
})()
