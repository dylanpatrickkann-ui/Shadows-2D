// Phase 7A runtime scenarios, run inside the engine's own scope by tests/integration/test_phase7a.py (through
// tests/regression/harness.py: real built page, every asset pinned, seeded Math.random).
//
// Everything here is a noncanonical in-memory fixture with a `zz_it_` / `zz_` id: a two-room hub level built from the
// test_utilities master (LUT) with a follower NPC standing in for the Act II prelude's Rose (2.08), a journal quest, an
// escort + protect quest, crowns as the local currency and one encounter per persistence mode. Nothing is written to
// content/. The engine's own runtimes do the work. Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (running) step(DT); } };
  const J = JSON.stringify;
  const fixtures = [];
  const keep = (bag, id, v) => { bag[id] = v; fixtures.push([bag, id]); return id; };
  const H = () => questHost();
  const qs = id => QuestFX.state(id, H());
  const done = id => QuestFX.objectives(id, H()).filter(o => o.done).map(o => o.id);
  const count = id => Object.values(ROOMS).reduce((n, R) => n + (R.npcs || []).filter(x => x.id === id).length, 0);
  const where = id => Object.keys(ROOMS).filter(k => (ROOMS[k].npcs || []).some(x => x.id === id));
  const F = id => (S.followers || []).find(f => f.id === id);
  const PX = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = 0; };
  const PJ = x => PX(jx(x), p.z);   // JSON x (room coordinates); exits: yard 620-655, tavern 0-35
  const t0 = performance.now();

  // ---------------------------------------------------------------- fixture hub level (from the test_utilities master)
  const L = JSON.parse(J(LUT));
  const reader = L.rooms[0].npcs.find(n => n.id === 'practice_reader');
  const enc0 = L.rooms[0].encounters[0];
  const yard = L.rooms[0];
  yard.id = 'zz_yard'; yard.name = 'Fixture yard'; yard.triggers = [];
  yard.spawns = { start: { x: 120, y: 280 }, from_tavern: { x: 590, y: 280 } };
  yard.markers = { door: { x: 520, y: 280 }, post: { x: 150, y: 300 } };
  yard.npcs = [Object.assign(JSON.parse(J(reader)), { id: 'zz_it_rose', name: 'Rose (fixture)', pos: { x: 160, y: 270 }, telepathy: null, charm: null, steal: null, dialogue: null }),
               Object.assign(JSON.parse(J(reader)), { id: 'zz_it_reader' })];
  const encOf = (id, mode, extra) => Object.assign(JSON.parse(J(enc0)), { id, persistence: mode }, extra || {});
  yard.encounters = [encOf('zz_once', 'once', { rewards: [{ add_money: { crowns: 10 } }] }), encOf('zz_rep', 'repeatable', { rewards: [{ add_money: { crowns: 3 } }] }),
                     encOf('zz_reset', 'resettable', { reset_on: ['level_start'] }), encOf('zz_perm', 'permanent'), encOf('zz_legacy', undefined)];
  yard.exits = [{ id: 'to_tavern', area: { x: 620, y: 190, w: 35, h: 150 }, to_room: 'zz_tavern', to_spawn: 'from_yard', kind: 'edge' }];
  const tav = JSON.parse(J(yard));
  Object.assign(tav, { id: 'zz_tavern', name: 'Fixture tavern', npcs: [], props: [], markers: { bar: { x: 320, y: 290 } },
    spawns: { from_yard: { x: 70, y: 280 } }, encounters: [encOf('zz_protect', 'once')],
    exits: [{ id: 'to_yard', area: { x: 0, y: 190, w: 35, h: 150 }, to_room: 'zz_yard', to_spawn: 'from_tavern', kind: 'edge' }] });
  L.rooms = [yard, tav];
  L.id = 'zz_it_hub';
  keep(LEVELS, 'zz_it_hub', { rooms: buildLevel(L, { style: { zz_yard: { grid: [0, 0] }, zz_tavern: { grid: [1, 0] } } }), start: 'zz_yard', spawn: 'start',
    party: ['alex', 'evan'], currency: 'crowns', goalText: 'Fixture', title: 'Fixture hub' });
  keep(LEVEL_BY_ID, 'zz_it_hub', 'zz_it_hub');
  const exitTo = room_ => room.exits.find(e => e.to_room === room_);
  const fresh = (hero = 'alex') => { localStorage.removeItem(SAVE_KEY); HERO = hero; begin('zz_it_hub'); keys = {}; pressed = {}; hitstop = 0; dlg = []; S.combatT = 0; S.inCombat = false; };
  const killAll = () => { const en = S.enc; if (!en) return false; for (const e of en.mobs) { e.dead = true; e.deadT = 2; } updEncounter(); return !S.enc; };
  const encState = (id, r = 'zz_yard') => EncounterFX.state(ROOMS[r].encounters.find(e => e.id === id), r, encHost());

  // ================================================================ 1. character-specific ability progression
  fresh('alex');
  S.flags.awakening_alex = 1; S.flags.awakening_evan = 1;
  ok('1. telekinesis follows Awakening for both leads', utilityUnlocked('alex', 'telekinesis') && utilityUnlocked('evan', 'telekinesis'));
  ok('1. telepathy is locked for both at Awakening (G1: Alex Ch5, Evan Ch6)', !utilityUnlocked('alex', 'telepathy') && !utilityUnlocked('evan', 'telepathy'));
  const rd = () => room.npcs.find(n => n.id === 'zz_it_reader');
  PX(rd().x, rd().z);
  const u0 = useUtility('telepathy', rd());
  ok('1. a locked telepathy target is refused (powers_locked), no minigame opens', !u0.ok && u0.reason === 'powers_locked' && !S.utilityModal, u0);
  saveGame(); const preUnlock = JSON.parse(localStorage.getItem(SAVE_KEY));
  runEffects([{ set_flag: 'power_telepathy_send_alex' }]);
  ok('1. Fang\'s Point flag unlocks Alex\'s telepathy only', utilityUnlocked('alex', 'telepathy') && !utilityUnlocked('evan', 'telepathy'));
  ok('1. character switch: Evan still cannot read thoughts', switchChar('evan') && HERO === 'evan' && !utilityUnlocked(HERO, 'telepathy') && useUtility('telepathy', rd()).reason === 'powers_locked');
  ok('1. switching back keeps Alex\'s unlock', switchChar('alex') && utilityUnlocked(HERO, 'telepathy'));
  ok('1. save restoration: a save from before the scene does not grant the power', loadGame(preUnlock) && !utilityUnlocked('alex', 'telepathy'));
  runEffects([{ set_flag: 'power_telepathy_send_alex' }, { checkpoint: true }]);
  ok('1. checkpoint restoration keeps an unlock earned before the checkpoint', loadGame() && utilityUnlocked('alex', 'telepathy') && !utilityUnlocked('evan', 'telepathy'));
  S.debug = { utilities: ['evan:telepathy'] };
  ok('1. Studio playtest override unlocks without flags and never saves', utilityUnlocked('evan', 'telepathy') && !S.flags.power_telepathy_evan && saveGame() === false);
  delete S.debug;
  ok('1. override removed: Evan locked again', !utilityUnlocked('evan', 'telepathy'));
  ok('1. Powers tab lists the locked talent as not yet available', (() => { MENU.who = 'evan'; const rows = MENU.tabs.find(t => t.id === 'powers').rows('evan'); const r = rows.find(x => x.label === 'Telepathy'); return r && r.dim && r.right === 'not yet'; })());

  // ================================================================ 2. quest journal
  keep(QUESTS, 'zz_it_journal', { format: 'shadows2d.quest/1', id: 'zz_it_journal', title: 'Fixture: journal', status: 'implemented', design: 'A', lead: 'alex',
    scope: { level: 'zz_it_hub', hub: 'ZZ1' }, category: 'side', mandatory: false, notify: true, items: ['zz_it_token'],
    journal: { summary: 'Fixture summary.', completed: 'Fixture done.' },
    stages: [{ id: 'one', title: 'First things', objectives: [
      { id: 'talk', type: 'condition', title: 'Talk to the fixture', complete_if: { flag: 'zz_j_talk' } },
      { id: 'extra', type: 'condition', title: 'Optional detour', optional: true, complete_if: { flag: 'zz_j_extra' } },
      { id: 'secret', type: 'condition', title: 'Secret discovery', hidden: true, optional: true, complete_if: { flag: 'zz_j_secret' } }] },
      { id: 'two', title: 'Second stage', objectives: [{ id: 'finish', type: 'condition', title: 'Future step', complete_if: { flag: 'zz_j_finish' } }] }] });
  keep(QUESTS, 'zz_it_main', { format: 'shadows2d.quest/1', id: 'zz_it_main', title: 'Fixture: main', status: 'implemented', design: 'A', category: 'main', mandatory: true, notify: false,
    scope: { hub: 'ZZ1' }, objectives: [{ id: 'go', type: 'condition', title: 'Main step', complete_if: { flag: 'zz_never' } }] });
  keep(QUESTS, 'zz_it_evan', { format: 'shadows2d.quest/1', id: 'zz_it_evan', title: 'Fixture: other route', status: 'implemented', design: 'A', lead: 'sophetia', notify: false,
    objectives: [{ id: 'x', type: 'condition', complete_if: { flag: 'zz_never' } }] });
  keep(QUESTS, 'zz_it_unseen', { format: 'shadows2d.quest/1', id: 'zz_it_unseen', title: 'Fixture: not yet offered', status: 'implemented', design: 'A', notify: false,
    objectives: [{ id: 'x', type: 'condition', complete_if: { flag: 'zz_never' } }] });
  fresh('alex');
  const jr = () => QuestFX.journal(H(), { tracked: jrTracked() });
  ok('2. nothing started: the journal is empty (available quests stay undiscovered)', jr().length === 0, jr().map(q => q.id));
  runEffects([{ quest: { start: 'zz_it_journal' } }, { quest: { start: 'zz_it_main' } }]);
  S.party = ['alex'];
  let j = jr(), jq = j.find(q => q.id === 'zz_it_journal');
  ok('2. active quests listed, main first; other routes and unoffered quests hidden', j.map(q => q.id).join() === 'zz_it_main,zz_it_journal', j.map(q => q.id));
  ok('2. objectives: current stage only, optional marked, hidden objective concealed', jq && jq.objectives.map(o => o.id + (o.optional ? '?' : '')).join() === 'talk,extra?', jq && jq.objectives);
  ok('2. mandatory/optional, lead, hub, stage title and description come from the quest', jq.mandatory === false && j[0].mandatory === true && jq.lead === 'alex' && jq.hub === 'ZZ1' && jq.stage === 'First things' && jq.text === 'Fixture summary.');
  runEffects([{ give_item: 'ichor_vial' }]);
  QUESTS.zz_it_journal.items = ['ichor_vial'];
  ok('2. quest items carried are listed', jr().find(q => q.id === 'zz_it_journal').items.includes('ichor_vial'));
  QUESTS.zz_it_journal.items = ['zz_it_token'];
  runEffects([{ set_flag: 'zz_j_secret' }]); tick(15);
  ok('2. a hidden objective appears once completed', jr().find(q => q.id === 'zz_it_journal').objectives.some(o => o.id === 'secret' && o.done));
  menuOpen('journal');
  const rows = MENU.tabs.find(t => t.id === 'journal').rows();
  ok('2. menu tab: hub headers and quest rows', rows[0].header && /Active · Hub ZZ1/.test(rows[0].label) && rows.some(r => /Fixture: journal/.test(r.label || '')), rows.map(r => r.label));
  const jrow = rows.find(r => /Fixture: journal/.test(r.label || ''));
  jrow.pick();
  ok('2. tracking: E tracks the quest (UI preference, not progression)', jrTracked() === 'zz_it_journal' && !Object.keys(S.flags).some(f => /track/.test(f)));
  let drew = true; try { drawMenu(); jrow.detail({ x: 500, y: 100, w: 360, h: 380 }); } catch (e) { drew = String(e); }
  menuClose();
  try { drawUI(); } catch (e) { drew = String(e); }
  ok('2. journal tab, detail panel and HUD tracker draw without errors', drew === true, drew);
  runEffects([{ set_flag: 'zz_j_talk' }]); tick(15);
  ok('2. stage advances: the next stage objective appears, finished one ticked', (() => { const q = jr().find(x => x.id === 'zz_it_journal'); return q.stage === 'Second stage' && q.objectives.some(o => o.id === 'finish' && !o.done) && q.objectives.some(o => o.id === 'talk' && o.done); })());
  ok('2. objective notification for the tracked quest', /Objective complete: Talk to the fixture/.test(toast.s) || /Objective complete/.test(toast.s), toast.s);
  saveGame(); const jBefore = J(jr());
  ok('2. save/load: journal and tracking identical (derived from flags)', loadGame() && J(jr()) === jBefore && jrTracked() === 'zz_it_journal');
  switchChar('evan'); S.party = ['evan', 'alex'];
  ok('2. character transition: the lead-specific quest stays while its lead is in the party', jr().some(q => q.id === 'zz_it_journal'));
  S.party = ['evan'];
  ok('2. ...and is hidden when the route\'s lead is not (no cross-route leaks)', !jr().some(q => q.id === 'zz_it_journal'));
  S.party = ['alex', 'evan']; switchChar('alex');
  runEffects([{ set_flag: 'zz_j_finish' }]); tick(15);
  j = jr(); jq = j.find(q => q.id === 'zz_it_journal');
  ok('2. completed quest moves to Completed with its completion text, tracking released', jq.section === 'completed' && jq.text === 'Fixture done.' && jrTracked() === null);
  menuOpen('journal');
  MENU.tabs.find(t => t.id === 'journal').rows().find(r => /Fixture: journal/.test(r.label || '')).alt();
  menuClose();
  ok('2. completed quests can be archived (quest state archive)', qs('zz_it_journal') === 'archived' && jr().find(q => q.id === 'zz_it_journal').section === 'archived');

  // ================================================================ 3. followers
  fresh('alex');
  runEffects([{ follower: { add: 'zz_it_rose', distance: 40, transitions: ['zz_tavern', 'zz_yard'] } }]);
  const rose = () => room.npcs.find(n => n.id === 'zz_it_rose');
  ok('3. assign: the NPC becomes a follower; not a party member', F('zz_it_rose') && F('zz_it_rose').state === 'follow' && !S.party.includes('zz_it_rose') && rose() && rose().follower);
  PX(jx(560), rose().z); const d0 = Math.hypot(p.x - rose().x, p.z - rose().z);
  tick(240);
  const d1 = Math.hypot(p.x - rose().x, p.z - rose().z);
  ok('3. follows the active player to the configured distance and faces them', d1 < d0 && d1 <= 40 * K * 1.25 && rose().face === 1, { d0, d1, face: rose().face });
  // obstruction: a wall between the follower and the leader (narrow passage), then a long gap (fell behind)
  room.blocks.push({ x: jx(380), z: zr()[0] - 50, w: 12, d: 400, h: 200, k: 'zz_wall' });
  PX(jx(200), rose().z); const rj0 = S.folRejoins || 0; tick(150);
  ok('3. blocked by an obstacle it rejoins behind the leader instead of sticking', (S.folRejoins || 0) > rj0 && Math.hypot(p.x - rose().x, p.z - rose().z) < 120, { rj: S.folRejoins, x: rose().x, px: p.x });
  room.blocks = room.blocks.filter(b => b.k !== 'zz_wall');
  ok('3. never duplicated', count('zz_it_rose') === 1);
  // waiting, rejoining
  runEffects([{ follower: { wait: 'zz_it_rose' } }]); const wx = rose().x; PJ(100); tick(60);
  ok('3. wait: holds position while the leader walks away', Math.abs(rose().x - wx) < 0.01 && F('zz_it_rose').state === 'wait');
  runEffects([{ follower: { follow: 'zz_it_rose' } }]); tick(180);
  ok('3. rejoin: follows again on command', Math.hypot(p.x - rose().x, p.z - rose().z) <= 40 * K * 1.3, { px: p.x, pz: p.z, rx: rose().x, rz: rose().z, f: F('zz_it_rose'), face: p.face });
  // named destination marker
  let arrived = null; const hook0 = evHook; evHook = (t, d) => { if (t === 'follower_arrive') arrived = arrived || d; return hook0(t, d); };
  runEffects([{ follower: { goto: 'zz_it_rose', marker: 'post' } }]); tick(300);
  evHook = hook0;
  ok('3. goto a named marker: walks there, waits, fires follower_arrive {marker}', F('zz_it_rose').state === 'wait' && arrived && arrived.marker === 'post' && Math.abs(rose().x - ROOMS.zz_yard.markers.post.x) < 12, { arrived, f: F('zz_it_rose') });
  runEffects([{ follower: { follow: 'zz_it_rose' } }]); tick(120);
  // room transitions (explicitly permitted)
  PJ(560); takeExit(exitTo('zz_tavern')); tick(5);
  ok('3. permitted room transition: arrives with the leader, one instance, in the new room', rk === 'zz_tavern' && J(where('zz_it_rose')) === J(['zz_tavern']) && F('zz_it_rose').room === 'zz_tavern' && count('zz_it_rose') === 1, where('zz_it_rose'));
  // save / checkpoint restoration
  runEffects([{ checkpoint: true }]); const fs0 = J({ room: F('zz_it_rose').room, x: Math.round(F('zz_it_rose').x), s: F('zz_it_rose').state });
  ok('3. checkpoint restoration: same room, place and state, one instance', loadGame() && J({ room: F('zz_it_rose').room, x: Math.round(F('zz_it_rose').x), s: F('zz_it_rose').state }) === fs0 && count('zz_it_rose') === 1 && where('zz_it_rose')[0] === 'zz_tavern', { fs0, now: F('zz_it_rose'), where: where('zz_it_rose') });
  // temporary cinematic control
  keep(CINE, 'zz_it_rose_cine', { id: 'zz_it_rose_cine', room: 'zz_tavern', letterbox: false, actors: { rose: { npc: 'zz_it_rose' } }, intro: [{ move: { actor: 'rose', x: 400, t: 0.3 } }, { hold: 0.2 }], end: [] });
  const fx0 = F('zz_it_rose').x; startCine('zz_it_rose_cine'); let moved = false; for (let i = 0; i < 40 && S.cine; i++) { tick(1); if (Math.abs(rose().x - jx(400)) < 2) moved = true; }
  for (let i = 0; i < 200 && S.cine; i++) tick(1); tick(3);
  ok('3. temporary cinematic control: the cinematic moves the NPC, then the follower resumes from the restored spot', moved && !S.cine && F('zz_it_rose').state === 'follow' && count('zz_it_rose') === 1, { moved, x: rose().x, fx0 });
  // separation and reunion (transition not permitted)
  F('zz_it_rose').transitions = ['zz_tavern'];
  PJ(100); takeExit(exitTo('zz_yard')); tick(5);
  ok('3. scripted separation: a room the follower may not enter leaves it behind (separated), not lost', rk === 'zz_yard' && F('zz_it_rose').state === 'separated' && J(where('zz_it_rose')) === J(['zz_tavern']));
  PJ(560); takeExit(exitTo('zz_tavern')); const r0 = F('zz_it_rose'); PX(r0.x + 20, r0.z); tick(3);
  ok('3. reunion: walking up to a separated follower rejoins it', F('zz_it_rose').state === 'follow');
  // conditional availability
  F('zz_it_rose').avail = { flag: 'zz_rose_ok' }; const ax = rose().x; PJ(400); tick(60);
  ok('3. conditional availability: holds while its condition is false', Math.abs(rose().x - ax) < 0.01);
  runEffects([{ set_flag: 'zz_rose_ok' }]); tick(200);
  ok('3. ...follows once it holds', Math.abs(rose().x - ax) > 20);
  // dismissal
  runEffects([{ follower: { dismiss: 'zz_it_rose' } }]); const dx = rose().x; PJ(100); tick(60);
  ok('3. dismissal: stops following, stays where it stood (not deleted)', F('zz_it_rose').state === 'dismissed' && rose() && Math.abs(rose().x - dx) < 0.01 && count('zz_it_rose') === 1);
  takeExit(exitTo('zz_yard')); tick(3);
  ok('3. dismissed follower does not change rooms', J(where('zz_it_rose')) === J(['zz_tavern']));
  ok('3. follower state is a condition', cond({ follower: { id: 'zz_it_rose', state: 'dismissed' } }) && !cond({ follower: { id: 'zz_it_rose', with_leader: true } }));

  // ================================================================ 4. escort and protect objectives
  keep(QUESTS, 'zz_it_escort', { format: 'shadows2d.quest/1', id: 'zz_it_escort', title: 'Fixture: escort', status: 'implemented', design: 'A', notify: false, lead: 'alex',
    stages: [{ id: 'walk', objectives: [
        { id: 'door', type: 'escort', title: 'Bring her to the door', target: { npc: 'zz_it_rose', room: 'zz_yard', marker: 'door' } },
        { id: 'inside', type: 'escort', title: 'Into the tavern', requires: ['door'], target: { npc: 'zz_it_rose', room: 'zz_tavern' } }] },
      { id: 'guard', objectives: [{ id: 'protect', type: 'protect', title: 'Keep her safe', target: { npc: 'zz_it_rose', room: 'zz_tavern', encounter: 'zz_protect' },
          fail_if: { follower: { id: 'zz_it_rose', state: 'separated' } }, retry: true, on_fail: [{ set_flag: 'zz_esc_retry' }, { follower: { follow: 'zz_it_rose' } }] }] }],
    rewards: [{ add_money: { crowns: 7 } }], on_complete: [{ cinematic: 'zz_it_outro7' }] });
  keep(CINE, 'zz_it_outro7', { id: 'zz_it_outro7', room: 'zz_tavern', letterbox: true, once: true, intro: [{ hold: 0.3 }], end: [{ set_flag: 'zz_outro7_seen' }] });
  fresh('alex');
  runEffects([{ follower: { add: 'zz_it_rose', transitions: true } }, { quest: { start: 'zz_it_escort' } }]);
  PJ(300); tick(120);
  ok('4. escort: a later checkpoint cannot complete before the first', !done('zz_it_escort').includes('inside'));
  saveGame();
  ok('4. interrupted escort: reload mid-escort keeps quest and follower consistent', loadGame() && qs('zz_it_escort') === 'active' && F('zz_it_rose') && F('zz_it_rose').state === 'follow' && count('zz_it_rose') === 1);
  const door = ROOMS.zz_yard.markers.door; PX(door.x + 30, door.z); tick(200);
  ok('4. intermediate checkpoint: reached when the follower reaches the marker', done('zz_it_escort').includes('door'), { done: done('zz_it_escort'), f: F('zz_it_rose'), door });
  PJ(560); takeExit(exitTo('zz_tavern')); tick(5);
  ok('4. destination: arriving with the follower completes the escort stage', done('zz_it_escort').includes('inside'));
  // protect: failure (the follower left behind) with approved retry, then success
  PJ(300); tick(60); runEffects([{ start_encounter: 'zz_protect' }]);
  F('zz_it_rose').state = 'separated'; tick(15);
  ok('4. explicit failure condition fires once, retry restores the follower, objective stays open', S.flags.zz_esc_retry && qs('zz_it_escort') === 'active' && !done('zz_it_escort').includes('protect') && F('zz_it_rose').state === 'follow');
  const c0 = WalletFX.balance(S, 'crowns');
  killAll(); tick(30);
  ok('4. protect: clearing the encounter with the follower present completes it; quest completes', done('zz_it_escort').includes('protect') && qs('zz_it_escort') === 'completed', { st: qs('zz_it_escort'), done: done('zz_it_escort') });
  for (let i = 0; i < 300 && (S.cine || S.cineQ); i++) tick(1);
  ok('4. cinematic completion and currency reward (crowns) paid once', S.flags.zz_outro7_seen && WalletFX.balance(S, 'crowns') === c0 + 7, { seen: S.flags.zz_outro7_seen, c: WalletFX.balance(S, 'crowns') - c0 });
  saveGame(); loadGame(); runEffects([{ quest: { complete: 'zz_it_escort' } }]);
  ok('4. reload + repeated completion: no second reward', WalletFX.balance(S, 'crowns') === c0 + 7);
  // protect guard: a follower not with the leader does not count
  keep(QUESTS, 'zz_it_guard', { format: 'shadows2d.quest/1', id: 'zz_it_guard', title: 'Fixture: guard', status: 'implemented', design: 'A', notify: false,
    objectives: [{ id: 'p', type: 'protect', target: { npc: 'zz_it_rose', room: 'zz_yard', encounter: 'zz_rep' } }] });
  fresh('alex'); runEffects([{ follower: { add: 'zz_it_rose' } }, { quest: { start: 'zz_it_guard' } }, { follower: { dismiss: 'zz_it_rose' } }, { start_encounter: 'zz_rep' }]); killAll(); tick(10);
  ok('4. protect without the follower present does not complete', qs('zz_it_guard') === 'active');

  // ================================================================ 5. currency
  fresh('alex');
  ok('5. the fixture hub\'s local currency is crowns; HUD says crowns', S.cur === 'crowns' && WalletFX.format(S.cur, S.marks, RULES) === '0 crowns');
  runEffects([{ add_marks: 4 }]);
  ok('5. legacy marks effects use the local currency (no conversion, dollars untouched)', J(S.wallet) === J({ dollars: 0, crowns: 4 }), S.wallet);
  runEffects([{ add_money: { dollars: 6 } }]);
  ok('5. currency-specific reward keeps balances separate', J(S.wallet) === J({ dollars: 6, crowns: 4 }));
  runEffects([{ take_money: { crowns: 2, dollars: 99 } }]);
  ok('5. atomic price: an unaffordable mixed price charges nothing', J(S.wallet) === J({ dollars: 6, crowns: 4 }));
  runEffects([{ take_money: { crowns: 3 } }]);
  ok('5. a crowns price charges crowns only', J(S.wallet) === J({ dollars: 6, crowns: 1 }));
  ok('5. currency conditions', cond({ money_gte: { dollars: 6 } }) && !cond({ money_gte: { crowns: 2 } }) && cond({ money_lt: { crowns: 2 } }) && cond({ marks_gte: 1 }) && !cond({ marks_gte: 2 }));
  runEffects([{ add_money: { crowns: -5 } }]);
  ok('5. a negative amount never drives a balance below zero', S.wallet.crowns === 1);
  ok('5. item prices: prices map and legacy price_marks (local currency)', itemPriceText({ prices: { crowns: 12 } }) === '12 crowns' && itemPriceText({ price_marks: 20 }) === '20 crowns' && itemPriceText({}) === '');
  ok('5. dialogue text token {marks} shows the local currency', fmt('{marks}') === '1 crown');
  saveGame();
  ok('5. save/load keeps both wallets', loadGame() && J(S.wallet) === J({ dollars: 6, crowns: 1 }));
  const legacy = { save_version: 1, campaign: CAMPAIGN.id, level: 'level3_arkham_park', hero: 'evan', party: ['evan'], chars: {}, flags: {}, marks: 37, earned: 0, inv: [], seen: {},
    rosters: { rose: { inv: [], marks: 5, earned: 0 } } };
  const mig = migrate(legacy);
  ok('5. save migration: a pre-7A marks save becomes a dollars wallet (Haven level), rosters too, nothing converted',
    mig && mig.save_version === CAMPAIGN.save_version && J(mig.wallet) === J({ dollars: 37, crowns: 0 }) && mig.marks === undefined && J(mig.rosters.rose.wallet) === J({ dollars: 5, crowns: 0 }), mig);
  ok('5. Haven levels stay in dollars', WalletFX.local(LEVELS.arkham, RULES) === 'dollars' && WalletFX.local(LEVELS.errand, RULES) === 'dollars');

  // ================================================================ 6. persistent encounter completion
  fresh('alex');
  const cr = () => WalletFX.balance(S, 'crowns');
  ok('6. unstarted', encState('zz_once') === 'unstarted' && encState('zz_legacy') === 'unstarted');
  runEffects([{ checkpoint: true }]); const cpSave = localStorage.getItem(SAVE_KEY);
  runEffects([{ start_encounter: 'zz_once' }]);
  ok('6. active while it runs', encState('zz_once') === 'active');
  killAll();
  ok('6. once: cleared, reward paid', encState('zz_once') === 'cleared' && cr() === 10);
  runEffects([{ start_encounter: 'zz_once' }]);
  ok('6. a cleared nonrepeatable encounter does not start again', !S.enc && cr() === 10);
  takeExit(exitTo('zz_tavern')); tick(3); PJ(300); takeExit(ROOMS.zz_tavern.exits[0]); tick(3); PJ(300); runEffects([{ start_encounter: 'zz_once' }]);
  ok('6. ...nor on an ordinary revisit', !S.enc);
  saveGame();
  ok('6. completion survives save restoration, reward not repaid', loadGame() && encState('zz_once') === 'cleared' && cr() === 10);
  loadGame(JSON.parse(cpSave));
  ok('6. checkpoint rollback follows the existing rule (flags and wallet roll back together; no duplicate reward)', encState('zz_once') === 'unstarted' && cr() === 0);
  runEffects([{ start_encounter: 'zz_once' }]); killAll();
  ok('6. after the rollback the encounter can be fought again; its reward pays once in this timeline', encState('zz_once') === 'cleared' && cr() === 10);
  runEffects([{ start_encounter: 'zz_rep' }]); killAll(); runEffects([{ start_encounter: 'zz_rep' }]);
  ok('6. repeatable: starts again after a clear', !!S.enc && S.enc.id === 'zz_rep' && encState('zz_rep') === 'active');
  killAll();
  ok('6. repeatable rewards still pay exactly once', cr() === 13);
  runEffects([{ start_encounter: 'zz_reset' }]); killAll(); runEffects([{ start_encounter: 'zz_reset' }]);
  ok('6. resettable: cleared stays down until reset', !S.enc && encState('zz_reset') === 'resettable');
  runEffects([{ encounter: { reset: 'zz_yard/zz_reset' } }, { start_encounter: 'zz_reset' }]);
  ok('6. ...the reset effect re-arms it', !!S.enc && S.enc.id === 'zz_reset'); killAll();
  runEffects([{ start_encounter: 'zz_perm' }]); killAll(); runEffects([{ encounter: { reset: 'zz_yard/zz_perm' } }, { start_encounter: 'zz_perm' }]);
  ok('6. permanent: completed, reset refused', !S.enc && encState('zz_perm') === 'completed');
  runEffects([{ start_encounter: 'zz_legacy' }]); killAll(); runEffects([{ start_encounter: 'zz_legacy' }]);
  ok('6. legacy (no persistence field): unchanged behaviour, may start again', !!S.enc && S.enc.id === 'zz_legacy'); killAll();
  saveGame(); const s1 = localStorage.getItem(SAVE_KEY);
  begin('zz_it_hub'); localStorage.setItem(SAVE_KEY, s1); loadGame();
  ok('6. level start re-arms resettable encounters configured reset_on level_start (on a fresh level start only)', encState('zz_reset') === 'resettable');
  reset({ ...JSON.parse(s1), hp: 100, from: 'zz_it_hub' });
  ok('6. ...and a level start with carried state re-arms it, keeping once/permanent clears', encState('zz_reset') === 'unstarted' && encState('zz_once') === 'cleared' && encState('zz_perm') === 'completed', [encState('zz_reset'), encState('zz_once'), encState('zz_perm')]);
  ok('6. encounter state is a condition', cond({ encounter: { room: 'zz_yard', id: 'zz_once', state: 'cleared' } }) && cond({ encounter: { room: 'zz_yard', id: 'zz_perm' } }) && !cond({ encounter: { room: 'zz_yard', id: 'zz_reset' } }));
  const k = EncounterFX.key('zz_it_hub', 'zz_yard', 'zz_once'); const fl0 = J(S.flags);
  S.debug = { encounters: { [k]: 'unstarted' } };
  runEffects([{ start_encounter: 'zz_once' }]);
  ok('6. Studio playtest override: inspect and force without touching flags or saves', !!S.enc && J(S.flags) === fl0 && saveGame() === false && EncounterFX.list(ROOMS, encHost()).some(r => r.key === k));
  S.enc = null; room.encounters.forEach(e => { e.active = false; }); delete S.debug;
  keep(QUESTS, 'zz_it_encq', { format: 'shadows2d.quest/1', id: 'zz_it_encq', title: 'Fixture: encounter quest', status: 'implemented', design: 'A', notify: false,
    objectives: [{ id: 'c', type: 'condition', complete_if: { encounter: { room: 'zz_yard', id: 'zz_once' } } }] });
  runEffects([{ quest: { start: 'zz_it_encq' } }]); tick(15);
  ok('6. quest dependency on a persisted clear stays synchronized after reload', qs('zz_it_encq') === 'completed' && (saveGame(), loadGame()) && qs('zz_it_encq') === 'completed');

  // ================================================================ 7. save format: still one store
  ok('7. the save adds wallet / followers only (no second progression store)', Object.keys(serialize()).every(k => ['save_version', 'campaign', 'level', 'hero', 'party', 'chars', 'flags', 'wallet', 'earned', 'inv', 'seen', 'cp', 'goal', 'followers', 'appearance', 'expressions', 'rosters'].includes(k)), Object.keys(serialize()));

  // ---------------------------------------------------------------- clean up (leave the page on a real level first)
  localStorage.removeItem(SAVE_KEY); HERO = 'evan'; begin('utiltest'); localStorage.removeItem(SAVE_KEY);
  for (const [bag, id] of fixtures) delete bag[id];
  ok('performance: scenarios ran', true);
  return { checks, ms: Math.round(performance.now() - t0) };
})()
