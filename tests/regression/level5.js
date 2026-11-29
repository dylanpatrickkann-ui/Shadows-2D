// Level 5 (The Study) probes: plays the whole level headless (design/levels/level5_handoff/ACCEPTANCE_TESTS.md).
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}], info:{...}}.
(() => {
  const checks = [], info = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60, said = [];
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const start = () => { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} HERO = 'evan'; begin('study'); keys = {}; pressed = {}; quiet(); bcur = null; bq = []; said.length = 0; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (dlg.length) { const d = dlg[0]; said.push((d.who || '') + ': ' + d.s); if (d.ch) d.sel = 0; pressed.use = 1; } step(DT); } };
  const settle = (max = 6000) => { let n = 0; while ((S.run || dlg.length) && n < max && running) { tick(); n++; } if (running) tick(2); return n; };
  const T = id => room.triggers.find(q => q.id === id);
  const standIn = a => { for (let y = a.y + a.h / 2, k = 0; k < 2; k++) for (let fx = .5; fx <= .95; fx += .05) for (const sx of [1, -1]) {
      const X = a.x + a.w * (sx > 0 ? fx : 1 - fx), Y = a.y + a.h * (k ? .8 : .5); const x = jx(X), z = jz(Y); const [z0, z1] = zr();
      if (z >= z0 && z <= z1 && !blocker(x, z, p.y)) { p.x = x; p.z = z; p.vx = p.vz = 0; return true; } } return false; };
  const press = id => { const tr = T(id); if (!tr || !standIn(tr.area)) return false; step(DT); updTriggers(); if (!S.atInspect || S.atInspect.id !== id) return false; pressed.use = 1; step(DT); return true; };
  const atDoor = id => { const ex = room.exits.find(e => e.id === id); standIn(ex.area); step(DT); updExits(0); return S.atDoor === ex; };
  const useDoor = id => { if (!atDoor(id)) return false; pressed.use = 1; step(DT); quiet(); return true; };
  const shown = id => npcsHere().some(n => n.id === id);
  const talk = id => { const n = npcsHere().find(q => q.id === id); if (!n) return false; p.x = n.x - n.face * -1 * 0 - 24; p.z = n.z + 6; const [z0, z1] = zr(); p.z = Math.max(z0, Math.min(z1, p.z)); step(DT); if (!nearNpc(n)) { p.x = n.x + 24; step(DT); } pressed.use = 1; step(DT); return true; };
  const snap = () => ({ marks: S.marks, inv: JSON.stringify(S.inv), san: S.chars.evan.sanity, learned: S.chars.evan.learned.length + S.chars.evan.story.length, xp: S.chars.evan.xp, hp: Math.round(p.hp), aw: !!S.flags.awakening_evan, party: S.party.join() });

  try {
  // ---------------------------------------------------------------- 1. train
  start(); const before = snap();
  ok('starts on the air-train (Evan controlled, Alex alongside)', rk === 'air_train' && HERO === 'evan' && shown('alex'), rk);
  ok('no combat, powers, board or dash in this level', ['attack', 'powers', 'board', 'dash'].every(k => S.dis.has(k)), [...S.dis]);
  tick(2);
  ok('train scenery is moving (one shared phase behind three windows)', room.motion && MOT.speed > 0 && room.motion.masks.windows.length === 3, room.motion && room.motion.masks);
  ok('train doors locked before the call and the arrival', exitLocked(room.exits.find(e => e.id === 'train_doors')));
  { const x0 = p.x; tick(40); ok('opening scene starts on its own (script, input locked)', !!S.run || dlg.length, null); keys = { left: true }; tick(10); keys = {}; ok('player cannot walk off during the scene', Math.abs(p.x - x0) < 4, p.x - x0); }
  settle();
  ok('mandatory call plays in full (excerpt lines, Emera by phone)', said.some(s => s.startsWith("Alex: You're totally sure")) && said.some(s => s.startsWith('Emera (phone): You\'d better call me back, Brewer.')) && said.some(s => s === 'Evan: Take care of yourself.'), said.slice(0, 4));
  ok('Alex says nothing after the call (narration only)', !said.slice(said.findIndex(s => s.includes('You, too.')) + 1).some(s => s.startsWith('Alex:')), said.slice(-3));
  ok('arrival: scenery eased to a stop without a phase reset; doors unlocked', S.flags.l5_train_call_done && S.flags.l5_train_arrived && MOT.speed === 0 && MOT.travel > 0 && !exitLocked(room.exits.find(e => e.id === 'train_doors')), { sp: MOT.speed, tr: MOT.travel });
  { const med = f => { const a = []; for (let i = 0; i < 40; i++) { const t0 = performance.now(); f(); a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[20].toFixed(2); };
    info.train_draw_ms_stopped = med(() => draw()); }
  ok('the opening never replays', !T('train_opening') || T('train_opening').fired, null);

  // ---------------------------------------------------------------- 2. station
  useDoor('train_doors'); tick(4);
  ok('train doors lead to New Innsmouth station', rk === 'new_innsmouth_station', rk);
  ok('departure board is the derived Haven-names sprite (never the source)', room.props.some(P => propSprite(P) === 'st_departures') && !room.props.some(P => propSprite(P) === 'st_departures_source'));
  useDoor('to_plaza'); tick(4);

  // ---------------------------------------------------------------- 3. plaza
  ok('stairs lead to the medical school plaza', rk === 'medical_plaza', rk);
  settle();
  ok('annex door locked until the entrance exchange', exitLocked(room.exits.find(e => e.id === 'to_lobby')));
  standIn(T('annex_entrance').area); tick(3); settle();
  ok('entrance exchange (medical smell / think of the money)', said.includes('Alex: Ugh, I hate that medical smell. Reminds me of rehab.') && said.includes('Evan: Think of the money.') && S.flags.l5_plaza_entrance_done, said.slice(-3));
  ok('drones are scenery props, not enemies', !(room.enemies || []).length && room.props.some(P => /drone/.test(propSprite(P))));
  useDoor('to_lobby'); tick(4);

  // ---------------------------------------------------------------- 4. reception
  ok('annex doors lead to reception', rk === 'research_lobby', rk); settle();
  ok('interview door locked before check-in', exitLocked(room.exits.find(e => e.id === 'to_interview')));
  talk('receptionist'); settle();
  ok('check-in sets l5_checked_in; Alex leaves for his own interview; party/board unchanged', S.flags.l5_checked_in && !shown('alex') && S.party.join() === before.party && S.inv.length === 0, { f: S.flags.l5_checked_in, alex: shown('alex') });
  useDoor('to_interview'); tick(4);

  // ---------------------------------------------------------------- 5. interview
  ok('interview room (doctor present)', rk === 'interview_room' && shown('interview_doctor'), rk); settle();
  said.length = 0; talk('interview_doctor'); settle(); tick(120); settle();
  ok('interview: Cassandra and waiver lines intact', said.includes('Doctor: Your mother was Cassandra Brewer, correct?') && said.includes('Evan: This is supposed to be anonymous.') && said.some(s => s.includes('Please just sign this waiver.')) && said.includes('Doctor: Excellent. Thank you.'), said.slice(-4));
  ok('waiver signed -> cut to the lounge', S.flags.l5_waiver_signed && rk === 'research_lounge', rk);

  // ---------------------------------------------------------------- 6. lounge
  settle();
  ok('lounge: father exchange, Alex back', said.includes('Evan: They ask you about your dad?') && said.some(s => s.includes('memory like an Aether-core')) && S.flags.l5_reunited && shown('alex'), said.slice(-3));
  useDoor('to_tests'); tick(4);

  // ---------------------------------------------------------------- 7. testing wing
  ok('testing wing', rk === 'testing_wing', rk); settle();
  ok('group room locked until all four tests', exitLocked(room.exits.find(e => e.id === 'to_group')));
  talk('tech_aetheric'); settle(); press('st_questionnaire'); settle(); talk('nurse_samples'); settle(); talk('nurse_vitals'); settle();
  tick(3); settle();
  ok('tests in any order set their flags and unlock the group room', S.flags.l5_questionnaire_done && S.flags.l5_vitals_done && S.flags.l5_samples_done && S.flags.l5_aetheric_done && !exitLocked(room.exits.find(e => e.id === 'to_group')), Object.keys(S.flags).filter(k => k.startsWith('l5_')));
  { const A = room.props.find(P => P.id === 'ts_aetheric'); ok('Aetheric analyzer switches to its red (active) state; red light only then', A && propSprite(A) === 'aetheric_analyzer_active' && lightOn(room.lightCfg.sources.find(s => s.id === 'analyzer_red')), A && propSprite(A)); }
  ok('testing wing: no rewards, no marks, no items', S.marks === before.marks && S.inv.length === 0);
  const pre = snap();
  useDoor('to_group'); tick(4);

  // ---------------------------------------------------------------- 8. group room + exposure
  ok('group testing room', rk === 'group_testing', rk);
  const parts = room.npcs.filter(n => /^participant_/.test(n.id));
  { const med = f => { const a = []; for (let i = 0; i < 40; i++) { const t0 = performance.now(); f(); a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[20].toFixed(2); };
    info.group_draw_ms = med(() => draw()); }
  ok('thirteen subjects: eleven participants + Evan + Alex; three observers', parts.length === 11 && room.npcs.some(n => n.id === 'alex') && ['attending_doctor', 'sadem_woman', 'xeras'].every(i => room.npcs.some(n => n.id === i)), parts.length);
  ok('no identity spoilers: observers use neutral labels', room.npcs.filter(n => /sadem|xeras/.test(n.id)).every(n => !/sadem|xeras/i.test(n.name)), room.npcs.filter(n => /sadem|xeras/.test(n.id)).map(n => n.name));
  ok('the dose is a prop, never an inventory item', room.props.some(P => propSprite(P) === 'ichor_case') && !S.inv.length);
  const cp = JSON.stringify(S.cp);
  tick(30);
  ok('exposure starts automatically after a checkpoint (in this room)', S.run && S.cp && S.cp.room === 'group_testing', cp);
  // run through, sampling the perception mixer and hero pose
  let maxV = 0, sawVista = false, sawEvanPool = false, sawAlexPool = false, poses = new Set(), ends = 0, glow = false;
  const fin = finish; finish = function () { ends++; return fin.apply(this, arguments); };
  for (let i = 0; i < 60 * 70 && running; i++) {
    tick(); maxV = Math.max(maxV, PC.cur.vignette); if (p.pose) poses.add(p.pose.n);
    for (const e of PC.ents) { const f = e.sprite && HF(e.sprite); if (f && f.kind === 'vista') sawVista = true; if (f && f.pool === 'evan') sawEvanPool = true; if (f && f.pool === 'alex') sawAlexPool = true; if (e.kind === 'eye_glow' && e.npc === 'sadem_evan') glow = true; }
    if (dlg.length && dlg[0].s === 'Sleep.') info.sleep_frame = i;
  }
  finish = fin;
  const post = snap();
  ok('"Sleep." is spoken by the unnamed white-haired doctor', said.includes('White-haired doctor: Sleep.'), said.slice(-2));
  ok('level completes exactly once, with the stable end marker', ends === 1 && !running && S.flags.l5_study_done, { ends, running });
  ok('scripted exposure at full Sanity: no Sanity, HP, marks, items, XP, abilities or Awakening change', JSON.stringify(post) === JSON.stringify(pre), { pre, post });
  ok('perception: vignette rose (bounded), Evan-viewpoint art (shared + evan), never Alex\'s pool', maxV > .3 && maxV <= .85 && sawVista && sawEvanPool && !sawAlexPool, { maxV, sawVista, sawEvanPool, sawAlexPool });
  ok('Evan: seated, drinks, weak, falls, floor (provisional scene poses)', ['study_seat', 'study_drink', 'study_weak', 'study_fall', 'study_floor'].every(k => poses.has(k)), [...poses]);
  ok('eye glow is actor-local on the white-haired doctor', glow);
  { const an = id => { const n = room.npcs.find(q => q.id === id); return n && n.anim; };
    const floor = parts.filter(n => an(n.id) === 'floor').length, seated = ['participant_10', 'participant_11'].filter(i => an(i) === 'slump').length;
    ok('nine participants on the floor, the two elderly slumped in their chairs, Alex down', floor === 9 && seated === 2 && an('alex') === 'floor', { floor, seated, alex: an('alex') }); }
  ok('chairs: Evan\'s and Alex\'s empty chairs appear only once they leave them; tests marked done', S.flags.l5_evan_stood && S.flags.l5_alex_down && S.flags.l5_tests_done);
  ok('fade owns the end; perception cues released', PC.fade && PC.fade.v >= .99 && PC.cues.every(c => c.rel), PC.fade && PC.fade.v);

  // ---------------------------------------------------------------- 9. reload from the group-room checkpoint
  const sv = readSave();
  ok('autosave holds the group-room checkpoint', sv && sv.cp && sv.cp.room === 'group_testing', sv && sv.cp);
  loadGame(); quiet(); said.length = 0;
  ok('reload: back in the group room, no script running, no leftover overlay or input lock', rk === 'group_testing' && !(PC.fade && PC.fade.v > 0) && PC.cues.length === 0 && PC.ents.length === 0 && !S.run, { rk, fade: PC.fade, cues: PC.cues.length, ents: PC.ents.length });
  let ends2 = 0; { const f2 = finish; finish = function () { ends2++; return f2.apply(this, arguments); }; for (let i = 0; i < 60 * 70 && running; i++) tick(); finish = f2; }
  ok('replay after reload runs the scene once more, cleanly, to a single end', ends2 === 1 && said.filter(s => s === 'White-haired doctor: Sleep.').length === 1, { ends2 });
  ok('existing levels untouched: Level 4 still starts in Alex\'s bedroom', (() => { HERO = 'alex'; begin('sneak'); return rk === 'alex_bedroom'; })());
  } catch (e) { ok('probe ran to the end without an exception', false, String(e) + ' @ ' + rk); }
  return { checks, info };
})();
