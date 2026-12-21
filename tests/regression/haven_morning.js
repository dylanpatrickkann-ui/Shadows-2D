// Haven morning, the playable Evan section inside the opening (content/levels/haven_morning; tools/layout_haven_morning.py).
// Played with the real inputs: history reel -> wake and phone stills -> apartment -> street fight -> optional rooms -> Alex's alarm.
// Evaluated inside the engine's block scope (see harness.py).
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const st = (n = 1) => { for (let i = 0; i < n; i++) step(1 / 60); };
  const talk = () => { if (dlg.length && !(S.cine && S.cine.block) && !dlg[0].ch) pressed.use = 1; };
  const until = (f, max, each) => { let g = 0; while (!f() && g++ < max) { if (each) each(); st(); } return f(); };
  const walk = (x, z, max = 900) => { const r = rk; until(() => rk !== r || S.cine || dlg.length || (Math.abs(p.x - x) <= 5 && Math.abs(p.z - z) <= 4), max, () => { keys = {}; if (p.x < x - 4) keys.right = 1; if (p.x > x + 4) keys.left = 1; if (p.z < z - 3) keys.down = 1; if (p.z > z + 3) keys.up = 1; }); keys = {}; };
  const door = id => { const a = room.exits.find(e => e.id === id).area; walk(jx(a.x + a.w / 2), jz(a.y + a.h * .6)); st(2); pressed.use = 1; st(2); };
  const edge = dir => { const r = rk; until(() => rk !== r, 1500, () => { keys = {[dir]: 1}; }); keys = {}; return rk; };
  const noPowers = () => !sanityShown() && powersBlocked() && !artOpen('evan') && !CH().story.length && !S.flags.awakening_evan;

  // ---- history -> stills -> bedroom ----
  begin('opening'); const seen = []; let last = '';
  until(() => LEVEL !== 'opening', 60 * 400, () => { talk(); if (S.cine && S.cine.id !== last) seen.push(last = S.cine.id); });
  ok('all five history shots play, then the playable section starts', seen.join() === 'cine_op_elysium,cine_op_fall,cine_op_hall,cine_op_haven,cine_op_project' && LEVEL === 'morning', {seen, LEVEL});
  const threads = {}; until(() => rk === 'evan_bedroom' && !S.cine, 60 * 60, () => { if (S.phone) threads[S.phone.contact] = S.phone.messages.map(m => m.text).filter(Boolean); });
  ok('the phone still shows Chuck\'s reminder and the message to Alex, with no reply from Alex', /Breakfast tomorrow/.test((threads.Dad || []).join(' ')) && (threads.Alex || []).length === 1, threads);
  ok('the bedroom is playable as Evan, phone put away, goal shown, no Sanity and no powers', HERO === 'evan' && !S.phone && !S.run && /Alex/.test(S.goal) && noPowers(), {HERO, phone: S.phone, goal: S.goal});
  st(90); ok('the fade has cleared', !(PC.fade && PC.fade.v > .01), PC.fade);

  // ---- route, plates and collisions ----
  for (const R of Object.values(ROOMS)) { if (R.hideHero) continue; const q = R.painting, im = q.image;
    ok(`${R.id}: the plate keeps its proportions and spans the room exactly`, Math.abs(im.naturalWidth * q.height / im.naturalHeight - R.w) < 1.5, {w: R.w, plate: im.naturalWidth * q.height / im.naturalHeight});
    const bad = Object.entries(R.spawns).filter(([, s]) => s.z < R.zr[0] || s.z > R.zr[1] || s.x < 10 || s.x > R.w - 10 || R.blocks.some(b => ov(s.x, s.z, b)));
    ok(`${R.id}: every spawn stands on clear floor`, !bad.length, bad); }
  door('bedroom_to_living'); const r1 = rk; door('living_to_hallway'); const r2 = rk; door('hallway_elevator');
  ok('bedroom -> apartment -> hallway -> promenade through the painted doors', r1 === 'brewer_living' && r2 === 'brewer_hallway' && rk === 'haven_promenade', [r1, r2, rk]);
  st(3); ok('checkpoint on reaching the street', S.cp.room === 'haven_promenade', S.cp);
  edge('right'); ok('promenade -> residential row', rk === 'haven_row', rk); edge('right'); st(6);

  // ---- the fight ----
  const foes = () => room.enemies;
  ok('two street toughs and the civilian are in place before the talk', S.cine?.id === 'cine_hm_intervene' && foes().length === 2 && foes().every(e => e.k === 'haven_tough') && npcsHere().some(n => n.sheet === 'tutorial_civilian'), {c: S.cine?.id, n: foes().length});
  // art: the approved sprites, a different look per spawn, gestures during the talk (haven_street_tough_cast, 2026-12-21)
  const frame = e => (aiSpriteFrame(e, aiLook(e)) || '').split('__'), pose = {};
  ok('leader and accomplice draw as looks A and B of one enemy type, not the placeholder', foes().map(e => aiLook(e).kind + ':' + frame(e)[0]).join() === 'sprite:haven_tough_a,sprite:haven_tough_b' && !fx.length, foes().map(e => frame(e)));
  let held = 0, line = ''; until(() => !S.cine && !S.run, 60 * 60, () => { const n = S.cine && dlg.length && JSON.stringify(dlg[0]); if (n !== line) { line = n; held = 0; } if (++held > 20) talk(); if (n) for (const [k, re] of [['demand', /Bag\. Now/], ['walk_on', /Keep walking/], ['no', /think so/]]) if (re.test(n)) pose[k] = foes().map(e => frame(e)[1]).join(); }); st(2);
  ok('the leader holds out a hand, then points Evan away while the second sneers; both drop it before the fight', pose.demand && /^talk1,idle/.test(pose.demand) && pose.walk_on === 'talk0,talk1' && !/talk/.test(pose.no) && !/talk/.test(foes().map(e => frame(e)[1])), pose);
  ok('the attack hint names the current button', bcur && /^J to strike/.test(bcur.s), bcur && bcur.s);
  const [A, B] = foes(), h0 = p.hp; p.hp = STAT.maxHp;
  until(() => S.flags.hm_tut_combo, 60 * 6); ok('the leader does not swing before the first lesson is done', !S.flags.hm_tut_combo && p.hp === STAT.maxHp, {hp: p.hp, h0});
  until(() => S.flags.hm_tut_combo, 60 * 20); st(2); ok('a player who never attacks still gets the dodge lesson', S.flags.hm_tut_combo && /Shift/.test(bcur && bcur.s), bcur && bcur.s);
  ok('the civilian is out of the brawl and reacts', npcsHere().some(n => n.id === 'civ_hiding' && n.x < 260), npcsHere().map(n => n.id));
  keys = {left: 1}; st(60 * 4); keys = {}; ok('the street is closed while the fight runs', rk === 'haven_commercial', rk);
  // knockout: the fight re-arms, no talk, no lost progress
  p.inv = 0; p.hp = 1; hurtPlayer(A, 1); if (p.hp !== STAT.maxHp) { p.inv = 0; p.dash = null; hurtPlayer(A, 1); } st(8);
  ok('a knockout restarts the fight at full health without replaying the talk', S.enc && foes().length === 2 && foes()[0] !== A && foes().every(e => e.hp === e.max) && !S.cine && p.hp === STAT.maxHp && !S.flags.hm_tut_combo, {enc: !!S.enc, n: foes().length, hp: p.hp, f: S.flags});
  const [A2, B2] = foes(), hit = (e, n) => { for (let i = 0; i < n; i++) artDamage(e, {multiplier: 1, damage_type: 'physical'}); };
  st(30); hit(A2, 3); st(2); ok('three hits complete the combo lesson and he squares up for a lunge', S.flags.hm_tut_combo && (A2.st === 'square_up' || A2.atkId === 'lunge'), {st: A2.st, atk: A2.atkId});
  until(() => A2.atkId === 'lunge' && A2.ph === 'tell', 120); ok('the lunge has a readable wind-up', A2.ph === 'tell' && A2.t > .5, {ph: A2.ph, t: A2.t});
  { const L = {}, m0 = A2.x; until(() => !A2.ph, 60 * 5, () => { p.inv = 1; if (A2.ph) (L[A2.ph] = L[A2.ph] || new Set()).add(frame(A2)[1]); }); p.inv = 0; const j = k => [...(L[k] || [])].sort().join();
    ok('the shoulder charge art follows the attack phases', j('tell') === 'lunge0,lunge1' && j('active') === 'lunge2,lunge3' && j('recover') === 'lunge4', {tell: j('tell'), active: j('active'), recover: j('recover')});
    aiStartAttack(A2, 'jab'); const J = {}; until(() => !A2.ph, 60 * 5, () => { p.inv = 1; if (A2.ph) (J[A2.ph] = J[A2.ph] || new Set()).add(frame(A2)[1]); }); p.inv = 0; const q = k => [...(J[k] || [])].sort().join();
    ok('the jab art follows the attack phases, fist out only while it can hit', q('tell') === 'jab0,jab1' && q('active') === 'jab2' && q('recover') === 'jab3', {tell: q('tell'), active: q('active'), recover: q('recover')}); }
  const xp = JSON.stringify(CH().xp); A2.hp = 5; hit(A2, 1); st(1);
  ok('a beaten tough gives up: not dead, not a kill, cannot be hit again', A2.yielded && !A2.dead && !A2.killCredited && artDamage(A2, {multiplier: 9}) === 0 && JSON.stringify(CH().xp) === xp, {y: A2.yielded, d: A2.dead, k: A2.killCredited});
  ok('the second tough joins when the leader is beaten', S.flags.hm_tut_two, S.flags);
  { const seq = [], x0 = A2.x; let back = 0, t0 = 0, wrong = 0; until(() => A2.st === 'run_off', 60 * 4, () => { t0++; const f = frame(A2)[1]; if (seq[seq.length - 1] !== f) seq.push(f); if (A2.st === 'back_away') { back = Math.abs(A2.x - x0); if (Math.sign(p.x - A2.x) !== A2.face) wrong++; } }); st(3);
    ok('he is winded, raises his hands, backs away facing Evan, then turns and runs, in the same 1.1 s as before', seq[0] === 'give_up0' && seq.includes('give_up1') && seq.includes('give_up2') && back > 15 && !wrong && Math.abs(t0 / 60 - 1.1) < .1 && /^run/.test(frame(A2)[1]) && A2.face === 1, {seq, back, t: t0 / 60, wrong, f: frame(A2), face: A2.face}); }
  until(() => A2.gone, 60 * 8); ok('he runs off the edge of the street', A2.gone && A2.x > room.w && S.enc, {x: A2.x, w: room.w});
  B2.hp = 5; hit(B2, 1); until(() => S.flags.hm_fight_done, 60 * 10); ok('the fight clears when both have run', S.flags.hm_fight_done && !S.enc && B2.gone);
  const poses = new Set(); until(() => !S.cine && !S.cineQ, 60 * 60, () => { talk(); const c = room.npcs.find(n => n.id === 'civ_after'); if (c) poses.add(c.anim); });
  ok('aftermath: the civilian walks over, retrieves his things, thanks Evan and leaves', ['walk', 'retrieve', 'thankful'].every(a => poses.has(a)) && !npcsHere().some(n => n.sheet === 'tutorial_civilian') && S.flags.hm_aftermath_done, [...poses]);
  ok('still no Sanity, powers, XP or marks after the fight', noPowers() && S.marks === 0, {marks: S.marks});

  // ---- save / reload, optional rooms, hand-over ----
  const sv = JSON.parse(JSON.stringify(serialize())); begin('party'); const back = loadGame(sv); st(30);
  ok('a save made after the fight reloads there, with no fight, talk or lock', back && LEVEL === 'morning' && rk === 'haven_commercial' && !S.enc && !S.cine && !S.run && HERO === 'evan', {LEVEL, rk});
  const corner = (txt) => { until(() => dlg.length, 1500, () => { keys = {right: 1}; if (S.atInspect && p.x > room.w - 40) pressed.use = 1; }); keys = {}; const i = dlg.length ? dlg[0].ch.findIndex(c => c[0].includes(txt)) : -1; if (i < 0) return false; pressed.pick = i; st(8); return true; };
  corner('park'); const a1 = rk; edge('left'); corner('service'); const a2 = rk; edge('left');
  ok('park and service street are optional and lead back (also straight after returning)', a1 === 'haven_park' && a2 === 'haven_service' && rk === 'haven_commercial', [a1, a2, rk]);
  const t0 = S.goal; st(60 * 90); ok('no timer: waiting changes nothing', LEVEL === 'morning' && S.goal === t0);
  corner("Alex's"); until(() => LEVEL !== 'morning', 600); until(() => S.cine, 30);
  ok('the hand-over opens from black with the letterbox already in', S.cine?.id === 'cine_op_alarm' && PC.fade?.v > .9 && S.cine.lb > .95, {id: S.cine?.id, f: PC.fade?.v, lb: S.cine?.lb});
  ok('heading to Alex resumes the reel at his alarm, as Alex, with nothing carried over', LEVEL === 'opening' && rk === 'op_alarm' && HERO === 'alex' && !Object.keys(S.flags).some(f => f.startsWith('hm_')), {LEVEL, rk, HERO});
  const day = []; last = ''; until(() => LEVEL !== 'opening', 60 * 400, () => { talk(); if (S.cine && S.cine.id !== last) day.push(last = S.cine.id); });
  ok('every present-day shot plays once, in order, then the prologue starts', day.join() === ['alarm', 'phone', 'waiting', 'emerges', 'walk', 'skatepark', 'sunset', 'evening'].map(x => 'cine_op_' + x).join() && LEVEL === 'party', {day, LEVEL});

  // ---- key names ----
  { const m = PAD.mode; PAD.mode = 'pad'; const a = keyText('{key:attack} {key:dash}'); PAD.mode = m; ok('hints name gamepad buttons while a pad is in use', a === `${G(2)} ${G(1)}`, a); }
  return {checks};
})()
