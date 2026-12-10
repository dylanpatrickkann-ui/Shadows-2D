'use strict';
// Campaign editor and advanced playtest (Shadows 2D Studio; Infrastructure Phase 6C; design/rules/narrative.md "Campaign").
// Campaign: a navigation view of the campaign model derived by tools/campaignfx.py (campaign files, the levels' own
// hand-overs, the production register when present, quests, story grants, open decisions). Production status comes from
// the register corrected by implementation evidence; this tab writes nothing (order and status are author / register
// data). Playtest: a configured start state on the live preview (bridge.js playtest*): debug state is marked S.debug,
// never saved; named configurations live in design/playtest/ (developer data, never content).
(() => {
  const S = window.Studio;
  const W = {}, P = {};   // test hooks: window.Studio.campaign, window.Studio.playtest
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  const btn = (t, fn, title) => { const b = $('button', { textContent: t, title: title || t }); b.onclick = fn; return b; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const COLORS = { planned: '#5b6b7c', briefed: '#7a6bd0', implemented: '#d0a04f', playable: '#4fb0d0', tested: '#5fd07a', approved: '#b8f27a', blocked: '#ff6b6b', deferred: '#3a3f47' };
  let data = null, el = {}, filter = { act: '', lead: '', kind: '' };

  async function load() { data = await S.api('/api/campaign/model'); render(); W.ready = true; return data; }
  const openLevel = async (lid, room) => {
    const p = data.levels[lid]; if (!p) return;
    if (S.path !== p) { const L = document.getElementById('level'); L.value = p; L.onchange(); const t0 = Date.now(); while ((S.path !== p || !S.doc) && Date.now() - t0 < 15000) await new Promise(r => setTimeout(r, 50)); }
    if (room && S.doc.rooms.some(r => r.id === room)) S.switchRoom(room); return S.doc && S.doc.id;
  };
  W.openLevel = openLevel;
  function render() {
    if (!el.panel || !data) return;
    const M = data.model;
    el.overview.textContent = data.overview;
    // levels (implemented content): order, party, hand-overs, quests, bosses
    const lv = Object.values(M.levels).filter(l => !l.test);
    el.levels.replaceChildren(...lv.map(l => { const ind = l.probes.length ? 'tested' : (l.campaign || lv.some(x => x.next.includes(l.id))) ? 'playable' : 'implemented';
      return $('div', { className: 'detail', style: `border-left:4px solid ${COLORS[ind]}` },
        $('div', { className: 'row' }, $('b', { textContent: l.id }), $('span', { className: 'hint', textContent: `${ind} · party ${l.party.join(', ')}${l.roster !== 'main' ? ' (roster ' + l.roster + ')' : ''}` }), btn('open ↗', () => openLevel(l.id))),
        $('div', { className: 'hint', style: 'text-transform:none', textContent: `→ ${l.next.join(', ') || '—'}${l.quests.length ? ' · quests ' + l.quests.join(', ') : ''}${l.bosses.length ? ' · boss ' + l.bosses.join(', ') : ''}${l.appearance ? ' · appearance changes' : ''}` }),
        ...l.quests.map(q => btn('quest ' + q + ' ↗', () => { document.querySelector('#tabs button[data-tab=quests]').click(); S.quests.open(q); }))); }));
    // register units (planning): act / route / hub, filters
    const U = M.units.filter(u => (!filter.act || String(u.act) === filter.act) && (!filter.lead || (u.lead || '').includes(filter.lead)) && (!filter.kind || (u.kind || '').includes(filter.kind)));
    opt(el.act, [['', 'all acts'], ...[...new Set(M.units.map(u => String(u.act)))].map(a => [a, 'act ' + a])], filter.act);
    if (!M.register.present) el.units.replaceChildren($('div', { className: 'warn', textContent: `Production register ${M.register.path} is not on this branch (PR #16). Units, routes and hubs appear once it is merged; nothing is invented here.` }));
    else el.units.replaceChildren(...groups(U).map(([g, rows]) => $('details', { open: rows.length < 25 }, $('summary', { textContent: `${g} (${rows.length})` }),
      ...rows.map(u => $('div', { className: 'hint', style: `text-transform:none;border-left:4px solid ${COLORS[u.blocked ? 'blocked' : u.indicator]};padding-left:6px;margin:2px 0`,
        textContent: `${u.unit_id} · ${u.title} · ${u.lead || '—'} · ${u.kind} · ${u.role}${u.boss ? ' · boss ' + u.boss : ''} · ${u.indicator}${u.blocked ? ' · BLOCKED: ' + u.blockers : ''}${u.decisions.length ? ' · open decision: ' + u.decisions.join(', ') : ''}${u.level_id ? ' · level ' + u.level_id : ''}` })))));
    el.legend.replaceChildren(...data.indicators.map(k => $('span', { className: 'chip', style: `border-color:${COLORS[k]};color:${COLORS[k]}`, textContent: k })));
    el.powers.replaceChildren(...M.powers.map(p => $('div', { className: 'hint', style: 'text-transform:none', textContent: `${p.character}: ${p.flag || 'on join'} → ${p.abilities.join(', ')} · set in ${p.set_in.join(', ') || 'no level yet'}` })));
    el.decisions.replaceChildren(...M.decisions.map(d => $('div', { className: d.status === 'open' ? 'warning' : 'hint', textContent: `${d.status.toUpperCase()} ${d.id}: ${d.question} (${d.source})` })));
    const F = data.findings.filter(f => f.severity !== 'info');
    el.find.replaceChildren(...(F.length ? F.map(f => $('div', { className: f.severity, textContent: `${f.severity} [${f.code}] ${f.where}: ${f.msg}` })) : [$('div', { className: 'hint', textContent: 'No findings.' })]));
  }
  function groups(U) { const m = new Map(); for (const u of U) { const k = `act ${u.act} · ${u.group}`; if (!m.has(k)) m.set(k, []); m.get(k).push(u); } return [...m.entries()]; }
  W.simulate = async (levels, maxStates) => {
    el.sim.textContent = 'searching…';
    const r = await S.post('/api/campaign/simulate', { levels, max_states: maxStates || 6000 });
    el.sim.replaceChildren(...r.results.map(x => $('div', { className: 'detail' }, $('b', { textContent: `${x.level}: ${x.verdict || x.error}` }),
      $('div', { className: 'hint', style: 'text-transform:none', textContent: `${x.states} states${x.truncated ? ' (truncated)' : ''}${x.shortest_goal_path ? ' · path: ' + x.shortest_goal_path.join(' → ') : ''}` }),
      x.manual_playtest && x.manual_playtest.length ? $('div', { className: 'hint', style: 'text-transform:none', textContent: 'needs manual playtesting: ' + x.manual_playtest.join('; ') }) : null)),
      ...r.findings.filter(f => f.severity !== 'info').map(f => $('div', { className: f.severity, textContent: `${f.severity} [${f.code}] ${f.where}: ${f.msg}` })));
    return r;
  };

  S.register({ id: 'campaign', title: 'Campaign', async mount(panel) {
    el.panel = panel; el.overview = $('pre', { className: 'diff' }); el.levels = $('div'); el.units = $('div'); el.legend = $('div', { className: 'chips' });
    el.powers = $('div'); el.decisions = $('div', { className: 'issues' }); el.find = $('div', { className: 'issues' }); el.sim = $('div');
    el.act = $('select'); el.act.onchange = () => { filter.act = el.act.value; render(); };
    const lead = $('input', { placeholder: 'lead', style: 'width:90px' }); lead.oninput = () => { filter.lead = lead.value; render(); };
    const kind = $('input', { placeholder: 'kind', style: 'width:90px' }); kind.oninput = () => { filter.kind = kind.value; render(); };
    const simLevel = $('input', { placeholder: 'level ids (empty: all)', style: 'width:100%' });
    panel.append($('h3', { textContent: 'Campaign' }),
      $('p', { className: 'hint', textContent: 'Derived from the campaign files, the levels\' hand-overs, the production register (when present), quests and story grants (tools/campaignfx.py). Read-only: order and status are author and register data.' }),
      el.legend, $('details', { open: true }, $('summary', { textContent: 'Overview (AI-compact)' }), el.overview),
      $('details', { open: true }, $('summary', { textContent: 'Implemented levels (play order, party, hand-overs)' }), el.levels),
      $('details', {}, $('summary', { textContent: 'Register units by act / route / hub' }), $('div', { className: 'row' }, el.act, lead, kind), el.units),
      $('details', {}, $('summary', { textContent: 'Story power grants' }), el.powers),
      $('details', { open: true }, $('summary', { textContent: 'Open author decisions (never resolved here)' }), el.decisions),
      $('details', { open: true }, $('summary', { textContent: 'Model and continuity findings' }), el.find),
      $('details', {}, $('summary', { textContent: 'Progression search (softlocks, impossible states)' }), simLevel,
        btn('Run bounded search', () => W.simulate(simLevel.value.split(/[,\s]+/).filter(Boolean))), el.sim),
      btn('↻ Reload', load));
    // the model is derived on the server (continuity and findings take a moment): load it when the tab is first opened
    const first = async () => { if (data) return; try { await load(); } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Campaign data failed: ' + e.message })); } };
    S.on('tab', id => { if (id === 'campaign') first(); });
    W.ready = true;
  } });
  Object.defineProperties(W, { data: { get: () => data } });
  S.campaign = W;

  // ---------------------------------------------------------------- advanced playtest
  let cfgs = [], cur = null, pel = {}, poll = 0;
  const list = s => (s || '').split(/[,\s]+/).filter(Boolean);
  const jparse = s => { s = (s || '').trim(); return s ? JSON.parse(s) : undefined; };
  // debug overrides that have no field of their own (Phase 7A): forced utilities, wallet, encounter states, cleared flags
  const OVR = ['utilities', 'wallet', 'encounter_state', 'clear_flags'];
  function form() {
    const c = { name: pel.name.value || undefined, room: pel.room.value || undefined, spawn: pel.spawn.value || undefined, hero: pel.hero.value || undefined, party: list(pel.party.value),
      flags: list(pel.flags.value), inventory: list(pel.inv.value), invulnerable: pel.inv_.checked, unlimited_resources: pel.res.checked, event_log: pel.ev.checked, condition_log: pel.cl.checked,
      overlays: [pel.col.checked ? 'collision' : null, pel.reach.checked ? 'reach' : null].filter(Boolean) };
    if (pel.marks.value !== '') c.marks = +pel.marks.value; if (pel.hp.value !== '') c.hp = +pel.hp.value;
    if (pel.san.value !== '' && c.hero) c.sanity = { [c.hero]: +pel.san.value };
    for (const [k, i] of [['quests', pel.quests], ['abilities', pel.abil], ['equip', pel.equip]]) { const v = jparse(i.value); if (v) c[k] = v; }
    if (pel.enc.value) c.encounter = pel.enc.value;
    const ov = jparse(pel.ovr.value); if (ov) for (const k of OVR) if (ov[k] !== undefined) c[k] = ov[k];   // Phase 7A overrides
    for (const k of Object.keys(c)) if (c[k] === undefined || (Array.isArray(c[k]) && !c[k].length)) delete c[k];
    return c;
  }
  function fill(c) {
    c = c || {}; const ov = {}; for (const k of OVR) if (c[k] !== undefined) ov[k] = c[k]; pel.ovr.value = Object.keys(ov).length ? JSON.stringify(ov) : ''; pel.name.value = c.name || ''; pel.room.value = c.room || ''; pel.spawn.value = c.spawn || ''; pel.hero.value = c.hero || ''; pel.party.value = (c.party || []).join(', ');
    pel.flags.value = (c.flags || []).join(', '); pel.inv.value = (c.inventory || []).map(i => typeof i === 'string' ? i : i.id).join(', '); pel.marks.value = c.marks ?? ''; pel.hp.value = c.hp ?? '';
    pel.san.value = c.sanity && c.hero ? c.sanity[c.hero] : ''; pel.quests.value = c.quests ? JSON.stringify(c.quests) : ''; pel.abil.value = c.abilities ? JSON.stringify(c.abilities) : '';
    pel.equip.value = c.equip ? JSON.stringify(c.equip) : ''; pel.enc.value = c.encounter || ''; pel.inv_.checked = !!c.invulnerable; pel.res.checked = !!c.unlimited_resources;
    pel.ev.checked = c.event_log !== false; pel.cl.checked = !!c.condition_log; pel.col.checked = (c.overlays || []).includes('collision'); pel.reach.checked = (c.overlays || []).includes('reach');
  }
  P.start = async c => {
    if (c) fill(c); c = c || form(); if (c.level) await openLevel(c.level, c.room);
    const st = S.bridge().playtest(c); document.getElementById('play').textContent = 'Stop playtest'; clearInterval(poll); poll = setInterval(show, 500); show(); return st;
  };
  P.stop = () => { clearInterval(poll); const r = S.bridge().playtestStop(); document.getElementById('play').textContent = 'Playtest'; show(); return r; };
  P.state = () => S.bridge().playtestState();
  // Phase 7C: export a diagnostic package of the live preview into build/diagnostics/ (./shadows diag show|repro)
  P.diagnostic = async note => { const pkg = S.bridge().exportDiagnostic(note || 'Studio playtest'); if (!pkg) return null; const r = await S.post('/api/diagnostic', { package: pkg }); if (pel.out) pel.out.textContent = 'diagnostic saved: ' + r.saved + ' (' + Math.round(r.bytes / 1024) + ' KB)'; return r; };
  P.save = async () => { const c = { ...form(), level: S.doc && S.doc.id }; try { const r = await S.post('/api/playtest/save', { config: c, revision: cur && cur.name === c.name ? cur.revision : undefined }); await refresh(); return r; } catch (e) { pel.out.textContent = e.message; return { error: e.message }; } };
  P.load = name => { cur = cfgs.find(x => x.name === name); fill(cur && cur.config); return cur; };
  async function refresh() { cfgs = (await S.api('/api/playtest/list')).configs; opt(pel.pick, [['', `saved configurations and fixtures (${cfgs.length})`], ...cfgs.map(x => [x.name, x.name + (x.config.level ? ' · ' + x.config.level : '') + (x.readonly ? ' (read-only fixture)' : '')])], cur && cur.name); }
  function show() {
    let s; try { s = P.state(); } catch (e) { return; }
    pel.out.textContent = !s.running ? 'not running' : [`${s.name || '(unsaved)'} · ${s.hero} [${s.party.join(', ')}] in ${s.room} · hp ${s.hp}${s.invuln ? ' (invulnerable)' : ''} · marks ${s.marks}`,
      `inventory: ${s.inventory.join(', ') || '—'}`, `quests: ${s.quests.map(q => q.id + ':' + q.state).join(', ') || '—'}`,
      'events:', ...s.events.slice(-12).map(e => `  ${e.t}s ${e.type} ${e.data}`), 'conditions:', ...s.conds.slice(-12).map(c => `  ${c.t}s ${c.r ? '✓' : '✗'} ${c.c}`)].join('\n');
  }
  S.register({ id: 'playtest', title: 'Playtest', async mount(panel) {
    const i = (ph, w) => $('input', { placeholder: ph, style: `width:${w || '100%'}` });
    Object.assign(pel, { name: i('name (snake_case)', '160px'), room: i('room', '100px'), spawn: i('spawn', '90px'), hero: i('hero', '80px'), party: i('party ids', '140px'), flags: i('flags set'), inv: i('inventory item ids'),
      marks: i('marks', '70px'), hp: i('hp', '60px'), san: i('Sanity', '70px'), quests: i('quest states {"id":"active"}'), abil: i('abilities {"evan":["…"]}'), equip: i('equipped {"evan":{"weapon":"…"}}'),
      enc: i('start encounter id', '160px'), ovr: i('overrides {"utilities":["evan:telepathy"],"wallet":{…},"encounter_state":{…},"clear_flags":[…]}'), out: $('pre', { className: 'diff' }), pick: $('select') });
    const cb = t => { const c = $('input', { type: 'checkbox' }); return [c, $('label', { className: 'hint' }, c, ' ' + t)]; };
    let l; [pel.inv_, l] = cb('debug invulnerability'); const L1 = l; [pel.res, l] = cb('unlimited Sanity / mana'); const L2 = l; [pel.ev, l] = cb('event log'); const L3 = l; pel.ev.checked = true;
    [pel.cl, l] = cb('condition log'); const L4 = l; [pel.col, l] = cb('collision overlay'); const L5 = l; [pel.reach, l] = cb('interaction reach overlay'); const L6 = l;
    pel.pick.onchange = () => pel.pick.value && P.load(pel.pick.value);
    panel.append($('h3', { textContent: 'Advanced playtest' }),
      $('p', { className: 'hint', textContent: 'Start the open level from a configured state. Debug state is never saved (saves are refused during the session) and never written to content; configurations are saved in design/playtest/.' }),
      $('div', { className: 'row' }, pel.pick, pel.name, btn('Save configuration', P.save)),
      $('div', { className: 'row' }, pel.room, pel.spawn, pel.hero, pel.party), pel.flags, pel.inv, $('div', { className: 'row' }, pel.marks, pel.hp, pel.san, pel.enc), pel.quests, pel.abil, pel.equip, pel.ovr,
      $('div', { className: 'row' }, L1, L2, L3, L4, L5, L6), $('div', { className: 'row' }, btn('▶ Start playtest', () => P.start()), btn('■ Stop', P.stop), btn('⇩ Export diagnostic', () => P.diagnostic())), pel.out);
    try { await refresh(); } catch (e) { pel.out.textContent = 'playtest list failed: ' + e.message; }
    P.ready = true;
  } });
  S.playtest = P;
})();
