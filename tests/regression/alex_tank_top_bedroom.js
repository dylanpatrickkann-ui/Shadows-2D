// Alex bedroom clothing correction (2026-12-17; design/levels/alex_tank_top_bedroom_handoff/INTEGRATION.md).
// Plays the Level 4 bedroom headless and checks Alex's outfit at every scripted beat, the prop/hand duplication rule, the
// loading gate for the outfit sheet, reload persistence and the reusable tank-top contextual set (Book Two).
// Evaluated inside the engine's block scope (see harness.py); async so the lazy sheets can finish slicing.
(async () => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const TANK = AM.key('@asset:art/atlases/prototype/alex_tank_top_atlas.png');
  const CTX = AM.key('@asset:art/atlases/prototype/alex_tank_top_contextual_atlas.png');
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (dlg.length) { const d = dlg[0]; if (d.ch) d.sel = 0; pressed.use = 1; } step(DT); } };
  const T = id => room.triggers.find(q => q.id === id);
  const standIn = a => { for (let y = a.y + a.h / 2, k = 0; k < 2; k++) for (let fx = .5; fx <= .95; fx += .05) for (const sx of [1, -1]) {
      const X = a.x + a.w * (sx > 0 ? fx : 1 - fx), Y = a.y + a.h * (k ? .8 : .5); const x = jx(X), z = jz(Y); const [z0, z1] = zr();
      if (z >= z0 && z <= z1 && !blocker(x, z, p.y)) { p.x = x; p.z = z; p.vx = p.vz = 0; return true; } } return false; };
  const press = id => { const tr = T(id); if (!tr || !standIn(tr.area)) return false; step(DT); updTriggers(); if (!S.atInspect || S.atInspect.id !== id) return false; pressed.use = 1; step(DT); return true; };
  // run the scripted beat; record the sheet and frame drawn at every step while a story pose plays
  const playBeat = (id, max = 4000) => { const seen = []; if (!press(id)) return null;
    for (let n = 0; n < max && (S.run || dlg.length); n++) { tick(); if (p.pose) seen.push({ pose: p.pose.n, sheet: heroSpriteKey(), frame: alexPose(SPR[heroSpriteKey()] || {}, heroSpriteKey()), dressed: !!S.flags.l4_hoodie_collected }); }
    tick(2); return seen; };
  const prop = id => room.props.find(q => q.id === id);

  try { localStorage.removeItem(SAVE_KEY); } catch (e) {}
  HERO = 'alex'; begin('sneak'); keys = {}; pressed = {}; quiet();
  ok('start: the level rule puts Alex in the tank top', heroLook().outfit === 'tank_top', heroLook());
  ok('loading gate: the tank-top sheet is part of what the loading screen waits for (not of the room\'s need)', AM.heroNeed && AM.heroNeed.has(TANK) && !AM.need.has(TANK), [...(AM.heroNeed || [])]);
  await AM.done(AM.E.get(TANK));
  ok('loading gate: once decoded the loader no longer blocks and the hero draws the tank-top sheet', !AM.blocking() && heroSpriteKey() === 'alex_tank_top', heroSpriteKey());

  // atlas contract: identifiers and layout preserved
  { const m = META.alex_tank_top;
    ok('tank-top atlas keeps its 89 identifiers, 448 px cells (x4) and anchor', m.names.length === 89 && m.cols === 8 && (m.acell || m.cell) === 448 && m.res === 4, [m.names.length, m.cols, m.acell, m.res]);
    ok('stereo, bodyspray and dress keep six frames each, hold on the last frame', ['stereo', 'bodyspray', 'dress'].every(a => m.anims[a].length === 6 && m.hold_last.includes(a)), m.anims);
    ok('dressing still hands over to the hoodie on its last frame', m.switch && m.switch.dress && m.switch.dress.frame === 5 && m.switch.dress.outfit === 'hoodie', m.switch); }

  // 01 stereo diagnosis: tank top, sitting on the desk chair
  const st = playBeat('stereo_diagnose');
  ok('diagnosis plays the stereo frames on the tank-top sheet only', st && st.some(s => s.pose === 'stereo') && st.filter(s => s.pose === 'stereo').every(s => s.sheet === 'alex_tank_top' && /^stereo[0-5]$/.test(s.frame)), st && st.slice(-2));
  ok('diagnosis completes and returns control in the tank top', S.flags.l4_stereo_inspected && !S.run && !p.pose && heroSpriteKey() === 'alex_tank_top', [S.flags.l4_stereo_inspected, heroSpriteKey()]);

  // 01 bodyspray + Darcy + Evan's message: the can is drawn once
  press('window_a'); tick(2);
  let canDuring = null, flagDuring = null;
  { const tr = T('spray_interrupt'); ok('bodyspray beat starts', press('spray_interrupt'), null);
    const seen = [];
    for (let n = 0; n < 6000 && (S.run || dlg.length); n++) { tick(); if (p.pose && p.pose.n === 'bodyspray') { seen.push(heroSpriteKey()); if (canDuring === null) { canDuring = cond(prop('bodyspray').cond); flagDuring = S.flags.l4_spray_in_hand; } } }
    tick(2);
    ok('spray plays on the tank-top sheet through Darcy and Evan\'s message', seen.length && seen.every(k => k === 'alex_tank_top'), [...new Set(seen)]);
    ok('nightstand can hidden while the can is in Alex\'s hand (no duplicate)', canDuring === false && flagDuring, { canDuring, flagDuring });
    ok('after the beat: empty-handed idle, can back on the nightstand, flag cleared, still the tank top', !p.pose && !S.flags.l4_spray_in_hand && cond(prop('bodyspray').cond) && heroSpriteKey() === 'alex_tank_top' && S.flags.l4_evan_message_read, { pose: p.pose, flag: S.flags.l4_spray_in_hand }); }

  // reload before dressing: the outfit survives (it is derived from saved flags, never reset by dialogue or reload)
  { const sv = JSON.parse(JSON.stringify(serialize())); loadGame(sv); quiet(); await AM.done(AM.E.get(TANK)); tick(2);
    ok('reload before dressing: still the tank top, no wardrobe reset', heroLook().outfit === 'tank_top' && heroSpriteKey() === 'alex_tank_top' && !S.flags.l4_hoodie_collected, [heroLook(), heroSpriteKey()]); }

  // 02 dressing: tank top until the last dressing frame, then the hoodie once
  { const dr = playBeat('take_hoodie');
    const ds = (dr || []).filter(s => s.pose === 'dress'), before = ds.filter(s => !s.dressed), after = ds.filter(s => s.dressed);
    ok('dressing frames play from the tank-top sheet (dress0-5) up to the hand-over', before.length && before.every(s => s.sheet === 'alex_tank_top' && /^dress[0-5]$/.test(s.frame)) && before[before.length - 1].frame === 'dress5', before.slice(-2));
    ok('after the hand-over the hoodie sheet draws its own idle (one switch, no missing dress frame)', after.every(s => s.sheet === 'alex' && !SPR.alex[s.frame] && !SPR.alex.dress0), after.slice(0, 2));
    ok('after dressing: hoodie (default) sheet, chair plain, outfit rule off', S.flags.l4_hoodie_collected && heroSpriteKey() === 'alex' && !heroLook().outfit && propSprite(prop('chair')) === 'chair_hoodie_plain', heroSpriteKey());
    const sv = JSON.parse(JSON.stringify(serialize())); loadGame(sv); quiet(); tick(2);
    ok('reload after dressing: stays in the hoodie', heroSpriteKey() === 'alex' && !heroLook().outfit, heroSpriteKey()); }

  // reusable contextual set (not a bedroom dependency)
  // (state-independent: earlier probes in the same page may already have merged it through the costume)
  { const L = LAZY_SHEETS.alex_tank_top_contextual, R = ROOMS[rk] ? rk : 'alex_bedroom';
    ok('the contextual atlas is not part of what the bedroom waits for or loads by level', L && L.merge === 'alex_tank_top' && !(L.levels || []).includes('sneak') && !AM.need.has(CTX) && !AM.heroNeed.has(CTX), { levels: L && L.levels, need: AM.need.has(CTX), hero: AM.heroNeed.has(CTX) }); }
  ensureSheet('alex_tank_top_contextual'); await AM.done(AM.E.get(CTX));
  { const SS = SPR.alex_tank_top, need = ['seat_idle', 'seat_look_down', 'seat_talk', 'seat_think', 'seat_face_hands', 'seat_recover', 'drink0', 'drink1', 'drink2', 'drink3', 'beer_talk', 'beer_lowered', ...[0, 1, 2, 3, 4, 5].map(i => 'floor_interact' + i)];
    ok('contextual frames merge into the tank-top sheet (18 frames)', need.every(n => SS[n]), need.filter(n => !SS[n]));
    ok('tank-top cells are untouched by the merge', ['idle0', 'stereo0', 'bodyspray5', 'dress5'].every(n => SS[n]), null);
    const r1 = CharFX.resolveAction(CFX, 'alex', 'alex_tank_top', 'drink'), r2 = CharFX.resolveAction(CFX, 'alex', 'alex_tank_top', 'sit');
    ok('semantic actions resolve on the tank-top costume: drink and sit', r1.ok && r1.animId === 'drink' && r1.anim.frames.length === 4 && r2.ok && r2.animId === 'sit', [r1.ok, r1.animId, r2.ok, r2.animId]);
    const r3 = CharFX.resolveAnimation(CFX, 'alex_tank_top', 'floor_interact', { strict: true });
    ok('floor_interact (generic seated prop interaction) resolves with 6 frames', r3.ok && r3.anim.frames.length === 6, r3.ok);
    ok('the hoodie costume does not gain the tank-top actions', !CharFX.resolveAnimation(CFX, 'alex_hoodie', 'floor_interact', { strict: true }).ok, null); }
  return { checks };
})()
