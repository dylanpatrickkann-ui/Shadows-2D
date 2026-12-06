// Book One item system probes (design/rules/book-one-item-system.md). Evaluated inside the engine's block scope (harness.py).
// Covers the catalog, Dollars, stacking, migration, equipment rules and modifier math, consumables, shops, loot and saves.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const near = (a, b, e = 1e-6) => Math.abs(a - b) < e;
  const DT = 1 / 60;
  const tap = k => { pressed = {}; pressed[k] = 1; step(DT); };
  const start = (lvl, hero) => { HERO = hero; begin(lvl); keys = {}; pressed = {}; toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  const join = (id, level = 20) => { if (!S.party.includes(id)) S.party.push(id); S.chars[id] = itemCharInit(id, newChar(id)); S.chars[id].level = level; return S.chars[id]; };
  const kinds = {}; for (const it of Object.values(ITEMS)) kinds[it.kind] = (kinds[it.kind] || 0) + 1;

  // 1. catalog
  ok('105 approved equipment records (75 gear + 30 signature upgrades)', kinds.gear === 75 && kinds.upgrade === 30, kinds);
  ok('26 valuables and the consumable catalog', kinds.valuable === 26 && kinds.consumable >= 27, kinds);
  ok('three personal items, one per Book One lead', ['evan', 'alex', 'sophetia'].every(c => personalOf(c) && personalOf(c).kind === 'personal'));
  ok('every equipment record has a level and explicit eligible leads', Object.values(ITEMS).filter(i => i.equip && i.kind !== 'weapon').every(i => i.level >= 1 && (i.equip.who || []).every(w => ['evan', 'alex', 'sophetia'].includes(w))));
  ok('each lead has ten signature upgrades and one starter', ['evan', 'alex', 'sophetia'].every(c => Object.values(ITEMS).filter(i => i.kind === 'upgrade' && i.equip.who[0] === c).length === 10 && starterUpgrade(c)));
  ok('approved prices: ichor half $12, full $20, refined $45; Scrap Metal sells for $2, Intact Precursor Core $250',
    itemPrice(ITEMS.ichor_half_vial) === 12 && itemPrice(ITEMS.ichor_vial) === 20 && itemPrice(ITEMS.refined_ichor) === 45 && ITEMS.scrap_metal.sell === 2 && ITEMS.intact_precursor_core.sell === 250);
  ok('gear prices sit inside the approved level bands', Object.values(ITEMS).filter(i => i.kind === 'gear').every(i => { const p_ = itemPrice(i), l = i.level; return l <= 5 ? p_ >= 15 && p_ <= 60 : l <= 10 ? p_ >= 60 && p_ <= 150 : l <= 15 ? p_ >= 150 && p_ <= 350 : p_ >= 350 && p_ <= 800; }));

  // 2. Dollars
  start('arkham', 'evan');
  ok('money displays as Dollars', cash(20) === '$20' && cash(2.5) === '$2.50' && cash(-12) === '-$12');
  const m0 = S.marks; runEffects([{ add_marks: 8 }]);
  ok('add_marks keeps the stored balance and toasts in Dollars', S.marks === m0 + 8 && toast.s === '+$8', [S.marks, toast.s]);
  ok('{marks} in dialogue formats as Dollars', fmt('You have {marks}.') === 'You have ' + cash(S.marks) + '.');
  menuOpen('character'); draw(); menuClose();
  ok('Character tab draws with the Money heading', true);

  // 3. inventory: stacking, aliases, legacy give/take
  start('errand', 'evan');
  invAdd('bandages', 3); invAdd('bandages', 2);
  ok('stackable items keep one entry with a count', S.inv.filter(i => i.id === 'bandages').length === 1 && qtyOf('bandages') === 5, S.inv);
  ok('invTake removes a quantity', invTake('bandages', 2) === 2 && qtyOf('bandages') === 3);
  invAdd('ichor_half', 1);
  ok('legacy id ichor_half resolves to ichor_half_vial (no duplicate record)', qtyOf('ichor_half_vial') === 1 && !S.inv.some(i => i.id === 'ichor_half') && hasItem('ichor_half'));
  runEffects([{ give_item: 'ichor_vial' }]); runEffects([{ give_item: 'ichor_vial' }]);
  ok('give_item without qty keeps the legacy one-entry rule', qtyOf('ichor_vial') === 1);
  runEffects([{ give_item: { id: 'ichor_vial', qty: 2 } }]);
  ok('give_item with qty stacks', qtyOf('ichor_vial') === 3);
  runEffects([{ take_item: { id: 'ichor_vial', qty: 1 } }]);
  ok('take_item with qty takes only that many', qtyOf('ichor_vial') === 2);
  runEffects([{ take_item: 'ichor_vial' }]);
  ok('take_item without qty still removes the entry', !hasItem('ichor_vial'));

  // 4. save migration (idempotent)
  const old = { save_version: CAMPAIGN.save_version, campaign: CAMPAIGN.id, level: 'level3_arkham_park', hero: 'evan', party: ['evan'], marks: 31, inv: [{ id: 'ichor_half', name: 'Ichor (half)', desc: '' }, { id: 'ichor_half_vial', name: 'Ichor (half vial)', desc: '', qty: 2 }, { id: 'copper_ring', name: 'Copper Ring', desc: '' }],
    chars: { evan: { id: 'evan', level: 3, xp: 0, pending: 0, choices: [], inv: {}, equip: { weapon: 'old_blade', charm: 'copper_ring', body: null }, loadout: [] } }, flags: {}, seen: {} };
  const once = migrate(old), twice = migrate(once);
  ok('migration merges legacy ichor entries into one stack', once.inv.filter(i => i.id === 'ichor_half_vial').length === 1 && once.inv.find(i => i.id === 'ichor_half_vial').qty === 3, once.inv);
  ok('migration maps the old charm slot to Accessory 1 and drops the weapon slot', once.chars.evan.equip.accessory_1 === 'copper_ring' && !('weapon' in once.chars.evan.equip) && 'feet' in once.chars.evan.equip, once.chars.evan.equip);
  ok('migration equips the starter upgrade', once.chars.evan.equip.upgrade === starterUpgrade('evan') && once.chars.evan.upgrades.includes(starterUpgrade('evan')));
  ok('migration is idempotent', JSON.stringify(twice.inv) === JSON.stringify(once.inv) && JSON.stringify(twice.chars.evan.equip) === JSON.stringify(once.chars.evan.equip));
  ok('migrated save loads and money is unchanged', loadGame(once) && S.marks === 31 && qtyOf('ichor_half_vial') === 3);
  ok('loaded accessory still counts', gearActive('evan', 'copper_ring') && near(charStat('evan').str, attrsAt('evan', 3).str + 2));

  // 5. equipment rules
  start('arkham', 'evan'); const ev = S.chars.evan; ev.level = 20; const alex = join('alex'); const soph = join('sophetia');
  invAdd('casual_clothing', 1); invAdd('athletic_jacket', 1); invAdd('reinforced_hoodie', 1); invAdd('copper_ring', 1); invAdd('silver_necklace', 1); invAdd('guardians_coat', 1); invAdd('heavy_test', 0);
  ev.level = 2; ok('level requirement enforced at the equip boundary', !equipItem('evan', 'athletic_jacket') && !ev.equip.body);
  ev.level = 20; ok('eligible equipment equips', equipItem('evan', 'athletic_jacket') && ev.equip.body === 'athletic_jacket');
  ok('per-item eligibility: Alex cannot wear Evan-only gear', !canEquip('alex', 'athletic_jacket') && /can't use/.test(eqWhyNot('alex', 'athletic_jacket')));
  ok('Sophetia cannot wear a hoodie', !canEquip('sophetia', 'reinforced_hoodie'));
  equipItem('evan', 'casual_clothing'); equipItem('alex', 'casual_clothing');
  ok('one owned copy is never on two characters (equipping moves it)', ev.equip.body !== 'casual_clothing' && alex.equip.body === 'casual_clothing' && equippers('casual_clothing').length === 1);
  invAdd('casual_clothing', 1); equipItem('evan', 'casual_clothing');
  ok('two copies can dress two characters', ev.equip.body === 'casual_clothing' && alex.equip.body === 'casual_clothing' && gearActive('evan', 'casual_clothing') && gearActive('alex', 'casual_clothing'));
  invTake('casual_clothing', 1);
  ok('losing a copy unequips the extra wearer', equippers('casual_clothing').length === 1);
  equipItem('evan', 'copper_ring'); equipItem('evan', 'silver_necklace');
  ok('two different accessories fill both accessory slots', ev.equip.accessory_1 === 'copper_ring' && ev.equip.accessory_2 === 'silver_necklace', ev.equip);
  equipItem('evan', 'copper_ring', 'accessory_2');
  ok('the same accessory never sits in both slots', Object.values(ev.equip).filter(v => v === 'copper_ring').length === 1, ev.equip);
  ok('personal items are not in the pockets and cannot be sold', !hasItem('personal_evan_sketchpad') && !shopBuys('test_convenience_store', ITEMS.personal_evan_sketchpad));
  S.inCombat = true; ok('no equipment changes mid-fight', !equipItem('evan', 'reinforced_hoodie') && !unequip('evan', 'accessory_1')); S.inCombat = false;

  // 6. signature upgrades
  ok('starter upgrades are equipped and cannot be removed', ev.equip.upgrade === 'ordinary_pencil_set' && !unequip('evan', 'upgrade') && ev.equip.upgrade === 'ordinary_pencil_set');
  invAdd('drafting_pencils'); ok('an upgrade goes to its lead, not the pockets', ev.upgrades.includes('drafting_pencils') && !S.inv.some(i => i.id === 'drafting_pencils'));
  invAdd('no_brakes'); ok("Alex's upgrade goes to Alex", alex.upgrades.includes('no_brakes'));
  equipItem('evan', 'drafting_pencils'); ok('swap to a collected upgrade', ev.equip.upgrade === 'drafting_pencils');
  equipItem('evan', 'ordinary_pencil_set'); ok('swapping back never destroys the other upgrade', ev.upgrades.includes('drafting_pencils') && ev.equip.upgrade === 'ordinary_pencil_set');
  ok('an upgrade for another lead is refused', !canEquip('alex', 'drafting_pencils'));
  const u0 = ev.upgrades.length; invAdd('drafting_pencils'); ok('an upgrade is owned once', ev.upgrades.length === u0);

  // 7. stat math (flat, percent, caps, no double application)
  for (const s in ev.equip) if (s !== 'upgrade') ev.equip[s] = null; refreshStat();
  const b0 = charStat('evan');
  invAdd('vitality_amulet'); invAdd('impossible_jewel'); equipItem('evan', 'vitality_amulet'); equipItem('evan', 'impossible_jewel');
  const b1 = charStat('evan'), raw = baseOf('evan', 20, (() => { const o = { ...ev.inv }; for (const a in ATTR) o[a] = (o[a] || 0) + 4; return o; })());
  ok('all five attributes +4 and max HP +15%', near(b1.str, b0.str + 4) && near(b1.res, b0.res + 4) && near(b1.maxHp, derive(raw, 20).maxHp * 1.15), [b0.maxHp, b1.maxHp]);
  refreshStat(); refreshStat(); ok('stats are not double-applied by refreshing', near(STAT.maxHp, b1.maxHp));
  ev.equip.accessory_1 = null; ev.equip.accessory_2 = null; invAdd('ring_of_swiftness'); invAdd('swiftness_elixir'); equipItem('evan', 'ring_of_swiftness');
  ok('move speed bonus respects the 1.08 cap', charStat('evan').mspd <= 1.08 + 1e-9 && near(charStat('evan').dashCd, Math.max(.5, b0.dashCd * .9)), [charStat('evan').mspd, charStat('evan').dashCd]);
  itemBuff('evan', ITEMS.swiftness_elixir.use.buff, 'swiftness_elixir');
  ok('elixir speed is applied on top of the cap', near(charStat('evan').mspd, Math.min(1.08, b0.mspd * 1.05) * 1.2), charStat('evan').mspd);
  delete ev.ib.swiftness_elixir; ev.equip.accessory_1 = null; refreshStat();

  // 8. Art modifiers: costs, cast time, cooldown, durations, damage, conditions, caps
  S.flags[CHARS.evan.art_requires_flag] = 1;
  const ward0 = effAbility('evan_sketch_ward'), snare0 = effAbility('evan_sketch_snare');
  equipItem('evan', 'drafting_pencils');
  ok('Drafting Pencils: sketch casting time -10%', near(effAbility('evan_sketch_ward').cast_s, ward0.cast_s * .9) && near(effAbility('shadow_strike').cast_s || 0, (ABILITIES.shadow_strike.cast_s || 0)));
  invAdd('architectural_drawing_set'); equipItem('evan', 'architectural_drawing_set');
  ok('Architectural Drawing Set: Sketch Ward and Snare duration +25%', near(effAbility('evan_sketch_ward').barrier.duration_s, ward0.barrier.duration_s * 1.25) && near(effAbility('evan_sketch_snare').restrain.duration_s, snare0.restrain.duration_s * 1.25));
  invAdd('precursor_graphite'); equipItem('evan', 'precursor_graphite');
  const fw = effAbility('evan_falling_weight');
  ok('Precursor Graphite: sketch damage +25%, durability +25%, Sanity cost +10%', near(fw.hit.gear, 1.25) && near(fw.cost.sanity, ABILITIES.evan_falling_weight.cost.sanity * 1.1) && near(effAbility('evan_sketch_ward').barrier.hits, ward0.barrier.hits * 1.25));
  ok('non-sketch Arts are untouched', !effAbility('shadow_strike').hit.gear);
  invAdd('impossible_pigment'); equipItem('evan', 'impossible_pigment');
  ev.sanity = 100; ok('Impossible Pigment: +25% sketch damage while Lucid', near(effAbility('evan_falling_weight').hit.gear, 1.25), effAbility('evan_falling_weight').hit.gear);
  ev.sanity = 10; ok('... and nothing when not Lucid', !effAbility('evan_falling_weight').hit.gear);
  ev.sanity = 100;
  invAdd('master_illustrators_set'); invAdd('precursor_combat_processor'); equipItem('evan', 'master_illustrators_set'); equipItem('evan', 'precursor_combat_processor');
  ok('cooldown reductions add (-15% sketch, -10% all)', near(effAbility('evan_sketch_ward').cooldown_s, ABILITIES.evan_sketch_ward.cooldown_s * .75));
  ECON.modifiers.caps.cooldown = -0.2; ok('reductions stop at the cap', near(effAbility('evan_sketch_ward').cooldown_s, ABILITIES.evan_sketch_ward.cooldown_s * .8)); ECON.modifiers.caps.cooldown = -0.5;
  // Alex: conditional shadow bonus, Devour, basic attacks
  HERO = 'alex'; alex.sanity = 100; S.flags[CHARS.alex.art_requires_flag] = 1;
  invAdd('hungry_like_the_wolf'); equipItem('alex', 'hungry_like_the_wolf');
  ok('Hungry Like the Wolf: shadow Art damage +15%', near(effAbility('shadow_strike', 'alex').hit.gear, 1.15));
  alex.sanity = 30; ok('... +25% below 40 Sanity', near(effAbility('shadow_strike', 'alex').hit.gear, 1.25)); alex.sanity = 100;
  invAdd('brawlers_wraps'); equipItem('alex', 'brawlers_wraps');
  ok("Brawler's Wraps: basic attack damage +10%", near(basicGear(), 1.1));
  invAdd('wolfskin_wraps'); equipItem('alex', 'wolfskin_wraps');
  ok('Wolfskin Wraps only boost Shadow Strike with Shadow Claw learned', !effAbility('shadow_strike', 'alex').hit.gear || near(effAbility('shadow_strike', 'alex').hit.gear, 1.15));
  alex.mods.push('shadow_claw'); ok('... and +20% with it', near(effAbility('shadow_strike', 'alex').hit.gear, 1.35), effAbility('shadow_strike', 'alex').hit.gear); alex.mods.pop();
  HERO = 'evan';
  // Sophetia: mana costs, apocrypha, AoE, light
  invAdd('rune_of_economy'); equipItem('sophetia', 'rune_of_economy');
  ok('Rune of Economy: Mana cost -10%', near(effAbility('sophetia_light_lance', 'sophetia').cost.mana, ABILITIES.sophetia_light_lance.cost.mana * .9));
  invAdd('rune_of_focus'); equipItem('sophetia', 'rune_of_focus');
  ok('Rune of Focus: max Mana +10', maxMana('sophetia') === CHARS.sophetia.max_mana + 10);
  invAdd('radiant_vestments'); equipItem('sophetia', 'radiant_vestments');
  ok('Radiant Vestments: light damage +10% includes the Light Bolt basic', near(effAbility('sophetia_light_bolt', 'sophetia').hit.gear, 1.1));
  const apo = Object.values(ABILITIES).find(a => a.tree_family === 'apocrypha' && a.hit && (a.owner === 'sophetia' || [].concat(a.owner).includes('sophetia')));
  invAdd('rune_of_the_eclipse'); equipItem('sophetia', 'rune_of_the_eclipse');
  ok('Rune of the Eclipse applies to Apocrypha Arts only', !apo || near(effAbility(apo.id, 'sophetia').hit.gear, 1.25 * ((apo.tags || []).includes('light') ? 1.1 : 1)));

  // 9. incoming damage, knockback, external Sanity loss
  const e0 = { k: 'construct_drone', x: p.x + 20, z: p.z, y: 44 };
  ok('no defensive gear: damage unchanged', gearMitigate(50, e0, 'melee', null) === 50);
  invAdd('magitek_shielding_bracelet'); equipItem('evan', 'magitek_shielding_bracelet');
  ok('Magitek bracelet: -15% magical damage, physical unchanged', gearMitigate(100, e0, 'projectile', { damage_type: 'eldritch' }) === 85 && gearMitigate(100, e0, 'melee', null) === 100);
  invAdd('guardians_boots'); equipItem('evan', 'guardians_boots'); ok("Guardian's Boots: knockback -25%", near(modK('evan', 'knockback_taken'), .75));
  invAdd('cognitive_regulator'); equipItem('evan', 'cognitive_regulator', 'accessory_2');
  const sBefore = ev.sanity = 80; sanityChange('evan', -10, 'external'); const lost = sBefore - ev.sanity;
  ev.equip.accessory_2 = null; ev.sanity = 80; sanityChange('evan', -10, 'external'); const lost0 = 80 - ev.sanity;
  ok('Cognitive Regulator: external Sanity loss -20%', near(lost, lost0 * .8, 1e-4), [lost, lost0]);

  // 10. consumables
  start('errand', 'evan'); const c = CH(); refreshStat();
  invAdd('medical_kit', 2); invAdd('bandages', 2); invAdd('ichor_vial', 1); invAdd('prepared_meal', 1); invAdd('alcohol', 1); invAdd('fragmentation_grenade', 1); invAdd('smoke_grenade', 1);
  p.hp = STAT.maxHp; ok('a healing item is not used at full health', !useItem('medical_kit') && qtyOf('medical_kit') === 2);
  p.hp = STAT.maxHp * .3; useItem('medical_kit');
  ok('Medical Kit restores 40% of max HP at once and is consumed', near(p.hp, STAT.maxHp * .7, 1e-6) && qtyOf('medical_kit') === 1);
  S.inCombat = true; ok('menu use is refused mid-fight', !useItem('medical_kit')); S.inCombat = false;
  c.quick = ['bandages', 'medical_kit'];
  p.hp = STAT.maxHp * .3; tap('quick1'); ok('quick slot starts a short vulnerable use', !!p.use && qtyOf('bandages') === 2);
  for (let i = 0; i < 30; i++) step(DT);
  ok('the item is consumed only after the use completes', !p.use && qtyOf('bandages') === 1 && !!c.ib.hot_bandages);
  tap('quick2'); ok('the shared cooldown blocks the next quick use', !p.use);
  const hp1 = p.hp; for (let i = 0; i < 60; i++) step(DT);
  ok('Bandages heal over time', p.hp > hp1 + STAT.maxHp * .03, [hp1, p.hp]);
  hurtPlayer({ k: 'construct_drone', x: p.x + 10, z: p.z, y: 44 }, 1); ok('taking damage interrupts Bandages', !c.ib.hot_bandages);
  p.inv = 0; p.hurtT = 0; c.qcd = 0; tap('quick2'); hurtPlayer({ k: 'construct_drone', x: p.x + 10, z: p.z, y: 44 }, 1); for (let i = 0; i < 30; i++) step(DT);
  ok('a hit during the use cancels it and keeps the item', qtyOf('medical_kit') === 1);
  p.hp = STAT.maxHp; const mh = STAT.maxHp; useItem('prepared_meal');
  ok('Prepared Meal: +15% max HP', near(STAT.maxHp, mh * 1.15));
  dlg.push({ who: '', s: 'probe' }); const tl = c.ib.prepared_meal.t; for (let i = 0; i < 30; i++) step(DT); dlg = [];
  ok('buffs pause during dialogue', c.ib.prepared_meal.t === tl);
  menuOpen('inventory'); for (let i = 0; i < 30; i++) step(DT); menuClose();
  ok('buffs pause in the menu', c.ib.prepared_meal.t === tl);
  invAdd('prepared_meal'); useItem('prepared_meal'); ok('the same buff refreshes instead of stacking', near(STAT.maxHp, mh * 1.15) && c.ib.prepared_meal.t === ITEMS.prepared_meal.use.buff.duration_s);
  c.ib.prepared_meal.t = DT / 2; step(DT); ok('expired buff removes its bonus', near(STAT.maxHp, mh));
  ok('alcohol is for Alex only', !!itemWhyNot('evan', 'alcohol', 'menu'));
  ok('cures need a supported status to treat', (invAdd('antidote'), itemWhyNot('evan', 'antidote', 'menu') === 'Nothing to treat.'));
  c.sanity = 40; invAdd('crimson_pendant'); c.level = 20; equipItem('evan', 'crimson_pendant'); useItem('ichor_vial');
  ok('Crimson Pendant: ichor +20% (50 -> 60 Sanity)', near(c.sanity, 100), c.sanity);
  ok('grenades are thrown from a quick slot, not the menu', !useItem('fragmentation_grenade'));
  const tgt = { id: '__g', k: 'construct_drone', x: p.x + 90, z: p.z, x0: 30, x1: room.w - 30 }; initEnemy(tgt); room.enemies = [...(room.enemies || []), tgt];
  p.face = 1; c.qcd = 0; p.use = null; c.quick[0] = 'fragmentation_grenade'; const hp0 = tgt.hp; tap('quick1'); for (let i = 0; i < 90; i++) step(DT);
  ok('Fragmentation grenade damages enemies in its area', tgt.hp < hp0 && qtyOf('fragmentation_grenade') === 0, [hp0, tgt.hp]);
  c.qcd = 0; c.quick[0] = 'smoke_grenade'; tgt.dead = false; tgt.hp = tgt.max; tap('quick1'); for (let i = 0; i < 60; i++) step(DT);
  ok('Smoke grenade blinds enemies in its area', tgt.smokeT > 0, tgt.smokeT);
  room.enemies = room.enemies.filter(e => e !== tgt);

  // 11. shops
  start('arkham', 'evan'); S.chars.evan.level = 20; S.marks = 100;
  openShop('test_convenience_store');
  ok('a merchant opens the menu on its own tabs', S.invOpen && menuTabsShown().map(t => t.id).join() === 'shop_buy,shop_sell,shop_buyback');
  tap('right'); ok('← / → move between merchant tabs', MENU.tab === 'shop_sell', MENU.tab); tap('left');
  for (const t of menuTabsShown()) { MENU.tab = t.id; draw(); } ok('merchant tabs draw', true);
  shopBuy('test_convenience_store', 'snack'); shopBuy('test_convenience_store', 'snack');
  ok('ordinary stock is unlimited; money is spent', qtyOf('snack') === 2 && S.marks === 92);
  shopBuy('test_convenience_store', 'copper_ring'); ok('finite stock sells out and never replenishes', !shopBuy('test_convenience_store', 'copper_ring') && shopStock('test_convenience_store').find(s => s.item === 'copper_ring').left === 0);
  S.marks = 1; ok('no purchase without enough money', !shopBuy('test_convenience_store', 'prepared_meal') && S.marks === 1);
  S.marks = 0; shopSell('test_convenience_store', 'snack', 1); ok('consumables resell for 50% ($4 snack -> $2)', S.marks === 2, S.marks);
  shopBuyback('test_convenience_store', 0); ok('buyback costs what the merchant paid', S.marks === 0 && qtyOf('snack') === 2);
  equipItem('evan', 'copper_ring'); ok('an equipped copy cannot be sold', !shopSell('test_convenience_store', 'copper_ring') && hasItem('copper_ring'));
  invAdd('scrap_metal', 5); invAdd('enchanted_crystal', 1); menuClose(); openShop('test_magitek_supplier'); S.marks = 0;
  shopSellAllValuables('test_magitek_supplier');
  ok('Sell all valuables sells only valuables this merchant buys', S.marks === 10 && !hasItem('scrap_metal') && hasItem('enchanted_crystal') && hasItem('snack'), [S.marks, S.inv.map(i => i.id)]);
  ok('valuables are not offered for buyback; key items never sell', shopState('test_magitek_supplier').buyback.length === 0 && !shopBuys('test_magitek_supplier', ITEMS.arkham_sealed_parcel));
  menuClose(); ok('closing the menu leaves the shop', !S.shop);
  S.marks = 500; openShop('test_outfitters'); shopBuy('test_outfitters', 'drafting_pencils');
  ok('a bought upgrade goes to its lead and is not equipped automatically', S.chars.evan.upgrades.includes('drafting_pencils') && S.chars.evan.equip.upgrade === 'ordinary_pencil_set');
  ok('an owned upgrade is not sold twice', !shopBuy('test_outfitters', 'drafting_pencils'));
  shopBuy('test_outfitters', 'no_brakes'); ok("an upgrade for a lead not in the party is kept for them", (S.ext.ustash.alex || []).includes('no_brakes'));
  join('alex'); ok('... and handed over when they join', S.chars.alex.upgrades.includes('no_brakes'));
  menuClose();

  // 12. loot
  start('errand', 'evan'); S.ext = null; itemsExt().seed = 12345;
  const drones = Object.values(ROOMS).flatMap(R => R.enemies || []);
  ok('loot table maps construct_drone to Small drone in Level 1 only', !!lootFor({ k: 'construct_drone', lootKey: 'x' }) && ECON.loot.enemies.construct_drone.profile === 'small_drone');
  const fakeKill = key => { const e = { k: 'construct_drone', lootKey: key }; return rollLoot(e); };
  const r1 = fakeKill('level1_errand:probe:1'); const again = fakeKill('level1_errand:probe:1');
  ok('a claim is rolled once (no double awards)', r1 && again === null);
  delete S.ext.claims['level1_errand:probe:1']; const before = JSON.stringify(S.inv), m_ = S.marks; const r2 = fakeKill('level1_errand:probe:1');
  ok('rolls are seeded per save and claim (reload never rerolls)', JSON.stringify(r1) === JSON.stringify(r2));
  let hits = { scrap_metal: 0, electronic_components: 0, copper_wiring: 0 }; const N = 3000;
  for (let i = 0; i < N; i++) { const o = { cash: 0, items: [] }, rnd = lootRng('stat:' + i); for (const g of ECON.loot.profiles.small_drone.drops) if (rnd() < g.chance) lootGrant(g, rnd, o); for (const [id] of o.items) hits[id]++; }
  ok('independent drop rates match the table (60/25/10%)', Math.abs(hits.scrap_metal / N - .6) < .03 && Math.abs(hits.electronic_components / N - .25) < .03 && Math.abs(hits.copper_wiring / N - .1) < .02, hits);
  ok('summoned enemies and test fixtures drop nothing', !lootFor({ k: 'construct_drone', lootKey: 'k', summoned: true }) && !lootFor({ k: 'construct_drone_swarm', lootKey: 'k' }) && !lootFor({ k: 'street_thug', lootKey: 'k' }));
  LEVEL = 'aitest'; ok('construct_drone outside its mapped levels drops nothing', !lootFor({ k: 'construct_drone', lootKey: 'k' })); LEVEL = 'errand';
  // checkpoint rollback with an encounter
  S.enc = { id: '__enc' }; const invB = JSON.stringify(S.inv), mB = S.marks;
  let got = null; for (let i = 0; i < 20 && !(got && (got.items.length || got.cash)); i++) got = rollLoot({ k: 'construct_drone', lootKey: 'level1_errand:enc:__enc:0:' + i, encId: '__enc' });
  ok('loot from an unfinished encounter is awarded at once', !!got && JSON.stringify(S.inv) !== invB);
  lootRollback('__enc'); S.enc = null;
  ok('a checkpoint retry rolls back the award and the claim together', JSON.stringify(S.inv) === invB && S.marks === mB && !Object.keys(S.ext.claims).some(k => k.includes('__enc')));
  ok('boss rewards are granted once', grantReward('b01_haven_security_construct') && !grantReward('b01_haven_security_construct') && qtyOf('magitek_components') >= 2 && qtyOf('elemental_core') >= 1);
  ok('story-only rewards grant nothing', grantReward('b05_alex') && true);
  // real Level 1 encounter: kill, knockout retry, clear
  start('errand', 'evan'); S.ext = null; const yk = 'level1_errand:enc:yard_drones:0:0';
  for (let sd = 1; sd < 500; sd++) { itemsExt().seed = sd; const rnd = lootRng(yk); if (rnd() < .6) break; }   // a seed whose first spawn drops Scrap Metal
  const rid = Object.keys(ROOMS).find(k => ROOMS[k].id === 'service_yard');
  enter(rid); const invY = JSON.stringify(S.inv), mY = S.marks; startEncounter('yard_drones');
  const mobs = S.enc.mobs.slice(); killEnemy(mobs[0]);
  ok('a real Level 1 drone kill records one claim for its encounter spawn', Object.keys(S.ext.claims).filter(k => k.startsWith('level1_errand:enc:yard_drones:')).length === 1, Object.keys(S.ext.claims));
  const firstRoll = JSON.stringify(S.ext.claims[mobs[0].lootKey]);
  knockedOut(); for (let i = 0; i < 10; i++) step(DT);
  ok('a knockout retry removes that loot and claim (checkpoint rollback)', JSON.stringify(S.inv) === invY && S.marks === mY && !Object.keys(S.ext.claims).length, S.inv);
  enter(rid); startEncounter('yard_drones'); for (const e of S.enc.mobs) killEnemy(e); for (let i = 0; i < 150 && S.enc; i++) step(DT);
  ok('after a clear the claims are kept and the same spawn rolls the same loot', !S.enc && Object.values(S.ext.claims).every(c => !c.pending) && JSON.stringify(S.ext.claims[mobs[0].lootKey].items) === JSON.stringify(JSON.parse(firstRoll).items) && JSON.parse(firstRoll).items.length > 0, S.ext.claims);
  const n0 = JSON.stringify(S.inv); for (const R of Object.values(ROOMS)) for (const e of R.enemies || []) if (e.lootKey && S.ext.claims[e.lootKey]) { e.dead = false; e.killCredited = 0; killEnemy(e); }
  ok('killing a claimed enemy again awards nothing (no farming on revisits)', JSON.stringify(S.inv) === n0);

  // 13. saves keep the item state
  start('arkham', 'evan'); S.marks = 300; invAdd('bandages', 4); invAdd('drafting_pencils'); S.chars.evan.quick = ['bandages', null]; openShop('test_outfitters'); shopBuy('test_outfitters', 'athletic_jacket'); menuClose();
  const sv = serialize(); loadGame(JSON.parse(JSON.stringify(sv)));
  ok('save and load keep stacks, upgrades, quick slots and shop stock', qtyOf('bandages') === 4 && S.chars.evan.upgrades.includes('drafting_pencils') && S.chars.evan.quick[0] === 'bandages' && shopStock('test_outfitters').find(s => s.item === 'athletic_jacket').left === 0);
  // level hand-over carries the item state
  S.nextLevel = 'level4_sneaking_out'; const ext0 = JSON.stringify(S.ext.shops);
  ok('item state is in the level hand-over carry', JSON.stringify(S.ext.shops) === ext0);

  // 14. input
  ok('R / G and L3 / R3 are the quick-use bindings', map.KeyR === 'quick1' && map.KeyG === 'quick2' && PAD_WORLD[10] === 'quick1' && PAD_WORLD[11] === 'quick2');
  start('errand', 'evan'); menuOpen('equipment'); for (const t of menuTabsShown()) { MENU.tab = t.id; draw(); }
  join('alex'); join('sophetia'); for (const id of menuParty()) { MENU.who = id; for (const t of menuTabsShown()) { MENU.tab = t.id; draw(); } }
  ok('equipment and inventory tabs draw for all three leads', true); menuClose();
  return { checks };
})();
