'use strict';
// Dialogue editor (Shadows 2D Studio; Infrastructure Phase 6A; design/rules/narrative.md).
// Visual graph + structured text editing of shadows2d.dialogue/1 files (the existing format: no migration). Every
// reading of the data goes through tools/dialoguefx.py on the server (validation, text form, layout); previews run the
// ENGINE's own dialogue, condition and effect runtime in the stage (bridge.js dlg*) on a private copy of the state that
// is thrown away on stop. Saves are atomic and revision-checked; undo/redo cover every edit.
(() => {
  const S = window.Studio;
  const W = {};   // test hook: window.Studio.dialogue
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  const btn = (t, fn, title) => { const b = $('button', { textContent: t, title: title || t }); b.onclick = fn; return b; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const copy = o => JSON.parse(JSON.stringify(o));
  const NW = 200, NH = 64;
  let meta = null, cur = null, el = {}, sel = null, past = [], future = [], valT = 0, view = { x: 0, y: 0, z: 0.8 }, drag = null, filter = '';
  let pstate = null;   // preview state (bridge.dlgState)

  // ---------------------------------------------------------------- data + undo
  const nodes = () => (cur && cur.doc.nodes) || {};
  const layoutOf = id => ((cur.doc._layout || {})[id]) || cur.auto[id] || { x: 40, y: 40 };
  const dirty = () => cur && JSON.stringify(cur.doc) !== cur.saved;
  const note = s => { if (el.status) el.status.textContent = s; };
  function edit(fn, what, keepText) {
    const before = JSON.stringify(cur.doc);
    try { fn(); } catch (e) { cur.doc = JSON.parse(before); note(e.message); return false; }
    if (JSON.stringify(cur.doc) === before) return false;
    past.push(before); if (past.length > 300) past.shift(); future = [];
    note(what || 'edited'); after(keepText); return true;
  }
  function after(keepText) { scheduleValidate(keepText); draw(); inspect(); entryPanel(); el.dirty.textContent = dirty() ? '● unsaved' : ''; }
  W.undo = () => { if (!past.length) return; future.push(JSON.stringify(cur.doc)); cur.doc = JSON.parse(past.pop()); after(); };
  W.redo = () => { if (!future.length) return; past.push(JSON.stringify(cur.doc)); cur.doc = JSON.parse(future.pop()); after(); };
  function scheduleValidate(keepText) { clearTimeout(valT); valT = setTimeout(() => validate(keepText), 120); }
  // A validation answers for the document and request it was sent for: if another dialogue was opened, or a newer
  // validation started, while it was in flight, its findings and text form are stale and must not reach the editor
  // (they overwrote the text box with the previous dialogue's text, which "Apply text" then parsed into this one).
  // Answers apply in request order: one older than the last applied answer is dropped, a newer one still applies.
  let valGen = 0, valApplied = 0;
  async function validate(keepText) {
    if (!cur) return null;
    const c0 = cur, gen = ++valGen;
    const r = await S.post('/api/dlg/validate', { id: cur.id, document: cur.doc });
    if (cur !== c0 || gen < valApplied) return r;
    valApplied = gen;
    cur.findings = r.findings || []; cur.auto = r.auto_layout || cur.auto;
    if (!keepText && el.text && document.activeElement !== el.text) el.text.value = r.text;
    findings(); draw(); return r;
  }
  const uniqueNode = base => { let i = 1, s = base; while (nodes()[s]) s = base + '_' + (++i); return s; };

  // ---------------------------------------------------------------- open / new / save
  async function refreshList() {
    meta = await S.api('/api/dlg/list');
    const lv = el.levelFilter.value;
    opt(el.levelFilter, [['', 'all levels'], ...[...new Set(meta.dialogues.map(d => d.level || '(shared)'))].sort().map(l => [l, l])], lv);
    listPicker();
    opt(el.tpl, Object.entries(meta.templates).map(([k, v]) => [k, v.title]));
    opt(el.newLevel, Object.keys(meta.levels).sort().map(k => [k, k]), S.doc && S.doc.id);
  }
  function listPicker() {
    const lv = el.levelFilter.value, q = el.search.value.toLowerCase();
    const rows = meta.dialogues.filter(d => (!lv || (d.level || '(shared)') === lv) && (!q || d.id.includes(q) || (d.title || '').toLowerCase().includes(q)));
    opt(el.pick, [['', `open dialogue… (${rows.length})`], ...rows.map(d => [d.id, `${d.id} · ${d.nodes} nodes`])], cur && cur.id);
  }
  async function open(id) {
    if (dirty() && !confirm('Discard unsaved dialogue changes?')) { el.pick.value = cur.id; return; }
    if (pstate) await W.stopPreview();
    clearTimeout(valT); valApplied = ++valGen;   // a validation scheduled or in flight for the previous document is dropped
    const d = await S.api('/api/dlg/get?id=' + encodeURIComponent(id));
    cur = { id, ...d, doc: d.document, saved: JSON.stringify(d.document), auto: d.auto_layout, findings: d.findings };
    past = []; future = []; sel = null; view = { x: 0, y: 0, z: 0.8 };
    el.pick.value = id; el.text.value = d.text;
    el.info.textContent = `${d.path} · level ${d.level || '—'} · used by ${d.uses.length ? d.uses.map(u => `${u.room}/${u.npc || u.via}`).join(', ') : 'nothing yet'}`;
    findings(); entryPanel(); inspect(); draw(); fit(); el.dirty.textContent = ''; W.ready = true; note('opened ' + id);
    return cur;
  }
  W.newDialogue = async () => {
    const id = prompt('New dialogue id (snake_case):'); if (!id) return;
    const r = await S.post('/api/dlg/new', { level: el.newLevel.value, id, template: el.tpl.value, speaker: el.newSpeaker.value || undefined, hero: (S.doc && S.doc.player && S.doc.player.party || [])[0] });
    await refreshList(); await open(r.id);
  };
  W.save = async () => {
    if (!cur) return;
    try {
      const r = await S.post('/api/dlg/save', { id: cur.id, document: cur.doc, revision: cur.revision });
      cur.revision = r.revision; cur.saved = JSON.stringify(cur.doc); cur.findings = r.findings || cur.findings; findings();
      el.dirty.textContent = ''; note(r.unchanged ? 'no changes: file untouched' : 'saved (validated, atomic)'); return r;
    } catch (e) { note(e.message); return { error: e.message }; }
  };

  // ---------------------------------------------------------------- graph editing
  W.addNode = (from, how) => edit(() => {
    const id = uniqueNode('node');
    const spk = (from && nodes()[from] && nodes()[from].speaker) || Object.keys(cur.doc.speakers || {})[0] || 'narrator';
    cur.doc.nodes[id] = { speaker: spk, lines: ['TODO line'], next: '@end' };
    if (from && nodes()[from]) {
      const f = nodes()[from];
      if (how === 'choice') { delete f.next; (f.choices = f.choices || []).push({ text: 'TODO choice', next: id }); }
      else { f.next = id; }
      const p = layoutOf(from); (cur.doc._layout = cur.doc._layout || {})[id] = { x: p.x + 260, y: p.y };
    }
    sel = id;
  }, 'added node');
  W.duplicateNode = id => edit(() => { id = id || sel; const n = nodes()[id]; if (!n) throw Error('select a node'); const nid = uniqueNode(id + '_copy');
    cur.doc.nodes[nid] = copy(n); const p = layoutOf(id); (cur.doc._layout = cur.doc._layout || {})[nid] = { x: p.x + 30, y: p.y + 90 }; sel = nid; }, 'duplicated node');
  W.deleteNode = id => edit(() => {
    id = id || sel; if (!nodes()[id]) throw Error('select a node');
    const refs = [];
    for (const [k, n] of Object.entries(nodes())) { if (n.next === id) refs.push(k); for (const c of n.choices || []) if (c.next === id) refs.push(k); }
    if ((cur.doc.entry || []).some(e => e.node === id)) refs.push('entry');
    if (refs.length && !confirm(`${id} is the target of ${refs.join(', ')}. Delete and point those at @end?`)) throw Error('cancelled');
    delete cur.doc.nodes[id]; if (cur.doc._layout) delete cur.doc._layout[id];
    for (const n of Object.values(nodes())) { if (n.next === id) n.next = '@end'; for (const c of n.choices || []) if (c.next === id) c.next = '@end'; }
    cur.doc.entry = (cur.doc.entry || []).filter(e => e.node !== id); sel = null;
  }, 'deleted node');
  W.renameNode = (id, nid) => edit(() => {
    if (!/^[a-z0-9_]+$/.test(nid)) throw Error('node ids are snake_case'); if (nodes()[nid]) throw Error(nid + ' exists');
    const out = {}; for (const [k, v] of Object.entries(nodes())) out[k === id ? nid : k] = v; cur.doc.nodes = out;
    for (const n of Object.values(out)) { if (n.next === id) n.next = nid; for (const c of n.choices || []) if (c.next === id) c.next = nid; }
    for (const e of cur.doc.entry || []) if (e.node === id) e.node = nid;
    if (cur.doc._layout && cur.doc._layout[id]) { cur.doc._layout[nid] = cur.doc._layout[id]; delete cur.doc._layout[id]; }
    sel = nid;
  }, 'renamed node');
  W.connect = (from, to, how) => edit(() => {
    const f = nodes()[from]; if (!f) throw Error('no source node');
    if (how === 'choice' || (f.choices && f.choices.length)) { delete f.next; (f.choices = f.choices || []).push({ text: 'TODO choice', next: to }); }
    else f.next = to;
  }, `connected ${from} → ${to}`);
  W.setField = (id, fn, what) => edit(() => fn(nodes()[id]), what || 'edited ' + id);
  W.autoLayout = () => edit(() => { delete cur.doc._layout; }, 'automatic layout');
  W.setEntry = list => edit(() => { cur.doc.entry = list; }, 'entry rules');
  W.applyText = async () => {
    try {
      const r = await S.post('/api/dlg/parse', { id: cur.id, text: el.text.value, base: cur.doc });
      edit(() => { cur.doc = r.document; }, 'applied text', true);
      return r;
    } catch (e) { note('text: ' + e.message); return { error: e.message }; }
  };

  // ---------------------------------------------------------------- graph drawing (SVG)
  const NS = 'http://www.w3.org/2000/svg';
  const sv = (tag, attrs, txt) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v); if (txt != null) e.textContent = txt; return e; };
  const sevOf = id => { let s = null; for (const f of (cur && cur.findings) || []) if (f.where.endsWith('node ' + id) || f.where.includes('node ' + id + ' ')) { if (f.severity === 'error') return 'error'; if (f.severity === 'warning') s = 'warning'; } return s; };
  const textOf = n => (n.lines || []).map(l => typeof l === 'string' ? l : `${l.speaker}: ${l.text}`).join(' ');
  function fit() { const ps = Object.keys(nodes()).map(layoutOf); if (!ps.length) return; const w = el.svg.clientWidth || 700; const mx = Math.max(...ps.map(p => p.x)) + NW + 40; view.z = Math.max(0.35, Math.min(1, w / mx)); view.x = 0; view.y = 0; draw(); }
  function draw() {
    if (!el.svg || !cur) return;
    const g = sv('g', { transform: `translate(${view.x},${view.y}) scale(${view.z})` });
    const q = filter.toLowerCase(); const visited = new Set((pstate && pstate.visited) || []); const at = pstate && pstate.line && pstate.line.node;
    const edge = (a, b, label, cls) => {
      const p = layoutOf(a), r = b === '@end' ? { x: p.x + NW + 60, y: p.y + NH + 20 } : layoutOf(b);
      const x1 = p.x + NW, y1 = p.y + NH / 2, x2 = r.x, y2 = r.y + (b === '@end' ? 8 : NH / 2), mx = (x1 + x2) / 2;
      g.append(sv('path', { d: `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`, fill: 'none', stroke: cls === 'choice' ? '#8be2da' : cls === 'cond' ? '#ffd77a' : '#7f93a8', 'stroke-width': 1.6, 'marker-end': 'url(#arr)' }));
      if (label) g.append(sv('text', { x: mx - 30, y: (y1 + y2) / 2 - 4, 'font-size': 10, fill: '#a6b6c7' }, label.slice(0, 28)));
      if (b === '@end') g.append(sv('text', { x: x2 + 2, y: y2 + 4, 'font-size': 10, fill: '#7f93a8' }, '@end'));
    };
    for (const [id, n] of Object.entries(nodes())) {
      if (n.next) edge(id, n.next, null, 'next');
      (n.choices || []).forEach((c, i) => nodes()[c.next] || c.next === '@end' ? edge(id, c.next, (c.if ? '◆ ' : '') + c.text, c.if ? 'cond' : 'choice') : null);
    }
    (cur.doc.entry || []).forEach((e, i) => { const p = layoutOf(e.node); if (!nodes()[e.node]) return; g.append(sv('text', { x: p.x, y: p.y - 6, 'font-size': 10, fill: e.if ? '#ffd77a' : '#8cff9e' }, `▶ entry ${i + 1}${e.if ? ' (if)' : ''}`)); });
    for (const [id, n] of Object.entries(nodes())) {
      const p = layoutOf(id), s = sevOf(id), hit = q && (id.includes(q) || textOf(n).toLowerCase().includes(q) || (n.choices || []).some(c => (c.text || '').toLowerCase().includes(q)));
      const box = sv('g', { transform: `translate(${p.x},${p.y})`, 'data-node': id, style: 'cursor:move' });
      box.append(sv('rect', { width: NW, height: NH, rx: 5, fill: id === at ? '#2f4a3a' : visited.has(id) ? '#1f3326' : '#1b2632',
        stroke: id === sel ? '#fff389' : s === 'error' ? '#ff6b6b' : s === 'warning' ? '#ffd77a' : hit ? '#ff9ad5' : '#33414f', 'stroke-width': id === sel || hit ? 2.5 : 1.2 }));
      box.append(sv('text', { x: 6, y: 14, 'font-size': 11, fill: '#8be2da', 'font-weight': 600 }, `${id} · ${n.speaker || '?'}${n.expression ? ' (' + n.expression + ')' : ''}`));
      const t = textOf(n); box.append(sv('text', { x: 6, y: 30, 'font-size': 10, fill: '#dae5ef' }, t.slice(0, 36)));
      if (t.length > 36) box.append(sv('text', { x: 6, y: 43, 'font-size': 10, fill: '#dae5ef' }, t.slice(36, 72) + (t.length > 72 ? '…' : '')));
      const marks = [(n.effects || []).length ? `⚙${n.effects.length}` : '', (n.choices || []).length ? `☰${n.choices.length}` : '', (n.effects || []).some(e => e.cinematic) ? '🎬' : '', (n.effects || []).some(e => e.event) ? '⚡' : ''].filter(Boolean).join(' ');
      box.append(sv('text', { x: 6, y: 58, 'font-size': 10, fill: '#a6b6c7' }, marks));
      box.append(sv('circle', { cx: NW, cy: NH / 2, r: 6, fill: '#8be2da', 'data-port': id, style: 'cursor:crosshair' }));
      g.append(box);
    }
    if (drag && drag.kind === 'wire') g.append(sv('line', { x1: drag.x0, y1: drag.y0, x2: drag.x1, y2: drag.y1, stroke: '#fff389', 'stroke-dasharray': '4 3' }));
    const defs = sv('defs'); const m = sv('marker', { id: 'arr', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto' }); m.append(sv('path', { d: 'M0,0 L10,5 L0,10 z', fill: '#7f93a8' })); defs.append(m);
    el.svg.replaceChildren(defs, g);
  }
  const world = e => { const r = el.svg.getBoundingClientRect(); return { x: (e.clientX - r.left - view.x) / view.z, y: (e.clientY - r.top - view.y) / view.z }; };
  function pointer(svg) {
    svg.addEventListener('pointerdown', e => {
      const port = e.target.getAttribute && e.target.getAttribute('data-port');
      const nodeEl = e.target.closest && e.target.closest('[data-node]');
      const w = world(e);
      if (port) { const p = layoutOf(port); drag = { kind: 'wire', from: port, x0: p.x + NW, y0: p.y + NH / 2, x1: w.x, y1: w.y, choice: e.shiftKey }; }
      else if (nodeEl) { const id = nodeEl.getAttribute('data-node'); sel = id; const p = layoutOf(id); drag = { kind: 'node', id, dx: w.x - p.x, dy: w.y - p.y, moved: false, before: JSON.stringify(cur.doc) }; inspect(); }
      else drag = { kind: 'pan', sx: e.clientX - view.x, sy: e.clientY - view.y };
      svg.setPointerCapture(e.pointerId); draw();
    });
    svg.addEventListener('pointermove', e => {
      if (!drag) return; const w = world(e);
      if (drag.kind === 'pan') { view.x = e.clientX - drag.sx; view.y = e.clientY - drag.sy; }
      else if (drag.kind === 'node') { (cur.doc._layout = cur.doc._layout || {})[drag.id] = { x: Math.round(w.x - drag.dx), y: Math.round(w.y - drag.dy) }; drag.moved = true; }
      else if (drag.kind === 'wire') { drag.x1 = w.x; drag.y1 = w.y; }
      draw();
    });
    svg.addEventListener('pointerup', e => {
      const d = drag; drag = null; if (!d) return;
      if (d.kind === 'node' && d.moved) { past.push(d.before); future = []; el.dirty.textContent = dirty() ? '● unsaved' : ''; note('moved ' + d.id); }
      if (d.kind === 'wire') { const t = document.elementFromPoint(e.clientX, e.clientY); const nodeEl = t && t.closest && t.closest('[data-node]'); if (nodeEl) W.connect(d.from, nodeEl.getAttribute('data-node'), d.choice ? 'choice' : null); }
      draw();
    });
    svg.addEventListener('wheel', e => { e.preventDefault(); const f = e.deltaY < 0 ? 1.1 : 1 / 1.1; const r = svg.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
      view.x = mx - (mx - view.x) * f; view.y = my - (my - view.y) * f; view.z *= f; draw(); }, { passive: false });
  }

  // ---------------------------------------------------------------- inspector
  const json = v => JSON.stringify(v);
  const parse = (s, dflt) => { s = (s || '').trim(); if (!s) return dflt; return JSON.parse(s); };
  function inspect() {
    if (!el.insp) return;
    if (!cur || !sel || !nodes()[sel]) { el.insp.replaceChildren($('div', { className: 'hint', textContent: cur ? 'Select a node (click), drag a node to move it, drag from its port (●) to another node to connect (Shift = as a choice).' : 'Open a dialogue.' })); return; }
    const n = nodes()[sel], id = sel;
    const spk = $('select'); opt(spk, [...new Set(['narrator', ...Object.keys(cur.doc.speakers || {}), n.speaker])].map(s => [s, s]), n.speaker);
    spk.onchange = () => W.setField(id, x => { x.speaker = spk.value; }, 'speaker');
    const ch = (cur.doc.speakers[n.speaker] || {}).character || n.speaker, exprs = (meta.portraits || {})[ch] || [];
    const expr = $('select'); opt(expr, [['', '(no expression)'], ...exprs.map(e => [e, e])], n.expression || ''); expr.onchange = () => W.setField(id, x => { if (expr.value) x.expression = expr.value; else delete x.expression; }, 'expression');
    const lines = $('textarea', { rows: 4, style: 'width:100%;font:12px monospace', value: (n.lines || []).map(l => typeof l === 'string' ? l : `@${l.speaker}${l.expression ? ' (' + l.expression + ')' : ''}: ${l.text}`).join('\n') });
    lines.onchange = () => W.setField(id, x => { x.lines = lines.value.split('\n').filter(s => s.trim()).map(s => { const m = s.match(/^@([a-z0-9_]+)(?: \(([a-z0-9_]+)\))?:\s?(.*)$/); return m ? { speaker: m[1], text: m[3], ...(m[2] ? { expression: m[2] } : {}) } : s; }); }, 'lines');
    const effects = $('textarea', { rows: 2, style: 'width:100%;font:12px monospace', value: n.effects ? json(n.effects) : '', placeholder: '[{"set_flag":"…"}]' });
    effects.onchange = () => { try { const v = parse(effects.value, null); W.setField(id, x => { if (v && v.length) x.effects = v; else delete x.effects; }, 'effects'); } catch (e) { note('effects JSON: ' + e.message); } };
    const targets = [['@end', '@end'], ...Object.keys(nodes()).map(k => [k, k])];
    const next = $('select'); opt(next, [['', '(choices)'], ...targets], n.next || ''); next.onchange = () => W.setField(id, x => { if (next.value) { x.next = next.value; } else delete x.next; }, 'next');
    const rows = (n.choices || []).map((c, i) => {
      const t = $('input', { value: c.text || '', style: 'width:100%' }); t.onchange = () => W.setField(id, x => { x.choices[i].text = t.value; }, 'choice text');
      const to = $('select'); opt(to, targets, c.next); to.onchange = () => W.setField(id, x => { x.choices[i].next = to.value; }, 'choice target');
      const cnd = $('input', { value: c.if ? json(c.if) : '', placeholder: 'if {"flag":"…"}', style: 'width:100%;font:11px monospace' });
      cnd.onchange = () => { try { const v = parse(cnd.value, null); W.setField(id, x => { if (v) x.choices[i].if = v; else delete x.choices[i].if; }, 'choice condition'); } catch (e) { note('condition JSON: ' + e.message); } };
      const eff = $('input', { value: c.effects ? json(c.effects) : '', placeholder: 'effects [{…}]', style: 'width:100%;font:11px monospace' });
      eff.onchange = () => { try { const v = parse(eff.value, null); W.setField(id, x => { if (v && v.length) x.choices[i].effects = v; else delete x.choices[i].effects; }, 'choice effects'); } catch (e) { note('effects JSON: ' + e.message); } };
      return $('div', { className: 'detail' }, $('div', { className: 'row' }, $('b', { textContent: '#' + (i + 1) }), to,
        btn('↑', () => W.setField(id, x => { if (i) [x.choices[i - 1], x.choices[i]] = [x.choices[i], x.choices[i - 1]]; }, 'reorder')),
        btn('✕', () => W.setField(id, x => { x.choices.splice(i, 1); if (!x.choices.length) { delete x.choices; x.next = x.next || '@end'; } }, 'removed choice'))), t, cnd, eff);
    });
    const name = $('input', { value: id, style: 'width:140px' }); name.onchange = () => W.renameNode(id, name.value);
    const refs = (n.effects || []).filter(e => e.cinematic || e.event || e.start_dialogue).map(e => {
      const [k, v] = Object.entries(e)[0], target = typeof v === 'object' ? v.id : v;
      return btn(`${k}: ${target} ↗`, () => openRef(k, target), 'open in its editor');
    });
    el.insp.replaceChildren(
      $('div', { className: 'row' }, $('span', { className: 'hint', textContent: 'node' }), name, btn('Duplicate', () => W.duplicateNode(id)), btn('Delete', () => W.deleteNode(id)),
        btn('+ next', () => W.addNode(id)), btn('+ choice', () => W.addNode(id, 'choice'))),
      $('div', { className: 'row' }, $('span', { className: 'hint', textContent: 'speaker' }), spk, $('span', { className: 'hint', textContent: 'expression' }), expr),
      $('label', { className: 'hint', textContent: 'lines (one per row; “@speaker (expression): text” for another speaker; narrator *stage directions*)' }), lines,
      $('label', { className: 'hint', textContent: 'node effects (JSON list; any effect key)' }), effects,
      $('div', { className: 'row' }, $('span', { className: 'hint', textContent: 'next' }), next, btn('+ choice row', () => W.setField(id, x => { delete x.next; (x.choices = x.choices || []).push({ text: 'TODO choice', next: '@end' }); }, 'added choice'))),
      ...rows, refs.length ? $('div', { className: 'row' }, ...refs) : null);
  }
  function openRef(kind, target) {
    if (kind === 'start_dialogue') return open(target);
    if (kind === 'cinematic' && S.cinematics) { document.querySelector('#tabs button[data-tab=cinematics]').click(); return S.cinematics.open(target); }
    if (kind === 'event') note('events are edited as JSON in content/levels/<level>/events/ (Director tab lists their findings)');
  }
  function entryPanel() {
    if (!el.entry || !cur) return;
    const rows = (cur.doc.entry || []).map((e, i) => {
      const to = $('select'); opt(to, Object.keys(nodes()).map(k => [k, k]), e.node); to.onchange = () => W.setEntry(cur.doc.entry.map((x, j) => j === i ? { ...x, node: to.value } : x));
      const c = $('input', { value: e.if ? json(e.if) : '', placeholder: 'unconditional', style: 'flex:1;font:11px monospace' });
      c.onchange = () => { try { const v = parse(c.value, null); W.setEntry(cur.doc.entry.map((x, j) => { if (j !== i) return x; const y = { ...x }; if (v) y.if = v; else delete y.if; return y; })); } catch (err) { note('condition JSON: ' + err.message); } };
      return $('div', { className: 'row' }, $('b', { textContent: i + 1 }), to, c, btn('↑', () => { if (!i) return; const L = copy(cur.doc.entry); [L[i - 1], L[i]] = [L[i], L[i - 1]]; W.setEntry(L); }), btn('✕', () => W.setEntry(cur.doc.entry.filter((_, j) => j !== i))));
    });
    el.entry.replaceChildren($('div', { className: 'hint', textContent: 'Entry rules: first match wins (conditional entry points).' }), ...rows,
      btn('+ entry rule', () => W.setEntry([...(cur.doc.entry || []), { node: Object.keys(nodes())[0] }])));
  }
  function findings() {
    if (!el.find || !cur) return;
    const F = (cur.findings || []).filter(f => f.severity !== 'info');
    el.find.replaceChildren(...(F.length ? F.map(f => { const d = $('div', { className: f.severity, textContent: `${f.severity} [${f.code}] ${f.where.replace(/^.*?: /, '')}: ${f.msg}`, style: 'cursor:pointer' });
      d.onclick = () => { const m = f.where.match(/node (\w+)/); if (m) { sel = m[1]; inspect(); draw(); } }; return d; }) : [$('div', { className: 'hint', textContent: 'No errors or warnings.' })]));
  }

  // ---------------------------------------------------------------- preview (engine runtime, sandboxed state)
  function stateConfig() {
    const list = s => (s || '').split(/[,\s]+/).map(x => x.trim()).filter(Boolean);
    const cfg = { hero: el.pHero.value || undefined, party: list(el.pParty.value), flags: list(el.pFlags.value), inventory: list(el.pInv.value) };
    if (el.pMarks.value !== '') cfg.marks = +el.pMarks.value;
    if (el.pSanity.value !== '' && cfg.hero) cfg.sanity = { [cfg.hero]: +el.pSanity.value };
    try { const q = parse(el.pQuests.value, null); if (q) cfg.quests = q; } catch (e) { note('quests JSON: ' + e.message); }
    try { const a = parse(el.pAbil.value, null); if (a) cfg.abilities = a; } catch (e) { note('abilities JSON: ' + e.message); }
    if (!cfg.party.length) delete cfg.party;
    return cfg;
  }
  const waitFor = async (pred, max = 15000) => { const t0 = Date.now(); while (!pred() && Date.now() - t0 < max) await new Promise(r => setTimeout(r, 50)); return pred(); };
  async function stage() {
    // preview in the dialogue's own level, in the room of the NPC that uses it (else the current room)
    const want = cur.level_path;
    if (want && S.path !== want) { const L = document.getElementById('level'); L.value = want; L.onchange(); await waitFor(() => S.path === want && S.doc); }
    await waitFor(() => { try { return S.bridge() && S.bridge().source; } catch (e) { return false; } });
    const use = (cur.uses || []).find(u => u.level === cur.level && S.doc.rooms.some(r => r.id === u.room));
    if (use && S.currentRoom() && S.currentRoom().id !== use.room) S.switchRoom(use.room);
  }
  W.preview = async cfg => {
    if (!cur) return null; await stage();
    pstate = S.bridge().dlgStart(copy(cur.doc), cfg || stateConfig()); renderPreview(); draw(); return pstate;
  };
  W.advance = () => { pstate = S.bridge().dlgAdvance(); renderPreview(); draw(); return pstate; };
  W.choose = i => { pstate = S.bridge().dlgChoose(i); renderPreview(); draw(); return pstate; };
  W.stopPreview = async () => { try { S.bridge().dlgStop(); } catch (e) { /* preview reloaded */ } pstate = null; renderPreview(); draw(); return { running: false }; };
  const why = (x, depth = 0) => [$('div', { style: `margin-left:${depth * 12}px;color:${x.ok ? '#8cff9e' : '#ff9b9b'}`, textContent: `${x.ok ? '✓' : '✗'} ${x.why}` }), ...(x.children || []).flatMap(c => why(c, depth + 1))];
  function renderPreview() {
    if (!el.prev) return;
    if (!pstate) { el.prev.replaceChildren($('div', { className: 'hint', textContent: 'Not running. The preview uses the engine runtime on a throw-away copy of the state; nothing is saved.' })); return; }
    const P = pstate, out = [];
    if (P.note) out.push($('div', { className: 'warn', textContent: P.note }));
    out.push($('details', { open: !P.line }, $('summary', { textContent: 'Entry rules (why this branch)' }), ...(P.entry || []).map(e => $('div', { className: 'detail' },
      $('b', { textContent: `${e.chosen ? '▶ ' : ''}entry ${e.i + 1} → ${e.node}` }), ...why(e.explain)))));
    if (P.line) {
      out.push($('div', { className: 'detail' }, $('div', { className: 'hint', textContent: `node ${P.line.node}${P.line.portrait ? ' · portrait ' + P.line.portrait + (P.line.expr ? ' (' + P.line.expr + ')' : '') : ''}` }),
        $('div', { textContent: `${P.line.who ? P.line.who + ': ' : ''}${P.line.s}` })));
      if (P.choices) out.push(...P.choices.map(c => $('div', { className: 'detail' },
        c.shown ? btn(`▶ ${c.text}`, () => W.choose(c.pick)) : $('div', { style: 'opacity:.6', textContent: `hidden: ${c.text}` }), $('span', { className: 'hint', textContent: ` → ${c.next}` }), ...why(c.explain))));
      else out.push(btn('Continue ▸', W.advance));
    } else out.push($('div', { className: 'hint', textContent: 'conversation closed' }));
    out.push($('div', { className: 'hint', textContent: `path: ${(P.visited || []).join(' → ')}` }));
    out.push($('div', { className: 'diff', textContent: [`hero ${P.hero} · party ${(P.party || []).join(', ')} · marks ${P.marks}`, `inventory: ${(P.inventory || []).join(', ') || '(empty)'}`,
      `flags set here: ${(P.flags.set || []).join(', ') || '—'}`, `flags cleared here: ${(P.flags.cleared || []).join(', ') || '—'}`,
      `applied to the preview copy: ${(P.applied || []).map(json).join(' ') || '—'}`, `would run (not run in preview): ${(P.suppressed || []).map(json).join(' ') || '—'}`].join('\n') }));
    el.prev.replaceChildren(...out);
  }

  // ---------------------------------------------------------------- flag index panel (tools/flagindex.py)
  async function flagSearch() {
    const r = await S.api('/api/flags/search?q=' + encodeURIComponent(el.flagQ.value));
    el.flagOut.replaceChildren(...r.flags.slice(0, 80).map(f => { const d = $('div', { style: 'cursor:pointer', textContent: `${f.id}${f.declared ? '' : ' (undeclared)'} · ${f.refs} refs` }); d.onclick = () => flagShow(f.id); return d; }));
  }
  async function flagShow(id) {
    const f = await S.api('/api/flags/show?id=' + encodeURIComponent(id));
    const rows = [['declared', f.declared ? (f.declaration.meaning || 'yes') : 'NO'], ['group', f.group || '—'], ['set by', f.set_by.join(', ') || '—'], ['cleared by', f.cleared_by.join(', ') || '—'],
      ['checked by', f.checked_by.join(', ') || '—'], ['event triggers', f.listened_by.join(', ') || '—'], ['engine code', f.engine.join(' ') || '—'],
      ...Object.entries(f.dependencies).map(([k, v]) => [k + ' deps', v.join(', ')]), ['levels', f.levels.join(', ') || '—']];
    const newId = $('input', { placeholder: 'new id', style: 'width:160px' });
    el.flagOut.replaceChildren($('h4', { textContent: id }), $('table', { className: 'detail' }, ...rows.map(([a, b]) => $('tr', {}, $('td', { textContent: a }), $('td', { textContent: b })))),
      $('div', { className: 'row' }, newId, btn('Preview rename', () => W.renameFlag(id, newId.value, false)), btn('Apply rename', () => W.renameFlag(id, newId.value, true))), el.flagPlan);
  }
  W.renameFlag = async (old, nw, apply) => {
    try {
      const r = await S.post('/api/flags/rename', { old, new: nw, apply, revisions: apply && W._plan && W._plan.old === old ? Object.fromEntries(W._plan.files.map(f => [f.file, f.revision])) : undefined });
      W._plan = r; el.flagPlan.textContent = (r.applied ? 'APPLIED\n' : 'PREVIEW (nothing written)\n') + r.files.map(f => `${f.file}\n   ${f.occurrences.join('\n   ')}`).join('\n') + (r.blockers.length ? '\nBLOCKED:\n ' + r.blockers.join('\n ') : '');
      if (r.applied && cur) await open(cur.id); return r;
    } catch (e) { el.flagPlan.textContent = e.message; return { error: e.message }; }
  };

  // ---------------------------------------------------------------- mount
  // structured patch import (shadows2d.narrative_patch/1, tools/narrative_context.py): revision-checked against the file,
  // validated, previewed (changed paths + findings), applied as ONE undoable edit; Save writes it.
  W.importPatch = async (patch, apply) => {
    try {
      const r = await S.post('/api/narrative/patch', { patch, current: cur.doc });
      if (el.patchOut) el.patchOut.textContent = `${r.ok ? 'valid' : 'NOT valid'} · changes: ${r.changed.join(', ') || 'none'}\n` + r.findings.filter(f => f.severity !== 'info').map(f => `${f.severity} [${f.code}] ${f.msg}`).join('\n');
      if (apply && r.ok) edit(() => { cur.doc = r.document; }, 'applied patch', false);
      return r;
    } catch (e) { if (el.patchOut) el.patchOut.textContent = e.message; return { error: e.message }; }
  };
  S.register({ id: 'dialogue', title: 'Dialogue', async mount(panel) {
    el.panel = panel;
    el.pick = $('select'); el.pick.onchange = () => el.pick.value && open(el.pick.value);
    el.levelFilter = $('select'); el.levelFilter.onchange = listPicker;
    el.search = $('input', { type: 'search', placeholder: 'filter dialogues' }); el.search.oninput = listPicker;
    el.tpl = $('select'); el.newLevel = $('select'); el.newSpeaker = $('input', { placeholder: 'speaker id', style: 'width:100px' });
    el.info = $('div', { className: 'hint', style: 'text-transform:none;overflow-wrap:anywhere' }); el.status = $('div', { className: 'hint' }); el.dirty = $('span', { className: 'hint' });
    el.svg = document.createElementNS(NS, 'svg'); el.svg.setAttribute('style', 'width:100%;height:360px;background:#0d1219;border:1px solid #33414f;border-radius:4px;touch-action:none'); pointer(el.svg);
    el.insp = $('div'); el.entry = $('div'); el.find = $('div', { className: 'issues' });
    el.text = $('textarea', { rows: 16, spellcheck: false, style: 'width:100%;font:12px monospace' });
    el.nodeQ = $('input', { type: 'search', placeholder: 'highlight nodes (text, id)…' }); el.nodeQ.oninput = () => { filter = el.nodeQ.value; draw(); };
    el.globalQ = $('input', { type: 'search', placeholder: 'search all dialogues…' }); el.globalOut = $('div', { className: 'issues' });
    el.globalQ.onchange = async () => { const r = await S.api('/api/dlg/find?q=' + encodeURIComponent(el.globalQ.value)); el.globalOut.replaceChildren(...r.hits.slice(0, 60).map(h => { const d = $('div', { style: 'cursor:pointer', textContent: `${h.dialogue}:${h.node || ''} [${h.kind}] ${h.text.slice(0, 60)}` }); d.onclick = async () => { await open(h.dialogue); sel = h.node; inspect(); draw(); }; return d; })); };
    el.pHero = $('input', { placeholder: 'hero (evan)', style: 'width:90px' }); el.pParty = $('input', { placeholder: 'party ids', style: 'width:120px' });
    el.pFlags = $('input', { placeholder: 'flags set (comma separated)', style: 'width:100%' }); el.pFlags.setAttribute('list', 'dlgFlagList'); el.pInv = $('input', { placeholder: 'inventory item ids', style: 'width:100%' });
    el.pMarks = $('input', { type: 'number', placeholder: 'marks', style: 'width:80px' }); el.pSanity = $('input', { type: 'number', placeholder: 'Sanity', style: 'width:80px' });
    el.pQuests = $('input', { placeholder: 'quest states {"quest_id":"active"}', style: 'width:100%;font:11px monospace' }); el.pAbil = $('input', { placeholder: 'abilities {"evan":["…"]}', style: 'width:100%;font:11px monospace' });
    el.prev = $('div');
    el.flagQ = $('input', { type: 'search', placeholder: 'search flags…' }); el.flagQ.onchange = flagSearch; el.flagOut = $('div', { className: 'issues', style: 'max-height:340px' }); el.flagPlan = $('pre', { className: 'diff' });
    const wide = $('input', { type: 'checkbox' }); wide.onchange = () => { document.body.classList.toggle('wide-aside', wide.checked); setTimeout(() => { fit(); }, 50); };
    panel.append(
      $('h3', { textContent: 'Dialogue editor' }),
      $('p', { className: 'hint', textContent: 'Graph and text editing of the existing dialogue format. Validation and the text form come from tools/dialoguefx.py; the preview runs the engine\'s own dialogue runtime on a throw-away copy of the state.' }),
      $('div', { className: 'row' }, el.levelFilter, el.search), $('div', { className: 'row' }, el.pick, btn('↻', () => cur && open(cur.id), 'Reload from disk')),
      $('details', {}, $('summary', { textContent: 'New from template' }), $('div', { className: 'row' }, el.newLevel, el.tpl, el.newSpeaker, btn('Create…', W.newDialogue))),
      el.info,
      $('div', { className: 'row' }, btn('↶', W.undo, 'Undo (Ctrl+Z)'), btn('↷', W.redo, 'Redo'), btn('+ Node', () => W.addNode(sel)), btn('Auto layout', W.autoLayout), btn('Fit', fit), $('label', {}, wide, ' wide panel'), el.nodeQ),
      el.svg,
      $('details', { open: true }, $('summary', { textContent: 'Node' }), el.insp),
      $('details', {}, $('summary', { textContent: 'Entry rules' }), el.entry),
      $('details', { open: true }, $('summary', { textContent: 'Validation' }), el.find),
      $('div', { className: 'row' }, btn('Validate', () => validate()), btn('Save', W.save), el.dirty),
      $('details', {}, $('summary', { textContent: 'Text mode (long conversations)' }),
        $('div', { className: 'hint', style: 'text-transform:none', textContent: '== node == speaker · speaker: line · @other {"expression":"x"}: line · > choice -> node [if flag:x] · ! set_flag:x · -> next · @entry -> node [if …]' }),
        el.text, $('div', { className: 'row' }, btn('Apply text', W.applyText), btn('Reset from graph', () => validate()))),
      $('details', { open: true }, $('summary', { textContent: 'Preview (engine runtime)' }),
        $('div', { className: 'row' }, el.pHero, el.pParty, el.pMarks, el.pSanity), el.pFlags, el.pInv, el.pQuests, el.pAbil,
        $('div', { className: 'row' }, btn('▶ Preview', () => W.preview()), btn('■ Stop', W.stopPreview)), el.prev),
      $('details', {}, $('summary', { textContent: 'Search all dialogues' }), el.globalQ, el.globalOut),
      $('details', {}, $('summary', { textContent: 'Flags and references' }), el.flagQ, el.flagOut),
      $('details', {}, $('summary', { textContent: 'Import patch (from ChatGPT)' }), (el.patchIn = $('textarea', { rows: 4, style: 'width:100%;font:11px monospace', placeholder: 'shadows2d.narrative_patch/1' })),
        $('div', { className: 'row' }, btn('Preview', () => { try { W.importPatch(JSON.parse(el.patchIn.value), false); } catch (e) { el.patchOut.textContent = 'JSON: ' + e.message; } }),
          btn('Apply (undoable)', () => { try { W.importPatch(JSON.parse(el.patchIn.value), true); } catch (e) { el.patchOut.textContent = 'JSON: ' + e.message; } }),
          btn('Export AI context', async () => { const p = await S.post('/api/narrative/context', { kind: 'dialogue', id: cur.id }); S.download(new Blob([JSON.stringify(p, null, 1)], { type: 'application/json' }), `${cur.id}__context.json`); })),
        (el.patchOut = $('pre', { className: 'diff' }))),
      el.status, $('datalist', { id: 'dlgFlagList' }));
    try { await refreshList(); } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Dialogue data failed: ' + e.message })); return; }
    panel.querySelector('#dlgFlagList').replaceChildren(...meta.flags.map(f => $('option', { value: f })));
    renderPreview(); inspect();
    window.addEventListener('keydown', e => {
      if (!el.panel.classList.contains('on') || !cur || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) return;
      const m = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
      if (m && k === 'z') { e.preventDefault(); e.stopImmediatePropagation(); e.shiftKey ? W.redo() : W.undo(); }
      else if (m && k === 'y') { e.preventDefault(); e.stopImmediatePropagation(); W.redo(); }
      else if (m && k === 's') { e.preventDefault(); e.stopImmediatePropagation(); W.save(); }
      else if (m && k === 'd' && sel) { e.preventDefault(); e.stopImmediatePropagation(); W.duplicateNode(sel); }
      else if ((k === 'delete' || k === 'backspace') && sel) { e.preventDefault(); e.stopImmediatePropagation(); W.deleteNode(sel); }
    }, true);
    S.on('tab', id => { if (id !== 'dialogue' && pstate) W.stopPreview(); });
    W.ready = true;
  } });
  Object.assign(W, { open, validate, refreshList, select: id => { sel = id; inspect(); draw(); }, dirty, flagShow, flagSearch });
  Object.defineProperties(W, { cur: { get: () => cur }, preview_state: { get: () => pstate }, sel: { get: () => sel } });
  S.dialogue = W;
})();
