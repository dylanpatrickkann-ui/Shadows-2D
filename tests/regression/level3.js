// Level 3 (Arkham Park) acceptance probes: the QA list from the ChatGPT handoff README.
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (running) step(DT); } };
  // This probe isolates dialogue/quests; crown_reveal.js covers the one-shot cinematic.
  const start = (lvl) => { HERO = 'evan'; begin(lvl); S.flags.l3_crown_seen = 1; keys = {}; pressed = {}; };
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
  ok('hand-over keeps a balance above 20', S.marks === 33, S.marks);
  ok('hand-over carries marks, inventory and flags', S.marks === 33 && S.inv.some(i => i.id === 'note') && S.flags.l2_departed, { marks: S.marks, inv: S.inv, f: S.flags });

  start('breakfast'); S.flags.l2_breakfast_done = 1; S.marks = 5;
  toRoom('diner', 100, 270); tick(1); walkInto('diner', dep.area); tick(3); closeAll(); tick(3);
  ok('hand-over tops a low balance up to 20', LEVEL === 'arkham' && S.marks === 20, { LEVEL, m: S.marks });

  // 2. direct start
  start('arkham');
  ok('direct start: outskirts arrival with 20 Marks', rk === 'outskirts' && S.marks === 20, { rk, m: S.marks });
  ok('attack, powers and board disabled', ['attack', 'powers', 'board'].every(k => S.dis.has(k)), [...S.dis]);
  const PAINTED = ['tim_apartment', 'flyer_lane'];   // approved painted plates (decision A5, 2026-12-21)
  ok('every room composes from a Haven recipe with a grade, or is an approved painted plate', Object.values(ROOMS).every(R => PAINTED.includes(R.id) ? !!(R.painting && R.painting.image) : R.env && HENV.facades[R.env.facade] && R.env.grade),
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
  start('arkham'); S.marks = 0; talkTim(); runTo(); pick(0); closeAll();
  ok('decline at 0 marks still unlocks progress, no charge', S.flags.l3_tim_spoken && S.marks === 0 && !S.flags.l3_ichor_bought, { f: S.flags, m: S.marks });
  // the manuscript exchange (Ch. 2, p. 11) plays once, bought or declined
  const smiles = () => { let n = 0, hit = false; while (dlg.length && n++ < 30) { hit = hit || lines().some(s => /They never lie/.test(s)); adv(); } return hit; };
  start('arkham'); S.marks = 0; talkTim(); runTo(); pick(0);
  ok('declining still plays the manuscript exchange', smiles());
  S.marks = 20; talkTim(); runTo(); pick(0);
  ok('returning to buy does not repeat it', !smiles() && S.flags.l3_ichor_bought);
  start('arkham'); S.marks = 20; talkTim(); runTo(); pick(0);
  ok('buying plays the manuscript exchange', smiles());
  start('arkham'); S.marks = 0; talkTim(); runTo(); pick(0); dlg = []; tick(1);
  ok('interrupting the exchange cannot lock the exit', S.flags.l3_tim_spoken, S.flags);
  // interrupted first talk is re-enterable
  start('arkham'); talkTim(); dlg = []; tick(1);
  ok('Tim intro interrupted before the end: spoken flag not yet set', !S.flags.l3_tim_spoken, S.flags);
  talkTim(); ok('talking again replays the intro', /Evan/.test(lines()[0] || ''), lines()); closeAll();

  // 7. notice wall: reading is required to leave; interrupted read reopens
  start('arkham'); S.flags.l3_tim_spoken = 1; const m0 = S.marks;
  const fr = T('flyer_lane', 'arkham_flyer_read'), dp = T('flyer_lane', 'arkham_depart');
  walkInto('flyer_lane', dp.area); tick(3);
  ok('leaving before reading: reminder bark, no finish', running && !S.finishAfter && (bq.concat(bcur ? [bcur] : [])).some(b => /wall/.test(b.s)), { fin: S.finishAfter, bq });
  toRoom('flyer_lane', 100, 270); tick(2); walkInto('flyer_lane', fr.area);
  ok('notice opens automatically in the aisle', lines().some(s => /hooded figure/i.test(s)), lines());
  dlg = []; toRoom('flyer_lane', 100, 270); tick(2); fr.cdT = 0; walkInto('flyer_lane', fr.area);
  ok('interrupted notice reopens on re-entry', lines().some(s => /hooded figure/i.test(s)) && !S.flags.l3_flyer_read, lines());
  closeAll();
  ok('reading through sets l3_flyer_read', S.flags.l3_flyer_read, S.flags);
  ok('flyer gives no marks', S.marks === m0, S.marks);
  toRoom('flyer_lane', 600, 270); tick(2); walkInto('flyer_lane', dp.area); tick(3); closeAll(); tick(2);
  ok('east edge completes Level 3 (completion screen, sketch skipped, no purchase)', !running && S.flags.l3_departed && document.getElementById('endh').textContent === 'Level 3 complete',
    { running, endh: document.getElementById('endh').textContent });

  // ===== 8. Arkham NPC quests v2 =====
  const NPCS = { arkham_merrit: 'outskirts', arkham_nessa: 'boulevard', arkham_venn: 'boulevard', arkham_kit: 'boulevard' };
  const npcOf = id => ROOMS[NPCS[id]].npcs.find(n => n.id === id);
  const talkTo = id => { const n = npcOf(id); if (rk !== NPCS[id]) enter(NPCS[id]); room = ROOMS[rk]; p.x = n.x + (n.x > jx(200) ? -30 : 30); p.z = n.z; p.vx = p.vz = 0; tick(1); dlg = []; pressed.use = 1; tick(1); };
  const say = () => lines().join(' / ');
  // runs the open conversation to its first choice; returns the choice texts ([] when it ended)
  const toChoice = () => { let n = 0; while (dlg.length && !dlg[0].ch && n++ < 30) adv(); return dlg.length && dlg[0].ch ? dlg[0].ch.map(c => c[0]) : []; };
  const pickText = re => { const ch = dlg[0] && dlg[0].ch; const i = ch ? ch.findIndex(c => re.test(c[0])) : -1; if (i < 0) return false; pick(i); return true; };
  const has = id => S.inv.filter(i => i.id === id).length;

  // sprites: 4 characters x idle/talk/walk/gest x 4 frames in the npc atlas, wired to the NPCs
  const codes = { arkham_merrit: 'a0', arkham_nessa: 'a1', arkham_venn: 'a2', arkham_kit: 'a3' };
  const missing = [];
  for (const [id, c] of Object.entries(codes)) for (const a of ['idle', 'talk', 'walk', 'gest']) for (let i = 0; i < 4; i++) if (!NS[`${c}_${a}${i}`]) missing.push(`${c}_${a}${i}`);
  ok('64 new NPC frames loaded from the atlas', !missing.length, missing.slice(0, 8));
  start('arkham');
  ok('the four NPCs are placed with their sheets and names', Object.keys(NPCS).every(id => { const n = npcOf(id); return n && n.code === codes[id]; }) &&
     npcOf('arkham_venn').name === 'Mrs. Venn' && npcOf('arkham_kit').name === 'Kit', Object.keys(NPCS).map(id => npcOf(id) && [npcOf(id).code, npcOf(id).name]));
  // talking switches to talk/gesture frames; idle frames otherwise
  let drawOk = true; try { enter('boulevard'); talkTo('arkham_nessa'); for (let i = 0; i < 10; i++) { draw(); tick(1); } } catch (e) { drawOk = String(e); }
  ok('NPC talk/gesture animation draws without errors', drawOk === true && npcOf('arkham_nessa').line, drawOk);
  closeAll();
  // Kit paces near the tower and stops for Evan
  start('arkham'); enter('boulevard'); p.x = jx(300); p.z = jz(300); const kit = npcOf('arkham_kit'), kx0 = kit.x; tick(240);
  const moved = Math.abs(kit.x - kx0) > 4 && Math.abs(kit.x - kit.home) <= kit.wr + 1;
  p.x = kit.x - 30; p.z = kit.z; tick(1); const kx1 = kit.x; tick(90);
  ok('Kit paces (walk cycle) within his range', moved, { kx0, x: kit.x, home: kit.home, wr: kit.wr });
  ok('Kit stops when Evan is near', kit.x === kx1 && !kit.walking, { kx1, x: kit.x });

  // every dialogue branch: explore all choice paths for each relevant flag state; every node must be reachable
  const visited = new Set(); const _en = enterNode;
  enterNode = (tr, id) => { visited.add(tr + ':' + id); return _en(tr, id); };
  const runPath = (setup, id, path) => { setup(); talkTo(id); let i = 0, n = 0;
    while (dlg.length && n++ < 80) { if (dlg[0].ch) { if (i < path.length) pick(path[i++]); else return dlg[0].ch.length; } else adv(); } return 0; };
  const explore = (id, setup) => { const st = [[]]; let runs = 0;
    while (st.length && runs++ < 200) { const path = st.pop(); const k = runPath(setup, id, path); for (let j = 0; j < k; j++) st.push(path.concat(j)); } return runs; };
  const F = (...f) => () => { start('arkham'); for (const x of f) S.flags[x] = 1; };
  const FI = (item, ...f) => () => { F(...f)(); S.inv.push({ id: item, name: item, desc: '' }); };
  const STATES = {
    arkham_merrit: [F(), F('l3_tim_spoken')],
    arkham_nessa: [F(), F('arkham_diagnostic_started'), F('arkham_diagnostic_started', 'arkham_diagnostic_read'), F('arkham_diagnostic_started', 'arkham_diagnostic_read', 'arkham_diagnostic_complete')],
    arkham_venn: [F(), FI('arkham_sealed_parcel', 'arkham_delivery_started'), F('arkham_skyline_sketched'), F('arkham_skyline_sketched', 'arkham_sketch_shared')],
    arkham_kit: [F(), F('arkham_delivery_started'), F('arkham_delivery_started', 'arkham_delivery_delivered'), F('arkham_delivery_started', 'arkham_delivery_delivered', 'arkham_delivery_complete'),
                 F('l3_flyer_read'), F('l3_flyer_read', 'arkham_delivery_started'), F('l3_flyer_read', 'arkham_delivery_started', 'arkham_delivery_delivered', 'arkham_delivery_complete')],
  };
  const DIAL = { arkham_merrit: 'arkham_merrit_dialogue', arkham_nessa: 'arkham_nessa_dialogue', arkham_venn: 'arkham_venn_dialogue', arkham_kit: 'arkham_kit_dialogue' };
  let branchErr = null, runs = 0;
  try { for (const id in STATES) for (const st of STATES[id]) runs += explore(id, st); } catch (e) { branchErr = String(e); }
  const unreached = [];
  for (const id in DIAL) for (const nid of Object.keys(L3DLG[DIAL[id]].nodes)) if (!visited.has('dlg_' + DIAL[id] + ':' + nid)) unreached.push(DIAL[id] + ':' + nid);
  ok(`every NPC dialogue branch runs to an end (${runs} paths)`, !branchErr && runs > 40, branchErr);
  ok('every node of the four NPC dialogues is reachable', !unreached.length, unreached);
  enterNode = _en;

  // dialogue answers progression flags
  start('arkham'); talkTo('arkham_merrit'); const m1 = say(); closeAll(); S.flags.l3_tim_spoken = 1; talkTo('arkham_merrit'); const m2 = say(); closeAll();
  ok('Merrit greets a stranger, then knows Evan found Tim', /lost/.test(m1) && /found him/.test(m2), { m1, m2 });

  // --- Technical Difficulties ---
  start('arkham'); const term = T('boulevard', 'arkham_diagnostic_inspect');
  const atTerm = () => { toRoom('boulevard', term.area.x + term.area.w / 2, term.area.y + 20); tick(2); };
  atTerm(); pressed.use = 1; tick(1);
  ok('terminal does nothing before Nessa asks', !dlg.length && !S.atInspect, { dlg: lines(), at: !!S.atInspect });
  talkTo('arkham_nessa'); toChoice(); pickText(/hurry/); closeAll();
  ok('declining Nessa sets nothing', !S.flags.arkham_diagnostic_started, S.flags);
  talkTo('arkham_nessa'); toChoice(); pickText(/help/); toChoice(); pickText(/^Sure/); closeAll();
  ok('accepting starts Technical Difficulties', S.flags.arkham_diagnostic_started, S.flags);
  talkTo('arkham_nessa'); let ch = toChoice();
  ok('before reading: no correct answer offered', !ch.some(c => /Thirty-one/.test(c)) && ch.some(c => /haven't checked/.test(c)), ch);
  pickText(/Four hundred/); closeAll(); const mBefore = S.marks;
  ok('wrong answer ends the talk without reward', !S.flags.arkham_diagnostic_complete && S.marks === mBefore, S.flags);
  atTerm(); ok('terminal shows an E prompt once asked', S.atInspect === term, !!S.atInspect);
  toRoom('boulevard', 300, 300); tick(2); atTerm(); ok('walking past does not open it (explicit interact)', !dlg.length, lines());
  pressed.use = 1; tick(1); const tl = say(); closeAll();
  ok('E at the terminal shows the readout and sets read', /31°C/.test(tl) && S.flags.arkham_diagnostic_read, tl);
  atTerm(); pressed.use = 1; tick(1); ok('terminal is not re-offered after reading', !dlg.length && !S.atInspect, lines());
  talkTo('arkham_nessa'); toChoice(); pickText(/Four hundred/); closeAll();
  talkTo('arkham_nessa'); toChoice(); const m0n = S.marks; pickText(/Thirty-one/); closeAll();
  ok('correct report after a wrong retry pays 8 Marks once', S.flags.arkham_diagnostic_complete && S.marks === m0n + 8, { m: S.marks, m0n });
  for (let i = 0; i < 3; i++) { talkTo('arkham_nessa'); closeAll(); }
  ok('Nessa repeats her done line and pays nothing more', S.marks === m0n + 8 && /Civilization/.test((() => { talkTo('arkham_nessa'); const x = say(); closeAll(); return x; })()), S.marks);
  enter('tower_lobby'); enter('boulevard'); enter('outskirts'); enter('boulevard');
  ok('reward and flags persist across backtracking', S.marks === m0n + 8 && S.flags.arkham_diagnostic_complete, S.marks);

  // --- Last Mile ---
  start('arkham'); talkTo('arkham_kit'); toChoice(); pickText(/need/); toChoice(); pickText(/Yeah, sure/); closeAll();
  ok('Kit gives the sealed parcel once', S.flags.arkham_delivery_started && has('arkham_sealed_parcel') === 1 && S.inv.find(i => i.id === 'arkham_sealed_parcel').name === 'Sealed parcel', S.inv);
  talkTo('arkham_kit'); const kp = say(); closeAll();
  ok('Kit while pending points to the overlook, no second parcel', /overlook/.test(kp) && has('arkham_sealed_parcel') === 1, { kp, n: has('arkham_sealed_parcel') });
  S.flags.arkham_skyline_sketched = 1;  // both available: parcel takes priority
  talkTo('arkham_venn'); const vp = say(); ch = toChoice(); pickText(/Not just yet/); closeAll();
  ok('Mrs. Venn takes the parcel first when the sketch is also ready; declining keeps it', /for me/.test(vp) && has('arkham_sealed_parcel') === 1, { vp, ch });
  talkTo('arkham_venn'); toChoice(); pickText(/belongs to you/); closeAll();
  ok('delivery removes the parcel and sets delivered', !has('arkham_sealed_parcel') && S.flags.arkham_delivery_delivered && !S.flags.arkham_sketch_shared, { inv: S.inv, f: S.flags });
  talkTo('arkham_venn'); const vs = say(); toChoice(); pickText(/What do you think/); closeAll();
  ok('then she asks about the sketch and gives The Forgotten Towers', /drawing the skyline/.test(vs) && has('arkham_forgotten_towers') === 1, { vs, inv: S.inv });
  talkTo('arkham_venn'); closeAll(); talkTo('arkham_venn'); const vd = say(); closeAll();
  ok('collectible not duplicated; Venn says her done line', has('arkham_forgotten_towers') === 1 && /waste of time/.test(vd), { vd, n: has('arkham_forgotten_towers') });
  const mk = S.marks; talkTo('arkham_kit'); toChoice(); pickText(/she likes/); closeAll();
  ok('Kit pays 6 Marks on turn-in', S.flags.arkham_delivery_complete && S.marks === mk + 6, { m: S.marks, mk });
  for (let i = 0; i < 3; i++) { talkTo('arkham_kit'); closeAll(); }
  ok('Kit pays nothing more', S.marks === mk + 6, S.marks);
  S.flags.l3_flyer_read = 1; talkTo('arkham_kit'); const ka = toChoice(); pickText(/See you/); const kd = say(); closeAll();
  ok('after the flyer Kit talks graffiti, then thanks Evan (delivery done)', ka.length === 1 && /Thanks again/.test(kd) && S.marks === mk + 6, { ka, kd });

  // delivery offered after the graffiti; accepted delivery stays reachable afterwards
  start('arkham'); S.flags.l3_flyer_read = 1; talkTo('arkham_kit'); ch = toChoice();
  ok('after the flyer Kit can still offer the job', ch.some(c => /help/.test(c)), ch);
  pickText(/help/); toChoice(); pickText(/Yeah, sure/); closeAll(); talkTo('arkham_kit'); ch = toChoice(); closeAll();
  ok('accepted delivery stays reachable after the flyer', has('arkham_sealed_parcel') === 1 && ch.some(c => /Still working/.test(c)), ch);

  // --- The Forgotten Towers: early and late sketch ---
  start('arkham'); walkInto('boulevard', T('boulevard', 'arkham_sketch').area); closeAll();
  ok('sketch sets the skyline flag before meeting Mrs. Venn', S.flags.arkham_skyline_sketched, S.flags);
  talkTo('arkham_venn'); toChoice(); pickText(/What do you think/); closeAll();
  ok('early sketch: shown at first meeting, collectible once, no Marks', has('arkham_forgotten_towers') === 1 && S.marks === 20, { inv: S.inv, m: S.marks });
  start('arkham'); talkTo('arkham_venn'); toChoice(); pickText(/drawing the skyline/); closeAll();
  ok('meeting her first gives advice, no collectible', !has('arkham_forgotten_towers') && !S.flags.arkham_sketch_shared, S.inv);
  walkInto('boulevard', T('boulevard', 'arkham_sketch').area); closeAll(); talkTo('arkham_venn'); toChoice(); pickText(/What do you think/); closeAll();
  ok('late sketch: shown afterwards for the collectible', has('arkham_forgotten_towers') === 1, S.inv);

  // --- main story completes with side quests untouched or half-done ---
  for (const [label, prep] of [['no side quests', () => {}], ['parcel undelivered + diagnostic started', () => { S.flags.arkham_delivery_started = 1; S.inv.push({ id: 'arkham_sealed_parcel', name: 'Sealed parcel', desc: '' }); S.flags.arkham_diagnostic_started = 1; }]]) {
    start('arkham'); prep(); S.flags.l3_tim_spoken = 1;
    walkInto('boulevard', east.area); tick(3); walkInto('flyer_lane', fr.area); closeAll(); toRoom('flyer_lane', 600, 270); tick(2); walkInto('flyer_lane', dp.area); tick(3); closeAll(); tick(2);
    ok(`Level 3 completes with ${label}`, !running && document.getElementById('endh').textContent === 'Level 3 complete', { running });
  }
  ok('fresh Level 3 start buys a full vial (20 → 0)', (() => { start('arkham'); talkTim(); runTo(); pick(0); closeAll(); return S.marks === 0 && has('ichor_vial') === 1; })(), S.marks);
  return { checks };
})()
