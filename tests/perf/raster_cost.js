// Which drawing passes cost raster time (S2D_PERF_PROBE=raster_cost.js python tests/perf/run_perf.py --breakdown).
// Each pass is bracketed by 1-pixel readbacks, so queued work is paid before it and its own work inside it. Nested passes
// are subtracted from their parent (self time). ms per frame, mean of 6 frames.
(() => {
  const R = [['errand', 'steamworks_hallway'], ['errand', 'steamworks_station'], ['errand', 'diner'], ['littest', 'fp_dock'], ['littest', 'magick_lab'], ['fangs', 'fp_skyport'], ['fangs', 'fp_checkpoint'], ['fangs', 'fp_lower_dock'], ['morning', 'haven_park'], ['party', '0,0'], ['party', '2,-1']];
  const flush = () => { try { CanvasRenderingContext2D.prototype.getImageData.call(ctx, 0, 0, 1, 1); } catch (e) {} };
  const F = {drawPainting: [() => drawPainting, f => drawPainting = f], drawMotion: [() => drawMotion, f => drawMotion = f], drawDirectBg: [() => drawDirectBg, f => drawDirectBg = f], drawProp: [() => drawProp, f => drawProp = f], drawNpc: [() => drawNpc, f => drawNpc = f], drawHero: [() => drawHero, f => drawHero = f],
    lfxMultiply: [() => lfxMultiply, f => lfxMultiply = f], lfxHaze: [() => lfxHaze, f => lfxHaze = f], lfxPost: [() => lfxPost, f => lfxPost = f], lfxShadow: [() => lfxShadow, f => lfxShadow = f], applyLighting: [() => applyLighting, f => applyLighting = f], drawFog: [() => drawFog, f => drawFog = f], drawAmbient: [() => drawAmbient, f => drawAmbient = f], drawUI: [() => drawUI, f => drawUI = f], flushUi: [() => flushUi, f => flushUi = f], drawPerception: [() => drawPerception, f => drawPerception = f]};
  const out = {};
  for (const [lv, k] of R) { HERO = 'evan'; begin(lv); if (ROOMS[k]) enter(k); dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort');
    for (let i = 0; i < 25; i++) { step(1 / 60); dlg = []; draw(); } flush();
    let t0 = performance.now(); for (let i = 0; i < 12; i++) { draw(); flush(); } const whole = (performance.now() - t0) / 12, G = {}, st = [], old = {};
    for (const n in F) { old[n] = F[n][0](); F[n][1](function (...a) { flush(); const s = performance.now(); st.push(0); try { return old[n].apply(this, a); } finally { flush(); const d = performance.now() - s, kid = st.pop(); if (st.length) st[st.length - 1] += d; const g = G[n] = G[n] || {ms: 0, n: 0}; g.ms += d - kid; g.n++; } }); }
    try { t0 = performance.now(); for (let i = 0; i < 6; i++) { draw(); flush(); } } finally { for (const n in F) F[n][1](old[n]); }
    out[lv + '/' + k] = {frame_ms: +whole.toFixed(1), top: Object.entries(G).map(([n, g]) => [n, +(g.ms / 6).toFixed(2), g.n / 6]).sort((a, b) => b[1] - a[1]).slice(0, 7)}; }
  return out; })()
