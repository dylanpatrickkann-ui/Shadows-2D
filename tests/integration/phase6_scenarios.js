// Phase 6D cross-system scenarios, run inside the engine's own scope by tests/integration/test_phase6_integration.py
// (through tests/regression/harness.py: real built page, every asset pinned, seeded Math.random).
//
// Every quest, dialogue, event and cinematic here is an in-memory fixture with a `zz_it_` id on the noncanonical practice
// levels (test_utilities 'utiltest', test_enemy_ai 'aitest'). Nothing is written to content/, no canonical quest is
// created, and the engine's own runtimes (dialogue input, QuestFX, events, cinematics, encounters, save/load,
// checkpoints, party switching) do all the work. Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { if (running) step(DT); } };
  const adv = () => { pressed.use = 1; tick(1); };
  const pick = i => { pressed.pick = i; tick(1); };
  const closeAll = (max = 40) => { let n = 0; while (dlg.length && n++ < max) { if (dlg[0].ch) pick(dlg[0].ch.length - 1); else adv(); } tick(2); };
  const choose = text => { let g = 0; while (dlg.length && !dlg[0].ch && g++ < 20) adv(); const c = dlg[0]?.ch || []; const i = c.findIndex(x => x[0] === text); if (i < 0) return false; pick(i); return true; };
  const until = (pred, max = 1200) => { let g = 0; while (!pred() && g++ < max && running) step(DT); return pred(); };
  const H = () => questHost();
  const qs = id => QuestFX.state(id, H());
  const done = id => QuestFX.objectives(id, H()).filter(o => o.done).map(o => o.id);
  const J = JSON.stringify;
  const fixtures = [];
  const keep = (bag, id, v) => { bag[id] = v; fixtures.push([bag, id]); return id; };

  // ---------------------------------------------------------------- fixtures (noncanonical; removed at the end)
  const spk = { reader: { name: 'Practice volunteer', portrait: false } };
  regDialogue({ id: 'zz_it_giver', speakers: spk,
    entry: [{ if: { quest: { id: 'zz_it_dialogue', state: 'ready' } }, node: 'turnin' },
            { if: { quest: { id: 'zz_it_dialogue', state: 'completed' } }, node: 'after' },
            { if: { quest: { id: 'zz_it_dialogue', state: 'active' } }, node: 'waiting' },
            { node: 'offer' }],
    nodes: {
      offer: { speaker: 'reader', lines: ['Fixture: can you fetch the practice token?'],
               choices: [{ text: 'Accept', next: '@end', effects: [{ quest: { start: 'zz_it_dialogue' } }, { set_flag: 'zz_it_accepted' }] },
                         { text: 'Not now', next: '@end' }] },
      waiting: { speaker: 'reader', lines: ['Fixture: still waiting.'], next: '@end' },
      turnin: { speaker: 'reader', lines: ['Fixture: thanks.'], next: '@end', effects: [{ quest: { complete: 'zz_it_dialogue' } }] },
      after: { speaker: 'reader', lines: ['Fixture: all done.'], next: '@end' } } });
  regDialogue({ id: 'zz_it_ask', speakers: spk, entry: [{ node: 'ask' }],
    nodes: { ask: { speaker: 'reader', lines: ['Fixture: the crate is stuck.'],
                    choices: [{ text: 'Ask about it', next: '@end', effects: [{ set_flag: 'zz_it_asked' }] }, { text: 'Leave', next: '@end' }] } } });
  fixtures.push([TREES, 'dlg_zz_it_giver'], [TREES, 'dlg_zz_it_ask']);
  keep(QUESTS, 'zz_it_dialogue', { format: 'shadows2d.quest/1', id: 'zz_it_dialogue', title: 'Fixture: dialogue quest', status: 'implemented', design: 'A',
    lead: 'evan', notify: false, givers: [{ npc: 'practice_reader', dialogue: 'zz_it_giver' }],
    stages: [{ id: 'fetch', objectives: [{ id: 'token', type: 'acquire', target: { item: 'zz_it_token' } }] }],
    turn_in: { npc: 'practice_reader', dialogue: 'zz_it_giver' }, items: ['zz_it_token'],
    rewards: [{ add_marks: 7 }], on_complete: [{ set_flag: 'zz_it_paid_once' }], journal: { summary: 'Fixture', completed: 'Fixture' } });
  keep(QUESTS, 'zz_it_alt', { format: 'shadows2d.quest/1', id: 'zz_it_alt', title: 'Fixture: alternatives', status: 'implemented', design: 'A',
    notify: false, start: { when: { flag: 'zz_it_alt_start' } },
    stages: [{ id: 'unstick', objectives: [
      { id: 'talk_route', type: 'condition', group: 'route', complete_if: { flag: 'zz_it_asked' }, on_skip: [{ set_flag: 'zz_it_talk_skipped' }] },
      { id: 'tk_route', type: 'use_utility', group: 'route', target: { utility: 'telekinesis' }, on_skip: [{ set_flag: 'zz_it_tk_skipped' }] }] }],
    on_complete: [{ set_flag: 'zz_it_alt_done' }] });

  const reader = () => room.npcs.find(n => n.id === 'practice_reader');
  const approach = n => { p.x = n.x; p.z = n.z; p.y = 0; p.vx = p.vz = 0; };
  const fresh = (hero = 'evan') => { HERO = hero; begin('utiltest'); keys = {}; pressed = {}; hitstop = 0; dlg = []; S.combatT = 0; S.inCombat = false;
    S.flags.awakening_evan = 1; S.flags.awakening_alex = 1; reader().tree = 'dlg_zz_it_giver'; };
  const talk = () => { approach(reader()); dlg = []; use(); tick(1); };

  // ---------------------------------------------------------------- A. dialogue-driven quest
  fresh();
  ok('A. enter the room: the practice level starts in its room with the fixture NPC', rk === 'utility_yard' && !!reader(), rk);
  talk();
  ok('A. speak to the NPC: the giver offers the quest', dlg.some(d => /practice token/.test(d.s)), dlg.map(d => d.s));
  ok('A. accept through the dialogue choice', choose('Accept')); closeAll(); tick(15);
  ok('A. accepting sets the narrative state (quest active, choice flag)', qs('zz_it_dialogue') === 'active' && S.flags.zz_it_accepted && S.flags['quest:zz_it_dialogue:active'], { st: qs('zz_it_dialogue') });
  talk(); ok('A. the NPC reacts to the active quest', dlg.some(d => /still waiting/.test(d.s)), dlg.map(d => d.s)); closeAll();
  const marks0 = S.marks;
  runEffects([{ give_item: 'zz_it_token' }]); tick(15);
  ok('A. complete the objective (item acquired): quest ready to turn in', qs('zz_it_dialogue') === 'ready' && J(done('zz_it_dialogue')) === J(['token']), { st: qs('zz_it_dialogue'), d: done('zz_it_dialogue') });
  talk(); closeAll(); tick(15);
  ok('A. return to the NPC: turn-in completes the quest', qs('zz_it_dialogue') === 'completed', qs('zz_it_dialogue'));
  ok('A. reward received once; quest item removed', S.marks === marks0 + 7 && S.flags.zz_it_paid_once && !S.inv.some(i => i.id === 'zz_it_token'), { m: S.marks - marks0, inv: S.inv.map(i => i.id) });
  talk(); closeAll(); runEffects([{ quest: { complete: 'zz_it_dialogue' } }]); runEffects([{ quest: { complete: 'zz_it_dialogue', force: true } }]); tick(30);
  ok('A. talking again, repeating the turn-in effect and re-ticking pay nothing more', S.marks === marks0 + 7, S.marks - marks0);

  // ---------------------------------------------------------------- B. alternative objective paths
  fresh(); reader().tree = 'dlg_zz_it_ask'; runEffects([{ set_flag: 'zz_it_alt_start' }]); tick(15);
  ok('B. quest starts with both routes open', qs('zz_it_alt') === 'active' && !done('zz_it_alt').length, qs('zz_it_alt'));
  talk(); ok('B. ordinary route: ask the NPC', choose('Ask about it')); closeAll(); tick(15);
  ok('B. the ordinary interaction completes the quest without telekinesis', qs('zz_it_alt') === 'completed' && S.flags.zz_it_alt_done && S.flags.zz_it_tk_skipped && !S.flags.zz_it_talk_skipped,
     { st: qs('zz_it_alt'), f: Object.keys(S.flags).filter(k => k.startsWith('zz_it')) });
  fresh('evan'); runEffects([{ set_flag: 'zz_it_alt_start' }]); tick(15);
  const crate = room.props.find(pr => pr.id === 'practice_crate');
  p.x = crate.cx - 30; p.z = crate.zf; p.y = 0;
  const target = { id: 'practice_target', k: 'construct_drone', x: crate.cx + 100, z: crate.zf, x0: 0, x1: RW() }; initEnemy(target); room.enemies.push(target);   // the crate's authored throw target
  const tk = useUtility('telekinesis', crate); updateUtilityWorld(1); tick(15);
  ok('B. utility route: Evan\'s telekinesis on the tagged crate succeeds', tk.ok, tk);
  ok('B. the utility completes the quest without the conversation', qs('zz_it_alt') === 'completed' && !S.flags.zz_it_asked && S.flags.zz_it_talk_skipped && !S.flags.zz_it_tk_skipped,
     { st: qs('zz_it_alt'), f: Object.keys(S.flags).filter(k => k.startsWith('zz_it')) });
  fresh('gretta'); runEffects([{ set_flag: 'zz_it_alt_start' }]); tick(15);
  ok('B. a character without the utility cannot take that route (the ordinary route stays open)', !useUtility('telekinesis', room.props.find(pr => pr.id === 'practice_crate')).ok && qs('zz_it_alt') === 'active');

  // ---------------------------------------------------------------- C. encounter-driven progression (aitest)
  HERO = 'evan'; begin('aitest'); keys = {}; pressed = {}; dlg = [];
  const yard = rk;
  const lockedExit = room.exits[0];
  const exitLock0 = lockedExit.locked_if;
  lockedExit.locked_if = { not_flag: 'zz_it_gate_open' };   // fixture progression requirement on the practice level's exit
  keep(CINE, 'zz_it_outro', { id: 'zz_it_outro', room: yard, letterbox: true, once: true, intro: [{ marker: 'zz' }, { hold: 1.5 }], end: [{ set_flag: 'zz_it_outro_seen' }] });
  keep(EVENTS, 'zz_it_after_fight', { id: 'zz_it_after_fight', level: 'test_enemy_ai', on: [['encounter_clear', { encounter: 'ai_squad' }]],
    steps: [{ wait: 0.1 }, { set_flag: 'zz_it_event_ran' }, { play: { cinematic: 'zz_it_outro' } }], on_complete: [{ set_flag: 'zz_it_event_done' }] });
  keep(QUESTS, 'zz_it_enc', { format: 'shadows2d.quest/1', id: 'zz_it_enc', title: 'Fixture: encounter chain', status: 'implemented', design: 'A',
    notify: false, start: { when: { flag: 'zz_it_enc_start' } },
    stages: [{ id: 'fight', objectives: [{ id: 'clear', type: 'clear_encounter', target: { room: yard } }] },
             { id: 'after', objectives: [{ id: 'watch', type: 'complete_cinematic', target: { cinematic: 'zz_it_outro' } }] }],
    on_complete: [{ set_flag: 'zz_it_gate_open' }] });
  S.flags.zz_it_enc_start = 1; tick(15);
  ok('C. the progression requirement is locked before the encounter', exitLocked(lockedExit) && qs('zz_it_enc') === 'active');
  startEncounter('ai_squad'); tick(2);
  ok('C. activate the encounter (registered enemies spawn)', S.enc && S.enc.id === 'ai_squad' && S.enc.mobs.length > 0, S.enc && S.enc.mobs.length);
  // kill every spawned enemy (later waves spawn on their own conditions); watch frame by frame for the cinematic
  let guard = 0, seenPlaying = null;
  const watch = () => { if (!seenPlaying && S.cine && S.cine.id === 'zz_it_outro') seenPlaying = { ev: !!S.flags.zz_it_event_ran, st: qs('zz_it_enc'), done: done('zz_it_enc') }; };
  while (S.enc && guard++ < 600) { for (const e of S.enc.mobs) if (!e.dead) killEnemy(e); tick(1); watch(); }
  ok('C. complete the encounter (deterministic kills through the engine\'s killEnemy)', !S.enc && S.flags['quest:zz_it_enc:obj:clear'], { enc: !!S.enc, f: S.flags['quest:zz_it_enc:obj:clear'] });
  for (let i = 0; i < 300 && !seenPlaying; i++) { tick(1); watch(); }
  ok('C. encounter_clear triggers the event, which plays the concluding cinematic', seenPlaying && seenPlaying.ev, seenPlaying);
  ok('C. the quest is updated to its next stage while the cinematic plays', seenPlaying && seenPlaying.st === 'active' && J(seenPlaying.done) === J(['clear']), seenPlaying);
  until(() => !S.cine && S.flags.zz_it_event_done, 600); tick(15);
  ok('C. cinematic end completes the quest and unlocks the progression requirement', qs('zz_it_enc') === 'completed' && S.flags.zz_it_gate_open && !exitLocked(lockedExit),
     { st: qs('zz_it_enc'), gate: S.flags.zz_it_gate_open });
  ok('C. the event and the cinematic each completed once', S.seen['ev:zz_it_after_fight'] === 1 && S.seen['cine:zz_it_outro'] === 1, { ev: S.seen['ev:zz_it_after_fight'], c: S.seen['cine:zz_it_outro'] });

  // interrupted cinematic: a room change aborts it; its end effects and the quest objective wait for a real completion
  begin('aitest'); keys = {}; pressed = {}; dlg = [];
  room.exits[0].locked_if = { not_flag: 'zz_it_gate_open' };
  S.flags.zz_it_enc_start = 1; S.flags['quest:zz_it_enc:obj:clear'] = 1; tick(15);
  startCine('zz_it_outro'); tick(5);
  const other = Object.keys(ROOMS).find(k => k !== yard);
  enter(other); tick(5);
  ok('C. an interrupted cinematic (room change) runs no end effects and does not tick the quest', !S.cine && !S.flags.zz_it_outro_seen && !S.seen['cine:zz_it_outro'] && qs('zz_it_enc') === 'active',
     { seen: S.flags.zz_it_outro_seen, st: qs('zz_it_enc') });
  enter(yard); startCine('zz_it_outro'); until(() => !S.cine, 600); tick(15);
  ok('C. replaying it to the end completes the quest once', S.flags.zz_it_outro_seen && qs('zz_it_enc') === 'completed' && S.seen['cine:zz_it_outro'] === 1);
  ok('C. a once-only cinematic does not replay after completion', startCine('zz_it_outro') === false);
  room.exits[0].locked_if = exitLock0;

  // ---------------------------------------------------------------- D. persistence and restoration
  localStorage.removeItem(SAVE_KEY);
  fresh(); talk(); choose('Accept'); closeAll(); tick(15);
  runEffects([{ give_item: 'zz_it_extra' }, { set_flag: 'zz_it_narrative_choice' }]);
  const m1 = S.marks;
  ok('D. save during an active quest (saveGame writes the one save store)', saveGame() && qs('zz_it_dialogue') === 'active');
  runEffects([{ give_item: 'zz_it_token' }]); tick(15);
  ok('D. (progress after the save)', qs('zz_it_dialogue') === 'ready');
  ok('D. reload: the save restores the active quest, its objectives, inventory and flags', loadGame() && qs('zz_it_dialogue') === 'active' && !done('zz_it_dialogue').length
     && S.inv.some(i => i.id === 'zz_it_extra') && !S.inv.some(i => i.id === 'zz_it_token') && S.flags.zz_it_narrative_choice && S.flags.zz_it_accepted && S.marks === m1,
     { st: qs('zz_it_dialogue'), inv: S.inv.map(i => i.id), m: S.marks - m1 });
  reader().tree = 'dlg_zz_it_giver';
  runEffects([{ give_item: 'zz_it_token' }]); tick(15);
  // room transition and character switch before the turn-in: quest state carries, nothing is paid early
  const firstRoom = rk; enter(firstRoom); tick(5);
  ok('D. a room transition keeps the quest ready (no second store to resync)', qs('zz_it_dialogue') === 'ready');
  const sw = switchChar('alex'); tick(15);
  ok('D. switching character (lead still in the party) keeps the quest and pays nothing', sw && HERO === 'alex' && qs('zz_it_dialogue') === 'ready' && S.marks === m1, { sw, hero: HERO, m: S.marks - m1 });
  switchChar('evan'); talk(); closeAll(); tick(15);
  ok('D. complete the quest: reward paid once', qs('zz_it_dialogue') === 'completed' && S.marks === m1 + 7, S.marks - m1);
  ok('D. save after completion', saveGame());
  ok('D. reload again: quest completed, reward not duplicated', loadGame() && qs('zz_it_dialogue') === 'completed' && S.marks === m1 + 7, { st: qs('zz_it_dialogue'), m: S.marks - m1 });
  reader().tree = 'dlg_zz_it_giver'; talk(); closeAll(); tick(30);
  ok('D. after the reload, the turn-in dialogue and quest ticks pay nothing more', S.marks === m1 + 7 && dlg.length === 0, S.marks - m1);
  // checkpoint reload: progress after a checkpoint rolls back together with inventory and marks, then pays once
  fresh(); talk(); choose('Accept'); closeAll(); tick(15); runEffects([{ give_item: 'zz_it_token' }]); tick(15);
  runEffects([{ checkpoint: true }]); const cpSave = J(serialize()); const m2 = S.marks;
  talk(); closeAll(); tick(15);
  ok('D. (completed after the checkpoint)', qs('zz_it_dialogue') === 'completed' && S.marks === m2 + 7);
  loadGame(JSON.parse(cpSave)); tick(15);
  ok('D. checkpoint reload restores the pre-completion state (quest ready, token held, marks back)', qs('zz_it_dialogue') === 'ready' && S.inv.some(i => i.id === 'zz_it_token') && S.marks === m2,
     { st: qs('zz_it_dialogue'), m: S.marks - m2 });
  reader().tree = 'dlg_zz_it_giver'; talk(); closeAll(); talk(); closeAll(); tick(30);
  ok('D. completing again after the checkpoint reload pays exactly once', qs('zz_it_dialogue') === 'completed' && S.marks === m2 + 7, S.marks - m2);
  ok('D. quest progress lives only in namespaced flags (no second progression store in the save)',
     Object.keys(serialize()).every(k => ['save_version', 'campaign', 'level', 'hero', 'party', 'chars', 'flags', 'wallet', 'followers', 'earned', 'inv', 'seen', 'cp', 'goal', 'appearance', 'expressions', 'rosters'].includes(k)),
     Object.keys(serialize()));
  localStorage.removeItem(SAVE_KEY);

  // ---------------------------------------------------------------- clean up the in-memory fixtures
  for (const [bag, id] of fixtures) delete bag[id];
  return { checks };
})()
