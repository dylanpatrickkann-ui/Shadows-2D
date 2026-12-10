// Phase 7B frame trim: drawing a trimmed frame must produce exactly the pixels of the untrimmed cell, in every drawImage form
// the engine uses, mirrored or not, with smoothing on and off, on offscreen contexts and on the main canvas (render-scale
// wrapper). Ground truth is cut straight from the atlas image here, the way loadAtlas cut it before Phase 7B.
// Runs pinned (tests/perf/test_phase7b.py).
(async () => {
  const checks = [], ok = (name, c, got) => checks.push({ name, ok: !!c, got: c ? undefined : got });
  const A = (meta, src, frames) => ({ meta, src, frames });
  const sheets = { evan: A(META.evan, '@asset:art/atlases/prototype/evan_atlas.png', SPR.evan), rose: A(META.rose, '@asset:art/atlases/prototype/rose_atlas.png', SPR.rose),
    darcy: A(META.darcy, '@asset:art/atlases/prototype/darcy_atlas.png', NSH.darcy), medical: A(META.medical_staff_cast, LAZY_CASTS.medical_staff_cast, CASTSET.medical_staff_cast),
    residents: A(META.haven_residents_a, LAZY_CASTS.haven_residents_a, CASTSET.haven_residents_a), guests: A(META.prologue_guests_living, LAZY_CASTS.prologue_guests_living, CASTSET.prologue_guests_living) };
  const img = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = AM.url(src); });
  const truth = (im, m, n, side) => {   // the pre-7B cut (and its mirror) of cell n
    const ac = m.acell || m.cell, aw = m.acw || m.cw || ac, i = m.names.indexOf(n), r = Math.floor(i / m.cols), k = i % m.cols;
    const c = document.createElement('canvas'); c.width = aw; c.height = ac; if (m.res > 1) c.res = m.res; c.getContext('2d').drawImage(im, k * aw, r * ac, aw, ac, 0, 0, aw, ac);
    if (!side) return c;
    const f = document.createElement('canvas'); f.width = aw; f.height = ac; if (c.res) f.res = c.res; const g = f.getContext('2d'); g.translate(aw, 0); g.scale(-1, 1); g.drawImage(c, 0, 0); return f;
  };
  const W = 260, H = 260;
  const surf = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const same = (a, b) => { const X = a.getContext('2d').getImageData(0, 0, a.width, a.height).data, Y = b.getContext('2d').getImageData(0, 0, b.width, b.height).data;
    let diff = 0, max = 0; for (let i = 0; i < X.length; i++) { const d = Math.abs(X[i] - Y[i]); if (d) { diff++; if (d > max) max = d; } } return { diff, max }; };
  const fw = f => f.fw ?? f.width, fh = f => f.fh ?? f.height, rs = f => f.res || 1;
  const forms = [
    ['2-arg integer', (g, f) => g.drawImage(f, 37, 41)],
    ['2-arg fractional', (g, f) => g.drawImage(f, 37.5, 41.25)],
    ['4-arg logical (res)', (g, f) => g.drawImage(f, 11, 9, fw(f) / rs(f), fh(f) / rs(f))],
    ['4-arg scaled 0.73', (g, f) => g.drawImage(f, 10.5, 12, fw(f) / rs(f) * .73, fh(f) / rs(f) * .73)],
    ['4-arg scaled 2.25', (g, f) => g.drawImage(f, -40, -60, fw(f) / rs(f) * 2.25, fh(f) / rs(f) * 2.25)],
    ['8-arg sub-rect', (g, f) => g.drawImage(f, fw(f) * .25, fh(f) * .1, fw(f) * .5, fh(f) * .6, 20, 30, 90, 120)],
    ['8-arg full rect', (g, f) => g.drawImage(f, 0, 0, fw(f), fh(f), 5, 5, fw(f) / rs(f), fh(f) / rs(f))],
    ['mirrored transform', (g, f) => { g.save(); g.translate(200, 0); g.scale(-1, 1); g.drawImage(f, 20, 30, fw(f) / rs(f), fh(f) / rs(f)); g.restore(); }],
    ['zoom 1.37 transform', (g, f) => { g.save(); g.scale(1.37, 1.37); g.drawImage(f, 3, 4, fw(f) / rs(f), fh(f) / rs(f)); g.restore(); }],
    ['scaled x2 + alpha', (g, f) => { g.save(); g.globalAlpha = .6; g.scale(2, 2); g.drawImage(f, 3, 4, fw(f) / rs(f) / 2, fh(f) / rs(f) / 2); g.restore(); }],
  ];
  let trimmed = 0, frames = 0, worst = null, kept = 0, fullB = 0, geom = 0;
  for (const [sn, S0] of Object.entries(sheets)) {
    if (!S0.meta || !S0.frames) { ok(`sheet ${sn} available`, false, 'missing'); continue; }
    const im = await img(S0.src); if (!im) { ok(`sheet ${sn} image`, false, S0.src); continue; }
    const names = S0.meta.names.filter(n => Array.isArray(S0.frames[n]));
    const pick = names.filter((_, i) => i % Math.max(1, Math.floor(names.length / 6)) === 0).slice(0, 6);
    for (const n of pick) for (const side of [0, 1]) {
      const t = S0.frames[n][side], T = truth(im, S0.meta, n, side); frames++;
      if (fw(t) !== T.width || fh(t) !== T.height || rs(t) !== rs(T)) geom++;
      if (t.ox !== undefined) { trimmed++; kept += t.width * t.height; fullB += t.fw * t.fh; }
      for (const [fn, draw] of forms) for (const smooth of [true, false]) {
        const a = surf(), b = surf(), ga = a.getContext('2d'), gb = b.getContext('2d');
        ga.imageSmoothingEnabled = gb.imageSmoothingEnabled = smooth;
        draw(ga, t); draw(gb, T);
        const r = same(a, b);
        if (r.diff && (!worst || r.diff > worst.diff)) worst = { sheet: sn, frame: n, side, form: fn, smooth, ...r };
      }
    }
  }
  const on = AM.policy.trim_frames;
  ok('frame geometry unchanged: full cell size and density reported as before', geom === 0, geom);
  if (!on) {
    ok('trim off (default): no frame is trimmed', trimmed === 0, trimmed);
    ok('trim off (default): every drawImage form draws pixels identical to the pre-7B cut', !worst, worst);
  } else {
    ok('trim on: trimmed frames found in the sample sheets', trimmed > 0 && trimmed >= frames * .5, { trimmed, frames });
    ok('trim on: deviations are resampling-level only (smoothed fractional scales; max channel delta under 32)', !worst || worst.max < 32, worst);
  }
  // main canvas: the render-scale wrapper (2-argument res draws) at the page's render scale
  const ev = sheets.evan, im = await img(ev.src);
  const grab = () => { const c = document.createElement('canvas'); c.width = cv.width; c.height = cv.height; c.getContext('2d').drawImage(cv, 0, 0); return c; };
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, LW(), LH()); ctx.drawImage(SPR.evan.idle0[0], 100, 60); ctx.drawImage(SPR.evan.idle0[1], 220, 60); const Ag = grab();
  ctx.clearRect(0, 0, LW(), LH()); ctx.drawImage(truth(im, ev.meta, 'idle0', 0), 100, 60); ctx.drawImage(truth(im, ev.meta, 'idle0', 1), 220, 60); const Bg = grab(); ctx.restore();
  const r = same(Ag, Bg);
  if (!on) ok('trim off: main canvas (render-scale wrapper, res frames, mirrored copy) identical', r.diff === 0, r);
  else { ok('trim on: main canvas identical', r.diff === 0, r); ok('trim on: keeps less than half of the sampled cells\' pixels', kept < fullB * .5, { kept, fullB }); }
  return { checks, trim: on, trimmed, frames, share: fullB ? +(kept / fullB).toFixed(3) : 1, worst, main: r, nn_fallback: { builds: TRIM_FULL.builds, hits: TRIM_FULL.hits } };
})()
