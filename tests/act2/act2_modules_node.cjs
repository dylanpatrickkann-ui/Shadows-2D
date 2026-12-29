// Pure Act II modules under node (no browser): encounterfx, followfx and the QuestFX additions (ported from Phase 7A), then
// statusfx, factionfx, routefx and the light geometry. Run: node tests/act2/act2_modules_node.cjs
const path = require('path');
const E = require('../../engine/shared/encounterfx.js');
const F = require('../../engine/shared/followfx.js');
const Q = require('../../engine/shared/questfx.js');
let n = 0, bad = 0;
const ok = (name, c, got) => { n++; if (!c) { bad++; console.log('FAIL ' + name + (got !== undefined ? '  got: ' + JSON.stringify(got) : '')); } };
const J = JSON.stringify;

// ---------------- encounters
{
  const flags = {}, paid = [];
  const H = { flags, level: 'zz', set: f => { flags[f] = 1; }, clear: f => { delete flags[f]; }, runEffects: l => paid.push(...l), active: () => false };
  const rooms = { r: { encounters: [{ id: 'a', persistence: 'once', rewards: [{ x: 5 }] }, { id: 'b', persistence: 'repeatable', rewards: [{ x: 1 }] },
    { id: 'c', persistence: 'resettable', reset_on: ['level_start'] }, { id: 'd', persistence: 'permanent' }, { id: 'e' }] } };
  const en = id => rooms.r.encounters.find(e => e.id === id);
  ok('modes', J(['a', 'b', 'c', 'd', 'e'].map(i => E.modeOf(en(i)))) === J(['once', 'repeatable', 'resettable', 'permanent', 'legacy']));
  ok('unstarted can start', E.canStart(en('a'), 'r', H));
  const r1 = E.clear(en('a'), 'r', H), r2 = E.clear(en('a'), 'r', H);
  ok('clear pays once', r1.first && r1.paid && !r2.first && !r2.paid && paid.length === 1);
  ok('once: cleared, cannot start', E.state(en('a'), 'r', H) === 'cleared' && !E.canStart(en('a'), 'r', H));
  E.clear(en('b'), 'r', H); E.clear(en('b'), 'r', H);
  ok('repeatable: can start again, rewards once', E.canStart(en('b'), 'r', H) && paid.length === 2);
  E.clear(en('c'), 'r', H);
  ok('resettable: down until reset', !E.canStart(en('c'), 'r', H) && E.state(en('c'), 'r', H) === 'resettable');
  ok('level start re-arms resettable', E.onLevelStart(rooms, H) === 1 && E.canStart(en('c'), 'r', H));
  E.clear(en('d'), 'r', H);
  ok('permanent: completed; reset refused', E.state(en('d'), 'r', H) === 'completed' && !E.reset(en('d'), 'r', H) && !E.effect({ reset: 'r/d' }, rooms, H));
  E.clear(en('e'), 'r', H);
  ok('legacy: recorded, may start again', E.state(en('e'), 'r', H) === 'repeatable' && E.canStart(en('e'), 'r', H));
  ok('conditions', E.cond({ room: 'r', id: 'a' }, rooms, H) && E.cond({ room: 'r', id: 'd', state: 'completed' }, rooms, H) && !E.cond({ room: 'r', id: 'c' }, rooms, H));
  H.debug = { [E.key('zz', 'r', 'a')]: 'unstarted' };
  ok('debug override (Studio) leaves flags alone', E.canStart(en('a'), 'r', H) && flags[E.key('zz', 'r', 'a') + ':cleared']);
  delete H.debug;
  ok('scripted clear effect pays nothing new for an already-cleared encounter', E.effect({ clear: 'r/a' }, rooms, H) && paid.length === 2);
  ok('list rows', E.list(rooms, H).length === 5 && E.list(rooms, H)[0].paid === true);
  const H2 = Object.assign({}, H, { active: (r, id) => id === 'a' });
  ok('active overrides cleared while running', E.state(en('a'), 'r', H2) === 'active');
}

// ---------------- followers
{
  const wall = { x0: 300, x1: 320 };
  const env = { dt: 1 / 60, blocked: (x, z) => x > wall.x0 && x < wall.x1 && z > 0 && z < 200, cond: c => !!c.ok };
  const f = F.make('rose', { id: 'rose' }, { room: 'a', x: 0, z: 100 }, { distance: 40 });
  const L = { x: 200, z: 100, face: 1, room: 'a' };
  for (let i = 0; i < 300; i++) F.step(f, L, env);
  ok('follows to the slot behind the leader', Math.abs(f.x - 160) < 8 && Math.abs(f.z - 100) < 8, f);
  L.x = 600; let rj = false; for (let i = 0; i < 240; i++) rj = F.step(f, L, env).rejoined || rj;
  ok('a wall across the floor: rejoins behind the leader (no pathfinding)', rj && f.x > wall.x1, f);
  L.x = 2000; const e = F.step(f, L, env);
  ok('fell far behind: relocates at once', e.rejoined && Math.abs(f.x - 1960) < 1);
  F.command(f, 'wait'); const x0 = f.x; L.x = 0; F.step(f, L, env);
  ok('wait holds', f.x === x0);
  F.command(f, 'goto', { room: 'a', x: 1800, z: 120, marker: 'm' }); let arr = null;
  for (let i = 0; i < 400 && !arr; i++) arr = F.step(f, L, env).arrived;
  ok('goto reaches the marker, then waits', arr === 'm' && f.state === 'wait');
  F.command(f, 'follow');
  const moved = F.transition([f], 'a', 'b', { x: 50, z: 100, face: 1, room: 'b' }, env);
  ok('transition refused without permission: separated, room kept', moved[0].separated && f.room === 'a' && f.state === 'separated');
  f.transitions = ['b']; F.command(f, 'follow');
  const mv = F.transition([f], 'a', 'b', { x: 50, z: 100, face: 1, room: 'b' }, env);
  ok('permitted transition: moves with the leader', mv[0].moved && f.room === 'b' && Math.abs(f.x - 10) < 1);
  F.command(f, 'place', { room: 'a', x: 5, z: 5 });
  ok('place (scripted separation) holds the follower there', f.room === 'a' && f.state === 'follow' || f.state === 'wait');
  f.state = 'separated';
  ok('reunion when the leader comes close', !F.reunite(f, { x: 500, z: 5, room: 'a' }) && F.reunite(f, { x: 30, z: 5, room: 'a' }) && f.state === 'follow');
  f.avail = { ok: false }; const hx = f.x; F.step(f, { x: 900, z: 5, face: 1, room: 'a' }, env);
  ok('conditional availability holds it', f.x === hx);
  ok('conditions', F.cond({ id: 'rose', state: 'follow' }, [f], { room: 'a' }) && F.cond({ id: 'rose', with_leader: true }, [f], { room: 'a' }) && !F.cond({ id: 'rose', with_leader: true }, [f], { room: 'b' }) && F.cond({ id: 'x', state: 'none' }, [f], {}));
  F.command(f, 'dismiss');
  ok('dismissed: no longer moves or transits', F.step(f, { x: 0, z: 0, room: 'a' }, env).walking === false && F.transition([f], 'a', 'b', { x: 0, z: 0, room: 'b' }, env).length === 0);
}

// ---------------- QuestFX additions
{
  const flags = {}, party = ['alex'];
  let fol = [{ id: 'rose', state: 'follow', room: 'r' }];
  const cond = c => { const [k, v] = Object.entries(c)[0]; if (k === 'flag') return !!flags[v]; if (k === 'follower') return F.cond(v, fol, { room: 'r' }); if (k === 'quest' || k === 'objective') return Q.cond(k, v, H); return true; };
  const ran = [];
  const H = { quests: {
      esc: { id: 'esc', stages: [{ id: 's', objectives: [{ id: 'door', type: 'escort', target: { npc: 'rose', room: 'r', marker: 'door' } }] },
        { id: 't', objectives: [{ id: 'guard', type: 'protect', target: { npc: 'rose', room: 'r' }, fail_if: { flag: 'lost' }, retry: true, on_fail: [{ set_flag: 'retried' }] }] }] },
      hard: { id: 'hard', can_fail: true, objectives: [{ id: 'a', type: 'condition', complete_if: { flag: 'never' }, fail_if: { flag: 'boom' } }] } },
    flags, party, level: 'l', cond, runEffects: l => { for (const e of l) { ran.push(e); if (e.set_flag) flags[e.set_flag] = 1; } }, hasItem: () => false, takeItem: () => {} };
  Q.start('esc', H); Q.start('hard', H);
  Q.hook('follower_arrive', { npc: 'rose', room: 'r' }, H);
  ok('escort with a marker ignores an arrival without it', !flags['quest:esc:obj:door']);
  Q.hook('follower_arrive', { npc: 'rose', room: 'r', marker: 'door' }, H);
  ok('escort completes on follower_arrive at the marker', !!flags['quest:esc:obj:door']);
  fol = [{ id: 'rose', state: 'dismissed', room: 'r' }];
  Q.hook('encounter_clear', { room: 'r' }, H);
  ok('protect guard: no completion without the follower', !flags['quest:esc:obj:guard']);
  flags.lost = 1; Q.tick(H); Q.tick(H);
  ok('objective failure with retry: on_fail runs once, quest stays active', ran.filter(e => e.set_flag === 'retried').length === 1 && Q.state('esc', H) === 'active');
  delete flags.lost; Q.tick(H);
  ok('retry latch clears when fail_if stops holding', !flags['quest:esc:retry:guard']);
  fol = [{ id: 'rose', state: 'follow', room: 'r' }];
  Q.hook('encounter_clear', { room: 'r' }, H);
  ok('protect completes with the follower present', Q.state('esc', H) === 'completed');
  flags.boom = 1; Q.tick(H);
  ok('objective failure without retry fails a can_fail quest', Q.state('hard', H) === 'failed');
  const j = Q.journal(H, {});
  ok('journal lists finished quests with their sections', J(j.map(q => q.id + ':' + q.section)) === J(['esc:completed', 'hard:failed']), j.map(q => q.id + ':' + q.section));
}

// ---------------- statuses
{
  const X = require('../../engine/shared/statusfx.js'), R = require('../../content/rules/status_effects.statuses.json');
  const run = (id, ctx, o, secs = 20, fps = 60) => { const m = {}, out = { dot: 0, n: 0, san: 0, mana: 0, exp: [] }; const a = X.apply(R, m, id, o, ctx); for (let i = 0; i < secs * fps; i++) X.tick(R, m, 1 / fps, ctx, { dot: (q, f) => { out.dot += f; out.n++; }, sanity: v => out.san += v, mana: f => out.mana += f, expired: q => out.exp.push(q) }); return { a, m, ...out }; };
  const near = (a, b) => Math.abs(a - b) < 1e-9;
  ok('approved periodic totals: bleeding 10%, poison 15%, burning 12%, electrified 6%', near(run('bleeding', {}).dot, .1) && near(run('poisoned', {}).dot, .15) && near(run('burning', {}).dot, .12) && near(run('electrified', {}).dot, .06));
  ok('the same at 30 and 144 FPS', [30, 144].every(f => near(run('burning', {}, {}, 10, f).dot, .12)));
  ok('mechanical targets neither bleed nor are poisoned; they do burn', !run('bleeding', { mechanical: true }).a.ok && !run('poisoned', { mechanical: true }).a.ok && run('burning', { mechanical: true }).a.ok);
  ok('boss periodic damage is capped', near(run('burning', { boss: true }).dot, 4 * R.boss_dot_cap_fraction_per_s));
  ok('silence never holds a warlock; mana burn needs mana; bound needs an eldritch user', !run('silenced', { warlock: true }).a.ok && run('silenced', {}).a.ok && !run('mana_burn', {}).a.ok && near(run('mana_burn', { mana: true }).mana, .15) && !run('bound', {}).a.ok && run('bound', { warlock: true }).a.ok);
  ok('Reality Fracture: Sanity for warlocks, health for the rest', near(run('reality_fracture', { warlock: true }).san, -10) && run('reality_fracture', { warlock: true }).n === 0 && near(run('reality_fracture', {}).dot, .1));
  const m = {}; X.apply(R, m, 'slowed', { duration: 2 }, {}); X.apply(R, m, 'slowed', { duration: 5 }, {});
  ok('no stacking: refresh keeps one, longest time', Object.keys(m).length === 1 && m.slowed.t === 5 && near(X.mods(R, m, {}).move, .7));
  X.apply(R, m, 'strengthened', { magnitude: .3, duration: 5 }, {}); const weak = X.apply(R, m, 'strengthened', { magnitude: .1, duration: 50 }, {});
  ok('stronger stays, weaker is ignored; sources must give a magnitude', weak.reason === 'weaker' && near(X.mods(R, m, {}).physical_out, 1.3) && X.apply(R, {}, 'focused', { duration: 3 }, {}).reason === 'needs_magnitude');
  const b = {}; X.apply(R, b, 'bound', {}, { warlock: true }); X.apply(R, b, 'hexed', {}, {}); X.cure(R, b, { tags: ['magical'] });
  ok('purification removes hexes, never the Chain', !b.hexed && !!b.bound);
  ok('stun immunity after a stun', X.apply(R, {}, 'stunned', {}, { imm: 2 }).reason === 'control_immunity' && X.apply(R, {}, 'stunned', {}, { imm: 0 }).ok);
  ok('full resistance refuses, half halves', X.apply(R, {}, 'rooted', {}, { resist: () => 1 }).reason === 'resisted' && (() => { const q = {}; X.apply(R, q, 'rooted', {}, { resist: () => .5 }); return q.rooted.t === 1.5; })());
  const d = {}; X.apply(R, d, 'intoxicated', {}, {}); for (let i = 0; i < 61 * 30; i++) X.tick(R, d, 1 / 30, {}, {});
  ok('intoxication ends in a hangover', !d.intoxicated && !!d.hangover);
}
// ---------------- factions
{
  const X = require('../../engine/shared/factionfx.js'), Fa = require('../../content/rules/factions.factions.json'), no = () => false;
  ok('Imperials: fight Evan and Alex, stand with Sophetia', ['evan', 'alex'].every(h => X.towardHero(Fa, 'imperial', h, { cond: no, warlock: true }) === 'hostile') && X.towardHero(Fa, 'imperial', 'sophetia', { cond: no }) === 'friendly');
  ok('Beyond: ignore warlocks, hunt Sophetia; an authored exception is possible', X.towardHero(Fa, 'beyond', 'alex', { cond: no, warlock: true }) === 'neutral' && X.towardHero(Fa, 'beyond', 'sophetia', { cond: no }) === 'hostile' && X.towardHero(Fa, 'beyond', 'alex', { cond: no, warlock: true, no_kin: true }) === 'hostile');
  ok('Haven military spares Evan only while he travels with Rainoc', X.towardHero(Fa, 'haven_military', 'evan', { cond: no, warlock: true }) === 'hostile' && X.towardHero(Fa, 'haven_military', 'evan', { cond: () => true, warlock: true }) === 'friendly' && X.towardHero(Fa, 'haven_military', 'alex', { cond: () => true, warlock: true }) === 'hostile');
  let st = X.set(Fa, [], { from: 'imperial', toward: 'outlaw', is: 'neutral' });
  ok('a story change overrides, is one record, and can be forgotten', X.relation(Fa, 'imperial', 'outlaw', st) === 'neutral' && (st = X.set(Fa, st, { from: 'imperial', toward: 'outlaw', is: 'friendly' })).length === 1 && X.relation(Fa, 'imperial', 'outlaw', X.set(Fa, st, { from: 'imperial', toward: 'outlaw', is: null })) === 'hostile');
  const v = { default: 'outlaw', rules: [{ if: 'x', is: 'imperial' }] };
  ok('an enemy file or a spawn may give a faction that depends on conditions', X.pick('beyond', no) === 'beyond' && X.pick(v, no) === 'outlaw' && X.pick(v, c => c === 'x') === 'imperial' && X.pick(undefined, no) === null);
  ok('unknown factions are refused', X.set(Fa, [], { from: 'witches', toward: 'imperial', is: 'hostile' }) === null);
}
// ---------------- routes
{
  const X = require('../../engine/shared/routefx.js'), R = X.make(['evan', 'alex', 'sophetia'], { hubs: 2 });
  const save = { level: 'l1', hero: 'evan', cp: { room: 'a' }, inv: [{ id: 'sword' }], marks: 9, party: ['evan'], flags: { f: 1 }, chars: { evan: { level: 4 }, alex: { level: 2 } }, goal: 'g' };
  X.store(R, 'evan', save); const a = X.resume(R, 'alex', save, { level: 'l2' });
  ok('a new route starts with its own pockets, place and goal; characters and story flags are shared', a.level === 'l2' && a.hero === 'alex' && !a.inv.length && a.marks === 0 && a.goal === null && a.cp === null && a.party.join() === 'alex' && a.flags.f === 1 && a.chars.evan.level === 4);
  a.inv.push({ id: 'vial' }); X.store(R, 'alex', a); const e = X.resume(R, 'evan', a, null);
  ok('coming back restores exactly what was left', e.level === 'l1' && e.inv.length === 1 && e.inv[0].id === 'sword' && e.marks === 9 && e.goal === 'g' && e.party.join() === 'evan');
  ok('snapshots are copies', (() => { save.inv[0].id = 'changed'; return R.leads.evan.snap.inv[0].id === 'sword'; })());
  X.finishHub(R, 'evan'); const f = X.finishHub(R, 'evan');
  ok('a finished lead cannot be played again; the barrier waits for all three', f.done && !f.all && !X.canPlay(R, 'evan') && f.next.join() === 'alex,sophetia');
  for (const l of ['alex', 'alex', 'sophetia', 'sophetia']) X.finishHub(R, l);
  ok('barrier opens after all three', X.allDone(R) && X.cond(R, { all_done: true }));
  const T = X.make(['evan', 'alex'], { hubs: 3, order: 'tiered' }); X.finishHub(T, 'evan');
  ok('tiered order (author decision A1) holds a lead back; it stays a parameter', !X.canPlay(T, 'evan') && X.canPlay(T, 'alex') && X.canPlay(Object.assign({}, T, { order: 'free' }), 'evan'));
}
// ---------------- light geometry
{
  const X = require('../../engine/shared/lightmagic.js');
  ok('shapes are deterministic and finite', J(X.rune(5, 3)) === J(X.rune(5, 3)) && X.beamOutline(0, 0, 100, 0, 8).every(q => q.every(Number.isFinite)) && X.star(8, 3, 10).length === 8);
  const P = X.beadPath([{ x: 0, z: 0 }, { x: 90, z: 0 }, { x: 40, z: 0 }]);
  ok('light passes every bead once, nearest first', P.map(q => q.x).join() === '0,40,90');
}
console.log(`${n - bad}/${n} Act II pure-module checks pass`);
process.exit(bad ? 1 : 0);
