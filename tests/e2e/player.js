// A scripted player for the whole Act I campaign (tests/e2e/campaign.py; tests/e2e/README.md).
// It is evaluated inside the engine's scope so that it can READ the state (where am I, what is open), but it plays only
// through what a player has: keyboard events on the window. It never sets flags, positions, HP, items or levels.
// The clock is pumped (1/30 s per frame, the same order as loop()) so that a full campaign takes minutes instead of an hour.
window.BOT = (() => {
  const DT = 1 / 30, CODE = {left: 'ArrowLeft', right: 'ArrowRight', up: 'ArrowUp', down: 'ArrowDown', use: 'KeyE', attack: 'KeyJ', dash: 'ShiftLeft', inv: 'Escape', utility: 'KeyU', board: 'KeyB', switch: 'KeyC', jump: 'Space'};
  const down = {}, key = (k, on) => { if (!!down[k] === !!on) return; down[k] = !!on; window.dispatchEvent(new KeyboardEvent(on ? 'keydown' : 'keyup', {code: CODE[k], bubbles: true, cancelable: true})); };
  const repeat = () => { for (const k in down) if (down[k]) window.dispatchEvent(new KeyboardEvent('keydown', {code: CODE[k], repeat: true, bubbles: true, cancelable: true})); };   // the keyboard's auto-repeat of a held key
  const freeKeys = () => { for (const k in down) key(k, false); }, dirs = (x, y) => { key('left', x < 0); key('right', x > 0); key('up', y < 0); key('down', y > 0); };
  const O = {skip: false, stopAt: null, budget: 1e9, drawEvery: 12, stopOnSave: false};
  const L = {frames: 0, log: [], levels: [], ko: 0, saves: 0, skipped: [], cines: [], diag: [], rooms: [], picks: {}, died: {}, mem: {}, stuck: null};
  const note = s => { L.log.push((L.frames * DT).toFixed(1) + ' ' + s); if (L.log.length > 4000) L.log.shift(); };
  const snap = () => ({level: levelIdOf(LEVEL), room: rk, hero: HERO, party: [...S.party], roster: S.roster, inv: S.inv.map(i => i.id + (i.qty > 1 ? 'x' + i.qty : '')), marks: S.marks, hp: Math.round(p.hp), maxHp: STAT.maxHp,
    sheet: (() => { try { return heroSpriteKey(); } catch (e) { return null; } })(), dis: [...S.dis].sort(), drunk: !!S.drunk, story: [...CH().story], flags: Object.keys(S.flags).sort(), sanity: CH().sanity, goal: S.goal || null, followers: npcsHere().filter(n => n.follow).map(n => n.id)});
  // observers (read only)
  const save0 = saveGame; saveGame = function () { const r = save0.apply(this, arguments); if (r) { L.saves++; const s = JSON.parse(localStorage.getItem(SAVE_KEY)), q = [s.level, s.hero, s.cp && s.cp.room, Object.keys(s.flags).sort().join()].join('/'); if (q !== O.lastSave) { L.savedNow = true; L.saveSig = q; } } return r; };
  const ko0 = knockedOut; knockedOut = function () { L.ko++; note('KO ' + rk); return ko0.apply(this, arguments); };
  const sc0 = startCine; startCine = function (id) { const r = sc0.apply(this, arguments); if (S.cine && S.cine.id === id) L.cines.push(id); return r; };
  let last = '', lastRoom = '';
  const watch = () => { const k = levelIdOf(LEVEL); if (k !== last) { last = k; const q = snap(); L.levels.push(q); note('LEVEL ' + k + ' as ' + HERO); if (window.__shot) L.want = 'level_' + k; }
    if (rk !== lastRoom) { lastRoom = rk; L.rooms.push(k + '/' + rk + ':' + HERO); note('room ' + rk + ' ' + HERO); L.roomShot = 45; }
    if (L.roomShot && !--L.roomShot) L.want = L.want || 'room_' + k + '__' + rk;
    if (L.frames % 30 === 0) L.mem[k] = Math.max(L.mem[k] || 0, Math.round(AM.decoded() / 1048576));   // decoded artwork, MB
    for (const d of CDIAG) if (d.code !== 'audio_no_backend') L.diag.push({...d, level: k, room: rk}); CDIAG.length = 0; };
  const real = ms => new Promise(r => setTimeout(r, ms)), shot = async n => { if (window.__shot) { draw(); drawAssetBadge(); await window.__shot(n, cv.toDataURL('image/jpeg', .82)); } };
  const tick = async () => { if (O.real) { if (L.frames % 2) repeat(); await new Promise(r => window.__raf(r)); L.frames++; watch(); if (L.want) { const n = L.want; L.want = null; await shot(n); } return; }   // --realtime: the page's own loop runs, untouched
    let w = 0; while (running && AM.blocking()) { if (w++ > 6000) throw Error('artwork never loaded in ' + rk); await real(5); }
    if (running) { if (L.frames % 2) repeat(); step(DT); if (L.frames % O.drawEvery === 0) draw(); } L.frames++; watch(); if (O.quitAt && L.frames * DT >= O.quitAt) throw Error('QUIT'); if (L.want) { const n = L.want; L.want = null; await shot(n); } if (L.frames % 240 === 0) await real(0); };
  const run = async s => { for (let i = 0; i < s / DT; i++) await tick(); };
  // press a key for a few frames, then let go
  const tap = async (k, n = 2) => { key(k, true); for (let i = 0; i < n; i++) await tick(); key(k, false); await tick(); };
  const busy = () => !running || S.cine || S.cineQ || S.run || dlg.length || CX || S.finishAfter || S.utilityModal || (S.tkFlights || []).length || (p.act && p.act.lock);
  // a choice: the least used one of this node, first in order (so a conversation with a loop always ends)
  const talk = async () => { const d = dlg[0]; if (!d) return; if (d.ch) { const id = d.tree + '/' + (d.node || '') + '/' + d.ch.map(c => c[0]).join('|'), n = L.picks[id] = L.picks[id] || d.ch.map(() => 0);
      const want = O.choose && O.choose(d) != null ? O.choose(d) : n.indexOf(Math.min(...n)); let g = 0; while (dlg[0] === d && d.sel !== want && g++ < 20) await tap('down', 1); n[want]++; note('choice "' + d.ch[want][0] + '"'); }
    if (dlg[0] === d) await tap('use', 1); for (let i = 0; i < 3 && dlg[0] === d; i++) await tick(); };
  // everything that is not under the player's control: read, wait or skip until control returns
  const settle = async (max = 400) => { let n = 0, held = 0; freeKeys(); while (busy()) { if (!running) return; if (n++ > max / DT) throw Error('control never returned: ' + JSON.stringify({rk, cine: S.cine && S.cine.id, run: S.run && S.run.cur, dlg: dlg.length, q: S.cineQ, cx: !!CX}));
      if (S.utilityModal) { await tap('utility'); continue; }
      if (S.cine && O.skip && S.cine.J.skippable !== false) { if (!held++) L.skipped.push(S.cine.id); key('inv', true); await tick(); if (dlg.length && S.cine && dlg[0].ch) { key('inv', false); await talk(); } continue; }
      key('inv', false); held = 0; if (dlg.length && !(S.cine && S.cine.block)) await talk(); else await tick(); } key('inv', false); };
  // A* over the room's own collision
  const G = 8, GZ = 6, path = (tx, tz, any) => { const [z0, z1] = zr(), nx = Math.floor((RW() - 2 * FW) / G) + 1, nz = Math.max(1, Math.floor((z1 - z0) / GZ) + 1), X = i => Math.min(RW() - FW, FW + i * G), Z = j => Math.min(z1, z0 + j * GZ);
    const free = (i, j) => !blocker(X(i), Z(j), p.y) && groundAt(X(i), Z(j), p.y) > -1e8, cl = (v, m) => Math.max(0, Math.min(m, Math.round(v))), si = cl((p.x - FW) / G, nx - 1), sj = cl((p.z - z0) / GZ, nz - 1);
    const D = new Map(), P = new Map(), K_ = (i, j) => i * 512 + j, open = [[0, si, sj]]; D.set(K_(si, sj), 0); let best = null, bd = 1e9;
    while (open.length) { let m = 0; for (let a = 1; a < open.length; a++) if (open[a][0] < open[m][0]) m = a; const [, i, j] = open.splice(m, 1)[0], g = D.get(K_(i, j)), h = Math.hypot(X(i) - tx, Z(j) - tz); if (h < bd) { bd = h; best = [i, j]; } if (h < G) break;
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { if (!a && !b) continue; const u = i + a, v = j + b; if (u < 0 || v < 0 || u >= nx || v >= nz || !free(u, v) || (a && b && (!free(i + a, j) || !free(i, j + b)))) continue;
        const c = g + Math.hypot(a * G, b * GZ), q = K_(u, v); if (c < (D.get(q) ?? 1e9) - 1e-6) { D.set(q, c); P.set(q, [i, j]); open.push([c + Math.hypot(X(u) - tx, Z(v) - tz), u, v]); } } }
    const out = []; let c = best; while (c) { out.unshift({x: X(c[0]), z: Z(c[1])}); c = P.get(K_(...c)); } if (bd < 30 && !blocker(tx, tz, p.y)) out.push({x: tx, z: tz}); return {way: out, left: bd}; };
  // walk to a point with the arrow keys; done() ends it early. Returns when there, when something else takes over, or after max s.
  const walk = async (x, z, {tol = 7, max = 40, done, hold} = {}) => { let n = 0, w = null, i = 0, still = 0, lx = p.x, lz = p.z; const r0 = rk, l0 = LEVEL;
    while (n++ < max / DT) { if (busy() || rk !== r0 || LEVEL !== l0 || (done && done())) break; if (Math.hypot(p.x - x, p.z - z) < tol) break; if (S.enc && !O.fighting) break;
      if (hold && hold()) { dirs(0, 0); await tick(); w = null; continue; }
      if (!w || n % 45 === 0) { w = path(x, z).way; i = 0; }
      while (i < w.length - 1 && Math.hypot(w[i].x - p.x, w[i].z - p.z) < 11) i++;
      const q = w[i] || {x, z}, dx = q.x - p.x, dz = q.z - p.z, tx = i >= w.length - 1 ? 3 : 5; dirs(Math.abs(dx) > tx ? Math.sign(dx) : 0, Math.abs(dz) > 3 ? Math.sign(dz) : 0); await tick();
      if (Math.hypot(p.x - lx, p.z - lz) < .5) { if (++still > 40) { still = 0; w = null; await tap('jump', 3); dirs(Math.random() < .5 ? -1 : 1, Math.random() < .5 ? -1 : 1); for (let k = 0; k < 8; k++) await tick(); } } else still = 0; lx = p.x; lz = p.z; }
    dirs(0, 0); return Math.hypot(p.x - x, p.z - z) < tol * 2; };
  const mid = a => { const [z0, z1] = zr(), y0 = Math.max(a.y, FY0 + z0 / K), y1 = Math.min(a.y + a.h, FY0 + z1 / K), X = Math.max(FW + 1, Math.min(RW() - FW - 1, jx(a.x + a.w / 2)));
    const c = []; for (let u = 1; u < 6; u++) for (let v = 0; v < 6; v++) { const x = Math.max(FW + 1, Math.min(RW() - FW - 1, jx(a.x + a.w * u / 6))), z = Math.max(z0, Math.min(z1, jz(y1 < y0 ? y0 : y0 + (y1 - y0) * v / 5))); if (!blocker(x, z, 0)) c.push({x, z, d: Math.abs(x - X) + Math.abs(v - 2.5) * 2}); }
    c.sort((q, w) => q.d - w.d); return c[0] || {x: X, z: (z0 + z1) / 2}; };
  const T = id => { const q = (room.triggers || []).find(t => t.id === id); if (!q) throw Error('no trigger ' + id + ' in ' + rk); return q; };
  const E_ = id => { const q = (room.exits || []).find(t => t.id === id); if (!q) throw Error('no exit ' + id + ' in ' + rk); return q; };
  const press = async ok => { const f0 = L.frames; for (let i = 0; i < 4 && !busy(); i++) { const r0 = rk; await tap('use'); for (let k = 0; k < 4 && !busy(); k++) await tick(); if (rk !== r0 || (ok && ok())) break; } return L.frames > f0; };
  const watched = () => { const W = room.observer; if (!W) return false; const g = room.npcs.find(n => n.id === W.npc); if (S.suspicion > .45) return false; return g.observerWatching !== false && observerSees({x: g.x, z: g.z, face: g.face}, {range: W.range + 14}); };
  const OPS = {
    enter: async id => { const t_ = T(id), q = mid(t_.area); await walk(q.x, q.z, {tol: 6, done: () => busy()}); await run(.1); },
    use: async id => { const q = mid(T(id).area); await walk(q.x, q.z, {tol: 6}); if (!busy()) await press(() => false); },
    exit: async id => { const e = E_(id), q = mid(e.area), r0 = rk; await walk(q.x, q.z, {tol: 6, hold: room.observer && watched, max: 90}); if (rk === r0 && !busy() && e.kind !== 'edge') { await press(() => S.lockAction); let n = 0; while (S.lockAction && n++ < 120) await tick(); } if (rk === r0 && !busy() && e.kind === 'edge') { dirs(e.area.x < 20 ? -1 : 1, 0); await run(.8); dirs(0, 0); } },
    npc: async id => { const n = npcsHere().find(q => q.id === id); if (!n) throw Error('no npc ' + id); const s = p.x < n.x ? -1 : 1, c = [[s * 30, 8], [-s * 30, 8], [s * 34, 0], [-s * 34, 0], [0, 18], [s * 40, 18]].map(([a, b]) => ({x: n.x + a, z: Math.max(zr()[0], Math.min(zr()[1], n.z + b))})).filter(q => !blocker(q.x, q.z, 0)); const q = c[0] || {x: n.x + s * 30, z: n.z}; await walk(q.x, q.z, {tol: 8}); if (!busy()) await press(); },
    thing: async f => { const o = things().find(f); if (!o) throw Error('no such thing in ' + rk); await walk(o.x, Math.max(zr()[0], Math.min(zr()[1], o.z)), {tol: 14}); if (!busy()) await press(); },
    focus: async () => { key('utility', true); await run(1.2); key('utility', false); await run(.3); },
    part: async id => { const P = room.props.find(q => q.id === id); await walk(P.cx + 9, Math.max(zr()[0], Math.min(zr()[1], P.zf)), {tol: 6}); await tap('utility'); await run(.3); },
    board: async () => { if (!p.board) await tap('board'); }, wait: async s => { await run(s); }};
  // keep hitting the nearest enemy; step out of the way of a tell now and then
  const fight = async () => { let n = 0, way = []; O.fighting = true; try {
    if (O.die && !L.died[S.enc.id]) { const id = S.enc.id, k = L.ko, before = snap(); let w = []; dirs(0, 0); while (S.enc && L.ko === k && n++ < 300 / DT) { if (busy()) { await settle(); continue; } const e = (room.enemies || []).filter(q => !q.dead).sort((a, b) => Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z))[0];   // walk up to them around the cover and never hit back
        if (e && n % 20 === 0) w = path(e.x, e.z).way; while (w.length > 1 && Math.hypot(w[0].x - p.x, w[0].z - p.z) < 11) w.shift(); const q = w[0]; if (q) dirs(Math.abs(q.x - p.x) > 5 ? Math.sign(q.x - p.x) : 0, Math.abs(q.z - p.z) > 3 ? Math.sign(q.z - p.z) : 0); await tick(); } dirs(0, 0); L.died[id] = {ko: L.ko > k, before, after: snap(), s: Math.round(n * DT), enc: !!S.enc}; return; } while (S.enc && running && n++ < 240 / DT) { if (busy()) { await settle(); continue; } const e = (room.enemies || []).filter(q => !q.dead && !q.yielded).sort((a, b) => Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z))[0]; if (!e) { dirs(0, 0); await tick(); continue; }
      const s = p.x < e.x ? -1 : 1, reach = e.k === 'guardian' ? 44 : 34, dx = e.x + s * reach - p.x, dz = Math.max(zr()[0], Math.min(zr()[1], e.z)) - p.z;
      if (Math.abs(p.x - e.x) < reach + 12 && Math.abs(dz) < 14) { if (Math.sign(e.x - p.x) !== p.face && Math.abs(e.x - p.x) > 4) { dirs(-s, 0); await tick(); } dirs(0, 0); key('attack', true); await tick(); key('attack', false); await tick(); await tick(); }
      else { // go to the enemy's side around the cover, not through it
        if (!way.length || n % 12 === 0) way = path(p.x + dx, p.z + dz).way; while (way.length > 1 && Math.hypot(way[0].x - p.x, way[0].z - p.z) < 11) way.shift(); const q = way[0] || {x: p.x + dx, z: p.z + dz};
        dirs(Math.abs(q.x - p.x) > 5 ? Math.sign(q.x - p.x) : 0, Math.abs(q.z - p.z) > 3 ? Math.sign(q.z - p.z) : 0); await tick(); } } dirs(0, 0); } finally { O.fighting = false; key('attack', false); } };
  const F = f => !!S.flags[f];
  /*ROUTES*/
  // one decision: what would the player do now? State-based, so it also resumes after a reload, a knock-out or a restart.
  const decide = () => { const R = ROUTES[levelIdOf(LEVEL)]; if (!R) return null; const r = R[rk]; if (!r) return null; for (const [c, ...op] of r) if (c === true || c()) return op; return null; };
  const sig = () => LEVEL + rk + Object.keys(S.flags).length + S.inv.length + HERO + JSON.stringify(S.cp) + Object.keys(S.seen).length;
  const play = async o => { Object.assign(O, o || {}); O.real = !!window.__realtime; L.savedNow = false; let s = '', same = 0; try { for (;;) { watch(); if (O.stopWhen && O.stopWhen()) return done('stop'); if (!running) return done('end');
      if (busy()) { await settle(); if (O.stopOnSave && L.savedNow && running && !busy()) return done('saved'); continue; }
      if (S.enc) { await fight(); await run(.4); continue; }
      if (O.stopOnSave && L.savedNow) return done('saved');
      const op = decide(); if (!op) { await run(.5); } else { await OPS[op[0]](...op.slice(1)); await run(.1); }
      const q = sig(); if (q === s) { if (++same > (O.patience || 14)) { L.stuck = {op, ...snap(), x: p.x / K, y: FY0 + p.z / K, atDoor: S.atDoor && S.atDoor.id, atInspect: S.atInspect && S.atInspect.id}; return done('stuck'); } } else { same = 0; s = q; } } } catch (e) { freeKeys(); if (/QUIT/.test(e)) return done('quit'); L.error = String(e && e.stack || e); L.stuck = snap(); return done('error'); } };
  const done = how => { freeKeys(); return {how, sim_s: Math.round(L.frames * DT), at: running ? snap() : {...snap(), card: document.getElementById('endh').textContent, next: !document.getElementById('end-next').hidden}, error: L.error, stuck: L.stuck}; };
  return {play, L, O, snap, run, tap, key, settle, walk, OPS, fight, busy, shot, freeKeys, tick};
})();
'ok'
