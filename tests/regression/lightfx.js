// LightFX (2026-12-16; design/rules/room-lighting.md): layered lighting, per-entity tint, transitions, shadows, zones,
// negative lights, emissives, atmosphere, quality, caching and zero cost in unlit rooms. Evaluated by harness.py.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, run = (n, d = dt) => { for (let i = 0; i < n; i++) step(d); };
  const quiet = () => { dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort'); toast.t = 0; };
  const px = (x, y) => { const d = ctx.getImageData(Math.round(x * RS), Math.round(y * RS), 1, 1).data; return [d[0], d[1], d[2]]; };
  const lum = c => (c[0] + c[1] + c[2]) / 3, sat = c => Math.max(...c) - Math.min(...c);
  const area = (x0, y0, w, h) => { const d = ctx.getImageData(Math.round(x0 * RS), Math.round(y0 * RS), Math.round(w * RS), Math.round(h * RS)).data; let L = 0, n = 0, Sa = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { L += (d[i] + d[i + 1] + d[i + 2]) / 3; Sa += Math.max(d[i], d[i + 1], d[i + 2]) - Math.min(d[i], d[i + 1], d[i + 2]); n++; } return {L: L / n, S: Sa / n}; };
  const scr = (x, y) => w2s(x, y);
  const lab = () => { HERO = 'evan'; begin('littest'); quiet(); enter('magick_lab'); quiet(); };

  // 1. unlit rooms: nothing runs, the drawImage hook passes through
  HERO = 'evan'; begin('errand'); quiet(); enter('residential_street'); quiet(); run(2); draw();
  ok('unlit room: LightFX does no work (no map, tint, zones, particles)', !room.lightCfg && LFX.stats.ms === 0 && LFX.stats.tinted === 0 && LFX.tint === null, {...LFX.stats});

  // 2. layered room: a character is visibly lit by a nearby lantern and darker away from it
  lab(); const C = room.lightCfg;
  ok('layered model parsed (influence, presets, zones, emissive, atmosphere)', C.layered && C.inf.background === 0.25 && C.zones.length === 3 && C.emissive.length >= 3 && Object.keys(C.presets).length === 5, C.inf);
  const lantern = C.sources.find(L => L.id === 'lantern_a'), at = (x, y) => { p.x = x; p.z = y; p.y = 0; p.vx = p.vz = 0; };
  at(lantern.x, jz(290)); run(3); draw(); const near = lfxTintFor(p.x, sy(p.z, 30), 'characters');
  const hs = scr(p.x, sy(p.z, 30)), hNear = area(hs.x - 6, hs.y - 20, 12, 40);
  at(jx(262), jz(290)); run(3); draw(); const far = lfxTintFor(p.x, sy(p.z, 30), 'characters'); const hs2 = scr(p.x, sy(p.z, 30)), hFar = area(hs2.x - 6, hs2.y - 20, 12, 40);
  ok('a character under a lamp is lit, away from it is not (tint and pixels)', near && (!far || lum(near.mul) + (near.scr ? lum(near.scr) : 0) > lum(far.mul)) && hNear.L > hFar.L + 3, {near, far, hNear, hFar});
  ok('characters are drawn through tinted frame copies (cached)', LFX.stats.tinted > 0 && LFX.cache.size > 0 && LFX.cacheBytes <= 48 * 1048576, {tinted: LFX.stats.tinted, cache: LFX.cache.size});

  // 3. background influence: a painted plate with influence 0 is left exactly as painted
  lab(); run(2); room.lightCfg.inf.background = 0; room.lightCfg.atmo = {haze: null, dust: null, embers: [], shafts: [], bloom: 0, gradient: null}; LFX.mapKey = null; draw(); const b0 = px(480, 120);
  const keep = room.lightCfg; room.lightCfg = null; V.lit = false; draw(); const b1 = px(480, 120); room.lightCfg = keep;
  ok('influence.background 0: the backdrop is unchanged by lighting (atmosphere off)', Math.abs(b0[0] - b1[0]) + Math.abs(b0[1] - b1[1]) + Math.abs(b0[2] - b1[2]) <= 3, {b0, b1});

  // 4. transitions: eased, reach the target, return on reset; cinematic scope released with the cinematic
  lab(); run(2); const a0 = lfxAmbient().slice(); lfxApply({ambient: '#000000', t: 1, ease: 'linear'}, 'room'); run(30); const mid = lfxAmbient();
  run(40); const end = lfxAmbient(); lfxApply({reset: true, t: 0.5}); run(40); const back = lfxAmbient();
  ok('lighting transition: half way at half time, at the target after, back on reset', Math.abs(mid[0] - a0[0] / 2) < .06 && end[0] < .01 && Math.abs(back[0] - a0[0]) < .01, {a0, mid, end, back});
  lfxApply({ambient: '#203040', t: 0}, 'cinematic'); presReset(); run(40);
  ok('cinematic-scope lighting fades back when the cinematic is released', Math.abs(lfxAmbient()[0] - a0[0]) < .01 && !Object.keys(LFX.ov).length, LFX.ov);
  lfxApply({preset: 'emergency', t: 0}); enter('magick_lab'); quiet();
  ok('room change clears every override and tween', !Object.keys(LFX.ov).length && !LFX.tw.length, Object.keys(LFX.ov));

  // 5. presets: alarm lights on with a square pulse, lanterns off
  lab(); lfxApply({preset: 'emergency', t: 0}); run(2); const al = room.lightCfg.sources.find(L => L.id === 'alarm_a'), s1 = lfxSrc(al);
  ok('preset switches lights (alarm on, lantern off)', s1.w === 1 && lfxSrc(lantern).w === 0, {alarm: s1, lantern: lfxSrc(lantern)});
  const pulses = new Set(); for (let i = 0; i < 90; i++) { step(dt); pulses.add(lfxSrc(al).i.toFixed(2)); }
  ok('square pulse alternates between two levels', pulses.size === 2, [...pulses]);

  // 6. zones: graphite desaturates around Evan; the Mist washes the whole view
  lab(); at(jx(200), jz(290)); run(3); draw(); const g0 = area(scr(p.x, sy(p.z, 30)).x - 60, scr(p.x, sy(p.z, 30)).y - 40, 120, 60);
  lfxApply({preset: 'graphite', t: 0}); run(3); draw(); const g1 = area(scr(p.x, sy(p.z, 30)).x - 60, scr(p.x, sy(p.z, 30)).y - 40, 120, 60);
  ok('graphite zone desaturates around the character it follows', g1.S < g0.S * .5, {before: g0, after: g1});
  lfxApply({preset: 'mist', t: 0}); run(3); draw(); const m1 = area(40, 60, 200, 120); lfxApply({preset: 'ordinary', t: 0}); run(3); draw(); const m0 = area(40, 60, 200, 120);
  ok('the Mist (global zone) lowers saturation and contrast far from any character', m1.S < m0.S * .7, {mist: m1, ordinary: m0});

  // 7. negative light: suppression darkens the map around the character; emissive eyes glow in it
  lab(); room.lightCfg.inf.background = 1; at(jx(380), jz(290)); run(2); LFX.mapKey = null; draw(); const n0 = area(scr(p.x, sy(p.z, 28)).x + 40, scr(p.x, sy(p.z, 28)).y - 10, 20, 20);
  lfxApply({light: 'alex_dark', on: true, t: 0}); lfxApply({influence: {background: 1}, t: 0}); run(2); draw(); const n1 = area(scr(p.x, sy(p.z, 28)).x + 40, scr(p.x, sy(p.z, 28)).y - 10, 20, 20);
  ok('negative light darkens its surroundings', n1.L < n0.L - 8, {before: n0, after: n1});
  const ov = npcsHere().find(n => n.id === 'hall_overseer'); ov.x = jx(560); const eye = room.lightCfg.emissive.find(E => E.id === 'shade_eye_l'), ep = lfxXY(eye), es = scr(ep.x, ep.y);
  draw(); const e0 = px(es.x, es.y); lfxApply({emissive: 'shade_eye_l', on: true, t: 0}); run(1); draw(); const e1 = px(es.x, es.y);
  ok('emissive glow (red eyes) drawn after lighting at its entity', ov && e1[0] > e0[0] + 20 && e1[0] > e1[2], {e0, e1});

  // 8. contact shadows: under the feet, fading with height
  lab(); at(jx(200), jz(290)); run(2); draw(); const f = scr(p.x, sy(p.z, 0)), sh0 = area(f.x - 8, f.y - 2, 16, 4);
  const kp = room.lightCfg.shadows; room.lightCfg.shadows = null; draw(); const sh1 = area(f.x - 8, f.y - 2, 16, 4); room.lightCfg.shadows = kp;
  ok('soft contact shadow darkens the floor under the feet', sh0.L < sh1.L - 4, {with: sh0, without: sh1});
  let drew = 0; const raw = LFX.raw; let alphas = []; LFX.raw = (...a) => { alphas.push(ctx.globalAlpha); drew++; }; lfxShadow(p.x, p.z, 0, 14, 4, null, 0); lfxShadow(p.x, p.z, 0, 14, 4, null, 80); LFX.raw = raw;
  ok('a jumping character casts a fainter shadow', drew === 2 && alphas[1] < alphas[0] * .7, alphas);

  // 9. map cache: a still frame reuses the light map; an animated light rebuilds it
  HERO = 'evan'; begin('party'); quiet(); enter('2,-1'); quiet(); run(2); draw(); const m_a = LFX.stats.maps; draw(); draw(); const still = LFX.stats.maps - m_a;
  ok('static lighting: the light map is cached between frames', still === 0, still);
  lab(); run(2); draw(); const m_b = LFX.stats.maps; step(dt); draw(); step(dt); draw();
  ok('animated lights (flicker, pulse, attached) rebuild the map each frame', LFX.stats.maps - m_b >= 2, LFX.stats.maps - m_b);

  // 10. dialogue presets: the diner dims while Evan and Chuck talk, and comes back after
  HERO = 'evan'; begin('breakfast'); quiet(); enter('diner'); quiet(); run(2); const d0 = lfxAmbient()[0];
  LFX.dlgTree = 'dlg_diner_sunday_breakfast'; dlg = [{s: '...', sp: 'chuck'}]; run(120); const d1 = lfxAmbient()[0]; dlg = []; run(120); const d2 = lfxAmbient()[0];
  ok('during_dialogue: the intimate preset fades in with the conversation and out after it', d1 < d0 - .05 && Math.abs(d2 - d0) < .01, {d0, d1, d2});

  // 11. particles and quality
  lab(); run(30); draw(); const parts = LFX.stats.parts; lfxSetQuality('low'); run(5); draw(); const lowParts = LFX.stats.parts, lowScale = LSCALE;
  lfxSetQuality('off'); run(2); draw(); const offStats = {...LFX.stats}; lfxSetQuality('high');
  ok('quality: low halves particles and coarsens the map; off draws no particles, zones or tints', parts > 0 && lowParts <= Math.ceil(parts * .6) + 2 && lowScale === 8 && offStats.parts === 0 && offStats.tinted === 0 && LSCALE === 4, {parts, lowParts, lowScale, off: offStats});
  // 12. the cheap compose (flat ambient + light rectangles) matches upscaling the whole map
  const cmp = (lvl, rid) => { HERO = 'evan'; begin(lvl); quiet(); enter(rid); quiet(); run(2); t = 5; draw(); const A = ctx.getImageData(0, 0, cv.width, cv.height).data;
    LFX.forceFull = true; t = 5; draw(); LFX.forceFull = false; const B = ctx.getImageData(0, 0, cv.width, cv.height).data; let n = 0;
    for (let i = 0; i < A.length; i += 4) if (Math.abs(A[i] - B[i]) + Math.abs(A[i + 1] - B[i + 1]) + Math.abs(A[i + 2] - B[i + 2]) > 6) n++; return n / (A.length / 4); };
  const c1 = cmp('party', '2,-1'), c2 = cmp('errand', 'steamworks_station');
  ok('flat-ambient compose matches the full map upscale (<0.5% of pixels differ by more than 6)', c1 < .005 && c2 < .005, {party: c1, station: c2});
  // 12. debug overlay
  let derr = null; try { camDbg = true; draw(); } catch (e) { derr = String(e); } camDbg = false;
  ok('debug overlay draws lights, zones, emissives and stats', !derr && /layered/.test(lfxDebugText()), derr);
  return {checks};
})()
