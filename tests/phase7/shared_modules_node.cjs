// Phase 7A shared runtime modules under node (no browser): engine/shared/{walletfx,encounterfx,followfx}.js and the
// QuestFX additions (escort / protect / objective failure / journal). Run: node tests/phase7/shared_modules_node.cjs
const path = require('path');
const W = require('../../engine/shared/walletfx.js');
const E = require('../../engine/shared/encounterfx.js');
const F = require('../../engine/shared/followfx.js');
const Q = require('../../engine/shared/questfx.js');
const RULES = require('../../content/rules/mechanics.rules.json');
let n = 0, bad = 0;
const ok = (name, c, got) => { n++; if (!c) { bad++; console.log('FAIL ' + name + (got !== undefined ? '  got: ' + JSON.stringify(got) : '')); } };
const J = JSON.stringify;

// ---------------- wallets
{
  const S = { wallet: W.empty(RULES) };
  ok('registry: dollars and crowns, no exchange rate anywhere', J(W.ids(RULES)) === J(['dollars', 'crowns']) && !Object.values(RULES.currencies.list).some(c => Object.keys(c).some(k => /rate|convert|value/i.test(k))) && !Object.keys(RULES.currencies).some(k => /rate|convert/i.test(k)));
  ok('local currency: level field, else default dollars', W.local({ currency: 'crowns' }, RULES) === 'crowns' && W.local({}, RULES) === 'dollars' && W.local({ currency: 'gold' }, RULES) === 'dollars');
  W.effect('add_money', { crowns: 5, dollars: 2 }, S, RULES, 'crowns');
  ok('add_money', J(S.wallet) === J({ dollars: 2, crowns: 5 }));
  ok('take_money atomic refusal', !W.effect('take_money', { crowns: 1, dollars: 3 }, S, RULES, 'crowns') && J(S.wallet) === J({ dollars: 2, crowns: 5 }));
  ok('take_money', W.effect('take_money', { crowns: 5 }, S, RULES, 'crowns') && S.wallet.crowns === 0);
  ok('unknown currency refused', !W.effect('add_money', { gold: 1 }, S, RULES, 'crowns') && S.wallet.gold === undefined);
  ok('plain number = local currency', W.effect('add_money', 3, S, RULES, 'crowns') && S.wallet.crowns === 3);
  ok('negative add only when affordable', !W.effect('add_money', { crowns: -4 }, S, RULES) && W.effect('add_money', { crowns: -3 }, S, RULES) && S.wallet.crowns === 0);
  ok('conditions', W.cond('money_gte', { dollars: 2 }, S, RULES) && !W.cond('money_gte', { dollars: 3 }, S, RULES) && W.cond('money_lt', { crowns: 1 }, S, RULES));
  ok('format singular / plural', W.format('crowns', 1, RULES) === '1 crown' && W.format('dollars', 20, RULES) === '20 dollars');
  ok('display lines: local first, zero balances hidden', J(W.lines({ wallet: { dollars: 0, crowns: 4 } }, RULES, 'dollars').map(l => l.text)) === J(['0 dollars', '4 crowns']));
  const legacy = W.fromLegacy({ marks: 37 }, RULES);
  ok('legacy record migrates to the default currency, marks removed', J(legacy) === J({ wallet: { dollars: 37, crowns: 0 } }));
  ok('norm drops unknown keys and fractions', J(W.norm({ dollars: 3.7, gold: 9 }, RULES)) === J({ dollars: 3, crowns: 0 }));
}

// ---------------- encounters
{
  const flags = {}, paid = [];
  const H = { flags, level: 'zz', set: f => { flags[f] = 1; }, clear: f => { delete flags[f]; }, runEffects: l => paid.push(...l), active: () => false };
  const rooms = { r: { encounters: [{ id: 'a', persistence: 'once', rewards: [{ add_money: { crowns: 5 } }] }, { id: 'b', persistence: 'repeatable', rewards: [{ x: 1 }] },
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
console.log(`${n - bad}/${n} Phase 7A shared-module checks pass`);
process.exit(bad ? 1 : 0);
