// Structure test of the Act II campaign (tools/layout_act2_campaign.py): every level is walked in the engine from its entry to its
// hand-over. The walker uses real triggers, conversations, exits, utilities and saves; it stands where it needs to stand instead of
// walking, and it resolves fights through the engine's own defeat code instead of fighting (act2_boss_bot.js plays the bosses).
// It proves order, gates, reachability, rewards, hand-overs, separate routes and the Act III barrier. It says nothing about balance.
(() => {
  const checks = [], out = {}, DT = 1 / 30, R0 = Math.random; let seed = 11; Math.random = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  const ok = (name, v, got) => checks.push({ name, ok: !!v, ...(v ? {} : { got }) });
  const lid = () => levelIdOf(LEVEL), J = () => A2LV[lid()], qOf = c => { const m = JSON.stringify(c || {}).match(/act2_[a-z]+\d?_[a-z0-9]+/g) || []; return m.find(x => QUESTS[x]) || null; };
  const mids = () => Object.values(QUESTS).filter(q => q.scope.level === lid());
  const place = (x, y) => { p.x = jx(x); p.z = Math.max(zr()[0], Math.min(zr()[1], jz(y))); p.y = 0; p.vx = p.vz = 0; p.on = true; p.dash = null; p.hurtT = 0; p.inv = 1; };
  let watch = null; const tick = (n = 1) => { for (let i = 0; i < n; i++) { p.hp = Math.max(p.hp, 1); if (CH()) CH().pending = 0; if (watch) watch();   /* level-up choices are not this test's business */
       step(DT); hitstop = 0; } };
  let xpSum = 0; const G0 = grantXP; grantXP = n => { xpSum += n; G0(n); };
  const lit = o => o.on === 'interact';
  let policy, used, log;
  // what the player could do now, anywhere reachable; each entry: {room, act(), quest}
  function wants(only) {
    const L = [], pass = q => q && QUESTS[q] && (!only || only(QUESTS[q])) && (policy.skip || []).indexOf(q) < 0;
    for (const k in ROOMS) { const R = ROOMS[k];
      for (const t_ of R.triggers || []) { const q = qOf(t_.if); if (/^(rest|travel|disc_|back_)/.test(t_.id) || /^go_(?!..?_q).*_patrol$/.test(t_.id) || !cond(t_.if)) continue; const D = /^talk_/.test(t_.id) && A2LVDLG[t_.effects[0].start_dialogue], e = D && D.entry.find(e => !e.if || cond(e.if)); if (D) { if (pass(qOf(e && e.if))) L.push({ room: k, id: t_.id, quest: qOf(e.if), t: t_ }); continue; }
        if (t_.id === 'arrival' || pass(q)) L.push({ room: k, id: t_.id, quest: q, t: t_, commit: JSON.stringify(t_.effects).includes('_ready"') }); }
      for (const n of R.npcs || []) { if (n.cond && !cond(n.cond)) continue; const d = A2LVDLG[(n.tree || '').slice(4)]; if (!d) continue; const e = d.entry.find(e => !e.if || cond(e.if)), q = e && qOf(e.if); if (q && pass(q)) L.push({ room: k, id: n.id, quest: q, npc: n }); }
      for (const n of R.npcs || []) if (n.restrain && !(n.cond && !cond(n.cond)) && !L.some(q => q.hold === n)) { const q = qOf(n.restrain.effects), e = n.restrain.effects.find(e => e.quest && e.quest.objective); if (q && e && pass(q) && QuestFX.state(q, questHost()) === 'active' && !S.flags['quest:' + q + ':obj:' + e.quest.objective] && !S.flags['quest:' + q + ':' + e.quest.objective]) L.push({ room: k, id: n.id, quest: q, hold: n }); }   // held from behind: the effect alone, the grip itself is tested in act2_systems.js
      for (const P of R.props || []) { if (!(P.telekinesis || P.arcane || P.scry) || (P.cond && !cond(P.cond))) continue; const q = qOf(P.cond); if (pass(q)) L.push({ room: k, id: P.id, quest: q, prop: P }); }
      for (const m of (R.act2 || {}).minds || []) if (cond(m.if) && pass(qOf(m.if))) L.push({ room: k, id: m.id, quest: qOf(m.if), mind: m }); }
    return L; }
  function path(to) { if (to === rk) return []; const seen = new Set([rk]); let Q = [[rk, []]]; while (Q.length) { const [r, way] = Q.shift(); for (const x of ROOMS[r].exits || []) { if (seen.has(x.to_room) || (x.locked_if && cond(x.locked_if))) continue; const w = [...way, x]; if (x.to_room === to) return w; seen.add(x.to_room); Q.push([x.to_room, w]); } } return null; }
  function settle() { let g = 0; while (g++ < 4000) {
      if (S.cine) { pressed.use = true; S.cine.skipping = false; tick(); continue; }
      if (S.utilityModal) { const m = S.utilityModal; if (m.kind === 'arcane') { pressed.use = true; tick(); if (S.utilityModal === m && m.stage === 'edit') { m.values = [...m.target.arcane.solution]; m.slots && (m.slots = [...m.target.arcane.solution]); submitAuthoredPuzzle(); tick(); if (S.utilityModal === m) return 'glyph'; } } else { pressed.use = true; tick(10); pressed.use = true; tick(); } continue; }
      if (dlg.length) { const d = dlg[0]; if (d.ch) { let i = policy.choose ? d.ch.findIndex(c => policy.choose(c[0], d)) : -1; if (i < 0) i = 0; pressed.pick = i; } else pressed.use = true; const lv = LEVEL; tick(); if (LEVEL !== lv) return 'moved'; continue; }
      if (S.run || S.finishAfter || S.routeTo) { const lv = LEVEL, h = HERO; if (S.routeTo && typeof a2RouteSwitch === 'function') a2RouteSwitch(); else tick(); if (LEVEL !== lv || HERO !== h) return 'moved'; if (!running) return 'card'; continue; }
      if (S.enc) { const en = S.enc, R = en.resolution || {}; for (const e of [...en.mobs]) if (!e.dead && !e.yielded) { e.invuln = 0; e.hidden = false; }
        if (S.drill) { a2DrillCount(S.drill); tick(); continue; }
        if (R.type === 'escape') place(R.area.x + R.area.w / 2, 290);
        else if (R.type === 'escort') { const m = room.markers[R.marker]; for (const id of R.npcs) { const f = (S.followers || []).find(f => f.id === id); if (f) { f.x = m.x; f.z = m.z; const n = room.npcs.find(n => n.id === id); if (n) { n.x = m.x; n.z = m.z; } } } }
        else if (R.type === 'spar' || R.type === 'survive' && R.foe) { const e = a2Foe(en, R); if (e) e.hp = Math.max(1, e.max * (R.hp_below - .02)); }
        else for (const e of en.mobs) if (!e.dead && !e.yielded) { e.hp = 0; killEnemy(e); }
        tick(5); continue; }
      return null; } return 'stuck: ' + (S.cine ? 'cine ' + S.cine.id : S.enc ? 'fight ' + S.enc.id : dlg.length ? 'talk ' + dlg[0].tree : S.run ? 'script' : '?'); }
  function go(room) { const w = path(room); if (!w) return 'no way to ' + room; const lv = LEVEL; for (const x of w) { const a = x.area, seen = new Set(); for (let i = 0; i < 8 && rk !== x.to_room; i++) { place(a.x + a.w / 2, x.kind === 'door' ? a.y + a.h - 4 : 300); if (x.kind === 'door') { tick(); pressed.use = true; } tick(2); seen.add(rk); const s = settle(); if (s) return s; if (LEVEL !== lv) return 'moved'; if (seen.has(x.to_room) && rk !== x.to_room) return 'elsewhere'; } if (rk !== x.to_room) return 'exit ' + x.id + ' of ' + x.to_room + ' did not open (in ' + rk + ')'; used.exits.add(x.to_room); tick(); const s2 = settle(); if (s2) return s2; } return null; }
  function act(w) { const lv = LEVEL, s = act1(w); return LEVEL !== lv ? 'moved' : s; }
  function act1(w) { let s = go(w.room); if (s) return s;
    if (w.t) { const a = w.t.area; if (lit(w.t)) { for (let i = 0; i < 6; i++) { place(a.x + a.w / 2, a.y + a.h / 2 + 6); tick(2); if ((s = settle())) return s; if (S.atInspect && S.atInspect.id === w.t.id) break; } if (S.atInspect !== room.triggers.find(q => q.id === w.t.id)) return 'prompt ' + w.t.id + ' is hidden behind ' + (S.atInspect && S.atInspect.id); pressed.use = true; tick(); } else { place(Math.max(20, a.x + Math.min(a.w / 2, 200)), 300); tick(2); } }
    else if (w.hold) runEffects(w.hold.restrain.effects);
    else if (w.npc) { for (let i = 0; i < 6; i++) { place(w.npc.x / K + 14, 276); tick(2); if (!dlg.length) break; if ((s = settle())) return s; } if (S.atInspect && S.atInspect.label) return 'a prompt (' + S.atInspect.id + ') hides ' + w.npc.id; pressed.use = true; tick(); if (!dlg.length && !S.cine) return w.npc.id + ' did not answer'; }
    else if (w.prop) { place(w.prop.cx / K, w.prop.zf ? FY0 + w.prop.zf / K + 4 : 300); p.face = 1; tick(); pressed.utility = true; tick(); if (!S.utilityModal && cond(w.prop.cond)) { tick(20); if (cond(w.prop.cond) && !S.utilityModal) return 'utility did nothing on ' + w.prop.id; } }
    else if (w.mind) { place(w.mind.pos.x - 60, 290); keys.sense = true; tick(50); keys.sense = false; }
    return settle(); }
  function play(P) { policy = P; used = { exits: new Set() }; log = []; const from = LEVEL, hero = HERO; let same = 0, last = '';
    for (let n = 0; n < 400; n++) { if (!running) return 'card'; if (LEVEL !== from || HERO !== hero) return 'moved'; let s = settle(); if (s === 'moved' || s === 'card') return s; if (s) return s; tick(8); if (LEVEL !== from) return 'moved'; if ((s = settle())) return s; if (LEVEL !== from) return 'moved';
      if (P.until && P.until()) return 'until';
      let L = wants(P.only); L = L.filter(w => path(w.room)); if (!L.length) { tick(20); if (LEVEL !== from) return 'moved'; L = wants(P.only).filter(w => path(w.room)); if (!L.length) return 'nothing left to do (' + mids().map(q => q.id + ':' + QuestFX.state(q.id, questHost())).join(' ') + ') blocked: ' + wants(P.only).map(w => w.id + '@' + w.room).join(','); }
      L.sort((a, b) => (a.commit - b.commit) || ((a.quest && QUESTS[a.quest].mandatory ? 1 : 0) - (b.quest && QUESTS[b.quest].mandatory ? 1 : 0)) || ((a.room === rk ? 0 : 1) - (b.room === rk ? 0 : 1)));
      const w = L[0], key = w.room + '/' + w.id + JSON.stringify(Object.keys(S.flags).length); log.push(w.id); if (key === last) { if (++same > 3) return 'no progress at ' + w.room + '/' + w.id; } else same = 0; last = key;
      s = act(w); if (s === 'elsewhere') continue; if (s === 'moved' || s === 'card') return s; if (s) return s + ' [' + w.room + '/' + w.id + ']'; }
    return 'too many steps'; }
  const accept = t_ => !/^(Not now|Not yet|Stay|Wait)/.test(t_);
  const reset0 = id => { try { localStorage.removeItem(SAVE_KEY); } catch (e) { } keys = {}; pressed = {}; beginA2L(id); };
  const done = q => S.flags['quest:' + q + ':done'];
  try {
    const order = Object.keys(A2LV).sort((a, b) => +A2LV[a].order - +A2LV[b].order), pre = order.filter(i => +A2LV[i].order < 7.2), hubs = order.filter(i => /^act2_[eas]\d_/.test(i));
    ok('27 levels less one: the prelude has ten, the hubs fifteen, one crossroads', pre.length === 10 && hubs.length === 15 && A2LV.act2_crossroads, { pre: pre.length, hubs: hubs.length });
    // ---- 1. each hub alone: the mandatory road only, then everything
    for (const id of hubs) { const code = id.split('_')[1];
      reset0(id); xpSum = 0; let flags0, r = play({ choose: accept, only: q => q.mandatory, until: () => { flags0 = S.flags; return false; } });
      const side = Object.values(QUESTS).filter(q => q.scope.level === id && !q.mandatory), main = Object.values(QUESTS).filter(q => q.scope.level === id && q.mandatory);
      ok(code + ': the mandatory road alone finishes the region', r === 'moved' && S.flags['act2_' + code + '_done'], { r, log: log.slice(-4), rk });
      ok(code + ': no optional quest is finished or needed on it', side.every(q => !done(q.id)) && main.every(q => done(q.id)), { side: side.filter(q => done(q.id)).map(q => q.id), main: main.filter(q => !done(q.id)).map(q => q.id) });
      const mainXp = xpSum; { settle(); tick(3); const o = A2LVDLG.act2_xr_roads.nodes.a.choices.filter(c => !c.if || cond(c.if)).map(c => c.text), more = o.some(t_ => t_.includes('Go on')); ok(code + ': started alone from the Testing menu, the crossroads leads on', /5$/.test(code) ? !more : more, o); }
      reset0(id); xpSum = 0; let left = null; r = play({ choose: accept }); left = Object.values(QUESTS).filter(q => q.scope.level === id && !done(q.id)).map(q => q.id);
      ok(code + ': every quest of the region can be finished before it closes', r === 'moved' && !left.length, { r, left, log: log.slice(-4), rk });
      out[code] = { quests: side.length + main.length, exits: used.exits.size };
      ok(code + ': side quests are worth something, the main road most', xpSum > mainXp + 100 && mainXp >= 280, { mainXp, all: xpSum }); out[code].xp = [mainXp, xpSum];
      // quest items are cleaned up, nothing is carried on
      ok(code + ': no quest item is left in the pockets', !S.inv.some(i => (ITEMS[i.id] || {}).kind === 'key'), S.inv.map(i => i.id)); }
    // ---- 2. "not yet" at every point of no return leaves the region open
    for (const id of hubs) { reset0(id); const code = id.split('_')[1]; let asked = 0; const r = play({ choose: t_ => /^Not yet/.test(t_) ? ++asked : accept(t_) && !/^Go on/.test(t_), only: q => q.mandatory, until: () => asked > 0 }); ok(code + ': the point of no return can be declined', r === 'until' && lid() === id && !S.flags['act2_' + code + '_done'], { r, asked }); }
    // ---- 3. the whole act as one save: prelude, then three routes in a mixed order, one item per lead to prove the pockets stay apart
    HERO = 'evan'; reset0('act2_blue_rose_fall'); S.flags = { awakening_evan: 1, awakening_alex: 1, power_telepathy_send_alex: 1, act1_complete: 1 }; syncStoryGrants(); const seq = []; let r;
    const powers = {}; const saw = (f, at) => { if (S.flags[f] && !powers[f]) powers[f] = at; };
    const PW = ['power_telepathy_evan', 'power_precognition_evan', 'power_chronokinesis_alex', 'power_devour_alex', 'power_pull_alex', 'ally_rose_armed', 'evan_with_rainoc']; let at_ = null; watch = () => { const l = lid(); PW.forEach(f => saw(f, at_ || l)); at_ = l; };
    for (let i = 0; i < pre.length; i++) { const at = lid(); seq.push(at + ':' + HERO); if (at === 'act2_blue_rose_fall') { tick(); addItem('zz_evan', 'E', ''); } if (at === 'act2_xeras_debrief') addItem('zz_alex', 'A', ''); if (at === 'act2_blue_rose_wreck') addItem('zz_soph', 'S', '');
      const h = HERO; r = play({ choose: accept, });  if (r !== 'moved') { ok('prelude: ' + at + ' hands over', false, { r, log: log.slice(-5), rk }); break; } }
    ok('the prelude plays through in canon order', JSON.stringify(seq.map(s => s.split(':')[0])) === JSON.stringify(pre) && lid() === 'act2_s1_refugee_camp', { seq, at: lid() });
    ok('leads alternate as designed', seq.map(s => s.split(':')[1][0]).join('') === 'eaaeaseaes', seq);
    ok('the routes open with the prelude, in Sophetia’s hands', S.routes && S.routes.active === 'sophetia' && S.flags.act2_prelude_complete, S.routes);
    ok('Sophetia carries her own things only', S.inv.map(i => i.id).join() === 'zz_soph', S.inv.map(i => i.id));
    const table = who => { const room_ = Object.keys(ROOMS).find(k => (ROOMS[k].triggers || []).some(q => q.id === 'travel')); let s = go(room_); if (s) return s; policy = { choose: t_ => t_.includes(who) }; const a = room.triggers.find(q => q.id === 'travel').area; place(a.x + a.w / 2, 312); tick(2); pressed.use = true; tick(); return settle(); };
    const offers = () => A2LVDLG.act2_xr_roads.nodes.a.choices.filter(c => !c.if || cond(c.if)).map(c => c.text.replace(/\*/g, ''));
    const cross = txt => { settle(); tick(3); if (!offers().some(o => o.includes(txt))) return 'not offered: ' + txt + ' in ' + offers().join('|'); place(425, 300); tick(2); policy = { choose: t_ => t_.includes(txt) }; pressed.use = true; tick(); return settle(); };
    const gate = () => cond(ROOMS.xr_roads.triggers.find(q => q.id === 'convergence').if), hubOf = (l, n) => hubs.find(h => h.startsWith('act2_' + l[0] + n + '_'));
    const Name = l => l[0].toUpperCase() + l.slice(1), region = () => { const at = lid(); r = play({ choose: accept, only: q => q.mandatory }); return r === 'moved' && lid() === 'act2_crossroads' ? null : { r, was: at, at: lid(), rk, log: log.slice(-5) }; };
    play({ choose: accept, only: q => q.id === 'act2_s1_q3' });
    r = table('Evan'); ok('inside a tier another lead can be taken up at any home base', r === 'moved' && HERO === 'evan' && lid() === 'act2_e1_first_camp', { r, at: lid(), HERO });
    ok('Evan has his own things back', S.inv.map(i => i.id).join() === 'zz_evan', S.inv.map(i => i.id));
    const resumed = serialize(); ok('the switch is saved', readSave() && readSave().hero === 'evan', null); loadGame(resumed); ok('and survives a reload', HERO === 'evan' && S.routes && S.routes.active === 'evan', null);
    // the author's rule (2026-12-26): any order inside a tier; nobody enters region N+1 before all three have finished region N
    const plan = [['evan', 'alex', 'sophetia'], ['sophetia', 'evan', 'alex'], ['alex', 'sophetia', 'evan'], ['evan', 'sophetia', 'alex'], ['sophetia', 'alex', 'evan']], early = [], stuck = [], floors = {}, bags = [];
    for (let n = 1; n <= 5 && !stuck.length; n++) for (const [i, l] of plan[n - 1].entries()) {
      if (HERO !== l) { r = cross('Continue with ' + Name(l)); if (HERO !== l) { stuck.push([l, n, r]); break; } if (l === 'sophetia' && n === 1) ok('Sophetia is where she was left, with what she had', lid() === 'act2_s1_refugee_camp' && done('act2_s1_q3') && S.inv.some(i => i.id === 'zz_soph'), { at: lid(), inv: S.inv.map(i => i.id) }); }
      if (lid() === 'act2_crossroads') { r = cross('Go on'); }
      if (lid() !== hubOf(l, n)) { stuck.push([l, n, r, lid()]); break; }
      settle(); tick(4); settle(); tick(2); settle(); floors[l] = [...(floors[l] || []), CH().level]; const own = 'zz_' + (l === 'sophetia' ? 'soph' : l); if (S.inv.map(x => x.id).filter(x => /^zz_/.test(x)).join() !== own) bags.push([l, n, S.inv.map(x => x.id)]);
      const bad = region(); if (bad) { stuck.push([l, n, bad]); break; } settle(); tick(3);
      if (i < 2) { if (offers().some(o => /^Go on/.test(o)) || gate()) early.push([l, n, offers()]); if (n < 5 && offers().some(o => o.includes(Name(l)))) early.push([l, n, 'self']); if (l === 'evan' && n === 1) { const sv = serialize(); loadGame(sv); if (offers().some(o => /^Go on/.test(o))) early.push('reload'); }
        if (n === 5) { place(825, 300); tick(2); pressed.use = true; tick(); settle(); if (!running || S.flags.act2_complete) early.push('act closed early'); } } }
    ok('fifteen regions in five tiers, a different order in each, one save', !stuck.length && Object.values(floors).every(f => f.length === 5), { stuck, floors });
    ok('nobody can enter the next region before the other two have finished theirs', !early.length, early);
    ok('every lead keeps only their own belongings all the way', !bags.length, bags);
    ok('levels climb with the regions', JSON.stringify(floors) === JSON.stringify({ evan: [6, 6, 7, 8, 9], alex: [6, 6, 7, 8, 9], sophetia: [5, 6, 7, 8, 9] }), floors); ok('the main road alone brings all three to exactly level 10, by XP and not by catch-up', ['evan', 'alex', 'sophetia'].every(l => S.chars[l] && S.chars[l].level === 10 && S.chars[l].xp === 0), ['evan', 'alex', 'sophetia'].map(l => S.chars[l] && [S.chars[l].level, S.chars[l].xp]));
    ok('all three routes finished: the barrier opens', gate() && cond({ route: { all_done: true } }), S.routes); ok('a finished lead cannot be taken up again', ['evan', 'alex', 'sophetia'].every(l => !cond({ route: { lead: l, playable: true } })), offers());
    const pk = S.routes.leads; ok('every lead’s belongings are kept for Act III', ['evan', 'alex', 'sophetia'].every(l => pk[l].pockets && pk[l].pockets.inv.some(i => i.id === 'zz_' + (l === 'sophetia' ? 'soph' : l))), pk);
    place(825, 300); tick(2); pressed.use = true; tick(); r = settle(); tick(3); ok('and closes Act II', !running && S.flags.act2_complete && S.flags.act3_convergence_open, { r, running });
    ok('story powers arrive in their scenes', JSON.stringify(powers) === JSON.stringify({ power_telepathy_evan: 'act2_blue_rose_fall', power_chronokinesis_alex: 'act2_alex_cell', power_precognition_evan: 'act2_tulio_ship_escape', evan_with_rainoc: 'act2_e1_first_camp', power_devour_alex: 'act2_a1_alainne', ally_rose_armed: 'act2_a2_calais', power_pull_alex: 'act2_a4_bellereve' }), powers);
    ok('Act III powers stay locked', !S.flags.power_sketch_evan && !S.flags.power_time_stop_alex && !S.flags.scry_mercury_sophetia, null);
    // ---- 4. phantoms: Sanity only; at 0 insanity and visions, never a knockout, and the fight can still be finished
    for (const [lv, rm, id] of [['act2_e1_first_camp', 'e1_temple', 'e1_q5_phantoms'], ['act2_e3_hopes_crossing', 'e3_shelter', 'e3_q3_phantoms']]) { watch = null; HERO = 'evan'; reset0(lv); settle(); enter(rm); for (const t_ of room.triggers) t_.once = true, t_.fired = true; dlg = []; const hp0 = p.hp = STAT.maxHp; startEncounter(id, null); let low = 100, bd = 0, cue = 0, fake = 0, most = 0, hurt = 0, rec = 0;
      for (let i = 0; i < 60 * 60 && S.enc; i++) { keys = {}; pressed = {}; const e = room.enemies.find(e => !e.dead && !e.illusion); if (e && i % 40 === 0) { p.x = e.x - 40; p.z = e.z; } dlg = []; step(1 / 60); hitstop = 0; low = Math.min(low, CH().sanity); if (CH().bd > 0) bd = 1; else if (bd && CH().sanity >= 15) rec = 1; if (PC.cues.some(c => c.id === 'insanity') && PC.ents.length) cue = 1; const f = room.enemies.filter(e => e.illusion && !e.dead).length; if (f) fake = 1; most = Math.max(most, f); if (p.hp < hp0) hurt = 1; if (bd && rec && cue && fake) break; }
      ok(id + ': Sanity runs out, never health', low <= 0 && !hurt, { low, hurt, hp: p.hp, hp0 }); ok(id + ': insanity brings visions and false phantoms, then passes', bd && cue && fake && rec && most <= 3, { bd, cue, fake, most, rec });
      for (const e of [...S.enc.mobs]) if (!e.dead) { e.hp = 0; killEnemy(e); } for (let i = 0; i < 240 && S.enc; i++) { dlg = []; step(1 / 60); hitstop = 0; } ok(id + ': and the fight can be won afterwards', !S.enc && running, S.enc && S.enc.mobs.length); }
    // ---- 4b. patrols: optional, one per region, paid every time, back only after a return to the home base
    for (const id of hubs) { watch = null; HERO = A2LV[id].player.hero; reset0(id); settle(); tick(4); settle(); const code = id.split('_')[1], rm = Object.keys(ROOMS).find(k => ROOMS[k].encounters.some(e => e.persistence === 'resettable')), en = rm && ROOMS[rm].encounters.find(e => e.persistence === 'resettable'), home = Object.keys(ROOMS).find(k => (ROOMS[k].triggers || []).some(q => q.id === 'back_' + (en || {}).id));
      if (!rm || !home) { ok(code + ': has a patrol', false, { rm, home }); continue; } if (code === 'a4') S.flags['quest:act2_a4_q1:done'] = 1; policy = { choose: accept }; const t_ = ROOMS[rm].triggers.find(q => q.id === 'go_' + en.id), visit = () => { enter(rm); const a = t_.area, x0 = xpSum; place(a.x > 200 ? a.x - 60 : 400, 300); tick(2); settle(); place(a.x + a.w / 2, 300); tick(4); settle(); tick(4); const got = xpSum - x0; return got; };
      dlg = []; const base = () => { enter(home); place(200, 300); tick(130); settle(); }; const a = visit(), b = visit(); base(); const c = visit(); base(); const d = visit(); ok(code + ': the patrol pays, stays beaten on this outing, and is back after a return to base', a > 0 && b === 0 && c === a && d === a, { a, b, c, d, rm, home }); }
    // ---- 5. every room can be reached and every spawn named by an exit exists
    // A canid may stand in one of Alex's levels (the forest's wolf, author 2027-01-01), but never as a fight: it is met for real, for ten seconds at arm's length.
    const canids = [], met = []; for (const id of order.filter(i => A2LV[i].player.hero === 'alex')) for (const r of A2LV[id].rooms) for (const e of r.encounters || []) for (const w of e.waves || []) for (const f of w.spawns || []) if (/wolf|hound|dog|fox/.test(f.enemy_type)) { const at = r.id + '/' + e.id;
      if (!e.ambient || e.lock_room !== false) { canids.push(at + ': locks or is no ambient life'); continue; }
      HERO = 'alex'; reset0(id); settle(); enter(r.id); for (const t_ of room.triggers) { t_.once = true; t_.fired = true; } dlg = []; startEncounter(e.id, null); const q = room.enemies.find(x => x.k === f.enemy_type || x.type === f.enemy_type) || room.enemies[room.enemies.length - 1], hp0 = p.hp, was = new Set();
      for (let i = 0; i < 600; i++) { keys = {}; pressed = {}; dlg = []; p.x = q.x - 30; p.z = q.z; step(1 / 60); hitstop = 0; was.add(q.disp); } met.push(at);
      if (!q || [...was].some(d => d !== 'friendly') || p.hp < hp0 || q.dead) canids.push(at + ': ' + [...was].join() + ' ' + (hp0 - p.hp)); }
    ok('no canid ever fights Alex (locked allegiance rule)', !canids.length && met.length > 0, { canids, met });
    const bad = []; for (const id of order) { const rooms = LEVELS[id].rooms; for (const k in rooms) for (const x of rooms[k].exits || []) if (!rooms[x.to_room] || !rooms[x.to_room].spawns[x.to_spawn]) bad.push(k + '/' + x.id); } ok('every exit leads to a real place', !bad.length, bad);
  } catch (e) { ok('no engine error', false, { e: String(e && e.stack || e).split('\n').slice(0, 5), at: lid(), rk, log: (log || []).slice(-5) }); }
  finally { grantXP = G0; Math.random = R0; keys = {}; pressed = {}; S.utilityModal = null; try { localStorage.removeItem(SAVE_KEY); } catch (e) { } HERO = 'evan'; begin('errand'); }
  return { checks, out };
})()
