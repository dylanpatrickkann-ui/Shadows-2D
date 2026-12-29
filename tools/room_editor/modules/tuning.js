'use strict';
// Tuning (Shadows 2D Studio; tools/tuning.py): the numbers behind a fight, for enemies, their AI modules, statuses, factions and encounter
// systems. Only existing values change, never the structure. An enemy also lists what it inherits from its modules: changing such a value
// writes an override into that enemy's own file. Every save is validated (tools/validate.py) and undone when it is refused.
(() => {
  const S = window.Studio;
  const W = {};   // test hook: window.Studio.tuning
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  const btn = (t, fn, title) => { const b = $('button', { textContent: t, title: title || t }); b.onclick = fn; return b; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const json = JSON.stringify, key = r => r.path.join('.');
  let lib = null, cur = null, edits = new Map(), el = {};

  const here = () => { const r = S.doc && S.currentRoom(); return new Set(((r && r.encounters) || []).flatMap(e => (e.waves || []).flatMap(w => (w.spawns || []).map(s => s.enemy_type)))); };
  function fillFiles() {
    const g = el.group.value, near = g === 'room' ? new Set([S.doc && S.doc.id]) : here(), L = lib.files.filter(f => f.group === g).sort((a, b) => near.has(b.name) - near.has(a.name));
    opt(el.file, L.map(f => [f.ref, f.name + (g === 'enemy' && near.has(f.name) ? ' · in this room' : '') + (g === 'room' && S.doc && S.doc.id === f.name ? ' · open' : '') + (f.used_by && f.used_by.length ? ` · ${f.used_by.length} enemies` : '')]));
    el.file.hidden = L.length < 2;
  }
  W.open = async ref => {
    if (edits.size && !confirm('Discard unsaved tuning changes?')) return false;
    cur = await S.api('/api/tuning/show?ref=' + encodeURIComponent(ref)); edits = new Map();
    el.group.value = ref.split('/')[0]; fillFiles(); el.file.value = ref; draw(); return cur;
  };
  W.set = (path, value) => { const k = Array.isArray(path) ? path.join('.') : path, r = cur.rows.find(q => key(q) === k); if (!r) throw Error('no value ' + k);
    if (json(value) === json(r.value)) edits.delete(k); else edits.set(k, { path: r.path, value }); draw(); };
  W.save = async () => {
    if (!edits.size) return cur; el.save.disabled = true; el.msg.className = 'hint'; el.msg.textContent = 'Checking all content…';
    try { cur = await S.post('/api/tuning/save', { ref: cur.ref, revision: cur.revision, changes: [...edits.values()] }); edits = new Map(); draw();
      el.msg.textContent = 'Saved.' + (cur.overrides ? ` ${cur.overrides} value(s) now belong to this enemy alone.` : '') + (S.doc && cur.ref === 'room/' + S.doc.id ? ' This level is open here: press “Reload disk” before editing it further.' : '');
      if (S.doc) S.post('/api/godot', { level: S.doc.id, room: S.currentRoom().id, only_if_open: true }).catch(() => {});   // an open game window follows
      return cur;
    } catch (e) { el.msg.className = 'error'; el.msg.textContent = e.message; return { error: e.message }; } finally { el.save.disabled = !edits.size; }
  };
  W.revert = () => { edits = new Map(); draw(); };

  function cell(r) {
    const k = key(r), v = edits.has(k) ? edits.get(k).value : r.value, on = f => e => { const n = f(e.target); if (n === undefined) { e.target.style.outline = '1px solid #d0603c'; return; } W.set(k, n); };
    if (r.kind === 'switch') { const c = $('input', { type: 'checkbox', checked: v }); c.onchange = on(t => t.checked); return c; }
    if (r.kind === 'relation' || r.kind === 'faction') { const s = $('select'); opt(s, [...(v ? [] : [['', '(none: neutral)']]), ...(r.kind === 'faction' ? lib.factions : lib.relations).map(x => [x, x])], v || ''); s.onchange = on(t => t.value || undefined); return s; }
    const i = $('input', { value: r.kind === 'numbers' ? v.join(' – ') : v, style: 'width:100px;text-align:right' });
    i.onchange = on(t => { const n = t.value.split(/[^0-9.eE+-]+/).filter(Boolean).map(Number); return n.length && n.every(Number.isFinite) && n.length === (r.kind === 'numbers' ? r.value.length : 1) ? (r.kind === 'numbers' ? n : n[0]) : undefined; });
    return i;
  }
  function draw() {
    if (!cur) return;
    const q = el.find.value.trim().toLowerCase(), rows = cur.rows.filter(r => !q || (key(r) + ' ' + (r.label || '') + ' ' + (r.from || '')).toLowerCase().includes(q));
    el.head.replaceChildren($('b', { textContent: cur.name || cur.ref }), $('div', { className: 'hint', style: 'text-transform:none', textContent: [cur.summary, cur.path, cur.draft ? 'draft numbers' : ''].filter(Boolean).join(' · ') }),
      ...(cur.uses || []).length ? [$('div', { className: 'row' }, $('span', { className: 'hint', textContent: 'built from' }), ...cur.uses.map(m => btn(m, () => W.open('ai/' + m), 'Open this AI module: a change there reaches every enemy that uses it')))] : [],
      ...(cur.used_by || []).length ? [$('div', { className: 'warn', style: 'text-transform:none', textContent: `Shared: a change here reaches ${cur.used_by.length} enemies (${cur.used_by.slice(0, 12).join(', ')}${cur.used_by.length > 12 ? '…' : ''}).` })] : []);
    el.rows.replaceChildren(...rows.map(r => $('div', { className: 'row', style: 'justify-content:space-between;' + (edits.has(key(r)) ? 'background:rgba(208,112,60,.18)' : '') },
      $('span', { className: 'hint', style: 'text-transform:none;word-break:break-all', textContent: r.label || key(r).replace(/^(ai|statuses|relations)\./, ''), title: r.from ? `Inherited from ${r.from}. Changing it here overrides it for this enemy only.` : '' }, ...(r.from ? [$('i', { textContent: '  ← ' + r.from })] : [])),
      $('span', {}, ...(edits.has(key(r)) ? [$('small', { className: 'hint', textContent: 'was ' + json(r.value) + ' ' })] : []), cell(r)))));
    el.save.disabled = !edits.size; el.save.textContent = edits.size ? `Save ${edits.size} change(s)` : 'Save'; el.revert.disabled = !edits.size; el.msg.textContent = '';
  }

  S.register({ id: 'tuning', title: 'Tuning', async mount(panel) {
    el = { group: $('select'), file: $('select'), find: $('input', { placeholder: 'filter: hp, cooldown, speed…' }), head: $('div'), rows: $('div'), msg: $('div', { className: 'hint' }), save: btn('Save', W.save), revert: btn('Revert', W.revert) };
    el.group.onchange = () => { fillFiles(); W.open(el.file.value); }; el.file.onchange = () => W.open(el.file.value); el.find.oninput = draw;
    panel.append($('h3', { textContent: 'Tuning' }), $('p', { className: 'hint', style: 'text-transform:none', textContent: 'The numbers both engines read: enemies, AI modules, statuses, faction relations, encounter systems, ally actions, and utilities, and what rooms do (wards, Mist, traps, watchers, drills, readings). Save, then “Play in Godot” shows the change at once.' }),
      $('div', { className: 'row' }, el.group, el.file), $('div', { className: 'row' }, el.find, el.save, el.revert), el.msg, el.head, el.rows);
    try { lib = await S.api('/api/tuning/list'); } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Tuning failed: ' + e.message })); return; }
    opt(el.group, lib.groups.map(g => [g.id, g.title])); fillFiles(); W.ready = true;
    for (const ev of ['level', 'room']) S.on(ev, () => { if (['enemy', 'room'].includes(el.group.value)) { const v = el.file.value; fillFiles(); if (cur) el.file.value = v; } });
    S.on('tab', id => { if (id === 'tuning' && !cur) W.open(el.file.value); });
  } });
  Object.defineProperties(W, { cur: { get: () => cur }, edits: { get: () => edits } });
  S.tuning = W;
})();
