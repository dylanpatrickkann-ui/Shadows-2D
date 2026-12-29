// Game menu probes (design/rules/menu.md). Evaluated inside the engine's block scope (see harness.py).
// Test gear is added to ITEMS here only; no content file is created. Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const tap = k => { pressed = {}; pressed[k] = 1; step(DT); };
  const start = (lvl, hero) => { HERO = hero; begin(lvl); keys = {}; pressed = {}; toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  ITEMS.__test_blade = { id: '__test_blade', name: 'Test blade', kind: 'weapon', description: 'probe', equip: { slot: 'weapon', stats: { attack: 5, strength: 2 } } };
  ITEMS.__test_coat = { id: '__test_coat', name: 'Test coat', kind: 'gear', description: 'probe', equip: { slot: 'body', who: ['evan'], stats: { armor: 4 } } };

  // 1. open / close / freeze
  start('errand', 'evan');
  tap('inv');
  ok('I opens the menu on the Character tab for the controlled hero', S.invOpen && MENU.tab === 'character' && MENU.who === HERO, [S.invOpen, MENU.tab, MENU.who]);
  const x0 = p.x, t0 = t; keys.right = true; for (let i = 0; i < 30; i++) step(DT); keys.right = false;
  ok('the world is paused while the menu is open', p.x === x0, [x0, p.x]);
  draw();
  ok('menu draws with no error and registers hit areas', MENU.hits.length > 5, MENU.hits.length);
  tap('inv'); ok('I closes the menu', !S.invOpen);

  // 2. tabs: registry order, wrap-around, extensibility
  menuOpen('character');
  const ids = menuTabsShown().map(t => t.id);
  ok('default tabs in order', ids.join() === 'character,stats,equipment,inventory,powers,quests', ids);
  tap('left'); ok('← from the first tab wraps to the last', MENU.tab === 'quests', MENU.tab);
  tap('right'); tap('right'); ok('→ moves to the next tab', MENU.tab === 'stats', MENU.tab);
  menuTab({ id: '__probe', label: 'Probe', order: 25, rows: () => [{ header: 1, label: 'H' }, { label: 'a' }, { label: 'b', pick: () => { S.__picked = 1 } }] });
  ok('menuTab() inserts a new tab by order', menuTabsShown().map(t => t.id).indexOf('__probe') === 2);
  tap('right'); draw();
  ok('new list tab: selection skips headers', menuSel(MENU.tabs.find(t => t.id === '__probe'), menuRowsOf(MENU.tabs.find(t => t.id === '__probe'))) === 1);
  tap('down'); tap('use'); ok('↓ then E runs the row pick()', S.__picked === 1);
  tap('down'); ok('selection wraps past the header', MENU.sel.__probe === 1, MENU.sel.__probe);
  menuTab({ id: '__probe', label: 'Probe', order: 25, when: () => false, rows: () => [] });
  ok('when() hides a tab and the menu falls back to a shown one', !menuTabsShown().some(t => t.id === '__probe'));
  MENU.tabs = MENU.tabs.filter(t => t.id !== '__probe'); delete S.__picked;
  menuClose();

  // 3. equipment: gear feeds stats, ownership, combat lock, leaving pockets
  start('arkham', 'evan');
  const base = charStat('evan');
  addItem('__test_blade', 'Test blade', 'probe'); addItem('__test_coat', 'Test coat', 'probe');
  ok('equip a weapon from the menu API', equipItem('evan', '__test_blade') && S.chars.evan.equip.weapon === '__test_blade');
  const st = charStat('evan');
  ok('weapon attack and attribute bonus flow into derived stats', st.str === base.str + 2 && Math.abs(st.atk - (base.atk + (5 + 4) * (CHARS.evan.melee_multiplier ?? 1))) < 1e-6, [base.atk, st.atk, base.str, st.str]);
  ok('STAT refreshed for the controlled hero', Math.abs(STAT.atk - st.atk) < 1e-6);
  equipItem('evan', '__test_coat'); ok('armor gear adds to Armor', Math.abs(charStat('evan').armor - (base.armor + 4)) < 1e-6);
  S.inCombat = true; ok('no gear changes mid-fight (rules.equipment.edit_out_of_combat_only)', !unequip('evan', 'body') && S.chars.evan.equip.body === '__test_coat'); S.inCombat = false;
  S.inv = S.inv.filter(i => i.id !== '__test_coat');
  ok('gear that leaves the pockets stops counting', Math.abs(charStat('evan').armor - base.armor) < 1e-6);
  ok('unequip restores base stats', unequip('evan', 'weapon') && Math.abs(charStat('evan').atk - base.atk) < 1e-6);
  const sv = serialize(); ok('equipment is saved with the character', sv.chars.evan.equip && 'weapon' in sv.chars.evan.equip);
  delete S.chars.evan.equip; ok('old saves without equip still compute stats', Math.abs(charStat('evan').atk - base.atk) < 1e-6);

  // 4. tabs draw for every party member without errors
  for (const lv of ['party', 'errand', 'arkham', 'sneak']) {
    start(lv, lv === 'party' || lv === 'sneak' ? 'alex' : 'evan'); menuOpen();
    for (const id of menuParty()) { MENU.who = id; for (const t of menuTabsShown()) { MENU.tab = t.id; draw(); } }
  }
  ok('every tab draws in four levels', true);
  start('errand', 'evan'); menuOpen('inventory'); draw();
  ok('empty pockets show the lint line', menuRowsOf(MENU.tabs.find(t => t.id === 'inventory')).length === 0);
  menuOpen('powers');
  ok('warlock before Awakening: no power rows', !artOpen('evan') && menuRowsOf(MENU.tabs.find(t => t.id === 'powers')).length === 0);

  // 5. powers: loadout cycling swaps, clear, toggles
  S.flags[CHARS.evan.art_requires_flag] = 1; const ch = S.chars.evan;
  learn('evan', 'shadow_strike', 'art'); ch.loadout = Array(RULES.loadout.active_slots).fill(null); ch.loadout[0] = 'shadow_strike';
  menuOpen('powers'); const rows = menuRowsOf(MENU.tabs.find(t => t.id === 'powers'));
  const slot2 = rows.findIndex(r => /^2 /.test(r.label)); rows[slot2].pick();
  ok('cycling an empty slot moves the Art there (no duplicates)', ch.loadout[1] === 'shadow_strike' && ch.loadout[0] === null, ch.loadout);
  menuRowsOf(MENU.tabs.find(t => t.id === 'powers')).find(r => /^2 /.test(r.label)).alt();
  ok('J clears the slot', ch.loadout.every(a => a === null), ch.loadout);
  menuClose();

  // 6. pointer: tab hit and outside click
  start('errand', 'evan'); menuOpen(); draw();
  const h = MENU.hits.find(q => q.act.tabTo === 'inventory'); menuPointer(h.x + 2, h.y + 2); step(DT);
  ok('tapping a tab switches to it', MENU.tab === 'inventory', MENU.tab);
  menuPointer(5, 5); step(DT); ok('tapping outside the panel closes the menu', !S.invOpen);
  delete ITEMS.__test_blade; delete ITEMS.__test_coat;
  // quests: only the hub the party is in, the current goal on top (author, 2026-12-28)
  { const keepQ = { ...QUESTS }; for (const k in QUESTS) delete QUESTS[k];
    start('errand', 'evan'); const here = levelIdOf('errand'), mk = (id, o) => ({ format: 'shadows2d.quest/1', id, title: id, status: 'implemented', stages: [{ id: 's', title: 'Stage', objectives: [{ id: 'a', type: 'discover', title: 'A', target: { flag: 'zz_a' } }, { id: 'b', type: 'discover', title: 'B', target: { flag: 'zz_b' } }] }], start: { when: { flag: 'zz_go' } }, journal: { summary: 'Why.' }, ...o });
    Object.assign(QUESTS, { zz_here: mk('zz_here', { scope: { level: here } }), zz_main: mk('zz_main', { scope: { level: here }, mandatory: true }), zz_there: mk('zz_there', { scope: { level: 'level3_arkham_park' } }) }); QHUB = null;
    S.goal = 'A goal that is far too long to fit into one row of the list'; S.flags.zz_go = 1; S.flags['quest:zz_there:active'] = 1; for (let i = 0; i < 30; i++) step(DT); S.flags.zz_a = 1; for (let i = 0; i < 30; i++) step(DT);
    const rows = () => menuRowsOf(MENU.tabs.find(t => t.id === 'quests')), lab = () => rows().map(r => r.label + (r.right ? '|' + r.right : '')).join();
    ok('the journal lists this hub only, main before side, with progress', /^Now,.*…,Main,zz_main\|1 \/ 2,Side,zz_here\|1 \/ 2$/.test(lab()), lab());
    ok('a quest of another hub stands still and keeps its flags', !S.flags['quest:zz_there:obj:a'] && !!S.flags['quest:zz_there:active']);
    S.flags.zz_b = 1; for (let i = 0; i < 30; i++) step(DT); ok('finished quests move to Done', /Done,zz_main,zz_here$/.test(lab()), lab());
    menuOpen('quests'); let bad = null; try { for (let i = 0; i < 4; i++) { tap('down'); draw(); } } catch (e) { bad = String(e); } ok('the journal draws every row', !bad, bad); menuClose();
    for (const k in QUESTS) delete QUESTS[k]; Object.assign(QUESTS, keepQ); QHUB = null; }

  return { checks };
})();
