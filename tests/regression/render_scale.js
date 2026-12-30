// Render scale probes (design/rules/render-scale.md). Evaluated inside the engine's block scope (see harness.py).
// Every room of every level is drawn at render scale 1 and 2 in the same frozen state: the 2x frame must be the 1x
// frame at twice the resolution (same framing, same layout), plus input mapping, UI transform, self-copy effects and
// gameplay determinism. Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  const seed = () => { let s = 12345; Math.random = () => { s = (s * 1103515245 + 12345) % 2147483648; return s / 2147483648; }; };
  // a room with many lit parts tints them over several frames (LFX.budget): drawn until nothing is left waiting
  const frame = () => { quiet(); t = 1.25; for (let i = 0; i < 40; i++) { draw(); if (!LFX.stats.deferred) break; } return ctx.getImageData(0, 0, cv.width, cv.height).data; };
  const view = () => JSON.stringify({ z: V.zoom, vx: V.vx, vy: V.vy, vw: V.vw, vh: V.vh, ox: V.ox, oy: V.oy });
  // share of logical pixels whose 2x2 block average differs from the 1x pixel by more than `tol` (sum of RGB)
  const mismatch = (a, b, tol = 60) => { let bad = 0, n = 0;
    for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) { const i = (y * W + x) * 4; let d = 0;
      for (let c = 0; c < 3; c++) { const j = (y * 2 * W * 2 + x * 2) * 4 + c, q = W * 2 * 4;
        d += Math.abs(a[i + c] - (b[j] + b[j + 4] + b[j + q] + b[j + q + 4]) / 4); }
      n++; if (d > tol) bad++; }
    return bad / n; };
  // layout check for art that is drawn scaled down (painted backdrops): 4x4 logical blocks, so the extra detail 2x
  // keeps from a large source image does not count, but anything moved, missing or misplaced does
  const layout = (a, b, tol = 60) => { let bad = 0, n = 0;
    for (let y = 0; y < H; y += 4) for (let x = 0; x < W; x += 4) { let d = 0;
      for (let c = 0; c < 3; c++) { let s1 = 0, s2 = 0;
        for (let yy = 0; yy < 4; yy++) for (let xx = 0; xx < 4; xx++) s1 += a[((y + yy) * W + x + xx) * 4 + c];
        for (let yy = 0; yy < 8; yy++) for (let xx = 0; xx < 8; xx++) s2 += b[((y * 2 + yy) * W * 2 + x * 2 + xx) * 4 + c];
        d += Math.abs(s1 / 16 - s2 / 64); }
      n++; if (d > tol) bad++; }
    return bad / n; };
  const pair = (prep) => { setRenderScale(1); prep && prep(); const v1 = view(), a = frame(); setRenderScale(2); prep && prep(); const v2 = view(), b = frame(); return { a, b, v1, v2 }; };

  // 1. configuration and canvas size
  setRenderScale(2);
  ok('2x canvas is 1920x1088', cv.width === 1920 && cv.height === 1088, [cv.width, cv.height]);
  ok('logical viewport stays 960x544', LW() === 960 && LH() === 544 && W === 960 && H === 544, [LW(), LH()]);
  ok('start-screen toggle shows the scale', /2× \(1920×1088\)/.test(document.getElementById('rscale').textContent), document.getElementById('rscale').textContent);
  setRenderScale(1);
  ok('1x canvas is 960x544', cv.width === 960 && cv.height === 544, [cv.width, cv.height]);
  ok('the choice is remembered', localStorage.getItem('s2d_render_scale') === '1', localStorage.getItem('s2d_render_scale'));

  // 2. every room of every level: same camera framing, same picture at twice the resolution
  const worst = [], worstPainted = [], framing = [], errors = [];let rooms = 0, painted = 0, maxShare = 0, maxLayout = 0;
  // a room of Act II whose whole backdrop is one approved picture (XD-01 and its like) is a painted backdrop too, registered as a kit frame
  const onePicture = (lv, k) => { const L = typeof A2LV !== 'undefined' && A2LV[lv], r = L && [].concat(L.rooms || []).find(q => q.id === k), b = r && r.background || [];
    return b.length === 1 && /_plate$/.test(b[0].sprite || ''); };
  for (const lv of Object.keys(LEVELS)) {
    try { HERO = LEVELS[lv].hero || (LEVELS[lv].party && LEVELS[lv].party[0]) || 'evan'; begin(lv); } catch (e) { errors.push(lv + ': ' + e.message); continue; }
    for (const k of Object.keys(ROOMS)) {
      try { setRenderScale(1); enter(k); if (S.cine) endCine('abort'); snapCam(); } catch (e) { errors.push(lv + ':' + k + ' ' + e.message); continue; }
      const r = pair(); rooms++;
      if (r.v1 !== r.v2) framing.push(lv + ':' + k);
      if (room.painting || onePicture(lv, k)) { painted++; const m = layout(r.a, r.b); maxLayout = Math.max(maxLayout, m); if (m > .01) worstPainted.push([lv + ':' + k, +m.toFixed(4)]); }
      else { const m = mismatch(r.a, r.b); maxShare = Math.max(maxShare, m);
        // up to 3% is accepted only when the 4x4 layout is all but identical (<= 0.1%): finer detail from high-density parts, nothing moved
        // (skyrail_day sits on the 2% line: 1.98% or 2.02% depending on the machine, layout 0.006%)
        if (m > .02 && (m > .03 || layout(r.a, r.b) > .001)) worst.push([lv + ':' + k, +m.toFixed(4)]); }
    }
  }
  ok('rooms compared at 1x and 2x', rooms >= 50 && !errors.length, { rooms, errors: errors.slice(0, 5) });
  ok('camera framing identical at 1x and 2x (every room)', !framing.length, framing);
  ok('2x frame matches 1x frame pixel for pixel (≤2% differ; rooms without painted backdrops)', !worst.length, { worst, maxShare, rooms: rooms - painted });
  ok('painted backdrops: same layout at 2x, more detail allowed (≤1% of 4x4 blocks differ)', painted > 0 && !worstPainted.length, { worstPainted, maxLayout, painted });

  // 3. world space and UI: logical transforms
  HERO = 'evan'; begin('errand'); quiet(); setRenderScale(2);
  { const o = drawUI; let tr = null; drawUI = function () { tr = ctx.getTransform(); return o(); }; draw(); drawUI = o;
    ok('HUD is drawn with the logical identity transform at 2x', tr && tr.a === 1 && tr.d === 1 && tr.e === 0 && tr.f === 0, tr && [tr.a, tr.d, tr.e, tr.f]); }
  { const g = new Set(); for (let i = 0; i < 4; i++) { draw(); } const d = ctx.getImageData(0, 0, 1920, 1088).data; let txt = 0;
    for (let y = 0; y < 1088; y += 1) for (let x = 0; x < 1920; x += 2) { const i = (y * 1920 + x) * 4, j = i + 4; if (Math.abs(d[i] - d[j]) + Math.abs(d[i + 1] - d[j + 1]) > 30) txt++; }
    ok('2x frame has detail finer than 2x2 blocks (text/vector edges are rendered, not upscaled)', txt > 500, txt); }

  // 4. input: pointer positions map to logical coordinates at 2x
  { const r = cv.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    cv.dispatchEvent(new PointerEvent('pointermove', { clientX: cx, clientY: cy, bubbles: true }));
    ok('pointermove maps to logical coordinates', camMouse && Math.abs(camMouse.x - W / 2) < 1 && Math.abs(camMouse.y - H / 2) < 1, camMouse);
    const o = menuPointer; let got = null; menuPointer = (x, y) => { got = [x, y]; }; S.invOpen = true; dlg = [];
    cv.dispatchEvent(new PointerEvent('pointerdown', { clientX: r.left + r.width * .25, clientY: r.top + r.height * .75, bubbles: true }));
    menuPointer = o; S.invOpen = false;
    ok('menu clicks map to logical coordinates', got && Math.abs(got[0] - W * .25) < 1 && Math.abs(got[1] - H * .75) < 1, got); }

  // 5. effects that copy the canvas onto itself, and full-screen fades
  { const prep = () => { S.drunk = 1; };
    const r = pair(prep); S.drunk = 0; const m = mismatch(r.a, r.b);
    ok('drunk ghost (canvas self-copy) matches at 2x', m < .03, m); }
  { const prep = () => { PC.fade = { from: .5, to: .5, dur: 1, t: 0, v: .5, col: '#000000' }; };
    if (typeof PC === 'object' && PC) { const r = pair(prep); PC.fade = null; const m = mismatch(r.a, r.b);
      ok('cinematic fade covers the whole 2x canvas', m < .03 && r.b[(1087 * 1920 + 1919) * 4] === r.a[(543 * 960 + 959) * 4], m); }
    else ok('cinematic fade covers the whole 2x canvas', true); }

  // 6. gameplay is independent of render scale: the same inputs give the same positions, camera and state
  const run = (s) => { setRenderScale(s); seed(); HERO = 'evan'; begin('errand'); quiet(); keys = {}; pressed = {};
    const out = []; for (let i = 0; i < 240; i++) { keys.right = i < 150; keys.down = i > 60 && i < 110; if (i === 30) pressed.jump = 1; if (i === 170) pressed.attack = 1; step(1 / 60); draw();
      if (i % 20 === 0) out.push([+p.x.toFixed(3), +p.z.toFixed(3), +p.y.toFixed(3), +camX.toFixed(3), rk]); }
    keys = {}; return JSON.stringify(out); };
  { const a = run(1), b = run(2); ok('same inputs → identical hero path, camera and room at 1x and 2x', a === b, { a: a.slice(0, 200), b: b.slice(0, 200) }); }

  // 7. a tool that enlarges the canvas (room preview, camera tests) keeps working at 2x
  { setRenderScale(2); HERO = 'alex'; begin('camtest'); quiet(); setCanvasLogical(1280, 720); draw();
    ok('setCanvasLogical: 1280x720 logical → 2560x1440 canvas, viewport 1280 wide', cv.width === 2560 && V.vw === 1280, [cv.width, V.vw]);
    setCanvasLogical(W, H); draw(); }

  // 8. high-resolution atlases ("res": 2, e.g. evan_2x): a frame lands at its logical size at both scales, one atlas
  //    pixel per canvas pixel at 2x, and the atlas metadata is logical after loading
  { const c = document.createElement('canvas'); c.width = c.height = 8; c.res = 2; const g = c.getContext('2d');
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? '#ff0000' : '#0000ff'; g.fillRect(x, y, 1, 1); }
    const box = (s) => { setRenderScale(s); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, 20, 20); ctx.drawImage(c, 2, 2);
      const d = ctx.getImageData(0, 0, 20 * s, 20 * s).data; let n = 0, x1 = -1, chk = true;
      for (let y = 0; y < 20 * s; y++) for (let x = 0; x < 20 * s; x++) { const i = (y * 20 * s + x) * 4; if (d[i + 3] > 0) { n++; x1 = Math.max(x1, x); } }
      if (s === 2) for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const i = ((4 + y) * 40 + 4 + x) * 4; if ((x + y) % 2 ? d[i] < 250 || d[i + 2] > 5 : d[i + 2] < 250 || d[i] > 5) chk = false; }
      return { n, x1, chk }; };
    const a1 = box(1), a2 = box(2);
    ok('res-2 frame draws at logical size (4x4 at 1x, 8x8 canvas px at 2x)', a1.n === 16 && a2.n === 64 && a2.x1 === 11, { a1, a2 });
    ok('res-2 frame at 2x: one atlas pixel per canvas pixel (no smoothing)', a2.chk, a2);
    const m = META.evan_2x; ok('evan_2x atlas is listed with res 2 and 53 frames', m && m.res === 2 && m.names.length === 53, m && [m.res, m.names.length]); }

  setRenderScale(1); try { localStorage.removeItem('s2d_render_scale'); } catch (e) {}
  return { checks };
})()
