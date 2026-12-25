// Hospital escape (hospital_awakening) + Emera's mining-drone bay (emera_drone_bay) probes, 2026-12-01 handoff
// (design/levels/hospital_escape_handoff/, tools/layout_hospital_escape.py). Evaluated inside the engine's block scope
// (see harness.py). Returns {checks, info}.
(() => {
  const checks = [], info = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : JSON.parse(JSON.stringify(got === undefined ? null : got)) });
  const DT = 1 / 60, said = [], poses = new Set();
  let sparkFx = 0, hiddenFrames = 0, stagedHidden = 0, stagedVisible = 0, modal = 0; const still = { frames: 0, clear: 0, ok: true };
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const clear = () => { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} };
  const watch = () => {
    if (p.pose) poses.add(p.pose.n);
    sparkFx = Math.max(sparkFx, fx.filter(f => f.sm).length);
    if (p.hidden) hiddenFrames++;
    if (S.flags.bay_panel_staged) { if (p.hidden) stagedHidden++; else stagedVisible++; }
    if (S.utilityModal) modal++;
    if (rk === 'hospital_exit') { still.frames++; if (PC.fade && PC.fade.v < .05) still.clear++; still.ok = still.ok && !!room.hideHero && room.bg[0].sprite === 'he_exit_still'; }   // the still plays through to the next level on its own
  };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (dlg.length) { const d = dlg[0]; if (!d._seen) { d._seen = 1; said.push((d.who || '') + ': ' + d.s); } pressed.use = 1; } step(DT); watch(); } };
  const settle = (max = 9000) => { let n = 0; while ((S.run || S.cine || dlg.length) && n < max && running) { tick(); n++; } if (running) tick(2); return n; };
  const T = id => room.triggers.find(q => q.id === id);
  const standIn = a => { for (let k = 0; k < 2; k++) for (let fx_ = .5; fx_ <= .95; fx_ += .05) for (const sx of [1, -1]) {
      const X = a.x + a.w * (sx > 0 ? fx_ : 1 - fx_), Y = a.y + a.h * (k ? .8 : .5); const x = jx(X), z = jz(Y); const [z0, z1] = zr();
      if (z >= z0 && z <= z1 && !blocker(x, z, p.y)) { p.x = x; p.z = z; p.vx = p.vz = 0; return true; } } return false; };
  const press = id => { const tr = T(id); if (!tr || !standIn(tr.area)) return false; step(DT); updTriggers(); if (!S.atInspect || S.atInspect.id !== id) return false; pressed.use = 1; step(DT); watch(); return true; };
  const enterArea = id => { const tr = T(id); if (!tr) return false; p.x = -999; step(DT); return standIn(tr.area) && (tick(2), true); };
  const useDoor = id => { const ex = room.exits.find(e => e.id === id); if (!ex || !standIn(ex.area)) return false; step(DT); updExits(0); if (S.atDoor !== ex) return false; pressed.use = 1; step(DT); quiet(); tick(3); return true; };
  const npcOn = id => npcsHere().some(n => n.id === id);
  const lit = id => room.lightCfg.sources.some(L => L.id === id && lightOn(L));
  const has = re => said.some(s => re.test(s));
  const fin = finish; let ends = 0; finish = function () { ends++; return fin.apply(this, arguments); };

  try {
  // ---------------------------------------------------------------- 1. hospital: direct start, waking, subject room
  clear(); HERO = 'evan'; begin('awakening'); quiet();
  ok('direct start: Evan in the subject room, main roster, no combat inputs', LEVEL === 'awakening' && HERO === 'evan' && rk === 'hospital_subject_room' &&
     S.roster === 'main' && ['attack', 'offense', 'powers', 'dash', 'board'].every(k => S.dis.has(k)), { LEVEL, HERO, rk });
  ok('room backdrop is the actor-free painted plate; beds, IV stands and cabinet are separate props', room.bg.length === 1 && room.bg[0].sprite === 'he_subject_room_plate' &&
     ['evan_bed', 'alex_bed', 'evan_iv', 'alex_iv', 'cabinet'].every(id => room.props.some(P => P.id === id && HF(P.env))));
  tick(5); ok('waking starts on black in the sleep pose', !!S.run && p.pose && p.pose.n === 'sleep', p.pose);
  settle();
  ok('dream, then waking narration; Evan ends up standing, checkpointed', S.flags.he_awake && has(/endless canvas/) && has(/sterile room/) && !S.run &&
     ['sleep', 'wake_sit', 'groggy'].every(n => poses.has(n)) && readSave() && readSave().level === 'hospital_awakening', { said, poses: [...poses] });
  ok('scene poses come from the hospital cast (room hero_scene), he stands and walks in the approved hospital clothes',
     room.heroScene === 'evan_hospital_scene' && META.evan_hospital_scene.anims.sleep && heroSpriteKey() === 'evan_hospital_walk' && frameCount(SPR.evan_hospital_walk, 'walk') === 8 && !room.heroOutfit && heroCostume() === 'evan_hospital_walk');
  const darkAtStart = !lit('ceiling_a') && !lit('ceiling_b');
  ok('Alex sleeps in the other bed; the corridor door is locked until he is up', npcOn('alex_asleep') && !npcOn('alex_up') && (useDoor('to_corridor'), rk === 'hospital_subject_room'));
  ok('IV label is the verbatim text', press('he_iv') && (settle(), has(/"Ichor 47% by volume, 53% adjusted isotonic saline by volume\."/)) && S.flags.he_iv_removed && poses.has('iv_hold'));
  ok('mirror: red eyes', press('he_mirror') && (settle(), has(/eyes glow red/)) && poses.has('face'));
  { const dark = darkAtStart, en = enterArea('he_lights'); settle();
    ok('room starts dark; the fluorescents come on as Evan nears the switch', dark && en && S.flags.he_lights_on && lit('ceiling_a') && lit('ceiling_b'), { dark, en, f: S.flags.he_lights_on, x: p.x, z: p.z }); }
  ok('dome camera noticed', press('he_camera') && (settle(), S.flags.he_camera_seen));
  ok('ichor IV glow is always red', ['evan_ichor', 'alex_ichor'].every(id => lit(id)) && AWAKE.rooms[0].lighting.sources.filter(L => /ichor/.test(L.id)).every(L => L.color === '#ff3a32' && !L.on_if));
  const invBefore = JSON.stringify(S.inv);
  ok('waking Alex: reach, fall, floor pair poses, Alex standing', press('he_wake_alex') && (settle(), S.flags.he_alex_up) &&
     ['reach', 'pair_floor', 'pair_sit', 'pair_hold', 'pair_rise'].every(n => poses.has(n)) && !npcOn('alex_asleep') && npcOn('alex_up') && has(/nestles/), [...poses]);
  ok('cabinet: Evan and Alex loot it, closed -> open -> looted states, no item granted yet', press('he_cabinet') && (settle(), S.flags.he_cabinet_looted) &&
     propSprite(room.props.find(P => P.id === 'cabinet')) === 'he_cabinet_looted' && npcOn('alex_cabinet') && !npcOn('alex_up') && JSON.stringify(S.inv) === invBefore && poses.has('loot'));
  ok('cabinet states share one canvas (swaps never move)', ['he_cabinet_closed', 'he_cabinet_open', 'he_cabinet_looted'].map(n => HF(n).w + 'x' + HF(n).h).every((v, i, a) => v === a[0]));
  { const ex = room.exits.find(e => e.id === 'to_corridor'); standIn(ex.area); tick(2); settle(); }
  ok('at the door Evan checks it (staged door-check pose)', S.flags.he_door_checked && poses.has('door_check'));
  ok('door opens once Alex is up', useDoor('to_corridor') && rk === 'hospital_corridor', rk);

  // ---------------------------------------------------------------- 2. corridor, Rose, stairwell, outside
  settle();
  ok('corridor: Evan and Alex move as one paired hero sprite; Alex senses the occupants', heroSpriteKey() === 'evan_alex_hospital' && SPR.evan_alex_hospital.walk5 && frameCount(SPR.evan_alex_hospital, 'walk') === META.evan_alex_hospital.anims.walk.length &&   // six-pose approved support walk (2026-12-03)
     S.flags.he_sensed && has(/feel people behind them/) && poses.has('pair_sense'));
  ok('plaques read verbatim: C-49 and B-52', press('he_plaques') && (settle(), has(/C-49 and B-52/)) && poses.has('pair_point'));
  { const ex = room.exits.find(e => e.id === 'to_stairs'); standIn(ex.area); tick(3); }
  ok('service stairs stay closed before Rose', rk === 'hospital_corridor');
  ok('Rose (lab coat) meets them; clothes stay in narration', npcOn('rose') && enterArea('he_rose') && (settle(), S.flags.he_rose_met) && has(/found clothes for them/) &&
     npcsHere().find(n => n.id === 'rose').sheet === 'rose_escape');
  { const ex = room.exits.find(e => e.id === 'to_stairs'); standIn(ex.area); tick(4); quiet(); }
  ok('the corridor leads to the service stairwell', rk === 'hospital_stairwell', rk);
  const endBefore = ends;
  ok('Rose opens the alarmed exit with a multitool, then the outside still', enterArea('he_bypass') && (settle(), S.flags.he_exit_open) && has(/multitool/) && still.frames > 0, { rk, still });
  ok('outside is a cinematic still: the hero is hidden (its actors are baked into the composite)', still.ok && still.clear > 5, still);
  settle();
  ok('outside narration, then the level hands over to the maintenance room (once)', S.flags.he_escaped && has(/strange moon/) && ends === endBefore + 1 &&
     LEVEL === 'maintenance' && HERO === 'evan' && document.getElementById('end').hidden, { ends, LEVEL, said: said.slice(-3) });
  info.hospital_lines = said.length;

  // reload mid-level: the Alex checkpoint restores the room state without replaying the wake
  clear(); HERO = 'evan'; begin('awakening'); quiet(); tick(5); settle(); const pr = press('he_wake_alex'); settle(); info.reload_press = pr; info.reload_flags = Object.keys(S.flags).join();
  loadGame(); tick(2); settle();
  ok('reload after waking Alex: same room, Alex standing, no replayed wake', LEVEL === 'awakening' && rk === 'hospital_subject_room' && S.flags.he_alex_up && npcOn('alex_up') && !S.run, { LEVEL, rk, up: S.flags.he_alex_up, run: !!S.run, sv: readSave() && readSave().flags });

  // ---------------------------------------------------------------- 3. maintenance room: no combat, two of three parts, save/load
  clear(); HERO = 'evan'; begin('maintenance'); quiet(); tick(3);
  ok('maintenance direct start: Evan only, combat disabled, powers locked', LEVEL === 'maintenance' && S.party.join() === 'evan' && S.dis.has('offense') && powersBlocked());
  ok('phone is gated before practice', !press('mr_phone'));
  ok('argument, then ordinary drawing', press('mr_help') && (settle(), S.flags.mr_help_done) && has(/besides me/));
  ok('three drawing stages unlock coaching, not magical Sketch', press('mr_draw') && (settle(), S.flags.mr_stroke_1) && press('mr_draw_2') && (settle(), S.flags.mr_stroke_2) && press('mr_draw_3') && (settle(), S.flags.l_maint_sketch_done && S.flags.mr_coached) && powersBlocked());
  pressed.utility = 1; tick(1);
  ok('tap alone cannot awaken Evan', !S.flags.mr_awakened && !S.run && !S.cine);
  keys.utility = true; pressed.utility = 1; tick(5);
  ok('holding U brings up star focus without awakening', S.mrFocus && !S.flags.mr_awakened);
  keys.utility = false; tick(3); settle();
  ok('release awakens both boys; offense remains locked', S.flags.mr_awakened && S.flags.awakening_evan && S.flags.awakening_alex && !powersBlocked() && S.dis.has('offense'));
  function placePart(id) {
    const P = room.props.find(q=>q.id===id);
    p.x=P.cx; p.z=P.zf; p.vx=p.vz=0;
    const result=useUtility('telekinesis',P);tick(120);
    return result.ok && utilityFlag('placed',P) && !P.hid;
  }
  ok('first part moves to a non-damaging anchor', placePart('part_1') && S.flags.mr_part_1 && !(room.enemies||[]).length);
  loadGame();quiet();tick(3);
  {const P=room.props.find(q=>q.id==='part_1'),A=room.props.find(q=>q.id==='bin_slot_1');
    ok('placed part stays in the bin after reload', utilityFlag('placed',P) && Math.abs(P.cx-A.cx)<1 && Math.abs(P.zf-A.zf)<1 && !P.hid);}
  ok('one part is insufficient', !press('mr_practice_done'));
  ok('any two parts suffice, third remains optional', placePart('part_3') && S.flags.mr_part_3 && !S.flags.mr_part_2 && press('mr_practice_done') && (settle(), S.flags.mr_cabinet_down));
  ok('inspect cabinet and phone; full apology and voicemail flag', press('mr_cabinet') && (settle(), S.flags.mr_cabinet_seen) && press('mr_phone') && (settle(), S.flags.l_maint_voicemail_left) && has(/Thanks for loving me/));
  ok('coastline is gated before the future conversation', !press('mr_window'));
  ok('Alex’s future conversation plays before the required reveal', press('mr_window_chat') && (settle(), S.flags.mr_window_chat_done) && has(/Now I can be someone/) && has(/wrap this whole city/));
  ok('window and Rose return hand over to Emera, flags retained', press('mr_window') && (settle(), LEVEL==='bay' && HERO==='emera' && S.flags.l_maint_voicemail_left && S.flags.l_maint_sketch_done && S.flags.mr_coast_revealed && has(/I can see land/) && has(/time to move/)));

  // ---------------------------------------------------------------- 4. mining-drone bay (Emera)
  said.length = 0; poses.clear(); sparkFx = 0; hiddenFrames = 0;
  clear(); HERO = 'emera'; begin('bay'); quiet(); tick(3);
  ok('bay: Emera playable on her own roster with her own atlas', LEVEL === 'bay' && HERO === 'emera' && S.party.join() === 'emera' && S.roster === 'emera' &&
     heroSpriteKey() === 'emera' && SPR.emera.idle0 && SPR.emera.walk7, { HERO, party: S.party });
  ok('bay plate + foreground workbench and crate as depth-sorted solid props', room.bg[0].sprite === 'mr_bay_plate' &&
     ['workbench', 'crate'].every(id => { const P = room.props.find(q => q.id === id); return P && P.solid && !P.layer && room.blocks.some(b => b.prop === P); }));
  { const P = room.props.find(q => q.id === 'workbench'), f = HF('mr_workbench_fg'), pf = HF('mr_bay_plate'), top = room.floorY[1] - pf.h;
    ok('foreground overlay lands on the plate\'s own pixels (place -> screen)', Math.abs((sy(P.zf, 0) - f.h) - (top + f.place.y)) <= 1 && Math.abs((P.cx - f.w / 2) - f.place.x) <= 1, { y: sy(P.zf, 0) - f.h, want: top + f.place.y });
    ok('Emera walking behind the workbench (z 36) sorts before it, so it occludes her', P.zf > 36 && P.zf - 4 > 40, P.zf); }
  ok('lift is not available before the scrap test', !press('bay_lift') && LEVEL === 'bay');
  ok('install and scrap test are gated behind diagnostics', !press('bay_install') && !press('bay_scrap_test'));
  ok('diagnostics: scripted walk round the drone with small contact sparks', press('bay_diagnose') && (settle(), S.flags.bay_diag_done) &&
     sparkFx > 0 && poses.has('crouch_work') && poses.has('interact') && has(/sixth mining drone/) && has(/oscillators/) && has(/Aether-drive/) && has(/lensing array is fried/), { sparkFx, poses: [...poses] });
  const call = said.findIndex(s => s === 'Emera: No call for three days. And now he calls at work. Damn it. You know what, Brewer? You can wait.');
  ok('Emera ignores Evan\'s call midway, verbatim, between the drive checks and the lensing array', call > said.findIndex(s => /Aether-drive/.test(s)) &&
     call < said.findIndex(s => /lensing array is fried/.test(s)) && S.flags.bay_call_ignored, said);
  ok('no voicemail in the bay (it plays later, on the lift)', !has(/voicemail|message/i));
  ok('the staged open-panel layer only shows while the hero is hidden', stagedHidden > 0 && stagedVisible === 0 && !p.hidden && !S.flags.bay_panel_staged, { stagedHidden, stagedVisible });
  ok('replacement array from the parts drawers', press('bay_parts') && (settle(), S.flags.bay_have_lens) && has(/replacement lensing array/));
  ok('install + restore power: intake glow on', !lit('intake_glow') && press('bay_install') && (settle(), S.flags.bay_powered) && lit('intake_glow') && has(/restores power/));
  { const a = room.props.find(q => q.id === 'scrap_in'), b = room.props.find(q => q.id === 'scrap_out');
    ok('scrap test: scrap rises into the intake and lands in the rear bins', a.hid && b.hid && press('bay_scrap_test') && (settle(), S.flags.bay_scrap_test) && a.hid && !b.hid && has(/rear collection bins/)); }
  ok('no repair minigame or utility modal at any point', modal === 0);
  // since 2026-12-24 the lift hands over to the ride (tests/regression/emera_lift_restaurant.js) instead of ending the slice
  const endsBay = ends;
  ok('the lift hands over to the ride, with no completion screen', press('bay_lift') && (settle(), S.flags.bay_lift) && LEVEL === 'elift' && HERO === 'emera' && ends === endsBay + 1 && document.getElementById('end').hidden, {LEVEL, ends, endsBay});
  if (S.cine) endCine('abort');
  info.bay_lines = said.length;
  } catch (e) { ok('probe ran without exceptions', false, String(e && e.stack || e)); }
  finish = fin; clear();
  return { checks, info };
})();
