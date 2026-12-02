'use strict';
// Desktop room editor UI. The game itself (bridge.js inside /preview) renders the room and reports hits;
// this file owns the level document, history, inspector and saving. All positions are level JSON units.
const $ = id => document.getElementById(id), copy = x => JSON.parse(JSON.stringify(x));
let doc = null, revision = null, path = null, token = null, saved = '', past = [], future = [], selection = [], drag = null, busy = false;
let lastEdit = null;          // {kind, key, t}: consecutive scale/nudge edits of one object merge into one undo step
let lastClick = null;         // {x, y, i}: Alt+click at the same spot cycles through the objects under the cursor
const LAYERS = [['prop', 'Props'], ['npc', 'NPCs'], ['footprint', 'Footprints'], ['collider', 'Colliders'], ['trigger', 'Triggers'], ['exit', 'Exits'], ['spawn', 'Spawns'], ['light', 'Lights'], ['enemy', 'Enemies'], ['background', 'Backgrounds']];
const bridge = () => $('game').contentWindow.roomEditor;
const currentRoom = () => doc.rooms.find(r => r.id === $('room').value);
const get = (o, p) => p.reduce((v, k) => v == null ? v : v[k], o);
const note = s => { $('status').textContent = s; };
const dirty = () => doc && JSON.stringify(doc) !== saved;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const typeOf = p => !p.length ? 'room' : p[0] === 'props' && p[2] === 'footprint' ? 'footprint' : p[0] === 'lighting' ? 'light' : p[0] === 'encounters' ? 'enemy' : { props: 'prop', npcs: 'npc', spawns: 'spawn', colliders: 'collider', exits: 'exit', triggers: 'trigger', background: 'background' }[p[0]] || p[0];
const r2 = n => Math.round(n * 100) / 100;
async function api(url, options) { const r = await fetch(url, options), d = await r.json(); if (!r.ok) throw Error(d.error); return d; }

// ---------- history: one entry per user action ----------
function snapshot() { return { doc: copy(doc), room: $('room').value, selection: copy(selection) }; }
function commit(before, kind, key) {
  // Push `before` only if the document really changed; merge rapid repeats of the same small edit.
  if (same(before.doc, doc)) return false;
  const now = Date.now();
  if (kind && lastEdit && lastEdit.kind === kind && lastEdit.key === key && now - lastEdit.t < 800) { lastEdit.t = now; return true; }
  past.push(before); if (past.length > 200) past.shift(); future = []; lastEdit = kind ? { kind, key, t: now } : null; return true;
}
function edit(fn, kind) {
  // Run a change against the document, record it for undo, then refresh everything.
  const before = snapshot();
  try { fn(); } catch (e) { doc = before.doc; note(e.message); return false; }
  const changed = commit(before, kind, JSON.stringify(selection));
  render(); options(); return changed;
}
function restore(from, to) {
  if (!from.length) return; to.push(snapshot()); const s = from.pop(); doc = s.doc; lastEdit = null;
  if (!doc.rooms.some(r => r.id === s.room)) s.room = doc.rooms[0].id;
  if ($('room').value !== s.room) { $('room').value = s.room; }
  selection = s.selection; render(); options();
}
function flags() {
  $('dirty').textContent = dirty() ? 'Unsaved changes' : '';
  $('undo').disabled = !past.length; $('redo').disabled = !future.length;
  $('undo').title = `Ctrl+Z (${past.length})`; $('redo').title = `Ctrl+Shift+Z (${future.length})`;
  const t = typeOf(selection), v = selection.length ? get(currentRoom(), selection) : null;
  $('duplicate').disabled = !['prop', 'npc', 'collider', 'trigger', 'exit', 'spawn', 'light', 'enemy'].includes(t);
  $('delete').disabled = !selection.length;
  $('back').disabled = $('forward').disabled = !(t === 'prop' || t === 'npc') || !!(v && v.layer === 'wall');
  $('scaleDown').disabled = $('scaleUp').disabled = !['prop', 'npc'].includes(t);
}
function render() { try { const b = bridge(); b.selected = selection.length ? selection : null; b.load(doc, $('room').value, true); flags(); } catch (e) { note(e.message); } }

// ---------- selection list and inspector ----------
function options() {
  const list = $('objects'); list.replaceChildren();
  const groups = {};
  const add = (label, p, group) => { const o = document.createElement('option'); o.textContent = label; o.value = JSON.stringify(p); (group ? (groups[group] ||= (() => { const g = document.createElement('optgroup'); g.label = group; list.append(g); return g; })()) : list).append(o); };
  add('Room settings', []);
  const names = Object.fromEntries(LAYERS);
  const b = bridge(), keep = b.layers; b.layers = Object.fromEntries(LAYERS.map(([k]) => [k, true]));
  for (const o of b.objects()) add(`${o.label}`, o.path, names[o.type] || o.type);
  b.layers = keep;
  if (selection.length && !get(currentRoom(), selection)) selection = [];
  list.value = JSON.stringify(selection); if (list.selectedIndex < 0) { selection = []; list.value = '[]'; }
  inspect();
}
function field(label, obj, key, step, opts = {}) {
  const l = document.createElement('label'); l.textContent = label; const input = document.createElement('input');
  input.type = 'number'; input.step = step || '1'; input.value = obj[key] ?? opts.dflt ?? ''; if (opts.placeholder) input.placeholder = opts.placeholder;
  input.onchange = () => {
    if (input.value === '' && opts.clearable) { edit(() => { delete obj[key]; }); return; }
    const n = Number(input.value); if (!Number.isFinite(n)) return;
    if (opts.min != null && n < opts.min) { note(`${label} must be at least ${opts.min}.`); input.value = obj[key] ?? ''; return; }
    edit(() => { obj[key] = n; });
  };
  l.append(input); $('quick').append(l);
}
function inspect() {
  const room = currentRoom(), value = get(room, selection) ?? room, t = typeOf(selection);
  $('inspector').value = JSON.stringify(value, null, 2); $('quick').replaceChildren(); $('order').replaceChildren();
  if (t === 'room') { field('Hero scale', value, 'hero_scale', '0.05', { dflt: 1 }); flags(); return; }
  const at = moveTarget(value, true);
  if (at && !(t === 'light' && value.prop)) { field('X', at, 'x'); field('Y (depth)', at, 'y'); }
  if (t === 'light' && value.prop) { field('X offset', value.at, 'x'); field('Height', value.at, 'h'); }
  const rect = rectOf(value, t);
  if (rect) { field('Width', rect.obj, rect.w, '1', { min: 1 }); field(t === 'collider' ? 'Depth' : 'Height', rect.obj, rect.h, '1', { min: 1 }); if (t === 'collider') field('Wall height', value, 'h', '1', { min: 0 }); }
  if (t === 'prop' || t === 'npc') field('Scale', value, 'scale', '0.05', { dflt: 1, min: 0.05 });
  if (t === 'prop' || t === 'npc') field('Draw order offset', value, 'sort_offset', '0.5', { placeholder: '0', clearable: true });
  if (t === 'prop') { field('Depth anchor (moves art)', value, 'depth_offset', '0.5', { placeholder: 'auto', clearable: true }); field('Elevation', value, 'elev', '1', { placeholder: '0', clearable: true }); }
  if (t === 'light') field('Radius', value, 'radius', '1', { min: 1 });
  if (t === 'prop' || t === 'npc') showOrder();
  flags();
}
function showOrder() {
  // The neighbours in the engine's real paint order, so depth edits can be checked at a glance.
  const order = bridge().drawOrder(), i = order.findIndex(o => same(o.path, selection)); if (i < 0) return;
  const box = $('order'), h = document.createElement('div'); h.className = 'order-title'; h.textContent = 'Draw order (back → front)'; box.append(h);
  for (const o of order.slice(Math.max(0, i - 3), i + 4)) {
    const row = document.createElement('button'); row.className = 'order-row' + (same(o.path, selection) ? ' current' : '');
    row.textContent = `${o.type === 'npc' ? '☺' : '▣'} ${o.label}  ·  ${o.key.toFixed(1)}`; row.onclick = () => select(o.path); box.append(row);
  }
}
function select(p) { selection = p || []; $('objects').value = JSON.stringify(selection); bridge().selected = selection.length ? selection : null; inspect(); bridge().overlay(); }
function rectOf(v, t) {
  if (t === 'collider') return { obj: v, w: 'w', h: 'd', at: v };
  if ((t === 'trigger' || t === 'exit') && v.area) return { obj: v.area, w: 'w', h: 'h', at: v.area };
  if (t === 'footprint') return { obj: v, w: 'w', h: 'h', at: v };
  return null;
}
function moveTarget(v, quiet) {
  if (v.on_top) { if (quiet) return null; throw Error('This prop sits on another prop (on_top). Edit its on_top offsets in the inspector.'); }
  const t = typeOf(selection);
  if (t === 'light') return v.prop ? v.at : v.at;
  return v.pos || v.area || (t === 'spawn' || t === 'collider' || t === 'footprint' ? v : null) || (Number.isFinite(v.x) && Number.isFinite(v.y) ? v : null);
}
function shift(v, at, dx, dy) {
  // Move an object; a prop's own footprint travels with it.
  at.x = r2(at.x + dx); if (!(typeOf(selection) === 'light' && v.prop)) at.y = r2(at.y + dy);
  if (v.footprint && at !== v.footprint) { v.footprint.x = r2(v.footprint.x + dx); v.footprint.y = r2(v.footprint.y + dy); }
}

// ---------- loading and room switching ----------
async function load(newPath) {
  if (dirty() && !confirm('Discard unsaved edits? Export first to keep a copy.')) { $('level').value = path; return; }
  try {
    const data = await api('/api/level?path=' + encodeURIComponent(newPath)); path = newPath; doc = data.document; revision = data.revision;
    saved = JSON.stringify(doc); past = []; future = []; selection = []; lastEdit = null;
    $('room').replaceChildren(); for (const r of doc.rooms) { const o = document.createElement('option'); o.value = r.id; o.textContent = r.name || r.id; $('room').append(o); }
    bridge().load(doc, $('room').value); options(); flags(); note('Loaded ' + path + '\nSaving writes this checkout only; nothing is committed.');
  } catch (e) { note(e.message); }
}
$('level').onchange = () => load($('level').value);
$('room').onchange = () => { selection = []; bridge().selected = null; bridge().load(doc, $('room').value); options(); };
$('objects').onchange = () => select(JSON.parse($('objects').value));
$('apply').onclick = () => {
  let v; try { v = JSON.parse($('inspector').value); } catch (e) { note('Inspector: ' + e.message); return; }
  edit(() => {
    const r = currentRoom();
    if (!selection.length) { if (v.id !== r.id) throw Error('Inspector: keep the room id unchanged.'); doc.rooms[doc.rooms.indexOf(r)] = v; }
    else get(r, selection.slice(0, -1))[selection.at(-1)] = v;
  });
};
$('undo').onclick = () => restore(past, future); $('redo').onclick = () => restore(future, past);
$('reload').onclick = () => load(path);

// ---------- saving ----------
$('save').onclick = async () => {
  if (busy || !doc) return; busy = true; $('save').disabled = true;
  try {
    const d = await api('/api/save', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Editor-Token': token }, body: JSON.stringify({ path, revision, document: doc }) });
    revision = d.revision; saved = JSON.stringify(doc); flags();
    note(d.unchanged ? 'Nothing to save: the file on disk already matches (left untouched).' : 'Saved ' + path + '\nContent validation passed. Review git diff before committing.\n' + d.validation);
  } catch (e) { note(e.message); } finally { busy = false; $('save').disabled = false; }
};
$('export').onclick = () => { const url = URL.createObjectURL(new Blob([JSON.stringify(doc, null, 2) + '\n'], { type: 'application/json' })); const a = document.createElement('a'); a.href = url; a.download = path.split('/').at(-1); a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); };

// ---------- view controls ----------
$('guides').onchange = () => { bridge().guides = $('guides').checked; bridge().overlay(); };
for (const [k, label] of LAYERS) {
  const l = document.createElement('label'); const c = document.createElement('input'); c.type = 'checkbox'; c.checked = true; c.dataset.layer = k;
  c.onchange = () => { bridge().layers[k] = c.checked; render(); }; const sw = document.createElement('i'); sw.className = 'swatch'; sw.dataset.layer = k;
  l.append(c, sw, ' ' + label); $('layers').append(l);
}
$('play').onclick = () => {
  const b = bridge(); b.play(!b.playing); $('play').textContent = b.playing ? 'Stop playtest' : 'Playtest';
  for (const el of document.querySelectorAll('aside input,aside textarea,#layers input')) el.disabled = b.playing;
  for (const id of ['save', 'apply', 'objects', 'room', 'level', 'undo', 'redo', 'zoomIn', 'zoomOut', 'add', 'duplicate', 'delete', 'back', 'forward', 'scaleDown', 'scaleUp']) $(id).disabled = b.playing;
  if (!b.playing) flags();
  note(b.playing ? 'Playtest uses a temporary game state. Stop resets it; room edits are kept.' : 'Editing paused game state.');
};
function zoom(d) {
  const r = currentRoom();
  if (!r.camera || typeof r.camera !== 'object') { note('This room uses the legacy camera. Set an explicit camera object in Room settings before using zoom controls.'); return; }
  edit(() => { r.camera.zoom = Math.max(.2, Math.round(((r.camera.zoom || 1) + d) * 10) / 10); }, 'zoom');
}
$('zoomIn').onclick = () => zoom(.1); $('zoomOut').onclick = () => zoom(-.1);

// ---------- scale and depth ----------
function scaleBy(f) {
  const t = typeOf(selection); if (!['prop', 'npc'].includes(t)) return;
  const v = get(currentRoom(), selection);
  edit(() => { v.scale = Math.min(10, Math.max(0.05, Math.round((v.scale ?? 1) * f * 100) / 100)); if (v.scale === 1) delete v.scale; }, 'scale');
}
$('scaleUp').onclick = () => scaleBy(1.05); $('scaleDown').onclick = () => scaleBy(1 / 1.05);
function depth(dir) {
  // Move the selected prop/NPC one step in the engine's paint order. Writes sort_offset, which changes only the
  // order (depth_offset would also move the art).
  const t = typeOf(selection); if (t !== 'prop' && t !== 'npc') return;
  const v = get(currentRoom(), selection), order = bridge().drawOrder(), i = order.findIndex(o => same(o.path, selection));
  if (i < 0) return note('This object is not in the sorted layer (wall props and hidden/conditional objects are skipped).');
  const other = order[i + dir]; if (!other) return note(dir > 0 ? 'Already in front of every prop and NPC here.' : 'Already behind every prop and NPC here.');
  const base = order[i].key - (v.sort_offset || 0), target = other.key + dir * 0.5;
  edit(() => { v.sort_offset = Math.round((target - base) * 10) / 10; if (!v.sort_offset) delete v.sort_offset; });
  note(`${v.id || v.label || v.name}: now ${dir > 0 ? 'in front of' : 'behind'} ${other.label} (sort_offset ${v.sort_offset ?? 0}). The art does not move.`);
}
$('forward').onclick = () => depth(1); $('back').onclick = () => depth(-1);

// ---------- add / duplicate / delete ----------
function uniqueId(base) {
  const used = new Set(), walk = o => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { if (typeof o.id === 'string') used.add(o.id); Object.values(o).forEach(walk); } };
  walk(doc); for (const r of doc.rooms) for (const k of Object.keys(r.spawns || {})) used.add(k);
  const stem = base.replace(/_\d+$/, ''); let n = 2, id = base; while (used.has(id)) id = `${stem}_${n++}`; return id;
}
$('add').onchange = () => {
  const kind = $('add').value; $('add').value = ''; if (!kind) return;
  const r = currentRoom(), c = bridge().viewCenter(), x = Math.round(c.x), y = Math.round(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 20));
  let p = null;
  edit(() => {
    if (kind === 'trigger') { (r.triggers ||= []).push({ id: uniqueId(r.id + '_trigger'), area: { x: x - 30, y: y - 10, w: 60, h: 20 }, once: true, effects: [] }); p = ['triggers', r.triggers.length - 1]; }
    if (kind === 'collider') { (r.colliders ||= []).push({ id: uniqueId(r.id + '_collider'), x: x - 30, y: y - 10, w: 60, d: 20, h: 40 }); p = ['colliders', r.colliders.length - 1]; }
    if (kind === 'spawn') { const id = uniqueId('spawn'); (r.spawns ||= {})[id] = { x, y }; p = ['spawns', id]; }
    if (kind === 'footprint') {
      if (typeOf(selection) !== 'prop') throw Error('Select a prop first, then add its footprint.');
      const v = get(r, selection); if (v.footprint) throw Error('This prop already has a footprint; drag its orange rectangle.'); if (!v.pos) throw Error('This prop has no pos.');
      v.footprint = { x: r2(v.pos.x - 20), y: r2(v.pos.y - 10), w: 40, h: 12 }; p = [...selection, 'footprint'];
    }
  });
  if (p) { select(p); note(`Added ${kind}. ${kind === 'trigger' ? 'Give it effects in the inspector (an empty trigger does nothing).' : ''}`); }
};
$('duplicate').onclick = () => {
  const t = typeOf(selection); if (!selection.length || t === 'room' || t === 'footprint') return;
  const r = currentRoom(), v = get(r, selection); let p;
  edit(() => {
    const c = copy(v), off = 16;
    if (t === 'spawn') { const id = uniqueId(selection[1]); r.spawns[id] = { ...c, x: c.x + off }; p = ['spawns', id]; return; }
    if (typeof c.id === 'string') c.id = uniqueId(c.id + '_2');
    const at = c.pos || c.area || (t === 'collider' ? c : null) || (t === 'light' && !c.prop ? c.at : null);
    if (at) at.x = r2(at.x + off); else if (t === 'light' && c.prop) c.at.x = r2((c.at.x || 0) + off);
    if (c.footprint) c.footprint.x = r2(c.footprint.x + off);
    const list = get(r, selection.slice(0, -1)); list.splice(selection.at(-1) + 1, 0, c); p = [...selection.slice(0, -1), selection.at(-1) + 1];
  });
  if (p) select(p);
};
$('delete').onclick = () => {
  if (!selection.length) return; const r = currentRoom(), v = get(r, selection), t = typeOf(selection);
  const id = t === 'spawn' ? selection[1] : v && v.id;
  if (t === 'spawn' && doc.player?.start_room === r.id && doc.player?.start_spawn === id) return note('That is the level start spawn: change player.start_spawn first.');
  if (id) {
    // Warn when the id is mentioned anywhere else in the level (exits, scripts, encounters, lights...).
    const text = JSON.stringify(doc), uses = text.split(JSON.stringify(id)).length - 2;
    if (uses > 0 && !confirm(`"${id}" is referenced ${uses} other time(s) in this level. Delete anyway? (Save runs the validator.)`)) return;
  }
  edit(() => { if (t === 'spawn') delete r.spawns[selection[1]]; else if (t === 'footprint') delete get(r, selection.slice(0, -1)).footprint; else get(r, selection.slice(0, -1)).splice(selection.at(-1), 1); });
  select([]);
};

// ---------- pointer: select, move, resize ----------
window.addEventListener('message', e => {
  if (e.origin !== location.origin || e.source !== $('game').contentWindow || !e.data.roomEditor || !doc) return;
  const m = e.data;
  if (m.type === 'keyboard') { window.dispatchEvent(new KeyboardEvent('keydown', m)); return; }
  if (m.type === 'wheel') { if (['prop', 'npc'].includes(typeOf(selection))) scaleBy(m.deltaY < 0 ? 1.05 : 1 / 1.05); return; }
  try {
    if (m.type === 'pointerdown') {
      const hits = m.hits || [];
      if (!hits.length) { select([]); return; }
      // Keep grabbing the selected object if it is under the cursor (so things in front don't steal the drag);
      // Alt+click at the same place cycles through everything under the cursor.
      let i = 0;
      const again = lastClick && Math.hypot(lastClick.x - m.x, lastClick.y - m.y) < 4;
      if (m.alt) i = again ? (lastClick.i + 1) % hits.length : 0;
      else { const h = hits.findIndex(h => same(h.path, selection) && h.part === 'resize'); const k = hits.findIndex(h => same(h.path, selection)); i = h >= 0 ? h : k >= 0 ? k : 0; }
      lastClick = { x: m.x, y: m.y, i };
      const hit = hits[i]; select(hit.path);
      const v = get(currentRoom(), selection), t = typeOf(selection);
      if (hit.part === 'resize') { const rc = rectOf(v, t); drag = { mode: 'resize', handle: hit.handle, world: m.world, start: copy(rc.obj), rect: rc, before: snapshot() }; return; }
      const at = moveTarget(v, true);
      if (!at) { if (v && v.on_top) note('This prop sits on another prop (on_top): edit its on_top offsets in the inspector.'); return; }
      drag = { mode: 'move', world: m.world, start: { x: at.x, y: at.y }, fp: v.footprint && at !== v.footprint ? { x: v.footprint.x, y: v.footprint.y } : null, before: snapshot() };
    } else if (m.type === 'pointermove' && drag) {
      const snap = Number($('snap').value) || 0, round = x => snap ? Math.round(x / snap) * snap : r2(x);
      const dx = m.world.x - drag.world.x, dy = m.world.y - drag.world.y, v = get(currentRoom(), selection);
      if (drag.mode === 'move') {
        const at = moveTarget(v), nx = round(drag.start.x + dx), ny = round(drag.start.y + dy);
        at.x = nx; if (!(typeOf(selection) === 'light' && v.prop)) at.y = ny;
        if (drag.fp) { v.footprint.x = r2(drag.fp.x + nx - drag.start.x); v.footprint.y = r2(drag.fp.y + (at.y - drag.start.y)); }
      } else {
        const { obj, w, h } = drag.rect, s = drag.start, hd = drag.handle;
        let x0 = s.x, y0 = s.y, x1 = s.x + s[w], y1 = s.y + s[h];
        if (hd.includes('w')) x0 = round(s.x + dx); if (hd.includes('e')) x1 = round(s.x + s[w] + dx);
        if (hd.includes('n')) y0 = round(s.y + dy); if (hd.includes('s')) y1 = round(s.y + s[h] + dy);
        obj.x = r2(Math.min(x0, x1 - 1)); obj.y = r2(Math.min(y0, y1 - 1)); obj[w] = r2(Math.max(1, x1 - Math.min(x0, x1 - 1))); obj[h] = r2(Math.max(1, y1 - Math.min(y0, y1 - 1)));
      }
      render(); inspect();
    } else if ((m.type === 'pointerup' || m.type === 'pointercancel') && drag) {
      const d = drag; drag = null; commit(d.before); lastEdit = null; render(); options();
    }
  } catch (err) { if (drag) { doc = drag.before.doc; drag = null; render(); } note(err.message); }
});

// ---------- keyboard ----------
window.addEventListener('keydown', e => {
  if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
  const mod = e.ctrlKey || e.metaKey; if (bridge()?.playing) return;
  if (mod && e.key.toLowerCase() === 's') { e.preventDefault(); $('save').click(); return; }
  if (mod && e.key.toLowerCase() === 'z') { e.preventDefault(); $(e.shiftKey ? 'redo' : 'undo').click(); return; }
  if (mod && e.key.toLowerCase() === 'y') { e.preventDefault(); $('redo').click(); return; }
  if (mod && e.key.toLowerCase() === 'd') { e.preventDefault(); $('duplicate').click(); return; }
  if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); $('delete').click(); return; }
  if (e.key === 'Escape') { select([]); return; }
  if (e.key === '[' || e.key === ']') { e.preventDefault(); scaleBy(e.key === ']' ? 1.05 : 1 / 1.05); return; }
  if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); depth(e.key === 'PageUp' ? 1 : -1); return; }
  const delta = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
  if (delta && selection.length) {
    e.preventDefault(); const v = get(currentRoom(), selection), at = moveTarget(v, true); if (!at) return;
    const n = e.shiftKey ? 10 : 1; edit(() => shift(v, at, delta[0] * n, delta[1] * n), 'nudge');
  }
});
window.addEventListener('beforeunload', e => { if (dirty()) { e.preventDefault(); e.returnValue = ''; } });

(async () => {
  try {
    const data = await api('/api/levels'); token = data.token;
    for (const l of data.levels) { const o = document.createElement('option'); o.value = l.path; o.textContent = l.title; $('level').append(o); }
    while (!bridge()) await new Promise(r => setTimeout(r, 100));
    const want = new URLSearchParams(location.search).get('level');
    const preferred = data.levels.find(l => l.id === want) || data.levels.find(l => l.id === 'prologue_party') || data.levels.find(l => l.id === 'emera_drone_bay') || data.levels[0];
    $('level').value = preferred.path; await load(preferred.path);
  } catch (e) { note(e.message); }
})();
