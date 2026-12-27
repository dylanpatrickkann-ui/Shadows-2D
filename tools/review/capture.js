// Visual review captures (tools/visual_review.py), evaluated inside the engine's block scope through the regression
// harness hook (tests/regression/harness.py HOOK), so they use the real engine: its camera, HUD, lighting and actors.
// window.__review(spec) -> {images: [data URL, ...], notes: [...]}. Throws when the content can't be staged: the caller
// reports it and keeps the previous preview. Nothing here is part of the game.
window.__review = spec => {
  const realFinish = window.__rvFinish || (window.__rvFinish = finish); void realFinish; finish = () => {};
  let seed = 12345; Math.random = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  if (typeof LFX !== 'undefined') LFX.budget = 1e9;   // tint every sprite in the frame that is captured
  const DT = 1 / 60, notes = [];
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { step(DT); camFrame(); } };   // camFrame: shots read the last framing
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bq = []; bcur = null; if (PC) PC.fade = null; };
  const shoot = () => { draw(); draw(); return cv.toDataURL('image/webp', spec.quality || 0.9); };
  const still = () => { if (S.cine) endCine('abort'); if (S.run) scriptCleanup(); S.cineQ = null; S.evQ = []; dlg = []; S.phone = null; keys = {}; pressed = {}; };
  if (!LEVELS[spec.key]) throw Error('no engine level ' + spec.key);
  if (spec.hero && CHARS[spec.hero]) HERO = spec.hero;
  begin(spec.key); running = true; still();
  if (!ROOMS[spec.room]) throw Error('no room ' + spec.room);
  for (const f of spec.flags || []) S.flags[f] = 1;

  const place = (x, z) => { Object.assign(p, {x, z, y: 0, vx: 0, vz: 0, vy: 0, on: true}); p.y = Math.max(0, topUnder(x, z)); };
  const arrive = () => { S.seen[spec.room] = 1; const R = ROOMS[spec.room], names = Object.keys(R.spawns); enter(spec.room); still();
    for (const tr of room.triggers || []) tr.fired = tr.inside = true;
    // the spawn whose camera frame shows the most people and props; ties keep the room's own order
    let best = null, top = -1;
    for (const n of names) { const s = R.spawns[n]; place(s.x, s.z); snapCam(); camFrame();
      const seen = (x, z) => { const q = w2s(x, sy(z, 0)); return q.x > 30 && q.x < W - 30 && q.y > 30 && q.y < H + 40; };
      const v = npcsHere().filter(a => seen(a.x, a.z)).length * 3 + Math.min(10, (R.props || []).filter(P => !P.hid && seen(P.cx, P.zf)).length) * .2 + (n === 'arrival' || n === 'start' ? .5 : 0);
      if (v > top) { top = v; best = s; } }
    if (best) place(best.x, best.z); snapCam(); camFrame(); };

  if (spec.kind === 'room') {
    arrive(); Object.assign(room, {triggers: [], exits: []}); tick(12); quiet(); snapCam();   // no triggers or exits: this is a still of one room (ROOMS is a copy)
    if (rk !== spec.room) throw Error('left the room: now in ' + rk);
    return {images: [shoot()], notes};
  }

  if (spec.kind === 'encounter') {
    arrive(); const en = (room.encounters || []).find(e => e.id === spec.id); if (!en) throw Error('no encounter ' + spec.id);
    Object.assign(room, {triggers: [], exits: []}); S.debug = {invuln: true};
    startEncounter(spec.id, null); if (!en.active) throw Error('encounter did not start');
    if (!en.waves.some(w => (w.spawns || []).length)) {   // nobody to fight by design (a run, a search): the picture is the room with its objective on screen
      if (!en.resolution) throw Error('encounter without enemies or an objective: it would clear itself at once');
      tick(75); if (!en.active) throw Error('the objective ended by itself'); quiet(); return {images: [shoot()], notes: [...notes, 'no enemies by design: ' + en.resolution.type]}; }
    let g = 0; while (!(room.enemies || []).length && g++ < 600) tick();
    if (!(room.enemies || []).length) throw Error('no enemies spawned in 10 s');
    const e0 = room.enemies[0], [z0, z1] = zr(); place(Math.max(30, e0.x - 130), Math.max(z0, Math.min(z1, e0.z))); snapCam();
    g = 0; tick(75); while (g++ < 360 && !room.enemies.some(e => e.ph === 'tell' || e.state === 'windup')) tick();   // a readable moment: somebody winding up
    tick(8); if (dlg.length) dlg = []; quiet();
    return {images: [shoot()], notes};
  }

  if (spec.kind === 'cinematic') {
    const J = CINE[spec.id]; if (!J) throw Error('no cinematic ' + spec.id);
    const stage = () => { begin(spec.key); still(); for (const f of spec.flags || []) S.flags[f] = 1; seed = 12345; arrive(); quiet();
      for (const a of Object.values(J.actors || {})) { const n = a.npc && (room.npcs || []).find(q => q.id === a.npc);   // the story state its actors need
        const need = c => { if (!c) return; if (c.flag) S.flags[c.flag] = 1; if (c.not_flag) delete S.flags[c.not_flag]; (c.all || []).forEach(need); }; if (n) need(n.cond); }
      if (J.attach) { let hit = null; for (const d of Object.values(DLGS)) for (const k in d.nodes) if (!hit && (d.nodes[k].effects || []).some(e => e.cinematic === spec.id)) hit = [d.id, k];
        if (!hit) throw Error('attached cinematic: no dialogue node starts it'); enterNode('dlg_' + hit[0], hit[1]); }
      else startCine(spec.id);
      if (!S.cine || S.cine.id !== spec.id) throw Error('cinematic did not start'); };
    const play = at => { const out = [], clear = []; let held = 0, n = 0; stage();
      while (S.cine && S.cine.id === spec.id && n < 60 * 240) {
        if (at ? at.includes(n) : false) out.push(shoot());
        if (!(PC.fade && PC.fade.v > .15) && !(fade > .1) && !CX) clear.push(n);
        if (dlg.length && !S.cine.block) { if (++held > 50) { held = 0; if (dlg[0].ch) pressed.pick = 0; else pressed.use = 1; } } else held = 0;
        tick(); n++; }
      return {out, clear, n}; };
    const a = play(null); if (!a.clear.length) throw Error('never shows a clear frame');
    const c = a.clear, m = c.length, fr = m < 90 ? [.6] : m < 300 ? [.35, .85] : [.2, .55, .9];
    const at = [...new Set(fr.map(f => c[Math.min(m - 1, Math.floor(m * f))]))], b = play(at);
    if (b.out.length !== at.length) throw Error('replay differed: ' + b.out.length + '/' + at.length + ' frames');
    return {images: b.out, notes, seconds: Math.round(a.n / 6) / 10};
  }
  throw Error('unknown kind ' + spec.kind);
};
'ready'
