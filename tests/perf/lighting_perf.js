// Lighting cost per room (tests/perf/run_perf.py --breakdown, S2D_PERF_PROBE=lighting_perf.js). Draw JavaScript ms per
// frame (mean / p95 over 90 frames) in the Haven vertical-slice rooms that the lighting system dresses, plus unlit
// rooms (the overhead there must stay ~0), and the amortised frame time including raster.
(() => {
  const dt = 1 / 60, N = 90, out = {};
  const flush = () => { try { ctx.getImageData(0, 0, 1, 1); } catch (e) {} };
  const stat = a => { const s = a.slice().sort((x, y) => x - y); return {mean: +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(3), p95: +s[Math.floor(.95 * s.length)].toFixed(3)}; };
  const cases = (window.S2D_LIT_CASES || [['interlude', 'haven_airship_bay'], 
    ['errand', 'residential_street'], ['errand', 'diner'], ['breakfast', 'diner'], ['party', '0,0'], ['party', '2,-1'],
    ['errand', 'steamworks_station'], ['errand', 'steamworks_train'], ['opening', 'op_project'], ['opening', 'op_alarm'],
    ['littest', 'fp_dock'], ['littest', 'magick_lab']]);
  for (const [lvl, rid] of cases) {
    if (!LEVELS[lvl]) { out[lvl + ':' + rid] = 'no level'; continue; }
    try {
      begin(lvl); dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort');
      if (!ROOMS[rid]) { out[lvl + ':' + rid] = 'no room'; continue; }
      enter(rid); dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort');
      for (let i = 0; i < 30; i++) { step(dt); draw(); }   // warm caches
      const d = []; const T0 = performance.now();
      for (let i = 0; i < N; i++) { step(dt); const a = performance.now(); draw(); d.push(performance.now() - a); if (i % 30 === 29) flush(); }
      flush();
      out[lvl + ':' + rid] = {draw: stat(d), frame: +((performance.now() - T0) / N).toFixed(2), lit: !!room.lightCfg,
        model: room.lightCfg ? (room.lightCfg.layered ? 'layered' : 'screen') : null, lfx: typeof LFX !== 'undefined' ? {...LFX.stats} : null};
    } catch (e) { out[lvl + ':' + rid] = 'error ' + (e && e.message || e); }
  }
  return out;
})()
