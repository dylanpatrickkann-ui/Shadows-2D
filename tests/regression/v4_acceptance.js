// Acceptance checks for mechanics spec v4 §10, run inside the engine scope (see harness.py).
// Each check exercises a LOCKED rule; DRAFT numbers are read from data, never hard-coded here,
// except the spec's own reference values (Lv20 HP / Resilience) which test the growth formula.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60, near = (a, b, e = 1e-6) => Math.abs(a - b) <= e;
  const tick = (n = 1) => { for (let i = 0; i < n; i++) if (running) step(DT); };
  const start = (lvl, hero) => { HERO = hero; begin(lvl); keys = {}; pressed = {}; hitstop = 0; };
  const toRoom = (id, x, y) => { if (rk !== id) enter(id); p.x = jx(x); p.z = jz(y); p.y = 0; p.vx = p.vz = 0; };
  const addMember = id => { if (!S.party.includes(id)) S.party.push(id); if (!S.chars[id]) S.chars[id] = newChar(id); };
  const fight = () => { const a=L1.rooms.find(r=>r.id==='market_crossing').triggers.find(t=>t.id==='crossing_fight').area; toRoom('market_crossing', a.x+a.w/2, a.y+a.h/2); tick(2); hitstop = 0; return S.enc; };
  const clearFight = () => { for (const e of room.enemies) { e.dead = true; e.deadT = 5; } tick(3); };
  const pin = (e, st = 'stall') => { e.x = p.x + p.face * 30; e.z = p.z; e.y = p.y + 38; e.state = st; e.t = 9; e.kb = 0; };
  const swing = n => { startAttack(n); for (let i = 0; i < 40 && p.atk && p.atk.n === n; i++) { hitstop = 0; updAttack(DT); } p.atk = null; };

  // ---------- 1. per-character state, party availability, combat state, switching ----------
  start('errand', 'evan');
  ok('party = level story party (Level 1: evan only)', JSON.stringify(S.party) === '["evan"]', S.party);
  ok('per-character state exists for party members only', S.chars.evan && !S.chars.alex, Object.keys(S.chars));
  addMember('alex');
  p.hp -= 50; const evanHp = p.hp;
  ok('switch outside combat works', switchChar() && HERO === 'alex', HERO);
  ok('HP tracked per character (Alex at full)', p.hp === STAT.maxHp, p.hp);
  switchChar(); ok('switching back restores Evan\'s HP', HERO === 'evan' && near(p.hp, evanHp), [HERO, p.hp, evanHp]);
  ok('character outside the story party cannot be selected', !switchChar('sophetia') && HERO === 'evan', HERO);
  S.chars.alex.ko = true; ok('incapacitated member cannot be selected', !switchChar('alex'), HERO); S.chars.alex.ko = false;
  fight();
  ok('encounter puts the game in combat', S.inCombat === true, S.inCombat);
  ok('no switching during combat', !switchChar() && HERO === 'evan', HERO);
  const d0 = S.enc.mobs[0]; pin(d0); const hpBefore = d0.hp;
  ok('assist brings an ally in without switching control', assist('alex') && HERO === 'evan', HERO);
  for (let i = 0; i < 30; i++) updAssists(DT);
  ok('assist strike lands', d0.hp < hpBefore, [hpBefore, d0.hp]);
  ok('assist refused for non-party character', !assist('gretta'));
  S.chars.alex.ko = true; ok('assist refused for incapacitated ally (no implicit revive)', !assist('alex') && S.chars.alex.ko); S.chars.alex.ko = false;
  d0.state = 'stall'; d0.t = 0.4; tick(3);
  ok('enemy recovery (stall) does not end combat', S.inCombat, S.inCombat);
  clearFight();
  ok('combat lingers briefly after the last hostile', S.inCombat && S.combatT > 0, S.combatT);
  tick(Math.ceil(RULES.combat_state.linger_s / DT) + 2);
  ok('combat ends after linger; room lock is separate state', !S.inCombat && !S.enc, [S.inCombat, !!S.enc]);
  ok('in_party condition reads the story party', cond({ in_party: 'alex' }) && !cond({ in_party: 'rose' }));

  // ---------- 2. XP, cap, growth, Body/Mind/Art, respec ----------
  start('errand', 'evan'); addMember('alex');
  grantXP(xpNeed(1));
  ok('full XP to every available member (not divided)', S.chars.evan.level === 2 && S.chars.alex.level === 2, [S.chars.evan.level, S.chars.alex.level]);
  ok('exactly one pending choice per level', S.chars.evan.pending === 1 && S.chars.alex.pending === 1);
  const g = RULES.progression.growth_grades, ev = CHARS.evan;
  const hp2 = ev.base.hp + (ev.stats.vigor.base + g[ev.stats.vigor.grade]) * 8 + 2 * 4;
  ok('automatic growth applied at level-up (Evan Lv2 max HP)', near(STAT.maxHp, hp2), [STAT.maxHp, hp2]);
  ok('level-up prompt offers Body/Mind only before Awakening', choicePrompt() && TREES.__levelup.nodes.q.ch.length === 2, TREES.__levelup && TREES.__levelup.nodes.q.ch.map(c => c[1]));
  dlg = [];
  ok('Art choice refused before Awakening', !applyChoice('evan', 'art', 'shadow_bolt') && S.chars.evan.pending === 1);
  const vig0 = attrsAt('evan', 2, S.chars.evan.inv).vig;
  ok('Body = +3 Vigor', applyChoice('evan', 'body') && near(attrsAt('evan', 2, S.chars.evan.inv).vig - vig0, 3));
  ok('Body raises max HP by 24 (Vigor x8)', near(STAT.maxHp, hp2 + 24), STAT.maxHp);
  ok('no second choice for the same level', !applyChoice('evan', 'mind') && S.chars.evan.pending === 0);
  const ar0 = resOf('alex'); applyChoice('alex', 'mind');
  ok('Mind = +3 Resilience (non-engineer)', near(resOf('alex') - ar0, 3), resOf('alex') - ar0);
  addMember('rose'); S.chars.rose.pending = 1; const rd0 = attrsAt('rose', 1, S.chars.rose.inv);
  applyChoice('rose', 'mind'); const rd1 = attrsAt('rose', 1, S.chars.rose.inv);
  ok('Mind for engineers uses class data (+3 Dexterity)', near(rd1.dex - rd0.dex, 3) && near(rd1.res, rd0.res), [rd1.dex - rd0.dex, rd1.res - rd0.res]);
  S.flags.awakening_evan = S.flags.power_precognition_evan = 1;
  ok('Art unlocks with the Awakening flag', artOpen('evan'));
  // Book One reviewed combat: Shadow Strike, Blade form and Precognition are free story grants at Awakening, never Art choices
  syncStoryGrants(); const opts = artOptions('evan');
  ok('Art options: optional nodes whose prerequisites are met, never grants, nothing before its base', opts.includes('shadow_bolt') && opts.includes('evan_clear_vision') && !opts.includes('shadow_strike') && !opts.includes('precognition') && !opts.includes('evan_greatblade'), opts);
  ok('Alex abilities never offered to Evan', !opts.includes('devour') && !opts.includes('shadow_claw') && !opts.includes('alex_seeking_bolt'), opts);
  grantXP(1e9);
  ok('level cap comes from campaign data (Book One: 20)', S.chars.evan.level === CAMPAIGN.level_cap && CAMPAIGN.level_cap === 20, S.chars.evan.level);
  ok('Book One offers 19 level-up choices (Lv1 to Lv20)', S.chars.evan.choices.length + S.chars.evan.pending === 19, S.chars.evan.choices.length + S.chars.evan.pending);
  const capWas = CAMPAIGN.level_cap; CAMPAIGN.level_cap = 25; grantXP(1e9);
  ok('no hard-coded 20: a later campaign cap is honoured', S.chars.evan.level === 25, S.chars.evan.level); CAMPAIGN.level_cap = capWas;
  const r20 = (id, lv) => derive(baseOf(id, lv), lv);
  ok('reference: Evan Lv20 max HP 415, Res 36.7', near(r20('evan', 20).maxHp, 415, 1e-6) && near(r20('evan', 20).res, 36.7, 1e-9), [r20('evan', 20).maxHp, r20('evan', 20).res]);
  ok('reference: Alex Lv20 max HP 317.4, Res 27', near(r20('alex', 20).maxHp, 317.4, 1e-9) && near(r20('alex', 20).res, 27, 1e-9), [r20('alex', 20).maxHp, r20('alex', 20).res]);
  ok('reference: Lv50 Evan 775 / Alex 605.4', near(r20('evan', 50).maxHp, 775, 1e-9) && near(r20('alex', 50).maxHp, 605.4, 1e-9));
  // respec
  start('errand', 'evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; syncStoryGrants(); grantXP(xpNeed(1) + xpNeed(2)); dlg = [];
  applyChoice('evan', 'art', 'shadow_bolt'); applyChoice('evan', 'body');
  learn('evan', 'precognition', 'story');
  ok('respec refused away from a safe location', !respec('evan'));
  S.safe = true; const lv = S.chars.evan.level;
  ok('respec at a safe location', respec('evan'));
  const ch = S.chars.evan;
  ok('respec keeps level and refunds every choice', ch.level === lv && ch.pending === 2 && ch.choices.length === 0 && !Object.keys(ch.inv).length, [ch.level, ch.pending, ch.choices.length]);
  ok('respec removes Art-learned abilities but keeps story grants', !knows('evan', 'shadow_bolt') && knows('evan', 'precognition') && knows('evan', 'shadow_strike'));

  // ---------- 3. six-slot loadout, ability runner, modifiers, toggles, utilities ----------
  start('errand', 'evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; const E = S.chars.evan;
  ok('six Art slots per character', E.loadout.length === 6 && RULES.loadout.active_slots === 6, E.loadout.length);
  syncStoryGrants();   // reviewed design: these three are Awakening grants (no Art choice spent)
  ok('Shadow Strike equipped into a slot', E.loadout[0] === 'shadow_strike', E.loadout);
  ok('Blade form is a modifier of Shadow Strike, not a slot', E.mods.includes('shadow_blade') && !E.loadout.includes('shadow_blade'), [E.mods, E.loadout]);
  const base = ABILITIES.shadow_strike.hit, bl = ABILITIES.shadow_blade.changes, eh = effHit('shadow_strike');
  ok('Blade form changes the base hit (reach, stagger)', near(eh.reach, base.reach + bl.reach_add) && near(eh.stagger_s, base.stagger_s + bl.stagger_add), eh);
  ok('Toggles are not in the six slots', !E.loadout.includes('precognition'));
  ok('Level 1 player.disabled blocks powers', !useArt(0) && !toggleArt('precognition'));
  S.dis = new Set();
  fight(); const d1 = S.enc.mobs[0]; pin(d1);
  const s0 = E.sanity, hp1 = d1.hp;
  ok('Shadow Strike casts', useArt(0) && !!p.cast);
  const red = Math.min(CLASSES.warlock.resilience.self_cost_cap, resOf('evan') / (resOf('evan') + CLASSES.warlock.resilience.external_loss_k) * CLASSES.warlock.resilience.self_cost_factor);
  ok('cast cost uses self-cost reduction', near(s0 - E.sanity, ABILITIES.shadow_strike.cost.sanity * (1 - red), 1e-9), [s0 - E.sanity, red]);
  startDash(1, 0); ok('dash does not cancel a spell', !p.dash && !!p.cast);
  for (let i = 0; i < 60 && p.cast; i++) { pin(d1, d1.state); updCast(DT); }
  ok('Shadow Strike hits', d1.hp < hp1, [hp1, d1.hp]);
  ok('cooldown applied per ability', E.cds.shadow_strike > 0 && !useArt(0), E.cds.shadow_strike);
  // Precognition
  hitstop = 0; E.sanity = 80; toggleArt('precognition'); d1.state = 'hover'; d1.t = 0.4; d1.x = p.x + 100; d1.z = p.z; d1.y = 44;
  updDrone(d1, 0); tick(1);
  ok('Precognition reveals an attack inside the lead window', S.predicted.includes(d1), d1.intent);
  d1.state = 'hover'; d1.t = 5; updDrone(d1, 0); tick(1);
  ok('...but not one still beyond the lead window', !S.predicted.includes(d1), d1.intent);
  d1.state = 'hover'; d1.t = 0.3; d1.x = p.x + effAbility('precognition').predict.radius_tiles * TILE() + 40; updDrone(d1, 0); tick(1);
  ok('...and not outside the radius', !S.predicted.includes(d1));
  ok('Precognition never auto-evades', ABILITIES.precognition.predict.auto_evade === false);
  d1.state = 'stall'; d1.t = 99; d1.x = p.x + 200; const sp0 = E.sanity; tick(60);
  ok('Precognition drains net Sanity in combat', E.sanity < sp0, [sp0, E.sanity]);
  toggleArt('precognition'); clearFight(); tick(Math.ceil(RULES.combat_state.linger_s / DT) + 5);
  const sp1 = E.sanity; tick(60);
  ok('Precognition off: Sanity regenerates', E.sanity > sp1);
  E.sanity = 80; toggleArt('precognition'); const sp2 = E.sanity; tick(60);
  ok('Precognition drains net Sanity out of combat too', E.sanity < sp2, [sp2, E.sanity]); toggleArt('precognition');
  // Devour (Alex)
  start('errand', 'alex'); S.dis = new Set(); S.flags.awakening_alex = S.flags.power_devour_alex = 1; const A = S.chars.alex; syncStoryGrants();
  fight(); const dv = S.enc.mobs[0];
  const kill = () => { pin(dv); dv.hp = 1; swing(0); };
  p.hp = 50; let sa = A.sanity; kill();
  ok('Devour off: no heal, no Sanity cost', near(p.hp, 50) && near(A.sanity, sa), [p.hp, A.sanity]);
  start('errand', 'alex'); S.dis = new Set(); S.flags.awakening_alex = S.flags.power_devour_alex = 1; syncStoryGrants();
  toggleArt('devour'); fight();
  const A2 = S.chars.alex, ok2 = ABILITIES.devour.on_kill; const dv2 = S.enc.mobs[0];
  p.hp = 50; sa = A2.sanity; pin(dv2); dv2.hp = 1; swing(0);
  const redA = Math.min(CLASSES.warlock.resilience.self_cost_cap, resOf('alex') / (resOf('alex') + 100) * 0.5);
  ok('Devour kill restores HP', near(p.hp, 50 + STAT.maxHp * ok2.heal_fraction_of_max, 1e-9), p.hp);
  ok('Devour kill costs Sanity (reduced self-cost)', near(sa - A2.sanity, -ok2.sanity_self * (1 - redA), 0.02), sa - A2.sanity);
  ok('healing effects work during combat (Devour)', S.inCombat);
  // utilities
  ok('utility dispatch: implemented handler rejects absent target', typeof UTIL_HANDLERS.telekinesis === 'function' && !useUtility('telekinesis').ok);
  ok('utility dispatch: refuses a utility the character lacks', useUtility('lockpick').reason === 'not_owned');

  // ---------- 4. resources, ammo, stagger, regen ----------
  start('errand', 'evan'); fight(); const dr = S.enc.mobs[0];
  p.hp = 100; tick(240);
  ok('no HP regen during combat', near(p.hp, 100), p.hp);
  clearFight(); const R = RULES.hp_regen;
  tick(Math.ceil((RULES.combat_state.linger_s + R.delay_s) / DT) + 60);
  ok('HP regenerates out of combat', p.hp > 100, p.hp);
  tick(60 * 40); ok('regen stops at max HP', near(p.hp, STAT.maxHp), p.hp);
  // stagger: per hit, no poise accumulation
  start('errand', 'evan'); fight(); const st = S.enc.mobs[0];
  let staggered = false; for (let i = 0; i < 12; i++) { pin(st, 'hover'); st.hp = 999; swing(i % 2); if (st.state === 'stall') staggered = true; }
  ok('non-finisher hits never stagger, however many land (no poise)', !staggered);
  pin(st, 'hover'); swing(2); ok('third combo hit staggers', st.state === 'stall', st.state);
  pin(st, 'charge'); swing(2); ok('stagger immunity is per enemy state (charging drone)', st.state === 'charge', st.state);
  // ammo
  const fin = makeWeapon({ id: 'test_pistol', ammo: { magazine: 6, reserve: 12, reload_s: 1.0 } });
  const inf = makeWeapon({ id: 'test_revolver', ammo: { magazine: 6, reserve: null, reload_s: 1.0 } });
  const nomag = makeWeapon({ id: 'test_bow', ammo: { magazine: null, reserve: null, reload_s: 0 } });
  for (let i = 0; i < 6; i++) { fireWeapon(fin); fireWeapon(inf); }
  ok('magazine empties per weapon data', !fireWeapon(fin) && !fireWeapon(inf));
  reloadWeapon(fin); reloadWeapon(inf);
  ok('reload takes the weapon\'s reload time', fin.rt > 0 && !fireWeapon(fin));
  for (let i = 0; i < 70; i++) { updWeapon(fin, DT); updWeapon(inf, DT); }
  ok('finite reserve is consumed', fin.mag === 6 && fin.reserve === 6, [fin.mag, fin.reserve]);
  ok('unlimited reserve coexists and never depletes', inf.mag === 6 && inf.reserve === null);
  ok('weapons without a magazine always fire', fireWeapon(nomag) && fireWeapon(nomag));
  for (let k = 0; k < 2; k++) { for (let i = 0; i < 6; i++) fireWeapon(fin); reloadWeapon(fin); for (let i = 0; i < 70; i++) updWeapon(fin, DT); }
  ok('finite weapon stops reloading when reserve is empty', fin.reserve === 0 && (() => { for (let i = 0; i < 6; i++) fireWeapon(fin); return !reloadWeapon(fin); })());
  // Sanity & Breakdown
  start('errand', 'evan'); S.dis = new Set(); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; const W2 = S.chars.evan; syncStoryGrants();
  toggleArt('precognition'); W2.sanity = 5; sanityChange('evan', -20, 'external');
  ok('Sanity 0 triggers Breakdown (temporary state)', W2.sanity === 0 && W2.bd > 0, [W2.sanity, W2.bd]);
  ok('Breakdown disables toggles', !W2.toggles.precognition && !toggleArt('precognition'));
  ok('movement and attacks stay responsive in Breakdown', (() => { startAttack(0); const a = !!p.atk; p.atk = null; return a; })());
  tick(Math.ceil(SAN.breakdown.duration_s / DT) + 2);
  ok('Breakdown ends and recovers to the draft floor', W2.bd === 0 && W2.sanity >= SAN.breakdown.recover_to, [W2.bd, W2.sanity]);
  W2.sanity = 1; sanityChange('evan', -50, 'external');
  ok('no immediate Breakdown retrigger (anti-loop lockout)', W2.bd === 0, W2.bd);
  ok('casting is not gated by Sanity (v3)', SAN.casting_gated === false);
  W2.bdLock = 0; W2.sanity = 50; ok('sanity_lte condition', cond({ sanity_lte: 50 }) && !cond({ sanity_lte: 49 }));
  runEffects([{ sanity: 10 }]); ok('sanity effect restores (e.g. ichor)', near(W2.sanity, 60), W2.sanity);
  runEffects([{ sanity: -10 }]); ok('external loss reduced by Res/(Res+100)', near(60 - W2.sanity, 10 * (1 - resOf('evan') / (resOf('evan') + 100)), 1e-9), 60 - W2.sanity);
  const sBand = v => sanState(v).id;
  ok('state bands are continuous (70 lucid, 69.9 strained, 15 fraying, 14.9 breaking, 0 breakdown)',
    sBand(70) === 'lucid' && sBand(69.9) === 'strained' && sBand(40) === 'strained' && sBand(15) === 'fraying' && sBand(14.9) === 'breaking' && sBand(0.01) === 'breaking' && sBand(0) === 'breakdown');
  W2.sanity = 42; toRoom('market_row', 200, 265); tick(1); enter('residential_street'); tick(1);
  ok('Sanity persists across room transitions', W2.sanity >= 42 && W2.sanity < 43, W2.sanity);

  // ---------- 5. save / load, campaign metadata, migration ----------
  start('errand', 'evan'); S.flags.awakening_evan = S.flags.power_precognition_evan = 1; grantXP(xpNeed(1)); dlg = []; applyChoice('evan', 'body');
  S.chars.evan.sanity = 33; S.marks = 7; toRoom('market_crossing', 95, 265); runEffects([{ checkpoint: true }]);
  const saved = readSave();
  ok('checkpoint autosaves a versioned, campaign-tagged save', saved && saved.save_version === CAMPAIGN.save_version && saved.campaign === 'book_one' && saved.level === 'level1_errand', saved && [saved.save_version, saved.campaign, saved.level]);
  start('breakfast', 'evan');
  ok('load restores level, character progress and checkpoint', loadGame() && LEVEL === 'errand' && rk === 'market_crossing' && S.chars.evan.level === 2 && S.chars.evan.choices.length === 1 && S.marks === 7 && near(S.chars.evan.sanity, 33, 0.5) && S.flags.awakening_evan,
    [LEVEL, rk, S.chars.evan.level, S.marks, S.chars.evan.sanity]);
  const old = JSON.parse(JSON.stringify(saved)); delete old.chars.evan.mods; old.chars.evan.loadout = [null, null]; old.chars.gone_character = { level: 3 };
  const mg = migrate(old);
  ok('older save shape is a migration candidate (missing fields filled)', mg && Array.isArray(mg.chars.evan.mods) && mg.chars.evan.loadout.length === 6 && !mg.chars.gone_character, mg && Object.keys(mg.chars));
  ok('save from a newer version is refused, not misread', migrate({ ...saved, save_version: CAMPAIGN.save_version + 1 }) === null);
  ok('level hand-over carries per-character state', (() => { start('errand', 'evan'); grantXP(xpNeed(1)); dlg = []; applyChoice('evan', 'mind'); S.chars.evan.sanity = 61; S.flags.l1_met_chuck = 1; S.nextLevel = 'level2_breakfast'; finish(); return LEVEL === 'breakfast' && S.chars.evan.level === 2 && S.chars.evan.choices.length === 1 && near(S.chars.evan.sanity, 61); })());

  running = false;
  return { checks };
})()

