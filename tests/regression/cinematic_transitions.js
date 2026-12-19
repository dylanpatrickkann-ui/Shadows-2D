// Transitions between shots (design/rules/cinematics.md "Transitions between shots"), evaluated by harness.py.
// The outgoing shot keeps its camera, zoom, lighting, props and letterbox until it is concealed; the incoming shot is
// framed before it is visible; dissolves blend one snapshot and release it; skip / abort / level change restore gameplay.
// Part 1 plays the real opening reel frame by frame (step + draw, as the game loop does); part 2 uses test-only
// cinematics added to CINE at run time on the opening's painted rooms.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, frame = () => { step(dt); draw(); };
  const J = o => JSON.stringify(o), r4 = x => Math.round(x * 1e4) / 1e4;
  const finishes = []; const realFinish = finish; finish = () => { finishes.push(LEVEL); realFinish(); };
  const bars = () => S.cine ? S.cine.lb : cxBarsLb();
  const camNow = () => ({room: camShot && camShot.room, x: camShot && camShot.x, y: camShot && camShot.y, z: V.zoom});
  const toCine = (id, max = 60 * 400) => { let g = 0; while (S.cine?.id !== id && LEVEL === 'opening' && running && g++ < max) { if (dlg.length && !(S.cine && S.cine.block)) pressed = {use: 1}; frame(); } return S.cine?.id === id; };
  // canvas allocations (the dissolve snapshot is the only one a transition may make)
  const mk = document.createElement.bind(document); let canvases = 0;
  document.createElement = (tag, ...a) => { if (String(tag).toLowerCase() === 'canvas' && /\bcx(Snapshot|Draw|Tick|Begin|Release)\b/.test(new Error().stack || '')) canvases++; return mk(tag, ...a); };   // only the transition's own

  // ================= 1. the opening reel, every transition =================
  begin('opening'); let g = 0; while (!S.cine && g++ < 300) frame();
  ok('the first shot starts on black with its letterbox already in (no bars sliding in during the reveal)', S.cine?.id === 'cine_op_elysium' && PC.fade && PC.fade.v >= .99 && S.cine.lb === 1, {id: S.cine?.id, fade: PC.fade?.v, lb: S.cine?.lb});
  { let first = null, n = 0; while (S.cine?.id === 'cine_op_elysium' && n++ < 120) { frame(); if (!first && PC.fade && PC.fade.v < .99) first = camNow(); }
    const want = cineCamAt(S.cine.cam);
    ok('first shot: its framing is set before the fade from black starts (shot zoom, not the room camera)', first && first.room === 'op_elysium' && first.z > 1 - 1e-9 && Math.abs(first.z - 1) < .01, first); void want; }

  // walk the whole reel; per transition record what the screen showed
  const T = [];   // {from, to, style, out:[cam], handoff:{...}, inDone, release}
  let cur = null, lbMin = 1, lbFrom = null, lastId = S.cine?.id, bad = [], lineOverReveal = [], phoneA = [];
  g = 0;
  let resumed = null;
  // 2026-12-19: the Project hands over to the playable Haven morning, which hands back to Alex's alarm. The walk crosses that
  // gap by finishing the playable level at once (haven_morning.js plays it properly).
  const crossMorning = () => { const from = S.cine?.id || rk; if (S.cine) endCine('abort'); pcFade({to: 1, duration: 0}); S.nextLevel = 'opening'; finish(); let k = 0; while (!S.cine && k++ < 30) step(dt); resumed = {from, id: S.cine?.id, rk, fade: PC.fade?.v, lb: S.cine?.lb}; cur = null; };
  while ((LEVEL === 'opening' || LEVEL === 'morning') && running && g++ < 60 * 600) {
    if (LEVEL === 'morning') { crossMorning(); continue; }
    if (dlg.length && !(S.cine && S.cine.block)) pressed = {use: 1};
    const before = S.cine;
    step(dt);
    // hand-off frame: checked after step, before draw (nothing of the incoming shot has been drawn yet)
    if (cur && S.cine && S.cine !== before && S.cine.id === cur.to && !cur.handoff) {
      const C2 = S.cine, q = C2.cam && cineCamAt(C2.cam);
      cur.handoff = {room: rk, camRoom: camShot && camShot.room, shotZoom: camShot && camShot.zoom, q: q && {x: r4(q.x), y: r4(q.y), z: r4(q.z)},
        fade: PC.fade ? r4(PC.fade.v) : 0, cx: CX && CX.phase, snap: !!(CX && CX.snap), lb: C2.lb};
    }
    draw();
    if (dlg.length && S.cine && ((CX && CX.phase === 'in') || (S.cine.reveal && S.cine.clock < S.cine.reveal))) lineOverReveal.push(S.cine.id);
    if (S.phone && CX && CX.phase === 'in') phoneA.push(r4(cxReveal()));
    if (S.cine && S.cine.lb >= 1 && lbFrom == null) lbFrom = S.cine.id;
    if (lbFrom != null && LEVEL === 'opening') { const b = bars(); if (b < lbMin) { lbMin = b; bad.push({id: S.cine?.id, b, cx: CX && CX.phase}); } }
    if (cur && cur.handoff && !cur.done && (!CX || CX.C !== cur.C)) cur.done = true;
    if (CX && CX.phase === 'out' && (!cur || cur.C !== CX.C)) {
      const v = CX.v; cur = {C: CX.C, from: CX.C.id, to: v.cinematic, style: CX.style, out: [], v}; T.push(cur);
    }
    if (cur && CX && CX.phase === 'out' && CX.C === cur.C) cur.out.push({...camNow(), want: CX.C.cam && cineCamAt(CX.C.cam).z, lights: Object.keys(PRES.lights).length});
    if (S.cine && S.cine.id !== lastId) lastId = S.cine.id;
  }
  const byStyle = s => T.filter(x => x.style === s);
  ok('the history reel hands over to Haven morning and the day resumes at the alarm, opening from black with its bars in', resumed && resumed.id === 'cine_op_alarm' && resumed.rk === 'op_alarm' && resumed.fade > .9 && resumed.lb > .95, resumed);
  ok('the opening runs all eleven transitions through the transition step and hands over to the prologue', T.length === 11 && LEVEL === 'party' && finishes.includes('opening'), {n: T.length, LEVEL, T: T.map(x => x.from + '>' + x.to)});
  ok('no transition starts while the previous dissolve is still revealing (no double exposure, no cut-short reveal)', T.every((x, i) => !i || T[i - 1].done), T.map(x => [x.from, !!x.done]));
  ok('transition styles: fades through black, cross-dissolves and a cut', byStyle('fade').length === 3 && byStyle('dissolve').length === 7 && byStyle('cut').length === 1, T.map(x => x.style));
  // fade-out: the outgoing shot keeps its own camera, room and zoom every frame, and its move continues smoothly
  const outBad = [];
  for (const x of T) for (let i = 0; i < x.out.length; i++) {
    const c = x.out[i], pv = x.out[i - 1], room0 = x.C.room;
    if (c.room !== room0 || Math.abs(c.z - c.want) > 1e-6 || (pv && (Math.abs(c.x - pv.x) > 1.5 || Math.abs(c.z - pv.z) > .003))) { outBad.push({from: x.from, i, c, pv}); break; }
  }
  ok('every fade-out keeps the outgoing camera position and zoom (no snap to the room framing, moves stay continuous)', !outBad.length && T.filter(x => x.style === 'fade').every(x => x.out.length >= 40), outBad.slice(0, 3));
  ok('a prolonged move (14 s push) is still in progress and still advancing during its fade-out', (() => { const x = T.find(q => q.from === 'cine_op_hall'); const o = x && x.out; return o && o.length > 10 && o[o.length - 1].z > o[0].z && o[o.length - 1].z > 1 && o[o.length - 1].z < 1.08; })(), T.find(q => q.from === 'cine_op_hall')?.out.slice(-1));
  // hand-off: the incoming framing exists before the first frame is drawn, under full cover or the dissolve's snapshot
  const hoBad = T.filter(x => { const h = x.handoff; if (!h) return true; const framed = h.camRoom === h.room && h.q && Math.abs(h.shotZoom - h.q.z) < 1e-3;
    const hidden = x.style === 'fade' ? h.fade >= .99 : x.style === 'dissolve' ? h.cx === 'in' && h.snap : true; return !(framed && hidden && h.lb === 1); });
  ok('every incoming shot is framed (its own camera and zoom) before it becomes visible, with the letterbox carried over', !hoBad.length, hoBad.map(x => ({from: x.from, h: x.handoff})));
  ok('no line of the incoming shot is shown while its picture is still being revealed', !lineOverReveal.length, [...new Set(lineOverReveal)]);
  ok('the phone UI of the incoming close-up is revealed with the dissolve (not drawn at full strength over the outgoing plate)', phoneA.length > 10 && phoneA[0] < .05 && phoneA.every((v, i) => !i || v >= phoneA[i - 1]), phoneA.slice(0, 4));
  ok('the letterbox never drops between the first shot and the end of the reel', lbMin >= .999, bad.slice(0, 4));
  ok('every transition released its resources (no transition left, snapshot dropped)', CX === null && T.every(x => x.done), T.filter(x => !x.done).map(x => x.from));
  ok('after the reel the gameplay camera owns the prologue (no shot, room zoom)', !camShot && !S.cine && V.zoom === (room.camCfg ? room.camCfg.zoom : 1), {camShot, z: V.zoom});

  // ================= 2. generic transitions (test cinematics on the opening rooms) =================
  const mkCine = (id, roomId, body) => { CINE[id] = {id, room: roomId, actors: {hero: {ref: 'hero'}}, portraits: false, skippable: true, end: [], ...body}; return id; };
  const openAt = rid => { begin('opening'); dlg = []; if (S.cine) endCine('abort'); if (S.run) scriptCleanup(); S.cineQ = null; PC.fade = null; enter(rid); snapCam(); frame(); };
  const SH = (x, z, move) => ({shot: {x, y: 330, h: 120, zoom: z, ...(move ? {move} : {})}});

  // 2a. outgoing lighting, overlays and props are held until concealed, released after
  mkCine('zz_tr_in', 'op_alarm', {intro: [{letterbox: true}, SH(400, 1.3), {hold: 3}]});
  mkCine('zz_tr_out', 'op_project', {intro: [{letterbox: true}, SH(500, 1.15), SH(560, 1.4, 6), {lighting: {preset: 'emergency', t: 0}}, {prop: {id: 'monitor_screen', visible: false}}, {hold: 0.5}],
    outro: [{transition: {room: 'op_alarm', spawn: 'start', cinematic: 'zz_tr_in', style: 'fade', fade: 0.6, hold: 0.2, fade_in: 0.6}}]});
  openAt('op_project'); startCine('zz_tr_out'); g = 0; while (!CX && g++ < 400) frame();
  const mon = () => room.props.find(q => q.id === 'monitor_screen');
  const held = []; g = 0; while (CX && CX.phase === 'out' && g++ < 200) { frame(); if (S.cine?.id === 'zz_tr_out') held.push({ov: Object.values(LFX.ov).filter(o => o.scope === 'cinematic').length, rel: LFX.tw.some(w => w.del), hid: !!mon().hid, z: V.zoom, lb: S.cine.lb}); }
  ok('during the fade-out the cinematic lighting, hidden overlay, zoom and letterbox are all still the outgoing shot\'s', held.length > 30 && held.every(h => h.ov > 0 && !h.rel && h.hid && h.z > 1.15 && h.lb === 1), held.slice(-2));
  ok('at the hand-off the incoming cinematic owns the screen in its own room at its own zoom (cut framing, no default room camera)', S.cine?.id === 'zz_tr_in' && rk === 'op_alarm' && camShot?.room === 'op_alarm' && Math.abs(camShot.zoom - 1.3) < 1e-9 && PC.fade.v > .9, {id: S.cine?.id, rk, camShot, f: PC.fade?.v});
  ok('the outgoing room got its props and lighting back when it was released', !ROOMS.op_project.props.find(q => q.id === 'monitor_screen').hid && !Object.values(LFX.ov).some(o => o.scope === 'cinematic' && !LFX.tw.some(w => w.del && w.path)), LFX.ov);
  g = 0; while (PC.fade && g++ < 120) frame();
  ok('the fade-in reveals the incoming shot while it plays (incoming camera never reset)', !PC.fade && S.cine?.id === 'zz_tr_in' && Math.abs(V.zoom - 1.3) < 1e-9, {f: PC.fade, z: V.zoom});

  // 2b. cross-dissolve: one snapshot, a true blend, completes in fade_in s, released
  mkCine('zz_dx_in', 'op_alarm', {intro: [{letterbox: true}, SH(300, 1.2), SH(360, 1.3, 4), {hold: 4}]});
  mkCine('zz_dx_out', 'op_project', {intro: [{letterbox: true}, SH(560, 1.4), {hold: 0.3}], outro: [{transition: {room: 'op_alarm', spawn: 'start', cinematic: 'zz_dx_in', style: 'dissolve', fade_in: 1.0}}]});
  openAt('op_project'); const c0 = canvases; startCine('zz_dx_out'); g = 0; while (!CX && g++ < 400) frame();
  let X = CX, ho = null; g = 0;
  while (CX === X && X.phase === 'out' && g++ < 10) frame();
  ho = {id: S.cine?.id, phase: X.phase, snap: !!X.snap, w: X.snap && X.snap.width, cw: cv.width, z: camShot && camShot.zoom};
  ok('dissolve: hand-off on the next frame with a snapshot of the outgoing frame at canvas size, incoming shot framed under it', ho.id === 'zz_dx_in' && ho.phase === 'in' && ho.snap && ho.w === ho.cw && Math.abs(ho.z - 1.2) < 1e-3, ho);
  const snapRef = X.snap, px = (img, x, y) => { const d = img.getContext('2d').getImageData(x, y, 1, 1).data; return [d[0], d[1], d[2]]; };
  // find a pixel where the two plates differ, then check the blend at the half-way frame
  let n = 0; while (X.t < X.din * .5 - 1e-9 && n++ < 200) frame();
  const mid = {alpha: 1 - (u => u * u * (3 - 2 * u))(Math.min(1, X.t / X.din))};
  const keep = CX; CX = null; draw(); const inc = document.createElement('canvas'); inc.width = cv.width; inc.height = cv.height; inc.getContext('2d').drawImage(cv, 0, 0); CX = keep; draw();
  let best = null; for (let y = Math.round(cv.height * .2); y < cv.height * .8 && !best; y += 23) for (let x = 20; x < cv.width - 20; x += 31) { const a = px(snapRef, x, y), b = px(inc, x, y); if (Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]) > 120) { best = {x, y, a, b}; break; } }
  const m = best && px(cv, best.x, best.y), expect = best && best.a.map((v, i) => v * mid.alpha + best.b[i] * (1 - mid.alpha));
  ok('dissolve is a true cross-blend of the outgoing snapshot over the live incoming frame', best && m.every((v, i) => Math.abs(v - expect[i]) <= 6), {best, m, expect, alpha: mid.alpha});
  inc.width = inc.height = 0;
  const tIn = X.t; n = 0; while (CX === X && n++ < 200) frame();
  ok('dissolve completes in fade_in s and drops its snapshot (canvas freed, transition gone)', CX === null && Math.abs(tIn + n * dt - X.din) <= dt * 1.5 && snapRef.width === 0 && X.snap === null, {t: tIn + n * dt, din: X.din, w: snapRef.width});
  ok('a dissolve allocates exactly one canvas (no per-frame allocation)', canvases - c0 === 1, canvases - c0);
  ok('the incoming camera move carried on through the dissolve', S.cine?.id === 'zz_dx_in' && camShot.zoom > 1.2 && camShot.zoom < 1.3, camShot);

  // 2c. skip during the fade-out (skip_end replaces the transition): no leftover cover, transition gone
  mkCine('zz_sk_out', 'op_project', {intro: [{letterbox: true}, SH(560, 1.4), {hold: 0.2}], skip_end: [{fade: {to: 0, duration: 0}}],
    outro: [{transition: {room: 'op_alarm', spawn: 'start', cinematic: 'zz_tr_in', fade: 1.0, hold: 0.2}}]});
  openAt('op_project'); startCine('zz_sk_out'); g = 0; while (!(CX && CX.t > .4) && g++ < 400) frame();
  S.cine.skipReq = 1; frame(); frame(); g = 0; while (PC.fade && PC.fade.v > 0 && g++ < 60) frame();
  ok('skip during a fade-out: skip_end runs instead of the transition, no cover left, gameplay camera back', !S.cine && !CX && rk === 'op_project' && !camShot && (!PC.fade || PC.fade.v === 0) && !S.run && !p.kin, {cine: S.cine?.id, CX: !!CX, rk, camShot, f: PC.fade?.v});
  // without skip_end a skipped cinematic still reaches its destination (as before)
  mkCine('zz_sk2_out', 'op_project', {intro: [{letterbox: true}, SH(560, 1.4), {hold: 5}], outro: [{transition: {room: 'op_alarm', spawn: 'start', cinematic: 'zz_tr_in', fade: 0.3}}]});
  openAt('op_project'); startCine('zz_sk2_out'); frame(); S.cine.skipReq = 1; g = 0; while (S.cine?.id !== 'zz_tr_in' && g++ < 200) frame();
  ok('skip without skip_end still plays the transition to the next shot', S.cine?.id === 'zz_tr_in' && rk === 'op_alarm', {id: S.cine?.id, rk});

  // 2d. skip of the incoming shot while a dissolve is revealing it
  openAt('op_project'); CINE.zz_dx_in.skip_end = [{fade: {to: 0, duration: 0}}]; startCine('zz_dx_out'); g = 0; while (!(CX && CX.phase === 'in') && g++ < 400) frame();
  const sx = CX.snap; S.cine.skipReq = 1; frame(); g = 0; while (S.cine && g++ < 200) frame();
  ok('skip during a dissolve drops the snapshot at once and ends the incoming shot normally', !CX && sx.width === 0 && !S.cine && !camShot, {CX: !!CX, w: sx.width});

  // 2e. abort (room change) during the fade-out: the cover is cleared, control and camera return
  openAt('op_project'); startCine('zz_tr_out'); g = 0; while (!(CX && CX.t > .3) && g++ < 400) frame();
  enter('op_hall'); snapCam(); g = 0; for (let i = 0; i < 40; i++) frame();
  ok('abort during a fade-out: transition cancelled, screen uncovered, gameplay camera and control restored', !S.cine && !CX && (!PC.fade || PC.fade.v < .01) && !camShot && V.zoom === (room.camCfg ? room.camCfg.zoom : 1) && !p.kin && !S.run, {CX: !!CX, f: PC.fade?.v, camShot, z: V.zoom});
  // abort of the incoming shot while it is being revealed by a dissolve
  openAt('op_project'); startCine('zz_dx_out'); g = 0; while (!(CX && CX.phase === 'in') && g++ < 400) frame();
  const ax = CX.snap; enter('op_hall'); frame();
  ok('abort during a dissolve releases the snapshot', !CX && ax.width === 0 && !S.cine, {CX: !!CX});
  // a level change during a transition never inherits it
  openAt('op_project'); startCine('zz_dx_out'); g = 0; while (!(CX && CX.phase === 'in') && g++ < 400) frame();
  const lx = CX.snap; begin('party'); frame();
  ok('a level change during a transition releases it', !CX && lx.width === 0, {CX: !!CX});

  // 2f. hand back to gameplay (no incoming cinematic) with a dissolve: the bars fade out with the snapshot, then gameplay owns the camera
  mkCine('zz_gp_out', 'op_project', {intro: [{letterbox: true}, SH(560, 1.4), {hold: 0.6}], outro: [{transition: {room: 'op_alarm', spawn: 'start', style: 'dissolve', fade_in: 0.5}}]});
  openAt('op_project'); startCine('zz_gp_out'); g = 0; while (!(CX && CX.phase === 'in') && g++ < 400) frame();
  const lbs = []; g = 0; while (CX && g++ < 60) { lbs.push(r4(cxBarsLb())); frame(); }
  ok('a dissolve back to gameplay fades the letterbox out with the outgoing frame (no pop) and returns the room camera', lbs[0] > .95 && lbs.every((v, i) => !i || v <= lbs[i - 1]) && !camShot && !S.cine && rk === 'op_alarm' && V.zoom === (room.camCfg ? room.camCfg.zoom : 1), {lbs: lbs.slice(0, 3), camShot});

  // 2g. an "end" step (instant outro) turns the transition into a cut: still arrives, never strands the player
  mkCine('zz_end_out', 'op_project', {intro: [{letterbox: true}, SH(560, 1.4), {hold: 0.2}, {end: true}], outro: [{transition: {room: 'op_alarm', spawn: 'start', cinematic: 'zz_tr_in', style: 'dissolve'}}]});
  openAt('op_project'); startCine('zz_end_out'); g = 0; while (S.cine?.id !== 'zz_tr_in' && g++ < 200) frame();
  ok('a transition reached by an end step arrives as a cut', S.cine?.id === 'zz_tr_in' && rk === 'op_alarm' && !CX, {id: S.cine?.id, rk, CX: !!CX});

  for (const id of Object.keys(CINE)) if (id.startsWith('zz_')) delete CINE[id];
  document.createElement = mk; finish = realFinish;
  return {checks, transitions: T.map(x => ({from: x.from, style: x.style, out_frames: x.out.length}))};
})()
