// Interlude I (The Blue Rose) + Level 6 opening probes (design/dialogues/interlude_01_blue_rose.md, design/levels/level6_infiltration.md,
// handoff ACCEPTANCE_TESTS.md). Evaluated inside the engine's block scope (see harness.py). Returns {checks, info}.
(() => {
  const checks = [], info = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : JSON.parse(JSON.stringify(got === undefined ? null : got)) });
  const DT = 1 / 60, said = [];
  { const qb = queueBark; queueBark = (who, t) => { said.push((who === 'narrator' ? '' : who) + ': ' + t); qb(who, t); }; }
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const clear = () => { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (dlg.length) { const d = dlg[0]; if (!d._seen) { d._seen = 1; said.push((d.who || '') + ': ' + d.s); } pressed.use = 1; } step(DT); } };
  const settle = (max = 9000) => { let n = 0; while ((S.run || dlg.length) && n < max && running) { tick(); n++; } if (running) tick(2); return n; };
  const T = id => room.triggers.find(q => q.id === id);
  const standIn = a => { for (let k = 0; k < 2; k++) for (let fx = .5; fx <= .95; fx += .05) for (const sx of [1, -1]) {
      const X = a.x + a.w * (sx > 0 ? fx : 1 - fx), Y = a.y + a.h * (k ? .8 : .5); const x = jx(X), z = jz(Y); const [z0, z1] = zr();
      if (z >= z0 && z <= z1 && !blocker(x, z, p.y)) { p.x = x; p.z = z; p.vx = p.vz = 0; return true; } } return false; };
  const press = id => { const tr = T(id); if (!tr || !standIn(tr.area)) return false; step(DT); updTriggers(); if (!S.atInspect || S.atInspect.id !== id) return false; pressed.use = 1; step(DT); return true; };
  const useDoor = id => { const ex = room.exits.find(e => e.id === id); if (!ex || !standIn(ex.area)) return false; step(DT); updExits(0); if (S.atDoor !== ex) return false; pressed.use = 1; step(DT); quiet(); tick(3); return true; };
  const pick = o => JSON.parse(JSON.stringify(o));
  const ROSE_TURNS = ['Rose: Is the line secure?', 'Durran (phone): As secure as it can be.', 'Rose: Good enough, I guess. Were you able to get the staff passes?',
    'Durran (phone): One.', "Rose: So I'm going in alone.", 'Durran (phone): If we hold off for a few days, we might be able to send in a team.',
    "Rose: One or two might get by. A team? No. We'll all get ourselves killed.", 'Rose: One is perfect. I have the blueprints for the hospital.',
    'Durran (phone): No disinfectant like sunlight, right?', "Rose: I take it you'll leave the pass at the usual drop?",
    "Durran (phone): Yep. And you'll drop your evidence in your usual spot?", 'Rose: Of course. Take care of yourself.', 'Durran (phone): You, too.'];

  try {
  // ---------------------------------------------------------------- 1. Level 5 -> interlude handover with Evan/Alex state
  clear(); HERO = 'evan'; begin('study'); quiet();
  S.inv = [{ id: 'ichor_vial', name: 'Ichor vial', desc: '' }]; S.marks = 37; S.flags.l5_study_done = 1;
  S.chars.alex = S.chars.alex || newChar('alex'); S.chars.evan.sanity = 81; S.chars.evan.xp = 12; CH().hp = p.hp;   // finish() records the leaving hero's HP
  enter('group_testing'); pcFade({ to: 1 }); tick(3); CH().hp = p.hp;
  const boys = pick({ inv: S.inv, marks: S.marks, evan: S.chars.evan, alex: S.chars.alex });   // snapshot at the handover (Sanity regenerates while Evan plays)
  S.nextLevel = 'interlude_01_blue_rose'; finish(); tick(1);
  ok('Level 5 ending on black hands over to the interlude, still black (no end screen)', LEVEL === 'interlude' && running && document.getElementById('end').hidden && PC.fade && PC.fade.v > .9, { LEVEL, v: PC.fade && PC.fade.v });
  ok('control passes to Rose with her own party; Evan/Alex character state carried unchanged', HERO === 'rose' && S.party.join() === 'rose' && JSON.stringify(S.chars.evan) === JSON.stringify(boys.evan) && JSON.stringify(S.chars.alex) === JSON.stringify(boys.alex), { HERO, party: S.party });
  ok('Evan/Alex inventory and marks stashed untouched; Rose starts with her own (empty)', S.inv.length === 0 && S.marks === 0 && JSON.stringify(S.rosters.main.inv) === JSON.stringify(boys.inv) && S.rosters.main.marks === 37, { inv: S.inv, rosters: S.rosters });
  ok('cinematic level: HUD hidden, no attacks/powers/dash/board', LEVELS.interlude.cine && ['attack', 'offense', 'powers', 'dash', 'board'].every(k => S.dis.has(k)));

  ok('Blue Rose uses Rose’s original atlas', heroSpriteKey() === 'rose');
  // ---------------------------------------------------------------- 2. the interlude plays once, verbatim, without control
  said.length = 0; let x0 = null, minFade = 1, shots = new Set(), poses = new Set(), phoneShown = 0, durranActor = false, maxPhones = 0, moved = false;
  const fin = finish; let ends = 0, handTo = null; finish = function () { ends++; handTo = S.nextLevel; return fin.apply(this, arguments); };
  for (let i = 0; i < 60 * 120 && LEVEL === 'interlude'; i++) {
    if (i === 40) { x0 = p.x; keys = { right: true }; pressed.attack = 1; }
    if (i === 70) { keys = {}; moved = Math.abs(p.x - x0) > 2 || !!p.atk; }
    tick(); shots.add(rk); if (p.pose) poses.add(p.pose.n); if (PC.fade) minFade = Math.min(minFade, PC.fade.v); else minFade = 0;
    const ph = room.props.filter(P => P.env === 'burner_phone' && !P.hid); maxPhones = Math.max(maxPhones, ph.length); if (ph.length) phoneShown++;
    durranActor = durranActor || npcsHere().some(n => /durran/i.test(n.sheet || n.name || ''));
  }
  finish = fin;
  const turns = said.filter(s => /^(Rose|Durran \(phone\)): /.test(s));
  ok('13 spoken turns, verbatim and in order (Rose\'s long turn split, words unchanged)', ROSE_TURNS.every((s, i, a) => turns.includes(s) && (!i || turns.indexOf(s) > turns.indexOf(a[i - 1]))) &&
     turns.includes("Rose: I should be able to get in and out of the record rooms.") && turns.includes("Rose: And I'll see what evidence I can gather. About the ichor study. About the Project.") && turns.length === 15, turns);
  ok('stage directions only where nothing animates them (ring, crackle, tap)', said.filter(s => s.startsWith(': ')).join('|') === ': Her burner phone rings.|: The line crackles.|: She considers it, fingers tapping a melody against the railing.', said.filter(s => s.startsWith(': ')));
  ok('two shots: establishing bay, then the alcove', shots.has('haven_airship_bay') && shots.has('haven_dock_alcove'), [...shots]);
  ok('Rose animations used: wind, phone answer/talk/listen/end, gesture, throw', ['wind', 'phone_answer', 'phone_talk', 'phone_listen', 'phone_end', 'gesture', 'phone_throw'].every(k => poses.has(k)), [...poses]);
  ok('no control during the cinematic (input ignored, no attack)', !moved, { moved });
  ok('phone thrown as ONE separate prop, shown only in flight, then gone', phoneShown > 20 && maxPhones === 1, { phoneShown, maxPhones });
  ok('Durran is voice only (no actor)', !durranActor);
  ok('ends exactly once, handing over to Level 6; one-time flag set', ends === 1 && handTo === 'level6_infiltration' && LEVEL === 'infil' && S.flags.int_blue_rose_done, { ends, handTo, LEVEL });
  ok('no reward: Rose gained no items, marks or XP in the interlude', S.inv.length === 0 && S.marks === 0 && S.chars.rose.xp === 0, { inv: S.inv, marks: S.marks });

  // ---------------------------------------------------------------- 3. Level 6 opening: station
  tick(2);
  ok('Rose starts at New Innsmouth Station, controlled, alone (no Alex)', rk === 'new_innsmouth_station' && HERO === 'rose' && S.party.join() === 'rose' && !npcsHere().some(n => n.id === 'alex'), { rk, HERO });
  settle();
  ok('arrival thought (proposed) and objective', said.includes("Rose (thinking): Alright, Durran. Let's see what you've got for me.") && S.goal === 'Retrieve the staff pass.' && S.flags.l6_arrived, S.goal);
  ok('Evan/Alex stash still intact after the handover', JSON.stringify(S.rosters.main.inv) === JSON.stringify(boys.inv) && JSON.stringify(S.chars.evan) === JSON.stringify(boys.evan));
  // attack restriction: every offensive entry point; movement/jump/dash/interact/utility intact
  { const hp0 = p.hp; pressed.attack = 1; tick(2); const atk = !!p.atk; startAttack(0); const atk2 = !!p.atk;
    const art = useArt(0), tog = toggleArt('anything'), as = assist('evan');
    for (const k of ['art1', 'art2', 'toggle']) pressed[k] = 1; tick(2);
    ok('attacks disabled: attack key, startAttack, Arts, toggles and assists all refused', !atk && !atk2 && !art && !tog && !as, { atk, atk2, art, tog, as });
    const xs = p.x; keys = { right: true }; tick(20); keys = {}; const walked = p.x - xs > 10;
    pressed.jump = 1; tick(1); const jumped = !p.on; tick(60);
    const dx = p.x; startDash(1, 0); tick(10); const dashed = p.x - dx > 10;
    const u = useUtility('lockpick'), u2 = useUtility('perfect_recall');
    ok('movement, jump and dash remain; Lockpick rejects missing targets, others refused', walked && jumped && dashed && !u.ok && u2.reason === 'not_owned', { walked, jumped, dashed, u, u2 });
    ok('Rose\'s permanent data untouched (stats, trees, utilities)', CHARS.rose.base.attack === 6 && CHARS.rose.utilities.join() === 'lockpick' && CHARS.rose.trees.length === 3 && p.hp === hp0); }
  ok('no return to the train', !room.exits.some(e => e.to_room === 'air_train'));

  // ---------------------------------------------------------------- 4. shared New Innsmouth geometry (no drift)
  { const geo = r => JSON.stringify({ w: r.w, jw: r.jw, cam: r.cam || null, bg: r.bg, props: r.props.map(P => [P.id, P.env, P.cx, P.zf, P.elev, P.layer]), spawns: r.spawns, light: r.lightCfg });
    const a = LEVELS.study.rooms, b = LEVELS.infil.rooms;
    ok('station and plaza geometry identical to Level 5 (one layout source)', geo(a.new_innsmouth_station) === geo(b.new_innsmouth_station) && geo(a.medical_plaza) === geo(b.medical_plaza));
    const bin5 = a.medical_plaza.props.find(P => P.id === 'pz_bin'), bin6 = b.medical_plaza.props.find(P => P.id === 'pz_bin');
    ok('pz_bin is the same ra_bin at x 225, y 221.36 in both levels', bin5 && bin6 && bin6.env === 'ra_bin' && bin6.jxp === 225 && bin6.jyp === 221.36 && bin5.cx === bin6.cx && bin5.zf === bin6.zf, bin6 && [bin6.jxp, bin6.jyp]); }

  // ---------------------------------------------------------------- 5. plaza: the dead drop
  useDoor('to_plaza'); settle();
  ok('plaza: no Alex, no study triggers', rk === 'medical_plaza' && !npcsHere().some(n => n.id === 'alex') && !room.triggers.some(t => /^obs_|annex_entrance/.test(t.id)));
  said.length = 0; press('hospital_doors_no_pass'); settle();
  ok('hospital doors before the pass: a nudge, nothing else', said.includes("rose: Not without Durran's pass.") && !S.flags.l6_admitted, said);
  said.length = 0; press('dead_drop'); let retrieve = false; for (let i = 0; i < 600 && (S.run || dlg.length); i++) { tick(); retrieve = retrieve || (p.pose && p.pose.n === 'retrieve'); } tick(2);
  const passes = () => S.inv.filter(i => i.id === 'staff_pass').length;
  ok('staff pass from the same bin: retrieve pose, "Perfect.", one pass, objective -> hospital', retrieve && said.includes('Rose: Perfect.') && passes() === 1 && S.flags.l6_staff_pass_found && S.goal === 'Enter the hospital.', { retrieve, said, inv: S.inv });
  ok('the pass is in Rose\'s roster only (Evan/Alex stash unchanged)', !S.rosters.main.inv.some(i => i.id === 'staff_pass'));
  said.length = 0; press('dead_drop_empty'); settle(); press('dead_drop_empty'); settle();
  ok('repeat look: "Nothing else in there.", no second pass', passes() === 1 && said.includes('rose: Nothing else in there.'), { n: passes(), said });
  { const sv = readSave(); loadGame(); quiet(); tick(5);
    ok('reload after pickup: pass and flag kept, Rose controlled, no script/input lock, no duplicate', LEVEL === 'infil' && HERO === 'rose' && passes() === 1 && S.flags.l6_staff_pass_found && !S.run && !dlg.length && sv.rosters && sv.rosters.main, { LEVEL, HERO, n: passes() });
    press('dead_drop'); settle(); ok('after reload the drop cannot grant again', passes() === 1); }
  press('hospital_doors'); settle();
  ok('hospital doors lead to the shared reception with the pass', rk === 'research_lobby' && passes() === 1 && running);
  ok('hospital reception selects Rose’s hospital atlas', heroSpriteKey() === 'rose_hospital');
  const atlas = SPR.rose_hospital;
  const heroDraws = sequence => {
    const drawImage = ctx.drawImage, saved = p.pose, images = new Set();
    ctx.drawImage = function (im, ...args) { images.add(im); return drawImage.call(this, im, ...args); };
    try {
      const fps = META.rose_hospital.fps[sequence] || 7;
      for (let i = 0; i < META.rose_hospital.anims[sequence].length; i++) {
        p.pose = { n: sequence, t: (i + .1) / fps, once: true };
        drawHero();
      }
    } finally { ctx.drawImage = drawImage; p.pose = saved; }
    return META.rose_hospital.anims[sequence].every(key => atlas[key].some(canvas => images.has(canvas)));
  };
  ok('hospital interaction and Lockpick frames draw at engine scale',
    ['staff_pass', 'retrieve', 'photograph', 'restore_manifest', 'take_vial',
      'lockpick_ready', 'lockpick_loop', 'lockpick_recover'].every(heroDraws));
  ok('Level 6 reception retains its kit, scanner and original camera',
    !room.painting && room.d === 'kit' && room.cam.zoom === 3 && room.cam.bounds.w === 272.73 &&
    ['lb_reception', 'lb_chairs', 'pass_scanner'].every(id => room.props.some(p => p.id === id)));
  const staffDoor = room.exits.find(e => e.id === 'staff_access');
  ok('staff access does not accept Lockpick', exitLocked(staffDoor) && !canPick(staffDoor));
  press('pass_scan'); settle();
  ok('pass is accepted and reception is saved', S.flags.l6_admitted && S.goal === 'Find the admittance records.' && readSave().cp.room === 'research_lobby');
  useDoor('staff_access');
  const service = room.exits.find(e => e.id === 'service_lock');
  standIn(service.area); tick();
  const hero = HERO; HERO = 'evan';
  ok('compatible lock rejects a hero without Lockpick', !canPick(service));
  HERO = hero;
  const resources = pick({ inv: S.inv, marks: S.marks, mana: CH().mana });
  useDoor('service_lock'); tick(30);
  ok('service door starts Lockpick with offense still disabled', S.lockAction && p.pose.n === 'lockpick_loop' && S.dis.has('offense'));
  keys = { left: true }; tick(); keys = {};
  ok('movement cancels without unlocking', !S.lockAction && !S.flags.l6_service_open);
  useDoor('service_lock'); tick(120);
  ok('retry unlocks once without spending resources', S.flags.l6_service_open && !S.lockAction &&
    JSON.stringify(resources) === JSON.stringify({ inv: S.inv, marks: S.marks, mana: CH().mana }));
  loadGame(); tick(); useDoor('service_lock');
  ok('unlocked service door persists on reload and traverses', rk === 'records_corridor' && S.flags.l6_service_open);
  const checkpoint = readSave();
  const vialQty = inv => { const item = inv?.find(i => i.id === 'ichor_vial'); return item ? item.qty || 1 : 0; };
  const finishRoute = () => {
    useDoor('records_entry');
    const cabinet = room.props.find(P => P.id === 'recent_files'), papers = room.props.find(P => P.id === 'manifest');
    ok('records start closed with the table clear', propSprite(cabinet) === 'records_cabinet_closed' && !cond(papers.cond));
    press('find_manifest'); settle();
    ok('laying out the manifest opens the matching cabinet and reveals the papers',
      propSprite(cabinet) === 'records_cabinet_missing' && cond(papers.cond) &&
      HF(propSprite(cabinet)).w === HF(cabinet.env).w && HF(propSprite(cabinet)).h === HF(cabinet.env).h);
    press('photograph'); settle();
    const onlyPhotographed = S.flags.l6_photographed && !S.flags.l6_restored;
    press('restore_manifest'); settle();
    ok('restoring the records closes the cabinet and clears the table',
      propSprite(cabinet) === 'records_cabinet_closed' && !cond(papers.cond));
    return onlyPhotographed;
  };
  useDoor('supply_lock'); tick(120); useDoor('supply_lock');
  ok('optional supply lock uses Lockpick', rk === 'hospital_supply' && S.flags.l6_supply_open);
  ok('supply uses the hospital outfit and only the existing prop art',
    heroSpriteKey() === 'rose_hospital' && room.props.filter(P => P.env === 'red_vial').length === 2 &&
    !room.props.some(P => P.env?.startsWith('records_')));
  press('take_vial_a'); press('take_vial_a');
  ok('first vial is independently collectible only once', vialQty(S.inv) === 1 && S.flags.l6_vial_a && !S.flags.l6_vial_b);
  press('take_vial_b');
  ok('both supply pickups stack as one item type', vialQty(S.inv) === 2 && S.flags.l6_vial_b);
  useDoor('supply_exit');
  const patrol = room.npcs.find(n => n.id === room.observer.npc);
  S.watchTime = 4.3; p.x = 315; p.z = 70; tick();
  S.watchTime = 6; p.x = 320; p.z = 70; tick(12);
  const glimpse = S.suspicion > 0 && S.suspicion < 1;
  p.x = 250; p.z = 20; tick(30);
  ok('solid alcove breaks sight and suspicion recovers', glimpse && S.suspicion === 0 && patrol.face === -1);
  S.watchTime = 5.86; p.x = 250; p.z = 69; tick(74);
  ok('detection restores inventory and pickup flags together', rk === 'staff_corridor' && !S.flags.l6_vial_a &&
    !S.flags.l6_vial_b && vialQty(S.inv) === 0 && !S.lockAction);
  useDoor('service_lock');
  useDoor('stairs_branch'); useDoor('to_landing');
  const early = T('early_stairs');
  standIn(early.area); tick(4); settle();
  ok('early stairs give a reminder and do not finish', LEVEL === 'infil' && !S.flags.l6_stairs &&
    said.some(line => line.includes('still need the admittance records')));
  for (const count of [0, 1, 2]) {
    loadGame(checkpoint); tick(); useDoor('service_lock');
    if (count) {
      useDoor('supply_lock'); tick(120); useDoor('supply_lock');
      press('take_vial_a'); if (count === 2) press('take_vial_b');
      useDoor('supply_exit');
    }
    const onlyPhotographed = finishRoute();
    ok('photo requires restoration, then saves the objective (' + count + ' vials)', onlyPhotographed && S.flags.l6_restored &&
      readSave().goal === 'Reach the stairs.' && vialQty(S.inv) === count, { rk, flags: S.flags });
    loadGame(); tick();
    ok('records checkpoint reload restores reward quantity (' + count + ')', rk === 'admittance_records' && vialQty(S.inv) === count);
    useDoor('records_exit'); useDoor('stairs_branch'); useDoor('to_landing');
    const end = T('stairs_finish'); if (end && standIn(end.area)) { tick(4); settle(); }
    ok('stairwell cuts to Evan with rewards pending (' + count + ')', LEVEL === 'awakening' && HERO === 'evan' &&
      S.flags.l6_stairs && vialQty(S.rosters.rose?.inv) === count && vialQty(S.inv) === 1, { LEVEL, HERO, rk });
    ok('later transfer runs once and preserves the pass (' + count + ')', transferHospitalVials() === count &&
      transferHospitalVials() === 0 && vialQty(S.inv) === count + 1 && vialQty(S.rosters.rose?.inv) === 0 &&
      S.rosters.rose?.inv.some(i => i.id === 'staff_pass'));
  }

  // ---------------------------------------------------------------- 6. direct start, reload mid-interlude, Evan's optional look
  // Walk the authored route from the service checkpoint with no optional stops or special movement.
  const walk = (x, z) => {
    for (let i = 0; i < 300; i++) {
      const dx = x-p.x, dz = z-p.z;
      if (Math.abs(dx)<5 && Math.abs(dz)<5) { keys = {}; tick(5); return true; }
      keys = { left: dx < -4, right: dx > 4, up: dz < -4, down: dz > 4 };
      tick();
    }
    keys = {}; return false;
  };
  const interact = () => { pressed.use = 1; tick(); settle(); };
  loadGame(checkpoint); tick(); interact();
  const walkedRecords = walk(465, 65) && walk(41, 65) && walk(40, 28);
  interact();
  const walkedEvidence = rk === 'admittance_records' &&
    walk(221, 31) && (interact(), !!S.flags.l6_manifest) &&
    walk(219, 77) && walk(136, 77) && (interact(), !!S.flags.l6_photographed) &&
    walk(221, 76) && walk(222, 30) && (interact(), !!S.flags.l6_restored);
  const walkedBranch = walkedEvidence && walk(220, 98) && walk(132, 99) &&
    (interact(), rk === 'records_corridor') && walk(61, 66) && walk(250, 66) &&
    walk(251, 18) && (interact(), rk === 'hospital_cross_corridor');
  let crossed = false;
  if (walkedBranch) {
    const guard = room.npcs.find(n => n.id === room.observer.npc);
    const cover = () => { const face = guard.face; guard.face = -1;
      const safe = !observerSees(guard, room.observer); guard.face = face; return safe; };
    const waitForWatch = () => { for (let i = 0; i < 350 && !guard.observerWatching; i++) tick(); };
    const waitForWork = () => { for (let i = 0; i < 350 && guard.observerWatching; i++) tick(); };
    const entrySafe = cover();
    waitForWatch(); waitForWork();
    const reachedRecess = walk(54, 63) && walk(199, 64) && walk(199, 116);
    const recessSafe = reachedRecess && cover();
    if (recessSafe) { waitForWatch(); waitForWork(); }
    crossed = entrySafe && recessSafe && walk(199, 66) && walk(319, 65) && walk(320, 18);
    if (crossed) {
      interact();
      crossed = rk === 'hospital_stairwell' && walk(87, 39);
      settle();
    }
  }
  ok('normal walking completes the route via both safe pockets with no optional pickups', walkedRecords &&
    walkedEvidence && walkedBranch && crossed && LEVEL === 'awakening' && !S.flags.l6_vial_a && !S.flags.l6_vial_b,
    { walkedRecords, walkedEvidence, walkedBranch, crossed, rk, x: p.x, z: p.z });
  loadGame(); tick(); settle();
  ok('awakening reload keeps the completed stair cut and Evan roster', LEVEL === 'awakening' && HERO === 'evan' &&
    S.flags.l6_stairs && S.rosters.rose?.inv.some(i => i.id === 'staff_pass'));

  clear(); HERO = 'rose'; begin('interlude'); quiet(); tick(200);
  { const sv = readSave(); ok('direct start works; interlude checkpoints on black at its start', LEVEL === 'interlude' && sv && sv.level === 'interlude_01_blue_rose' && !sv.flags.int_blue_rose_done, sv && sv.level); }
  loadGame(); quiet(); tick(5);
  ok('reload mid-interlude: replays from its first shot, never stuck', LEVEL === 'interlude' && !!S.run && rk === 'haven_airship_bay');
  for (let i = 0; i < 60 * 120 && LEVEL === 'interlude'; i++) tick();
  ok('...and still reaches Level 6 once', LEVEL === 'infil' && HERO === 'rose');
  clear(); HERO = 'rose'; begin('infil'); quiet(); tick(2);
  ok('direct start of Level 6 (test entry): Rose at the station, empty roster', LEVEL === 'infil' && rk === 'new_innsmouth_station' && HERO === 'rose' && S.inv.length === 0);

  clear(); HERO = 'evan'; begin('study'); quiet(); for (const f of ['l5_train_call_done', 'l5_train_arrived']) S.flags[f] = 1; enter('medical_plaza'); tick(2);
  { const inv0 = JSON.stringify(S.inv), fl0 = Object.keys(S.flags).sort().join(); said.length = 0;
    const t = T('obs_staff_pass'); ok('Level 5: the bin look is optional (interact only, never on enter)', t && t.on === 'interact' && !t.fired);
    press('obs_staff_pass'); settle();
    ok('Level 5: Evan notices the pass and leaves it (two thoughts)', said.join('|') === 'Evan (thinking): Huh. Some medical pass or whatever.|Evan (thinking): None of my business.', said);
    ok('Level 5: no item, flag, objective or inventory change', JSON.stringify(S.inv) === inv0 && Object.keys(S.flags).sort().join() === fl0, { inv: S.inv });
    said.length = 0; press('obs_staff_pass'); settle(); ok('Level 5: one-shot', !said.length, said);
    standIn(T('obs_directory').area); step(DT); updTriggers(); const dirOk = S.atInspect && S.atInspect.id === 'obs_directory';
    standIn(T('obs_airship').area); step(DT); updTriggers(); const airOk = S.atInspect && S.atInspect.id === 'obs_airship';
    ok('Level 5: directory and airship looks still reachable and unambiguous', dirOk && airOk); }
  // colliders carry their own "art" id: only a ward (art "barrier") is drawn as a ward (hospital walls and alley crates were striped over, fixed 2026-12-25)
  { const da = drawArtBarrier; let n = 0; drawArtBarrier = () => { n++; }; try { const seen = []; for (const [lv, h, rooms] of [['infil', 'rose', ['staff_corridor', 'records_corridor', 'hospital_cross_corridor']], ['sneak', 'alex', ['alley_residential', 'alley_service', 'opening_street']]]) { HERO = h; begin(lv); for (const r of rooms) { enter(r); if (room.blocks.some(b => b.art)) seen.push(r); draw(); } }
    ok('no collider is drawn as a light ward', !n && seen.length === 6, { n, seen }); } finally { drawArtBarrier = da; } }
  info.l6_draw_ms = (() => { HERO = 'rose'; begin('infil'); enter('medical_plaza'); const a = []; for (let i = 0; i < 20; i++) { const t0 = performance.now(); draw(); a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[10].toFixed(2); })();
  } catch (e) { checks.push({ name: 'probe crashed: ' + e.message, ok: false, got: String(e.stack).slice(0, 400) }); }
  clear();
  return { checks, info };
})()
