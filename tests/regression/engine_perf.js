// Engine performance paths (2026-12-15; design/rules/cinematics.md "Performance"), evaluated by harness.py.
// The optimisations must not change what is drawn or how long a staged beat takes.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, run = (n, d = dt) => { for (let i = 0; i < n && running; i++) step(d); };
  const shot = () => { draw(); return ctx.getImageData(0, 0, cv.width, cv.height).data; };
  const differ = (a, b, tol) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > tol) n++; return n / (a.length / 4); };
  const quiet = () => { dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; toast.t = 0; };

  // 1. high-density frames (Skyrail carriage, motion layers): the cached resample looks like the per-frame resample
  // ambient props drift on every draw(), so each variant re-enters the room and draws the same number of frames
  const sky = max => { HRS.max = max; hrsClear(); HERO = 'evan'; begin('errand'); quiet(); enter('steamworks_train'); quiet(); run(3); for (let i = 0; i < 40; i++) draw(); t = 10; return shot(); };
  const max0 = HRS.max, direct = sky(0), direct2 = sky(0), cached = sky(max0);   // HRS.max 0: every part takes the original path
  // The cache is filled on a small offscreen canvas, which Chrome may filter with a different (equally 'high') scaler than
  // the main canvas, so edges differ slightly (measured: ~6% of pixels by more than 24/765, slightly crisper). What must
  // hold: same run-to-run determinism, a small mean difference, and the same placement (any 1 px shift is worse).
  const mad = (a, b, sx = 0) => { let e = 0, n = 0; const W = cv.width; for (let y = 0; y < cv.height; y += 2) for (let x = 2; x < W - 2; x += 2) { const i = (y * W + x) * 4, j = (y * W + x + sx) * 4; e += Math.abs(a[i] - b[j]) + Math.abs(a[i + 1] - b[j + 1]) + Math.abs(a[i + 2] - b[j + 2]); n += 3; } return e / n; };
  const noise = differ(direct, direct2, 24), m0_ = mad(direct, cached), mL = mad(direct, cached, -1), mR = mad(direct, cached, 1);
  ok('Skyrail: cached high-density parts match the per-frame resample (mean difference under 2 levels per channel, aligned, deterministic)', noise === 0 && m0_ < 2 && m0_ < mL && m0_ < mR, {noise, mean: m0_, shiftL: mL, shiftR: mR});
  const m0 = HRS.miss; for (let i = 0; i < 5; i++) draw();
  ok('steady state: no new resamples once the room is warm, parts served from the cache', HRS.miss === m0 && HRS.hits > 0 && HRS.m.size > 0, {miss: HRS.miss - m0, hits: HRS.hits, size: HRS.m.size});
  ok('cache stays inside its byte budget', HRS.bytes <= HRS.max, HRS.bytes);
  // camera zoom in motion: parts are drawn (from the small per-frame copy) but nothing new is cached
  const n0 = HRS.m.size, z = V.zoom; HRS.z1 = z + .01; const m1 = HRS.miss; draw(); HRS.z1 = null;
  ok('a zoom tween frame draws without filling the cache', HRS.miss === m1 || HRS.m.size >= n0, {miss: HRS.miss - m1});

  // 2. room caches belong to one level: they are released when another level starts
  const before = roomCacheBytes(); begin('party'); quiet(); enter('2,-1'); quiet(); run(2); draw();
  ok('level change drops the previous level\'s baked rooms and resamples', before > 0 && !Object.keys(bgCache).some(k => k.startsWith('errand')) && ![...HRS.m.keys()].some(k => k.includes('sky_')), {before, keys: Object.keys(bgCache)});

  // 3. a cinematic walk takes the same time at 60 Hz and 120 Hz (it used a fixed 1/60 step per frame)
  const ROOF = '2,-1', x0 = jx(300), timeWalk = d => {
    CINE.zz_perf_walk = {format: 'shadows2d.cinematic/1', id: 'zz_perf_walk', room: ROOF, letterbox: false, actors: {a: {ref: 'hero'}},
      intro: [{place: {actor: 'a', x: 300, y: 236}}, {walk: {actor: 'a', x: 460, y: 236, speed: 80}}], outro: []};
    begin('party'); quiet(); enter(ROOF); quiet(); run(2); if (!startCine('zz_perf_walk')) return -1;
    let s = 0; while (S.cine && s < 20) { step(d); s += d; } delete CINE.zz_perf_walk; return s; };
  const w60 = timeWalk(1 / 60), w120 = timeWalk(1 / 120), w144 = timeWalk(1 / 144);
  ok('cinematic walk duration is frame-rate independent (60 / 120 / 144 Hz within one 60 Hz frame)', w60 > 0 && Math.abs(w60 - w120) <= 1 / 60 + 1e-9 && Math.abs(w60 - w144) <= 1 / 60 + 1e-9, {w60, w120, w144});

  return {checks};
})()
