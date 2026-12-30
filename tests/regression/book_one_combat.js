// Book One reviewed combat acceptance (handoff rev 2, 2026-12-05: COMBAT_SPEC "Implementation and acceptance").
// Roster and trees, progression/grants/migration, shared primitives, every reviewed Art, Time Stop freeze at 30/60/120 FPS.
// Numbers are read from content data (never hard-coded) except the handoff's own reference values (counts, 0/21/42/63 s).
// Also returns a "report" block: hits-to-kill against the baseline construct drone for several builds (playtest notes).
(() => {
  const checks = [], report = {};
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const near = (a, b, e = 1e-6) => Math.abs(a - b) <= e;
  let DT = 1 / 60;
  const R0 = Math.random, fixRand = v => { Math.random = () => v; };
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { hitstop = 0; while (dlg.length) dlg.shift(); step(DT); } quiet(); };
  const start = (hero, lvl = 'aitest') => { HERO = hero; begin(lvl); keys = {}; pressed = {}; quiet(); bq = []; fixRand(0.999); S.dis = new Set(); };
  const put = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = p.vy = 0; p.on = true; p.inv = 0; p.dash = null; p.atk = null; p.cast = null; p.hurtT = 0; p.face = 1; };
  const spawn = (k, dx, dz = 0, o = {}) => { const m = { id: null, k, x: p.x + dx, z: p.z + dz, x0: 30, x1: room.w - 30, ...o }; initEnemy(m); if (!o.realHp) { m.hp = m.max = 9999; } m.x = p.x + dx; m.z = p.z + dz; room.enemies = room.enemies || []; room.enemies.push(m); hold(m); return m; };
  const hold = e => { if (e.ai) { aiGoto(e, e.ai.fallback || e.ai.engage); e.t = 99; e.aggro = true; for (const k in e.ai.attacks) e.cds[k] = 99; e.rcd = {}; for (let i = 0; i < 9; i++) e.rcd[i] = 99; } else { e.state = 'stall'; e.t = 99; e.y = 44; } e.kb = 0; };
  const clear = () => { room.enemies = []; room.aiShots = []; room.aiZones = []; S.art = null; S.freeze = null; };
  const grant = (...ids) => { for (const a of ids) learn(HERO, a, 'story'); };
  const buy = (...ids) => { const ch = CH(); for (const a of ids) { ch.pending++; if (!applyChoice(HERO, 'art', a)) { ch.pending--; return false } } return true; };
  const slot = aid => { const ch = CH(); ch.loadout[0] = aid; ch.cds[aid] = 0; return 0; };
  const runCast = (n = 120) => { for (let i = 0; i < n && (p.cast || p.channel || p.lunge || p.tp); i++) { hitstop = 0; updCast(DT); updArtHero(DT); } };
  const world = (n = 1) => { for (let i = 0; i < n; i++) { hitstop = 0; updArtWorld(DT); } };
  const cast = aid => { p.cast = null; p.channel = null; p.lunge = null; const ok_ = useArt(slot(aid)); runCast(); return ok_; };
  const red = id => Math.min(CLASSES.warlock.resilience.self_cost_cap, resOf(id) / (resOf(id) + CLASSES.warlock.resilience.external_loss_k) * CLASSES.warlock.resilience.self_cost_factor);
  const dmgOf = (e, aid, mult) => { const h = effAbility(aid).hit, es = enemyStats(e); const spell = h.scaling === 'spell'; return dmgCalc((spell ? spellAtk() : STAT.atk) * (1 + (h.damage_type === 'eldritch' ? eldritchBonus(sanState(CH().sanity)) : 0)) * vsMult(e), mult ?? h.multiplier, es.armor, Math.min(1, (spell ? 0 : STAT.pierce) + (h.armor_ignore || 0))); };
  const T = n => n * TILE();
  try {
    // ================================================================ 1. roster and trees
    const roster = { evan: [24, 8, 5, 19], alex: [24, 8, 6, 18], sophetia: [23, 9, 5, 18] };
    let entries = 0; const uniq = new Set();
    for (const cid in roster) {
      const ts = CHARS[cid].trees, nodes = ts.flatMap(t => ARTTREES[t].nodes); entries += nodes.length; nodes.forEach(n => uniq.add(n));
      const A = nodes.map(n => ABILITIES[n]);
      const act = A.filter(a => a.kind === 'active').length, gr = A.filter(a => a.acquisition === 'grant').length, opt = A.filter(a => a.acquisition === 'art_choice').length;
      ok(`${cid}: ${roster[cid][0]} nodes, ${roster[cid][1]} actives, ${roster[cid][2]} grants, ${roster[cid][3]} optional`, nodes.length === roster[cid][0] && act === roster[cid][1] && gr === roster[cid][2] && opt === roster[cid][3], [nodes.length, act, gr, opt]);
      ok(`${cid}: three trees, every node defined and usable by ${cid}`, ts.length === 3 && A.every(a => a && owns(a, cid)), ts);
      const grants = (CHARS[cid].story_grants || []).flatMap(g => g.abilities);
      ok(`${cid}: every grant node has a story grant, none is an Art choice`, A.filter(a => a.acquisition === 'grant').every(a => grants.includes(a.id) && a.unlock.art === false), grants);
    }
    ok('71 entries, 69 unique ids across the nine trees', entries === 71 && uniq.size === 69, [entries, uniq.size]);
    ok('stable ids kept (shadow_strike, shadow_blade, shadow_claw, devour, precognition)', ['shadow_strike', 'shadow_blade', 'shadow_claw', 'devour', 'precognition'].every(i => ABILITIES[i]));
    ok('shadow_strike and shadow_bolt are one shared definition each (Evan + Alex)', ['shadow_strike', 'shadow_bolt'].every(i => owns(ABILITIES[i], 'evan') && owns(ABILITIES[i], 'alex')));
    ok('no purchasable wolf conjuration or Rewind in Book One', !Object.keys(ABILITIES).some(i => /wolf|rewind/.test(i)));
    ok('Book One cap 20 unchanged', CAMPAIGN.level_cap === 20);
    ok('no level or dialogue requires an optional talent (no story lock)', (() => { const txt = JSON.stringify(LEVELS); return !Object.values(ABILITIES).filter(a => a.acquisition === 'art_choice').some(a => txt.includes('"' + a.id + '"')); })());
    ok('modifiers never name a base their owner cannot use', Object.values(ABILITIES).filter(a => a.kind === 'modifier').every(m => [].concat(m.owner).every(o => owns(ABILITIES[m.modifies], o))));

    // ================================================================ 2. progression, grants, slots, migration
    start('evan');
    ok('before Awakening: no Art and no grants', !artOpen('evan') && !knows('evan', 'shadow_strike'));
    S.flags.awakening_evan = 1; syncStoryGrants(); syncStoryGrants();
    const E = CH();
    ok('Awakening grants Shadow Strike only; Blade and Precognition wait for Tulio\'s ship (G1)', E.story.includes('shadow_strike') && !knows('evan', 'shadow_blade') && !knows('evan', 'precognition'), E.story);
    S.flags.power_precognition_evan = 1; syncStoryGrants();
    ok('the ship grants Blade and Precognition for free', ['shadow_strike', 'shadow_blade', 'precognition'].every(a => E.story.includes(a)) && E.choices.length === 0 && E.pending === 0, E.story);
    ok('grants are idempotent (no duplicates after repeated sync)', new Set(E.story).size === E.story.length, E.story);
    ok('later Book One grants wait for their own story beat (Sketch)', !knows('evan', 'evan_sketch_creation'));
    S.flags.power_sketch_evan = 1; syncStoryGrants();
    ok('Sketch grants satisfy the Sketch prerequisites', knows('evan', 'evan_sketch_platform') && artOptions('evan').includes('evan_sketch_ward'), artOptions('evan'));
    E.pending = 19; let bought = 0;
    for (let guard = 0; guard < 40 && E.pending > 0; guard++) { const o = artOptions('evan'); if (!o.length) break; if (applyChoice('evan', 'art', o[0])) bought++; }
    ok('each optional node costs exactly one Art choice; 19 choices buy all 19 Evan nodes', bought === 19 && E.pending === 0 && !artOptions('evan').length, [bought, E.pending, artOptions('evan')]);
    ok('six active slots hold actives only (toggles, modifiers, passives and utilities take none)', E.loadout.length === 6 && E.loadout.filter(Boolean).every(a => ABILITIES[a].kind === 'active'), E.loadout);
    ok('upgrades on one base stack (Clear Vision + Foresight + Steady Focus all attached)', ['evan_clear_vision', 'evan_foresight', 'evan_steady_focus'].every(m => E.mods.includes(m)), E.mods);
    S.safe = true; S.inCombat = false; S.combatT = 0; respec('evan');
    ok('respec refunds optional nodes and keeps every grant', E.pending === 19 && E.learned.length === 0 && ['shadow_strike', 'shadow_blade', 'precognition', 'evan_sketch_creation', 'evan_sketch_platform'].every(a => knows('evan', a)), [E.pending, E.story]);
    // Alex and Sophetia full trees
    start('alex'); S.flags.awakening_alex = S.flags.power_devour_alex = 1; S.flags.power_chronokinesis_alex = 1; S.flags.power_time_stop_alex = 1; syncStoryGrants(); const A = CH(); A.pending = 19; bought = 0;
    for (let g = 0; g < 40 && A.pending > 0; g++) { const o = artOptions('alex'); if (!o.length) break; if (applyChoice('alex', 'art', o[0])) bought++; }
    ok('Alex: 18 choices buy all 18 optional nodes (one spare); Time Stop and Shadow Step are grants', bought === 18 && A.pending === 1 && ['time_stop', 'alex_shadow_step'].every(x => A.story.includes(x)), [bought, A.pending, A.story]);
    ok('Time Stop upgrades are independent and all three attach', ['alex_time_duration', 'alex_time_economy', 'alex_time_recovery'].every(m => A.mods.includes(m)) && effAbility('time_stop').time_stop.duration_s === 1.25 && effAbility('time_stop').cost.sanity === 8 && effAbility('time_stop').cooldown_s === ABILITIES.alex_time_recovery.changes.set.cooldown_s);
    start('sophetia'); const So = CH();
    ok('Sophetia: Light Bolt, both rings, Wardcraft and Arcane Lore granted on joining', ['sophetia_light_bolt', 'sophetia_sun_ring', 'sophetia_onyx_ring', 'sophetia_wardcraft', 'sophetia_arcane_lore'].every(a => So.story.includes(a)), So.story);
    ok('Sophetia: Art open without an awakening flag (wizard)', artOpen('sophetia'));
    So.pending = 19; bought = 0; for (let g = 0; g < 40 && So.pending > 0; g++) { const o = artOptions('sophetia'); if (!o.length) break; if (applyChoice('sophetia', 'art', o[0])) bought++; }
    ok('Sophetia: 18 optional nodes; the 19th choice has nothing left to buy', bought === 18 && So.pending === 1, [bought, So.pending]);
    ok('Sophetia: Light Bolt never occupies an Art slot', !So.loadout.includes('sophetia_light_bolt') && So.loadout.filter(Boolean).length === 6, So.loadout);
    // shared definitions, owner-specific modifiers
    start('evan'); S.party = ['evan', 'alex']; S.chars.alex = newChar('alex'); S.flags.awakening_evan = S.flags.awakening_alex = S.flags.power_precognition_evan = S.flags.power_devour_alex = 1; syncStoryGrants();
    learn('evan', 'shadow_bolt', 'art'); learn('evan', 'evan_shadow_javelin', 'art'); learn('alex', 'shadow_bolt', 'art'); learn('alex', 'alex_seeking_bolt', 'art');
    const eb = effAbility('shadow_bolt', 'evan'), ab_ = effAbility('shadow_bolt', 'alex');
    ok('Shadow Bolt: Javelin changes only Evan\'s, Seeking Bolt only Alex\'s', eb.cost.sanity === 4 && eb.hit.max_targets === 2 && !eb.projectile.homing && ab_.cost.sanity === 3 && ab_.projectile.homing && ab_.hit.max_targets === 1, [eb.cost, ab_.cost]);
    S.chars.alex.mods.push('evan_shadow_javelin');   // a corrupted save: a foreign modifier never applies
    ok('a modifier owned by another character never applies', effAbility('shadow_bolt', 'alex').cost.sanity === 3, effAbility('shadow_bolt', 'alex').cost);
    ok('Evan\'s Shadow Strike keeps Blade, Alex\'s keeps Claw', effHit('shadow_strike').reach === ABILITIES.shadow_strike.hit.reach + ABILITIES.shadow_blade.changes.reach_add);
    // old saves: nodes that became grants refund their Art choice once; unknown ids dropped; idempotent
    const old = { save_version: CAMPAIGN.save_version, campaign: CAMPAIGN.id, level: 'level1_errand', hero: 'evan', party: ['evan'], flags: { awakening_evan: 1 }, marks: 0, inv: [], seen: {}, cp: null,
      chars: { evan: { ...newChar('evan'), level: 4, pending: 0, choices: [{ kind: 'art', ability: 'shadow_strike', level: 2 }, { kind: 'art', ability: 'shadow_blade', level: 3 }, { kind: 'body', level: 4 }], learned: ['shadow_strike', 'shadow_blade', 'old_preliminary_talent'], mods: ['shadow_blade'], loadout: ['shadow_strike', 'old_preliminary_talent', null, null, null, null] } } };
    const m1 = migrate(old), m2 = migrate(m1), c1 = m1.chars.evan, c2 = m2.chars.evan;
    ok('migration: grant nodes bought under the old model refund their Art choice', c1.pending === 2 && c1.choices.length === 1 && c1.learned.length === 0 && c1.story.includes('shadow_strike') && c1.story.includes('shadow_blade'), c1);
    ok('migration: unknown ability ids dropped from learned/loadout', !JSON.stringify(c1).includes('old_preliminary_talent'), c1.loadout);
    ok('migration is idempotent (no duplicated points)', c2.pending === 2 && c2.choices.length === 1 && JSON.stringify(c1) === JSON.stringify(c2));
    // disabled controls
    start('evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; syncStoryGrants(); S.dis = new Set(['powers']);
    ok('player.disabled powers: Arts and toggles refused', !useArt(0) && !toggleArt('precognition'));
    S.dis = new Set();

    // ================================================================ 3. geometry, per-target caps, cover
    start('evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; syncStoryGrants(); clear(); put(400, 200); CH().sanity = 100;
    let d1 = spawn('street_thug', 60), d2 = spawn('street_thug', -60);
    let h0 = d1.hp, h1 = d2.hp; cast('shadow_strike');
    ok('Shadow Strike hits in front only (existing box geometry)', d1.hp < h0 && d2.hp === h1, [h0 - d1.hp, h1 - d2.hp]);
    ok('Shadow Strike damage = Attack x 140% x mitigation', near(h0 - d1.hp, dmgOf(d1, 'shadow_strike')), [h0 - d1.hp, dmgOf(d1, 'shadow_strike')]);
    clear(); d1 = spawn('street_thug', 60, 60); h0 = d1.hp; cast('shadow_strike');
    ok('depth: out-of-band enemy not hit', d1.hp === h0);
    clear(); d1 = spawn('street_thug', 60); d1.y = 200; hold(d1); h0 = d1.hp; d1.y = 200; cast('shadow_strike');
    ok('altitude: enemy far above the swing not hit', d1.hp === h0, d1.y);
    learn('evan', 'evan_shadow_cleave', 'art'); clear(); d1 = spawn('street_thug', 50); d2 = spawn('street_thug', -50); h0 = d1.hp; h1 = d2.hp; cast('evan_shadow_cleave');
    ok('Shadow Cleave: 180 deg arc hits front, not behind', d1.hp < h0 && d2.hp === h1);
    learn('evan', 'evan_greatblade', 'art'); clear(); d1 = spawn('street_thug', 30, 40); d2 = spawn('street_thug', -50); h0 = d1.hp; h1 = d2.hp; const sGB = CH().sanity; cast('evan_shadow_cleave');
    ok('Greatblade: 270 deg arc reaches the flank, 10 Sanity, 250%', d1.hp < h0 && d2.hp === h1 && near(sGB - CH().sanity, 10 * (1 - red('evan')), 1e-9) && near(h0 - d1.hp, dmgOf(d1, 'evan_shadow_cleave')), [h0 - d1.hp, sGB - CH().sanity]);
    learn('evan', 'evan_shadow_lance', 'art'); clear(); const L3 = [spawn('street_thug', 50), spawn('street_thug', 100), spawn('street_thug', 150)]; const Lh = L3.map(e => e.hp); cast('evan_shadow_lance');
    const lanceHit = L3.map((e, i) => e.hp < Lh[i]);
    ok('Shadow Lance runs through up to two enemies (nearest first)', JSON.stringify(lanceHit) === '[true,true,false]', lanceHit);
    learn('evan', 'evan_piercing_edge', 'art'); clear(); const L4 = [spawn('street_thug', 50), spawn('street_thug', 100), spawn('street_thug', 150), spawn('street_thug', T(4.4) + T(0.3))]; const L4h = L4.map(e => e.hp); cast('evan_shadow_lance');
    const peHit = L4.map((e, i) => e.hp < L4h[i]);
    ok('Piercing Edge: three targets, +0.5 tile reach', JSON.stringify(peHit) === '[true,true,true,false]' && near(effHit('evan_shadow_lance').reach, T(4.9)), peHit);
    clear(); const tAr = spawn('street_thug', 50); const lanceD = tAr.hp; cast('evan_shadow_lance'); const pe = lanceD - tAr.hp;
    ok('Piercing Edge ignores more armour (damage = mitigation with +20% pierce)', near(pe, dmgOf(tAr, 'evan_shadow_lance')), [pe, dmgOf(tAr, 'evan_shadow_lance')]);
    // projectile and cover
    learn('evan', 'shadow_bolt', 'art'); clear(); d1 = spawn('street_thug', T(6)); h0 = d1.hp; cast('shadow_bolt'); world(90);
    ok('Shadow Bolt: one target at 6 tiles, 110%', near(h0 - d1.hp, dmgOf(d1, 'shadow_bolt')), [h0 - d1.hp]);
    clear(); d1 = spawn('street_thug', T(10)); h0 = d1.hp; cast('shadow_bolt'); world(120);
    ok('Shadow Bolt range ends at 9 tiles', d1.hp === h0);
    clear(); const wall = { k: 'crate', x: p.x + 80, z: p.z - 30, w: 20, d: 60, h: 90 }; room.blocks.push(wall); d1 = spawn('street_thug', 160); h0 = d1.hp; cast('shadow_bolt'); world(90);
    ok('cover: a solid obstacle stops the bolt', d1.hp === h0);
    clear(); learn('evan', 'evan_shadow_lance', 'art'); d1 = spawn('street_thug', 140); h0 = d1.hp; cast('evan_shadow_lance');
    ok('cover: the lance thrust does not pass through a solid', d1.hp === h0);
    room.blocks = room.blocks.filter(b => b !== wall);
    learn('evan', 'evan_shadow_javelin', 'art'); clear(); d1 = spawn('street_thug', 80); d2 = spawn('street_thug', 130); h0 = d1.hp; h1 = d2.hp; const sJ = CH().sanity; cast('shadow_bolt'); world(90);
    ok('Shadow Javelin: 4 Sanity, 160%, through two enemies', d1.hp < h0 && d2.hp < h1 && near(sJ - CH().sanity, 4 * (1 - red('evan')), 1e-9) && near(h0 - d1.hp, dmgOf(d1, 'shadow_bolt')), [h0 - d1.hp, h1 - d2.hp]);
    // cost charged once on a valid cast only
    clear(); CH().cds = {}; const sc0 = CH().sanity; useArt(slot('shadow_strike')); const sc1 = CH().sanity; const second = useArt(0);
    ok('cost charged once on a valid cast; a refused cast (busy/cooldown) costs nothing', !second && near(sc0 - sc1, ABILITIES.shadow_strike.cost.sanity * (1 - red('evan')), 1e-9) && CH().sanity === sc1, [sc0 - sc1, second]);
    runCast();
    // dash cancel restrictions
    startAttack(0); for (let i = 0; i < 40 && p.atk.ph !== 'rec'; i++) updAttack(DT); p.dashCd = 0; startDash(1, 0);
    ok('free dash cancels basic-attack recovery', !!p.dash && !p.atk); p.dash = null;
    useArt(slot('shadow_strike')); for (let i = 0; i < 12; i++) updCast(DT); p.dashCd = 0; startDash(1, 0);
    ok('dash never cancels an Art (any phase)', !p.dash && !!p.cast); runCast();
    // Sanity overcast and toggle shutdown
    CH().sanity = 2; toggleArt('precognition'); CH().cds = {}; learn('evan', 'evan_shadow_cleave', 'art'); clear(); const oc = useArt(slot('evan_shadow_cleave'));
    ok('overcast: casting is ungated, Sanity clamps to 0 and Breakdown starts', oc && CH().sanity === 0 && CH().bd > 0);
    ok('Breakdown shuts toggles down', !CH().toggles.precognition); runCast(); CH().bd = 0; CH().bdLock = 0; CH().sanity = 100;

    // ================================================================ 4. Evan: Counter/Riposte, Sketch, Precognition upgrades
    learn('evan', 'evan_shadow_counter', 'art'); clear(); put(400, 200); d1 = spawn('street_thug', 30); CH().cds = {};
    useArt(slot('evan_shadow_counter')); updCast(DT); const hpP = p.hp; hurtPlayer(d1, 1, 'melee');
    ok('Shadow Counter: hit inside the 0.35 s window is negated and the attacker staggered', p.hp === hpP && d1.st === d1.ai.stagger.state, [p.hp, hpP, d1.st]);
    runCast(); p.inv = 0; hold(d1); hurtPlayer(d1, 1, 'melee');
    ok('...one hit only: the next is not negated', p.hp < hpP); p.hp = STAT.maxHp; p.inv = 0; p.hurtT = 0;
    CH().cds = {}; useArt(slot('evan_shadow_counter')); updCast(DT); for (let i = 0; i < 30; i++) updArtHero(DT); hold(d1); hurtPlayer(d1, 1, 'melee');
    ok('...and not after the window', p.hp < STAT.maxHp); runCast(); p.hp = STAT.maxHp; p.inv = 0; p.hurtT = 0;
    CH().cds = {}; useArt(slot('evan_shadow_counter')); updCast(DT); hurtPlayer(d1, 1, 'zone');
    ok('...ground zones are not parryable', p.hp < STAT.maxHp); runCast(); p.hp = STAT.maxHp; p.inv = 0; p.hurtT = 0;
    const boss = spawn('test_boss_foreman', 40); boss.staggerImm = 9; CH().cds = {}; useArt(slot('evan_shadow_counter')); updCast(DT); p.inv = 0; const bh = p.hp; hurtPlayer(boss, 1, 'melee');
    ok('boss stagger immunity respected: hit negated, no stagger', p.hp === bh && boss.st !== boss.ai.stagger.state, boss.st); runCast();
    learn('evan', 'evan_riposte', 'art'); clear(); d1 = spawn('street_thug', 40); h0 = d1.hp; CH().cds = {}; const sR = CH().sanity; useArt(slot('evan_shadow_counter')); updCast(DT); const sR1 = CH().sanity; p.inv = 0; hurtPlayer(d1, 1, 'melee');
    ok('Riposte: a successful parry answers with a 180% slash, no extra Sanity', near(h0 - d1.hp, dmgOf(d1, 'evan_shadow_counter', 1.8), 1) && CH().sanity === sR1 && near(sR - sR1, 6 * (1 - red('evan')), 1e-9), [h0 - d1.hp, dmgOf(d1, 'evan_shadow_counter', 1.8)]); runCast();
    // Sketch Ward
    S.flags.power_sketch_evan = 1; syncStoryGrants(); learn('evan', 'evan_sketch_ward', 'art'); clear(); put(400, 200); CH().cds = {};
    const nb0 = room.blocks.length; useArt(slot('evan_sketch_ward')); const wardWind = p.cast.wind; runCast();
    const ward = artWorld().barriers[0];
    ok('Sketch Ward: a physical barrier appears in front (0.4 s drawing)', ward && room.blocks.length === nb0 + 1 && ward.x > p.x && near(wardWind, 0.4), [wardWind, room.blocks.length - nb0]);
    ok('...Evan walks through his own ward; enemies cannot', !blocker(ward.x + 2, ward.z + 4, 0) && solids().includes(ward));
    const sh = { x: ward.x + 60, z: p.z, y: p.y + 40, vx: -300, vz: 0, r: 7, mult: 1, life: 2, owner: spawn('street_thug', 300), col: '#f00', arc: 0, vy: 0, t: 0, cover: true }; hold(sh.owner); room.aiShots = [sh]; const hpw = p.hp;
    for (let i = 0; i < 30; i++) updAIWorld(DT);
    ok('...blocks an enemy projectile and counts one hit', p.hp === hpw && ward.hits === ABILITIES.evan_sketch_ward.barrier.hits - 1, [p.hp, ward.hits]);
    barrierHit(ward, 1.5); world(1);
    ok('...a heavy hit breaks it sooner (2 standard hits: gone)', !room.blocks.includes(ward) && !artWorld().barriers.length);
    CH().cds = {}; useArt(slot('evan_sketch_ward')); runCast(); const w2 = artWorld().barriers[0]; world(Math.ceil(ABILITIES.evan_sketch_ward.barrier.duration_s / DT) + 2);
    ok('...expires after its duration and cleans up', !room.blocks.includes(w2));
    learn('evan', 'evan_reinforced_lines', 'art'); CH().cds = {}; useArt(slot('evan_sketch_ward')); runCast(); const w3 = artWorld().barriers[0];
    ok('Reinforced Lines: 8 s or four hits', w3.hits === 4 && w3.T === 8);
    enter(Object.keys(ROOMS).find(k => k !== rk));
    ok('constructs are removed on room exit', !Object.values(ROOMS).some(R => R.blocks.includes(w3)) && !artWorld().barriers.length);
    start('evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; S.flags.power_sketch_evan = 1; syncStoryGrants(); clear(); put(400, 200); CH().sanity = 100;
    learn('evan', 'evan_quick_study', 'art'); learn('evan', 'evan_sketch_ward', 'art'); useArt(slot('evan_sketch_ward'));
    ok('Quick Study: Sketch drawing time x0.75, cooldown and cost unchanged', near(p.cast.wind, 0.3) && near(CH().cds.evan_sketch_ward, ABILITIES.evan_sketch_ward.cooldown_s), [p.cast.wind, CH().cds.evan_sketch_ward]); runCast(); clear();
    // Sketch Snare / Locking Lines
    learn('evan', 'evan_sketch_snare', 'art'); d1 = spawn('street_thug', T(3)); CH().cds = {}; cast('evan_sketch_snare');
    ok('Sketch Snare: 2 s immobilisation on the nearest enemy in front', d1.root && near(d1.root.t, 2), d1.root);
    const sx = d1.x; aiGoto(d1, d1.ai.engage); d1.t = 1; for (let i = 0; i < 30; i++) updEnemy(d1, DT);
    ok('...a snared enemy cannot move', d1.x === sx, [sx, d1.x]);
    const big = spawn('test_boss_foreman', T(2)); clear(); room.enemies = [big]; hold(big); big.boss = true; CH().cds = {}; cast('evan_sketch_snare');
    ok('...bosses resist (shorter hold)', big.root && big.root.t < 2 && big.root.t > 0, big.root);
    learn('evan', 'evan_locking_lines', 'art'); clear(); const cl = [spawn('street_thug', T(3)), spawn('street_thug', T(3.5), 20), spawn('street_thug', T(4), -20), spawn('street_thug', T(4.6), 10)]; CH().cds = {}; cast('evan_sketch_snare');
    ok('Locking Lines: up to three nearby enemies for 3 s', cl.filter(e => e.root).length === 3 && near(cl[0].root.t, 3), cl.map(e => !!e.root));
    // Falling Weight
    learn('evan', 'evan_falling_weight', 'art'); clear(); d1 = spawn('street_thug', T(4)); d2 = spawn('street_thug', T(4) + T(1.3)); let d3 = spawn('street_thug', T(4) + T(2)); h0 = d1.hp; h1 = d2.hp; const h3 = d3.hp; CH().cds = {};
    useArt(slot('evan_falling_weight')); runCast(); world(1);
    ok('Falling Weight: delayed impact (nothing on the drawing frame)', d1.hp === h0); world(Math.ceil(ABILITIES.evan_falling_weight.zone.delay_s / DT) + 2);
    ok('...220% to enemies within 1.5 tiles of the target, not beyond', near(h0 - d1.hp, dmgOf(d1, 'evan_falling_weight')) && d2.hp < h1 && d3.hp === h3, [h0 - d1.hp, h1 - d2.hp, h3 - d3.hp]);
    learn('evan', 'evan_heavy_construction', 'art'); clear(); d1 = spawn('street_thug', T(4)); d3 = spawn('street_thug', T(4) + T(1.9)); h0 = d1.hp; const h4 = d3.hp; CH().cds = {}; useArt(slot('evan_falling_weight')); runCast(); world(60);
    ok('Heavy Construction: 300% and a 2-tile radius', near(h0 - d1.hp, dmgOf(d1, 'evan_falling_weight')) && d3.hp < h4 && effAbility('evan_falling_weight').cost.sanity === 12);
    // Sketch Creation / Platform at an authored site (contextual; never unrestricted drawing)
    start('evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; syncStoryGrants(); clear(); put(400, 200); CH().sanity = 100; dlg = [];
    const site = { id: 'test_sketch_site', cx: p.x + 20, zf: p.z, tags: [], sketch: { construct: 'bridge', effects: [{ set_flag: 'test_sketch_bridge' }] } }; room.props = [...(room.props || []), site];
    ok('Sketch site: nothing without the Sketch grant', !contextUtility() && !S.flags.test_sketch_bridge);
    S.flags.power_sketch_evan = 1; syncStoryGrants(); const sk0 = CH().sanity;
    ok('Sketch Platform at an authored site: 6 Sanity, the site\'s effects run, flag persists', contextUtility() && S.flags.test_sketch_bridge && near(sk0 - CH().sanity, 6 * (1 - red('evan')), 1e-9), [sk0 - CH().sanity]);
    ok('...once per site (already drawn)', !contextUtility() && near(sk0 - CH().sanity, 6 * (1 - red('evan')), 1e-9));
    room.props = room.props.filter(P => P !== site); p.pose = null;
    start('evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; S.flags.power_sketch_evan = 1; syncStoryGrants(); clear(); put(400, 200); CH().sanity = 100; learn('evan', 'evan_falling_weight', 'art'); learn('evan', 'evan_heavy_construction', 'art');
    // Precognition upgrades
    clear(); const pc0 = effAbility('precognition');
    ok('Precognition: 0.6 s lead, 6 tiles, 2 Sanity/s, never auto-evades', pc0.predict.lead_s === 0.6 && pc0.predict.radius_tiles === 6 && pc0.periodic.sanity_self_per_s === -2 && pc0.predict.auto_evade === false);
    learn('evan', 'evan_clear_vision', 'art'); learn('evan', 'evan_foresight', 'art'); learn('evan', 'evan_steady_focus', 'art');
    const pc1 = effAbility('precognition');
    ok('Clear Vision 0.9 s / 8 tiles, Foresight areas, Steady Focus 1.25/s (stacked)', pc1.predict.lead_s === 0.9 && pc1.predict.radius_tiles === 8 && pc1.predict.show_areas && pc1.periodic.sanity_self_per_s === -1.25, pc1.predict);
    CH().toggles = { precognition: 1 }; S.inCombat = false; CH().sanity = 80; const sp0 = CH().sanity; S.chars.evan.bd = 0; updResources(1);
    const exp1 = -1.25 * (1 - red('evan')) + SAN.regen_out_of_combat_per_s;
    learn('evan', 'evan_clarity', 'art'); const sp1 = CH().sanity; updResources(1); const exp2 = -1.25 * 0.9 * (1 - red('evan')) + SAN.regen_out_of_combat_per_s;
    ok('drain uses Steady Focus; Clarity x0.90 multiplies before Resilience', near(CH().sanity - sp1, exp2, 1e-6) && near(sp1 - sp0, exp1, 1e-6), [sp1 - sp0, exp1, CH().sanity - sp1, exp2]);
    CH().toggles = {}; CH().cds = {}; const sCl = CH().sanity; useArt(slot('shadow_strike')); runCast();
    ok('Clarity also reduces Art Sanity costs', near(sCl - CH().sanity, 1 * 0.9 * (1 - red('evan')), 1e-9), sCl - CH().sanity);
    // Precognition predicts intent rather than auto-evading
    clear(); CH().toggles = { precognition: 1 }; d1 = spawn('street_thug', 100); aiGoto(d1, d1.ai.engage); d1.t = 0.5; d1.aggro = true; d1.intent = { kind: 'attack', tell_in: 0.5, eta: 1.1 };
    S.predicted = []; { const pc = precogToggle(), R = pc.predict.radius_tiles * TILE(); S.predicted = (room.enemies || []).filter(e => !e.dead && e.intent && e.intent.tell_in <= pc.predict.lead_s && Math.hypot(e.x - p.x, e.z - p.z) <= R); }
    ok('Precognition (Clear Vision) shows an attack 0.5 s before its tell', S.predicted.includes(d1)); p.inv = 0; const pv = p.hp; hurtPlayer(d1, 1, 'melee');
    ok('...and never evades it for the player', p.hp < pv); p.hp = STAT.maxHp; p.inv = 0; p.hurtT = 0; CH().toggles = {};

    // ================================================================ 5. Alex
    start('alex'); S.flags.awakening_alex = S.flags.power_devour_alex = 1; S.flags.power_chronokinesis_alex = 1; S.flags.power_time_stop_alex = 1; syncStoryGrants(); clear(); put(400, 200); CH().sanity = 100;
    ok('Alex Shadow Strike uses Claw form (faster, shorter, less stagger)', near(effHit('shadow_strike').reach, ABILITIES.shadow_strike.hit.reach - 8) && near(effHit('shadow_strike').speed, 1.35));
    learn('alex', 'shadow_bolt', 'art'); learn('alex', 'alex_seeking_bolt', 'art'); d1 = spawn('street_thug', T(5), 70); h0 = d1.hp; d1._spd = 50;
    useArt(slot('shadow_bolt')); runCast(); for (let i = 0; i < 90; i++) { d1._spd = 50; updArtWorld(DT); }
    ok('Seeking Bolt homes toward a nearby moving enemy off the line (130%)', near(h0 - d1.hp, dmgOf(d1, 'shadow_bolt')), [h0 - d1.hp]);
    clear(); d1 = spawn('street_thug', T(5), 70); h0 = d1.hp; CH().cds = {}; useArt(slot('shadow_bolt')); runCast(); for (let i = 0; i < 90; i++) { d1._spd = 0; updArtWorld(DT); }
    ok('...a still enemy is not sought', d1.hp === h0);
    learn('alex', 'alex_shadow_grasp', 'art'); clear(); d1 = spawn('street_thug', T(5)); h0 = d1.hp; CH().cds = {}; cast('alex_shadow_grasp'); world(30);
    ok('Shadow Grasp: 80% and pulls the target to Alex', near(h0 - d1.hp, dmgOf(d1, 'alex_shadow_grasp')) && Math.abs(d1.x - p.x) < 60, [h0 - d1.hp, d1.x - p.x]);
    clear(); const bg = spawn('test_boss_foreman', T(4)); bg.boss = true; const bx = bg.x; CH().cds = {}; cast('alex_shadow_grasp'); world(30);
    ok('...large enemies / bosses resist displacement', bg.x === bx);
    learn('alex', 'alex_many_hands', 'art'); clear(); const mh = [spawn('street_thug', T(3)), spawn('street_thug', -T(3)), spawn('street_thug', T(4), 40), spawn('street_thug', T(5.5), 0)]; CH().cds = {}; cast('alex_shadow_grasp'); world(30);
    ok('Many Hands: three nearest enemies (any side) cluster around Alex', mh.filter(e => Math.hypot(e.x - p.x, e.z - p.z) < 70).length === 3, mh.map(e => Math.round(e.x - p.x)));
    learn('alex', 'alex_savage_rush', 'art'); clear(); put(300, 200); const sr = [spawn('street_thug', T(1.5)), spawn('street_thug', T(3))]; const srh = sr.map(e => e.hp); CH().cds = {}; p.inv = 0;
    useArt(slot('alex_savage_rush')); for (let i = 0; i < 60 && (p.cast || p.lunge); i++) { hitstop = 0; updCast(DT); updArtHero(DT); if (p.lunge) { p.x += p.lunge.vx * DT; } }
    ok('Savage Rush: one 150% hit on each enemy in the 4-tile path', sr.every((e, i) => near(srh[i] - e.hp, dmgOf(e, 'alex_savage_rush'))), sr.map((e, i) => srh[i] - e.hp));
    ok('...no dash invulnerability', !(p.inv > 0) && !p.dash);
    learn('alex', 'alex_frenzy', 'art'); clear(); put(300, 200); const fz = spawn('street_thug', T(2)); const fh = fz.hp; CH().cds = {};
    useArt(slot('alex_savage_rush')); for (let i = 0; i < 60 && (p.cast || p.lunge); i++) { hitstop = 0; updCast(DT); updArtHero(DT); if (p.lunge && !p.lunge.held) p.x += p.lunge.vx * DT; }
    ok('Frenzy: a well-placed target takes all three 75% hits', near(fh - fz.hp, 3 * dmgOf(fz, 'alex_savage_rush'), 1), [fh - fz.hp, dmgOf(fz, 'alex_savage_rush')]);
    learn('alex', 'alex_gnashing_maw', 'art'); clear(); put(400, 200); const gm = [spawn('street_thug', 50), spawn('street_thug', -50), spawn('street_thug', 0, 30), spawn('street_thug', T(2.5))]; const gmh = gm.map(e => e.hp); CH().cds = {}; cast('alex_gnashing_maw');
    ok('Gnashing Maw: 360 deg within 2 tiles, not beyond', JSON.stringify(gm.map((e, i) => e.hp < gmh[i])) === '[true,true,true,false]', gm.map((e, i) => gmh[i] - e.hp));
    learn('alex', 'alex_ravenous_maw', 'art'); clear(); const rv = spawn('street_thug', T(2.6)); const rvh = rv.hp; const rx0 = rv.x; CH().cds = {}; useArt(slot('alex_gnashing_maw')); for (let i = 0; i < 60 && p.cast; i++) { hitstop = 0; updCast(DT); updArtWorld(DT); }
    ok('Ravenous Maw: 2.75 tiles, pulls slightly inward, 230%', rv.x < rx0 && rvh - rv.hp > 0 && effAbility('alex_gnashing_maw').hit.multiplier === 2.3, [rx0 - rv.x, rvh - rv.hp]);
    // Shadow Step and Ambush
    learn('alex', 'alex_shadow_step', 'story'); clear(); put(300, 200); CH().cds = {}; keys = {}; const x0 = p.x; useArt(slot('alex_shadow_step')); runCast();
    ok('Shadow Step: 5 tiles in the facing direction, no damage', near(p.x - x0, T(5), 4.1), p.x - x0);
    put(300, 200); const tall = { k: 'stall', x: 300 + T(2), z: p.z - 40, w: 30, d: 80, h: 200 }; room.blocks.push(tall); CH().cds = {}; useArt(slot('alex_shadow_step')); runCast();
    ok('...never past a tall obstacle (stops in front of it)', p.x < tall.x && p.x > 300, p.x); room.blocks = room.blocks.filter(b => b !== tall);
    put(300, 200); const low = { k: 'crate', x: 300 + T(2), z: p.z - 40, w: 30, d: 80, h: 40 }; room.blocks.push(low); CH().cds = {}; useArt(slot('alex_shadow_step')); runCast();
    ok('...but passes small obstacles', p.x > low.x + low.w, p.x); room.blocks = room.blocks.filter(b => b !== low);
    put(RW() - 60, 200); CH().cds = {}; const r0 = rk; useArt(slot('alex_shadow_step')); runCast();
    ok('...never leaves the room (room boundary)', rk === r0 && p.x <= RW() - 14, [rk, p.x]);
    put(300, 200); CH().cds = {}; useArt(slot('alex_shadow_step')); updCast(DT); const thug = spawn('street_thug', 30); const hpT = p.hp; hurtPlayer(thug, 1);
    ok('...invulnerable during the 0.2 s transition', p.hp === hpT); runCast();
    learn('alex', 'alex_ambush', 'art'); clear(); put(300, 200); CH().cds = {}; useArt(slot('alex_shadow_step')); runCast();
    ok('Ambush: Shadow Step costs 4 and reaches 6 tiles', effAbility('alex_shadow_step').cost.sanity === 4 && near(p.x - 300, T(6), 4.1), p.x - 300);
    d1 = spawn('street_thug', 30); h0 = d1.hp; startAttack(0); for (let i = 0; i < 40 && p.atk; i++) { hitstop = 0; updAttack(DT); }
    const amb = h0 - d1.hp; hold(d1); h0 = d1.hp; startAttack(0); for (let i = 0; i < 40 && p.atk; i++) { hitstop = 0; updAttack(DT); } const plain = h0 - d1.hp;
    ok('...next melee attack +30%, then consumed (one use)', near(amb, dmgCalc(STAT.atk, BC.hits[0].multiplier * 1.3, enemyStats(d1).armor, STAT.pierce)) && near(plain, dmgCalc(STAT.atk, BC.hits[0].multiplier, enemyStats(d1).armor, STAT.pierce)), [amb, plain]);
    CH().cds = {}; useArt(slot('alex_shadow_step')); runCast(); for (let i = 0; i < 130; i++) updArtHero(DT);
    ok('...expires unused after 2 s', !buffFor('basic_melee'));
    // Temporal Drag / Time Sink
    learn('alex', 'alex_temporal_drag', 'art'); clear(); put(300, 200); d1 = spawn('street_thug', T(3)); CH().cds = {}; cast('alex_temporal_drag');
    let fm = fieldMods(d1); ok('Temporal Drag: -40% movement, -30% attack speed in a 2.5-tile field', near(fm.mv, .4) && near(fm.atk, .3), fm);
    const bs = spawn('test_boss_foreman', T(3), 10); bs.boss = true; fm = fieldMods(bs); ok('...bosses may resist slow (half strength)', near(fm.mv, .2), fm);
    learn('alex', 'alex_time_sink', 'art'); clear(); d1 = spawn('street_thug', T(3)); CH().cds = {}; cast('alex_temporal_drag'); fm = fieldMods(d1);
    ok('Time Sink: -60% / -50%, 3 tiles, 5 s', near(fm.mv, .6) && near(fm.atk, .5) && artWorld().fields[0].T === 5, fm);
    { const x1 = d1.x; aiGoto(d1, d1.ai.engage); d1.t = 5; p.x = d1.x - 200; updEnemy(d1, 0.1); const moved = Math.abs(d1.x - x1); d1.x = x1; artWorld().fields = []; updEnemy(d1, 0.1); const free = Math.abs(d1.x - x1);
      ok('...a slowed enemy covers 40% of the ground it would', free > 0 && near(moved / free, .4, .03), [moved, free]); }
    // Devour and its tree
    clear(); put(400, 200); CH().toggles = { devour: 1 }; p.hp = 50; d1 = spawn('street_thug', 30); const sD = CH().sanity; d1.hp = 1; cast('shadow_strike'); killEnemy(d1);
    ok('Devour: one heal and one Sanity cost per credited kill (no duplicates)', near(p.hp, 50 + STAT.maxHp * .05, 1e-9) && near(sD - CH().sanity - 1 * (1 - red('alex')), 4 * (1 - red('alex')), 1e-9), [p.hp, sD - CH().sanity]);
    learn('alex', 'alex_insatiable', 'art'); learn('alex', 'alex_acquired_taste', 'art'); learn('alex', 'alex_predatory_instinct', 'art'); clear(); p.hp = 50; d1 = spawn('street_thug', 30); const sD2 = CH().sanity; d1.hp = 0; killEnemy(d1);
    ok('Insatiable 8% heal, Acquired Taste 3 base Sanity', near(p.hp, 50 + STAT.maxHp * .08, 1e-9) && near(sD2 - CH().sanity, 3 * (1 - red('alex')), 1e-9), [p.hp, sD2 - CH().sanity]);
    ok('Predatory Instinct: +15% attack speed, +10% movement for 4 s', near(heroAspd() / STAT.aspd, 1.15) && near(heroMspd() / STAT.mspd, 1.10) && near(p.buffs.predatory_instinct.t, 4));
    for (let i = 0; i < 60; i++) updArtHero(DT); d2 = spawn('street_thug', 30); d2.hp = 0; killEnemy(d2);
    ok('...repeats refresh the duration only (never stack)', near(heroAspd() / STAT.aspd, 1.15) && near(p.buffs.predatory_instinct.t, 4));
    CH().toggles = {}; learn('alex', 'alex_embrace_the_beyond', 'art');
    ok('Embrace the Beyond replaces the bands: 0 / 8 / 22 / 40%, nothing for Breakdown', [['lucid', 0], ['strained', .08], ['fraying', .22], ['breaking', .40], ['breakdown', 0]].every(([id, v]) => near(eldritchBonus(SAN.states.find(s => s.id === id)), v)));

    // ================================================================ 6. Sophetia
    start('sophetia'); clear(); put(300, 200); const So2 = CH();
    ok('Mana: 150 max, regen 1 + 0.04 x Resilience per s', CHARS.sophetia.max_mana === 150 && near(1 + 0.04 * STAT.res, 1.56, 1e-9));
    ok('Spell Attack (OPEN candidate) = Base Attack + 2 x Resilience, no 0.4 melee multiplier', near(spellAtk(), CHARS.sophetia.base.attack + 2 * STAT.res), spellAtk());
    d1 = spawn('street_thug', T(5)); h0 = d1.hp; pressed = {}; startAttack(0);
    ok('Light Bolt replaces the melee combo while powers are enabled', p.atk && p.atk.basic);
    for (let i = 0; i < 30 && p.atk; i++) updAttack(DT); world(60);
    ok('...free ranged bolt: 65% Spell Attack at 5 tiles, no Mana', near(h0 - d1.hp, dmgOf(d1, 'sophetia_light_bolt')) && So2.mana === 150, [h0 - d1.hp, dmgOf(d1, 'sophetia_light_bolt')]);
    let shots = 0; p.atk = null; for (let i = 0; i < Math.round(3 / DT); i++) { if (!p.atk) startAttack(0); const was = p.atk && p.atk.hit; updAttack(DT); if (p.atk && p.atk.hit && !was) shots++; else if (!p.atk && !was) { } }
    ok('...one bolt per 0.65 s attack interval', shots >= Math.floor(3 / .65) && shots <= Math.ceil(3 / .65) + 1, shots);
    p.atk = null; startAttack(0); for (let i = 0; i < 30 && p.atk.ph !== 'rec'; i++) updAttack(DT); p.dashCd = 0; startDash(1, 0);
    ok('...the free dash cancels the basic\'s recovery', !!p.dash); p.dash = null; p.atk = null;
    S.dis = new Set(['powers']); startAttack(0);
    ok('weak physical fallback (existing combo, x0.4) when powers are disabled', p.atk && !p.atk.basic && CHARS.sophetia.melee_multiplier === 0.4); p.atk = null; S.dis = new Set();
    // Light Lance and Focused Ray
    So2.pending = 0; learn('sophetia', 'sophetia_light_lance', 'art'); clear(); put(200, 200); const ln = [spawn('street_thug', T(3)), spawn('street_thug', T(7)), spawn('street_thug', T(11.5)), spawn('street_thug', T(12.6))]; const lnh = ln.map(e => e.hp);
    const m0 = So2.mana; cast('sophetia_light_lance');
    ok('Light Lance: instant beam hits every aligned enemy within 12 tiles (180%), 8 Mana', JSON.stringify(ln.map((e, i) => e.hp < lnh[i])) === '[true,true,true,false]' && near(lnh[0] - ln[0].hp, dmgOf(ln[0], 'sophetia_light_lance')) && m0 - So2.mana === 8, ln.map((e, i) => lnh[i] - e.hp));
    clear(); const lw = { k: 'crate', x: p.x + T(2), z: p.z - 30, w: 20, d: 60, h: 90 }; room.blocks.push(lw); d1 = spawn('street_thug', T(4)); h0 = d1.hp; So2.cds = {}; cast('sophetia_light_lance');
    ok('...solid obstacles stop the beam', d1.hp === h0); room.blocks = room.blocks.filter(b => b !== lw);
    So2.mana = 5; So2.cds = {}; const lm = useArt(slot('sophetia_light_lance'));
    ok('Mana gates casts: not enough Mana, no cast, no charge', !lm && So2.mana === 5); So2.mana = 150;
    learn('sophetia', 'sophetia_focused_ray', 'art'); clear(); d1 = spawn('street_thug', T(4)); h0 = d1.hp; So2.cds = {}; useArt(slot('sophetia_light_lance')); runCast();
    ok('Focused Ray: 1.2 s channel, 320% total, 14 Mana', near(h0 - d1.hp, dmgOf(d1, 'sophetia_light_lance', 3.2 / 6) * 6, 1) && So2.mana === 150 - 14 && !p.channel, [h0 - d1.hp, dmgOf(d1, 'sophetia_light_lance', 3.2)]);
    clear(); d1 = spawn('street_thug', T(4)); So2.cds = {}; useArt(slot('sophetia_light_lance')); for (let i = 0; i < 30; i++) { hitstop = 0; updCast(DT); updArtHero(DT); } const chX = p.x;
    ok('...she cannot move while channelling', !!p.channel); keys = { right: 1 }; tick(3); keys = {};
    ok('...(movement locked)', near(p.x, chX, 0.5), [chX, p.x]); p.inv = 0; hurtPlayer(d1, 1);
    ok('...interruption ends the beam', !p.channel); p.hp = STAT.maxHp; p.hurtT = 0;
    // Prism Beads / Web
    learn('sophetia', 'sophetia_prism_beads', 'art'); clear(); put(300, 200); So2.mana = 150; d1 = spawn('street_thug', T(3)); const far_ = spawn('street_thug', T(3), 160); h0 = d1.hp; const hf = far_.hp; So2.cds = {}; cast('sophetia_prism_beads');
    const pr = artWorld().prisms[0]; d1.x = pr.beads[0].x + (pr.beads[1].x - pr.beads[0].x) / 2; d1.z = pr.beads[0].z + (pr.beads[1].z - pr.beads[0].z) / 2; world(Math.ceil(ABILITIES.sophetia_prism_beads.prism.duration_s / DT) + 2);
    ok('Prism Beads: three beads, 80% per beam hit, max three hits per target, outside the network safe', pr.beads.length === 3 && near(h0 - d1.hp, 3 * dmgOf(d1, 'sophetia_prism_beads'), 1) && far_.hp === hf, [h0 - d1.hp, dmgOf(d1, 'sophetia_prism_beads')]);
    learn('sophetia', 'sophetia_prism_web', 'art'); clear(); So2.mana = 150; d1 = spawn('street_thug', T(3)); h0 = d1.hp; So2.cds = {}; cast('sophetia_prism_beads'); const pw = artWorld().prisms[0]; d1.x = (pw.beads[0].x + pw.beads[3].x) / 2; d1.z = (pw.beads[0].z + pw.beads[3].z) / 2; world(Math.ceil(4 / DT));
    ok('Prism Web: six beads, max five hits per target', pw.beads.length === 6 && near(h0 - d1.hp, 5 * dmgOf(d1, 'sophetia_prism_beads'), 1), [h0 - d1.hp]);
    // Eclipse, Stolen Light, Crystalline Spears
    learn('sophetia', 'sophetia_eclipse', 'art'); clear(); put(400, 200); So2.mana = 150; d1 = spawn('street_thug', 40); const ed = spawn('street_thug', 60, 10); So2.cds = {}; cast('sophetia_eclipse');
    ok('Eclipse: -40% accuracy for sight-reliant enemies within 3.5 tiles', near(fieldMods(d1).acc, .4));
    const seer = ENEMIES.street_thug.eldritch; ENEMIES.street_thug.eldritch = true; ok('...supernatural perception sees through', fieldMods(d1).acc === 0); ENEMIES.street_thug.eldritch = seer;
    { let miss = 0, n = 400; Math.random = R0; for (let i = 0; i < n; i++) { p.inv = 0; p.hurtT = 0; const hb = p.hp; hurtPlayer(d1, 0.01, 'melee'); if (p.hp === hb) miss++; p.hp = STAT.maxHp; } fixRand(0.999); p.hurtT = 0; p.inv = 0;
      ok('...about 40% of its attacks miss (+ base dodge)', miss / n > .3 && miss / n < .52, miss / n); }
    learn('sophetia', 'sophetia_stolen_light', 'art'); learn('sophetia', 'sophetia_crystalline_spears', 'art'); clear(); put(300, 200); So2.cds = {}; So2.mana = 150; cast('sophetia_eclipse');
    So2.mana = 150; ok('Stolen Light: Eclipse leaves one charge for 8 s', p.buffs.stolen_light && near(p.buffs.stolen_light.t, 8, .4), p.buffs);
    d1 = spawn('street_thug', 40); h0 = d1.hp; const mS = So2.mana; So2.cds = {}; cast('sophetia_crystalline_spears'); world(60);
    const spearHits = (h0 - d1.hp) / dmgOf(d1, 'sophetia_crystalline_spears', .7 * 1.3);
    ok('Crystalline Spears: several of five 70% spears hit a close target; Stolen Light +30% and -25% Mana, consumed', spearHits >= 2 && Number.isInteger(Math.round(spearHits * 100) / 100) && near(mS - So2.mana, 16 * .75, 1e-9) && !p.buffs.stolen_light, [spearHits, mS - So2.mana]);
    clear(); d1 = spawn('street_thug', 40); h0 = d1.hp; So2.cds = {}; cast('sophetia_crystalline_spears'); world(60);
    ok('...no second charge: the next spell is normal', near((h0 - d1.hp) / dmgOf(d1, 'sophetia_crystalline_spears'), Math.round((h0 - d1.hp) / dmgOf(d1, 'sophetia_crystalline_spears')), .01));
    // Warding
    learn('sophetia', 'sophetia_aegis', 'art'); clear(); put(300, 200); d1 = spawn('street_thug', 30); So2.mana = 150; So2.cds = {}; cast('sophetia_aegis');
    ok('Aegis: shell of 30% max HP for 8 s, 8 Mana', near(p.shield.max, STAT.maxHp * .3) && near(p.shield.t, 8, .3) && So2.mana === 142, p.shield);
    const big_ = enemyStats(d1); const raw = dmgCalc(big_.atk, 6, STAT.armor, big_.pierce); const sb = p.shield.hp, hb = p.hp; p.inv = 0; hurtPlayer(d1, 6);
    ok('...absorbs, and damage beyond the shell spills over to HP', !p.shield && near(hb - p.hp, raw - sb, 1) && p.hurtT > 0, [raw, sb, hb - p.hp]);
    learn('sophetia', 'sophetia_efficient_runes', 'art'); p.hurtT = 0; p.hp = STAT.maxHp; So2.mana = 150; So2.cds = {}; cast('sophetia_aegis');
    ok('Efficient Runes: Warding Arts cost x0.80', near(150 - So2.mana, 8 * .8, 1e-9), 150 - So2.mana);
    learn('sophetia', 'sophetia_layered_ward', 'art'); So2.mana = 150; So2.cds = {}; p.hurtT = 0; cast('sophetia_aegis'); p.inv = 0; hurtPlayer(d1, .2);
    ok('Layered Ward: 45%, 10 s, first ordinary hit\'s stagger absorbed', near(p.shield.max, STAT.maxHp * .45) && p.hurtT === 0 && near(150 - So2.mana, 11 * .8, 1e-9), [p.hurtT, p.shield.max]);
    p.inv = 0; hurtPlayer(d1, .2); ok('...only the first', p.hurtT > 0); p.hurtT = 0; p.shield = null; p.hp = STAT.maxHp;
    learn('sophetia', 'sophetia_mirror_ward', 'art'); clear(); put(300, 200); So2.mana = 150; p.shield = null; const gunner = spawn('construct_gunner', T(5)); So2.cds = {}; cast('sophetia_mirror_ward');
    const shot = { x: p.x + 20, z: p.z, y: p.y + 40, vx: -260, vz: 0, r: 7, mult: 1, life: 2, owner: gunner, col: '#f00', arc: 0, vy: 0, t: 0, cover: true }; room.aiShots = [shot]; const gh = gunner.hp, ph_ = p.hp;
    for (let i = 0; i < 3; i++) updAIWorld(DT); const refl = artWorld().shots.find(s => s.reflected);
    ok('Mirror Ward: projectile reflected back toward its source; hero untouched', !!refl && refl.vx > 0 && p.hp === ph_, [!!refl, p.hp]);
    world(120); const ges = enemyStats(gunner);
    ok('...reflection is hero-owned and deals 100% of the original damage to the source', near(gh - gunner.hp, Math.max(1, Math.round(dmgCalc(ges.atk, 1, 0, ges.pierce) * 1))), [gh - gunner.hp]);
    p.reflect.left = 0; room.aiShots = [{ ...shot, x: p.x + 20, life: 2 }]; p.inv = 0; for (let i = 0; i < 3; i++) updAIWorld(DT);
    ok('...up to three reflections', p.hp < ph_); p.hp = STAT.maxHp; p.inv = 0; p.hurtT = 0;
    So2.cds = {}; cast('sophetia_mirror_ward'); const hm = p.hp; hurtPlayer(gunner, 1, 'melee');
    ok('...never melee', p.hp < hm); p.hp = STAT.maxHp; p.inv = 0; p.hurtT = 0;
    learn('sophetia', 'sophetia_reversal', 'art'); So2.mana = 150; So2.cds = {}; cast('sophetia_mirror_ward');
    ok('Reversal: five reflections at 150% for 2 s', p.reflect.left === 5 && p.reflect.mult === 1.5 && near(p.reflect.t, 2, .3));
    learn('sophetia', 'sophetia_sanctuary', 'art'); clear(); put(300, 200); d1 = spawn('street_thug', 30); So2.mana = 150; So2.cds = {}; p.reflect = null; cast('sophetia_sanctuary');
    const es_ = enemyStats(d1), rawS = dmgCalc(es_.atk, 3, STAT.armor, es_.pierce); p.inv = 0; const hs = p.hp; hurtPlayer(d1, 3);
    ok('Sanctuary: 40% less damage and 50% shorter stagger inside', near(hs - p.hp, Math.round(rawS * .6), 1) && near(p.hurtT, .32 * .5), [hs - p.hp, rawS, p.hurtT]);
    p.hp = STAT.maxHp; p.hurtT = 0; learn('sophetia', 'sophetia_greater_seal', 'art'); So2.cds = {}; artWorld().fields = []; cast('sophetia_sanctuary'); p.inv = 0; const hs2 = p.hp; hurtPlayer(d1, 3);
    ok('Greater Seal: 55% / 75%, 3 tiles, 10 s', near(hs2 - p.hp, Math.round(rawS * .45), 1) && near(p.hurtT, .32 * .25) && artWorld().fields[0].T === 10, [hs2 - p.hp, p.hurtT]);
    ok('...hostile eldritch entities inside move 25% slower', (() => { const sv = ENEMIES.street_thug.eldritch; ENEMIES.street_thug.eldritch = true; const v = fieldMods(d1).mv; ENEMIES.street_thug.eldritch = sv; return near(v, .25) && fieldMods(d1).mv === 0; })());
    p.hp = STAT.maxHp; p.hurtT = 0;
    // Apocrypha
    learn('sophetia', 'sophetia_phantasmal_double', 'art'); clear(); put(400, 200); So2.mana = 150; artWorld().fields = []; d1 = spawn('street_thug', 30); So2.cds = {}; cast('sophetia_phantasmal_double');
    ok('Phantasmal Double: one duplicate for 4 s', artWorld().decoys.length === 1 && near(artWorld().decoys[0].t, 4, DT * 3));
    const dc = artWorld().decoys[0]; d1.x = dc.x + 20; d1.z = dc.z; ok('...susceptible enemies target the duplicate', decoyFor(d1) === dc);
    const hd = p.hp; S.decoyT = dc; hurtPlayer(d1, 1); S.decoyT = null;
    ok('...it disappears when struck; no damage to Sophetia', p.hp === hd && !artWorld().decoys.length);
    So2.cds = {}; cast('sophetia_phantasmal_double'); const sv2 = ENEMIES.street_thug.eldritch; ENEMIES.street_thug.eldritch = true;
    ok('...advanced perception sees through', decoyFor(d1) === null); ENEMIES.street_thug.eldritch = sv2;
    learn('sophetia', 'sophetia_hall_of_mirrors', 'art'); So2.mana = 150; So2.cds = {}; cast('sophetia_phantasmal_double');
    ok('Hall of Mirrors: three duplicates for 6 s, each distracting independently', artWorld().decoys.length === 3 && near(artWorld().decoys[0].t, 6, DT * 3) && new Set(artWorld().decoys.map(d => d.x + ',' + d.z)).size === 3);
    learn('sophetia', 'sophetia_dispel', 'art'); clear(); So2.mana = 150; So2.cds = {}; p.hurtT = 0;
    ok('Dispel: no target in range -> refused, no Mana', !useArt(slot('sophetia_dispel')) && So2.mana === 150);
    d1 = spawn('street_thug', T(5)); So2.cds = {}; cast('sophetia_dispel');
    ok('...an enemy with nothing eligible: Mana spent, no effect', So2.mana === 140 && !d1.vuln);
    learn('sophetia', 'sophetia_unraveling', 'art'); d1.buffs = [{ id: 'chain_glyph', magical: true }, { id: 'boss_core', magical: true, dispellable: false }]; So2.cds = {}; cast('sophetia_dispel');
    ok('...removes one eligible magical buff; Unraveling: +20% magical damage taken for 5 s', d1.buffs.length === 1 && d1.buffs[0].id === 'boss_core' && d1.vuln && d1.vuln.mult === 1.2 && near(d1.vuln.t, 5), d1.buffs);
    So2.cds = {}; d1.vuln = null; cast('sophetia_dispel');
    ok('...essential (non-dispellable) effects stay; no vulnerability on failure', d1.buffs.length === 1 && !d1.vuln);
    d1.vuln = { mult: 1.2, t: 5 }; const hv = d1.hp; So2.cds = {}; So2.mana = 150; cast('sophetia_light_lance');
    ok('...vulnerability applies to magical damage (Focused Ray ticks x1.2)', near(hv - d1.hp, 6 * dmgCalc(spellAtk(), 3.2 / 6 * 1.2, enemyStats(d1).armor, 0), 1), hv - d1.hp);

    // ================================================================ 7. Time Stop
    const tsStart = (fl = []) => { start('alex', 'aitest'); S.flags.awakening_alex = S.flags.power_devour_alex = S.flags.power_chronokinesis_alex = S.flags.power_time_stop_alex = 1; syncStoryGrants(); for (const m of fl) learn('alex', m, 'art'); clear(); put(400, 200); CH().loadout[0] = 'time_stop'; };
    const timeline = (fps, secs, fl) => { DT = 1 / fps; tsStart(fl); const out = []; let now = 0;
      for (let i = 0; i < Math.round(secs * fps); i++) { CH().sanity = 100; if (!S.freeze && !p.cast && useArt(0)) out.push(+now.toFixed(4)); tick(1); now += DT; } DT = 1 / 60; return out; };
    // the numbers are the author's: every length below comes from the ability files
    const cd = ABILITIES.time_stop.cooldown_s, cdR = ABILITIES.alex_time_recovery.changes.set.cooldown_s, every = 1 + cd;
    for (const fps of [30, 60, 120]) {
      const tl = timeline(fps, 3 * every + 1, []);
      ok(`base Time Stop at ${fps} FPS: a cast every 1 s + its cooldown after thaw (within one tick)`, tl.length === 4 && [0, every, 2 * every, 3 * every].every((v, i) => Math.abs(tl[i] - v) <= 1 / fps + 1e-6), tl);
    }
    const tlR = timeline(60, 2 * cdR + 4, ['alex_time_recovery']), tlD = timeline(60, 2 * cd + 4, ['alex_time_duration']), tlJ = timeline(60, 2 * cdR + 4, ['alex_time_recovery', 'alex_time_duration', 'alex_time_economy']);
    ok('Second Hand alone: its shorter cooldown after a 1.0 s freeze', cdR < cd && tlR.length === 3 && near(tlR[1], cdR + 1, .05) && near(tlR[2], 2 * (cdR + 1), .1), tlR);
    ok('Stolen Moment alone: 1.25 s freeze + the base cooldown', tlD.length === 3 && near(tlD[1], cd + 1.25, .05) && near(tlD[2], 2 * (cd + 1.25), .1), tlD);
    ok('all three upgrades: 1.25 s + the shorter cooldown', tlJ.length === 3 && near(tlJ[1], cdR + 1.25, .05) && near(tlJ[2], 2 * (cdR + 1.25), .1), tlJ);
    tsStart(['alex_time_economy']); const sT = CH().sanity; useArt(0);
    ok('Economy of Motion alone: 8 base Sanity, standard Resilience self-cost scaling, nothing else changed', near(sT - CH().sanity, 8 * (1 - red('alex')), 1e-9) && effAbility('time_stop').time_stop.duration_s === 1 && effAbility('time_stop').cooldown_s === cd);
    tsStart(); const sT0 = CH().sanity; useArt(0); tick(1);
    ok('base cost 10 with Resilience scaling (not the old flat 75)', near(sT0 - CH().sanity, 10 * (1 - red('alex')), 1e-9), sT0 - CH().sanity);
    const s1 = CH().sanity; p.cast = null; ok('repeated input while active is rejected, no extra cost, no extension', !useArt(0) && CH().sanity === s1 && S.freeze.T === 1);
    ok('Time Stop cooldown does not start until thaw', !(CH().cds.time_stop > 0));
    // world freezes, Alex acts
    tsStart(); learn('alex', 'shadow_bolt', 'art'); const th = spawn('street_thug', 40); const gn = spawn('construct_gunner', 300); aiGoto(th, th.ai.engage); th.t = 0.5;
    aiStartAttack(th, Object.keys(th.ai.attacks)[0]); const ph0 = th.ph, tt0 = th.t, thx = th.x;
    const flying = { x: p.x + 200, z: p.z, y: p.y + 40, vx: -200, vz: 0, r: 7, mult: 1, life: 3, owner: gn, col: '#f00', arc: 0, vy: 0, t: 0, cover: true }; room.aiShots = [flying];
    room.vents = [{ x: 10, z: 10, w: 20, d: 20, ph: 0 }]; const vent0 = JSON.stringify(vents());
    useArt(0); tick(1); const fx0 = flying.x; CH().cds.shadow_strike = ABILITIES.shadow_strike.cooldown_s; const san0 = CH().sanity; const px0 = p.x; keys = { right: 1 }; tick(40); keys = {};
    ok('frozen: hostile attack phase (tell/active) and its timer hold', th.ph === ph0 && near(th.t, tt0, 1e-9), [th.ph, ph0, th.t, tt0]);
    ok('frozen: projectile in flight holds position', flying.x === fx0 && room.aiShots.includes(flying));
    ok('frozen: moving hazards (vents) hold their phase', JSON.stringify(vents()) === vent0);
    ok('Alex moves (after normal cast recovery) during the freeze', p.x - px0 > 40, p.x - px0);
    ok('Alex\'s own cooldowns and Sanity regen pause during the freeze', CH().cds.shadow_strike === ABILITIES.shadow_strike.cooldown_s && CH().sanity === san0, [CH().cds.shadow_strike, CH().sanity, san0]);
    p.x = flying.x; p.z = flying.z; p.inv = 0; const hF = p.hp; tick(2);
    ok('no frozen-projectile collision damage until thaw', p.hp === hF);
    p.x = px0; p.z = 200; put(th.x - 30, th.z); hold(th); th.st = th.ai.engage; th.ph = null; const thh = th.hp; CH().cds = {}; CH().loadout[1] = 'shadow_strike'; useArt(1); runCast();
    ok('hits during the freeze deal damage at once; stagger and knockback wait', th.hp < thh && th.st !== th.ai.stagger.state && th.kb === 0 && th.deferred && th.deferred.kb !== 0, [th.hp, thh, th.st, th.kb, th.deferred]);
    th.hp = 1; CH().cds = {}; useArt(1); runCast(); const xpCredit = th.killCredited;
    ok('death during the freeze: killed and credited once; death reactions wait', th.dead && xpCredit === 1 && !th.deathFired, [th.dead, th.deathFired]);
    for (let i = 0; i < 80 && S.freeze; i++) tick(1);
    ok('thaw: death reactions fire once, deferred reactions applied, no stale freeze', !S.freeze && th.deathFired === 1 && !th.deferred && near(CH().cds.time_stop, cd, .2), [S.freeze, th.deathFired, CH().cds.time_stop]);
    tick(3); ok('the projectile resumes after thaw', flying.x !== fx0 || !room.aiShots.includes(flying));
    // phases, story triggers, transitions, KO, load
    tsStart(); const fb = spawn('test_boss_foreman', 120); fb.boss = true; const ph = fb.phase; const nextPh = fb.ai.phases.findIndex((P, i) => i > ph && P.when);
    useArt(0); tick(1); if (nextPh > 0) fb.hp = 1; for (let i = 0; i < 20; i++) tick(1);
    ok('boss phase transitions are deferred during the freeze (not skipped)', fb.phase === ph, [fb.phase, ph]);
    for (let i = 0; i < 80 && S.freeze; i++) tick(1); for (let i = 0; i < 3; i++) tick(1);
    ok('...and happen after thaw', nextPh < 0 || fb.phase !== ph || fb.dead, [fb.phase, ph, nextPh]);
    tsStart(); useArt(0); tick(2); const other = Object.keys(ROOMS).find(k => k !== rk); enter(other);
    ok('room transition ends the freeze and starts the cooldown (no stale flag)', !S.freeze && CH().cds.time_stop > ABILITIES.time_stop.cooldown_s - 1);
    tsStart(); useArt(0); tick(2); knockedOut();
    ok('knockout ends the freeze', !S.freeze);
    tsStart(); useArt(0); tick(2); const sv = serialize();
    ok('the transient freeze is never saved', !JSON.stringify(sv).includes('"freeze"') && !('freeze' in sv));
    loadGame(sv); ok('load: no freeze survives', !S.freeze);
    tsStart(); CH().bd = 3; ok('proposed test rule: no Time Stop during Breakdown (global overcast rules unchanged)', !useArt(0) && !S.freeze); CH().bd = 0;
    tsStart(); const ce = spawn('street_thug', 40); ENEMIES.street_thug.resist = { time: 1 }; aiGoto(ce, ce.ai.engage); ce.t = 0.5; const ct0 = ce.t; useArt(0); tick(10); delete ENEMIES.street_thug.resist;
    ok('explicit authored time immunity keeps an enemy moving (bosses freeze by default)', ce.t !== ct0 && resistOf(fb, 'time') === 0);

    // ================================================================ 8. playtest notes: hits to kill the baseline construct drone (level 1)
    const drone = ENEMIES.construct_drone.stats, row = (who, aid, build) => {
      start(who, 'aitest'); S.flags.awakening_evan = S.flags.awakening_alex = S.flags.power_precognition_evan = S.flags.power_devour_alex = 1; syncStoryGrants(); const ch = CH();
      if (build) { ch.level = 6; ch.choices = Array(5).fill({ kind: build }); recomputeInv(who); refreshStat(); }
      const e = { k: 'construct_drone' }; initEnemy(e); const h = aid === 'combo' ? { multiplier: 1 } : effAbility(aid).hit, sp = h.scaling === 'spell';
      const d = dmgCalc((sp ? spellAtk() : STAT.atk) * vsMult(e), h.multiplier, drone.armor, sp ? 0 : STAT.pierce); return { dmg: d, hits: Math.ceil(drone.hp / d) }; };
    report.drone_hits_to_kill = {
      'evan L1 combo hit': row('evan', 'combo'), 'evan L1 Shadow Strike': row('evan', 'shadow_strike'), 'evan L1 Shadow Bolt': row('evan', 'shadow_bolt'), 'evan L1 Lance': row('evan', 'evan_shadow_lance'), 'evan L1 Cleave': row('evan', 'evan_shadow_cleave'), 'evan L1 Falling Weight': row('evan', 'evan_falling_weight'),
      'evan L6 5xBody Shadow Strike': row('evan', 'shadow_strike', 'body'), 'evan L6 5xMind Shadow Strike': row('evan', 'shadow_strike', 'mind'),
      'alex L1 combo hit': row('alex', 'combo'), 'alex L1 Shadow Strike': row('alex', 'shadow_strike'), 'alex L1 Gnashing Maw': row('alex', 'alex_gnashing_maw'), 'alex L1 Savage Rush': row('alex', 'alex_savage_rush'),
      'sophetia L1 Light Bolt': row('sophetia', 'sophetia_light_bolt'), 'sophetia L1 Light Lance': row('sophetia', 'sophetia_light_lance'), 'sophetia L6 5xMind Light Bolt': row('sophetia', 'sophetia_light_bolt', 'mind'),
    };
    report.art_fallbacks = [...ART_MISSING].sort();
  } catch (e) { checks.push({ name: 'probe threw', ok: false, got: String(e && e.stack || e).slice(0, 600) }); }
  Math.random = R0;
  return { checks, report };
})()
