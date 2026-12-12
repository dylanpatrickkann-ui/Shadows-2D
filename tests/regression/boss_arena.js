// Isolated training arena: run with the existing headless regression harness.
(() => {
  const checks=[], ok=(name,v,got)=>checks.push({name,ok:!!v,got:v?undefined:got});
  const save=localStorage.getItem(SAVE_KEY), origLevel=arenaConfig.level, origBoss=arenaConfig.boss;
  try {
    // Pure renderer probe: no production atlas or graphics loading required.
    const render={exposed_state:'core_exposed',sheet:{fps:8,anims:{idle:['i0','i1'],sweep_tell:['t0','t1'],core_exposed:['c0'],hurt:['h0'],defeat:['d0','d1']}}};
    const visual={dead:false,pose:'idle',st:'idle',stT:.15,t:1,flash:0,ph:null};
    ok('illustrated idle loops on simulation clock',aiSheetFrame(visual,render)==='i1');
    ok('illustrated hurt selects distinct pose',aiSheetFrame({...visual,flash:.1},render)==='h0');
    ok('hit flash does not hide tell',aiSheetFrame({...visual,ph:'tell',pose:'sweep_tell',stT:.8,t:.2,flash:.1},render)==='t1');
    ok('hit flash does not hide core',aiSheetFrame({...visual,st:'core_exposed',pose:'core_exposed',flash:.1},render)==='c0');
    ok('defeat holds last illustrated frame',aiSheetFrame({...visual,dead:true,deadT:1},render)==='d1');
    arenaConfig.boss='foreman';arenaTitle();
    const visibleOverlay=()=>[...document.querySelectorAll('.ov')].filter(el=>!el.hidden).map(el=>el.id).join(',');
    const testIds=['playAI','playUT','playCT','playL5T','playI1','play6','playHE','playBay','playSKY','playWLD','playIMP','playBoss'];
    ok('main title excludes all test environments',visibleOverlay()==='start'&&testIds.every(id=>document.getElementById(id).closest('.ov').id==='test-select'));
    document.getElementById('open-tests').click();
    ok('testing submenu exclusively visible with all original launchers',visibleOverlay()==='test-select'&&testIds.every(id=>typeof document.getElementById(id).onclick==='function'));
    document.getElementById('tests-back').click();
    ok('testing back returns to main',visibleOverlay()==='start');
    document.getElementById('open-tests').click();
    document.getElementById('playBoss').click();
    ok('boss picker is a third layer',visibleOverlay()==='boss-select');
    document.getElementById('boss-back').click();
    ok('boss picker back returns to testing',visibleOverlay()==='test-select');
    document.getElementById('playUT').click();
    ok('utility test launches and closes all title overlays',LEVEL==='utiltest'&&running&&visibleOverlay()==='');
    arenaTitle();
    document.getElementById('open-tests').click();
    document.getElementById('playBoss').click();
    ok('title opens character selection', !document.getElementById('boss-select').hidden && document.getElementById('boss-heroes').children.length===arenaRoster().length);
    arenaConfig.level=10;
    for(const id of arenaRoster()){
      arenaLaunch(id);
      ok(id+': solo and direct to foundry',HERO===id && S.party.length===1 && S.party[0]===id && rk==='ai_foundry' && room.exits.length===0 && !S.enc);
      ok(id+': configured level, full HP, all owned Arts known', CH().level===Math.min(10,CAMPAIGN.level_cap) && p.hp===STAT.maxHp && Object.values(ABILITIES).filter(a=>a.id&&owns(a,id)).every(a=>knows(id,a.id)));
      ok(id+': powers available, no default modifiers',artOpen(id)&&!powersBlocked()&&!S.dis.has('offense')&&!CH().mods.length);
      ok(id+': cannot overwrite campaign',saveGame()===false && localStorage.getItem(SAVE_KEY)===save);
    }
    arenaLaunch('alex');
    ok('Alex can access Devour and time stop',knows('alex','devour')&&knows('alex','time_stop'));
    const a=room.triggers.find(t=>t.id==='foundry_fight').area;
    p.x=jx(a.x+a.w/2);p.z=jz(a.y+a.h/2);p.y=0;p.on=true;step(1/60);
    ok('walking into fight starts existing boss',S.enc?.id==='ai_foreman'&&room.enemies.some(e=>e.k==='test_boss_foreman'));
    const slots=[...CH().loadout]; CH().sanity=0;CH().cds={time_stop:99};p.hp=1;
    arenaLaunch('alex',true);
    ok('retry restores fresh resources and encounter, preserves slots',p.hp===STAT.maxHp&&CH().sanity>0&&!Object.keys(CH().cds).length&&!S.enc&&JSON.stringify(CH().loadout)===JSON.stringify(slots));
    knockedOut();
    ok('defeat shows retry',!running&&!document.getElementById('end').hidden&&!document.getElementById('boss-retry').hidden);
    document.getElementById('boss-retry').click();
    ok('retry button returns to fight staging',running&&rk==='ai_foundry'&&p.hp===STAT.maxHp);
    finish();
    ok('victory returns retry overlay',!running&&document.getElementById('endh').textContent==='Boss defeated');
    document.getElementById('again').click();
    ok('return to title hides training controls',!document.getElementById('start').hidden&&document.getElementById('boss-tools').hidden);
    arenaPicker();
    document.getElementById('boss-encounter').click();
    ok('boss picker selects Dock Guardian',arenaConfig.boss==='guardian'&&document.getElementById('boss-encounter').textContent.includes('Dock Guardian'));
    arenaLaunch('evan');
    ok('Guardian staging has optional cargo but no Foreman breaker',room.props.some(p=>p.telekinesis?.target==='guardian')&&!room.props.some(p=>p.id==='foundry_breaker'));
    const trigger=room.triggers.find(t=>t.id==='foundry_fight').area;
    p.x=jx(trigger.x+trigger.w/2);p.z=jz(trigger.y+trigger.h/2);p.y=0;p.on=true;step(1/60);
    const g=room.enemies.find(e=>e.k==='guardian');
    ok('Guardian encounter starts with one boss',!!g&&room.enemies.length===1&&g.boss?.name==='Dock Guardian');
    if(g){
      ok('Guardian has exactly three attacks and one phase',g.ai.phases.length===1&&Object.keys(g.ai.attacks).sort().join(',')==='hydraulic_sweep,interception_charge,piston_slam');
      const armor=enemyStats(g).armor;
      ok('Guardian armored but never invulnerable by default',armor>0&&!g.invuln);
      aiGoto(g,'stalk');
      ok('ordinary hit stagger opens power assembly',aiStagger(g,.2)&&g.st==='core_exposed'&&g.t>=1.8&&enemyStats(g).armor===0);
      aiGoto(g,'stalk');
      ok('leaving exposure restores armor',enemyStats(g).armor===armor);
      aiStartAttack(g,'piston_slam');aiPhase(g,'recover');aiNextPhase(g);
      ok('slam creates natural no-TK core window',g.st==='core_exposed'&&!g.ph&&enemyStats(g).armor===0);
      aiGoto(g,'stalk');aiStartAttack(g,'interception_charge');aiPhase(g,'active');
      const blocked=g.ai.attacks.interception_charge.active.move.on_blocked;
      aiGoto(g,blocked);
      ok('charge collision destination opens core',blocked==='core_exposed'&&enemyStats(g).armor===0);
      ok('optional cargo stagger configured',g.ai.stagger.cargo_s>0);
    }
    arenaLaunch('evan',true);
    ok('Guardian retry preserves selected boss and resets encounter',arenaConfig.boss==='guardian'&&!S.enc&&p.hp===STAT.maxHp&&room.props.some(p=>p.telekinesis?.target==='guardian'));
    finish();
    ok('Guardian result names selected boss and leaves save intact',document.getElementById('endtxt').textContent.includes('Dock Guardian')&&localStorage.getItem(SAVE_KEY)===save);
    arenaConfig.boss='foreman';
    HERO='evan';begin('aitest');
    ok('original AI test still starts in yard',rk==='ai_yard'&&S.party.length===1);
    ok('campaign save unchanged',localStorage.getItem(SAVE_KEY)===save);
  } finally {arenaConfig.level=origLevel;arenaConfig.boss=origBoss;arenaTitle();}
  return {checks};
})()
