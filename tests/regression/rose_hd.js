// Rose HD art (tools/build_rose_hd.py, art/requests/rose_hd.json, design/levels/rose_hd_handoff/INTEGRATION.md).
// Evaluated inside the engine's block scope (see harness.py). Returns {checks, info}. Presentation only: no gameplay value
// is read or changed here except to drive Rose through her rooms.
(() => {
  const checks = [], info = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : JSON.parse(JSON.stringify(got === undefined ? null : got)) });
  const DT = 1 / 60;
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; };
  const clear = () => { try { localStorage.removeItem(SAVE_KEY); } catch (e) {} };
  // The legacy contract (handoff manifest "prototype_animations", 2026-12-03): every key and timing must survive.
  const PILOT = { idle: 7, walk: 8, run: 8, jump: 4, land: 2, talk: 6, hurt: 2, crouch_idle: 6, crouch_walk: 8, stealth_stop: 4, listen: 4,
    alert: 4, low_cover: 4, stealth_interact: 2, lockpick_ready: 4, lockpick_loop: 8, lockpick_recover: 4, wind: 8, phone_answer: 4, phone_talk: 7,
    phone_listen: 5, phone_end: 4, gesture: 6, phone_throw: 5, exhale: 4, turn: 5, reaction: 4, read: 8, retrieve: 6, examine: 2 };
  const PILOT_FPS = { idle: 5, walk: 8, run: 12, jump: 6, land: 6, talk: 6, hurt: 6, interact: 1, crouch_idle: 4, crouch_walk: 8, stealth_stop: 5, listen: 3,
    alert: 6, low_cover: 3, stealth_interact: 4, lockpick_ready: 6, lockpick_loop: 8, lockpick_recover: 6, wind: 6, phone_answer: 5, phone_talk: 5,
    phone_listen: 3, phone_end: 5, gesture: 4, phone_throw: 8, exhale: 4, turn: 6, reaction: 4, read: 4, retrieve: 5, examine: 3 };
  const HOSP = { idle: 7, walk: 8, run: 8, jump: 7, crouch_idle: 3, crouch_walk: 6, lockpick_ready: 3, lockpick_loop: 4, lockpick_recover: 4, listen: 2,
    staff_pass: 6, retrieve: 3, read_manifest: 3, restore_manifest: 3, photograph: 7, take_vial: 4 };
  const HOSP_FPS = { staff_pass: 8, retrieve: 6, restore_manifest: 6, photograph: 10, take_vial: 8, lockpick_ready: 10, lockpick_loop: 6, lockpick_recover: 9 };
  const PORTS = ['neutral', 'smirk', 'amused', 'flirtatious', 'serious', 'angry', 'concerned', 'sad', 'tired', 'injured', 'surprised', 'resolute',
    'with_cap', 'field_gear', 'wet_rain', 'bloodied', 'profile_left', 'profile_right'];
  const EXPLICIT = ['injured', 'with_cap', 'field_gear', 'wet_rain', 'bloodied'];
  const keys = (n, b) => Array.from({ length: n }, (_, i) => b + i);
  const soleRow = c => { const g = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let y = c.height - 1; y >= 0; y--) for (let x = 0; x < c.width; x++) if (g[(y * c.width + x) * 4 + 3] > 128) return y; return -1; };
  try {
    // ------------------------------------------------------------------- loading: lazy, gated, Rose only
    for (const k of ['rose', 'rose_actions', 'rose_interlude', 'rose_hospital'])
      ok(`${k}: a gated lazy sheet for Rose (no boot decode for other heroes)`, LAZY_SHEETS[k] && LAZY_SHEETS[k].hero === 'rose' && LAZY_SHEETS[k].gate && /\.webp$/.test(LAZY_SHEETS[k].src), LAZY_SHEETS[k]);
    ok('hospital disguise sheet only for levels whose rooms wear it', LAZY_SHEETS.rose_hospital.outfit_room === 'rose_hospital');
    clear(); HERO = 'rose'; begin('interlude'); quiet();
    ok('interlude party loads the pilot sheets (gate set)', ['rose', 'rose_actions', 'rose_interlude'].every(k => AM.gate.has(AM.key(LAZY_SHEETS[k].src))) && !AM.blocking(), [...AM.gate]);
    // ------------------------------------------------------------------- pilot: every legacy key, density 4, logical cell
    const SS = SPR.rose;
    const missing = [];
    for (const [a, n] of Object.entries(PILOT)) for (const k of keys(n, a)) if (!SS[k]) missing.push(k);
    if (!SS.interact) missing.push('interact');
    ok('every legacy pilot key resolves (154 keys, 31 animations)', !missing.length, missing);
    ok('pilot frames at density 4 (448 px canvases = 112 logical)', Object.values(SS).every(f => f[0].res === 4 && f[0].width === 448 && f[0].height === 448), Object.keys(SS).filter(k => SS[k][0].res !== 4));
    ok('hero anchor unchanged (cell 112, feet 56,108 logical)', META.rose.cell === 112 && META.rose.ax === 56 && META.rose.ay === 108 && CELL === 112 && AX === 56 && AY === 108, [META.rose.cell, META.rose.ax, META.rose.ay]);
    ok('pilot animation timing unchanged (fps per animation)', Object.entries(PILOT_FPS).every(([a, f]) => META.rose.fps[a] === f), META.rose.fps);
    ok('command gestures kept available as their own animation', META.rose.anims.command && META.rose.anims.command.every(k => SS[k]));
    { const bad = []; for (const k of ['idle0', 'idle3', 'walk2', 'talk3', 'crouch_walk4', 'wind5', 'phone_talk2', 'read4', 'lockpick_loop3', 'land1', 'reaction2'])
        if (soleRow(SS[k][0]) !== 431) bad.push([k, soleRow(SS[k][0])]);
      ok('soles on the floor line (atlas row 431 = logical 108) for grounded frames', !bad.length, bad);
      const lifted = soleRow(SS.jump2[0]) < 431 && soleRow(SS.jump1[0]) <= 431;
      ok('tucked jump keeps the board\'s vertical displacement (feet above the floor line)', lifted, [soleRow(SS.jump1[0]), soleRow(SS.jump2[0])]); }
    { const at = k => SS[k] && SS[k][0];   // idle hold spread 1,1,2,2,3,3,4 (identical canvases are separate cells with identical pixels)
      const same = (a, b) => at(a).toDataURL() === at(b).toDataURL();
      ok('four approved idle poses over seven keys (1,1,2,2,3,3,4)', same('idle0', 'idle1') && same('idle2', 'idle3') && same('idle4', 'idle5') && !same('idle1', 'idle2') && !same('idle5', 'idle6')); }
    // ------------------------------------------------------------------- interlude sequence draws from the HD sheet
    { const drawn = new Set(), di = ctx.drawImage, saved = p.pose; ctx.drawImage = function (im, ...a) { drawn.add(im); return di.call(this, im, ...a); };
      const seq = ['wind', 'phone_answer', 'phone_talk', 'phone_listen', 'phone_end', 'phone_throw', 'exhale', 'reaction', 'turn', 'gesture'];
      try { for (const a of seq) for (let i = 0; i < PILOT[a]; i++) { p.pose = { n: a, t: (i + .1) / PILOT_FPS[a], once: true }; drawHero(); } }
      finally { ctx.drawImage = di; p.pose = saved; }
      const miss = []; for (const a of seq) for (const k of keys(PILOT[a], a)) if (!SS[k].some(c => drawn.has(c))) miss.push(k);
      ok('answer -> talk -> listen -> end -> throw -> exhale -> reaction -> turn play every HD frame in order at their fps', !miss.length, miss); }
    // ------------------------------------------------------------------- Level 6: hospital disguise persistence
    clear(); HERO = 'rose'; begin('infil'); quiet();
    ok('Level 6 also loads the hospital disguise sheet', AM.gate.has(AM.key(LAZY_SHEETS.rose_hospital.src)) && SPR.rose_hospital && SPR.rose_hospital.idle0);
    const H = SPR.rose_hospital, hm = [];
    for (const [a, n] of Object.entries(HOSP)) for (const k of META.rose_hospital.anims[a]) if (!H[k]) hm.push(k);
    ok('78 hospital-disguise frames present, 16 animations as before', META.rose_hospital.names.length === 78 && !hm.length && Object.entries(HOSP).every(([a, n]) => META.rose_hospital.anims[a].length === n), hm);
    ok('hospital timing unchanged', Object.entries(HOSP_FPS).every(([a, f]) => META.rose_hospital.fps[a] === f));
    ok('hospital frames at density 4', Object.values(H).every(f => f[0].res === 4 && f[0].width === 448));
    const rooms = Object.keys(ROOMS);
    const wrong = rooms.filter(k => { enter(k); quiet(); return heroSpriteKey() !== (ROOMS[k].heroOutfit === 'rose_hospital' ? 'rose_hospital' : 'rose'); });
    ok('disguise in every hospital room, pilot coat outside (station, plaza)', !wrong.length && rooms.some(k => ROOMS[k].heroOutfit === 'rose_hospital'), wrong);
    { const hk = rooms.find(k => ROOMS[k].heroOutfit === 'rose_hospital'); enter(hk); quiet();
      const pilot = new Set(Object.values(SPR.rose).map(f => f[0])), seen = [], di = ctx.drawImage;
      ctx.drawImage = function (im, ...a) { if (pilot.has(im)) seen.push(im); return di.call(this, im, ...a); };
      const st = { vx: p.vx, vy: p.vy, on: p.on, land: p.land, hurtT: p.hurtT };
      try {
        for (const s of [{}, { vx: 60 }, { on: false, vy: 300 }, { on: false, vy: 0 }, { on: false, vy: -300 }, { land: .1 }, { hurtT: .3 }]) {
          Object.assign(p, { vx: 0, vy: 0, on: true, land: 0, hurtT: 0 }, s); drawHero(); }
        dlg = [{ who: 'Rose', s: 'test line' }]; drawHero(); dlg = [];
      } finally { ctx.drawImage = di; Object.assign(p, st); }
      ok('inside the hospital no pilot frame is ever drawn (idle, walk, jump, land, hurt, talk fall back to the disguise)', !seen.length, seen.length); }
    // ------------------------------------------------------------------- shared hospital escape cast
    const EC = META.hospital_escape_cast, R = NSH.rose_escape;
    ok('escape: all eight Rose gestures come from the HD overlay (density 4)', keys(8, 'rose_escape__g').every(k => R[k] && R[k][0].res === 4), keys(8, 'rose_escape__g').filter(k => !R[k] || R[k][0].res !== 4));
    ok('escape: Rose lookups and anchor unchanged (logical cell 160, feet 80,150; anims and fps)', META.rose_escape.cell === 160 && META.rose_escape.ax === 80 && META.rose_escape.ay === 150 &&
      JSON.stringify(META.rose_escape.anims.tool) === '["rose_escape__g4","rose_escape__g5"]' && META.rose_escape.fps.tool === 2 && META.rose_escape.fps.talk === 1.5, META.rose_escape);
    ok('escape: the other actors keep their own cells and lookups', ['evan_hospital_scene', 'evan_alex_pair_scene'].every(c => NSH[c] === R && Object.values(META[c].anims).flat().every(k => R[k])) &&
      Object.values(EC.chars.alex_hospital.anims).flat().every(k => R[k]) && R.evan_hospital_scene__sleep[0].res === 4);
    // ------------------------------------------------------------------- portraits
    const P = PORT.chars.rose;
    ok('18 Rose portrait ids resolve', PORTS.every(e => P[e]) && Object.keys(P).length === 18, Object.keys(P));
    ok('assignment rules: injured / cap / field gear / wet / bloodied explicit only; the rest library', PORTS.every(e => !!P[e].explicit === EXPLICIT.includes(e)));
    ok('portrait atlas at 2 atlas px per logical px; dialogue box size unchanged (112x132 logical)', PORT.res === 2 && PORT.cell[0] / PORT.res === 112 && PORT.cell[1] / PORT.res === 132, PORT.cell);
    HERO = 'rose';
    ok('hatless default: a plain Rose line shows the neutral portrait', portraitFor({ who: 'Rose', s: 'x' }) === P.neutral);
    ok('an explicit expression shows that portrait; an unknown one falls back to neutral', portraitFor({ who: 'Rose', s: 'x', pe: 'with_cap' }) === P.with_cap && portraitFor({ who: 'Rose', s: 'x', pe: 'nope' }) === P.neutral);
    info.rose_frames = { pilot: Object.keys(SPR.rose).length, hospital: Object.keys(SPR.rose_hospital).length };
  } catch (e) { checks.push({ name: 'probe crashed: ' + e.message, ok: false, got: String(e.stack).slice(0, 400) }); }
  clear();
  return { checks, info };
})()
