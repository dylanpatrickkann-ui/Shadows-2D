// Baked room-cache memory after touring every room of several levels (tests/perf/run_perf.py --breakdown).
(() => { const dt = 1 / 60, bytes = () => { let b = 0; const add = c => { if (c && c.width) b += c.width * c.height * 4; };
    for (const k in bgCache) add(bgCache[k]); for (const k in MSEG) add(MSEG[k]); for (const k in skyCache) add(skyCache[k]); if (typeof HRS !== 'undefined') b += HRS.bytes; return b; };
  const out = {}; let peak = 0;
  for (const lvl of ['opening', 'party', 'errand', 'breakfast', 'arkham', 'sneak', 'study']) { if (!LEVELS[lvl]) continue;
    begin(lvl); dlg = []; if (S.run) scriptCleanup();
    for (const k of Object.keys(ROOMS)) { try { enter(k); dlg = []; if (S.run) scriptCleanup(); step(dt); for (let i = 0; i < 8; i++) draw(); } catch (e) {} peak = Math.max(peak, bytes()); }
    out[lvl] = +(bytes() / 1048576).toFixed(1); }
  return {after_each_level_mb: out, peak_mb: +(peak / 1048576).toFixed(1)}; })()
