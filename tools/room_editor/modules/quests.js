'use strict';
// Quest editor (Shadows 2D Studio; Infrastructure Phase 6B; design/rules/narrative.md "Quests").
// Edits content/quests/*.quest.json (shadows2d.quest/1). Validation, the graph and the journal preview come from
// tools/questfx.py on the server (the conformance-tested mirror of the engine runtime engine/shared/questfx.js), so the
// editor keeps no reading of its own. Planning records are clearly marked and never reach the game. Saves are atomic
// and revision-checked; undo/redo cover every edit; references open their own Studio editors.
(() => {
  const S = window.Studio;
  const W = {};   // test hook: window.Studio.quests
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  const btn = (t, fn, title) => { const b = $('button', { textContent: t, title: title || t }); b.onclick = fn; return b; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const copy = o => JSON.parse(JSON.stringify(o));
  const json = v => JSON.stringify(v);
  const parse = (s, d) => { s = (s || '').trim(); return s ? JSON.parse(s) : d; };
  let meta = null, cur = null, el = {}, sel = null, past = [], future = [], valT = 0;

  const dirty = () => cur && JSON.stringify(cur.doc) !== cur.saved;
  const note = s => { if (el.status) el.status.textContent = s; };
  const stages = () => (cur.doc.stages = cur.doc.stages || [{ id: 'main', objectives: cur.doc.objectives || [] }]);
  const objs = () => stages().flatMap((s, si) => (s.objectives || []).map((o, oi) => ({ o, s, si, oi })));
  function edit(fn, what) {
    const before = JSON.stringify(cur.doc);
    try { fn(); } catch (e) { cur.doc = JSON.parse(before); note(e.message); return false; }
    if (JSON.stringify(cur.doc) === before) return false;
    if (cur.doc.objectives && cur.doc.stages) delete cur.doc.objectives;
    past.push(before); if (past.length > 300) past.shift(); future = [];
    note(what || 'edited'); after(); return true;
  }
  function after() { clearTimeout(valT); valT = setTimeout(validate, 120); render(); el.dirty.textContent = dirty() ? '● unsaved' : ''; }
  W.undo = () => { if (!past.length) return; future.push(JSON.stringify(cur.doc)); cur.doc = JSON.parse(past.pop()); after(); };
  W.redo = () => { if (!future.length) return; past.push(JSON.stringify(cur.doc)); cur.doc = JSON.parse(future.pop()); after(); };
  async function validate() {
    if (!cur) return null;
    const c0 = cur, r = await S.post('/api/quest/validate', { document: cur.doc, path: cur.path });
    if (cur !== c0) return r;   // another quest opened while this answer was in flight: it belongs to the old one
    Object.assign(cur, { findings: r.findings, graph: r.graph, mermaid: r.mermaid }); findings(); drawGraph(); return r;
  }

  async function refresh() {
    meta = await S.api('/api/quest/list');
    opt(el.pick, [['', `open quest… (${meta.quests.length})`], ...meta.quests.map(q => [q.id, `${q.status === 'planning' ? '◌ ' : '● '}${q.id} · ${q.lead || '—'}`])], cur && cur.id);
    opt(el.tpl, Object.entries(meta.catalog.templates).filter(([, t]) => t.params && t.available !== false && !/^encounter/.test(t.title.toLowerCase())).filter(([k]) => !k.startsWith('encounter'))
      .map(([k, t]) => [k, t.title]));
  }
  async function open(id) {
    if (dirty() && !confirm('Discard unsaved quest changes?')) return;
    const d = await S.api('/api/quest/get?id=' + encodeURIComponent(id));
    cur = { ...d, doc: d.document, saved: JSON.stringify(d.document) }; past = []; future = []; sel = null;
    el.pick.value = id; render(); findings(); drawGraph(); el.dirty.textContent = ''; W.ready = true; note('opened ' + id); return cur;
  }
  W.save = async () => {
    try { const r = await S.post('/api/quest/save', { id: cur.id, document: cur.doc, revision: cur.revision });
      cur.revision = r.revision; cur.saved = JSON.stringify(cur.doc); cur.findings = r.findings; findings(); el.dirty.textContent = ''; note(r.unchanged ? 'no changes: file untouched' : 'saved (validated, atomic)'); return r;
    } catch (e) { note(e.message); return { error: e.message }; }
  };
  W.instantiate = async (template, id, params) => S.post('/api/quest/instantiate', { template, id, params, kind: 'quest' });
  W.createFromTemplate = async (template, id, params) => { try { const r = await S.post('/api/quest/new', { template, id, params }); await refresh(); return open(r.id); } catch (e) { note(e.message); return { error: e.message }; } };
  W.newFromForm = async () => {
    const T = meta.catalog.templates[el.tpl.value], id = prompt('New quest id (snake_case):'); if (!id) return;
    const params = {};
    for (const [k, spec] of Object.entries(T.params || {})) { const v = prompt(`${k}: ${spec.doc || ''}${spec.default != null ? ' (default ' + spec.default + ')' : ''}`, spec.default != null ? spec.default : ''); if (v !== null && v !== '') params[k] = v; }
    return W.createFromTemplate(el.tpl.value, id, params);
  };

  // ---------------------------------------------------------------- editing helpers (test hooks)
  W.set = (key, value) => edit(() => { if (value === undefined || value === '' || value === null) delete cur.doc[key]; else cur.doc[key] = value; }, key);
  W.addStage = id => edit(() => { const st = stages(); id = id || 'stage_' + (st.length + 1); if (st.some(s => s.id === id)) throw Error('stage id exists'); st.push({ id, title: 'TODO', objectives: [] }); }, 'added stage');
  W.addObjective = (stageId, o) => edit(() => {
    const st = stages().find(s => s.id === (stageId || stages()[stages().length - 1].id)); if (!st) throw Error('no stage ' + stageId);
    const ids = new Set(objs().map(x => x.o.id)); let id = (o && o.id) || 'objective', i = 1; while (ids.has(id)) id = ((o && o.id) || 'objective') + '_' + (++i);
    st.objectives.push({ id, type: 'condition', title: 'TODO', ...(o || {}), ...{ id } }); sel = id;
  }, 'added objective');
  W.setObjective = (id, fn) => edit(() => { const x = objs().find(y => y.o.id === id); if (!x) throw Error('no objective ' + id); fn(x.o); }, 'edited ' + id);
  W.deleteObjective = id => edit(() => {
    for (const s of stages()) s.objectives = (s.objectives || []).filter(o => o.id !== id);
    for (const { o } of objs()) if (o.requires) { o.requires = o.requires.filter(r => r !== id); if (!o.requires.length) delete o.requires; }
    if (sel === id) sel = null;
  }, 'deleted objective');
  W.moveObjective = (id, stageId) => edit(() => { let o = null; for (const s of stages()) { const i = (s.objectives || []).findIndex(x => x.id === id); if (i >= 0) o = s.objectives.splice(i, 1)[0]; } stages().find(s => s.id === stageId).objectives.push(o); }, 'moved objective');

  // ---------------------------------------------------------------- render
  const field = (label, input) => $('label', { className: 'hint', style: 'display:block;text-transform:none' }, label, input);
  function jsonInput(value, onSet, ph) { const i = $('input', { value: value == null ? '' : json(value), placeholder: ph || '', style: 'width:100%;font:11px monospace' }); i.onchange = () => { try { onSet(parse(i.value, null)); } catch (e) { note('JSON: ' + e.message); } }; return i; }
  function render() {
    if (!el.body) return;
    if (!cur) { el.body.replaceChildren($('div', { className: 'hint', textContent: 'Open a quest or create one from a template.' })); return; }
    const d = cur.doc, planning = d.status === 'planning';
    el.badge.textContent = planning ? 'PLANNING RECORD · never reaches the game' : 'IMPLEMENTED · injected into the game'; el.badge.className = 'owner ' + (planning ? 'generated' : 'manual');
    const t = $('input', { value: d.title || '', style: 'width:100%' }); t.onchange = () => W.set('title', t.value);
    const st = $('select'); opt(st, [['implemented', 'implemented'], ['planning', 'planning']], d.status || 'implemented'); st.onchange = () => W.set('status', st.value);
    const dz = $('select'); opt(dz, [['', '—'], ['A', '[A] approved'], ['C', '[C] canon'], ['P', '[P] proposal']], d.design || ''); dz.onchange = () => W.set('design', dz.value || undefined);
    const lead = $('select'); opt(lead, [['', '(any)'], ...meta.characters.map(c => [c, c])], d.lead || ''); lead.onchange = () => W.set('lead', lead.value || undefined);
    const cat = $('select'); opt(cat, meta.categories.map(c => [c, c]), d.category || 'side'); cat.onchange = () => W.set('category', cat.value);
    const mand = $('input', { type: 'checkbox', checked: !!d.mandatory }); mand.onchange = () => W.set('mandatory', mand.checked || undefined);
    const lvl = $('select'); opt(lvl, [['', '—'], ...Object.keys(meta.levels).sort().map(l => [l, l])], (d.scope || {}).level || ''); lvl.onchange = () => W.set('scope', { ...(d.scope || {}), level: lvl.value || undefined });
    const rows = [
      $('div', { className: 'row' }, el.badge), field('title', t),
      $('div', { className: 'row' }, field('status ', st), field('design ', dz), field('lead ', lead), field('category ', cat), $('label', { className: 'hint' }, mand, ' mandatory'), field('level ', lvl)),
      field('available if (condition JSON)', jsonInput(d.available_if, v => W.set('available_if', v), '{"flag":"…"}')),
      field('starts automatically when (condition JSON; else a {"quest":{"start":id}} effect starts it)', jsonInput((d.start || {}).when, v => W.set('start', v ? { when: v } : undefined))),
      field('turn-in (JSON {npc, dialogue}; completion then waits for {"quest":{"complete":id}})', jsonInput(d.turn_in, v => W.set('turn_in', v), '{"npc":"…","dialogue":"…"}')),
      field('complete if (optional extra condition)', jsonInput(d.complete_if, v => W.set('complete_if', v))),
      $('div', { className: 'row' }, $('label', { className: 'hint' }, (() => { const c = $('input', { type: 'checkbox', checked: !!d.can_fail }); c.onchange = () => W.set('can_fail', c.checked || undefined); return c; })(), ' can fail (only where designed)')),
      d.can_fail ? field('fail if', jsonInput(d.fail_if, v => W.set('fail_if', v))) : null,
      field('quest items (key items removed on completion; JSON list: id or {id, evidence, transfer_to})', jsonInput(d.items, v => W.set('items', v), '["item_id"]')),
      field(`rewards (authored effects only: ${meta.reward_effects.join(', ')}; executed exactly once per run)`, jsonInput(d.rewards, v => W.set('rewards', v), '[]')),
      field('on complete (effects)', jsonInput(d.on_complete, v => W.set('on_complete', v))),
      field('journal (JSON {summary, completed, failed})', jsonInput(d.journal, v => W.set('journal', v))),
      field('references (JSON {dialogues, events, cinematics, encounters:[{level,room,id}], rooms:[{level,room}]})', jsonInput(d.refs, v => W.set('refs', v))),
      refsRow(d),
      $('h4', { textContent: 'Stages and objectives' }), ...stages().map(stageBox),
      $('div', { className: 'row' }, btn('+ stage', () => W.addStage()), btn('+ objective', () => W.addObjective())),
    ];
    el.body.replaceChildren(...rows.filter(Boolean));
  }
  function refsRow(d) {
    const R = d.refs || {}, out = [];
    for (const id of R.dialogues || []) out.push(btn('dialogue ' + id + ' ↗', () => { document.querySelector('#tabs button[data-tab=dialogue]').click(); S.dialogue.open(id); }));
    for (const id of R.cinematics || []) out.push(btn('cinematic ' + id + ' ↗', () => { document.querySelector('#tabs button[data-tab=cinematics]').click(); S.cinematics.open(id); }));
    for (const r of [...(R.rooms || []), ...(R.encounters || [])]) out.push(btn(`room ${r.level}/${r.room}${r.id ? ' · ' + r.id : ''} ↗`, () => W.openRoom(r.level, r.room)));
    return out.length ? $('div', { className: 'row' }, ...out) : null;
  }
  W.openRoom = async (level, room) => {
    const p = meta.levels[level]; if (!p) return note('unknown level ' + level);
    if (S.path !== p) { const L = document.getElementById('level'); L.value = p; L.onchange(); const t0 = Date.now(); while ((S.path !== p || !S.doc) && Date.now() - t0 < 15000) await new Promise(r => setTimeout(r, 50)); }
    if (S.doc.rooms.some(r => r.id === room)) S.switchRoom(room); return S.doc.id;
  };
  function stageBox(s) {
    const head = $('div', { className: 'row' }, $('b', { textContent: 'stage ' + s.id }), (() => { const t = $('input', { value: s.title || '', placeholder: 'title' }); t.onchange = () => edit(() => { s.title = t.value; }, 'stage title'); return t; })(),
      btn('+ objective here', () => W.addObjective(s.id)));
    return $('div', { className: 'detail' }, head, ...(s.objectives || []).map(o => objBox(o, s)));
  }
  function objBox(o, s) {
    const typ = $('select'); opt(typ, [...Object.keys(meta.types).map(k => [k, k]), ...Object.keys(meta.unsupported).map(k => [k, k + ' (unsupported)'])], o.type); typ.onchange = () => W.setObjective(o.id, x => { x.type = typ.value; });
    const others = objs().map(x => x.o.id).filter(i => i !== o.id);
    const req = $('select', { multiple: true, size: Math.min(4, Math.max(2, others.length)) }); opt(req, others.map(i => [i, i])); for (const op of req.options) op.selected = (o.requires || []).includes(op.value);
    req.onchange = () => W.setObjective(o.id, x => { const v = [...req.selectedOptions].map(q => q.value); if (v.length) x.requires = v; else delete x.requires; });
    const grp = $('input', { value: o.group || '', placeholder: 'alternative group', style: 'width:120px' }); grp.onchange = () => W.setObjective(o.id, x => { if (grp.value) x.group = grp.value; else delete x.group; });
    const opt_ = $('input', { type: 'checkbox', checked: !!o.optional }); opt_.onchange = () => W.setObjective(o.id, x => { if (opt_.checked) x.optional = true; else delete x.optional; });
    const title = $('input', { value: o.title || '', style: 'width:100%' }); title.onchange = () => W.setObjective(o.id, x => { x.title = title.value; });
    const info = meta.types[o.type] || {};
    return $('div', { className: 'detail', style: sel === o.id ? 'border-color:#fff389' : '' },
      $('div', { className: 'row' }, $('b', { textContent: o.id }), typ, $('label', { className: 'hint' }, opt_, ' optional'), grp, btn('✕', () => W.deleteObjective(o.id))),
      $('div', { className: 'hint', style: 'text-transform:none', textContent: (info.mechanic || meta.unsupported[o.type] || '') + (info.target && info.target.length ? ' · target: ' + info.target.join(', ') : '') }),
      title, field('target (JSON)', jsonInput(o.target, v => W.setObjective(o.id, x => { if (v) x.target = v; else delete x.target; }), '{"npc":"…"}')),
      field('complete if (condition; latched once true)', jsonInput(o.complete_if, v => W.setObjective(o.id, x => { if (v) x.complete_if = v; else delete x.complete_if; }))),
      field(`on (trigger: ${meta.triggers.join(', ')})`, jsonInput(o.on, v => W.setObjective(o.id, x => { if (v) x.on = v; else delete x.on; }), '["room_enter",{"room":"…"}]')),
      $('div', { className: 'row' }, $('span', { className: 'hint', textContent: 'requires' }), req, others.length ? null : $('span', { className: 'hint', textContent: '(no other objectives)' })));
  }
  function findings() {
    if (!el.find || !cur) return;
    const F = (cur.findings || []).filter(f => f.severity !== 'info');
    el.find.replaceChildren(...(F.length ? F.map(f => $('div', { className: f.severity, textContent: `${f.severity} [${f.code}] ${f.where.replace(/^.*?: /, '')}: ${f.msg}` })) : [$('div', { className: 'hint', textContent: 'No errors or warnings.' })]));
  }
  // dependency graph (SVG): stages left to right, objectives stacked; requires = solid, alternatives = dashed
  function drawGraph() {
    if (!el.svg || !cur || !cur.graph) return;
    const NS = 'http://www.w3.org/2000/svg', sv = (t, a, x) => { const e = document.createElementNS(NS, t); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); if (x != null) e.textContent = x; return e; };
    const G = cur.graph, pos = {}, col = {}, rows = {};
    for (const n of G.nodes) { const c = n.kind === 'start' ? 0 : n.kind === 'end' ? 2 * (Math.max(0, ...G.nodes.filter(x => x.si != null).map(x => x.si)) + 1) + 1 : n.kind === 'stage' ? 2 * n.si + 1 : 2 * n.si + 2; col[n.id] = c; rows[c] = (rows[c] || 0) + 1; pos[n.id] = { x: 10 + c * 120, y: 10 + (rows[c] - 1) * 50 }; }
    const g = sv('g', {});
    for (const e of G.edges) { const a = pos[e.from], b = pos[e.to]; if (!a || !b) continue; g.append(sv('line', { x1: a.x + 100, y1: a.y + 16, x2: b.x, y2: b.y + 16, stroke: e.kind === 'requires' ? '#ffd77a' : '#7f93a8', 'stroke-dasharray': e.kind === 'alt' ? '4 3' : '' })); }
    for (const n of G.nodes) { const p = pos[n.id]; const box = sv('g', { transform: `translate(${p.x},${p.y})`, 'data-qnode': n.id, style: 'cursor:pointer' });
      box.append(sv('rect', { width: 100, height: 32, rx: 4, fill: n.kind === 'objective' ? (n.optional ? '#1b2632' : '#1f3326') : '#253342', stroke: n.group ? '#8be2da' : '#33414f', 'stroke-dasharray': n.optional ? '3 2' : '' }));
      box.append(sv('text', { x: 4, y: 13, 'font-size': 10, fill: '#dae5ef' }, (n.label || n.id).slice(0, 18)));
      box.append(sv('text', { x: 4, y: 26, 'font-size': 9, fill: '#a6b6c7' }, (n.type || n.kind) + (n.group ? ' · alt ' + n.group : '')));
      box.onclick = () => { if (n.kind === 'objective') { sel = n.id.slice(4); render(); } };
      g.append(box); }
    const w = Math.max(...Object.values(pos).map(p => p.x)) + 120, h = Math.max(...Object.values(pos).map(p => p.y)) + 50;
    el.svg.setAttribute('viewBox', `0 0 ${w} ${h}`); el.svg.replaceChildren(g);
  }
  // journal preview: tools/questfx.py (the engine runtime's conformance-tested mirror) on a configured state
  W.journal = async cfg => {
    const r = await S.post('/api/quest/journal', { document: cur.doc, state: cfg || stateCfg() });
    const sec = (name, rows) => rows.length ? [$('h4', { textContent: name }), ...rows.map(x => $('div', { className: 'detail' }, $('b', { textContent: x.title + (x.ready ? ' — ready to turn in' : '') }), $('div', { textContent: x.text || '' }),
      ...x.objectives.map(o => $('div', { className: 'hint', style: 'text-transform:none', textContent: `${o.done ? '☑' : o.open ? '☐' : '·'} ${o.title}${o.optional ? ' (optional)' : ''}${o.group ? ' [one of ' + o.group + ']' : ''}` }))))] : [];
    el.journal.replaceChildren($('div', { className: 'hint', textContent: `state of ${cur.id}: ${r.state}` }), ...sec('Active', r.journal.Active), ...sec('Completed', r.journal.Completed), ...sec('Failed', r.journal.Failed));
    return r;
  };
  function stateCfg() { const list = s => (s || '').split(/[,\s]+/).filter(Boolean); const cfg = { party: list(el.jParty.value), flags: list(el.jFlags.value), inventory: list(el.jInv.value) };
    try { const q = parse(el.jQuests.value, null); if (q) cfg.quests = q; } catch (e) { note('quests JSON: ' + e.message); } return cfg; }

  // structured patch import (shadows2d.narrative_patch/1, tools/narrative_context.py): revision-checked against the file,
  // validated, previewed (changed paths + findings), applied as ONE undoable edit; Save writes it.
  W.importPatch = async (patch, apply) => {
    try {
      const r = await S.post('/api/narrative/patch', { patch, current: cur.doc });
      if (el.patchOut) el.patchOut.textContent = `${r.ok ? 'valid' : 'NOT valid'} · changes: ${r.changed.join(', ') || 'none'}\n` + r.findings.filter(f => f.severity !== 'info').map(f => `${f.severity} [${f.code}] ${f.msg}`).join('\n');
      if (apply && r.ok) edit(() => { cur.doc = r.document; }, 'applied patch');
      return r;
    } catch (e) { if (el.patchOut) el.patchOut.textContent = e.message; return { error: e.message }; }
  };
  S.register({ id: 'quests', title: 'Quests', async mount(panel) {
    el.panel = panel; el.pick = $('select'); el.pick.onchange = () => el.pick.value && open(el.pick.value);
    el.tpl = $('select'); el.badge = $('span', { className: 'owner' }); el.dirty = $('span', { className: 'hint' }); el.status = $('div', { className: 'hint' });
    el.body = $('div', { className: 'form' }); el.find = $('div', { className: 'issues' }); el.journal = $('div');
    el.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); el.svg.setAttribute('style', 'width:100%;height:220px;background:#0d1219;border:1px solid #33414f;border-radius:4px');
    el.jParty = $('input', { placeholder: 'party (evan)', style: 'width:110px' }); el.jFlags = $('input', { placeholder: 'flags', style: 'width:100%' }); el.jInv = $('input', { placeholder: 'inventory', style: 'width:100%' });
    el.jQuests = $('input', { placeholder: 'quest states {"id":"active"}', style: 'width:100%;font:11px monospace' });
    panel.append($('h3', { textContent: 'Quest editor' }),
      $('p', { className: 'hint', textContent: 'shadows2d.quest/1. Validation, graph and journal come from tools/questfx.py, the tested mirror of the engine runtime. Rewards are authored effects that run exactly once; planning records never reach the game.' }),
      $('div', { className: 'row' }, el.pick, btn('↻', () => cur && open(cur.id), 'Reload from disk')),
      $('details', {}, $('summary', { textContent: 'New from template' }), $('div', { className: 'row' }, el.tpl, btn('Create…', W.newFromForm))),
      $('div', { className: 'row' }, btn('↶', W.undo, 'Undo'), btn('↷', W.redo, 'Redo'), btn('Validate', validate), btn('Save', W.save), el.dirty),
      el.svg, $('details', { open: true }, $('summary', { textContent: 'Validation' }), el.find), el.body,
      $('details', {}, $('summary', { textContent: 'Import patch (from ChatGPT)' }), (el.patchIn = $('textarea', { rows: 4, style: 'width:100%;font:11px monospace', placeholder: 'shadows2d.narrative_patch/1' })),
        $('div', { className: 'row' }, btn('Preview', () => { try { W.importPatch(JSON.parse(el.patchIn.value), false); } catch (e) { el.patchOut.textContent = 'JSON: ' + e.message; } }),
          btn('Apply (undoable)', () => { try { W.importPatch(JSON.parse(el.patchIn.value), true); } catch (e) { el.patchOut.textContent = 'JSON: ' + e.message; } }),
          btn('Export AI context', async () => { const p = await S.post('/api/narrative/context', { kind: 'quest', id: cur.id }); S.download(new Blob([JSON.stringify(p, null, 1)], { type: 'application/json' }), `${cur.id}__context.json`); })),
        (el.patchOut = $('pre', { className: 'diff' }))),
      $('details', {}, $('summary', { textContent: 'Journal preview' }), $('div', { className: 'row' }, el.jParty), el.jFlags, el.jInv, el.jQuests, btn('Preview journal', () => W.journal()), el.journal),
      el.status);
    try { await refresh(); } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Quest data failed: ' + e.message })); return; }
    render(); W.ready = true;
  } });
  Object.assign(W, { open, refresh, validate, select: id => { sel = id; render(); } });
  Object.defineProperties(W, { cur: { get: () => cur }, meta: { get: () => meta } });
  S.quests = W;
})();
