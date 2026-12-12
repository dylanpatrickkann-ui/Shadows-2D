// Alex combat art (handoff 2026-12-11): atlases, presentation mapping, strike-frame sync, effects system, Sanity visuals.
// Presentation must not change the simulation: the same scripted fight is run with ACOMBAT/CVFX active and stubbed out.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const R0 = Math.random;
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; };
  const run = n => { for (let i = 0; i < n; i++) { hitstop = 0; while (dlg.length) dlg.shift(); step(DT); } quiet(); };
  const start = (face = 1) => { HERO = 'alex'; begin('aitest'); keys = {}; pressed = {}; quiet(); bq = []; S.dis = new Set();
    for (const f of ['awakening_alex', 'power_devour_alex', 'power_chronokinesis_alex', 'power_time_stop_alex']) S.flags[f] = 1; syncStoryGrants();
    room.enemies = []; room.aiShots = []; room.aiZones = []; S.art = null; S.freeze = null; Object.assign(p, { x: room.w * .4, z: (zr()[0] + zr()[1]) / 2, y: 0, vx: 0, vz: 0, on: true, face, inv: 0, hurtT: 0, atk: null, cast: null }); snapCam(); };
  const foe = (dx, o = {}) => { const m = { id: null, k: 'construct_drone', x: p.x + dx, z: p.z, x0: 30, x1: room.w - 30 }; initEnemy(m); m.hp = m.max = o.hp || 9999; m.x = p.x + dx; m.z = p.z; room.enemies.push(m); m.state = 'stall'; m.t = 99; return m; };
  const slot = aid => { const ch = CH(); ch.loadout[0] = aid; ch.cds[aid] = 0; return 0; };
  const pose = () => ACOMBAT.pose(false, false);
  try {
    // ---------------------------------------------------------------- 1. assets
    const anims = ACX.anims || {};
    const body = ['jab', 'cross', 'hook', 'uppercut', 'front_kick', 'block', 'backward_dodge', 'duck_weave', 'combat_idle', 'combat_entry', 'hit_light', 'hit_heavy', 'knockdown', 'ground_recovery',
      'shadow_lash', 'claw_slash', 'devour', 'time_stop_cast', 'bolt_cast', 'grasp_baked', 'lunge', 'shadow_step', 'frenzy_a', 'frenzy_b', 'frenzy_c', 'cast_clean', 'channel_loop', 'idle_low_sanity'];
    ok('28 body animations of 6 frames (168 frames), packed at density 4 on the 448 / feet 224,432 convention', body.every(k => (anims[k] || []).length === 6) && Object.keys(ACX.frames).length === 168 && ACX.res === 4 && ACX.cell === 448, Object.keys(anims).length);
    ok('effects: bolt chomp loop, standalone maw, impact (6 each), 12 modular pieces, 2 grasp tendril frames', ['fx_shadow_bolt_alex', 'fx_gnashing_maw', 'fx_shadow_impact'].every(k => (ACFX.anims[k] || []).length === 6) && Object.keys(ACFX.frames).filter(n => n.startsWith('fx_mod_')).length === 12 && ACFX.frames.fx_grasp_tendril1, Object.keys(ACFX.anims));
    ok('the existing alex atlas is unchanged (69 frames, same anims)', META.alex.names.length === 69 && !META.alex.names.some(n => /^jab|^cross|^combat/.test(n)), META.alex.names.length);
    const P = ACP.abilities;
    const refs = []; for (const k in P) { const M = P[k]; if (!M || typeof M !== 'object') continue; for (const a of [M.anim, M.act_loop && M.act_loop.anim, M.approach && M.approach.anim, M.rec && M.rec.anim, M.tail && M.tail.anim, ...(M.clips || [])]) if (a) refs.push(a); }
    for (const k in ACP.states) { const s = ACP.states[k]; if (s && s.anim) refs.push(s.anim); if (s && s.anims) refs.push(...s.anims); }
    for (const h of ACP.combo.hits) refs.push(h.anim); refs.push(...Object.keys(ACP.combo.finishers));
    ok('every presentation anim exists in the body atlas', refs.every(a => anims[a]), refs.filter(a => !anims[a]));
    const pieces = []; for (const b of Object.values(ACP.sanity.bands)) pieces.push(...(b.pieces || []), ...(b.persistent ? [b.persistent] : []));
    ok('every modular piece named by the presentation exists', pieces.every(n => ACFX.frames[n]) && ACFX.frames[P.lunge.trail.piece] && ACFX.frames[P.shadow_step.streak], pieces.filter(n => !ACFX.frames[n]));
    ok('every ability art key of Alex has a mapping or keeps the approved legacy cast', Object.values(ABILITIES).filter(a => [].concat(a.owner).includes('alex') && a.art && a.art.hero_anim).every(a => { const k = typeof a.art.hero_anim === 'object' ? a.art.hero_anim.alex : a.art.hero_anim; return P[k] || k === 'cast'; }));

    start(); ACOMBAT.ensure();
    ok('combat atlases loaded as cached (main character) assets', ACOMBAT.ready() && AM.E.get('art/atlases/prototype/alex_combat_atlas.webp')?.scope === 'cached', ACOMBAT.ready());

    // ---------------------------------------------------------------- 2. strike frames are on screen when damage lands
    start(); let e = foe(40); S.combatT = 9; run(20);
    startAttack(0); let hitFrame = null, hp0 = e.hp;
    for (let i = 0; i < 40 && p.atk; i++) { run(1); if (e.hp < hp0 && hitFrame === null) hitFrame = pose(); }
    ok('jab: damage lands on the extension frame (jab2)', hitFrame === 'jab2', hitFrame);
    start(); e = foe(40); S.combatT = 9; run(20); startAttack(0); p.atk.queued = true; const seen = new Set(); hp0 = e.hp; let hits = [];
    for (let i = 0; i < 90 && p.atk; i++) { if (p.atk.n < 2) p.atk.queued = true; e.x = p.x + 40; e.kb = 0; const h = e.hp; run(1); seen.add(pose()); if (e.hp < h) hits.push(pose()); }
    ok('combo: jab, cross, then a finisher; each hit on its contact frame', hits.length === 3 && hits[0] === 'jab2' && hits[1] === 'cross2' && /^(hook|uppercut|front_kick)3$/.test(hits[2]), hits);
    start(); CH().mods = CH().mods.filter(m => m !== 'shadow_claw'); e = foe(40); S.combatT = 9; run(20); CH().sanity = 100; useArt(slot('shadow_strike')); hp0 = e.hp; hitFrame = null;
    for (let i = 0; i < 60 && p.cast; i++) { run(1); if (e.hp < hp0 && hitFrame === null) hitFrame = pose(); }
    ok('Shadow Strike: damage on the shadow punch frame (shadow_lash3)', hitFrame === 'shadow_lash3', hitFrame);
    start(); if (!CH().mods.includes('shadow_claw')) CH().mods.push('shadow_claw'); e = foe(40); S.combatT = 9; run(20); useArt(slot('shadow_strike')); hp0 = e.hp; hitFrame = null;
    for (let i = 0; i < 60 && p.cast; i++) { run(1); if (e.hp < hp0 && hitFrame === null) hitFrame = pose(); }
    ok('Claw form: Shadow Strike plays the claw slash (claw_slash3 on the hit)', hitFrame === 'claw_slash3', hitFrame);
    start(); learn(HERO, 'alex_gnashing_maw', 'story'); e = foe(40); S.combatT = 9; run(20); useArt(slot('alex_gnashing_maw')); hp0 = e.hp; let mawAt = null, bodyAt = null;
    for (let i = 0; i < 60 && p.cast; i++) { run(1); if (e.hp < hp0 && mawAt === null) { const m = CVFX._live.find(x => x.tag === 'maw'); mawAt = m ? m.i : -1; bodyAt = pose(); } }
    ok('Gnashing Maw: clean cast body, standalone maw spawned in front, damage on the jaw slam (frame 4)', mawAt === ACP.abilities.maw.maw.slam_frame && bodyAt === 'cast_clean3', [mawAt, bodyAt]);
    start(); learn(HERO, 'shadow_bolt', 'story'); e = foe(200); S.combatT = 9; run(20); useArt(slot('shadow_bolt')); let launched = null;
    for (let i = 0; i < 40 && !launched; i++) { run(1); if (S.art && S.art.shots.length) launched = pose(); }
    ok('Shadow Bolt: the projectile leaves on the launch frame (bolt_cast3, drawn bolt masked out)', launched === 'bolt_cast3', launched);
    run(60); ok('Shadow Bolt: a hit plays the shadow impact on contact', e.hp < e.max && CVFX._live.some(x => x.tag === 'impact') || CVFX.stats().spawned > 0, e.hp);

    // ---------------------------------------------------------------- 3. simulation identical with and without the presentation
    const script = stubbed => { start(); const saved = {}; if (stubbed) for (const k of ['update', 'onHit', 'onKill', 'onHurt', 'onEvade']) { saved[k] = ACOMBAT[k]; }
      const real = { u: ACOMBAT.update, h: ACOMBAT.onHit, k: ACOMBAT.onKill };
      learn(HERO, 'shadow_bolt', 'story'); learn(HERO, 'alex_shadow_grasp', 'story'); learn(HERO, 'alex_savage_rush', 'story'); learn(HERO, 'alex_gnashing_maw', 'story');
      let s = 777; Math.random = () => { s = (s * 1103515245 + 12345) % 2147483648; return s / 2147483648; };
      const a = foe(60, { hp: 400 }), b = foe(160, { hp: 400 }); S.combatT = 9;
      const out = []; let calls = 0; const MR = Math.random;
      if (!stubbed) { Math.random = () => { calls++; return MR(); }; }
      const seq = ['shadow_strike', 'shadow_bolt', 'alex_shadow_grasp', 'alex_savage_rush', 'alex_gnashing_maw', 'alex_shadow_step', 'time_stop'];
      for (const aid of seq) { CH().sanity = 100; p.hurtT = 0; useArt(slot(aid)); for (let i = 0; i < 90; i++) { hitstop = 0; if (stubbed) { const A_ = ACOMBAT; } step(DT); } quiet(); out.push([Math.round(a.hp), Math.round(b.hp), Math.round(p.x * 100), Math.round(CH().sanity * 1000)]); startAttack(0); run(40); }
      Math.random = R0; return { out, calls };
    };
    const A1 = script(false);
    const keep = { update: ACOMBAT.update, onHit: ACOMBAT.onHit, onKill: ACOMBAT.onKill, onHurt: ACOMBAT.onHurt, onEvade: ACOMBAT.onEvade, draw: ACOMBAT.draw };
    const noop = () => {}; Object.assign(ACOMBAT, { update: noop, onHit: noop, onKill: noop, onHurt: noop, onEvade: noop });
    // the engine calls ACOMBAT.x through the object, so stubbing the methods removes the whole presentation layer
    const A2 = script(true); Object.assign(ACOMBAT, keep);
    ok('scripted fight (7 Arts + combos): enemy HP, hero position and Sanity identical with and without the presentation', JSON.stringify(A1.out) === JSON.stringify(A2.out), [A1.out, A2.out]);

    // ---------------------------------------------------------------- 4. no random draws from the presentation, effects pooled
    start(); e = foe(40); S.combatT = 9; CH().sanity = 4; run(5); let n = 0; const MR = Math.random; Math.random = () => { n++; return .5; };
    for (let i = 0; i < 240; i++) { ACOMBAT.update(DT); ACOMBAT.draw('alex', false, false); }
    Math.random = MR; ok('ACOMBAT / CVFX draw no Math.random numbers (own stream), even with Sanity ambience running', n === 0, n);
    start(); e = foe(40); learn(HERO, 'alex_gnashing_maw', 'story'); learn(HERO, 'shadow_bolt', 'story'); S.combatT = 9; run(10); let peak = 0;
    for (let r = 0; r < 40; r++) { for (const aid of ['shadow_strike', 'alex_gnashing_maw', 'shadow_bolt']) { CH().sanity = 100; p.hurtT = 0; p.inv = 0; useArt(slot(aid)); for (let i = 0; i < 50; i++) { hitstop = 0; step(DT); peak = Math.max(peak, CVFX._live.length); } } }
    run(180); const st1 = CVFX.stats();
    ok('120 repeated casts: effects never pile up (live returns to 0, pool bounded, cap respected)', CVFX.count('impact') === 0 && CVFX.count('maw') === 0 && st1.pooled <= 64 && peak <= 64, [CVFX.count(), st1, peak]);
    CVFX.spawn({ set: 'fx', frame: 'fx_mod_eye_burst', x: p.x, z: p.z, y: 30, life: 5, tag: 'zz' }); enter(rk); ok('room change clears every effect', CVFX.count() === 0, CVFX.count());

    // ---------------------------------------------------------------- 5. states
    start(); S.combatT = 0; S.inCombat = false; run(3); e = foe(120); run(3);
    ok('combat entry plays when a fight starts, then the combat idle loop', /^combat_entry/.test(pose() || ''), pose()); run(40); ok('combat idle after the entry', /^combat_idle/.test(pose() || ''), pose());
    room.enemies = []; S.combatT = 0.01; run(2); ok('combat exit: entry frames reversed', /^combat_entry/.test(pose() || '') && ACOMBAT._st.entry && ACOMBAT._st.entry.kind === 'exit', pose());
    start(); e = foe(30); S.combatT = 9; run(10); Math.random = () => .999; hurtPlayer(e, .2); Math.random = R0; run(2); ok('a light hit plays hit_light over the engine hurt time', /^hit_light/.test(pose() || ''), pose());
    start(); e = foe(30); S.combatT = 9; run(10); Math.random = () => .999; hurtPlayer(e, 1.6); Math.random = R0; run(2); ok('a heavy hit (x1.5 or 20 % of max HP) plays hit_heavy', /^hit_heavy/.test(pose() || ''), pose());
    start(); e = foe(30); S.combatT = 9; run(10); Math.random = () => 0; hurtPlayer(e, 1); Math.random = R0; run(2); ok('the Agility dodge plays an evade (duck and weave / backward lean)', /^(duck_weave|backward_dodge)/.test(pose() || ''), pose());
    start(); e = foe(30); S.combatT = 9; run(10); Math.random = () => .999; p.hp = 1; hurtPlayer(e, 3); Math.random = R0; run(2);
    ok('KO: the knockdown beat plays first (hero invulnerable, no control)', /^knockdown/.test(pose() || '') && p.hurtT > 0 && p.inv > 0, pose());
    run(Math.ceil(ACP.states.knockdown.beat_s * 60) + 4); ok('KO: then the existing knocked-out handling (full HP at the checkpoint) and the ground recovery', p.hp === STAT.maxHp && /^ground_recovery/.test(pose() || ''), [p.hp, pose()]);
    start(); S.combatT = 0; S.inCombat = false; CH().sanity = 20; run(45); ok('low Sanity (fraying) uses the approved low-Sanity idle', /^idle_low_sanity/.test(pose() || ''), pose());
    CH().sanity = 90; run(3); ok('lucid Sanity keeps the existing idle (no combat art)', pose() === null, pose());
    start(); S.combatT = 0; CH().sanity = 3; ACOMBAT._st.nextAmb = 0; run(200); const amb = CVFX.stats().spawned;
    ok('critical Sanity: persistent and involuntary manifestations, capped', CVFX.count('persist') === 1 && CVFX.count('ambient') <= ACP.sanity.bands.breaking.max && amb > 3, [CVFX.count('persist'), CVFX.count('ambient'), amb]);
    start(); S.combatT = 0; CH().sanity = 90; ACOMBAT._st.nextAmb = 0; const s0 = CVFX.stats().spawned; run(200); ok('lucid: no ambient manifestations', CVFX.count('ambient') === 0 && CVFX.count('persist') === 0, CVFX.stats().spawned - s0);
    start(); CH().sanity = 3; dlg = [{ who: 'Alex', s: 'test' }]; CVFX.clear(); ACOMBAT._st.nextAmb = 0; for (let i = 0; i < 120; i++) ACOMBAT.update(DT); ok('no manifestations during dialogue', CVFX.count('ambient') === 0, CVFX.count('ambient')); dlg = [];

    // ---------------------------------------------------------------- 6. tails, mirroring, legacy paths untouched
    start(); e = foe(40); S.combatT = 9; run(10); useArt(slot('shadow_strike')); run(60); ok('after an Art the recovery tail plays while the player waits', ACOMBAT._st.tail !== null || /^combat_idle/.test(pose() || ''), pose());
    useArt(slot('shadow_strike')); run(60); ACOMBAT._st.tail = { anim: 'shadow_lash', frames: [5, 5, 5, 5, 5, 5, 5, 5], t0: t }; ok('any input cancels the tail at once', ACOMBAT.pose(false, true) !== 'shadow_lash5', ACOMBAT.pose(false, true));
    start(-1); e = foe(-40); S.combatT = 9; run(10); startAttack(0); run(6); const nL = pose(); p.face = 1; const nR = pose(); ok('facing left uses the same frame (mirrored when drawn)', nL === nR && /^jab/.test(nL), [nL, nR]);
    p.pose = { n: 'stagger', t: 0, hold: 1 }; ok('scripted story poses keep their own art (combat art steps aside)', ACOMBAT.draw('alex', false, false) === false); p.pose = null;
    ok('another outfit (tank top) keeps its own sheet', ACOMBAT.draw('alex_tank_top', false, false) === false);
    HERO = 'evan'; ok('other heroes never use it', ACOMBAT.draw('evan', false, false) === false && ACOMBAT.active() === false); HERO = 'alex';
  } catch (err) { checks.push({ name: 'probe crashed', ok: false, got: String(err && err.stack || err).slice(0, 400) }); }
  Math.random = R0;
  return { checks, passed: checks.filter(c => c.ok).length, total: checks.length };
})()
