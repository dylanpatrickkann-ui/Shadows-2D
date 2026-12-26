// Level 4 scene pass probes: plays the whole level headless (design/levels/level4_handoff/INTEGRATION_TESTS.md).
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60, said = [], barks = [];
  { const qb = queueBark; queueBark = (who, s) => { barks.push(s); qb(who, s); }; }
  let plan = [];                                    // choice indices to pick, in order (default 0)
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const start = () => { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} HERO = 'alex'; begin('sneak'); keys = {}; pressed = {}; quiet(); bcur = null; bq = []; said.length = 0; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (dlg.length) { const d = dlg[0]; said.push((d.who || '') + ': ' + d.s); if (d.ch) d.sel = plan.length ? plan.shift() : 0; pressed.use = 1; } step(DT); } };
  const settle = (max = 4000) => { let n = 0; while ((S.run || dlg.length) && n < max) { tick(); n++; } tick(2); return n; };
  const T = id => room.triggers.find(q => q.id === id);
  // stand somewhere free inside an area (JSON px), then press E
  const standIn = a => { for (let y = a.y + a.h / 2, k = 0; k < 2; k++) for (let fx = .5; fx <= .95; fx += .05) for (const sx of [1, -1]) {
      const X = a.x + a.w * (sx > 0 ? fx : 1 - fx), Y = a.y + a.h * (k ? .8 : .5); const x = jx(X), z = jz(Y); const [z0, z1] = zr();
      if (z >= z0 && z <= z1 && !blocker(x, z, p.y)) { p.x = x; p.z = z; p.vx = p.vz = 0; return true; } } return false; };
  const press = id => { const tr = T(id); if (!tr || !standIn(tr.area)) return false; step(DT); updTriggers(); if (!S.atInspect || S.atInspect.id !== id) return false; pressed.use = 1; step(DT); return true; };
  const atDoor = id => { const ex = room.exits.find(e => e.id === id); standIn(ex.area); step(DT); updExits(0); return S.atDoor === ex; };
  const useDoor = id => { if (!atDoor(id)) return false; pressed.use = 1; step(DT); return true; };
  const npc = id => (room.npcs || []).find(n => n.id === id);
  const shown = id => npcsHere().some(n => n.id === id);

  start();
  ok('starts in Alex\'s bedroom at night (window view is the night layer)', rk === 'alex_bedroom' && room.bg.some(e => e.exterior === 'night'), rk);
  ok('hallway door locked before Evan\'s message', exitLocked(room.exits.find(e => e.id === 'to_hall')), null);
  ok('Darcy not in Alex\'s room before the interruption', !shown('darcy_interrupt'), null);

  // 01 diagnosis
  ok('E at the stereo starts the diagnosis beat', press('stereo_diagnose') && !!S.run, S.atInspect && S.atInspect.id);
  { const x0 = p.x; keys = { left: true }; for (let i = 0; i < 5; i++) step(DT); keys = {}; ok('player input ignored during the scripted beat', !S.run || Math.abs(p.x - x0) < 6 || S.run.ax, p.x - x0); }
  settle();
  ok('diagnosis lines play and set l4_stereo_inspected; control returns', S.flags.l4_stereo_inspected && !S.run && !dlg.length && said.some(s => s.includes('Variable capacitor')), said.slice(-3));
  said.length = 0; press('look_stereo'); settle();
  ok('stereo diagnosis never repeats (second E is a bark)', !said.length && !S.run, said);

  // 01 window + spray -> Darcy
  press('spray_window_first'); settle();
  ok('bodyspray before the window: bark only, no Darcy', !S.flags.l4_darcy_at_door && !shown('darcy_interrupt'), S.flags);
  press('window_a');
  ok('window opens (state flag)', S.flags.l4_bedroom_window_open && propSprite(room.props.find(q => q.id === 'window')) === 'bedroom_window_open', null);
  plan = [1, 0, 2];                                   // canonical route: "Outside?" (B), "Then close the door." (D)
  ok('bodyspray with the window open starts the interruption', press('spray_interrupt'), null);
  let doorDuring = null, darcyDuring = false;
  for (let i = 0; i < 4000 && (S.run || dlg.length); i++) { if (dlg.length && dlg[0].who === 'Darcy' && !darcyDuring) { darcyDuring = shown('darcy_interrupt'); doorDuring = propSprite(room.props.find(q => q.id === 'bedroom_door')); } tick(); }
  tick(2);
  ok('Darcy stands in the open doorway during the interruption', darcyDuring && doorDuring === 'bedroom_door_open', { darcyDuring, doorDuring });
  ok('canonical novel lines on the default route', ['Oh. I thought you were Mom.', 'Where else am I supposed to do it? Outside?', 'If I can smell it, so can she.', "It's your turn."].every(l => said.some(s => s.includes(l))), said);
  ok('Evan\'s message follows; flags l4_darcy_interrupt_complete + l4_evan_message_read; control back', S.flags.l4_darcy_interrupt_complete && S.flags.l4_evan_message_read && !S.run && said.some(s => s.includes('Five thousand bucks')), S.flags);
  ok('Darcy leaves Alex\'s room (relocates)', !shown('darcy_interrupt') && propSprite(room.props.find(q => q.id === 'bedroom_door')) === 'bedroom_door_closed', null);

  // 02 gear: hoodie and board are flags, never items
  const inv0 = S.inv.length;
  press('take_hoodie'); settle(); press('take_board'); press('take_board'); tick(5);
  ok('hoodie and board collected once, no duplicate items', S.flags.l4_hoodie_collected && S.flags.l4_board_collected && S.inv.length === inv0, S.inv);
  ok('board prop removed, chair shows the plain state', !cond(room.props.find(q => q.id === 'board').cond) && propSprite(room.props.find(q => q.id === 'chair')) === 'chair_hoodie_plain', null);
  said.length = 0; press('window_darcy'); tick(3);
  ok('window escape refused until Darcy is asked', !S.flags.l4_bedroom_escaped && !S.run, null);

  // 03 hallway
  ok('bedroom door now leads to the hallway', useDoor('to_hall') && rk === 'upstairs_hallway', rk);
  ok('hallway: fixed 3x camera, lit, whole width in view', room.camCfg.zoom === 3 && room.lightCfg && V.vw / 3 >= room.w - 1, room.w);
  { const f0 = JSON.stringify(S.flags); said.length = 0; press('father_photo'); settle();
    ok('father photograph: exact line, optional (no flag, no gate)', said.some(s => s === 'Alex: A photo of Dad. I... I wish I could remember him.') && JSON.stringify(S.flags) === f0, said); }
  { barks.length = 0; press('stairwell_bark'); tick(3);
    ok('stairwell is a non-progression bark (no exit to the bar)', !room.exits.some(e => /bar|down/.test(e.to_room)) && barks.includes('Nope. Not happening.'), barks); }

  // 04 Darcy's doorway
  ok('Darcy\'s door leads to her room', useDoor('to_darcy_room') && rk === 'darcy_bedroom', rk);
  { const d = npc('darcy_room'), f = META.darcy, a = frameFull(SPR.alex.idle0[0]);
    // logical rows (an atlas with res > 1 holds res canvas px per logical px; Alex's illustrated atlas is res 4)
    const hgt = c => { const r = c.res || 1, n = c.width, g = c.getContext('2d').getImageData(0, 0, n, n).data; let y0 = n, y1 = 0; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (g[(y * n + x) * 4 + 3] > 127) { y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return [Math.floor(y0 / r), Math.floor(y1 / r)]; };
    const dh = hgt(frameFull(NSH.darcy.idle0[0])), ah = hgt(a);
    ok('Darcy is present at the mirror with the dress animation', shown('darcy_room') && d.anim === 'dresses', d && d.anim);
    ok('Darcy is a little taller than Alex (69-72 vs 66) and shares his feet line', dh[1] - dh[0] + 1 >= 69 && dh[1] - dh[0] + 1 <= 72 && dh[1] === ah[1], { darcy: dh, alex: ah });
    ok('Alex talks from the threshold (talk area beside the door, away from the mirror)', T('talk_darcy').area.x + T('talk_darcy').area.w >= room.jw - 1 && jx(T('talk_darcy').area.x) >= npc('darcy_room').x, T('talk_darcy').area); }
  plan = [0, 1];                                      // "you owe me for last week" (G), "Just tell her I'm gone."
  said.length = 0; press('talk_darcy'); settle();
  ok('doorway exchange: canonical lines, sets l4_darcy_cover_discussed', S.flags.l4_darcy_cover_discussed && ["You didn't see me.", 'Okay, then you owe me for the last twenty years.', "Love you. Didn't see me."].every(l => said.some(s => s.includes(l))), said);
  said.length = 0; press('talk_darcy'); settle();
  ok('Darcy does not repeat the exchange', !said.some(s => s.includes("You didn't see me.")) && said.length <= 2, said);

  // back to the window
  useDoor('to_hall'); useDoor('to_alex_room');
  ok('back in Alex\'s room', rk === 'alex_bedroom', rk);
  ok('window exit starts', press('window_escape'), null); settle();
  // the landing was raised from 80 to 146 px with the staged ladder descent (80b14ca, 2026-12-17)
  ok('window exit lands Alex on the fire escape landing (146 px up), control returned', rk === 'fire_escape' && Math.abs(p.y - 146) < 1 && !S.run && S.flags.l4_bedroom_escaped, { rk, y: p.y });

  // 05 fire escape: landing, ladder, dumpster
  { for (const k of ['left', 'down', 'right']) { keys = { [k]: true }; for (let i = 0; i < 120; i++) step(DT); keys = {}; pressed.jump = 1; keys = { jump: true }; for (let i = 0; i < 40; i++) step(DT); keys = {}; tick(30); }
    ok('Alex cannot fall or jump off the landing (rail colliders)', Math.abs(p.y - 146) < 1, { x: p.x, z: p.z, y: p.y }); }
  ok('alley exit locked until the dumpster beat is done', exitLocked(room.exits[0]), null);
  { const D = room.props.find(q => q.id === 'story_dumpster'), f0 = HF(propSprite(D)), b0 = propBase(D);
    let impacts = 0, was = false, minY = 1e9, hidden = false;
    ok('E at the ladder starts the descent', press('climb_down') && S.run, null);
    for (let i = 0; i < 5000 && (S.run || dlg.length); i++) { tick(); const c = !!S.flags.l4_dumpster_collapsed; if (c && !was) impacts++; was = c; if (p.hideBelow) { hidden = true; minY = Math.min(minY, p.y); } }
    tick(3);
    const f1 = HF(propSprite(D)), b1 = propBase(D);
    ok('dumpster lid folds exactly once; state swap keeps canvas and base', impacts === 1 && propSprite(D) === 'dumpster_lid_folded' && f0.w === f1.w && f0.h === f1.h && b0.x === b1.x && b0.y === b1.y, { impacts, f0, f1 });
    ok('Alex drops inside (masked below the rim), then climbs out to the ground', hidden && minY < 5 && p.y === 0 && !p.hideBelow && !blocker(p.x, p.z, 0), { minY, y: p.y, hb: p.hideBelow });
    ok('no damage, no item, input restored, sequence flag set', p.hp === STAT.maxHp && S.inv.length === inv0 && !S.run && !p.kin && S.flags.l4_dumpster_sequence_complete, { hp: p.hp, run: !!S.run });
    ok('lines: impact bark and recovery lines', ['Fuck!', 'Of course. Trash goes in the trash can.', 'Good luck covering that up with bodyspray. Man...'].every(l => barks.includes(l)), barks.slice(-6));
    const sv = readSave();
    ok('checkpoint after recovery saved the room and flags', sv && sv.cp && sv.cp.room === 'fire_escape' && sv.flags.l4_dumpster_sequence_complete && sv.flags.l4_dumpster_collapsed, sv && sv.cp);
    ok('ladder beat cannot replay', !cond(T('climb_down').if), null); }

  // reload from the checkpoint: no script, no input lock, state persists
  { loadGame(); tick(2);
    ok('reload: back at the fire escape, control free, lid still folded', rk === 'fire_escape' && !S.run && !p.kin && !p.hideBelow && propSprite(room.props.find(q => q.id === 'story_dumpster')) === 'dumpster_lid_folded', { rk, run: !!S.run }); }

  // 06 night ride (three segments; design/rules/skateboard-movement.md acceptance)
  { keys = { right: true }; for (let i = 0; i < 400 && rk === 'fire_escape'; i++) step(DT); keys = {}; settle(); }
  ok('fire escape opens onto the residential alley', rk === 'alley_residential', rk);
  ok('alley: follow 2x camera, board allowed, powers/attacks still off', room.camCfg.mode === 'follow' && room.camCfg.zoom === 2 && !S.dis.has('board') && S.dis.has('powers') && S.dis.has('attack'), [...S.dis]);
  ok('three segments at the designed widths (960 / 1280 / 960 logical px)', [['alley_residential', 960], ['alley_service', 1280], ['opening_street', 960]].every(([r, w]) => Math.abs(ROOMS[r].jw - w) < 1), ['alley_residential', 'alley_service', 'opening_street'].map(r => ROOMS[r].jw));
  // on foot still works; B mounts (existing binding)
  { p.x = 80; p.z = 50; p.board = false; keys = { right: true }; for (let i = 0; i < 60; i++) step(DT); keys = {}; const run = p.vx; tick(20);
    pressed.board = 1; step(DT);
    ok('on foot works in the alley; B puts the board down (no new controls)', run > 150 && p.board, { run, board: p.board }); }
  // movement model, measured on open floor at 30/60/144 fps (no obstacles, no triggers)
  const SKC = room.skate, R0 = 210 * STAT.mspd;
  const bench = (fn) => { const keep = { b: room.blocks, w: room.w, t: room.triggers, e: room.exits }; room.blocks = []; room.w = 99999; room.triggers = []; room.exits = [];
    try { return fn(); } finally { room.blocks = keep.b; room.w = keep.w; room.triggers = keep.t; room.exits = keep.e; keys = {}; pressed = {}; } };
  const put = (board, v, face = 1) => Object.assign(p, { x: 60, z: 50, y: 0, vx: v * face, vz: 0, vy: 0, on: true, board, face, hurtT: 0, sk: null, land: 0 });
  const M = bench(() => { const out = {};
    for (const dt of [1 / 30, 1 / 60, 1 / 144]) { const o = {}; const n = s => Math.round(s / dt);
      put(true, 0); keys = { right: true }; let t97 = null; for (let i = 0; i < n(3); i++) { step(dt); if (t97 === null && p.vx >= .95 * 310) t97 = i * dt; } o.top = p.vx; o.tTop = t97;
      keys = {}; { let tt = 0, x0 = p.x; while (p.vx > 5 && tt < 20) { step(dt); tt += dt; } o.coast = tt; o.coastPx = p.x - x0; }
      put(true, SKC.max_speed * K); keys = { left: true }; { let tt = 0; while (p.vx > 1 && p.face > 0 && tt < 5) { step(dt); tt += dt; } o.brake = tt; }
      put(true, SKC.max_speed * K, -1); keys = { right: true }; { let tt = 0; while (p.vx < -1 && p.face < 0 && tt < 5) { step(dt); tt += dt; } o.brakeL = tt; }
      keys = {}; put(true, 0); keys = { down: true }; for (let i = 0; i < n(.5); i++) step(dt); o.steer0 = p.vz;
      put(true, 300); keys = { down: true }; for (let i = 0; i < n(.5); i++) step(dt); o.steerTop = p.vz;
      put(true, 300); pressed.jump = 1; keys = { jump: true, right: true }; let ap = 0, air = 0, x0 = p.x; for (let i = 0; i < n(2); i++) { step(dt); if (!p.on) air += dt; ap = Math.max(ap, p.y); if (p.on && air > 0) break; }
      o.apex = ap; o.air = air; o.airDist = p.x - x0; o.vLand = p.vx; out[Math.round(1 / dt)] = o; }
    return out; });
  const m60 = M[60];
  ok('push: holding forward reaches 1.4-1.7x run speed within ~1-2 s', m60.top / R0 >= 1.4 && m60.top / R0 <= 1.7 && m60.tTop !== null && m60.tTop <= 2, { run: R0, top: m60.top, tTop: m60.tTop });
  ok('coast: release rolls on gradually (> 3 s, > 400 px from top speed)', m60.coast > 3 && m60.coastPx > 400, { s: m60.coast, px: m60.coastPx });
  ok('brake: opposite input stops much quicker than coasting, both facings', m60.brake < 1 && m60.brakeL < 1 && m60.brake < m60.coast / 4, { brake: m60.brake, brakeL: m60.brakeL });
  ok('depth steering available at rest, wider with speed (still capped)', m60.steer0 > 40 && m60.steerTop > m60.steer0 && m60.steerTop <= SKC.steer_max * K + 1, { s0: m60.steer0, sTop: m60.steerTop });
  ok('ollie keeps momentum (lands at >= 95% of take-off speed)', m60.vLand >= 300 * .95, m60.vLand);
  ok('board ollie is a board hop, not the on-foot jump (apex 25-45 px)', m60.apex >= 25 && m60.apex <= 45, m60.apex);
  ok('same ollie at 30/60/144 fps (apex and airtime within 2%)', [30, 144].every(f => Math.abs(M[f].apex - m60.apex) / m60.apex < .02 && Math.abs(M[f].air - m60.air) / m60.air < .06), { 30: [M[30].apex, M[30].air], 60: [m60.apex, m60.air], 144: [M[144].apex, M[144].air] });
  ok('same push/coast/brake at 30/60/144 fps (within 5%)', [30, 144].every(f => Math.abs(M[f].top - m60.top) / m60.top < .05 && Math.abs(M[f].coast - m60.coast) / m60.coast < .05 && Math.abs(M[f].brake - m60.brake) / m60.brake < .08), { 30: [M[30].top, M[30].coast, M[30].brake], 144: [M[144].top, M[144].coast, M[144].brake] });
  // physics identical at any camera zoom
  { const sim = z => bench(() => { room.camCfg.zoom = z; put(true, 0); keys = { right: true, down: true }; for (let i = 0; i < 90; i++) { step(DT); draw(); } return [p.x, p.z, p.vx]; });
    const z0 = room.camCfg.zoom, a = sim(1), b = sim(2), c = sim(3); room.camCfg.zoom = z0;
    ok('movement identical at camera zoom 1x / 2x / 3x', JSON.stringify(a) === JSON.stringify(b) && JSON.stringify(b) === JSON.stringify(c), [a, b, c]); }
  // every jumpable obstacle clears at novice and fast speed with a held ollie; tall ones are never required
  const segs = ['alley_residential', 'alley_service', 'opening_street'], jumpable = ['res_bag', 'res_pallet', 'res_box', 'ser_crate', 'ser_can', 'ser_cluster', 'st_curb'];
  const clearRun = (rid, id, v) => { const r0 = rk; enter(rid); const b = room.blocks.find(q => q.id === id); const res = bench(() => { room.blocks = [b];
      const air = m60.air, tk = b.x + b.w / 2 - v * air / 2; put(true, v); p.x = tk - 60; p.z = b.z + b.d / 2; const b0 = S.bails || 0;
      keys = { right: true }; let jumped = false; for (let i = 0; i < 240; i++) { if (!jumped && p.x >= tk) { pressed.jump = 1; keys = { right: true, jump: true }; jumped = true; } step(DT); if (p.x > b.x + b.w + 40) break; }
      return { passed: p.x > b.x + b.w + 10 && (S.bails || 0) === b0 && p.board, x: p.x, bails: (S.bails || 0) - b0 }; }); enter(r0); return res; };
  { const bad = []; for (const id of jumpable) { const rid = segs.find(r => ROOMS[r].blocks.some(q => q.id === id)); for (const v of [220, 300]) { const r = clearRun(rid, id, v); if (!r.passed) bad.push([id, v, r]); } }
    ok('low obstacles clear with a held ollie at ordinary (220 ~ run speed) and fast (300) riding speed', !bad.length && jumpable.every(id => segs.some(r => ROOMS[r].blocks.some(q => q.id === id))), bad); }
  { const tall = segs.flatMap(r => ROOMS[r].blocks.filter(b => b.k === 'collider' && b.h >= 30));
    ok('tall dumpsters/barriers are above the ollie (steer-around only)', tall.length >= 2 && tall.every(b => b.h - 5 > m60.apex), tall.map(b => [b.id, b.h])); }
  { const far = segs.map(r => { const R_ = ROOMS[r], r0 = rk; enter(r); const [z0, z1] = zr(), G = 3, seen = new Set(), q = [[Math.round(30 / G), Math.round(50 / G)]]; let fx = 0;
      while (q.length) { const [i, j] = q.pop(), k2 = i + ',' + j; if (seen.has(k2)) continue; seen.add(k2); const x = i * G, z = j * G; if (x < 14 || x > R_.w - 14 || z < z0 || z > z1 || blocker(x, z, 0)) continue; fx = Math.max(fx, x); q.push([i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]); }
      enter(r0); return [r, Math.round(fx), Math.round(R_.w)]; });
    ok('every segment has a ground-level route end to end (novice route: no jump needed)', far.every(([r, fx, w]) => fx >= w - 20), far); }
  { const cols = segs.flatMap(r => ROOMS[r].blocks.filter(b => b.k === 'collider')), arts = new Set(segs.flatMap(r => ROOMS[r].props.map(q => q.id)));
    ok('every obstacle collider has separate art and an explicit height', cols.length === 11 && cols.every(b => b.art && arts.has(b.art) && b.h > 0), cols.map(b => b.id)); }
  // collisions: no tunnelling; bump / stumble / wipe-out and remount; never damage
  { const thin = { k: 'collider', id: 'thin', x: 400, z: 30, w: 3, d: 40, h: 30 };
    const r = bench(() => { room.blocks = [thin]; let ok_ = true; for (const dt of [1 / 30, 1 / 60]) { put(true, SKC.max_speed * K); p.x = 300; p.z = 50; keys = { right: true }; for (let i = 0; i < Math.round(1 / dt); i++) step(dt); if (p.x > 400) ok_ = false; } return { ok_, x: p.x }; });
    ok('no tunnelling through a 3 px collider at top speed (30 and 60 fps)', r.ok_, r); }
  { const box = { k: 'collider', id: 'wall', x: 400, z: 0, w: 20, d: 200, h: 200 }, hp = p.hp;
    const r = bench(() => { room.blocks = [box]; const res = {};
      put(true, 60); p.x = 370; keys = {}; for (let i = 0; i < 40; i++) step(DT); res.bump = { board: p.board, hurt: p.hurtT > 0 }; keys = {};
      put(true, 180); p.x = 340; for (let i = 0; i < 30; i++) step(DT); res.stumble = { board: p.board, bails: S.bails };
      put(true, 320); p.x = 300; for (let i = 0; i < 30; i++) step(DT); res.wipe = { board: p.board, hurt: p.hurtT };
      pressed.board = 1; step(DT); res.earlyRemount = p.board; for (let i = 0; i < 60; i++) step(DT); pressed.board = 1; step(DT); res.remount = p.board;
      keys = { left: true }; for (let i = 0; i < 40; i++) step(DT); res.rideAway = p.x < 330; return res; });
    ok('slow contact just stops at the edge (no stumble)', r.bump.board && !r.bump.hurt, r.bump);
    ok('medium hit: short stumble, stays on the board', r.stumble.board, r.stumble);
    ok('hard hit: wipe-out (off the board), no HP loss', !r.wipe.board && r.wipe.hurt > 0 && p.hp === hp, r.wipe);
    ok('remount with B only after recovering; then ride on (never stranded)', !r.earlyRemount && r.remount && r.rideAway, r); }
  // segment transitions keep the ride going
  { const r = bench(() => 0); enter('alley_residential'); Object.assign(p, { x: ROOMS.alley_residential.w - 40, z: 50, y: 0, vx: 300, vz: 0, on: true, board: true, face: 1, hurtT: 0 });
    keys = { right: true }; for (let i = 0; i < 20 && rk === 'alley_residential'; i++) step(DT); keys = {};
    ok('riding off a segment edge enters the next with board and speed kept', rk === 'alley_service' && p.board && p.vx > 200 && p.x < 80, { rk, vx: p.vx, board: p.board });
    settle(); }
  // guilt beat: waits for the ground, then the only required stop
  { enter('opening_street'); const g = T('guilt_beat'); Object.assign(p, { x: jx(g.area.x) - 70, z: 50, y: 0, vx: 300, vz: 0, on: true, board: true, face: 1, hurtT: 0 });
    pressed.jump = 1; keys = { right: true, jump: true }; let startedAir = false;
    for (let i = 0; i < 60; i++) { step(DT); if (S.run && !p.on) startedAir = true; if (p.on && i > 5) break; } keys = {}; p.vx = Math.min(p.vx, 110);   // an easy pace: at full speed he rolls on through the two lines and stops at the corner, where the level hands over
    // approved quiet look-back (2026-12-03 art): Alex stays on the board facing the road and turns his head back toward home
    let faced = false, stopped = false; for (let i = 0; i < 2000; i++) { step(DT); if (dlg.length) tick(); if (S.run && S.run.cur && S.run.cur.wait && p.pose && p.pose.n === 'lookback') { faced = true; stopped = Math.hypot(p.vx, p.vz) < 1; } if (S.flags.l4_guilt_scene_complete && !S.run) break; }
    ok('guilt beat never starts mid-ollie (waits for landing)', !startedAir, null);
    ok('quiet stretch: coasts to a stop, looks back, then resumes on the board with control back', faced && stopped && S.flags.l4_guilt_scene_complete && p.board && p.face > 0 && !S.run, { faced, stopped, board: p.board });
    const sv = readSave(); ok('checkpoint after the guilt beat; reload returns control', sv && sv.cp && sv.cp.room === 'opening_street', sv && sv.cp);
    for (const x of [jx(g.area.x) - 30, jx(g.area.x + 5)]) { p.x = x; p.vx = 0; for (let i = 0; i < 30; i++) step(DT); } ok('guilt beat does not replay', !S.run && rk === 'opening_street', { rk }); }
  // end marker
  { const e = T('meet_evan_marker'); p.x = jx(e.area.x) - 10; p.z = 60; keys = { right: true }; const inv = S.inv.length, marks = S.marks; for (let i = 0; i < 300 && LEVEL === 'sneak'; i++) { step(DT); if (dlg.length) tick(); } keys = {};
    ok('the end of the street hands over to the train as Evan', running && LEVEL === 'study' && HERO === 'evan' && rk === 'air_train' && S.inv.length === inv && S.marks === marks, { LEVEL, HERO, rk }); }
  checks.push({ name: 'measured: ' + JSON.stringify({ run: Math.round(R0), top: Math.round(m60.top), tTop: +(m60.tTop || 0).toFixed(2), coast_s: +m60.coast.toFixed(2), coast_px: Math.round(m60.coastPx), brake_s: +m60.brake.toFixed(2), steer: [Math.round(m60.steer0), Math.round(m60.steerTop)], apex: +m60.apex.toFixed(1), air: +m60.air.toFixed(2), air_px: Math.round(m60.airDist) }), ok: true });
  ok('no marks earned, no items, no powers in Level 4', S.marks === 0 && S.inv.length === 0 && !S.flags.awakening_alex, { marks: S.marks, inv: S.inv });
  running = true;
  return { checks };
})()
