// What the first frame after entering a room pays for (S2D_PERF_PROBE=first_frame.js python tests/perf/run_perf.py --breakdown).
(() => {
  const flush = () => { try { CanvasRenderingContext2D.prototype.getImageData.call(ctx, 0, 0, 1, 1); } catch (e) {} }, out = {};
  const F = {drawBg: [() => drawBg, f => drawBg = f], drawPainting: [() => drawPainting, f => drawPainting = f], drawMotion: [() => drawMotion, f => drawMotion = f], drawDirectBg: [() => drawDirectBg, f => drawDirectBg = f], drawProp: [() => drawProp, f => drawProp = f], drawNpc: [() => drawNpc, f => drawNpc = f], drawHero: [() => drawHero, f => drawHero = f], hSky: [() => hSky, f => hSky = f], lfxMultiply: [() => lfxMultiply, f => lfxMultiply = f], drawFog: [() => drawFog, f => drawFog = f], drawUI: [() => drawUI, f => drawUI = f]};
  for (const [lv, rooms] of [['errand', ['residential_street', 'market_row', 'diner', 'steamworks_train', 'steamworks_hallway']], ['fangs', ['fp_skyport', 'fp_checkpoint', 'fp_lower_dock', 'fp_exterior']], ['settest', ['set_scale', 'set_ostet']], ['morning', ['brewer_living', 'haven_promenade']]]) {
    HERO = 'evan'; begin(lv); for (const k of rooms) { enter(k); dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort'); flush();
      const G = {}, st = [], old = {}; for (const n in F) { old[n] = F[n][0](); F[n][1](function (...a) { const s = performance.now(); st.push(0); try { return old[n].apply(this, a); } finally { flush(); const d = performance.now() - s, kid = st.pop(); if (st.length) st[st.length - 1] += d; G[n] = (G[n] || 0) + d - kid; } }); }
      const t0 = performance.now(); let js, all; try { draw(); js = performance.now() - t0; flush(); all = performance.now() - t0; } finally { for (const n in F) F[n][1](old[n]); }
      out[lv + '/' + k] = {frame_ms: +all.toFixed(0), top: Object.entries(G).map(([n, v]) => [n, +v.toFixed(0), 1]).sort((a, b) => b[1] - a[1]).slice(0, 5)}; for (let i = 0; i < 4; i++) draw(); } }
  return out; })()
