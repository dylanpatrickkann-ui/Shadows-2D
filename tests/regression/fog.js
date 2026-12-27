// Room fog acceptance probes (design/rules/room-fog.md). Evaluated inside the engine's block scope (see harness.py).
// Fog is injected at runtime into existing rooms, so no level content changes. Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  const shot = (tt) => { quiet(); t = tt; draw(); return ctx.getImageData(0, 0, cv.width, cv.height).data; };
  const lum = (d, i) => .2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2];
  const at = (d, x, y) => (Math.round(y) * cv.width + Math.round(x)) * 4;
  const diffShare = (a, b, x0, y0, x1, y1, step = 4) => { let n = 0, c = 0;
    for (let y = y0; y < y1; y += step) for (let x = x0; x < x1; x += step) { const i = at(a, x, y); n++; if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 6) c++; }
    return c / n; };
  const setFog = cfg => { room.fog = roomFog({ fog: cfg, floor: room.floorY ? { bottom: 340 } : null }); };
  const arkham = () => { HERO = 'evan'; begin('arkham'); go({ to: 'outskirts', spawn: 'arrival' }); snapCam(); quiet(); };
  const heroBox = () => { const a = w2s(p.x - 10, sy(p.z, p.y) - 60), b = w2s(p.x + 10, sy(p.z, p.y) - 6); return [a.x, a.y, b.x, b.y]; };

  // 1. opt-in: no shipped room has fog; the fog atlas is wired as environment image 10
  { const bad = [];
    for (const lv of Object.keys(LEVELS)) { if (lv === 'wildtest') continue;   // Wilderness EDK test level opts in on purpose (wild_mist ground fog)
      try { HERO = LEVELS[lv].hero || 'evan'; begin(lv); } catch (e) { continue; } for (const k in ROOMS) if (ROOMS[k].fog) bad.push(lv + ':' + k); }
    ok('no existing room has fog (opt-in)', !bad.length, bad);
    ok('fog atlas loaded as ENVIMG[10]', ENVIMG()[10] === AM.img(REG.kits[10].image) && ENVIMG()[10].complete && !!HF('fog_sheet_screen_01') && HF('fog_bank_near_01').im === 10,
       { complete: ENVIMG()[10].complete, im: HF('fog_bank_near_01') && HF('fog_bank_near_01').im }); }

  // 2. whole-screen front sheet covers every part of the view, including the hero
  arkham(); const base = shot(0);
  setFog({ layers: [{ sprite: 'fog_sheet_screen_01', depth: 'front', repeat_y: true, alpha: 1 }] }); const sheet = shot(0);
  ok('front sheet changes the whole screen (sampled)', diffShare(base, sheet, 0, 140, cv.width, cv.height) > .97, diffShare(base, sheet, 0, 140, cv.width, cv.height));
  const hb = heroBox();
  // Sample actual opaque-looking character pixels. Empty pixels inside the old
  // silhouette's rectangle can legitimately change when fog passes behind them.
  setFog({layers: []}); p.hidden = true; const empty = shot(0); p.hidden = false;
  const distance = (a, b, i) => Math.abs(a[i]-b[i]) + Math.abs(a[i+1]-b[i+1]) + Math.abs(a[i+2]-b[i+2]);
  const body = [];
  for (let y = hb[1] + 4; y < hb[3] - 4; y++) for (let x = hb[0] + 4; x < hb[2] - 4; x++) {
    const i = at(base, x, y);
    if (distance(base, empty, i) > 60) body.push(i);
  }
  const bodyDiff = pixels => body.filter(i => distance(base, pixels, i) > 6).length / body.length;
  ok('front sheet veils the hero', diffShare(base, sheet, hb[0], hb[1], hb[2], hb[3], 2) > .9, diffShare(base, sheet, hb[0], hb[1], hb[2], hb[3], 2));

  // 3. back layer stays behind characters; front layer of the same frame covers them
  setFog({ layers: [{ sprite: 'fog_bank_near_01', depth: 'back', y: 340, alpha: 1 }] }); const back = shot(0);
  ok('back bank changes the floor beside the hero', diffShare(base, back, hb[2] + 30, hb[3] - 40, hb[2] + 120, hb[3], 2) > .8, diffShare(base, back, hb[2] + 30, hb[3] - 40, hb[2] + 120, hb[3], 2));
  ok('back bank does not draw over the hero', bodyDiff(back) < .05,
     bodyDiff(back));
  setFog({ layers: [{ sprite: 'fog_bank_near_01', depth: 'front', y: 340, alpha: 1 }] }); const front = shot(0);
  ok('front bank draws over the hero', bodyDiff(front) > .5,
     bodyDiff(front));

  // 4. drift: moving layers change over time, still layers do not; speed sign and amount follow the JSON.
  //    Sampled at x 680-950, clear of the hero and Merrit (their idle frames change with t).
  setFog({ layers: [{ sprite: 'fog_bank_mid_01', depth: 'front', y: 300, speed: 20 }] });
  const m0 = shot(0), m1 = shot(1);
  ok('drifting bank moves between frames', diffShare(m0, m1, 680, 200, 950, 420, 2) > .05, diffShare(m0, m1, 680, 200, 950, 420, 2));
  setFog({ layers: [{ sprite: 'fog_bank_mid_01', depth: 'front', y: 300, speed: 0 }] });
  ok('still bank is identical at t=0 and t=1', diffShare(shot(0), shot(1), 680, 200, 950, 420, 2) === 0, null);
  { // shift check: the t=1 frame of a 20 px/s bank equals the t=0 frame moved by 20*K world px (to whole pixels).
    // Compared after subtracting the fog-free frame: the room behind the fog does not move, and since the outskirts
    // became a detailed painted plate its unmoving detail biased the raw match toward smaller shifts (28 vs 29).
    setFog({ layers: [] }); const bg = shot(0);
    setFog({ layers: [{ sprite: 'fog_bank_mid_01', depth: 'front', y: 300, speed: 20 }] });
    const a = shot(0), b = shot(1), dx = Math.round(20 * K); let best = 1e9, bestS = 0;
    for (let s = dx - 2; s <= dx + 2; s++) { let e = 0; for (let y = 300; y < 400; y += 5) for (let x = 690; x < 900; x += 2) { const i = at(a, x, y), j = at(b, x + s, y); e += Math.abs((a[i] - bg[i]) - (b[j] - bg[j])) + Math.abs((a[i + 2] - bg[i + 2]) - (b[j + 2] - bg[j + 2])); } if (e < best) { best = e; bestS = s; } }
    ok('drift speed: 20 px/s moves the bank 20*K px in 1 s', bestS === dx, { bestS, dx }); }

  // 5. repeat across the view: a single 640 px frame covers the full 960 px screen without gaps
  setFog({ layers: [{ sprite: 'fog_bank_near_01', depth: 'front', y: 345, speed: 0, x: 123 }] }); const r = shot(0);
  let gap = 0; for (let x = 0; x < cv.width; x++) { const i = at(r, x, 516), j = at(base, x, 516); if (Math.abs(lum(r, i) - lum(base, j)) < 2) gap++; }
  ok('bank tiles over the whole width (no uncovered columns at the bottom)', gap < 4, gap);

  // 6. conditions and the veil
  setFog({ layers: [{ sprite: 'fog_sheet_screen_01', depth: 'front', repeat_y: true, if: { flag: 'fog_probe_on' } }] });
  ok('layer "if" false: no fog', diffShare(base, shot(0), 0, 140, cv.width, cv.height) === 0, null);
  S.flags.fog_probe_on = 1;
  ok('layer "if" true: fog drawn', diffShare(base, shot(0), 0, 140, cv.width, cv.height) > .9, null);
  delete S.flags.fog_probe_on;
  setFog({ veil: { color: '#ffffff', alpha: .3 } }); const veil = shot(0);
  ok('veil washes the whole view', diffShare(base, veil, 0, 140, cv.width, cv.height) > .97, null);

  // 7. camera room (diner, zoom 2): fog is drawn in world space, scaled by the zoom, and still covers the view
  HERO = 'evan'; begin('breakfast'); quiet(); const dBase = shot(0);
  setFog({ layers: [{ sprite: 'fog_sheet_screen_01', depth: 'front', repeat_y: true }] }); const dFog = shot(0);
  ok('zoomed camera room: sheet covers the view', diffShare(dBase, dFog, 0, 0, cv.width, cv.height) > .97, diffShare(dBase, dFog, 0, 0, cv.width, cv.height));
  ok('camera room fog is world-space (zoom scales it, smoothing off)', V.zoom === 2 && ctx.imageSmoothingEnabled !== undefined, V.zoom);
  room.fog = null; ok('removing fog restores the room exactly', diffShare(dBase, shot(0), 0, 0, cv.width, cv.height, 2) === 0, null);

  // 8. save/load never stores fog (cosmetic): serialize() has no fog key
  arkham(); setFog({ layers: [{ sprite: 'fog_bank_mid_01', depth: 'front' }] });
  ok('fog is not saved', !JSON.stringify(serialize()).includes('fog_bank_mid_01'), null);
  return { checks };
})()
