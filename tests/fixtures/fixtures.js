// Shadows 2D reusable test fixtures (Phase 7C; catalog: tests/fixtures/catalog.json; rules: tests/fixtures/README.md).
//
// Evaluated inside the engine's own scope (the regression harness's __ev, or the Studio preview) before a scenario
// script; it installs window.S2D_FIX and returns {ok, fixtures}. Every fixture is noncanonical and in memory only:
// ids start with zz_it_ / zz_, nothing is written to content/ or to a save, and cleanup() removes every registration
// and leaves the page on a real level. The engine's own runtimes (buildLevel, QuestFX, EncounterFX, FollowFX, WalletFX)
// do the work: fixtures only assemble data.
(() => {
  const J = JSON.stringify;
  const clone = v => JSON.parse(J(v));
  const regs = [];                            // [bag, id] registrations to undo
  const keep = (bag, id, v) => { bag[id] = v; regs.push([bag, id]); return id; };
  const DT = 1 / 60;
  const FIX = {
    version: 'shadows2d.fixtures/1',
    DT, clone, keep,
    tick(n = 1) { for (let i = 0; i < n; i++) { if (running) step(DT); } },
    // ---- placement (runtime vs room-JSON coordinates: jx converts a room x to the runtime x)
    place(x, z) { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = 0; },
    placeJ(x) { FIX.place(jx(x), p.z); },
    // ---- encounter definition in a given persistence mode, from the test_utilities master's first encounter
    encounter(id, mode, extra) { return Object.assign(clone(LUT.rooms[0].encounters[0]), { id, persistence: mode }, extra || {}); },
    // ---- an NPC cloned from the test_utilities reader (no dialogue / telepathy / charm / steal unless given)
    npc(id, extra) {
      const reader = LUT.rooms[0].npcs.find(n => n.id === 'practice_reader');
      return Object.assign(clone(reader), { id, telepathy: null, charm: null, steal: null, dialogue: null }, extra || {});
    },
    // ---- the test_utilities reader unchanged except its id (telepathy / charm / steal targets intact)
    reader(id) { return Object.assign(clone(LUT.rooms[0].npcs.find(n => n.id === 'practice_reader')), { id }); },
    // ---- fixture hub: two rooms (yard <-> tavern), markers for followers, one encounter per persistence mode, a
    // follower NPC standing in for a companion (zz_it_rose), crowns as the local currency. opts override any part.
    hub(opts = {}) {
      const L = clone(LUT);
      const yard = L.rooms[0];
      Object.assign(yard, { id: 'zz_yard', name: 'Fixture yard', triggers: [],
        spawns: { start: { x: 120, y: 280 }, from_tavern: { x: 590, y: 280 } }, markers: { door: { x: 520, y: 280 }, post: { x: 150, y: 300 } } });
      yard.npcs = opts.npcs || [FIX.npc('zz_it_rose', { name: 'Rose (fixture)', pos: { x: 160, y: 270 } }), FIX.reader('zz_it_reader')];
      yard.encounters = opts.encounters || [FIX.encounter('zz_once', 'once', { rewards: [{ add_money: { crowns: 10 } }] }), FIX.encounter('zz_rep', 'repeatable', { rewards: [{ add_money: { crowns: 3 } }] }),
        FIX.encounter('zz_reset', 'resettable', { reset_on: ['level_start'] }), FIX.encounter('zz_perm', 'permanent'), FIX.encounter('zz_legacy', undefined)];
      yard.exits = [{ id: 'to_tavern', area: { x: 620, y: 190, w: 35, h: 150 }, to_room: 'zz_tavern', to_spawn: 'from_yard', kind: 'edge' }];
      const tav = clone(yard);
      Object.assign(tav, { id: 'zz_tavern', name: 'Fixture tavern', npcs: [], props: [], markers: { bar: { x: 320, y: 290 } },
        spawns: { from_yard: { x: 70, y: 280 } }, encounters: opts.tavernEncounters || [FIX.encounter('zz_protect', 'once')],
        exits: [{ id: 'to_yard', area: { x: 0, y: 190, w: 35, h: 150 }, to_room: 'zz_yard', to_spawn: 'from_tavern', kind: 'edge' }] });
      L.rooms = [yard, tav];
      const id = opts.id || 'zz_it_hub';
      L.id = id;
      keep(LEVELS, id, { rooms: buildLevel(L, { style: { zz_yard: { grid: [0, 0] }, zz_tavern: { grid: [1, 0] } } }), start: 'zz_yard', spawn: 'start',
        party: opts.party || ['alex', 'evan'], currency: opts.currency || 'crowns', goalText: 'Fixture', title: 'Fixture hub' });
      keep(LEVEL_BY_ID, id, id);
      return id;
    },
    // ---- quests and cinematics registered for the scenario only
    quest(def) { return keep(QUESTS, def.id, Object.assign({ format: 'shadows2d.quest/1', status: 'implemented', design: 'A' }, def)); },
    cine(id, def) { return keep(CINE, id, def); },
    // ---- a clean start on a fixture level (no save, no input, no combat, no dialogue)
    fresh(level = 'zz_it_hub', hero = 'alex') { localStorage.removeItem(SAVE_KEY); HERO = hero; begin(level); keys = {}; pressed = {}; hitstop = 0; dlg = []; S.combatT = 0; S.inCombat = false; },
    // ---- finish the running encounter through the engine's own clear path
    killAll() { const en = S.enc; if (!en) return false; for (const e of en.mobs) { e.dead = true; e.deadT = 2; } updEncounter(); return !S.enc; },
    // ---- inspection helpers
    quests: { state: id => QuestFX.state(id, questHost()), done: id => QuestFX.objectives(id, questHost()).filter(o => o.done).map(o => o.id) },
    encState(id, r = 'zz_yard') { return EncounterFX.state(ROOMS[r].encounters.find(e => e.id === id), r, encHost()); },
    follower: id => (S.followers || []).find(f => f.id === id),
    npcCount: id => Object.values(ROOMS).reduce((n, R) => n + (R.npcs || []).filter(x => x.id === id).length, 0),
    npcRooms: id => Object.keys(ROOMS).filter(k => (ROOMS[k].npcs || []).some(x => x.id === id)),
    exitTo: to => room.exits.find(e => e.to_room === to),
    // ---- states (the same keys as a Studio playtest configuration, applied to the live page; never saved)
    state(cfg) {
      if (cfg.hero) HERO = cfg.hero;
      for (const f of cfg.flags || []) S.flags[f] = 1;
      for (const f of cfg.clear_flags || []) delete S.flags[f];
      if (cfg.wallet && typeof WalletFX !== 'undefined') S.wallet = WalletFX.norm({ ...S.wallet, ...cfg.wallet }, RULES);
      if (cfg.utilities) S.debug = Object.assign(S.debug || {}, { utilities: cfg.utilities.slice() });
      if (cfg.encounter_state) S.debug = Object.assign(S.debug || {}, { encounters: { ...cfg.encounter_state } });
      return true;
    },
    // ---- remove every registration and leave the page on a real level without a save
    cleanup(level = 'utiltest') {
      localStorage.removeItem(SAVE_KEY); if (S) delete S.debug; HERO = 'evan'; begin(level); localStorage.removeItem(SAVE_KEY);
      for (const [bag, id] of regs.splice(0)) delete bag[id];
      return true;
    },
    registrations: () => regs.map(([, id]) => id),
  };
  window.S2D_FIX = FIX;
  return { ok: true, fixtures: Object.keys(FIX).filter(k => typeof FIX[k] === 'function') };
})()
