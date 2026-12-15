// Cinematic frame-cost profile (tests/perf/run_perf.py). Not a pass/fail probe: it reports per-frame step and draw
// cost for every owned cinematic, plus the same room in gameplay, so engine changes can be compared before/after.
// step / draw: main-thread JavaScript per frame (what draw() costs to issue, including any synchronous image decode or
// conversion). frame: amortised step + draw + raster, flushing the canvas with a 1-pixel readback every 30 frames.
(() => {
  const dt = 1 / 60, FRAMES = 240, out = {render_scale: V && V.rs || (window.S2D_RENDER_SCALE || 1), cinematics: {}, gameplay: {}};
  const pct = (a, q) => { const s = a.slice().sort((x, y) => x - y); return +s[Math.min(s.length - 1, Math.floor(q * s.length))].toFixed(3); };
  const stat = a => a.length ? {mean: +(a.reduce((x, y) => x + y, 0) / a.length).toFixed(3), p95: pct(a, .95), max: pct(a, 1), n: a.length} : null;
  const flush = () => { try { ctx.getImageData(0, 0, 1, 1); } catch (e) {} };
  const levelOf = {};
  for (const [lid, key] of Object.entries(LEVEL_BY_ID)) levelOf[lid] = key;
  // the build records each cinematic's level folder in CINE[id].level when present; otherwise find the room
  const findLevel = id => {
    const J = CINE[id];
    if (J.level && levelOf[J.level]) return levelOf[J.level];
    for (const key of Object.values(LEVEL_BY_ID)) { try { LEVEL = key; reset(); if (ROOMS[J.room]) return key; } catch (e) {} }
    return null;
  };
  const realFinish = finish; finish = () => {};
  for (const id of Object.keys(CINE)) {
    const J = CINE[id]; if (J.attach) continue;
    const lvl = findLevel(id); if (!lvl) { out.cinematics[id] = {error: 'no level'}; continue; }
    try {
      begin(lvl); dlg = []; if (S.run) scriptCleanup(); enter(J.room); dlg = []; for (let i = 0; i < 3; i++) step(dt);
      // gameplay cost in the same room (no cinematic)
      const gd = [];
      for (let i = 0; i < 60; i++) { step(dt); const a = performance.now(); draw(); gd.push(performance.now() - a); }
      out.gameplay[J.room] = stat(gd);
      if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine && S.cine.id !== id) endCine('abort');
      if (!(S.cine && S.cine.id === id) && !startCine(id)) { out.cinematics[id] = {error: 'did not start'}; continue; }
      const st = [], dr = []; let f = 0; const T0 = performance.now();
      while (S.cine && f++ < FRAMES) {
        if (dlg.length && !S.cine.block) { pressed = dlg[0].ch ? {pick: 0} : {use: 1}; }
        let a = performance.now(); step(dt); st.push(performance.now() - a);
        a = performance.now(); draw(); dr.push(performance.now() - a); if (f % 30 === 0) flush();
      }
      flush(); const frame = +((performance.now() - T0) / f).toFixed(3);
      out.cinematics[id] = {room: J.room, step: stat(st), draw: stat(dr), frame, frames: f};
      if (S.cine) endCine('abort');
    } catch (e) { out.cinematics[id] = {error: String(e && e.message || e)}; }
  }
  finish = realFinish;
  out.decoded_mb = +(AM.decoded() / 1048576).toFixed(1);
  return out;
})()
