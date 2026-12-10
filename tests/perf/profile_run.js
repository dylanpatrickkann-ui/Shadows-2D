// Phase 7B runtime + asset profiler probe (tools/perf_profile.py). Runs inside the engine's scope in a page that is NOT
// pinned (real lazy loading, prefetch and release) with requestAnimationFrame stubbed: frames are driven through the
// engine's own loop() with synthetic 60 Hz timestamps, while real network loads and decodes land between frames.
//
// Measured: per-frame update (step) and render (draw) CPU time, classified by state (explore / dialogue / cinematic /
// encounter / loading); room and level transition latency (time until the loading gate opens); AM counters and per-asset
// rows (estimated decoded bytes = AM's own count, not GPU or process memory); JS heap (performance.memory, Chrome only).
// Config (replaced by the driver): {levels: [[level key, hero]], chain: bool, frames_per_room: n, input: 'walk'|'idle'}
(async () => {
  const CFG = __CFG__;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const now = () => performance.now();
  let ts = now();
  const out = { cfg: CFG, frames: [], transitions: [], levels: [], marks: [], env: {} };
  const settle = async (max = 30000) => { const t0 = now(); while (AM.blocking() && now() - t0 < max) await sleep(4); return Math.round(now() - t0); };
  const heap = () => (performance.memory ? performance.memory.usedJSHeapSize : null);
  // wrap step and draw: per-frame CPU split (the loop calls them by name)
  const step0 = step, draw0 = draw;
  let cur = null;
  step = function (dt) { const a = now(); try { return step0(dt); } finally { if (cur) cur.u += now() - a; } };
  draw = function () { const a = now(); try { return draw0(); } finally { if (cur) cur.r += now() - a; } };
  const kind = () => AM.blocking() ? 'loading' : S.cine ? 'cinematic' : dlg.length ? 'dialogue' : (S.enc && S.enc.room === rk) ? 'encounter' : S.run ? 'script' : 'explore';
  const frame = async (tag) => {
    ts += 1000 / 60; cur = { u: 0, r: 0, k: kind() }; const a = now();
    loop(ts);
    const f = { t: Math.round(a - out.t0), lv: LEVEL, rm: rk, k: cur.k, u: +cur.u.toFixed(3), r: +cur.r.toFixed(3), all: +(now() - a).toFixed(3), dec: AM.decoded(), tag };
    out.frames.push(f); cur = null;
    if (out.frames.length % 8 === 0) await sleep(0);   // let network/decode callbacks run (real time keeps moving)
    return f;
  };
  const inputFor = i => {
    if (dlg[0] && dlg[0].ch && !(S.cine && S.cine.block)) return { pick: 0 };
    if (dlg.length) return i % 6 === 0 ? { use: 1 } : {};
    return {};
  };
  const drive = async (n, walk) => {
    for (let i = 0; i < n && running; i++) {
      pressed = inputFor(i); keys = walk && !dlg.length && !S.cine ? { right: (i >> 6) % 2 === 0, left: (i >> 6) % 2 === 1 } : {};
      await frame();
    }
    keys = {}; pressed = {};
  };
  out.t0 = now();
  AM.profile(true);
  out.env.boot_settle_ms = await settle();
  out.env.boot = { decoded: AM.decoded(), fetched: AM.stats.fetched, bytes: AM.stats.bytes, heap: heap() };
  AM.mark('boot');
  for (const [lv, hero] of CFG.levels) {
    if (!LEVELS[lv]) { out.levels.push({ level: lv, skipped: 'unknown level' }); continue; }
    const d0 = AM.decoded(), rel0 = AM.stats.released, t0 = now();
    HERO = hero || HERO; begin(lv);
    const lvMs = await settle();
    AM.mark('level', { level: lv });
    const L = { level: lv, hero: HERO, level_transition_ms: lvMs + Math.round(now() - t0 - lvMs), gate_ms: lvMs, decoded_before: d0, decoded_after_start: AM.decoded(), rooms: [] };
    // the Level 1 chain plays itself through its cinematics into Level 3 (asset_loading.js does the same)
    if (CFG.chain && lv === 'errand') {
      enter('diner'); await settle(); dlg = []; keys = {}; pressed = {}; hitstop = 0; p.x = jx(390); p.z = jz(275); await frame('chain'); p.x = jx(590);
      let last = rk, guard = 0, roomT = now();
      while (LEVEL === 'errand' && guard++ < 30000) {
        if (rk !== last) { out.transitions.push({ kind: 'room', level: lv, from: last, to: rk, ready_on_entry: !AM.blocking(), ms: 0 }); last = rk; roomT = now(); }
        pressed = dlg[0] && dlg[0].ch && !(S.cine && S.cine.block) ? { pick: 0 } : dlg.length ? { use: 1 } : {};
        const f = await frame('chain');
        if (f.k === 'loading') out.transitions[out.transitions.length - 1] && (out.transitions[out.transitions.length - 1].ms += f.all);
      }
      L.chain = { frames: guard, ended_in: LEVEL };
    } else {
      const order = Object.keys(ROOMS);
      for (const k of order) {
        const a = now(), was = rk, ready = (() => { const N = AM.roomNeeds(k); return AM.ready(N.keys); })();
        if (k !== rk) enter(k);
        const ms = await settle();
        out.transitions.push({ kind: 'room', level: lv, from: was, to: k, ready_on_entry: ready, ms, wall_ms: Math.round(now() - a) });
        const sp = Object.values(ROOMS[k].spawns || {})[0]; if (sp) { p.x = sp.x; p.z = sp.z; p.y = 0; }
        dlg = []; S.cine && endCine('abort');
        await drive(CFG.frames_per_room || 90, CFG.input !== 'idle');
        if (LEVEL !== lv) break;   // a room ended the level
        L.rooms.push({ room: k, decoded: AM.decoded() });
      }
    }
    L.decoded_end = AM.decoded(); L.released = AM.stats.released - rel0; L.heap = heap();
    out.transitions.push({ kind: 'level', level: lv, ms: L.gate_ms });
    out.levels.push(L);
  }
  // memory recovery: back to the first level of the sequence after the last one
  if (CFG.levels.length > 1) {
    const [lv, hero] = CFG.levels[0], before = AM.decoded(); HERO = hero; begin(lv); await settle();
    for (let i = 0; i < 30; i++) await frame('recovery');
    out.recovery = { level: lv, decoded_before: before, decoded_after: AM.decoded(), released: AM.stats.released };
  }
  step = step0; draw = draw0;
  out.am = { summary: AM.summary(), stats: { ...AM.stats }, peak_decoded: AM.stats.peakDecoded, budget: AM.budget, max_active: AM.maxActive,
    rows: AM.profileRows(), log: AM.P.log.slice(-300), marks: AM.P.marks, holds: [...AM.holds.keys()], policy: AM.policy || null };
  out.env.heap_end = heap();
  out.env.real_ms = Math.round(now() - out.t0);
  AM.profile(false);
  return out;
})()
