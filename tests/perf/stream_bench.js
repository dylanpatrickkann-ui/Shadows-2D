// Streaming, memory and frame-cost benchmark (tests/perf/stream_bench.py). Runs on any build that has AM, so the same file
// measures "before" and "after". It drives the engine's own loop() with synthetic timestamps while real network loads and
// decodes land between frames, and dwells in each room for a fixed real time so prefetching gets what play would give it.
// window.__canvases() (installed by the Python side before the page runs) counts the canvases that are still alive.
window.BENCH = (() => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), DT = 1000 / 60, r1 = v => Math.round(v * 10) / 10, MB = b => Math.round(b / 1e5) / 10;
  const pct = (a, q) => { const s = a.slice().sort((x, y) => x - y); return s.length ? r1(s[Math.min(s.length - 1, Math.floor(q * s.length))]) : 0; };
  const mean = a => a.length ? r1(a.reduce((x, y) => x + y, 0) / a.length) : 0;
  let ts = performance.now();
  const flush = () => { try { ctx.getImageData(0, 0, 1, 1); } catch (e) {} };
  const quiet = () => { dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort'); };
  // one frame through the real loop, plus the raster it caused (a 1-pixel readback waits for it)
  const frame = () => { ts += DT; const a = performance.now(); loop(ts); const js = performance.now() - a; flush(); return {js, all: performance.now() - a}; };
  const settle = async (max = 120000) => { const t0 = performance.now(); while (AM.blocking() && performance.now() - t0 < max) await sleep(2); return r1(performance.now() - t0); };
  const mem = () => { const s = AM.summary(), c = window.__canvases(); return {am_decoded_mb: MB(s.decoded), am_peak_mb: MB(s.peakDecoded), baked_mb: MB(roomCacheBytes()), tint_mb: MB(LFX.cacheBytes || 0), canvas_live_mb: MB(c.bytes), canvas_live_n: c.n, fetched_mb: MB(s.stats.bytes)}; };
  // enter -> loading gate -> first frames -> steady frames, then stay a while so neighbours can arrive
  const visit = async (go, {frames = 45, dwell = 1200, play = false} = {}) => {
    const t0 = performance.now(); go(); const enter_ms = r1(performance.now() - t0), gate_ms = await settle(); if (!play) quiet();
    const first = [], all = [], js = []; let worst = 0;
    for (let i = 0; i < frames; i++) { const f = frame(); if (!play && dlg.length) dlg = []; if (i < 10) first.push(f.all); else { all.push(f.all); js.push(f.js); } worst = Math.max(worst, f.all); if (i % 3 === 0) await sleep(0); }
    const out = {room: rk, enter_ms, gate_ms, first_frame_ms: r1(first[0]), first10_worst_ms: r1(Math.max(...first)), frame_mean_ms: mean(all), frame_p95_ms: pct(all, .95), js_mean_ms: mean(js), ...mem()};
    const t1 = performance.now(); while (performance.now() - t1 < dwell) { frame(); await sleep(16); }
    out.dwell_worst_ms = 0; return out; };
  const level = async (key, rooms, o) => { const out = []; if (o && o.hero) HERO = o.hero; out.push({start: key, ...await visit(() => begin(key), o)}); for (const r of rooms) if (ROOMS[r]) out.push(await visit(() => enter(r), o)); return out; };
  // plays a cinematic to its end at 30 steps/s, drawing every third step; the loading gate is honoured and timed
  const cinematic = async (id, max = 90) => { const J = CINE[id]; if (!J) return {id, error: 'unknown'}; const t0 = performance.now(); if (ROOMS[J.room] && rk !== J.room) enter(J.room); quiet(); let gate = await settle(), stalls = 0; if (!startCine(id)) return {id, error: 'did not start'};
    const d = []; let n = 0, peak = 0;
    while (S.cine && n < max * 30) { if (AM.blocking()) { stalls++; gate += await settle(); } if (dlg.length && !S.cine.block) pressed = dlg[0].ch ? {pick: 0} : {use: 1}; step(1 / 30); if (n++ % 3 === 0) { const a = performance.now(); draw(); flush(); d.push(performance.now() - a); peak = Math.max(peak, AM.decoded()); } if (n % 12 === 0) await sleep(0); }
    const out = {id, sim_s: r1(n / 30), gate_ms: r1(gate), stalls, frame_mean_ms: mean(d), frame_p95_ms: pct(d, .95), frame_worst_ms: pct(d, 1), peak_decoded_mb: MB(peak), real_s: r1((performance.now() - t0) / 1000), ...mem()}; if (S.cine) endCine('abort'); quiet(); return out; };
  const realFinish = finish; finish = () => {};          // a bench run never leaves its level by itself
  return {sleep, settle, visit, level, cinematic, mem, frame, quiet, flush,
    owned: lv => Object.keys(CINE).filter(id => !CINE[id].attach && ROOMS[CINE[id].room] && (CINE[id].level ? CINE[id].level === lv : true))};
})();
'ok'
