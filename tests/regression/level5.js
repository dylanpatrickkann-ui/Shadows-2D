// Level 5 (The Study) probes: plays the whole level headless with the approved dialogue
// (design/dialogues/level5_the_study_*.md; design/levels/level5_handoff/ACCEPTANCE_TESTS.md).
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}], info:{...}}.
(() => {
  const checks = [], info = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : JSON.parse(JSON.stringify(got === undefined ? null : got)) });
  const DT = 1 / 60, said = [];
  { const qb = queueBark; queueBark = (who, t) => { said.push((who === 'narrator' ? '' : who) + ': ' + t); qb(who, t); }; }
  let plan = [];                                   // choice indices to pick, in order (default 0)
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const start = () => { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} HERO = 'evan'; begin('study'); keys = {}; pressed = {}; quiet(); bcur = null; bq = []; said.length = 0; plan = []; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (dlg.length) { const d = dlg[0]; if (!d._seen) { d._seen = 1; said.push((d.who || '') + ': ' + d.s); } if (d.ch) d.sel = plan.length ? plan.shift() : 0; pressed.use = 1; } step(DT); } };
  const settle = (max = 6000) => { let n = 0; while ((S.run || dlg.length) && n < max && running) { tick(); n++; } if (running) tick(2); return n; };
  const T = id => room.triggers.find(q => q.id === id);
  const standIn = a => { for (let k = 0; k < 2; k++) for (let fx = .5; fx <= .95; fx += .05) for (const sx of [1, -1]) {
      const X = a.x + a.w * (sx > 0 ? fx : 1 - fx), Y = a.y + a.h * (k ? .8 : .5); const x = jx(X), z = jz(Y); const [z0, z1] = zr();
      if (z >= z0 && z <= z1 && !blocker(x, z, p.y)) { p.x = x; p.z = z; p.vx = p.vz = 0; return true; } } return false; };
  const press = id => { const tr = T(id); if (!tr || !standIn(tr.area)) return false; step(DT); updTriggers(); if (!S.atInspect || S.atInspect.id !== id) return false; pressed.use = 1; step(DT); return true; };
  const atDoor = id => { const ex = room.exits.find(e => e.id === id); standIn(ex.area); step(DT); updExits(0); return S.atDoor === ex; };
  const useDoor = id => { if (!atDoor(id)) return false; pressed.use = 1; step(DT); quiet(); tick(3); return true; };
  const shown = id => npcsHere().some(n => n.id === id);
  const talk = id => { const n = npcsHere().find(q => q.id === id); if (!n) return false; const [z0, z1] = zr();
    for (const dx of [-24, 24, -14, 14]) { p.x = n.x + dx; p.z = Math.max(z0, Math.min(z1, n.z + 6)); step(DT); if (nearNpc(n) && npcsHere().find(nearNpc) === n) break; }
    pressed.use = 1; step(DT); return true; };
  const last = (k = 1) => said.slice(-k);
  const has = s => said.includes(s);
  const snap = () => ({ marks: S.marks, inv: JSON.stringify(S.inv), san: S.chars.evan.sanity, learned: S.chars.evan.learned.length + S.chars.evan.story.length, xp: S.chars.evan.xp, hp: Math.round(p.hp), aw: !!S.flags.awakening_evan, party: S.party.join() });
  const med = f => { const a = []; for (let i = 0; i < 40; i++) { const t0 = performance.now(); f(); a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[20].toFixed(2); };
  const toRoom = (r, flags) => { start(); for (const f of flags) S.flags[f] = 1; enter(r); tick(2); };
  const UPTO = { lobby: ['l5_train_call_done', 'l5_train_arrived', 'l5_plaza_entrance_done'] };
  UPTO.interview = [...UPTO.lobby, 'l5_checked_in'];

  try {
  // Validate decoding after begin() clones the runtime room data.
  start();
  const paintedIds = ['research_lobby', 'interview_room', 'research_lounge', 'testing_wing', 'group_testing'];
  // paintings are external artwork (design/rules/asset-loading.md): loaded from their art/source master file
  const fromSource = im => { const k = AM.byImg.get(im) || ''; return k.startsWith('art/') && im.src.endsWith(k); };
  ok('five painted plates load from their repo files and map to their camera bounds after reset', paintedIds.every(id => {
    const R = ROOMS[id], P = R.painting, B = R.camCfg.b;
    return P && fromSource(P.image) && P.image.naturalHeight > 0 &&
      Math.abs(B.x1 - P.height * P.image.naturalWidth / P.image.naturalHeight) < 1 &&
      Math.abs(B.y0 - P.top) < 1 && Math.abs(B.y1 - P.top - P.height) < 1 &&
      P.layers.every(layer => layer.image.naturalWidth > 0);
  }));
  // ---------------------------------------------------------------- 1. air-train
  start(); const before = snap(); tick(2);
  ok('starts on the air-train (Evan controlled, Alex alongside), scenery moving', rk === 'air_train' && HERO === 'evan' && shown('alex') && MOT.speed > 0 && room.motion.masks.windows.length === 3, rk);
  ok('no combat, powers, board or dash in this level', ['attack', 'powers', 'board', 'dash'].every(k => S.dis.has(k)), [...S.dis]);
  { const x0 = p.x; tick(60); ok('opening starts on its own after an establishing beat; input locked', !!S.run || dlg.length); keys = { left: true }; tick(10); keys = {}; ok('player cannot walk off during the opening', Math.abs(p.x - x0) < 4, p.x - x0); }
  settle();
  ok('opening + call: approved lines in order (stage directions included)', ['Alex: You\'re totally sure about this, yo? I mean, it is a fuckton of cash, but...', 'Evan: Are you fucking serious...?', ': Evan considers letting it ring, then answers.', 'Emera (phone): How are...?', ': She trails off.', 'Evan: Take care of yourself.', 'Emera (phone): You, too.'].every(has)
     && said.indexOf('Evan: Are you fucking serious...?') < said.indexOf('Evan: Hello?'), said.slice(0, 8));
  ok('Alex silent after the call', !said.slice(said.indexOf('Emera (phone): You, too.') + 1).some(s => s.startsWith('Alex:')), last(2));
  ok('after the call: control back, still moving, doors not yet open (arrival is player-initiated)', S.flags.l5_train_call_done && !S.run && MOT.speed > 0 && exitLocked(room.exits.find(e => e.id === 'train_doors')));
  said.length = 0; press('phone'); settle(); press('phone'); settle(); press('look_window'); settle(); talk('commuter_reading'); settle();
  ok('optional: phone reflection once, then the flyer; window; passenger', JSON.stringify(said) === JSON.stringify(['Evan (thinking): We used to end those calls with "I love you."', 'Evan (thinking): Five thousand dollars. They confirmed everything on the flyer when I called.', 'Evan (thinking): At least the view\'s nice.', 'Passenger: Sorry, was I in your way?']), said);
  info.train_draw_ms = med(() => draw());
  said.length = 0; press('arrival_cue'); settle();
  ok('arrival: announcement, scenery eased to 0 (no phase reset), doors unlocked', has('Announcement: Now arriving at New Innsmouth.') && S.flags.l5_train_arrived && MOT.speed === 0 && MOT.travel > 0 && !exitLocked(room.exits.find(e => e.id === 'train_doors')), { sp: MOT.speed, said });
  ok('opening never replays', !S.run && !dlg.length && T('train_opening').fired);
  { const sv = readSave(); loadGame(); quiet(); tick(3); ok('reload after arrival: back in the car, scenery stopped, doors open, no replay', rk === 'air_train' && MOT.speed === 0 && !S.run && !exitLocked(room.exits.find(e => e.id === 'train_doors')) && sv.flags.l5_train_arrived, { rk, sp: MOT.speed }); }
  useDoor('train_doors');

  // ---------------------------------------------------------------- 2. station
  ok('station: doors open onto the platform', rk === 'new_innsmouth_station', rk); settle();
  ok('station narration', has(': The doors open. Evan and Alex step onto the platform.'), last(2));
  said.length = 0; talk('alex'); settle();
  ok('optional talk with Alex', has('Alex: Yo, you know where we\'re going, right?') && has('Alex: Sweet. Less walking.'), said);
  ok('departure board is the derived Haven-names sprite', room.props.some(P => propSprite(P) === 'st_departures') && !room.props.some(P => propSprite(P) === 'st_departures_source'));
  useDoor('to_plaza'); settle();

  // ---------------------------------------------------------------- 3. plaza
  ok('plaza', rk === 'medical_plaza', rk);
  said.length = 0; for (const id of ['obs_dome', 'obs_mural', 'obs_drone', 'obs_directory', 'obs_airship']) { press(id); settle(); }
  const obsN = said.length; for (const id of ['obs_dome', 'obs_drone']) { press(id); settle(); }
  ok('five one-shot observations (Evan and Alex lines), never repeated', obsN === 5 && said.length === 5 && has('Alex: Little dude\'s probably got a better work ethic than me.') && has('Evan: That\'s the main campus. Probably worth sketching sometime.'), said);
  said.length = 0; talk('alex'); settle(); talk('alex'); settle();
  ok('optional sting conversation once (then a stage direction only)', has('Evan: My dad\'s a cop, Alex. I know how this stuff works.') && has('Alex: Alright, man. You\'re the expert.') && said[said.length - 1] === ': Alex nods toward the annex.', said.slice(-3));
  ok('annex locked until the entrance exchange', exitLocked(room.exits.find(e => e.id === 'to_lobby')));
  said.length = 0; standIn(T('annex_entrance').area); tick(3); settle();
  ok('entrance exchange (mandatory, once)', has('Alex: Ugh, I hate that medical smell.') && has('Alex: Reminds me of rehab.') && has('Evan: Think of the money.') && S.flags.l5_plaza_entrance_done, said);
  { said.length = 0; p.x = 20; tick(4); standIn(T('annex_entrance').area); tick(4); settle(); ok('entrance exchange does not replay', !said.length, said); }
  useDoor('to_lobby'); settle();

  // ---------------------------------------------------------------- 4. reception
  ok('reception, Alex alongside', rk === 'research_lobby' && shown('alex'), rk);
  ok('interview door locked before check-in', exitLocked(room.exits.find(e => e.id === 'to_interview')));
  said.length = 0; plan = [0, 0, 0, 0];             // interview: A, D, read, sign
  talk('receptionist'); settle(); tick(60); settle();
  ok('check-in lines', has('Receptionist: Good evening. How can I help you?') && has('Alex: Separately?') && has('Receptionist: If you\'ll follow me, please.') && S.flags.l5_checked_in, said.slice(0, 4));

  // ---------------------------------------------------------------- 5. interview (branch A / D / read)
  ok('interview ran: A branch, D branch, waiver read then signed', has('Evan: It helps me get through the day.') && has('Doctor: And how do you feel on days when you don\'t take it?') && has('Evan: I, uh...') && has(': He struggles to find the words.')
     && has('Evan (thinking): Anonymity\'s guaranteed. Alright.') && has(': Evan signs and passes the clipboard back.'), said.filter(s => /Evan|Doctor/.test(s)).slice(0, 6));
  ok('interview: wristband, Cassandra and waiver beats intact', has(': Evan extends his arm and lowers his wristband, revealing three old scars. The doctor makes a note without commenting.') && has('Doctor: Your mother was Cassandra Brewer, correct?') && has('Evan: This is supposed to be anonymous.') && has('Doctor: Excellent. Thank you.'));
  ok('spoken choices appear exactly once (target nodes never repeat them)', said.filter(s => s === 'Evan: I, uh...').length === 1 && said.filter(s => s === 'Evan: It helps me get through the day.').length === 1);

  // ---------------------------------------------------------------- 6. lounge
  settle();
  ok('waiver -> lounge; doctor lines; Alex absent while waiting', rk === 'research_lounge' && has('Doctor: Your friend should be finished shortly. Please make yourself comfortable.') && !shown('alex') && S.flags.l5_lounge_waiting, rk);
  ok('tests door locked while waiting', exitLocked(room.exits.find(e => e.id === 'to_tests')));
  said.length = 0; for (const id of ['obs_painting', 'obs_terminal', 'obs_vending', 'obs_phone']) { press(id); settle(); }
  ok('optional lounge interactions (no ichor carried: no ichor thought)', JSON.stringify(said) === JSON.stringify(['Evan: Huh. I kinda like this one.', 'Evan: Nothing about how long we\'re supposed to be here.', 'Evan: Not really hungry.', 'Evan: I\'ll call her when we\'re done.']), said);
  said.length = 0; press('sit_wait'); settle();
  ok('sit -> time passes -> Alex returns: mandatory father exchange', S.flags.l5_alex_returned && S.flags.l5_reunited && shown('alex') && has('Evan: They ask you about your dad?') && has('Alex: As if I know anything about the guy! Darcy barely remembers him, and she\'s got a memory like an Aether-core.') && has(': Alex laughs, and Evan joins him.'), said);
  said.length = 0; talk('alex'); settle(); talk('alex'); settle();
  ok('optional reflection once, then silence', has('Evan (thinking): Thinking about Mom\'s bad enough. Talking about her\'s worse.') && said[said.length - 1] === ': Alex doesn\'t say anything. Neither does Evan.', said);
  { const sv = readSave(); ok('checkpoint after the reunion (not inside an input lock)', sv.cp.room === 'research_lounge' && sv.flags.l5_reunited); }
  said.length = 0; standIn(T('staff_summons').area); tick(3); settle();
  ok('staff summons to the tests; door opens', has('Staff: If you\'re both ready, we\'ll begin the preliminary tests.') && has('Alex: How long\'s this gonna take?') && !exitLocked(room.exits.find(e => e.id === 'to_tests')), said);
  useDoor('to_tests'); settle();

  // ---------------------------------------------------------------- 7. testing wing
  ok('testing wing, Alex present', rk === 'testing_wing' && shown('alex'), rk);
  ok('group room locked until the tests are done', exitLocked(room.exits.find(e => e.id === 'to_group')));
  { const door=room.exits.find(e=>e.id==='to_group'), tasks=door.locked_bark_missing;
    const savedFlags={...S.flags};
    for(let mask=0;mask<16;mask++){
      for(let i=0;i<tasks.length;i++)S.flags[tasks[i].flag]=!!(mask&(1<<i));
      S.lbT=0;bcur=null;lockedBark(door);
      const missing=tasks.filter(task=>!S.flags[task.flag]);
      ok('locked door names exactly the unfinished tests, combination '+mask,
        bcur.s===(missing.length?'Still to complete: '+missing.map(task=>task.label).join(', ')+'.':door.locked_bark),bcur.s);
    }
    S.flags=savedFlags;S.lbT=0;bcur=null;
    const generic={locked_bark:'Should check in first.'};lockedBark(generic);
    ok('other locked doors retain their existing message',bcur.s===generic.locked_bark,bcur.s);
    S.lbT=0;bcur=null;
  }
  said.length = 0; talk('alex'); settle(); ok('Alex before the tests: stage direction only', said[0] === ': Alex waits his turn.', said);
  said.length = 0; talk('doctor_vitals'); settle();
  ok('vitals: fitness acknowledged, raccoon brain, Attention Disorder, "Yep..."', has('Doctor: It shows. You\'re in very good shape.') && has('Alex: Probably my meds. They keep my raccoon brain from bouncing off the walls.') && has('Doctor: Ah, yes. Attention Disorder.') && has('Alex: Yep...') && S.flags.l5_vitals_done, said);
  said.length = 0; talk('doctor_vitals'); settle(); ok('vitals does not replay', said.length === 1, said);
  const visibleScanner = () => room.painting.layers.filter(layer => cond(layer.if));
  const scannerBefore = visibleScanner();
  ok('one aligned scanner layer is visible before the scan', scannerBefore.length === 1);
  talk('staff_aetheric'); settle(); press('st_questionnaire'); settle();
  { const A = room.props.find(P => P.id === 'ts_aetheric'); ok('Aetheric scan: analyzer crimson only after the scan', A && propSprite(A) === 'aetheric_analyzer_active' && lightOn(room.lightCfg.sources.find(s => s.id === 'analyzer_red')), A && propSprite(A)); }
  const scannerAfter = visibleScanner();
  ok('scan swaps the painted patch at the same pixel origin', scannerAfter.length === 1 && scannerBefore.length === 1 &&
    scannerBefore[0].image !== scannerAfter[0].image && scannerBefore[0].x === scannerAfter[0].x &&
    scannerBefore[0].y === scannerAfter[0].y);
  talk('staff_samples'); settle();
  said.length = 0; talk('alex'); settle(); ok('Alex after the last station: five thousand line', has('Alex: Man, I better get the whole five thousand for this.'), said);
  ok('all stations done; no rewards, marks or items', S.flags.l5_questionnaire_done && S.flags.l5_samples_done && S.flags.l5_aetheric_done && S.marks === before.marks && !S.inv.length);
  T('summons').fired = true;                       // softlock guard: the door itself also summons
  said.length = 0; press('summons_door'); settle();
  ok('summons from the door: hours pass (night), group door opens', has('Staff: We\'re ready for the group session. This way, please.') && S.flags.l5_tests_done && !exitLocked(room.exits.find(e => e.id === 'to_group')), said);
  const pre = snap();
  said.length = 0; useDoor('to_group'); settle();

  // ---------------------------------------------------------------- 8. group room
  ok('group room: arrival exchange, then the seat objective', rk === 'group_testing' && has('Alex: Nah. Just getting bored.') && S.flags.l5_group_entered && !S.run, rk);
  const parts = room.npcs.filter(n => /^participant_/.test(n.id));
  ok('six subjects (participants 01, 02, 06, 10 + Evan + Alex; 2026-12-05) and three observers', parts.length === 4 && ['participant_01', 'participant_02', 'participant_06', 'participant_10'].every(i => parts.some(n => n.id === i)) && room.npcs.some(n => n.id === 'alex') && ['attending_doctor', 'sadem_woman', 'xeras'].every(i => room.npcs.some(n => n.id === i)), parts.length);
  ok('no identity spoilers in labels or dialogue', room.npcs.every(n => !/sadem|xeras/i.test(n.name)) && !said.some(s => /sadem|xeras/i.test(s)), room.npcs.map(n => n.name));
  ok('Evan\'s empty chair is shown before he sits', room.props.some(P => P.id === 'gr_evan_chair' && cond(P.cond)));
  said.length = 0; for (const id of ['participant_06', 'participant_01', 'participant_10']) { talk(id); settle(); }
  ok('optional participant lines (three live speakers; student/elderly woman lines are library-only since 2026-12-05)', said.length === 3 && has('Young woman: Been here for hours. They could at least give us something to eat.') && has('Elderly man: Very thorough, aren\'t they? I don\'t think my own doctor\'s ever asked me that many questions.'), said);
  said.length = 0; talk('xeras'); let glowX = false; for (let i = 0; i < 400 && (dlg.length || S.run); i++) { tick(); glowX = glowX || PC.ents.some(e => e.kind === 'eye_glow' && e.npc === 'xeras'); } tick(2);
  ok('scarred man inspection: thoughts + actor-local glow; no name', has('Evan (thinking): That guy doesn\'t look much like a doctor.') && has('Evan (thinking): Must be the lighting.') && glowX, said);
  info.group_draw_ms = med(() => draw());
  { const sv = readSave(); ok('safe pre-session checkpoint in the group room', sv.cp.room === 'group_testing' && sv.flags.l5_group_entered && !sv.flags.l5_group_session_started, sv.cp); }
  said.length = 0; press('take_seat');
  let maxV = 0, sawVista = false, sawEvanPool = false, sawAlexPool = false, poses = new Set(), ends = 0, glow = false;
  // Level 5 now hands over to Interlude I (2026-11-29): the probe stops at the handover so the study's own end state is checked
  // here; the interlude and Level 6 have their own probe (level6.js).
  const fin = finish; let handTo = null; finish = function () { ends++; handTo = S.nextLevel; running = false; };
  for (let i = 0; i < 60 * 90 && running; i++) {
    tick(); maxV = Math.max(maxV, PC.cur.vignette); if (p.pose) poses.add(p.pose.n);
    for (const e of PC.ents) { const f = e.sprite && HF(e.sprite); if (f && f.kind === 'vista') sawVista = true; if (f && f.pool === 'evan') sawEvanPool = true; if (f && f.pool === 'alex') sawAlexPool = true; if (e.kind === 'eye_glow' && e.npc === 'sadem_evan') glow = true; }
  }
  finish = fin;
  const post = snap();
  ok('administration lines (doctor, impatient woman, dosage instructions)', has('Doctor: This evening we\'ll be conducting our first series of physiological tests. You\'ll shortly be receiving your promised dosage of ichor.') && has('Young woman: Hey, enough waiting around. Let\'s get that free shit.') && has(': Alex snickers.') && has('Doctor: And take the entire dose.'), said.slice(0, 5));
  ok('onset/collapse thoughts and narration in order; "Sleep." is last', ['Evan (thinking): Huh. That\'s nice.', 'Evan (thinking): Something\'s... different.', ': Voices become indistinct. Evan tries to steady himself. He reaches for the chair, misses, and falls.', 'Evan (thinking): Alex...', 'White-haired doctor: Sleep.'].every((s, i, a) => has(s) && (!i || said.indexOf(s) > said.indexOf(a[i - 1]))) && said[said.length - 1] === 'White-haired doctor: Sleep.', said.slice(-4));
  ok('level ends exactly once; fade to black owns the end', ends === 1 && !running && S.flags.l5_study_done && PC.fade && PC.fade.v >= .99, { ends });
  ok('the level hands over to Interlude I on black (Level 5 end text is only the fallback)', handTo === 'interlude_01_blue_rose' && LEVEL === 'study', { handTo, LEVEL });
  ok('scripted exposure at full Sanity: no Sanity, HP, marks, items, XP, abilities or Awakening change', JSON.stringify(post) === JSON.stringify(pre), { pre, post });
  ok('perception: bounded vignette; Evan viewpoint art (shared + evan); Alex\'s pool never used', maxV > .3 && maxV <= .85 && sawVista && sawEvanPool && !sawAlexPool, { maxV, sawVista, sawEvanPool, sawAlexPool });
  ok('Evan: seated, drinks, weak, falls, floor', ['study_seat', 'study_drink', 'study_weak', 'study_fall', 'study_floor'].every(k => poses.has(k)), [...poses]);
  ok('the white-haired doctor\'s eye glow is actor-local', glow);
  { const an = id => { const n = room.npcs.find(q => q.id === id); return n && n.anim; };
    const floor = parts.filter(n => an(n.id) === 'floor').length, seated = ['participant_10'].filter(i => an(i) === 'slump').length;
    ok('three on the floor (01, 02, 06), the elderly man unconscious seated, Alex down; chairs revealed', floor === 3 && seated === 1 && room.props.filter(P => /^gr_chair_/.test(P.id)).length === 4 && an('alex') === 'floor' && S.flags.l5_evan_stood && S.flags.l5_alex_down, { floor, seated }); }

  // ---------------------------------------------------------------- 9. reload from the pre-session checkpoint
  loadGame(); quiet(); said.length = 0; tick(30);
  ok('reload: group room, intro not replayed, no script/overlay/input lock', rk === 'group_testing' && !S.run && !dlg.length && !said.length && !(PC.fade && PC.fade.v > 0) && PC.cues.length === 0, { rk, said });
  let ends2 = 0; { const f2 = finish; finish = function () { ends2++; running = false; }; press('take_seat'); for (let i = 0; i < 60 * 90 && running; i++) tick(); finish = f2; }
  ok('replay after reload: one clean run to a single end', ends2 === 1 && said.filter(s => s === 'White-haired doctor: Sleep.').length === 1, { ends2 });

  { const old = readSave(); delete old.cp.layout; old.cp.x = 30; old.cp.z = 40;
    loadGame(old); quiet(); tick(2);
    const spawn = room.spawns.from_tests;
    ok('legacy group checkpoint resumes at the aligned entrance with its progress',
      rk === 'group_testing' && S.flags.l5_group_entered && !S.run &&
      !blocker(p.x, p.z, 0) && p.x === spawn.x && p.z === spawn.z && S.cp.layout === 'painted');
  }

  // ---------------------------------------------------------------- 10. interview branches B/E/sign and C/F/read (each converges)
  for (const [pl, want] of [[[1, 1, 1], ['Evan: I manage. I go to school. I have a life.', 'Doctor: I\'m not suggesting otherwise. We\'re interested in your experience with the substance.', 'Evan: Is this going to affect whether I qualify?', 'Doctor: We need an accurate medical history to conduct the study.']],
                            [[2, 2, 0, 0], ['Evan: It depends. Sometimes it helps me concentrate. Sometimes I just want to stop thinking.', 'Doctor: Would you describe that second effect as particularly desirable?', ': Evan looks down at his wrist.', 'Evan (thinking): Anonymity\'s guaranteed. Alright.']]]) {
    toRoom('interview_room', UPTO.interview); plan = pl; settle(); tick(60); settle();
    ok(`interview branch ${pl.join('/')}: lines present, converges to the waiver and the lounge`, want.every(has) && has('Doctor: Your mother was Cassandra Brewer, correct?') && S.flags.l5_waiver_signed && rk === 'research_lounge', said.filter(s => s.startsWith('Evan') || s.startsWith('Doctor')).slice(0, 5));
    ok(`interview branch ${pl.join('/')}: no lasting state besides completion`, Object.keys(S.flags).filter(f => f.startsWith('l5_')).sort().join() === [...UPTO.interview, 'l5_waiver_signed', 'l5_lounge_waiting'].sort().join(), Object.keys(S.flags));
  }
  // lounge phone with ichor carried: optional thought, nothing consumed
  toRoom('research_lounge', [...UPTO.interview, 'l5_waiver_signed']); settle(); addItem('ichor_vial', 'Ichor vial', ''); const inv0 = JSON.stringify(S.inv);
  said.length = 0; press('obs_phone'); settle();
  ok('lounge phone with ichor carried: "Could use some ichor right now." (no consumption)', has('Evan (thinking): Could use some ichor right now.') && JSON.stringify(S.inv) === inv0 && S.chars.evan.sanity === before.san, said);
  ok('existing levels untouched: Level 4 still starts in Alex\'s bedroom', (() => { HERO = 'alex'; begin('sneak'); return rk === 'alex_bedroom'; })());
  } catch (e) { ok('probe ran to the end without an exception', false, String(e) + ' @ ' + rk); }
  return { checks, info };
})();
