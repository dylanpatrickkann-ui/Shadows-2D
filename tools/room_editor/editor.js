'use strict';
// Shadows 2D Studio: room editor core. The game itself (bridge.js inside /preview) renders the room and reports hits;
// this file owns the level document, selection, history, inspector and saving. All positions are level JSON units.
// Feature modules (modules/*.js) register panels through window.Studio and edit only through Studio.edit(), so every
// change they make is one undo step and goes through the same validated save.
const $ = id => document.getElementById(id), copy = x => JSON.parse(JSON.stringify(x));
let doc = null, revision = null, path = null, token = null, saved = '', past = [], future = [], selection = [], drag = null, busy = false;
let multi = [];               // every selected path (selection is the primary one and is always included)
let meta = { ownership: {}, dialogues: [], cinematics: [], flags: [] };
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
const selPaths = () => multi.length ? multi : selection.length ? [selection] : [];
async function api(url, options) { const r = await fetch(url, options), d = await r.json(); if (!r.ok) throw Error(d.error); return d; }
const post = (url, body) => api(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Editor-Token': token }, body: JSON.stringify(body) });

// ---------- history: one entry per user action ----------
function snapshot() { return { doc: copy(doc), room: $('room').value, selection: copy(selection), multi: copy(multi) }; }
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
  const changed = commit(before, kind, JSON.stringify(selPaths()));
  render(); options(); return changed;
}
function restore(from, to) {
  if (!from.length) return; to.push(snapshot()); const s = from.pop(); doc = s.doc; lastEdit = null;
  if (!doc.rooms.some(r => r.id === s.room)) s.room = doc.rooms[0].id;
  if ($('room').value !== s.room) { roomList(); $('room').value = s.room; }
  selection = s.selection; multi = s.multi || []; render(); options();
}
function flags() {
  $('dirty').textContent = dirty() ? 'Unsaved changes' : '';
  $('undo').disabled = !past.length; $('redo').disabled = !future.length;
  $('undo').title = `Ctrl+Z (${past.length})`; $('redo').title = `Ctrl+Shift+Z (${future.length})`;
  const paths = selPaths(), t = typeOf(selection), v = selection.length ? get(currentRoom(), selection) : null, group = paths.length > 1;
  $('duplicate').disabled = !(group || ['prop', 'npc', 'collider', 'trigger', 'exit', 'spawn', 'light', 'enemy'].includes(t));
  $('delete').disabled = !paths.length; $('copy').disabled = !paths.length;
  $('back').disabled = $('forward').disabled = group || !(t === 'prop' || t === 'npc') || !!(v && v.layer === 'wall');
  $('scaleDown').disabled = $('scaleUp').disabled = !paths.some(p => ['prop', 'npc'].includes(typeOf(p)));
  $('mirror').disabled = !paths.some(p => ['npc', 'spawn'].includes(typeOf(p)));
  for (const b of document.querySelectorAll('#arrange [data-align],#arrange [data-distribute]')) b.disabled = movable(paths).length < (b.dataset.distribute ? 3 : 2);
  Studio.emit('flags');
}
function render() { try { const b = bridge(); syncBridge(); b.load(doc, $('room').value, true); flags(); } catch (e) { note(e.message); } }
function syncBridge() { const b = bridge(); if (!b) return; b.selected = selection.length ? selection : null; b.selectedList = copy(selPaths()); }

// ---------- selection list and inspector ----------
function options() {
  const list = $('objects'); list.replaceChildren();
  const groups = {};
  const add = (label, p, group) => { const o = document.createElement('option'); o.textContent = label; o.value = JSON.stringify(p); (group ? (groups[group] ||= (() => { const g = document.createElement('optgroup'); g.label = group; list.append(g); return g; })()) : list).append(o); };
  add('Room settings', []);
  const names = Object.fromEntries(LAYERS);
  for (const o of bridge().allObjects()) add(`${o.label}`, o.path, names[o.type] || o.type);
  if (selection.length && !get(currentRoom(), selection)) selection = [];
  multi = multi.filter(p => get(currentRoom(), p) !== undefined);
  if (selection.length && multi.length && !multi.some(p => same(p, selection))) multi.push(copy(selection));
  if (multi.length === 1) multi = [];
  list.value = JSON.stringify(selection); if (list.selectedIndex < 0) { selection = []; list.value = '[]'; }
  inspect(); Studio.emit('options');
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
  l.append(input); $('quick').append(l); return input;
}
function choice(label, values, current, onpick) {
  const l = document.createElement('label'); l.textContent = label; const s = document.createElement('select');
  for (const v of values) { const o = document.createElement('option'); o.value = v; o.textContent = v || '—'; s.append(o); }
  s.value = current ?? ''; s.onchange = () => onpick(s.value); l.append(s); $('quick').append(l); return s;
}
function inspect() {
  const room = currentRoom(), value = get(room, selection) ?? room, t = typeOf(selection), paths = selPaths();
  $('inspector').value = JSON.stringify(value, null, 2); $('quick').replaceChildren(); $('order').replaceChildren(); $('multi').replaceChildren();
  if (paths.length > 1) { groupInspector(paths); flags(); return; }
  if (t === 'room') { field('Hero scale', value, 'hero_scale', '0.05', { dflt: 1 }); flags(); return; }
  const at = moveTarget(value, true, selection);
  if (at && !(t === 'light' && value.prop)) { field('X', at, 'x'); field('Y (depth)', at, 'y'); }
  if (t === 'light' && value.prop) { field('X offset', value.at, 'x'); field('Height', value.at, 'h'); }
  const rect = rectOf(value, t);
  if (rect) { field('Width', rect.obj, rect.w, '1', { min: 1 }); field(t === 'collider' ? 'Depth' : 'Height', rect.obj, rect.h, '1', { min: 1 }); if (t === 'collider') field('Wall height', value, 'h', '1', { min: 0 }); }
  if (t === 'prop' || t === 'npc') field('Scale', value, 'scale', '0.05', { dflt: 1, min: 0.05 });
  if (t === 'prop' || t === 'npc') field('Draw order offset', value, 'sort_offset', '0.5', { placeholder: '0', clearable: true });
  if (t === 'prop') { field('Depth anchor (moves art)', value, 'depth_offset', '0.5', { placeholder: 'auto', clearable: true }); field('Elevation', value, 'elev', '1', { placeholder: '0', clearable: true }); }
  if (t === 'npc') choice('Facing', ['left', 'right'], value.facing || 'right', v => edit(() => { value.facing = v; }));
  if (t === 'light') field('Radius', value, 'radius', '1', { min: 1 });
  if (t === 'exit') exitFields(value);
  if (t === 'prop' || t === 'npc') showOrder();
  if (value && value._prefab) { const d = document.createElement('div'); d.className = 'hint'; d.textContent = `Prefab instance ${value._prefab.instance} of ${value._prefab.id}`; $('multi').append(d); }
  flags();
}
function exitFields(v) {
  const rooms = doc.rooms.map(r => r.id), to = v.to_room;
  choice('Destination room', ['', ...rooms], to, x => edit(() => { v.to_room = x; const sp = Object.keys(doc.rooms.find(r => r.id === x)?.spawns || {}); if (!sp.includes(v.to_spawn)) v.to_spawn = sp[0]; }));
  const spawns = Object.keys(doc.rooms.find(r => r.id === to)?.spawns || {});
  choice('Destination spawn', ['', ...spawns], v.to_spawn, x => edit(() => { v.to_spawn = x; }));
  choice('Kind', ['', 'door', 'edge', 'stairs_up', 'stairs_down'], v.kind, x => edit(() => { if (x) v.kind = x; else delete v.kind; }));
  const l = document.createElement('label'); l.textContent = 'Requirement (locked_if condition JSON)'; const i = document.createElement('input');
  i.value = v.locked_if ? JSON.stringify(v.locked_if) : ''; i.placeholder = '{"not_flag": "some_flag"}'; i.style.width = '100%';
  i.onchange = () => { let c = null; if (i.value.trim()) { try { c = JSON.parse(i.value); } catch (e) { note('Requirement: ' + e.message); return; } }
    edit(() => { if (c) v.locked_if = c; else delete v.locked_if; }); };
  l.append(i); $('quick').append(l);
}
function groupInspector(paths) {
  const mv = movable(paths), box = $('multi');
  box.textContent = `${paths.length} objects selected (${[...new Set(paths.map(typeOf))].join(', ')}). Drag any of them to move all; arrows nudge all.`;
  const ox = document.createElement('label'); ox.textContent = 'Move by Δx'; const ix = document.createElement('input'); ix.type = 'number'; ix.value = 0; ox.append(ix);
  const oy = document.createElement('label'); oy.textContent = 'Move by Δy (depth)'; const iy = document.createElement('input'); iy.type = 'number'; iy.value = 0; oy.append(iy);
  const go = document.createElement('button'); go.textContent = 'Move'; go.onclick = () => { const dx = Number(ix.value) || 0, dy = Number(iy.value) || 0; if (dx || dy) edit(() => moveGroup(mv, dx, dy)); };
  const sc = document.createElement('label'); sc.textContent = 'Scale × (props/NPCs)'; const is = document.createElement('input'); is.type = 'number'; is.step = '0.05'; is.value = 1; sc.append(is);
  const sb = document.createElement('button'); sb.textContent = 'Scale'; sb.onclick = () => { const f = Number(is.value); if (f > 0 && f !== 1) scaleBy(f); };
  $('quick').append(ox, oy, go, sc, sb);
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
// select(path): replace; select(path, 'toggle'): add/remove; select(path, 'add'): add and make primary.
function select(p, mode) {
  p = p || [];
  if (mode === 'toggle' && p.length) {
    const all = selPaths().map(copy), i = all.findIndex(q => same(q, p));
    if (i >= 0) all.splice(i, 1); else all.push(copy(p));
    multi = all.length > 1 ? all : []; selection = i >= 0 ? (all.at(-1) || []) : copy(p);
  } else if (mode === 'add' && p.length) {
    const all = selPaths().map(copy); if (!all.some(q => same(q, p))) all.push(copy(p)); multi = all.length > 1 ? all : []; selection = copy(p);
  } else { selection = copy(p); multi = []; }
  $('objects').value = JSON.stringify(selection); syncBridge(); inspect(); bridge().overlay(); Studio.emit('select');
}
function selectMany(paths, add) {
  const all = add ? selPaths().map(copy) : [];
  for (const p of paths) if (!all.some(q => same(q, p))) all.push(copy(p));
  multi = all.length > 1 ? all : []; selection = all.length ? copy(all.at(-1)) : [];
  $('objects').value = JSON.stringify(selection); syncBridge(); inspect(); bridge().overlay(); Studio.emit('select');
}
function rectOf(v, t) {
  if (t === 'collider') return { obj: v, w: 'w', h: 'd', at: v };
  if ((t === 'trigger' || t === 'exit') && v.area) return { obj: v.area, w: 'w', h: 'h', at: v.area };
  if (t === 'footprint') return { obj: v, w: 'w', h: 'h', at: v };
  return null;
}
function moveTarget(v, quiet, p = selection) {
  if (!v) return null;
  if (v.on_top) { if (quiet) return null; throw Error('This prop sits on another prop (on_top). Edit its on_top offsets in the inspector.'); }
  const t = typeOf(p);
  if (t === 'light') return v.at;
  return v.pos || v.area || (t === 'spawn' || t === 'collider' || t === 'footprint' ? v : null) || (Number.isFinite(v.x) && Number.isFinite(v.y) ? v : null);
}
// Paths whose object has a movable anchor (footprints move with their prop; on_top props stay with their base).
function movable(paths) {
  const r = currentRoom(), sel = paths.filter(p => typeOf(p) !== 'footprint' || !paths.some(q => same(q, p.slice(0, 2))));
  return sel.filter(p => moveTarget(get(r, p), true, p));
}
function anchorOf(p) { const v = get(currentRoom(), p), at = moveTarget(v, true, p); if (!at) return null; if (typeOf(p) === 'light' && v.prop) { const pr = currentRoom().props.find(q => q.id === v.prop); return pr ? { x: pr.pos.x + (v.at.x || 0), y: pr.pos.y } : null; } return { x: at.x, y: at.y }; }
function shiftObj(p, dx, dy) {
  // Move an object; a prop's own footprint travels with it. Prop-relative lights move along x only.
  const v = get(currentRoom(), p), at = moveTarget(v, true, p); if (!at) return;
  const rel = typeOf(p) === 'light' && v.prop;
  at.x = r2(at.x + dx); if (!rel) at.y = r2(at.y + dy);
  if (v.footprint && at !== v.footprint) { v.footprint.x = r2(v.footprint.x + dx); v.footprint.y = r2(v.footprint.y + dy); }
}
function moveGroup(paths, dx, dy) { for (const p of movable(paths)) shiftObj(p, dx, dy); }

// ---------- loading and room switching ----------
function roomList() { const keep = $('room').value; $('room').replaceChildren(); for (const r of doc.rooms) { const o = document.createElement('option'); o.value = r.id; o.textContent = r.name || r.id; $('room').append(o); } if (doc.rooms.some(r => r.id === keep)) $('room').value = keep; }
async function load(newPath) {
  if (dirty() && !confirm('Discard unsaved edits? Export first to keep a copy.')) { $('level').value = path; return; }
  try {
    const data = await api('/api/level?path=' + encodeURIComponent(newPath)); path = newPath; doc = data.document; revision = data.revision;
    meta = { ownership: data.ownership || {}, dialogues: data.dialogues || [], cinematics: data.cinematics || [], flags: data.flags || [] };
    saved = JSON.stringify(doc); past = []; future = []; selection = []; multi = []; lastEdit = null;
    $('room').replaceChildren(); roomList(); $('room').value = doc.rooms[0].id;
    $('flagList').replaceChildren(...meta.flags.map(f => Object.assign(document.createElement('option'), { value: f })));
    bridge().load(doc, $('room').value); options(); flags(); ownerBadge(); Studio.emit('level');
    note('Loaded ' + path + '\nSaving writes this checkout only; nothing is committed.');
  } catch (e) { note(e.message); }
}
function switchRoom(id) { $('room').value = id; selection = []; multi = []; syncBridge(); bridge().load(doc, id); options(); ownerBadge(); Studio.emit('room'); }
function ownerBadge() {
  // Source ownership (content/generated_ledger.json): generator-owned rooms warn before you edit them.
  const el = $('owner'), o = meta.ownership[`room:${$('room').value}`]; el.className = 'owner'; el.textContent = ''; el.title = '';
  if (!o || !doc) return;
  if (o.policy === 'manual') { el.classList.add('manual'); el.textContent = 'hand-owned'; el.title = `Adopted from ${o.generator}: the generator no longer writes this room.`; return; }
  el.classList.add(o.state === 'edited' ? 'edited' : 'generated');
  el.textContent = o.state === 'edited' ? `edited · generated by ${o.generator.split('/').pop()}` : `generated by ${o.generator.split('/').pop()}`;
  el.title = `${o.generator} writes this room. Your saved edits are safe: the generator refuses to overwrite a room edited since it last wrote it (tools/generated_guard.py). Click to adopt the room as hand-owned so the generator never writes it again.`;
}
$('owner').onclick = async () => {
  const o = meta.ownership[`room:${$('room').value}`]; if (!o || o.policy === 'manual') return;
  if (!confirm(`Adopt room "${$('room').value}" as hand-owned? ${o.generator} will keep its current content instead of regenerating it.`)) return;
  try { const d = await post('/api/ownership/adopt', { path, unit: `${path}#room:${$('room').value}` }); meta.ownership = d.ownership; ownerBadge(); note('Room adopted: content/generated_ledger.json updated (commit it with your level).'); } catch (e) { note(e.message); }
};
$('level').onchange = () => load($('level').value);
$('room').onchange = () => switchRoom($('room').value);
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
    const d = await post('/api/save', { path, revision, document: doc });
    revision = d.revision; saved = JSON.stringify(doc); flags();
    if (!d.unchanged) { try { const fresh = await api('/api/level?path=' + encodeURIComponent(path)); meta.ownership = fresh.ownership || {}; ownerBadge(); } catch (e) { /* advisory */ } }
    note(d.unchanged ? 'Nothing to save: the file on disk already matches (left untouched).' : 'Saved ' + path + '\nContent validation passed. Review git diff before committing.\n' + d.validation);
    if (!d.unchanged) godot({ only_if_open: true });
  } catch (e) { note(e.message); } finally { busy = false; $('save').disabled = false; }
};
// The real game (Godot) next to the Studio: the open level goes over as it is, saved or not. After that, saving updates the window too.
async function godot(extra = {}) {
  if (!doc) return; const quiet = extra.only_if_open; if (!quiet) { $('godot').disabled = true; note('Opening the room in Godot… (the first time takes about a minute)'); }
  try {
    const r = await post('/api/godot', { path, level: doc.id, room: $('room').value, document: doc, ...extra });
    if (r.state !== 'closed') note(r.state === 'opened' ? 'Godot is opening. Leave it open: press the button again or save, and it carries on with the new content.' : 'Godot updated.');
  } catch (e) { note(e.message); } finally { $('godot').disabled = false; }
}
$('godot').onclick = () => godot();
$('export').onclick = () => download(new Blob([JSON.stringify(doc, null, 2) + '\n'], { type: 'application/json' }), path.split('/').at(-1));
function download(blob, name) { const url = URL.createObjectURL(blob), a = document.createElement('a'); a.href = url; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); }

// ---------- view controls ----------
$('guides').onchange = () => { bridge().guides = $('guides').checked; bridge().overlay(); };
for (const [k, label] of LAYERS) {
  const l = document.createElement('label'); const c = document.createElement('input'); c.type = 'checkbox'; c.checked = true; c.dataset.layer = k;
  c.onchange = () => { bridge().layers[k] = c.checked; render(); }; const sw = document.createElement('i'); sw.className = 'swatch'; sw.dataset.layer = k;
  const lk = document.createElement('input'); lk.type = 'checkbox'; lk.dataset.lock = k; lk.title = `Lock ${label}: visible, not selectable`;
  lk.onchange = () => { bridge().locked[k] = lk.checked; if (lk.checked) selectMany(selPaths().filter(p => typeOf(p) !== k)); render(); };
  const lt = document.createElement('span'); lt.className = 'lock'; lt.textContent = '🔒';
  l.append(c, sw, ' ' + label, lk, lt); $('layers').append(l);
}
for (const c of document.querySelectorAll('[data-show]')) c.onchange = () => { bridge().show[c.dataset.show] = c.checked; bridge().overlay(); };
$('flags').onchange = () => { bridge().previewFlags = $('flags').value.split(',').map(s => s.trim()).filter(Boolean); render(); note(bridge().previewFlags.length ? 'Previewing with flags ' + bridge().previewFlags.join(', ') + ' (state only; not saved).' : 'Fresh-start state (no flags).'); };
$('play').onclick = () => {
  const b = bridge(); b.play(!b.playing); $('play').textContent = b.playing ? 'Stop playtest' : 'Playtest';
  for (const el of document.querySelectorAll('aside input,aside textarea,aside button,#layers input,#arrange button,#arrange input')) el.disabled = b.playing;
  for (const id of ['save', 'apply', 'objects', 'room', 'level', 'undo', 'redo', 'zoomIn', 'zoomOut', 'add', 'duplicate', 'delete', 'copy', 'paste', 'back', 'forward', 'scaleDown', 'scaleUp', 'mirror']) $(id).disabled = b.playing;
  if (!b.playing) flags();
  note(b.playing ? 'Playtest uses a temporary game state. Stop resets it; room edits are kept.' : 'Editing paused game state.');
};
function zoom(d) {
  const r = currentRoom();
  if (!r.camera || typeof r.camera !== 'object') { note('This room uses the legacy camera. Set an explicit camera object in Room settings before using zoom controls.'); return; }
  edit(() => { r.camera.zoom = Math.max(.2, Math.round(((r.camera.zoom || 1) + d) * 10) / 10); }, 'zoom');
}
$('zoomIn').onclick = () => zoom(.1); $('zoomOut').onclick = () => zoom(-.1);

// ---------- scale, depth, mirror ----------
function scaleBy(f) {
  const ps = selPaths().filter(p => ['prop', 'npc'].includes(typeOf(p))); if (!ps.length) return;
  edit(() => { for (const p of ps) { const v = get(currentRoom(), p); v.scale = Math.min(10, Math.max(0.05, Math.round((v.scale ?? 1) * f * 100) / 100)); if (v.scale === 1) delete v.scale; } }, 'scale');
}
$('scaleUp').onclick = () => scaleBy(1.05); $('scaleDown').onclick = () => scaleBy(1 / 1.05);
function mirror() {
  // Horizontal mirroring where the engine supports it: NPC facing and spawn facing. Props have no mirror field.
  const ps = selPaths().filter(p => ['npc', 'spawn'].includes(typeOf(p)));
  if (!ps.length) return note('Mirroring is supported for NPCs and spawns (facing). The engine has no prop mirror field.');
  edit(() => { for (const p of ps) { const v = get(currentRoom(), p); v.facing = (v.facing || 'right') === 'right' ? 'left' : 'right'; } });
}
$('mirror').onclick = mirror;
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

// ---------- align and distribute (anchors: pos / area origin / spawn point) ----------
function align(how) {
  const ps = movable(selPaths()); if (ps.length < 2) return;
  const a = ps.map(p => ({ p, at: anchorOf(p) })).filter(o => o.at), xs = a.map(o => o.at.x), ys = a.map(o => o.at.y);
  const target = { left: Math.min(...xs), right: Math.max(...xs), centerx: (Math.min(...xs) + Math.max(...xs)) / 2, back: Math.min(...ys), front: Math.max(...ys), middley: (Math.min(...ys) + Math.max(...ys)) / 2 }[how];
  const axis = ['left', 'right', 'centerx'].includes(how) ? 'x' : 'y';
  edit(() => { for (const o of a) shiftObj(o.p, axis === 'x' ? r2(target - o.at.x) : 0, axis === 'y' ? r2(target - o.at.y) : 0); });
  note(`Aligned ${a.length} objects (${how}).`);
}
function distribute(axis) {
  const a = movable(selPaths()).map(p => ({ p, at: anchorOf(p) })).filter(o => o.at).sort((u, v) => u.at[axis] - v.at[axis]); if (a.length < 3) return;
  const lo = a[0].at[axis], hi = a.at(-1).at[axis], step = (hi - lo) / (a.length - 1);
  edit(() => a.forEach((o, i) => shiftObj(o.p, axis === 'x' ? r2(lo + i * step - o.at.x) : 0, axis === 'y' ? r2(lo + i * step - o.at.y) : 0)));
  note(`Distributed ${a.length} objects evenly in ${axis === 'x' ? 'x' : 'depth'}.`);
}
for (const b of document.querySelectorAll('[data-align]')) b.onclick = () => align(b.dataset.align);
for (const b of document.querySelectorAll('[data-distribute]')) b.onclick = () => distribute(b.dataset.distribute);

// ---------- ids, groups, clipboard (shared by duplicate, paste and prefabs) ----------
function usedIds() {
  const used = new Set(), walk = o => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { if (typeof o.id === 'string') used.add(o.id); Object.values(o).forEach(walk); } };
  walk(doc); for (const r of doc.rooms) for (const k of Object.keys(r.spawns || {})) used.add(k); return used;
}
function uniqueId(base, extra) {
  const used = usedIds(); if (extra) for (const x of extra) used.add(x);
  const stem = base.replace(/_\d+$/, ''); let n = 2, id = base; while (used.has(id)) id = `${stem}_${n++}`; return id;
}
const GROUP_KINDS = { prop: 'props', npc: 'npcs', collider: 'colliders', trigger: 'triggers', exit: 'exits', light: 'lights', background: 'background', spawn: 'spawns' };
const LOCAL_REF_KEYS = new Set(['prop', 'of', 'npc', 'light', 'target', 'actor', 'attach', 'booth', 'boothProp', 'owner']);
const GLOBAL_KEYS = { set_flag: 'flag', clear_flag: 'flag', start_dialogue: 'dialogue', dialogue: 'dialogue', intro_dialogue: 'dialogue', give_item: 'item', take_item: 'item', add_marks: 'marks', transfer_marks: 'marks', end_level: 'level', cinematic: 'cinematic', start_encounter: 'encounter', checkpoint: 'checkpoint', objective: 'objective', say: 'dialogue' };
// Copy objects out of a room: {props:[], npcs:[], ..., spawns:{}} plus their common origin (min anchor).
function extractGroup(room, paths) {
  const g = { props: [], npcs: [], colliders: [], triggers: [], exits: [], lights: [], background: [], spawns: {} }, skipped = [];
  const key = p => p.map(x => typeof x === 'number' ? String(x).padStart(6, '0') : x).join('/');   // original order within each list
  const take = paths.filter(p => typeOf(p) !== 'footprint').sort((a, b) => key(a) < key(b) ? -1 : 1);
  for (const p of take) {
    const t = typeOf(p), v = copy(get(room, p)), k = GROUP_KINDS[t];
    if (!k) { skipped.push(t); continue; }
    if (t === 'spawn') g.spawns[p[1]] = v; else g[k].push(v);
  }
  // lights that hang on a copied prop come along
  const ids = new Set(g.props.map(v => v.id).filter(Boolean));
  for (const l of room.lighting?.sources || []) if (l.prop && ids.has(l.prop) && !g.lights.some(x => x.id && x.id === l.id)) g.lights.push(copy(l));
  const pts = [];
  for (const k of ['props', 'npcs', 'background']) for (const v of g[k]) if (v.pos && !v.on_top) pts.push(v.pos);
  for (const k of ['triggers', 'exits']) for (const v of g[k]) if (v.area) pts.push(v.area);
  for (const v of g.colliders) pts.push(v); for (const v of Object.values(g.spawns)) pts.push(v); for (const v of g.lights) if (!v.prop && v.at) pts.push(v.at);
  const origin = pts.length ? { x: Math.min(...pts.map(q => q.x)), y: Math.min(...pts.map(q => q.y)) } : { x: 0, y: 0 };
  return { objects: g, origin, skipped };
}
// Global, narrative references in a group (flags, dialogue, items, level hand-overs...): never duplicated silently.
function narrativeRefs(objects) {
  const out = []; const walk = (o, where) => { if (Array.isArray(o)) o.forEach(x => walk(x, where)); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (k.startsWith('_')) continue; if (GLOBAL_KEYS[k] && (typeof v === 'string' || typeof v === 'number' || (v && typeof v === 'object'))) out.push({ kind: GLOBAL_KEYS[k], key: k, value: typeof v === 'object' ? (v.id || JSON.stringify(v).slice(0, 40)) : v, where }); walk(v, where); } };
  for (const [k, list] of Object.entries(objects)) { if (k === 'spawns') continue; for (const v of list) walk(v, `${k}:${v.id || v.label || '?'}`); }
  return out;
}
function stripNarrative(objects) {
  const strip = o => { if (Array.isArray(o)) { for (let i = o.length - 1; i >= 0; i--) { const x = o[i]; if (x && typeof x === 'object' && !Array.isArray(x) && Object.keys(x).length === 1 && GLOBAL_KEYS[Object.keys(x)[0]]) o.splice(i, 1); else strip(x); } } else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (['start_dialogue', 'dialogue', 'intro_dialogue', 'cinematic'].includes(k)) delete o[k]; else strip(v); } };
  for (const [k, list] of Object.entries(objects)) if (k !== 'spawns') for (const v of list) strip(v);
}
// Place a group into a room: fresh unique ids, internal references remapped, positions offset by (dx, dy).
// Returns the new paths. `tag` marks prefab instances ({id, instance}).
function insertGroup(room, objects, dx, dy, tag) {
  const g = { props: [], npcs: [], colliders: [], triggers: [], exits: [], lights: [], background: [], spawns: {}, ...copy(objects) }, map = {}, taken = new Set();
  const fresh = id => { const n = uniqueId(id, taken); taken.add(n); return n; };
  for (const [k, list] of Object.entries(g)) { if (k === 'spawns') continue; for (const v of list) if (typeof v.id === 'string') map[v.id] = fresh(v.id); }
  const spawnMap = {}; for (const name of Object.keys(g.spawns || {})) spawnMap[name] = fresh(name);
  const remap = o => { if (Array.isArray(o)) o.forEach(remap); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (typeof v === 'string' && (k === 'id' || LOCAL_REF_KEYS.has(k)) && map[v]) o[k] = map[v]; else remap(v); } };
  for (const [k, list] of Object.entries(g)) if (k !== 'spawns') remap(list);
  const off = at => { if (at && Number.isFinite(at.x)) { at.x = r2(at.x + dx); if (Number.isFinite(at.y)) at.y = r2(at.y + dy); } };
  const paths = [];
  for (const v of g.props) { off(v.pos); if (v.footprint) off(v.footprint); if (tag) v._prefab = tag; (room.props ||= []).push(v); paths.push(['props', room.props.length - 1]); }
  for (const v of g.npcs) { off(v.pos); if (tag) v._prefab = tag; (room.npcs ||= []).push(v); paths.push(['npcs', room.npcs.length - 1]); }
  for (const v of g.background) { off(v.pos); if (tag) v._prefab = tag; (room.background ||= []).push(v); if (v.pos) paths.push(['background', room.background.length - 1]); }
  for (const v of g.colliders) { off(v); if (tag) v._prefab = tag; (room.colliders ||= []).push(v); paths.push(['colliders', room.colliders.length - 1]); }
  for (const v of g.triggers) { off(v.area); if (tag) v._prefab = tag; (room.triggers ||= []).push(v); paths.push(['triggers', room.triggers.length - 1]); }
  for (const v of g.exits) { off(v.area); if (tag) v._prefab = tag; (room.exits ||= []).push(v); paths.push(['exits', room.exits.length - 1]); }
  for (const v of g.lights) { if (!v.prop) off(v.at); if (tag) v._prefab = tag; if (!room.lighting || typeof room.lighting !== 'object') room.lighting = { ...(typeof room.lighting === 'string' ? { notes: room.lighting } : {}), sources: [] }; (room.lighting.sources ||= []).push(v); paths.push(['lighting', 'sources', room.lighting.sources.length - 1]); }
  for (const [name, v] of Object.entries(g.spawns || {})) { const nv = { ...v }; off(nv); (room.spawns ||= {})[spawnMap[name]] = nv; paths.push(['spawns', spawnMap[name]]); }
  return paths;
}
// Ask before copying global references; returns the objects to insert or null when cancelled.
function confirmNarrative(objects, what) {
  const refs = narrativeRefs(objects); if (!refs.length) return objects;
  const list = refs.slice(0, 12).map(r => `• ${r.key} ${r.value} (${r.where})`).join('\n');
  if (confirm(`${what} contains ${refs.length} global reference(s):\n${list}${refs.length > 12 ? '\n…' : ''}\n\nOK = keep them (both copies will use the same flags / dialogue / items).\nCancel = remove these effects and dialogue links from the copy.`)) return objects;
  const o = copy(objects); stripNarrative(o); return o;
}
function copySelection() {
  const paths = selPaths(); if (!paths.length) return;
  const g = extractGroup(currentRoom(), paths);
  const clip = { format: 'shadows2d.editor_clipboard/1', from: { level: doc.id, room: $('room').value }, ...g };
  localStorage.setItem('shadows2d.clipboard', JSON.stringify(clip));
  note(`Copied ${paths.length} object(s)${g.skipped.length ? ` (skipped: ${[...new Set(g.skipped)].join(', ')})` : ''}. Paste with Ctrl+V in any room or level.`);
}
function paste() {
  let clip; try { clip = JSON.parse(localStorage.getItem('shadows2d.clipboard') || 'null'); } catch (e) { clip = null; }
  if (!clip || !clip.objects) return note('Clipboard is empty: select objects and press Ctrl+C first.');
  const r = currentRoom(), sameRoom = clip.from.level === doc.id && clip.from.room === r.id, c = bridge().viewCenter();
  const dx = sameRoom ? 16 : r2(c.x - clip.origin.x), dy = sameRoom ? 0 : r2(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 10) - clip.origin.y);
  const objects = confirmNarrative(clip.objects, 'The clipboard'); if (!objects) return;
  let paths = [];
  edit(() => { paths = insertGroup(r, objects, dx, dy); });
  selectMany(paths); note(`Pasted ${paths.length} object(s) with new unique ids${sameRoom ? '' : ` from ${clip.from.level}/${clip.from.room}`}.`);
}
$('copy').onclick = copySelection; $('paste').onclick = paste;

// ---------- add / duplicate / delete ----------
$('add').onchange = () => {
  const kind = $('add').value; $('add').value = ''; if (!kind) return;
  const r = currentRoom(), c = bridge().viewCenter(), x = Math.round(c.x), y = Math.round(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 20));
  let p = null;
  edit(() => {
    if (kind === 'trigger') { (r.triggers ||= []).push({ id: uniqueId(r.id + '_trigger'), area: { x: x - 30, y: y - 10, w: 60, h: 20 }, once: true, effects: [] }); p = ['triggers', r.triggers.length - 1]; }
    if (kind === 'collider') { (r.colliders ||= []).push({ id: uniqueId(r.id + '_collider'), x: x - 30, y: y - 10, w: 60, d: 20, h: 40 }); p = ['colliders', r.colliders.length - 1]; }
    if (kind === 'spawn') { const id = uniqueId('spawn'); (r.spawns ||= {})[id] = { x, y }; p = ['spawns', id]; }
    if (kind === 'exit') {
      const other = doc.rooms.find(q => q.id !== r.id), sp = other ? Object.keys(other.spawns || {})[0] : undefined;
      if (!other) throw Error('Add another room first (Rooms tab), then link an exit to it.');
      (r.exits ||= []).push({ id: uniqueId('to_' + other.id.replace(/[^a-z0-9_]/gi, '_')), kind: 'door', area: { x: x - 20, y: r.floor?.top ?? 190, w: 40, h: 16 }, to_room: other.id, to_spawn: sp });
      p = ['exits', r.exits.length - 1];
    }
    if (kind === 'light') { if (!r.lighting || typeof r.lighting !== 'object') r.lighting = { ...(typeof r.lighting === 'string' ? { notes: r.lighting } : {}), ambient: '#ffffff', sources: [] }; (r.lighting.sources ||= []).push({ id: uniqueId(r.id + '_light'), at: { x, y, h: 40 }, radius: 40, color: '#ffd08c', intensity: .6, falloff: 'smooth' }); p = ['lighting', 'sources', r.lighting.sources.length - 1]; }
    if (kind === 'footprint') {
      if (typeOf(selection) !== 'prop') throw Error('Select a prop first, then add its footprint.');
      const v = get(r, selection); if (v.footprint) throw Error('This prop already has a footprint; drag its orange rectangle.'); if (!v.pos) throw Error('This prop has no pos.');
      v.footprint = { x: r2(v.pos.x - 20), y: r2(v.pos.y - 10), w: 40, h: 12 }; p = [...selection, 'footprint'];
    }
  });
  if (p) { select(p); note(`Added ${kind}. ${kind === 'trigger' ? 'Give it effects in the inspector (an empty trigger does nothing).' : kind === 'exit' ? 'Pick its destination room and spawn in the inspector.' : ''}`); }
};
$('duplicate').onclick = () => {
  const paths = selPaths(); if (!paths.length) return;
  if (paths.length > 1 || typeOf(paths[0]) === 'spawn' || typeOf(paths[0]) === 'light') {
    const r = currentRoom(), g = extractGroup(r, paths), objects = confirmNarrative(g.objects, 'The selection'); if (!objects) return;
    let np = []; edit(() => { np = insertGroup(r, objects, 16, 0); }); selectMany(np); note(`Duplicated ${np.length} object(s) with unique ids.`); return;
  }
  const t = typeOf(selection); if (!selection.length || t === 'room' || t === 'footprint') return;
  const r = currentRoom(), v = get(r, selection); let p;
  edit(() => {
    const c = copy(v), off = 16;
    if (typeof c.id === 'string') c.id = uniqueId(c.id + '_2');
    const at = c.pos || c.area || (t === 'collider' ? c : null);
    if (at) at.x = r2(at.x + off);
    if (c.footprint) c.footprint.x = r2(c.footprint.x + off);
    const list = get(r, selection.slice(0, -1)); list.splice(selection.at(-1) + 1, 0, c); p = [...selection.slice(0, -1), selection.at(-1) + 1];
  });
  if (p) select(p);
};
$('delete').onclick = () => {
  let paths = selPaths(); if (!paths.length) return; const r = currentRoom();
  for (const p of paths) {
    const t = typeOf(p), v = get(r, p), id = t === 'spawn' ? p[1] : v && v.id;
    if (t === 'spawn' && doc.player?.start_room === r.id && doc.player?.start_spawn === id) return note('That is the level start spawn: change player.start_spawn first.');
  }
  paths = paths.filter(p => !(typeOf(p) === 'footprint' && paths.some(q => same(q, p.slice(0, 2)))));   // a deleted prop takes its footprint
  const ids = paths.map(p => typeOf(p) === 'spawn' ? p[1] : get(r, p)?.id).filter(Boolean);
  if (ids.length) {
    // Warn when an id is mentioned anywhere else in the level (exits, scripts, encounters, lights...).
    const text = JSON.stringify(doc), uses = ids.map(id => [id, text.split(JSON.stringify(id)).length - 2]).filter(([, n]) => n > 0);
    if (uses.length && !confirm(`Referenced elsewhere in this level: ${uses.map(([i, n]) => `"${i}" (${n}×)`).join(', ')}. Delete anyway? (Save runs the validator.)`)) return;
  }
  // delete back to front so indices stay valid
  const parent = p => JSON.stringify(p.slice(0, -1)), order = [...paths].sort((a, b) => parent(a) === parent(b) && typeof a.at(-1) === 'number' ? b.at(-1) - a.at(-1) : parent(a) < parent(b) ? -1 : 1);
  edit(() => { for (const p of order) { const t = typeOf(p); if (t === 'spawn') delete r.spawns[p[1]]; else if (t === 'footprint') delete get(r, p.slice(0, -1)).footprint; else get(r, p.slice(0, -1)).splice(p.at(-1), 1); } });
  select([]);
};

// ---------- pointer: select, box select, move (single and group), resize, drop ----------
function guideSnap(at0, dx, dy, exclude) {
  // Snap the dragged anchor to other objects' x / depth within 4 units and report the guide lines to draw.
  const b = bridge(); b.guideLines = []; if (!$('objSnap').checked) return { dx, dy };
  const tx = at0.x + dx, ty = at0.y + dy, th = 6 / b.pxPerUnit(); let bx = null, by = null;   // 6 screen px
  for (const o of b.objects()) { if (exclude.some(p => same(p, o.path)) || !o.at) continue;
    if (Math.abs(o.at.x - tx) < th && (bx == null || Math.abs(o.at.x - tx) < Math.abs(bx - tx))) bx = o.at.x;
    if (Math.abs(o.at.y - ty) < th && (by == null || Math.abs(o.at.y - ty) < Math.abs(by - ty))) by = o.at.y; }
  if (bx != null) { dx = bx - at0.x; b.guideLines.push({ axis: 'x', v: bx }); }
  if (by != null) { dy = by - at0.y; b.guideLines.push({ axis: 'y', v: by }); }
  return { dx, dy };
}
window.addEventListener('message', e => {
  if (e.origin !== location.origin || e.source !== $('game').contentWindow || !e.data.roomEditor || !doc) return;
  const m = e.data;
  if (m.type === 'keyboard') { window.dispatchEvent(new KeyboardEvent('keydown', m)); return; }
  if (m.type === 'wheel') { if (selPaths().some(p => ['prop', 'npc'].includes(typeOf(p)))) scaleBy(m.deltaY < 0 ? 1.05 : 1 / 1.05); return; }
  if (m.type === 'drop') { Studio.emit('drop', m); return; }
  if (m.type === 'stage') { Studio.emit('stage', m); return; }   // Cinematic Director staging markers
  try {
    if (m.type === 'pointerdown') {
      const hits = m.hits || [];
      if (!hits.length) { drag = { mode: 'box', x0: m.x, y0: m.y, add: m.shift || m.ctrl }; bridge().box = { x0: m.x, y0: m.y, x1: m.x, y1: m.y }; return; }
      if (hits[0].part === 'ref') { const R = bridge().ref; drag = { mode: 'ref', world: m.world, start: { x: R.x, y: R.y } }; return; }
      // Keep grabbing the selected object if it is under the cursor (so things in front don't steal the drag);
      // Alt+click at the same place cycles through everything under the cursor.
      let i = 0;
      const again = lastClick && Math.hypot(lastClick.x - m.x, lastClick.y - m.y) < 4;
      if (m.alt) i = again ? (lastClick.i + 1) % hits.length : 0;
      else { const h = hits.findIndex(h => same(h.path, selection) && h.part === 'resize'); const k = hits.findIndex(h => selPaths().some(q => same(q, h.path))); i = h >= 0 ? h : k >= 0 ? k : 0; }
      lastClick = { x: m.x, y: m.y, i };
      const hit = hits[i];
      if (m.shift || m.ctrl) { select(hit.path, 'toggle'); return; }
      const inGroup = selPaths().length > 1 && selPaths().some(q => same(q, hit.path));
      if (inGroup) { selection = copy(hit.path); syncBridge(); inspect(); } else select(hit.path);
      const v = get(currentRoom(), selection), t = typeOf(selection);
      if (hit.part === 'resize') { const rc = rectOf(v, t); drag = { mode: 'resize', handle: hit.handle, world: m.world, start: copy(rc.obj), rect: rc, before: snapshot() }; return; }
      const members = movable(selPaths());
      if (!members.length) { if (v && v.on_top) note('This prop sits on another prop (on_top): edit its on_top offsets in the inspector.'); return; }
      const primary = members.find(p => same(p, selection)) || members[0];
      drag = { mode: 'move', world: m.world, members, primary, anchor: anchorOf(primary), before: snapshot(), base: copy(doc) };
    } else if (m.type === 'pointermove' && drag) {
      if (drag.mode === 'box') { Object.assign(bridge().box, { x1: m.x, y1: m.y }); return; }
      if (drag.mode === 'ref') { const R = bridge().ref; R.x = r2(drag.start.x + m.world.x - drag.world.x); R.y = r2(drag.start.y + m.world.y - drag.world.y); Studio.emit('ref'); return; }
      const snap = Number($('snap').value) || 0, round = x => snap ? Math.round(x / snap) * snap : r2(x);
      let dx = m.world.x - drag.world.x, dy = m.world.y - drag.world.y;
      if (drag.mode === 'move') {
        // Group move: every member moves by the primary anchor's snapped delta.
        const a = drag.anchor; dx = round(a.x + dx) - a.x; dy = round(a.y + dy) - a.y;
        ({ dx, dy } = guideSnap(a, dx, dy, drag.members));
        doc = copy(drag.base); moveGroup(drag.members, r2(dx), r2(dy));
      } else {
        const v = get(currentRoom(), selection); drag.rect = rectOf(v, typeOf(selection));
        const { obj, w, h } = drag.rect, s = drag.start, hd = drag.handle;
        let x0 = s.x, y0 = s.y, x1 = s.x + s[w], y1 = s.y + s[h];
        if (hd.includes('w')) x0 = round(s.x + dx); if (hd.includes('e')) x1 = round(s.x + s[w] + dx);
        if (hd.includes('n')) y0 = round(s.y + dy); if (hd.includes('s')) y1 = round(s.y + s[h] + dy);
        obj.x = r2(Math.min(x0, x1 - 1)); obj.y = r2(Math.min(y0, y1 - 1)); obj[w] = r2(Math.max(1, x1 - Math.min(x0, x1 - 1))); obj[h] = r2(Math.max(1, y1 - Math.min(y0, y1 - 1)));
      }
      render(); inspect();
    } else if ((m.type === 'pointerup' || m.type === 'pointercancel') && drag) {
      const d = drag; drag = null; bridge().guideLines = [];
      if (d.mode === 'box') {
        const B = bridge().box, tiny = Math.abs(B.x1 - B.x0) < 4 && Math.abs(B.y1 - B.y0) < 4, inside = tiny ? [] : bridge().inBox(); bridge().box = null;
        if (tiny) { if (!d.add) select([]); else bridge().overlay(); return; }
        selectMany(inside, d.add); note(`${selPaths().length} object(s) selected.`); return;
      }
      if (d.mode === 'ref') return;
      commit(d.before); lastEdit = null; render(); options();
    }
  } catch (err) { if (drag && drag.before) { doc = drag.before.doc; render(); } drag = null; note(err.message); }
});

// ---------- keyboard ----------
window.addEventListener('keydown', e => {
  if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
  const mod = e.ctrlKey || e.metaKey; if (bridge()?.playing) return;
  if (mod && e.key.toLowerCase() === 's') { e.preventDefault(); $('save').click(); return; }
  if (mod && e.key.toLowerCase() === 'z') { e.preventDefault(); $(e.shiftKey ? 'redo' : 'undo').click(); return; }
  if (mod && e.key.toLowerCase() === 'y') { e.preventDefault(); $('redo').click(); return; }
  if (mod && e.key.toLowerCase() === 'd') { e.preventDefault(); $('duplicate').click(); return; }
  if (mod && e.key.toLowerCase() === 'c') { e.preventDefault(); copySelection(); return; }
  if (mod && e.key.toLowerCase() === 'v') { e.preventDefault(); paste(); return; }
  if (mod && e.key.toLowerCase() === 'a') { e.preventDefault(); selectMany(bridge().pickable().filter(o => o.type !== 'footprint').map(o => o.path)); return; }
  if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); $('delete').click(); return; }
  if (e.key === 'Escape') { select([]); return; }
  if (e.key === 'm' || e.key === 'M') { e.preventDefault(); mirror(); return; }
  if (e.key === '[' || e.key === ']') { e.preventDefault(); scaleBy(e.key === ']' ? 1.05 : 1 / 1.05); return; }
  if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); depth(e.key === 'PageUp' ? 1 : -1); return; }
  const delta = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
  if (delta && selPaths().length) {
    e.preventDefault(); const n = e.shiftKey ? 10 : 1, ps = movable(selPaths()); if (!ps.length) return;
    edit(() => moveGroup(ps, delta[0] * n, delta[1] * n), 'nudge');
  }
});
// ---------- hot reload: poll for changes made outside the studio (generators, art builds, another editor) ----------
// The open level reloads in place when it has no unsaved edits (room and selection kept); with unsaved edits the studio
// only warns. Dialogue, cinematics, atlases and engine code reload the preview; nothing is ever written by polling.
let watchSeen = null, watchWarned = null, hotReload = new URLSearchParams(location.search).get('hotreload') !== '0';   // ?hotreload=0 turns it off
async function reloadKeep(why) {
  const room = $('room').value, sel = selection, m = multi;
  const data = await api('/api/level?path=' + encodeURIComponent(path));
  doc = data.document; revision = data.revision; saved = JSON.stringify(doc); past = []; future = []; lastEdit = null;
  meta = { ownership: data.ownership || {}, dialogues: data.dialogues || [], cinematics: data.cinematics || [], flags: data.flags || [] };
  roomList(); $('room').value = doc.rooms.some(r => r.id === room) ? room : doc.rooms[0].id;
  const valid = q => { try { return get(currentRoom(), q) !== undefined; } catch (e) { return false; } };
  selection = sel.length && valid(sel) ? sel : []; multi = m.filter(valid);
  bridge().load(doc, $('room').value); syncBridge(); options(); flags(); ownerBadge(); Studio.emit('level');
  note('Reloaded ' + path + ' (' + why + ')');
}
function reloadPreview(why) {
  const f = $('game');
  // read the room when the preview is ready: the level may have changed while it reloaded (e.g. the Cinematic Director opened another level)
  // Studio.previewReloading is true from the request until the new preview has its level: overlays attached to the old
  // bridge (e.g. the Director's staging) are gone until then.
  f.onload = async () => { while (!bridge()) await new Promise(r => setTimeout(r, 100)); const room = doc.rooms.some(r => r.id === $('room').value) ? $('room').value : doc.rooms[0].id; bridge().load(doc, room); syncBridge(); render(); note('Preview reloaded (' + why + ')'); f.onload = null; Studio.previewReloading = false; Studio.emit('preview'); };
  Studio.previewReloading = true;
  f.src = '/preview?t=' + Date.now();
}
let watchInFlight = false;
async function watchChanges() {
  if (!hotReload || !doc || !path || busy || watchInFlight || document.visibilityState !== 'visible') return;
  // The poll belongs to the level it asked about. If the studio switched level (e.g. the Cinematic Director opened
  // another level's cinematic) while the request was in flight, its answer describes the old level: comparing it with
  // the new level's signatures would report a false change, reload the preview and drop the Director's staging overlay.
  const asked = path;
  let d; watchInFlight = true;
  try { d = await api('/api/changes?path=' + encodeURIComponent(asked)); } catch (e) { return; } finally { watchInFlight = false; }
  if (path !== asked || busy) return;
  const prev = watchSeen; watchSeen = { path, ...d.groups };
  if (!prev || prev.path !== path) return;
  if (d.revision !== revision) {
    if (!dirty()) await reloadKeep('changed on disk');
    else if (watchWarned !== d.revision) { watchWarned = d.revision; note(path + ' changed on disk while you have unsaved edits. Export them, then Reload to see the new file (saving now would be refused as a conflict).'); }
  }
  const scene = prev.scene !== d.groups.scene, art = prev.art !== d.groups.art, eng = prev.engine !== d.groups.engine;
  if (scene && d.revision === revision) { try { const f = await api('/api/level?path=' + encodeURIComponent(path)); meta.dialogues = f.dialogues || []; meta.cinematics = f.cinematics || []; Studio.emit('level'); } catch (e) { /* advisory */ } }
  if (scene || art || eng) reloadPreview([scene && 'dialogue/cinematics', art && 'atlases', eng && 'engine code'].filter(Boolean).join(', ') + ' changed');
  if (prev.prefabs !== d.groups.prefabs) Studio.emit('prefabs');
}
setInterval(watchChanges, 2000);

window.addEventListener('beforeunload', e => { if (dirty()) { e.preventDefault(); e.returnValue = ''; } });

// ---------- module host (window.Studio): panels for the asset browser, prefabs, rooms, AI tools, and future editors ----------
const Studio = window.Studio = {
  godot,
  modules: [], listeners: {},
  on(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
  emit(ev, data) { for (const fn of this.listeners[ev] || []) { try { fn(data); } catch (err) { console.error(err); } } },
  register(mod) {
    // mod: {id, title, mount(panelElement)}; a tab is added to the side panel.
    this.modules.push(mod);
    const panel = document.createElement('section'); panel.className = 'panel'; panel.dataset.panel = mod.id; $('panels').append(panel);
    tab(mod.id, mod.title); try { mod.mount(panel); } catch (err) { panel.textContent = 'Module failed: ' + err.message; }
  },
  // state and helpers modules may use
  get doc() { return doc; }, get path() { return path; }, get revision() { return revision; }, get token() { return token; }, get meta() { return meta; },
  get selection() { return selection; }, selPaths, currentRoom, get, typeOf, bridge, api, post, note, edit, select, selectMany, switchRoom, render, options,
  uniqueId, extractGroup, insertGroup, narrativeRefs, confirmNarrative, stripNarrative, movable, anchorOf, download, copy, same, roomList, r2,
};
function tab(id, title) {
  const b = document.createElement('button'); b.textContent = title; b.dataset.tab = id; b.setAttribute('role', 'tab');
  b.onclick = () => { for (const x of document.querySelectorAll('#tabs button')) x.classList.toggle('on', x === b); for (const p of document.querySelectorAll('.panel')) p.classList.toggle('on', p.dataset.panel === id); Studio.emit('tab', id); };
  $('tabs').append(b); if ($('tabs').children.length === 1) b.click();
}
tab('inspect', 'Inspect');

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
