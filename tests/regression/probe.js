// Regression probes for the single-file prototype.
// Evaluated inside the engine's block scope through the test-only window.__ev hook that
// harness.py injects into a temporary copy of index.html (the shipped build is never changed).
// Every probe only uses engine names that existed before mechanics v4, so the same file runs
// against the baseline build and the new build. Returns plain JSON.
(() => {
  const out = {};
  const r2 = x => Math.round(x * 1000) / 1000;
  const DT = 1 / 60;
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (running) step(DT); } };
  const tickDraw = n => { for (let i = 0; i < n; i++) { if (running) { step(DT); if (i % 10 === 0) draw(); } } };
  const start = (lvl, hero) => { if (hero) HERO = hero; begin(lvl); keys = {}; pressed = {}; };
  const toRoom = (id, x, y) => { if (rk !== id) enter(id); p.x = jx(x); p.z = jz(y); p.y = 0; p.vx = p.vz = 0; camX = camTarget(); };
  const center = a => [a.x + a.w / 2, a.y + a.h / 2];
  const trig = (rid, id) => ROOMS[rid].triggers.find(t => t.id === id);
  const statSnap = () => Object.fromEntries(Object.entries(STAT).map(([k, v]) => [k, r2(v)]));
  const press1 = k => { pressed[k] = 1; tick(1); };
  const noRand = fn => { const R = Math.random; Math.random = () => 0.999; try { return fn(); } finally { Math.random = R; } };
  // pin a drone in the punch box in front of the hero and keep it in its punish window
  const pin = e => { e.x = p.x + p.face * 30; e.z = p.z; e.y = p.y + 38; e.state = 'stall'; e.t = 9; e.kb = 0; };

  // ---- A. Lv1 derived stats and damage table (Evan, Alex) ----
  out.stats = {};
  for (const h of ['evan', 'alex']) {
    start('errand', h); running = true;
    out.stats[h] = {
      STAT: statSnap(), hp: p.hp,
      hero_to_drone: [1, 1, 1.5].map(m => dmgCalc(STAT.atk, m, DRONE.armor, STAT.pierce)),
      drone_to_hero: dmgCalc(DRONE.atk, 1, STAT.armor, DRONE.pierce),
    };
  }

  // ---- B. Level 1 walkthrough as Evan ----
  const L1o = {};
  start('errand', 'evan');
  L1o.start = { room: rk, x: r2(p.x), z: r2(p.z), hp: p.hp, marks: S.marks, rooms: Object.keys(ROOMS).sort(), disabled: [...S.dis].sort() };
  // disabled board/powers: board press ignored
  press1('board'); L1o.board_after_press = p.board;
  // basic attack works in Level 1
  press1('attack'); L1o.attack_starts = !!p.atk; tick(40);
  // crossing: checkpoint, then fight trigger
  toRoom('market_crossing', ...center(trig('market_crossing', 'crossing_checkpoint').area)); tick(2);
  L1o.checkpoint = { room: S.cp.room };
  toRoom('market_crossing', ...center(trig('market_crossing', 'crossing_fight').area)); tick(2);
  const en = S.enc;
  L1o.encounter = { active: !!en, id: en && en.id, mobs: en && en.mobs.length,
    exit_locked: !!exitLocked(room.exits.find(e => e.id === 'crossing_to_market')),
    door_locked: !!exitLocked(room.exits.find(e => e.id === 'crossing_to_yard')) };
  // fight: count hits to kill with the real combo
  const drone = en.mobs[0]; const hits = []; let guard = 0;
  while (!drone.dead && guard++ < 400) {
    pin(drone); const before = drone.hp;
    if (!p.atk) pressed.attack = 1; else p.atk.queued = true;
    tick(1); if (drone.hp < before) hits.push(before - drone.hp);
  }
  L1o.kill = { hits: hits.length, dmg: hits };
  tick(120);
  L1o.after_clear = { enc: !!S.enc, flag: !!S.flags.l1_crossing_clear, marks: S.marks,
    exit_locked: !!exitLocked(room.exits.find(e => e.id === 'crossing_to_market')) };
  // drone contact damage and knockout in the yard
  toRoom('service_yard', ...center(trig('service_yard', 'yard_checkpoint').area)); tick(2);
  toRoom('service_yard', ...center(trig('service_yard', 'yard_fight').area)); tick(2);
  L1o.yard = { active: !!S.enc, mobs: S.enc && S.enc.mobs.length };
  const yd = S.enc.mobs[0]; const hp0 = p.hp; p.inv = 0;
  noRand(() => hurtPlayer(yd, 1));
  L1o.contact_damage = hp0 - p.hp;
  p.inv = 0; p.hp = 1; noRand(() => hurtPlayer(yd, 1));
  L1o.knockout = { hp: p.hp, room: rk, enc: !!S.enc, trig_rearmed: trig('service_yard', 'yard_fight').fired === false,
    enemies_left: (room.enemies || []).length };
  // hand-over to Level 2 from the booth
  const marksL1 = S.marks;
  hitstop = 0; toRoom('diner', ...center(trig('diner', 'l1_reach_booth').area));
  for (let i = 0; i < 120 && LEVEL === 'errand'; i++) tick(1);
  L1o.handover = { level: LEVEL, room: rk, marks: S.marks, marks_carried: S.marks === marksL1,
    flags: Object.keys(S.flags).sort(), hp: p.hp };
  out.level1 = L1o;

  // ---- C. Level 2 breakfast scene (from hand-over) ----
  const L2o = {};
  tick(3);
  L2o.dialogue_open = dlg.length > 0;
  let n = 0, choices = 0;
  while ((dlg.length || n < 2) && n++ < 2000) { if (dlg.length && dlg[0].ch) choices++; press1('use'); }
  L2o.dialogue = { steps: n, choices, done: !!S.flags.diner_breakfast_completed,
    flags: Object.keys(S.flags).filter(f => f.startsWith('diner_') || f.startsWith('afternoon_') || f.startsWith('l2_')).sort() };
  press1('attack'); L2o.attack_blocked = !p.atk;
  press1('dash'); L2o.dash_blocked = !p.dash;
  for(let i=0;i<180&&(S.cine||S.run);i++)tick(1);
  L2o.departure = { running, flag: !!S.flags.l2_departed, endh: document.getElementById('endh').textContent };
  out.level2 = L2o;

  // ---- D. Level 2 direct start ----
  start('breakfast', 'evan');
  out.level2_direct = { room: rk, hp: p.hp, marks: S.marks, disabled: [...S.dis].sort() };

  // ---- E. Prologue party ----
  start('party');
  out.party = { hero: HERO, drunk: S.drunk, calm: ["attack", "dash", "board", "powers"].every(action => S.dis.has(action)), rooms: Object.keys(ROOMS).length, room: rk, hp: p.hp };
  press1('attack'); out.party.attack_blocked = !p.atk;

  // ---- F. Soak: scripted input on every level, rendering every 10th frame ----
  out.soak = {};
  const seq = ['right', 'right', 'down', 'attack', 'jump', 'left', 'up', 'dash', 'use', 'right'];
  for (const [lvl, h] of [['errand', 'evan'], ['errand', 'alex'], ['breakfast', 'evan'], ['party', null]]) {
    start(lvl, h); let frames = 0;
    for (let i = 0; i < 1500 && running; i++) {
      const k = seq[Math.floor(i / 25) % seq.length]; keys = { [k]: true };
      if (i % 25 === 0) pressed[k] = 1; if (dlg.length && i % 5 === 0) pressed.use = 1;
      step(DT); if (i % 10 === 0) draw(); frames++;
    }
    out.soak[lvl + ':' + (h || 'alex')] = { frames, room: rk, hpPositive: p.hp > 0 };
  }
  running = false;
  return out;
})()
