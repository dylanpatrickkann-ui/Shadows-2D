// A plain bot plays every fight and objective of the Act II test arenas through the game's own inputs (keys / pressed, no
// state edits, no invulnerability, level 1, default test values). It proves that each can be finished, that losing always
// leaves a way to try again, and that nothing locks up. It says nothing about balance.
(() => {
  const checks = [], times = {}, DT = 1 / 60, R0 = Math.random; let seed = 7; Math.random = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  const goals = { // arena: [done(), where to walk when no enemy is up (level px)]
    precog: [() => EncounterFX.cond({ room: 'a2_precog', id: 'precog_archers' }, ROOMS, encHost()), 1150], spar: [() => S.flags.test_a2_sparred, 580], sketch: [() => EncounterFX.cond({ room: 'a2_sketch', id: 'sketch_fight' }, ROOMS, encHost()), 700],
    casters: ['caster', 700], rider: ['rider', 700], shadowstep: ['step_fight', 700], devour: ['seven', 700], ward: ['ward_pair', 700], inquisitor: ['keeper', 700], squad: ['squad', 700], objects: ['object_fight', 1100],
    escape: [() => S.flags.test_a2_escaped, 1360], shade: ['shade', 700], flyer: ['hawk', 700], protect: [() => S.flags.test_a2_protected, 560], escort: [() => S.flags.test_a2_escorted, 1370], beast: ['beast', 700], survive: [() => S.flags.test_a2_survived, 700] };
  const press = k => { pressed[k] = true; };
  function bot(goalX, runner) { keys = {}; if (dlg.length || S.utilityModal) { if (Math.floor(t0 * 3) % 2) press('use'); return; }
    const foes = (room.enemies || []).filter(e => !e.dead && !e.yielded && !e.hidden && (e.disp || 'hostile') === 'hostile' && !e.illusion), near = foes.map(e => [Math.hypot(e.x - p.x, e.z - p.z), e]).sort((a, b) => a[0] - b[0])[0];
    if (HERO === 'evan') { const P = nearestAuthoredProp('sketch'); if (P && !utilityFlag('sketched', P)) press('utility'); }
    if (S.drill && S.enc && S.enc.id === 'pebble_drill') { if (!precogToggle()) { press('toggle'); return; } const T = foes[0], s = (room.aiShots || [])[0]; if (T && Math.sign(T.x - p.x) !== p.face) { keys[T.x > p.x ? 'right' : 'left'] = true; return; }
      if (s) { const d = (s.x - p.x) * p.face; if (S.drill.step.kind === 'deflect') { if (d < 70 && d > 0) press('attack'); } else if (d < 90 && d > 0) { keys[p.z > jz(290) ? 'up' : 'down'] = true; press('dash'); } } return; }
    const zone = (room.aiZones || []).find(z => z.t < z.delay + z.dur && Math.hypot(z.x - p.x, (z.z - p.z) / .6) < z.r + 14), haz = room.a2.hazards.find(h => a2HazEta(h) != null && a2HazEta(h) < .5 && p.x > h.x - 46 && p.x < h.x), inHaz = room.a2.hazards.find(h => a2HazEta(h) != null && a2HazEta(h) < .6 && a2In(h, p.x, p.z));
    if (haz && !near) return; if (inHaz) { keys.right = true; press('dash'); return; } if (zone) { keys[p.x < zone.x ? 'left' : 'right'] = true; press('dash'); return; }
    const threat = near && near[1].ph === 'tell' && near[1].t < .16 && near[0] < 130; if (threat) { keys[near[1].z > p.z ? 'up' : 'down'] = true; press('dash'); return; }
    if (HERO === 'alex' && CH().loadout.includes('alex_shadow_step') && Math.abs(p.vx) < 5 && !near && blocker(p.x + 14, p.z, 0)) { keys.right = true; press('art' + (CH().loadout.indexOf('alex_shadow_step') + 1)); return; }
    const spells = HERO === 'sophetia', want = spells ? 190 : 40;
    if (near && !(runner && near[0] > 60)) { const e = near[1], dx = e.x - p.x; if (Math.abs(e.z - p.z) > 8) keys[e.z > p.z ? 'down' : 'up'] = true; if (Math.abs(dx) > want) keys[dx > 0 ? 'right' : 'left'] = true; else if (spells && Math.abs(dx) < 90) keys[dx > 0 ? 'left' : 'right'] = true;
      if (Math.abs(dx) <= want + 10 && Math.abs(e.z - p.z) < 16 || spells && Math.abs(e.z - p.z) < 16) { if (Math.sign(dx) !== p.face && !p.atk) keys = { [dx > 0 ? 'right' : 'left']: true }; else { press('attack'); press('art1'); } } if (spells && room.npcs.length) press('art2'); if (!runner) return; }
    const gx = jx(goalX - (runner ? 0 : Math.floor(t0 / 5) % 2 * 90)); if (Math.abs(p.x - gx) > 8) keys[p.x < gx ? 'right' : 'left'] = true; if (p.z < jz(270)) keys.down = true; }
  let t0 = 0;
  try { for (const u in goals) { const [g, x] = goals[u], id = typeof g === 'string' ? g : null, room0 = LA2.arenas[u].room, done = id ? () => EncounterFX.cond({ room: room0, id }, ROOMS, encHost()) : g; let ko = 0, err = null; t0 = 0; keys = {}; pressed = {}; seed = 7; beginA2(u);
      const hook = evHook; try { while (!done() && t0 < 420) { bot(x, u === 'escape' || u === 'escort'); hitstop = 0; const hp = p.hp; step(DT); t0 += DT; if (p.hp > hp + STAT.maxHp * .5) ko++; } } catch (e) { err = e.stack.split('\n').slice(0, 3); }
      times[u] = Math.round(t0) + ' s, ' + ko + ' retries'; checks.push({ name: u + ': can be finished through ordinary inputs', ok: !err && !!done(), got: err || { t: Math.round(t0), ko, x: Math.round(p.x / K), foes: (room.enemies || []).filter(e => !e.dead).map(e => e.k + ':' + Math.round(e.hp / e.max * 100) + '%:' + e.state + '@' + Math.round(e.x / K)) } }); } }
  finally { Math.random = R0; keys = {}; pressed = {}; S.utilityModal = null; try { localStorage.removeItem(SAVE_KEY); } catch (e) { } HERO = 'evan'; begin('errand'); }
  return { checks, out: times };
})()
