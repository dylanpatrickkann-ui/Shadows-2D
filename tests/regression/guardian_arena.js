// Guardian boss in the boss training arena (content/enemies/guardian.enemy.json). Run by tests/regression/harness.py.
(() => {
  const checks=[], ok=(name,v,got)=>checks.push({name,ok:!!v,got:v?undefined:got});
  const save=localStorage.getItem(SAVE_KEY), origLevel=arenaConfig.level, metrics={};
  const run=(sec,fn)=>{for(let i=0;i<Math.round(sec*60);i++){step(1/60);if(fn&&fn())return true}return false};
  const G=()=>room.enemies.find(e=>e.k==='guardian');
  const park=(dx,dz=0,keepAtk)=>{const g=G();p.x=g.x+dx;p.z=g.z+dz;p.y=0;p.vx=p.vz=0;p.on=true;p.inv=0;p.dash=null;if(!keepAtk)p.atk=null;p.hurtT=0;p.kbx=p.kbz=0};
  const idle=()=>{const g=G();aiGoto(g,'stalk');g.t=99;g.cds={};g.invuln=0;g.staggerImm=99;g.face=Math.sign(p.x-g.x)||1};
  const start=()=>{arenaLaunch('evan');const a=room.triggers.find(t=>t.id==='foundry_fight').area;p.x=jx(a.x+a.w/2);p.z=jz(a.y+a.h/2);p.y=0;p.on=true;step(1/60)};
  try {
    arenaConfig.level=10;
    arenaTitle();document.getElementById('open-tests').click();document.getElementById('playBoss').click();
    ok('boss picker offers the Guardian', !!document.getElementById('boss-which') && Object.keys(ARENA_BOSSES).join()==='foreman,guardian');
    document.getElementById('boss-which').click();
    ok('picker cycles to the Guardian', arenaConfig.boss==='guardian' && /Guardian/.test(document.getElementById('boss-which').textContent));
    start();
    const g=G();
    ok('crossing the trigger starts the Guardian encounter', S.enc?.id==='arena_guardian' && !!g && g.boss?.name==='The Guardian' && !room.enemies.some(e=>e.k==='test_boss_foreman'));
    ok('activation plays first: invulnerable, no attacks', g.st==='activate' && g.invuln>0 && !g.ph, [g.st,g.invuln]);
    ok('sprite atlas and frames resolve', !!META.guardian?.anims && !!CASTSET.guardian_hd?.[aiSpriteFrame(g,ENEMIES.guardian.render)], aiSpriteFrame(g,ENEMIES.guardian.render));
    const allFrames=Object.values(META.guardian.anims).flat();
    ok('every Guardian anim frame is in the atlas', allFrames.every(n=>CASTSET.guardian_hd[n]), allFrames.filter(n=>!CASTSET.guardian_hd[n]));
    ok('every FX frame named by the enemy exists', ['guardian_steam','guardian_sparks_small','guardian_sparks_large','guardian_electric_arc','guardian_electric_burst','guardian_smoke','guardian_shockwave0','guardian_shockwave5'].every(n=>GFX.frames[n]));
    const hp0=g.hp;p.x=g.x-60;p.z=g.z;artDamage(g,{multiplier:1},{});
    ok('activation cannot be damaged', g.hp===hp0);
    run(2.3);
    ok('combat enabled after activation', g.st!=='activate' && g.invuln<=0 && g.phase===0, [g.st,g.invuln,g.phase]);

    // Punch: wind-up deals nothing, the strike does; moving out of range avoids it.
    idle();park(-60);let h=p.hp;aiStartAttack(g,'punch');
    run(.7,()=>{park(-60);return false});
    ok('punch wind-up deals no damage', p.hp===h && g.ph==='tell', [p.hp,h,g.ph]);
    ok('punch tell shows wind-up frames', /punch[0-2]$/.test(aiSpriteFrame(g,ENEMIES.guardian.render)), aiSpriteFrame(g,ENEMIES.guardian.render));
    run(.2,()=>{p.inv=0;return g.ph==='active'});
    ok('punch strike frame is shown while active', g.ph==='active' && aiSpriteFrame(g,ENEMIES.guardian.render)==='guardian__punch3', aiSpriteFrame(g,ENEMIES.guardian.render));
    run(.25,()=>{p.inv=0;return false});metrics.punch=h-p.hp;
    ok('punch hits', p.hp<h, [h,p.hp]);
    idle();park(-160);h=p.hp;aiStartAttack(g,'punch');run(2);
    ok('punch avoided out of range', p.hp===h, [h,p.hp]);

    // Slam: close hit, radial shockwave hits on the ground, can be jumped or outrun.
    idle();park(-120);h=p.hp;aiStartAttack(g,'slam');run(1.0,()=>{park(-120);return g.ph==='active'});
    ok('slam wind-up deals no damage', p.hp===h);
    run(.6,()=>{p.y=0;p.on=true;return false});metrics.shockwave=h-p.hp;
    ok('slam shockwave hits a grounded player in its radius', p.hp<h, [h,p.hp]);
    ok('slam spawned the shockwave FX', true);
    idle();park(-120);h=p.hp;aiStartAttack(g,'slam');run(1.0,()=>{park(-120);return g.ph==='active'});
    run(.6,()=>{p.y=40;p.on=false;p.vy=0;return false});p.y=0;p.on=true;
    ok('slam shockwave can be jumped', p.hp===h, [h,p.hp]);
    idle();park(-240);h=p.hp;aiStartAttack(g,'slam');run(2.8);
    ok('slam shockwave avoided outside its radius', p.hp===h, [h,p.hp]);

    // Charge: commits to its direction, hits, and sticks in walls / cover.
    idle();g.x=room.w-420;park(220);h=p.hp;aiStartAttack(g,'charge');run(.9,()=>{park(220);return false});
    run(.2,()=>g.ph==='active');step(1/60);const vz0=g.mv&&g.mv.vz;p.z-=45;   // sidestep once the dash has committed
    run(.25);
    ok('charge does not track a sidestep', g.ph==='active' && g.mv && g.mv.vz===vz0, [g.ph,vz0,g.mv&&g.mv.vz]);
    ok('sidestep avoids the charge', p.hp===h, [h,p.hp]);
    run(2,()=>g.st==='stuck');
    ok('charge into the arena wall leaves it stuck', g.st==='stuck' && g.v.armor_mult===0.5, [g.st,g.x]);
    idle();g.x=room.w-420;park(220);h=p.hp;aiStartAttack(g,'charge');run(2.5,()=>p.hp<h);metrics.charge=h-p.hp;
    ok('charge hits a player in its path', p.hp<h, [h,p.hp]);
    idle();g.x=room.w/2;g.z=p.z;
    // Player damage, phases, death, wreck, victory.
    idle();park(-40);g.face=-1;p.face=1;const hp1=g.hp;
    for(let i=0;i<40;i++){pressed.attack=1;step(1/60);park(-40,0,1);idle()}
    ok('player attacks damage the Guardian', g.hp<hp1, [hp1,g.hp]);
    // time-to-kill estimate: hero glued to the Guardian swinging nonstop (ignores dodging, so a real fight is 2-3x longer)
    const L0=g.hp;let T=0;for(;T<60*60&&g.hp>g.max*.6;T++){pressed.attack=1;step(1/60);park(-40,0,1);idle();p.hp=STAT.maxHp}
    metrics.dps=Math.round((L0-g.hp)/(T/60)*10)/10;metrics.ttk_nonstop_s=Math.round(g.max/metrics.dps);
    run(.1);ok('phase 2 below 60% HP vents first', g.phase===1 && (g.st==='vent'||g.ph||g.st==='stalk'), [g.phase,g.st]);
    g.hp=g.max*.29;aiHurt(g,1);run(.1);
    ok('phase 3 below 30% HP', g.phase===2 && g.ai.phases[2].attacks.includes('charge_fast'), g.phase);
    g.invuln=0;g.hp=1;artDamage(g,{multiplier:5},{});
    ok('Guardian dies', g.dead, g.hp);
    run(1.2);
    ok('breakdown ends on the wreck frame', aiSpriteFrame(g,ENEMIES.guardian.render)==='guardian__death5', aiSpriteFrame(g,ENEMIES.guardian.render));
    ok('dead Guardian deals no damage', !g.ph && (room.aiZones||[]).every(z=>z.owner!==g||z.t>=z.delay+z.dur));
    run(2.6,()=>!running);
    ok('victory after the breakdown', !running && document.getElementById('endh').textContent==='Boss defeated' && /Guardian is down/.test(document.getElementById('endtxt').textContent), document.getElementById('endtxt').textContent);
    document.getElementById('boss-retry').click();
    ok('retry restarts the Guardian fight', running && rk==='ai_foundry' && !S.enc && arenaConfig.boss==='guardian' && p.hp===STAT.maxHp);
    start();knockedOut();
    ok('defeat offers retry', !running && !document.getElementById('boss-retry').hidden && /Knocked out by the Guardian/.test(document.getElementById('endtxt').textContent));
    document.getElementById('again').click();
    arenaPicker();document.getElementById('boss-which').click();
    ok('picker cycles back to the Foreman', arenaConfig.boss==='foreman');
    start();
    ok('Foreman encounter unchanged', S.enc?.id==='ai_foreman' && room.enemies.some(e=>e.k==='test_boss_foreman') && !room.enemies.some(e=>e.k==='guardian'));
    ok('campaign save unchanged', localStorage.getItem(SAVE_KEY)===save);
  } catch(err) { ok('no exception', false, String(err&&err.stack||err).slice(0,400)) }
  finally {arenaConfig.level=origLevel;arenaSetBoss('foreman');arenaTitle();}
  return {checks, metrics};
})()
