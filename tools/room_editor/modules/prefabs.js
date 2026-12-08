'use strict';
// Prefabs: reusable, data-driven groups of room objects (props, colliders, lights, NPCs, triggers, exits, spawns).
// Templates live in content/prefabs/<id>.prefab.json (format shadows2d.prefab/1, validated like other content).
// Placed copies are ordinary room objects tagged "_prefab": {"id", "instance"}; they get fresh unique ids and their
// internal references (a light on a prop, on_top) are remapped. Global references (flags, dialogue, items, level
// hand-overs) are listed and confirmed before they are ever copied.
(() => {
  const S = window.Studio; let prefabs = [], el = {};
  const count = o => Object.entries(o.objects || {}).map(([k, v]) => [k, Array.isArray(v) ? v.length : Object.keys(v || {}).length]).filter(([, n]) => n).map(([k, n]) => `${n} ${k}`).join(', ');
  async function refresh() { try { prefabs = (await S.api('/api/prefabs')).prefabs; draw(); } catch (e) { el.list.textContent = e.message; } }
  function draw() {
    el.list.replaceChildren();
    if (!prefabs.length) el.list.textContent = 'No prefabs yet. Select objects and save them as one.';
    for (const p of prefabs) {
      const d = document.createElement('div'); d.className = 'asset'; d.style.minHeight = 'auto'; d.style.alignItems = 'stretch'; d.draggable = true;
      d.ondragstart = ev => { ev.dataTransfer.setData('application/x-shadows-asset', 'prefab:' + p.prefab.id); ev.dataTransfer.effectAllowed = 'copy'; };
      const h = document.createElement('strong'); h.textContent = `${p.prefab.title} (${p.prefab.id})`;
      const i = document.createElement('div'); i.className = 'nm'; i.textContent = `${count(p.prefab)}${p.prefab.global_refs?.length ? ` · ${p.prefab.global_refs.length} global ref(s)` : ''}`;
      const b = document.createElement('button'); b.textContent = 'Place at view centre'; b.onclick = () => place(p.prefab, null);
      d.append(h, i, b); if (p.prefab.description) { const t = document.createElement('div'); t.className = 'hint'; t.textContent = p.prefab.description; d.append(t); }
      el.list.append(d);
    }
    instances();
  }
  function instances() {
    const r = S.currentRoom(); if (!r || !el.inst) return; const by = {};
    const scan = (k, list, base) => (list || []).forEach((v, i) => { if (v && v._prefab) (by[v._prefab.instance] ||= { id: v._prefab.id, paths: [] }).paths.push([...base, i]); });
    scan('props', r.props, ['props']); scan('npcs', r.npcs, ['npcs']); scan('colliders', r.colliders, ['colliders']); scan('triggers', r.triggers, ['triggers']); scan('exits', r.exits, ['exits']); scan('background', r.background, ['background']); scan('lights', r.lighting?.sources, ['lighting', 'sources']);
    el.inst.replaceChildren();
    const keys = Object.keys(by); if (!keys.length) { el.inst.textContent = 'No prefab instances in this room.'; return; }
    for (const k of keys) {
      const row = document.createElement('div'); row.className = 'row'; const t = document.createElement('span'); t.textContent = `${k} (${by[k].id}, ${by[k].paths.length} objects)`;
      const s = document.createElement('button'); s.textContent = 'Select'; s.onclick = () => S.selectMany(by[k].paths);
      const x = document.createElement('button'); x.textContent = 'Detach'; x.title = 'Keep the objects, drop the prefab link';
      x.onclick = () => S.edit(() => { for (const p of by[k].paths) delete S.get(r, p)._prefab; });
      row.append(t, s, x); el.inst.append(row);
    }
  }
  function nextInstance(id) {
    const used = new Set(), walk = o => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { if (o._prefab?.instance) used.add(o._prefab.instance); Object.values(o).forEach(walk); } };
    walk(S.doc); let n = 1; while (used.has(`${id}_${n}`)) n++; return `${id}_${n}`;
  }
  function place(prefab, world) {
    const r = S.currentRoom(), c = world || S.bridge().viewCenter();
    const objects = S.confirmNarrative(prefab.objects, `Prefab "${prefab.title}"`); if (!objects) return;
    const at = { x: S.r2(c.x), y: S.r2(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - (prefab.size?.h || 0))) };
    const tag = { id: prefab.id, instance: nextInstance(prefab.id) }; let paths = [];
    S.edit(() => { paths = S.insertGroup(r, objects, at.x, at.y, tag); });
    S.selectMany(paths); instances(); S.note(`Placed prefab ${prefab.id} as instance ${tag.instance}: ${paths.length} object(s) with fresh ids.`);
  }
  function relative(objects, o) {
    const g = S.copy(objects), sub = at => { if (at && Number.isFinite(at.x)) { at.x = S.r2(at.x - o.x); if (Number.isFinite(at.y)) at.y = S.r2(at.y - o.y); } };
    for (const v of g.props) { sub(v.pos); if (v.footprint) sub(v.footprint); delete v._prefab; }   // on_top props keep their pos in step with the base
    for (const v of g.npcs) { sub(v.pos); delete v._prefab; } for (const v of g.background) { sub(v.pos); delete v._prefab; }
    for (const v of g.colliders) { sub(v); delete v._prefab; } for (const v of g.triggers) { sub(v.area); delete v._prefab; } for (const v of g.exits) { sub(v.area); delete v._prefab; }
    for (const v of g.lights) { if (!v.prop) sub(v.at); delete v._prefab; } for (const v of Object.values(g.spawns)) sub(v);
    for (const k of Object.keys(g)) if (Array.isArray(g[k]) && !g[k].length) delete g[k]; if (g.spawns && !Object.keys(g.spawns).length) delete g.spawns;
    return g;
  }
  function bbox(g) {
    const pts = [];
    for (const k of ['props', 'npcs', 'background']) for (const v of g[k] || []) if (v.pos && !v.on_top) pts.push(v.pos);
    for (const v of g.colliders || []) pts.push({ x: v.x + v.w, y: v.y + v.d }, v); for (const k of ['triggers', 'exits']) for (const v of g[k] || []) if (v.area) pts.push(v.area, { x: v.area.x + v.area.w, y: v.area.y + v.area.h });
    return pts.length ? { w: S.r2(Math.max(...pts.map(p => p.x))), h: S.r2(Math.max(...pts.map(p => p.y))) } : { w: 0, h: 0 };
  }
  async function saveSelection() {
    const paths = S.selPaths(); if (!paths.length) return S.note('Select the objects for the prefab first (box-select or Shift+click).');
    const id = el.id.value.trim(), title = el.title.value.trim() || id;
    if (!/^[a-z][a-z0-9_]*$/.test(id)) return S.note('Prefab id: snake_case, e.g. diner_booth_set.');
    const g = S.extractGroup(S.currentRoom(), paths), objects = relative(g.objects, g.origin), refs = S.narrativeRefs(g.objects);
    if (refs.length && !confirm(`The selection has ${refs.length} global reference(s) (${[...new Set(refs.map(r => r.key + ' ' + r.value))].slice(0, 6).join(', ')}). They are stored in the prefab, and every placement asks again whether to keep or remove them. Continue?`)) return;
    const existing = prefabs.find(p => p.prefab.id === id);
    if (existing && !confirm(`Overwrite prefab ${id}?`)) return;
    const prefab = { format: 'shadows2d.prefab/1', id, title, category: el.cat.value, description: el.desc.value.trim() || undefined, tags: el.tags.value.split(',').map(s => s.trim()).filter(Boolean),
      size: bbox(objects), objects, global_refs: refs.length ? refs : undefined, source: { level: S.doc.id, room: S.currentRoom().id },
      _notes: 'Room editor prefab. Positions are relative to the group origin (0,0 = smallest x and depth of the group). Placed copies are tagged _prefab {id, instance}.' };
    try { const d = await S.post('/api/prefab', { prefab: JSON.parse(JSON.stringify(prefab)), revision: existing?.revision }); S.note(`Saved ${d.path} (validated).`); await refresh(); } catch (e) { S.note(e.message); }
  }
  S.on('drop', m => { if (typeof m.data === 'string' && m.data.startsWith('prefab:')) { const p = prefabs.find(x => x.prefab.id === m.data.slice(7)); if (p) place(p.prefab, m.world); } });
  S.on('room', instances); S.on('options', instances);
  S.prefabs = { refresh, place, get list() { return prefabs; } };
  S.register({ id: 'prefabs', title: 'Prefabs', mount(panel) {
    const f = document.createElement('div'); f.className = 'form';
    const inp = (label, ph) => { const l = document.createElement('label'); l.textContent = label; const i = document.createElement('input'); i.placeholder = ph || ''; l.append(i); f.append(l); return i; };
    el.id = inp('Prefab id', 'diner_booth_set'); el.title = inp('Title', 'Diner booth set'); el.desc = inp('Description (optional)'); el.tags = inp('Tags (comma separated)', 'diner, seating');
    const cl = document.createElement('label'); cl.textContent = 'Category'; el.cat = document.createElement('select'); for (const c of ['furniture', 'interior', 'street', 'medical', 'market', 'camp', 'checkpoint', 'lighting', 'other']) el.cat.append(Object.assign(document.createElement('option'), { value: c, textContent: c })); cl.append(el.cat); f.append(cl);
    const save = document.createElement('button'); save.textContent = 'Save selection as prefab'; save.onclick = saveSelection; f.append(save);
    el.list = document.createElement('div'); el.list.style.display = 'grid'; el.list.style.gap = '6px';
    const ih = document.createElement('strong'); ih.textContent = 'Instances in this room'; el.inst = document.createElement('div'); el.inst.className = 'issues';
    const h = document.createElement('strong'); h.textContent = 'Prefab library (content/prefabs/)';
    panel.append(f, h, el.list, ih, el.inst);
  } });
  S.on('tab', id => { if (id === 'prefabs') refresh(); });
  S.on('prefabs', () => refresh());          // hot reload: prefab library changed on disk
})();
