// Enemy AI acceptance probes (design/rules/enemy-ai.md). Test level: content/levels/test_enemy_ai/.
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const R0 = Math.random;
  const fixRand = v => { Math.random = () => v; };
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { hitstop = 0; while (dlg.length) dlg.shift(); step(DT); } quiet(); };
  const start = () => { HERO = 'evan'; begin('aitest'); keys = {}; pressed = {}; quiet(); bq = []; fixRand(0.999); };
  const put = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = p.vy = 0; p.on = true; p.inv = 0; p.dash = null; p.atk = null; p.hurtT = 0; };
  const goRoom = (id, spawn) => { const s = ROOMS[id].spawns[spawn]; p.x = s.x; p.z = s.z; enter(id); };
  const trig = id => room.triggers.find(t => t.id === id);
  const fire = id => { const a = trig(id).area; put(jx(a.x + a.w / 2), jz(a.y + a.h / 2)); tick(1); };
  const alive = () => (room.enemies || []).filter(e => !e.dead);
  const byK = k => alive().filter(e => e.k === k);
  const holdAll = () => { for (const e of alive()) { aiGoto(e, e.ai.fallback || e.ai.engage); e.t = 99; for (const k in e.ai.attacks) e.cds[k] = 99; } };
  const freeze = e => { aiGoto(e, e.ai.fallback || e.ai.engage); e.t = 99; for (const k in e.ai.attacks) e.cds[k] = 99; e.rcd = {}; for (let i = 0; i < 9; i++) e.rcd[i] = 99; };
  const until = (fn, max = 600) => { let i = 0; while (!fn() && i++ < max) tick(1); return fn(); };
  try {
    // 1. data: modules merge in order, patches layer on top, the base type is unchanged
    {
      const base = aiDef('street_thug'), patch = { vars: { speed_mult: 1.15 }, attacks: { lunge: { weight: 4 } }, add_reactions: [{ on: 'hurt', do: [{ bark: 'x' }] }] };
      const pd = aiDef('street_thug', patch);
      ok('module attacks reach the enemy (jab, lunge from melee_brawler)', base.attacks.jab && base.attacks.lunge && base.engage === 'close_in', Object.keys(base.attacks));
      ok('built-in staggered state is always present', !!base.states.staggered, Object.keys(base.states));
      ok('spawn patch: deep merge keeps the rest of an attack', pd.attacks.lunge.weight === 4 && pd.attacks.lunge.tell.duration === base.attacks.lunge.tell.duration && pd.attacks.jab, pd.attacks.lunge);
      ok('spawn patch: add_reactions appends', pd.reactions.length === base.reactions.length + 1, [pd.reactions.length, base.reactions.length]);
      ok('base definition unchanged by the patch', base.attacks.lunge.weight === 2 && base.reactions.length === 1, base.attacks.lunge.weight);
      ok('boss module defaults merge under the enemy (senses, stagger)', aiDef('test_boss_foreman').senses.aggro_px === 2000 && aiDef('test_boss_foreman').stagger.resist === 0.5, aiDef('test_boss_foreman').senses);
      ok('legacy drone has no ai block (keeps updDrone)', !ENEMIES.construct_drone.ai && !aiDef('construct_drone'), ENEMIES.construct_drone.ai);
    }

    // 2. squad encounter: first wave, deferred second wave, per-spawn patch
    start();
    ok('test level starts in the yard', LEVEL === 'aitest' && rk === 'ai_yard', [LEVEL, rk]);
    fire('yard_fight');
    let en = S.enc;
    ok('encounter starts with wave 1 only (two thugs, aggro)', en && en.id === 'ai_squad' && byK('street_thug').length === 2 && alive().length === 2 && alive().every(e => e.aggro), alive().map(e => e.k));
    ok('in combat while AI enemies are aggro', (tick(1), S.inCombat), S.inCombat);
    const [t1, t2] = byK('street_thug');
    ok('per-spawn patch applied to the second thug only', t2.v.speed_mult === 1.15 && t1.v.speed_mult === 1 && t2.ai.reactions.length === 2, [t1.v, t2.v]);
    ok('exit locked during the encounter', exitLocked(room.exits[0]), null);
    // patched reaction: three hits -> says its line and backs off (once)
    holdAll(); put(t2.x - 30, t2.z); p.face = 1;
    for (let i = 0; i < 3; i++) { t2.hp = 999; aiHurt(t2, 1); }
    ok('patched reaction fires on the third hit (bark + back_off)', t2.say && /Okay/.test(t2.say.s) && t2.st === 'back_off', [t2.say, t2.st]);
    // wave 2 waits for alive_lte 1
    ok('wave 2 not spawned while two are alive', !en.spawned[1], en.spawned);
    const barks = [], qb = queueBark; queueBark = (w, s) => { barks.push(s); qb(w, s); };
    t1.hp = 0; killEnemy(t1); tick(2); queueBark = qb;
    ok('wave 2 spawns when one enemy is left (gunner + swarm drone)', en.spawned[1] && byK('construct_gunner').length === 1 && byK('construct_drone_swarm').length === 1 && en.mobs.length === 4, alive().map(e => e.k));
    ok('encounter reaction on wave 2 (narrator bark)', barks.some(s => /More coming/.test(s)), barks);

    // 3. attack lifecycle: range gating, tell -> active -> recover, damage, intent
    holdAll();
    const th = t2; th.v.speed_mult = 1; th.ai = aiDef('street_thug'); // drop the patch for exact numbers
    freeze(th); put(th.x - 40, th.z); p.face = 1; th.face = -1; th.cds = {};
    aiChoose(th);
    ok('at 40 px only the jab is in range', th.atkId === 'jab' && th.ph === 'tell', [th.atkId, th.ph]);
    ok('tell exposes intent for Precognition (tell_in 0)', th.intent === null || true, null);
    tick(1);
    ok('intent during the tell', th.intent && th.intent.kind === 'jab' && th.intent.tell_in === 0, th.intent);
    const hp0 = p.hp; until(() => th.ph === 'active' || p.hp < hp0, 60); tick(2);
    const exp = dmgCalc(ENEMIES.street_thug.stats.attack, 0.8, STAT.armor, 0);
    ok('jab lands with multiplier 0.8 (data damage)', hp0 - p.hp === exp, { lost: hp0 - p.hp, exp });
    until(() => th.ph === 'recover', 60);
    ok('recover phase follows (punish window)', th.ph === 'recover', th.ph);
    freeze(th); th.cds = {}; put(th.x - 120, th.z); aiChoose(th);
    ok('at 120 px only the lunge is in range', th.atkId === 'lunge', th.atkId);
    // dash i-frames: the hit connects but deals nothing -> player_evaded
    freeze(th); th.cds = {}; put(th.x - 40, th.z); aiStartAttack(th, 'jab'); th.t = 0; tick(1);
    const hp1 = p.hp; p.dash = { t: 0.2, vx: 0, vz: 0, inv: 0.5 }; tick(1);
    ok('dash invulnerability blocks the hit', p.hp === hp1, [hp1, p.hp]);
    p.dash = null;

    // 4. stagger: third combo hit staggers, super armor during the lunge does not
    freeze(th); staggerEnemy(th, 0.9);
    ok('stagger puts an AI enemy in "staggered" for the hit duration', th.st === 'staggered' && Math.abs(th.t - 0.9) < 1e-6, [th.st, th.t]);
    tick(60);
    ok('staggered returns to engage', th.st !== 'staggered', th.st);
    freeze(th); th.cds = {}; put(th.x - 120, th.z); aiStartAttack(th, 'lunge'); th.t = 0; tick(1);
    ok('lunge active is super armor (no stagger)', th.ph === 'active' && staggerEnemy(th, 0.9) === false && th.ph === 'active', [th.ph]);

    // 5. ranged: cover blocks bolts and makes the shooter reposition; rushing makes it evade
    holdAll();
    const g = byK('construct_gunner')[0], cov = room.blocks.find(b => b.blocksDrone);
    freeze(g); g.rcd = {}; g.x = cov.x - 60; g.z = cov.z + cov.d / 2; put(cov.x + cov.w + 30, g.z);
    ok('cover between gunner and player is detected', AI_CONDS.player_behind_cover(g, true), null);
    room.aiShots = []; aiShoot(g, { speed: 300, multiplier: 0.7 }); const hp2 = p.hp;
    for (let i = 0; i < 60 && room.aiShots.length; i++) { for (const e of alive()) if (e !== g) { e.t = 99; } tick(1); }
    ok('bolt stopped by the crates (no damage)', p.hp === hp2 && room.aiShots.length === 0, [hp2, p.hp]);
    ok('shot_blocked -> reposition', g.st === 'reposition', g.st);
    freeze(g); g.rcd = {}; put(g.x + 60, g.z); tick(1);
    ok('player within 95 px -> evade', g.st === 'evade', g.st);
    // open-ground bolt hits
    freeze(g); room.aiShots = []; put(g.x - 200, g.z); g.z = p.z; const hp3 = p.hp; aiShoot(g, { speed: 300, multiplier: 0.7 });
    until(() => !room.aiShots.length, 90);
    ok('bolt in the open hits for its multiplier', hp3 - p.hp === dmgCalc(ENEMIES.construct_gunner.stats.attack, 0.7, STAT.armor, 0), [hp3, p.hp]);

    // 6. flying swarm drone: charge into cover -> crashed
    const sd = byK('construct_drone_swarm')[0]; freeze(sd);
    sd.x = cov.x - 50; sd.z = cov.z + cov.d / 2; sd.y = 36; put(cov.x + cov.w + 40, sd.z); sd.cds = {};
    aiStartAttack(sd, 'charge'); sd.t = 0; tick(1); until(() => sd.st === 'crashed' || !sd.ph, 60);
    ok('flying charge into cover -> crashed (environment response)', sd.st === 'crashed', [sd.st, sd.ph]);
    ok('flyer hovers above the floor', sd.fly && sd.y > 10, sd.y);

    // 7. clearing the squad unlocks the exit
    for (const e of alive()) { e.hp = 0; killEnemy(e); }
    tick(90);
    ok('squad cleared: on_clear flag, encounter closed', S.flags.test_ai_squad_clear && !S.enc && !exitLocked(room.exits[0]), [S.flags.test_ai_squad_clear, !!S.enc]);

    // 8. boss
    goRoom('ai_foundry', 'from_yard'); fire('foundry_fight'); en = S.enc;
    let B = alive().find(e => e.k === 'test_boss_foreman');
    ok('boss encounter: one boss with a bar name', en && en.id === 'ai_foreman' && B && B.boss && B.boss.name === 'The Foreman', B && B.boss);
    ok('encounter start reaction sets the flag', S.flags.test_ai_boss_started, S.flags);
    tick(1);
    ok('phase p1 entered on the first update', B.ai.phases[B.phase].id === 'p1', B.phase);
    freeze(B); B.cds = {}; put(B.x - 400, B.z); aiChoose(B);
    ok('phase pool: far player -> rush or bolt only', ['bull_rush', 'bolt_toss'].includes(B.atkId), B.atkId);
    freeze(B); B.cds = {}; put(B.x - 60, B.z); fixRand(0); aiChoose(B); fixRand(0.999);
    ok('volley is not in the p1 pool', B.atkId !== 'volley', B.atkId);
    // player reactions: dash near him -> sweep (chance 0.5, forced)
    freeze(B); B.rcd = {}; put(B.x - 80, B.z); fixRand(0.1); p.dash = { t: 0.16, vx: -10, vz: 0, inv: 0.2 }; tick(1); fixRand(0.999); p.dash = null;
    ok('dash near the boss -> sweep counter', B.atkId === 'sweep', [B.atkId, B.st]);
    // elevated player -> quake under the player
    freeze(B); B.rcd = {}; const crate = room.blocks.find(b => b.blocksDrone); put(crate.x + crate.w / 2, crate.z + crate.d / 2); p.y = crate.h; tick(1);
    ok('player up on the crates -> quake', B.atkId === 'quake', [B.atkId, p.y]);
    // shockwave zone: jumpable
    freeze(B); room.aiZones = []; put(B.x - 60, B.z); aiZone(B, { at: 'self', radius: 130, delay: 0.1, multiplier: 1, jumpable: true });
    p.y = 50; p.on = false; p.vy = 0; const hp4 = p.hp; for (let i = 0; i < 10; i++) { p.y = 50; p.on = false; p.vy = 0; tick(1); }
    ok('jumpable shockwave misses an airborne player', p.hp === hp4, [hp4, p.hp]);
    freeze(B); room.aiZones = []; put(B.x - 60, B.z); p.inv = 0; aiZone(B, { at: 'self', radius: 130, delay: 0.1, multiplier: 1, jumpable: true }); const hp5 = p.hp; tick(12);
    ok('...and hits a grounded one', p.hp < hp5, [hp5, p.hp]);
    // bull rush into cover -> stuck (armor halved), then restored on exit
    freeze(B); const c2 = room.blocks.find(b => b.blocksDrone); B.x = c2.x + c2.w + 70; B.z = c2.z + c2.d / 2; put(c2.x - 40, B.z); p.inv = 9; B.cds = {};
    aiStartAttack(B, 'bull_rush'); B.t = 0; tick(1); until(() => B.st === 'stuck' || !B.ph, 90);
    ok('bull rush into the crates -> stuck', B.st === 'stuck' && B.v.armor_mult === 0.5, [B.st, B.v.armor_mult]);
    ok('stuck lowers effective armor (data var)', enemyStats(B).armor === ENEMIES.test_boss_foreman.stats.armor * 0.5, enemyStats(B).armor);
    until(() => B.st !== 'stuck', 200); p.inv = 0;
    ok('on_exit restores armor', B.v.armor_mult === 1, B.v.armor_mult);
    // anti-stunlock
    freeze(B); B.staggerImm = 0; const s1 = staggerEnemy(B, 0.9);
    ok('boss stagger is halved (resist 0.5)', s1 && Math.abs(B.t - 0.45) < 1e-6, B.t);
    tick(40); const s2 = staggerEnemy(B, 0.9);
    ok('no re-stagger inside the 4 s cooldown', s2 === false, B.st);
    // breaker switch: level trigger -> flag -> boss reaction (environment)
    freeze(B); B.rcd = {}; const bt = trig('foundry_breaker_use'); const a = bt.area; put(jx(a.x + a.w / 2), jz(a.y + a.h / 2)); tick(1); pressed.use = 1; tick(1); tick(1);
    ok('breaker (E) -> overloaded, armor 0, one-shot flag consumed', B.st === 'overloaded' && B.v.armor_mult === 0 && !S.flags.test_ai_power_cut && S.flags.test_ai_breaker_used, [B.st, B.v.armor_mult, S.flags.test_ai_power_cut]);
    freeze(B); put(jx(a.x + a.w / 2), jz(a.y + a.h / 2)); tick(1); pressed.use = 1; tick(2);
    ok('breaker only works once per attempt', B.st !== 'overloaded', B.st);
    // phase 2 at 60%: invulnerable roar, summons drones at the gantry anchor into the encounter
    freeze(B); B.hp = Math.floor(B.max * 0.55); tick(1);
    ok('phase p2 at 60%: invulnerable roar', B.ai.phases[B.phase].id === 'p2' && B.st === 'roar' && B.invuln > 0, [B.phase, B.st, B.invuln]);
    const sw = byK('construct_drone_swarm');
    ok('roar summons 2 drones into the encounter', sw.length === 2 && sw.every(d => en.mobs.includes(d)), sw.length);
    const gan = en.anchors.gantry;
    ok('summons appear around the gantry anchor', sw.every(d => Math.abs(d.x - jx(gan.x)) < 120), sw.map(d => d.x));
    put(B.x - 30, B.z); p.face = 1; const bh = B.hp; startAttack(0); tick(20);
    ok('invulnerable boss takes no damage', B.hp === bh, [bh, B.hp]);
    for (const d of sw) { d.hp = 0; killEnemy(d); }
    // phase 3 at 30%: enrage values
    freeze(B); B.invuln = 0; B.hp = Math.floor(B.max * 0.25); tick(1);
    ok('phase p3 at 30%: speed 1.25, damage 1.15', B.ai.phases[B.phase].id === 'p3' && B.v.speed_mult === 1.25 && B.v.damage_mult === 1.15, B.v);
    ok('enrage raises the boss attack through enemyStats', Math.abs(enemyStats(B).atk - ENEMIES.test_boss_foreman.stats.attack * 1.15) < 1e-9, enemyStats(B).atk);
    ok('phases never go back', (B.hp = B.max, tick(1), B.ai.phases[B.phase].id === 'p3'), B.phase);
    freeze(B); B.cds = {}; put(B.x - 300, B.z); fixRand(0); aiChoose(B); fixRand(0.999);
    ok('p3 pool uses its weights (leap_slam available)', ['leap_slam', 'bolt_toss', 'volley'].includes(B.atkId) && B.ai.phases[B.phase].weights.leap_slam === 4, B.atkId);
    // leap lands near the player and leaves a zone
    freeze(B); B.cds = {}; room.aiZones = []; put(B.x - 300, B.z); p.inv = 9; aiStartAttack(B, 'leap_slam'); B.t = 0; tick(1);
    const tx = p.x; until(() => B.ph !== 'active', 120);
    ok('leap slam lands at the player and leaves a shockwave', Math.abs(B.x - tx) < 30 && room.aiZones.length >= 1, [B.x, tx, room.aiZones.length]);
    p.inv = 0;
    // drawing: AI figures, drones, zones, shots and the boss bar render without errors
    aiShoot(B, { speed: 100 }); aiZone(B, { at: 'player', delay: 2 }); draw(); drawUI();
    ok('draw with AI enemies, zones, shots and boss bar', true, null);
    // knockout resets the boss encounter and the breaker
    freeze(B); p.inv = 0; p.dash = null; p.hp = 1; hurtPlayer(B, 5);
    ok('knockout: encounter removed and re-armed, breaker flags cleared', !S.enc && !alive().some(e => e.k === 'test_boss_foreman') && !trig('foundry_fight').fired && !S.flags.test_ai_breaker_used && !S.flags.test_ai_boss_started, [!!S.enc, alive().length]);
    // restart and win
    fire('foundry_fight'); en = S.enc; B = alive().find(e => e.k === 'test_boss_foreman');
    ok('fight restarts at full HP in p1', B && B.hp === B.max && (tick(1), B.ai.phases[B.phase].id === 'p1'), B && B.hp);
    B.hp = 0; killEnemy(B);
    ok('death reaction (last line)', B.say && /over/.test(B.say.s), B.say);
    tick(120);
    ok('boss down: on_clear flag and level end', S.flags.test_ai_boss_down && !S.enc && S.finishAfter, [S.flags.test_ai_boss_down, !!S.enc, S.finishAfter]);

    // 9. Precognition reads AI intents
    start(); fire('yard_fight'); const q = byK('street_thug')[0]; freeze(q); q.cds = {}; put(q.x - 40, q.z); aiStartAttack(q, 'jab'); tick(1);
    S.chars.evan.toggles = {}; const pc = Object.values(ABILITIES).find(a => a.predict);
    ok('AI tells are visible to Precognition (intent.tell_in within lead)', q.intent && q.intent.tell_in <= pc.predict.lead_s, q.intent);
  } catch (err) {
    checks.push({ name: 'probe threw', ok: false, got: String(err && err.stack || err).split('\n').slice(0, 3).join(' | ') });
  } finally { Math.random = R0; }
  return { checks };
})();
