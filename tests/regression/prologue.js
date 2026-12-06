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
  // the rooftop is a cinematic (content/levels/prologue_party/cinematics): play it through, picking choices by label
  const playRoof = pick => { let seen = null, guard = 0;
    while ((S.cine || dlg.length) && running && guard++ < 4000) {
      if (dlg[0]?.ch && !S.cine?.block) { seen = seen || dlg[0].ch.map(c => c[0]); const i = dlg[0].ch.findIndex(c => c[0] === pick); choose(i < 0 ? 0 : i); }
      else if (dlg.length && !S.cine?.block) interact(); else step(dt); }
    return seen; };

  begin('party');
  ok('campaign and runtime lookup both identify the authored prologue',
    CAMPAIGN.levels[0] === 'prologue_party' && LEVEL_BY_ID.prologue_party === 'party' &&
    PROLOGUE.rooms.length === 4 && serialize().level === 'prologue_party');
  ok('arrival dialogue preserves the speaker order', dlg.map(line => line.who).join(',') === 'Alex,Alex,');
  advance();
  ok('Alex starts drunk with twelve marks and empty pockets', HERO === 'alex' && S.drunk && S.marks === 12 && !S.inv.length && rk === '0,0' && S.party.join() === 'alex' && p.x === 120 && Math.abs(p.z - 70) < .001);
  pressed = {attack:1,dash:1,board:1}; step(dt);
  ok('the prologue still blocks fighting, dash, board and powers', !p.atk && !p.dash && !p.board && powersBlocked() &&
    toast.s === 'Not at a party, man.');
  pressed.jump = 1; step(dt);
  ok('jump remains available', !p.on && p.vy > 0);

  running = true; lastTap = {k:'',t:-9};
  press('right',true); press('right',false); press('right',true); press('right',false);
  ok('double-tapping a direction respects the prologue dash restriction', !p.dash);
  pressed = {};

  const plateSizes = {
    '0,0': [1935, 812, 966, 406],
    '1,0': [1938, 811, 968, 404],
    '2,0': [1888, 833, 944, 416],
    '2,-1': [1888, 833, 944, 416],
  };
  const inaccessible = [];
  for (const [id, R] of Object.entries(ROOMS)) {
    enter(id);
    const {image,height,lighting} = R.painting;
    const [sourceWidth, sourceHeight, roomWidth, roomHeight] = plateSizes[id];
    ok(R.name + ' loads its original painting at the authored room scale',
      (AM.byImg.get(image) || '').startsWith('art/source/') && image.src.endsWith(AM.byImg.get(image)) && image.naturalWidth === sourceWidth &&
      image.naturalHeight === sourceHeight && R.w === roomWidth &&
      Math.abs(height - roomHeight) < .001 && lighting && R.lightCfg && R.camCfg.zoom === 1);
    const safe = (x,z) => x >= 14 && x <= R.w-14 && z >= R.zr[0] && z <= R.zr[1] && !blocker(x,z,0);
    const arrivals = Object.values(R.spawns);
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
  ok('Ted still repays eight marks once', S.flags.prologue_ted_paid && S.marks === 20 && S.earned === 0);
  useAt(room.npcs.find(n => n.id === 'ted')); advance();
  ok('Ted removes the debt choice on a repeat conversation', !dlg[0].ch.some(c => c[1] === 'pay') && S.marks === 20);
  choose(1); advance();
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
  ok('Erik’s optional conversation still updates the prologue state', S.flags.prologue_erik);
  useAt(room.npcs.find(n => n.id === 'erik'));
  ok('Erik remembers the agreement on a subsequent conversation', dlg[0]?.s === "Tomorrow. Steamworks. Don't forget.");
  advance();
  useAt(way('Walkway'));
  ok('kitchen right door closes the apartment loop', rk === '2,0');
  useAt(room.npcs.find(n => n.id === 'sketchy')); advance();
  choose(1); advance(); choose(0); advance(); choose(0); advance(); choose(0); advance();
  ok('dealer still trades the recovered twenty dollars for a vial', S.marks === 0 && S.flags.prologue_ichor_bought && S.inv.length === 1 && S.inv[0].name === 'Ichor vial');
  useAt(room.npcs.find(n => n.id === 'sketchy'));
  ok('the dealer does business once', !dlg[0]?.ch && dlg[0]?.s === 'Already did business. Go back to your party.' && S.inv.length === 1);
  advance();
  useAt(way('Roof'));
  ok('left stair leads to the roof', rk === '2,-1');
  useAt(way('Walkway'));
  ok('roof stair returns to the walkway', rk === '2,0');
  useAt(way('Roof'));
  useAt({x:752,z:76});
  ok('talking to Evan starts the rooftop cinematic', S.cine?.id === 'prologue_rooftop_sit');
  let roofChoices = []; { let g = 0; while (S.cine && g++ < 4000) { if (dlg[0]?.ch && !S.cine.block) { roofChoices.push(dlg[0].ch.map(c => c[0])); if (dlg[0].ch.some(c => c[0] === 'Yo. Want a hit?')) break; choose(0); } else if (dlg.length && !S.cine.block) interact(); else step(dt); } }
  ok('Evan speaks from the parapet beside Alex and the vial offer is available', roofChoices.at(-1)?.includes('Yo. Want a hit?') && roofChoices[0]?.includes("What're you drawing?"), roofChoices);
  playRoof('Yo. Want a hit?');
  ok('the exchange ended on "Just one more."', S.flags.roof_ichor_offer_offered && S.flags.prologue_rooftop_evan_completed);
  ok('existing conversation completes the prologue', !running && !document.getElementById('end').hidden && document.getElementById('endh').textContent === 'Prologue complete');
  ok('completion lists the vial and Erik agreement', document.getElementById('endtxt').textContent ===
    'Alex found Evan on the roof. In his pocket: Ichor vial. And a maybe with Erik. Next: Level 1, the morning after.');

  begin('party'); advance(); useAt(way('Walkway'));
  const street = room.things.find(o => o.k === 'note');
  useAt(street);
  ok('the street stairs are an inspection, with no street transition', rk === '2,0' &&
    dlg.map(line => line.s).join('|') === "The stairs keep going down to the street.|Alex isn't leaving without Evan.");
  advance();
  useAt(room.npcs.find(n => n.id === 'sketchy')); advance();
  choose(1); advance(); choose(0); advance(); choose(0); advance();
  ok('the full-price choice is absent when Alex has only twelve marks', !dlg[0].ch.some(c => c[1] === 'buy_full'));
  choose(0); advance(); choose(0); advance();
  ok('the low-funds branch buys only a half vial', S.marks === 0 && S.inv.length === 1 && S.inv[0].name === 'Ichor (half vial)');
  const saved = serialize();
  saved.level = 'party'; // old saves used the runtime key
  ok('legacy level keys still restore balance, inventory and dialogue flags', loadGame(saved) &&
    LEVEL === 'party' && S.marks === 0 && S.inv[0]?.name === 'Ichor (half vial)' && S.flags.prologue_ichor_bought);

  begin('party'); advance(); useAt(way('Walkway')); useAt(way('Roof'));
  useAt({x:752,z:76});
  { let g = 0, offers = []; while (S.cine && g++ < 4000) { if (dlg[0]?.ch && !S.cine.block) { offers.push(...dlg[0].ch.map(c => c[0])); if (dlg[0].node === 'contact') break; choose(0); } else if (dlg.length && !S.cine.block) interact(); else step(dt); }
    ok('the rooftop offer is hidden without ichor', dlg[0]?.node === 'contact' && !offers.includes('Yo. Want a hit?'), offers); }
  playRoof('Stay beside him.');
  ok('the no-purchase ending has the original empty-inventory text', !running && document.getElementById('endtxt').textContent ===
    'Alex found Evan on the roof. He left the party with nothing but a headache. Next: Level 1, the morning after.');
  return {checks};
})()
