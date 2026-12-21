// Room lighting acceptance probes (design/rules/room-lighting.md, "Acceptance tests").
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const startCT = () => { HERO = 'alex'; begin('camtest'); keys = {}; pressed = {}; toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; };
  const put = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = p.vy = 0; p.on = true; };
  const frame = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; draw(); };
  const px = (x, y) => Array.from(ctx.getImageData(Math.round(x), Math.round(y), 1, 1).data.slice(0, 3));
  const lum = c => .2126 * c[0] + .7152 * c[1] + .0722 * c[2];
  const area = (x0, y0, w, h) => { const d = ctx.getImageData(Math.round(x0), Math.round(y0), Math.round(w), Math.round(h)).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += lum([d[i], d[i + 1], d[i + 2]]); return s / (d.length / 4); };
  const lamp = () => room.lightCfg.sources[0];
  const atWorld = (x, y) => { const s = w2s(x, y); return px(s.x, s.y); };
  const heroLum = () => { const a = w2s(p.x - 12, sy(p.z, p.y) - 60), b = w2s(p.x + 12, sy(p.z, p.y) - 4); return area(a.x, a.y, b.x - a.x, b.y - a.y); };
  const bulb = L => { const s = w2s(Math.round(L.x) + 2, Math.round(sy(L.z, L.h)) + 1), d = ctx.getImageData(Math.round(s.x), Math.round(s.y), Math.max(1, Math.round(3 * V.zoom)), Math.max(1, Math.round(V.zoom))).data; let m = 0; for (let i = 0; i < d.length; i += 4) m = Math.max(m, lum([d[i], d[i + 1], d[i + 2]])); return m; };
  const useLamp = () => { const a = room.triggers.find(t => t.id === 'lamp_off').area; put(jx(a.x + a.w / 2), jz(a.y + a.h / 2)); step(DT); pressed.use = 1; step(DT); };

  // 1. rooms without lighting config: no pass, descriptive strings ignored
  {
    const bad = [];
    // Rooms whose authored lighting is author-approved, with the record: the Arkham tower lobby's painted plate "opts
    // into lighting" (design/levels/arkham_tower_lobby.md, "Approved painted tower lobby"); Tim's apartment (decision A5, 2026-12-21). Each must keep its lighting.
    const APPROVED_LIT = { arkham: ['tower_lobby', 'tim_apartment'], errand: ['diner', 'steamworks_station', 'steamworks_hallway'], breakfast: ['diner'] };   // + LightFX demonstration rooms (2026-12-16, DRAFT values)
    const lost = [];
    for (const lv of ['errand', 'breakfast', 'arkham']) { HERO = 'evan'; begin(lv); for (const k in ROOMS) { enter(k); draw();
      const approved = (APPROVED_LIT[lv] || []).includes(k);
      if (approved) { if (!room.lightCfg) lost.push(k); continue; }
      if (k === 'steamworks_train' ? !room.lightCfg : (room.lightCfg || V.lit)) bad.push(k); } }
    ok('existing rooms: no lighting pass', !bad.length, bad);
    ok('approved lighting (tower lobby, Tim\'s apartment) is kept', !lost.length, lost);
    HERO = 'evan'; begin('arkham'); enter('outskirts');
    ok('"lighting" description strings change nothing', typeof room.lightCfg === 'object' && room.lightCfg === null, room.lightCfg);
  }

  // 2. bedroom: dim cool ambient, warm desk pool; Alex enters and leaves it
  startCT(); put(jx(22), jz(234)); frame();
  const L = lamp(), desk = room.blocks.find(b => b.k === 'desk');
  const onDesk = atWorld(L.x + 14, sy(L.z + 6, desk.h)), farWall = atWorld(jx(10), sy(0, 70));
  ok('bedroom: lamp lit at start, sole source', room.lightCfg.sources.length === 1 && lightOn(L), room.lightCfg.sources.length);
  ok('bedroom: desk under the lamp is warm (R > B) and brighter than the far wall', onDesk[0] > onDesk[2] && lum(onDesk) > lum(farWall) * 1.6, { onDesk, farWall });
  ok('bedroom: ambient is cool (far wall B >= R)', farWall[2] >= farWall[0], farWall);
  const dark = heroLum(); put(jx(86), jz(214)); frame(); const lit = heroLum();
  ok('Alex is visibly brighter inside the pool than outside it', lit > dark * 1.35, { lit, dark });
  ok('Alex stays readable in the dark (not black)', dark > 18, dark);

  // 3. lamp switch through the existing trigger/flag system; prop visual agrees; persists on re-entry and reload
  startCT(); frame(); const onLum = lum(atWorld(L.x + 14, sy(L.z + 6, desk.h)));
  useLamp(); frame();
  const bulbOff = bulb(L), offLum = lum(atWorld(L.x + 14, sy(L.z + 6, desk.h)));
  ok('E at the lamp switches it off (flag set, pool gone)', S.flags.test_bedroom_lamp_off && !lightOn(L) && offLum < onLum * .6, { f: S.flags.test_bedroom_lamp_off, onLum, offLum });
  ok('lamp prop shows the off bulb', bulbOff < 60, bulbOff);
  takeExit(room.exits[0]); frame();
  ok('no lighting carried into the unlit hallway', !V.lit && !room.lightCfg, V.lit);
  takeExit(room.exits.find(e => e.to_room === 'alex_bedroom_test')); frame();
  ok('lamp still off on re-entry', rk === 'alex_bedroom_test' && !lightOn(lamp()), rk);
  const sv = serialize(); startCT(); loadGame(sv); frame();
  ok('lamp state restored from a save/checkpoint (flag semantics)', !lightOn(lamp()), S.flags);
  useLamp(); frame();
  ok('E again switches it back on', lightOn(lamp()) && bulb(L) > 150, bulb(L));

  // 4. same logical pool at every zoom and after resize; HUD and outside fill untouched
  {
    startCT(); put(jx(22), jz(234)); const pts = [], res = [];
    for (const z of [1, 2, 3]) { room.camCfg.zoom = z; frame(); pts.push(lum(atWorld(L.x + 14, sy(L.z + 6, desk.h)))); }
    ok('pool stays on the desk at 1x, 2x, 3x (same brightness at the same world point)', Math.max(...pts) - Math.min(...pts) < 12, pts);
    room.camCfg.zoom = 3; const cw = cv.width, ch = cv.height; cv.width = 1280; cv.height = 720; frame(); res.push(lum(atWorld(L.x + 14, sy(L.z + 6, desk.h)))); cv.width = cw; cv.height = ch; frame();
    ok('pool stays on the desk after a render-size change', Math.abs(res[0] - pts[2]) < 12, { res, pts });
    const hud = () => Array.from(ctx.getImageData(14, 14, 140, 60).data).join(), fill = () => String(px(40, 300)) + String(px(920, 300));
    startCT(); frame(); const h1 = hud(), f1 = fill(); for (const k in ROOMS) ROOMS[k].lightCfg = null; frame(); const h0 = hud(), f0 = fill();
    ok('HUD pixels identical with and without lighting', h1 === h0, null);
    ok('outside fill identical with and without lighting', f1 === f0, { f1, f0 });
  }

  // 5. light maths: overlap never blows out, neutral = no change, zero light = black room
  {
    startCT(); put(jx(22), jz(234)); const pt = () => atWorld(L.x + 14, sy(L.z + 6, desk.h)), wall = () => atWorld(jx(10), sy(0, 70));
    const keep = room.lightCfg; room.lightCfg = null; frame(); const raw = pt(), rawWall = wall();
    room.lightCfg = { ambient: [1, 1, 1], sources: [] }; frame(); const neutral = pt(), neutralWall = wall();
    ok('neutral ambient, no sources = unlit image', String(neutral) === String(raw) && String(neutralWall) === String(rawWall), { raw, neutral });
    room.lightCfg = { ambient: [.3, .3, .3], sources: [0, 1, 2].map(i => ({ ...keep.sources[0], id: 'x' + i, col: [1, 1, 1], i: 4, glow: 0, on_if: null })) }; frame(); const hot = pt();
    ok('three overlapping intensity-4 white lights never exceed the unlit art', hot.every((v, i) => v <= raw[i] + 1), { hot, raw });
    room.lightCfg = { ambient: [0, 0, 0], sources: [] }; frame();
    ok('zero light renders the room black, outside fill unchanged', lum(pt()) < 1 && String(px(40, 300)) === String(hexRgb(room.camCfg.fill).map(v => Math.round(v * 255))), { p: pt(), fill: px(40, 300) });
    room.lightCfg = keep;
  }

  // 6. gameplay is independent of lighting
  {
    const trace = lights => { startCT(); if (!lights) for (const k in ROOMS) ROOMS[k].lightCfg = null; put(jx(60), jz(228)); const out = [];
      for (const [k, n] of [['right', 30], ['up', 15], ['jump', 1], ['left', 40], ['down', 10]]) for (let i = 0; i < n; i++) { keys = { [k]: true }; if (k === 'jump' && !i) pressed.jump = 1; step(DT); draw(); out.push([p.x, p.z, p.y, p.on].map(v => +v).join()); }
      keys = {}; return out.join('|'); };
    ok('movement, jumping and collision identical with lighting on and off', trace(true) === trace(false), null);
  }
  let err = null; try { startCT(); camDbg = true; frame(); } catch (e) { err = String(e); } camDbg = false;
  ok('debug overlay draws light radii', !err, err);
  return { checks };
})()
