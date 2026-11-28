// Level 3 (Arkham Park) acceptance probes: the QA list from the ChatGPT handoff README.
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (running) step(DT); } };
  const start = (lvl) => { HERO = 'evan'; begin(lvl); keys = {}; pressed = {}; };
  const toRoom = (id, x, y) => { if (rk !== id) enter(id); p.x = jx(x); p.z = jz(y); p.y = 0; p.vx = p.vz = 0; camX = camTarget(); };
  const lines = () => dlg.map(d => d.s);
  const adv = () => { pressed.use = 1; tick(1); };
  const pick = i => { pressed.pick = i; tick(1); };
  const closeAll = (max = 40) => { let n = 0; while (dlg.length && n++ < max) { if (dlg[0].ch) pick(dlg[0].ch.length - 1); else adv(); } };
  const T = (rid, id) => ROOMS[rid].triggers.find(t => t.id === id);
  const walkInto = (rid, area) => { toRoom(rid, area.x + area.w / 2, area.y + area.h / 2); tick(2); };

  // 1. Level 2's diner door hands over to Level 3, carrying marks, inventory and flags
  start('breakfast');
  S.flags.l2_breakfast_done = 1; S.marks = 33; S.inv = [{ id: 'note', name: 'Note', desc: '' }];
  const dep = T('diner', 'l2_departure');
  toRoom('diner', 100, 270); tick(1); walkInto('diner', dep.area); tick(3); closeAll(); tick(3);
  ok('L2 departure hands over to Level 3', LEVEL === 'arkham' && rk === 'outskirts', { LEVEL, rk });
  ok('hand-over carries marks, inventory and flags', S.marks === 33 && S.inv.some(i => i.id === 'note') && S.flags.l2_departed, { marks: S.marks, inv: S.inv, f: S.flags });

  // 2. direct start
  start('arkham');
  ok('direct start: outskirts arrival, no balance authored', rk === 'outskirts' && S.marks === 0, { rk, m: S.marks });
  ok('attack, powers and board disabled', ['attack', 'powers', 'board'].every(k => S.dis.has(k)), [...S.dis]);
  ok('every room composes from a Haven recipe with a grade', Object.values(ROOMS).every(R => R.env && HENV.facades[R.env.facade] && R.env.grade),
    Object.values(ROOMS).map(R => [R.id, R.env && R.env.facade]));
  let drawErr = null;
  try { for (const k in ROOMS) { enter(k); camX = 0; draw(); } } catch (e) { drawErr = String(e); }
  ok('every room draws without errors', !drawErr, drawErr);

  // 3. exit spawns don't immediately re-trigger
  const bounce = [];
  for (const rid in ROOMS) for (const ex of ROOMS[rid].exits) {
    start('arkham'); S.flags.l3_tim_spoken = 1;
    enter(ex.to_room); const sp = ROOMS[ex.to_room].spawns[ex.to_spawn];
    if (!sp) { bounce.push(ex.id + ': missing spawn'); continue; }
    p.x = sp.x; p.z = sp.z; p.vx = p.vz = 0; tick(30);
    if (rk !== ex.to_room) bounce.push(`${ex.id} -> ${ex.to_room} bounced to ${rk}`);
  }
  ok('no exit spawn re-triggers an exit', !bounce.length, bounce);

  // 4. east exit locked until Tim; return from the notice wall lands at the east end
  start('arkham');
  const east = ROOMS.boulevard.exits.find(e => e.id === 'boulevard_east');
  walkInto('boulevard', east.area); tick(5);
  ok('boulevard east exit locked before Tim', rk === 'boulevard', rk);
  S.flags.l3_tim_spoken = 1; S.lbT = 0; walkInto('boulevard', east.area); tick(3);
  ok('east exit opens after Tim', rk === 'flyer_lane', rk);
  ok('flyer_west returns to the boulevard east end', ROOMS.flyer_lane.exits[0].to_spawn === 'from_flyer' && ROOMS.boulevard.spawns.from_flyer.x > jx(1300), ROOMS.flyer_lane.exits[0]);

  // 5. optional viewpoint: dialogue + sketch pose, no movement freeze
  start('arkham');
  walkInto('boulevard', T('boulevard', 'arkham_sketch').area);
  ok('viewpoint opens the sketch line', lines().some(s => /crown/i.test(s)), lines());
  ok('Evan plays his sketch loop', p.pose && p.pose.n === 'sketch', p.pose);
  closeAll(); keys.right = true; tick(20); keys.right = false;
  ok('moving cancels the pose and is not frozen', !p.pose && p.x > jx(600), { pose: p.pose, x: p.x });

  // 6. Tim: balances 0, 12, 20, >=32; only a selected purchase deducts; one purchase max
  const talkTim = () => { toRoom('tim_apartment', 440, 270); const n = room.npcs[0]; p.x = n.x - 30; p.z = n.z; p.face = 1; pressed.use = 1; tick(1); };
  const runTo = label => { let n = 0; while (dlg.length && !dlg[0].ch && n++ < 20) adv(); return dlg[0] && dlg[0].ch ? dlg[0].ch.map(c => c[0]) : []; };
  const shop = {};
  for (const bal of [0, 12, 20, 32]) {
    start('arkham'); S.marks = bal; talkTim();
    const opts = runTo();
    shop[bal] = { opts };
  }
  ok('balance 0: only "Not today."', shop[0].opts.join('|') === 'Not today.', shop[0]);
  ok('balance 12: half vial + decline', shop[12].opts.join('|') === 'Half a vial.|Not today.', shop[12]);
  ok('balance 20 and 32: both vials + decline', shop[20].opts.length === 3 && shop[32].opts.length === 3, shop);
  // buy full at 32
  start('arkham'); S.marks = 32; talkTim(); runTo(); pick(0); closeAll();
  ok('full vial: -20 marks, Ichor vial in pockets', S.marks === 12 && S.inv.some(i => i.id === 'ichor_vial' && i.name === 'Ichor vial'), { m: S.marks, inv: S.inv });
  ok('purchase sets spoken + bought flags', S.flags.l3_tim_spoken && S.flags.l3_ichor_bought, S.flags);
  talkTim(); const again = lines(); closeAll();
  ok('second talk after a purchase offers nothing (one max)', again.length === 1 && /something else/.test(again[0]) && S.marks === 12, { again, m: S.marks });
  // buy half at 20
  start('arkham'); S.marks = 20; talkTim(); runTo(); pick(1); closeAll();
  ok('half vial: -12 marks, registered ichor_half_vial', S.marks === 8 && S.inv.some(i => i.id === 'ichor_half_vial' && /half/i.test(i.name)), { m: S.marks, inv: S.inv });
  // decline at 0
  start('arkham'); talkTim(); runTo(); pick(0); closeAll();
  ok('decline at 0 marks still unlocks progress, no charge', S.flags.l3_tim_spoken && S.marks === 0 && !S.flags.l3_ichor_bought, { f: S.flags, m: S.marks });
  // interrupted first talk is re-enterable
  start('arkham'); talkTim(); dlg = []; tick(1);
  ok('Tim intro interrupted before the end: spoken flag not yet set', !S.flags.l3_tim_spoken, S.flags);
  talkTim(); ok('talking again replays the intro', /Evan/.test(lines()[0] || ''), lines()); closeAll();

  // 7. notice wall: reading is required to leave; interrupted read reopens
  start('arkham'); S.flags.l3_tim_spoken = 1;
  const fr = T('flyer_lane', 'arkham_flyer_read'), dp = T('flyer_lane', 'arkham_depart');
  walkInto('flyer_lane', dp.area); tick(3);
  ok('leaving before reading: reminder bark, no finish', running && !S.finishAfter && (bq.concat(bcur ? [bcur] : [])).some(b => /wall/.test(b.s)), { fin: S.finishAfter, bq });
  toRoom('flyer_lane', 100, 270); tick(2); walkInto('flyer_lane', fr.area);
  ok('notice opens automatically in the aisle', lines().some(s => /hooded figure/i.test(s)), lines());
  dlg = []; toRoom('flyer_lane', 100, 270); tick(2); fr.cdT = 0; walkInto('flyer_lane', fr.area);
  ok('interrupted notice reopens on re-entry', lines().some(s => /hooded figure/i.test(s)) && !S.flags.l3_flyer_read, lines());
  closeAll();
  ok('reading through sets l3_flyer_read', S.flags.l3_flyer_read, S.flags);
  ok('flyer gives no marks', S.marks === 0, S.marks);
  toRoom('flyer_lane', 600, 270); tick(2); walkInto('flyer_lane', dp.area); tick(3); closeAll(); tick(2);
  ok('east edge completes Level 3 (completion screen, sketch skipped, no purchase)', !running && S.flags.l3_departed && document.getElementById('endh').textContent === 'Level 3 complete',
    { running, endh: document.getElementById('endh').textContent });
  return { checks };
})()
