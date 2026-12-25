// Animated background layers + perception controller acceptance probes
// (design/rules/animated-backgrounds-and-perception.md, "Tests and handoff"). Placeholder test level: test_level5_systems.
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}], info:{...}}.
(() => {
  const checks = [], info = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; };
  const start = () => { HERO = 'evan'; begin('l5test'); keys = {}; pressed = {}; quiet(); PC.dbg.panel = false; PC.dbg.band = null; PC.dbg.scale = 1; };
  const run = (sec, fps = 60) => { const n = Math.round(sec * fps); for (let i = 0; i < n; i++) step(1 / fps); };
  const put = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = p.vy = 0; p.on = true; snapCam(); };
  const frame = () => { quiet(); draw(); };
  const px = (x, y) => Array.from(ctx.getImageData(Math.round(x), Math.round(y), 1, 1).data.slice(0, 3));
  const atWorld = (x, y) => { const s = w2s(x + .5, y + .5); return px(s.x, s.y); };
  const near = (a, b, tol = 3) => a.every((v, i) => Math.abs(v - b[i]) <= tol);
  const layer = id => room.motion.layers.find(L => L.id === id);
  const toStudy = () => { enter('innsmouth_study_test'); put(jx(73), jz(220)); quiet(); };
  const sitDown = () => { step(1 / 60); pressed.use = 1; step(1 / 60); };
  const savedRules = JSON.stringify(RULES);

  // ---------- 0. opt-in: earlier levels untouched ----------
  {
    const bad = [];
    for (const lv of ['party', 'errand', 'breakfast', 'arkham', 'camtest', 'sneak']) {
      HERO = lv === 'party' || lv === 'camtest' || lv === 'sneak' ? 'alex' : 'evan'; begin(lv);
      if (perceptionLevel()) bad.push(lv + ': perception');
      for (const k in ROOMS) { if (!!ROOMS[k].motion !== (k === 'steamworks_train')) bad.push(k + ': motion'); enter(k); quiet(); step(1 / 60); draw(); if (pcVisible() || PC.cues.length || PC.fade) bad.push(k + ': perception drawn'); }
    }
    ok('earlier levels: only the Steamworks train has animated scenery; perception remains quiet', !bad.length, bad);
    HERO = 'evan'; begin('errand'); S.flags.awakening_evan = 1; CH().sanity = 30; run(2);
    ok('earlier level, awakened Evan at Sanity 30: controller stays neutral (legacy Sanity overlay keeps the job)', PCH.every(k => PC.cur[k] === 0) && !PC.st, PC.cur);
  }

  // ---------- 1. animated background layers ----------
  start();
  const M = room.motion;
  ok('train: 7 animated layers, static wall/floor cached below, frames cached above (background order kept)',
    M && M.layers.length === 7 && M.order[0].seg.length === 2 && M.order[M.order.length - 1].seg.length === 1 && M.order[M.order.length - 1].seg[0].placeholder.kind === 'frames', M && M.order.map(o => o.layer ? o.layer.id : o.seg.length));
  ok('train: initial speed from data (260 JSON px/s, converted once)', Math.abs(M.speed - 260 * K) < 1e-9 && (step(1 / 60), Math.abs(MOT.speed - 260 * K) < 1e-9), MOT.speed);
  // frame-rate independence: constant speed and a tween, exact travel integral
  {
    const tr = {}, ph = {};
    for (const fps of [30, 60, 144]) { start(); run(1, fps); tr['c' + fps] = MOT.travel; ph['c' + fps] = MOT.ph[layer('trackside_poles').i];
      start(); setSceneSpeed({ target: 0, duration: 2 }); run(2.5, fps); tr['t' + fps] = MOT.travel; ph['s' + fps] = MOT.speed; }
    ok('constant speed: same travel at 30/60/144 fps', Math.abs(tr.c30 - tr.c144) < 1e-6 && Math.abs(tr.c60 - tr.c144) < 1e-6 && Math.abs(tr.c60 - 260 * K) < 1e-6, tr);
    ok('constant speed: same pole phase at 30/60/144 fps', Math.abs(ph.c30 - ph.c144) < 1e-6 && Math.abs(ph.c60 - ph.c144) < 1e-6, ph);
    ok('arrival tween (260 -> 0 over 2 s): same distance at 30/60/144 fps, exactly stopped', Math.abs(tr.t30 - tr.t144) < 1e-6 && Math.abs(tr.t60 - tr.t144) < 1e-6 && Math.abs(tr.t60 - 260 * K) < 1e-6 && ph.s30 === 0 && ph.s144 === 0, tr);
  }
  // speed 0, slow, fast, reverse; ramp to zero without a phase reset
  {
    start(); setSceneSpeed(0); const L = layer('trackside_poles'), a = MOT.ph[L.i], hill = MOT.ph[layer('far_hills').i]; run(1);
    ok('speed 0: travel-driven layers hold still', MOT.ph[L.i] === a && MOT.ph[layer('far_hills').i] === hill, { a, b: MOT.ph[L.i] });
    ok('speed 0: drift layers (clouds, mist) keep drifting', MOT.ph[layer('clouds').i] !== layer('clouds').ph0, MOT.ph[layer('clouds').i]);
    start(); setSceneSpeed(-120); run(1);
    ok('reverse speed: travel runs backwards', Math.abs(MOT.travel + 120 * K) < 1e-6, MOT.travel);
    start(); setSceneSpeed(900); run(3);
    const per = Math.round(layerDim(L).w + L.gap);
    ok('fast speed: phases stay bounded in [0, tile period)', M.layers.every(Q => { const v = MOT.ph[Q.i]; return v >= 0 && v < Math.round(layerDim(Q).w + Q.gap); }), MOT.ph);
    start(); run(1); const before = MOT.ph[L.i]; setSceneSpeed({ target: 0, duration: 1 }); step(1 / 60);
    const d = MOT.ph[L.i] - before;
    ok('speed tween starts from the current phase (no reset/jump)', d > 0 && d < 260 * K / 60 + 1e-6, { before, after: MOT.ph[L.i], per });
  }
  // shared phase across windows, clipping, zoom and resize
  {
    start(); setSceneSpeed(0); put(jx(270), jz(225)); const L = layer('trackside_poles'); MOT.ph[L.i] = pmod(-200, Math.round(layerDim(L).w + L.gap)); frame();
    const per = Math.round(layerDim(L).w + L.gap), pole = [20, 16, 24], yy = 240;
    const xs = [200, 200 + per, 200 + 2 * per].map(x => x + 2), got = xs.map(x => atWorld(x, yy));
    ok('one phase across windows: the same pole layer shows at x, x+period, x+2*period in windows 2, 3 and 4', got.every(c => near(c, pole)), { xs, got });
    const wall = atWorld(287, yy), wall2 = (MOT.ph[L.i] = pmod(-287 + 2, per), frame(), atWorld(287, yy));
    ok('layers are clipped to the window mask (wall between windows unchanged with a pole behind it)', near(wall, wall2, 0) && !near(wall, pole, 6), { wall, wall2 });
    MOT.ph[L.i] = pmod(-200, per); const z2 = (frame(), atWorld(202, yy)); room.camCfg.zoom = 3; put(jx(170), jz(225)); frame(); const z3 = atWorld(202, yy);
    const cw = cv.width, ch = cv.height; cv.width = 1280; cv.height = 720; frame(); const rz = atWorld(202, yy); cv.width = cw; cv.height = ch; room.camCfg.zoom = 2; frame();
    ok('zoom 2x/3x and a canvas resize: pole at the same world position', near(z2, pole) && near(z3, pole) && near(rz, pole), { z2, z3, rz });
  }
  // camera parallax: displacement read from the actual transform; trackside (factor 0) is fixed to the room
  {
    start(); setSceneSpeed(0); const L = layer('far_hills'), T = layer('trackside_poles'); put(jx(60), jz(225)); const c0 = camX;
    const off = Q => { const left = (V.vx - V.ox) / V.zoom; return left + V.vw / V.zoom / 2 - room.motion.ax; };
    frame(); const d0 = off(L); put(jx(330), jz(225)); frame(); const d1 = off(L);
    ok('camera displacement measured from the room anchor via the drawn transform', Math.abs((d1 - d0) - (camX - c0)) < 1e-6 && camX > c0, { d0, d1, c0, c1: camX });
    ok('travel factors as authored (sky 0, far .09, mid .30, near .65, trackside 1.0)', [['sky', 0], ['far_hills', .09], ['mid_town', .3], ['near_trees', .65], ['trackside_poles', 1]].every(([id, f]) => layer(id).tf === f) && T.cf === 0, M.layers.map(q => [q.id, q.tf, q.cf]));
  }
  // dialogue keeps moving, inventory (pause) stops, room transitions reset, nothing saved, no collision or hero shift
  {
    start(); step(1 / 60); say([['Evan', 'Test line.']]); const a = MOT.travel; run(.5);
    ok('dialogue is not a pause: scenery keeps moving under a dialogue box', dlg.length && MOT.travel > a, { a, b: MOT.travel });
    dlg = []; S.invOpen = true; const b = MOT.travel; run(.5); S.invOpen = false;
    ok('inventory (pause) stops the scenery', MOT.travel === b, MOT.travel);
    run(1); takeExit(room.exits[0]); run(.1); takeExit(room.exits[0]); step(1 / 60);
    ok('room change resets motion locally (travel restarts, authored speed)', rk === 'train_cabin_test' && MOT.travel < 260 * K * .05 && Math.abs(MOT.speed - 260 * K) < 1e-9, { rk, travel: MOT.travel });
    const s = JSON.stringify(serialize());
    ok('scenery motion is never saved', !/travel|"ph"|MOT/.test(s), s.slice(0, 200));
    start(); put(jx(200), jz(225)); const bl = JSON.stringify(room.blocks), x0 = p.x, z0 = p.z; setSceneSpeed(900); run(2);
    ok('no collision or hero shift at speed', JSON.stringify(room.blocks) === bl && p.x === x0 && p.z === z0, { x0, x: p.x });
  }
  // levers (existing interact triggers) drive the speed tween
  {
    start(); const tr = room.triggers.find(q => q.id === 'brake_lever'), a = tr.area; put(jx(a.x + a.w / 2), jz(a.y + a.h / 2)); step(1 / 60); pressed.use = 1; step(1 / 60); run(4.2);
    ok('brake lever (interact trigger + background_speed effect) brings the scenery to rest', MOT.speed === 0 && !MOT.tw, MOT.speed);
  }
  // render overhead (info) + bound: full frames with vs without the animated layers, each flushed with a 1 px
  // readback (headless canvas defers work otherwise); median of 5 interleaved rounds
  {
    start(); put(jx(200), jz(225)); frame();
    const flush = () => ctx.getImageData(0, 0, 1, 1), N = 60, tm = f => { const t0 = performance.now(); for (let i = 0; i < N; i++) f(); return (performance.now() - t0) / N; };
    const keep = room.motion, rounds = [], stg = STG.off; STG.off = true;   // measure the layers, not what the static stage cache saves the other room
    for (let r = 0; r < 5; r++) {
      const on = tm(() => { draw(); flush(); });
      room.motion = null; delete bgCache[LEVEL + rk]; draw(); const off = tm(() => { draw(); flush(); });
      room.motion = keep; delete bgCache[LEVEL + rk]; draw(); rounds.push([on, off]);
    }
    STG.off = stg; const med = a => a.sort((x, y) => x - y)[a.length >> 1];
    info.train_draw_ms = { with_layers: +med(rounds.map(r => r[0])).toFixed(3), static_room: +med(rounds.map(r => r[1])).toFixed(3), overhead: +med(rounds.map(r => r[0] - r[1])).toFixed(3), quietest: +Math.min(...rounds.map(r => r[0] - r[1])).toFixed(3) };
    ok('animated layers (7 layers, 4 windows) add under 3 ms per frame (headless, quietest of 5 rounds: other load on the machine only adds)', info.train_draw_ms.quietest < 3, info.train_draw_ms);
  }

  // ---------- 2. perception controller ----------
  start();
  ok('test level opts in to perception; Evan starts pre-Awakening', !!perceptionLevel() && !artOpen('evan'), perceptionLevel());
  CH().sanity = 30; run(3);
  ok('pre-Awakening at Sanity 30: ambient stays neutral', !PC.st && PCH.every(k => PC.cur[k] < 1e-9), { st: PC.st, cur: PC.cur });
  S.flags.awakening_evan = 1; CH().sanity = 30; run(4);
  const fr = PERC.profiles.fraying.channels;
  ok('after Awakening: band read from the runtime (fraying) and channels approach its profile', PC.st === 'fraying' && Math.abs(PC.cur.vignette - fr.vignette) < .03 && Math.abs(PC.cur.haze - fr.haze) < .03, { st: PC.st, cur: PC.cur });
  {
    let n = 0; const sb = startBreakdown; startBreakdown = id => { n++; sb(id); };
    sanityChange('evan', -500, 'signature'); step(1 / 60); const st0 = PC.st; run(8); const st1 = PC.st, san = CH().sanity;
    startBreakdown = sb;
    ok('Sanity 0: Breakdown shown from the existing event (one trigger), then recovery band', n === 1 && st0 === 'breakdown' && st1 !== 'breakdown' && san >= SAN.breakdown.recover_to, { n, st0, st1, san });
  }
  {
    CH().sanity = 30; run(2); S.party.push('alex'); S.chars.alex = newChar('alex'); S.flags.awakening_alex = 1;
    runEffects([{ perception: { cue: 'study_thinning', scope: 'scene' } }]); run(1); const lv0 = pcLevel(PC.cues[0]);
    switchChar('alex'); run(.5);
    ok('actor switch: ambient recomputed for the new warlock (Alex, lucid) without interrupting the scene cue', HERO === 'alex' && PC.st === 'lucid' && PC.cues.length === 1 && pcLevel(PC.cues[0]) >= lv0, { HERO, st: PC.st, cues: PC.cues.map(c => c.id) });
  }
  // cues: saturation, accessibility, smoothing independent of frame rate, HUD untouched, no input lock
  {
    start(); for (const c of ['study_thinning', 'study_vista', 'study_weakness', 'study_intrusion', 'debug_preview']) runEffects([{ perception: c }]); run(6);
    ok('all cues at once: visual channels clamp at the readability cap, audio at 1', PCH.every(k => PC.cur[k] <= (PAUDIO[k] ? 1 : PACC.cap) + 1e-9) && PC.cur.vignette > .7 && PC.cur.distortion > .29, { cur: PC.cur, acc: PACC, cues: PC.cues.map(c => [c.id, pcLevel(c), c.int]) });
    PACC.distortion = 0; run(3); const dz = PC.cur.distortion; PACC.distortion = 1;
    ok('accessibility: reduce distortion drives the channel to zero', dz < .01, dz);
    const sm = {};
    for (const fps of [30, 144]) { start(); runEffects([{ perception: 'study_thinning' }]); run(2, fps); sm[fps] = PC.cur.haze; }
    ok('envelope + smoothing give the same result at 30 and 144 fps', Math.abs(sm[30] - sm[144]) < .01, sm);
    start(); frame(); const hud0 = px(100, 44); runEffects([{ perception: 'study_intrusion' }]); run(4); frame(); const hud1 = px(100, 44); // opaque health bar fill
    ok('HUD is drawn after perception (unchanged under a strong cue)', near(hud0, hud1, 0), { hud0, hud1 });
    const x0 = p.x; keys.right = true; run(.5); keys.right = false;
    ok('a full-strength cue never locks input (only scripts do)', p.x > x0 + 20 && !S.run, { x0, x: p.x });
    run(1); runEffects([{ fade: { to: 1, duration: .5 } }]); run(1); frame();
    ok('cinematic fade covers everything incl. HUD, and does not lock input', near(px(100, 44), [0, 0, 0], 0) && (keys.right = true, run(.2), keys.right = false, true) && p.x > x0 + 20, px(30, 30));
  }
  // scopes and cleanup: room change, interrupted script, level restart, load
  {
    start(); runEffects([{ perception: { cue: 'study_thinning', scope: 'room' } }, { perception: { cue: 'study_weakness', scope: 'scene' } }]); run(1);
    takeExit(room.exits[0]); step(1 / 60);
    ok('room-scoped cue cleared on room change; scene cue continues', PC.cues.map(c => c.id).join() === 'study_weakness', PC.cues.map(c => c.id));
    runEffects([{ script: [{ perception: 'study_intrusion' }, { intrusion: { kind: 'silhouette', x: 120, y: 220 } }, { wait: 30 }] }]); run(1);
    const had = PC.cues.some(c => c.id === 'study_intrusion' && c.scope === 'script') && PC.ents.length >= 3; S.run = null; run(3);
    ok('interrupted script: its cue and intrusions release and are removed', had && !PC.cues.some(c => c.id === 'study_intrusion') && !PC.ents.some(e => e.space === 'world'), { had, cues: PC.cues.map(c => c.id), ents: PC.ents.length });
    runEffects([{ fade: { to: 1, duration: 0 } }]); const sv = serialize(); start();
    ok('level restart clears cues, intrusions and fade', !PC.cues.length && !PC.ents.length && !PC.fade, PC);
    runEffects([{ perception: 'study_weakness' }]); loadGame(sv); step(1 / 60);
    ok('loading a save clears cues and fade (nothing perceptual is saved)', !PC.cues.length && !PC.fade && !/study_|perception/.test(JSON.stringify(sv)), PC.cues.length);
  }
  // ambient events: hysteresis near a band edge, seeded, never during dialogue
  {
    start(); S.flags.awakening_evan = 1; let spawned = 0;
    for (let i = 0; i < 60 * 30; i++) { CH().sanity = (Math.floor(i / 30) % 2) ? 39.9 : 40.1; const n = PC.ents.length; step(1 / 60); if (PC.ents.length > n) spawned++; }
    ok('flicker at a band edge (40 +/- 0.1 every 0.5 s): no one-shot intrusion fires', spawned === 0, spawned);
    const times = [];
    for (let r = 0; r < 2; r++) { start(); S.flags.awakening_evan = 1; const ts = []; for (let i = 0; i < 60 * 60; i++) { CH().sanity = 20; const n = PC.ents.length; step(1 / 60); if (PC.ents.length > n) ts.push(i); } times.push(ts.join()); }
    ok('ambient intrusions are seeded: same run, same times', times[0] && times[0] === times[1], times);
    start(); S.flags.awakening_evan = 1; let dlgSpawn = 0; for (let i = 0; i < 60 * 40; i++) { CH().sanity = 20; if (!dlg.length) say([['Evan', '...']]); const n = PC.ents.length; step(1 / 60); if (PC.ents.length > n) dlgSpawn++; } dlg = [];
    ok('no ambient intrusion during dialogue', dlgSpawn === 0, dlgSpawn);
  }
  // debug controls
  {
    start(); step(1 / 60); const s0 = MOT.speed; pcDebugKey('BracketRight'); const s1 = MOT.speed; pcDebugKey('KeyR'); const s2 = MOT.speed;
    pcDebugKey('Period'); pcDebugKey('Period'); const band = PC.dbg.band; run(2); const pv = PC.cur.vignette;
    pcDebugKey('Digit0'); const sc = PC.dbg.scale; pcDebugKey('KeyP'); const pr = PC.cues.some(c => c.id === 'debug_preview'); pcDebugKey('KeyO'); run(2);
    const san0 = CH().sanity; pcDebugKey('Minus'); const san1 = CH().sanity;
    ok('debug: scenery speed +40 / reverse, band preview, cue intensity, preview cue, clear all, Sanity -10',
      Math.abs(s1 - s0 - 40 * K) < 1e-9 && Math.abs(s2 + s1) < 1e-9 && band === 'strained' && pv > .1 && Math.abs(sc - 1.1) < 1e-9 && pr && !PC.dbg.band && PC.cues.every(c => c.rel) && san1 === san0 - 10,
      { s0, s1, s2, band, pv, sc, pr, san0, san1 });
    PC.dbg.panel = true; frame(); PC.dbg.panel = false; PC.dbg.scale = 1;
  }
  // actor-local intrusion: eye glow sits on that NPC's head on screen (camera transform applied), not a global filter
  {
    start(); toStudy(); runEffects([{ intrusion: { kind: 'eye_glow', npc: 'white_haired_man' } }]); run(1.5); frame();
    const n = room.npcs.find(q => q.id === 'white_haired_man'), s0 = w2s(n.x + n.face * 3, sy(n.z, 0) - 40 * K), c = px(s0.x, s0.y), far = px(s0.x - 60 * V.zoom, s0.y);
    ok('eye glow drawn at the NPC\'s head in screen space (red there, not elsewhere)', c[0] > c[2] + 40 && c[0] > c[1] + 40 && !(far[0] > far[2] + 40), { c, far, at: s0 });
  }
  // ---------- 3. the New Innsmouth study: scripted, independent of Sanity and Awakening ----------
  {
    start(); const ch = CH(), before = { san: ch.sanity, learned: [...ch.learned], story: [...ch.story], inv: S.inv.length, marks: S.marks, xp: ch.xp, hp: p.hp };
    let ends = 0; const fin = finish; finish = () => { ends++; fin(); };
    let bds = 0; const sb = startBreakdown; startBreakdown = id => { bds++; sb(id); };
    toStudy(); sitDown(); const stages = {};
    for (let i = 0; i < 60 * 40 && running; i++) { step(1 / 60); for (const c of PC.cues) stages[c.id] = stages[c.id] || +(i / 60).toFixed(1);
      if (S.run && PC.ents.some(e => e.kind === 'eye_glow')) stages.eyes = stages.eyes || +(i / 60).toFixed(1);
      if (PC.fade && PC.fade.v > .99) stages.dark = stages.dark || +(i / 60).toFixed(1);
      if (p.pose && p.pose.n === 'collapsed' && S.run) stages.evan_down = stages.evan_down || +(i / 60).toFixed(1); }
    stages.collapsed = room.npcs.filter(q => q.anim === 'collapsed').map(q => q.id).sort().join();
    finish = fin; startBreakdown = sb;
    info.study_timeline_s = stages;
    ok('study plays thinning -> vista -> weakness -> intrusion (eye glow on both men) -> fade, in order',
      stages.study_thinning < stages.study_vista && stages.study_vista < stages.study_weakness && stages.study_weakness < stages.study_intrusion && stages.eyes >= stages.study_intrusion && stages.dark > stages.study_intrusion, stages);
    ok('study: both participants collapse (named NPC anims), Evan held in the collapsed pose by the script', stages.collapsed === 'participant_man,participant_woman' && stages.evan_down > stages.study_weakness && stages.evan_down < stages.study_intrusion, stages);
    ok('study ends exactly once at Sleep (end screen)', ends === 1 && !running && document.getElementById('end').hidden === false && S.flags.l5t_study_done, { ends, running });
    ok('study: no Sanity change, no Breakdown, no reward, no XP, no new ability',
      ch.sanity === before.san && bds === 0 && ch.bd === 0 && S.inv.length === before.inv && S.marks === before.marks && ch.xp === before.xp &&
      JSON.stringify(ch.learned) === JSON.stringify(before.learned) && JSON.stringify(ch.story) === JSON.stringify(before.story), { before, after: { san: ch.sanity, bd: ch.bd, marks: S.marks } });
    ok('study ran pre-Awakening (independent of Sanity and Awakening)', !S.flags.awakening_evan, S.flags.awakening_evan);
    document.getElementById('end').hidden = true;
    start(); toStudy(); sitDown(); run(.5); S.run = null; run(4); S.flags.l5t_study_started = 1; const n0 = PC.cues.length; sitDown(); run(.2);
    ok('interrupted study cleans up; its trigger cannot replay once started', n0 === 0 && !S.run, { n0, run: !!S.run });
  }
  ok('combat and resource rules untouched', JSON.stringify(RULES) === savedRules, 'RULES changed');
  start();
  return { checks, info };
})()
