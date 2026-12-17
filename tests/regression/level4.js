// Level 4 bedroom (first pass) probes: construction, scale, sorting, anchoring, states, lighting.
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const start = () => { HERO = 'alex'; begin('sneak'); keys = {}; pressed = {}; toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; };
  const P = id => room.props.find(q => q.id === id);
  const fr = id => HF(propSprite(P(id)));
  start(); draw();
  ok('Level 4 starts in Alex\'s bedroom, 3x fixed, lit', rk === 'alex_bedroom' && V.zoom === 3 && room.camCfg.mode === 'fixed' && V.lit, { rk, z: V.zoom });
  ok('interior atlas loaded and every placed sprite resolves', ENVOK() && room.props.every(q => !q.env || HF(propSprite(q))) && room.bg.every(e => !e.sprite || HF(e.sprite)), room.props.filter(q => q.env && !HF(q.env)).map(q => q.env));
  ok('room proportions: 192 wide, 100 wall, 72 floor depth (engine px)', Math.abs(room.w - 192) <= 1 && Math.abs((room.camCfg.b.y1 - room.camCfg.b.y0) - 174) <= 3 && Math.abs((room.floorY[1] - room.floorY[0]) - 72) <= 1, { w: room.w, b: room.camCfg.b });
  {
    const h = q => fr(q).h, w = q => fr(q).w;
    ok('scale vs Alex (66): door 78-85, desk 48-60 wide and ~30 high, bed 74-82 long, lamp 15-22, stereo 20-28', h('bedroom_door') >= 78 && h('bedroom_door') <= 85 && w('workbench') >= 48 && w('workbench') <= 60 && Math.abs(h('workbench') - 30) <= 2 && w('bed') >= 74 && w('bed') <= 82 && h('desk_lamp') >= 15 && h('desk_lamp') <= 22 && w('stereo') >= 20 && w('stereo') <= 28,
      { door: h('bedroom_door'), desk: [w('workbench'), h('workbench')], bed: w('bed'), lamp: h('desk_lamp'), stereo: w('stereo') });
  }
  // whole room in frame, every free floor cell reachable, every interaction reachable
  {
    const b = room.camCfg.b, a = w2s(b.x0, b.y0), c = w2s(b.x1, b.y1);
    ok('whole room inside the viewport, centred', a.x >= 0 && c.x <= V.vw && a.y >= 0 && c.y <= V.vh && Math.abs((a.x + c.x) / 2 - V.vw / 2) <= 1, { a, c });
    const [z0, z1] = zr(), G = 3, seen = new Set(), q = [[Math.round(p.x / G), Math.round(p.z / G)]], cells = [];
    const free = (x, z) => x >= 14 && x <= RW() - 14 && z >= z0 && z <= z1 && !blocker(x, z, 0);
    while (q.length) { const [i, j] = q.pop(), k = i + ',' + j; if (seen.has(k)) continue; seen.add(k); if (!free(i * G, j * G)) continue; cells.push([i * G, j * G]); q.push([i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]); }
    let total = 0; for (let x = 15; x <= RW() - 14; x += G) for (let z = Math.ceil(z0 / G) * G; z <= z1; z += G) if (free(x, z)) total++;
    ok('every free floor cell reachable from the start (no trapped pockets)', cells.length >= total - 3, { reach: cells.length, total });
    const reach = ar => cells.some(([x, z]) => { const X = x / K, Y = FY0 + z / K; return X >= ar.x && X <= ar.x + ar.w && Y >= ar.y && Y <= ar.y + ar.h; });
    const bad = room.triggers.filter(t => !reach(t.area)).map(t => t.id);
    ok('every interaction can be reached', !bad.length, bad);
    ok('walkway behind the bed to the window and nightstand', cells.some(([x, z]) => x < 70 && z < 36) && cells.some(([x, z]) => x > 140 && z < 20), null);
  }
  // depth sorting by feet/base; tabletop props follow the desk; wall layer never sorted
  {
    const bed = P('bed'), desk = P('workbench');
    p.x = jx(30); p.z = jz(208); ok('Alex behind the bed sorts before it', heroKey() < bed.zf, { k: heroKey(), bed: bed.zf });
    p.x = jx(112); p.z = jz(236); ok('Alex in front of the desk sorts after it and its tabletop props', heroKey() > Math.max(...room.props.filter(q => q.top).map(q => q.zf)), heroKey());
    const tops = room.props.filter(q => q.top && q.top.of === 'workbench'), topY = sy(desk.zf, 0) - fr('workbench').h;
    ok('tabletop props sit on the desk top and sort right after the desk', tops.length >= 5 && tops.every(q => Math.abs(propBase(q).y - topY - q.top.inset) < .01 && q.zf > desk.zf && q.zf < desk.zf + .1), tops.map(q => [q.id, propBase(q).y, topY]));
    ok('decor clutter is not collision', ['clothes_pile', 'board', 'headphones', 'salvage_box'].every(id => !room.blocks.some(b => b.prop && b.prop.id === id)), null);
  }
  // state swaps keep size and anchor; lighting follows the lamp flag
  {
    const snap = id => { const f = fr(id), b = propBase(P(id)); return [f.w, f.h, Math.round(b.x), Math.round(b.y)].join(); };
    const s0 = ['window', 'chair'].map(snap); S.flags.l4_bedroom_window_open = 1; S.flags.l4_hoodie_taken = 1;   // the chair goes plain when Alex picks the hoodie up (start of dressing)
    const s1 = ['window', 'chair'].map(snap), spr = ['window', 'chair'].map(id => propSprite(P(id)));
    ok('window and chair states swap sprites without moving', String(s0) === String(s1) && spr[0] === 'bedroom_window_open' && spr[1] === 'chair_hoodie_plain', { s0, s1, spr });
    delete S.flags.l4_bedroom_window_open; delete S.flags.l4_hoodie_taken;
    const door0 = HF('bedroom_door_closed'), door1 = HF('bedroom_door_open');
    ok('door open/closed share one canvas', door0.w === door1.w && door0.h === door1.h, [door0, door1]);
    const L = room.lightCfg.sources[0], lamp = P('desk_lamp'), lb = propBase(lamp);
    ok('lamp light sits at the lamp head on the desk', Math.abs(L.x - (lb.x - 5 * 1)) < 6 && sy(L.z, L.h) < lb.y && sy(L.z, L.h) > lb.y - 22, { L: [L.x, sy(L.z, L.h)], lb });
    start(); const t = room.triggers.find(q => q.id === 'lamp_a'); p.x = jx(t.area.x + t.area.w / 2); p.z = jz(t.area.y + t.area.h / 2); step(DT); pressed.use = 1; step(DT);
    ok('E at the lamp switches it off through l4_bedroom_lamp_off', S.flags.l4_bedroom_lamp_off && !lightOn(room.lightCfg.sources[0]), S.flags);
  }
  // movement unchanged by lighting and camera
  {
    const trace = plain => { start(); if (plain) { room.lightCfg = null; room.camCfg.zoom = 1; } p.x = jx(66); p.z = jz(218); const out = [];
      for (const [k, n] of [['left', 40], ['up', 20], ['jump', 1], ['right', 80], ['down', 25]]) for (let i = 0; i < n; i++) { keys = { [k]: true }; if (k === 'jump' && !i) pressed.jump = 1; step(DT); draw(); out.push([p.x, p.z, p.y].map(v => v.toFixed(3)).join()); }
      keys = {}; return out.join('|'); };
    ok('movement/collision/jumping identical with and without camera zoom and lighting', trace(false) === trace(true), null);
  }

  // Raised fire escape: camera follows height, rung hold is kinematic, and the original story exit still unlocks.
  {
    start();
    S.flags.l4_bedroom_escaped = 1;
    p.x = jx(47.73); p.z = jz(248.18); p.y = jx(99.55);
    enter('fire_escape'); p.on = true; snapCam(); draw();
    const topCam = camTargetY(), high = p.y;
    p.y = 0; const groundCam = camTargetY(); p.y = high; snapCam();
    ok('fire escape camera follows elevation at 3x', V.zoom === 3 && room.camCfg.followHeight && groundCam > topCam + 30, {topCam, groundCam});
    const ladders = room.props.filter(q => q.id === 'ladder' || q.id.startsWith('ladder_upper_'));
    ok('ladder repeats native modules', ladders.length === 4 && ladders.every(q => HF(propSprite(q))), ladders.length);
    p.x = jx(114.55); p.z = jz(248.18); p.y = high; p.on = true;
    const tr = room.triggers.find(q => q.id === 'climb_down');
    runEffects(tr.effects, tr);
    let rungFrames = 0, maxDrift = 0, ran = 0;
    for (let i = 0; i < 60 * 55 && S.run; i++) {
      step(DT); ran++;
      if (S.run?.cur?.bark?.text === 'Okay. Easy. Just drop.') {
        rungFrames++; maxDrift = Math.max(maxDrift, Math.abs(p.y - jx(40.91)), Math.abs(p.x - jx(121.36)));
      }
    }
    ok('bottom rung remains fixed during the anticipation bark', rungFrames > 10 && maxDrift < .2, {rungFrames, maxDrift});
    ok('dumpster sequence completes and releases control', !S.run && !p.kin && !p.hideBelow && S.flags.l4_dumpster_collapsed && S.flags.l4_dumpster_sequence_complete && Math.abs(p.y) < 1, {ran, y:p.y, flags:S.flags, kin:p.kin});
  }
  return { checks };
})()
