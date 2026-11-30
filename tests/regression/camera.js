// Camera and interior scale acceptance probes (design/rules/camera-and-interior-scale.md, "Acceptance tests").
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const near = (a, b, e = 0.75) => Math.abs(a - b) <= e;
  const startCT = () => { HERO = 'alex'; begin('camtest'); keys = {}; pressed = {}; toast.t = 0; banner = 0; fade = 0; };
  const put = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = p.vy = 0; p.on = true; };
  const roomRect = () => { const b = room.camCfg.b, a = w2s(b.x0, b.y0), c = w2s(b.x1, b.y1); return { x0: a.x, y0: a.y, x1: c.x, y1: c.y }; };
  const px = (x, y) => Array.from(ctx.getImageData(x, y, 1, 1).data.slice(0, 3));
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const saveReserve = { ...HUD_RESERVE };

  // 1. unconfigured rooms keep the old camera exactly
  {
    const bad = [];
    for (const lv of ['errand', 'breakfast', 'arkham']) {
      HERO = 'evan'; begin(lv);
      for (const k in ROOMS) {
        enter(k);
        if (k === 'diner' && (lv === 'errand' || lv === 'breakfast')) continue; // these two rooms opt in to the Alpha camera
        for (const x of [0, 200, 640, 1200, 2400]) {
          p.x = x; camX = camTarget(); draw();
          const old = Math.max(0, Math.min((room.w || W) - W, x - W / 2));
          if (room.camCfg || V.zoom !== 1 || V.vx || V.vy || V.vw !== W || V.vh !== H || camX !== old || V.ox !== -Math.round(old) || V.oy !== 0 || camTargetY() !== 0)
            bad.push({ lv, k, x, camX, old, V: { z: V.zoom, ox: V.ox, oy: V.oy } });
        }
      }
    }
    ok('legacy rooms: zoom 1, full canvas, x = old formula, y = 0', !bad.length, bad.slice(0, 3));
  }
  ok('legacy string "fixed" is still informational only', roomCam({camera: 'fixed'}) === null, null);
  ok('the furnished diner opts in to the Alpha camera', (() => { HERO = 'evan'; begin('breakfast'); return room.camCfg?.zoom === 2; })(), room.camCfg);

  // 2. same inputs -> identical logical results at every zoom (and with no camera at all)
  const script = [['right', 40], ['right+down', 25], ['jump', 1], ['left', 30], ['up', 20], ['use', 1], ['right', 60], ['down', 20], ['jump+left', 1], ['left', 50], ['use', 1]];
  const run = (zoom, room0, at) => {
    startCT(); if (room0 !== rk) { enter(room0); }
    for (const k in ROOMS) if (ROOMS[k].camCfg) { if (zoom === null) ROOMS[k].camCfg = null; else ROOMS[k].camCfg.zoom = zoom; }
    put(...at); snapCam();
    const trace = [];
    for (const [k, n] of script) for (let i = 0; i < n; i++) {
      keys = {}; for (const kk of k.split('+')) { if (['jump', 'use'].includes(kk) && i === 0) pressed[kk] = 1; keys[kk] = kk !== 'use'; }
      step(DT); draw();
      trace.push([rk, +p.x.toFixed(4), +p.z.toFixed(4), +p.y.toFixed(4), p.on, S.atInspect && S.atInspect.id, S.atDoor && S.atDoor.id, bcur && bcur.s, dlg.length]);
    }
    keys = {}; return JSON.stringify(trace);
  };
  for (const [rid, at] of [['alex_bedroom_test', [jx(60), jz(228)]], ['test_hallway', [jx(200), jz(220)]]]) {
    const ref = run(1, rid, at), diffs = [2, 3, 4, 2.5, null].filter(z => run(z, rid, at) !== ref);
    ok(`${rid}: movement/collision/jump/interaction identical at 1x, 2x, 2.5x, 3x, 4x and without camera`, !diffs.length, diffs);
  }

  // 3. small fixed room: centred, outside fill, no tiling, whole room and every floor spot in view
  startCT(); put(jx(60), jz(228)); draw();
  {
    const r = roomRect(), C = room.camCfg;
    ok('bedroom: fixed 3x camera', V.zoom === 3 && C.mode === 'fixed', { z: V.zoom, m: C.mode });
    ok('bedroom: centred in the viewport on both axes', near((r.x0 + r.x1) / 2, V.vx + V.vw / 2, 1) && near((r.y0 + r.y1) / 2, V.vy + V.vh / 2, 1), r);
    ok('bedroom: whole room inside the viewport', r.x0 >= V.vx && r.x1 <= V.vx + V.vw && r.y0 >= V.vy && r.y1 <= V.vy + V.vh, r);
    ok('bedroom: outside fill left and right, not stretched/tiled art', String(px(Math.floor(r.x0) - 20, 300)) === String(hex(C.fill)) && String(px(Math.ceil(r.x1) + 20, 300)) === String(hex(C.fill)), [px(Math.floor(r.x0) - 20, 300), px(Math.ceil(r.x1) + 20, 300)]);
  }
  {
    // flood fill the walkable floor from the spawn (4 px grid, same collision test the player uses)
    const [z0, z1] = zr(), G = 4, seen = new Set(), q = [[Math.round(p.x / G), Math.round(p.z / G)]], cells = [];
    const free = (x, z) => x >= 14 && x <= RW() - 14 && z >= z0 && z <= z1 && !blocker(x, z, 0);
    while (q.length) { const [i, j] = q.pop(), key = i + ',' + j; if (seen.has(key)) continue; seen.add(key); const x = i * G, z = j * G; if (!free(x, z)) continue; cells.push([x, z]); q.push([i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]); }
    let total = 0; for (let x = 16; x <= RW() - 14; x += G) for (let z = Math.ceil(z0 / G) * G; z <= z1; z += G) if (free(x, z)) total++;
    ok('bedroom: every free floor cell is reachable from the spawn', cells.length >= total - 2, { reach: cells.length, total });
    const reachArea = a => cells.some(([x, z]) => { const X = x / K, Y = FY0 + z / K; return X >= a.x - 6 && X <= a.x + a.w + 6 && Y >= a.y - 6 && Y <= a.y + a.h + 6; });
    const unreach = [...room.triggers.map(t => t.id).filter(id => !reachArea(room.triggers.find(t => t.id === id).area)), ...room.exits.filter(e => !reachArea(e.area)).map(e => e.id)];
    ok('bedroom: every interaction and the door can be reached', !unreach.length, unreach);
    const off = cells.filter(([x, z]) => { const f = w2s(x, sy(z, 0)), h = w2s(x, sy(z, 0) - 66); return f.x < V.vx || f.x > V.vx + V.vw || f.y > V.vy + V.vh || h.y < V.vy; });
    ok('bedroom: Alex fully in frame at every reachable spot', !off.length, off.slice(0, 3));
  }

  // 4. follow room larger than the view: clamps at both ends; mixed axes (x clamps, y centres)
  startCT(); takeExit(room.exits[0]);
  {
    const span = V.vw / 2, C = room.camCfg, cy = (C.b.y0 + C.b.y1) / 2 - (camViewport().vh / C.zoom) / 2;
    ok('door to hallway: snapped, 2x follow on the first frame', (draw(), rk === 'test_hallway' && V.zoom === 2 && camX === camTarget() && camY === camTargetY()), { rk, z: V.zoom });
    const at = x => { put(x, jz(225)); snapCam(); draw(); return { camX, camY }; };
    const L = at(14), R = at(room.w - 14), M = at(room.w / 2), M2 = (put(room.w / 2, zr()[0]), snapCam(), { camY });
    ok('hallway: clamps at the left end', L.camX === 0, L);
    ok('hallway: clamps at the right end (room bound)', near(R.camX, C.b.x1 - span, .01), { R, want: C.b.x1 - span });
    ok('hallway: follows in the middle', near(M.camX, room.w / 2 - span / 2, .01), M);
    ok('hallway: room shorter than the view is centred vertically at any depth', near(M.camY, cy, .01) && near(M2.camY, cy, .01), { M, M2, cy });
  }
  ok('axis maths never uses an inverted interval', camAxis(0, 100, 300, 999) === -100 && camAxis(0, 1000, 300, -50) === 0 && camAxis(0, 1000, 300, 5000) === 700, null);

  // 5. transitions small <-> large <-> legacy, checkpoint reload
  startCT(); takeExit(room.exits[0]); put(jx(505), jz(225)); step(DT); draw();
  ok('hallway edge -> legacy street: zoom 1, y 0, no outside fill', rk === 'test_alley' && V.zoom === 1 && V.legacy && camY === 0, { rk, z: V.zoom });
  put(jx(20), jz(280)); step(DT); draw();
  ok('street edge -> hallway: camera framed for the hallway on the first frame', rk === 'test_hallway' && V.zoom === 2 && camX === camTarget(), { rk, camX, t: camTarget() });
  {
    startCT(); takeExit(room.exits[0]); S.cp = { room: 'test_hallway', x: jx(300), z: jz(220) }; const sv = serialize();
    startCT(); enter('test_alley'); put(200, 120); snapCam(); draw();
    loadGame(sv); draw();
    ok('checkpoint reload into a camera room frames it before drawing', rk === 'test_hallway' && V.zoom === 2 && camX === camTarget() && camY === camTargetY() && near(p.x, jx(300), .01), { rk, z: V.zoom });
  }

  // 6. HUD and dialogue stay screen-space; viewport reservation and resize
  {
    const o = drawUI; let tr = null; drawUI = function () { tr = ctx.getTransform(); return o(); };
    startCT(); say([['Evan', 'Test line.']]); draw(); const t3 = tr; dlg = []; S.invOpen = true; draw(); const t3i = tr; S.invOpen = false;
    HERO = 'evan'; begin('errand'); draw(); const t1 = tr; drawUI = o;
    ok('HUD, dialogue and inventory drawn with an identity transform at 3x and 1x', [t3, t3i, t1].every(m => m && m.isIdentity), [t3, t3i, t1].map(m => m && [m.a, m.e, m.f]));
  }
  {
    startCT(); put(jx(60), jz(228)); const before = [p.x, p.z];
    HUD_RESERVE.bottom = 120; draw();
    const r = roomRect();
    ok('reserved bottom HUD band: room re-centred inside the smaller viewport', V.vh === H - 120 && near((r.y0 + r.y1) / 2, V.vy + V.vh / 2, 1) && String(px(480, H - 10)) === String(hex(room.camCfg.fill)), { vh: V.vh, r });
    Object.assign(HUD_RESERVE, saveReserve);
    const cw = cv.width, ch = cv.height; cv.width = 1280; cv.height = 720; draw(); const r2 = roomRect(), vw2 = V.vw;
    cv.width = cw; cv.height = ch; draw();
    ok('render-size change recomputes the viewport, never the world', vw2 === 1280 && near((r2.x0 + r2.x1) / 2, 640, 1) && p.x === before[0] && p.z === before[1], { vw2, r2 });
  }
  {
    startCT(); const pts = [[0, 0], [123.4, 321.5], [211, 380]], bad = [];
    for (const z of [1, 2, 2.5, 3, 4]) { room.camCfg.zoom = z; draw(); for (const [x, y] of pts) { const s = w2s(x, y), w = s2w(s.x, s.y); if (!near(w.x, x, 1e-9) || !near(w.y, y, 1e-9)) bad.push({ z, x, y, w }); } }
    ok('pointer/debug picking: screen->world inverts world->screen at every zoom', !bad.length, bad);
    let err = null; try { camDbg = true; draw(); } catch (e) { err = String(e); } camDbg = false;
    ok('debug overlay draws', !err, err);
  }

  // 7. party/control switch and jumping onto furniture keep working at zoom
  {
    startCT(); S.party = ['alex', 'evan']; S.chars.evan = S.chars.evan || newChar('evan'); const r = switchChar(); draw();
    ok('control switch in a camera room', HERO === 'evan' && V.zoom === 3, { HERO, r });
    startCT(); const bed = room.blocks.find(b => b.k === 'bed'); put(bed.x + bed.w / 2, bed.z + bed.d / 2); p.y = 40; p.on = false;
    for (let i = 0; i < 40; i++) { step(DT); draw(); }
    ok('jumping onto the bed lands on its top (24 px)', p.on && p.y === bed.h && heroKey() > bed.z + bed.d, { y: p.y, on: p.on });
  }
  return { checks };
})()
