// Prologue visual handoff and existing gameplay, evaluated by harness.py.
(() => {
  const checks = [];
  const ok = (name, passed, got) => checks.push({name, ok: !!passed, got: passed ? undefined : got});
  const dt = 1 / 60;
  const interact = () => { pressed.use = 1; step(dt); };
  const choose = index => { pressed.pick = index; step(dt); };
  const advance = () => { while (dlg.length && !dlg[0].ch) interact(); };
  const put = ({x,z}) => Object.assign(p, {x,z,y:0,vx:0,vz:0,vy:0,on:true});
  const way = label => room.things.find(o => o.label === label);
  const useAt = spot => { put(spot); interact(); };

  begin('party');
  advance();
  ok('Alex starts drunk with twelve marks and empty pockets', HERO === 'alex' && S.drunk && S.marks === 12 && !S.inv.length && rk === '0,0');
  pressed = {attack:1,dash:1,board:1}; step(dt);
  ok('the prologue still blocks fighting, dash, board and powers', !p.atk && !p.dash && !p.board && powersBlocked());

  running = true; lastTap = {k:'',t:-9};
  press('right',true); press('right',false); press('right',true); press('right',false);
  ok('double-tapping a direction respects the prologue dash restriction', !p.dash);
  pressed = {};

  const inaccessible = [];
  for (const [id, R] of Object.entries(ROOMS)) {
    enter(id);
    const image = PARTY_PLATES[R.plate];
    ok(R.name + ' uses its native plate with 2x world enlargement and room lighting',
      image.naturalWidth === R.native[0] && image.naturalHeight === R.native[1] && R.w === image.naturalWidth * 2 && R.lightCfg && R.camCfg);
    const safe = (x,z) => x >= 14 && x <= R.w-14 && z >= R.zr[0] && z <= R.zr[1] && !blocker(x,z,0);
    const arrivals = [R.spawn, ...Object.values(ROOMS).flatMap(other =>
      other.things.flatMap(o => (o.destinations || [o]).filter(d => d.to === id).map(d => d.at)))].filter(Boolean);
    const queue = [arrivals[0]], seen = new Set();
    const spots = [...R.npcs, ...R.things];
    const reached = new Set();
    const range = ({x,z}) => {
      put({x,z});
      const actor = R.npcs.find(nearNpc);
      if (actor) reached.add(actor);
      else {
        const object = R.things.find(near);
        if (object) reached.add(object);
      }
    };
    for (let i = 0; i < queue.length; i++) {
      const {x,z} = queue[i], key = x+','+z;
      if (seen.has(key) || !safe(x,z)) continue;
      seen.add(key);
      range({x,z});
      queue.push({x:x-4,z},{x:x+4,z},{x,z:z-4},{x,z:z+4});
    }
    inaccessible.push(...spots.filter(o => !reached.has(o)).map(o => o.name || o.label || o.k));
    ok(R.name + ' arrivals are walkable and outside the transition hotspots',
      arrivals.every(a => { put(a); return safe(a.x,a.z) && !R.things.some(o => o.to || o.destinations ? near(o) : false); }));
  }
  ok('every guest and interaction is reachable on the connected floor', !inaccessible.length, inaccessible);

  begin('party'); advance();
  useAt(room.npcs.find(n => n.id === 'ted')); advance(); choose(1); advance(); choose(0); advance();
  ok('Ted still repays eight marks once', S.tedPaid && S.marks === 20);
  useAt(way('Kitchen'));
  ok('living room right door leads to kitchen', rk === '1,0');
  useAt(way('Living room'));
  ok('kitchen left door leads back to living room', rk === '0,0');
  useAt(way('Walkway'));
  ok('living room left door leads to walkway', rk === '2,0');
  useAt(way('Apartment'));
  ok('walkway apartment entrance presents both room choices', dlg[0]?.ch?.map(c => c[0]).join() === 'Living room,Kitchen');
  choose(0);
  ok('apartment entrance returns to living room', rk === '0,0');
  useAt(way('Walkway')); useAt(way('Apartment')); choose(1);
  ok('apartment entrance also returns through the kitchen right door', rk === '1,0' && p.x > room.w / 2);

  useAt(room.npcs.find(n => n.id === 'erik')); advance(); choose(0); advance();
  choose(1); advance(); choose(0); advance();
  ok('Erik’s optional conversation still updates the prologue state', S.erik);
  useAt(way('Walkway'));
  ok('kitchen right door closes the apartment loop', rk === '2,0');
  useAt(room.npcs.find(n => n.id === 'sketchy')); advance();
  choose(1); advance(); choose(0); advance(); choose(0); advance(); choose(0); advance();
  ok('dealer still trades the recovered twenty marks for a vial', S.marks === 0 && S.inv.some(i => i.id === 'ichor'));
  useAt(way('Roof'));
  ok('left stair leads to the roof', rk === '2,-1');
  useAt(way('Walkway'));
  ok('roof stair returns to the walkway', rk === '2,0');
  useAt(way('Roof'));
  useAt(partySpot(376,156)); advance();
  ok('Evan speaks from the parapet to Alex on the floor', dlg[0]?.who === 'Evan' && dlg[0]?.ch?.some(c => c[1] === 'share'));
  choose(0); advance();
  ok('existing conversation completes the prologue', !running && !document.getElementById('end').hidden && document.getElementById('endh').textContent === 'Prologue complete');
  return {checks};
})()
