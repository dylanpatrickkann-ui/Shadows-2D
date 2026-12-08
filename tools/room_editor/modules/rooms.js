'use strict';
// Rooms: create rooms from validated templates, duplicate rooms, and a connectivity graph derived from the level data
// (tools/room_graph.py via /api/graph; nothing is stored separately). Exits are added with Add ▸ Exit and linked in
// the inspector (destination room, spawn, kind, locked_if requirement).
(() => {
  const S = window.Studio; let templates = [], el = {};
  const K = 220 / 150;
  function fillTemplate(t, v) {
    const camH = S.r2(Math.min(v.h, 544 / (v.zoom * K))), camY = S.r2(v.bottom + 2 - camH);
    const map = { '{W}': v.w, '{H}': v.h, '{TOP}': v.top, '{BOTTOM}': v.bottom, '{ZOOM}': v.zoom, '{CAMY}': camY, '{CAMH}': camH,
      '{SPAWNX}': S.r2(Math.min(40, v.w / 4)), '{SPAWNY}': S.r2((v.top + v.bottom) / 2), '{ID}': v.id };
    const sub = o => Array.isArray(o) ? o.map(sub) : o && typeof o === 'object' ? Object.fromEntries(Object.entries(o).map(([k, x]) => [k, sub(x)])) : typeof o === 'string' && o in map ? map[o] : o;
    const room = { id: v.id, name: v.name || v.id, ...sub(t.room) };
    if (v.camera === 'follow' && typeof room.camera === 'object') room.camera = 'follow';
    if (v.camera === 'fixed' && typeof room.camera !== 'object') room.camera = { mode: 'fixed', zoom: v.zoom, bounds: { x: 0, y: camY, w: v.w, h: camH }, outside_fill: '#07060c' };
    if (room.style) room.style.grid = [S.doc.rooms.length, 0];
    if (v.background) room.background = [{ sprite: v.background, layer: -2, parallax: 1, repeat_x: false }, ...(room.background || []).filter(b => b.sprite !== v.background)];
    return room;
  }
  function form(panel) {
    const f = document.createElement('div'); f.className = 'form';
    const inp = (label, type, value) => { const l = document.createElement('label'); l.textContent = label; const i = document.createElement('input'); i.type = type || 'text'; if (value != null) i.value = value; l.append(i); return [l, i]; };
    const tl = document.createElement('label'); tl.textContent = 'Template'; el.tpl = document.createElement('select'); tl.append(el.tpl);
    const [il, id] = inp('Room id (snake_case)'); const [nl, name] = inp('Name');
    const g = document.createElement('div'); g.className = 'two';
    const [wl, w] = inp('Width', 'number'), [hl, h] = inp('Height', 'number'), [tpl_, top] = inp('Floor top', 'number'), [bl, bottom] = inp('Floor bottom', 'number'), [zl, zoom] = inp('Camera zoom', 'number');
    const cl = document.createElement('label'); cl.textContent = 'Camera'; const cam = document.createElement('select'); for (const c of ['fixed', 'follow']) cam.append(Object.assign(document.createElement('option'), { value: c, textContent: c })); cl.append(cam);
    g.append(wl, hl, tpl_, bl, zl, cl);
    const [bgl, bg] = inp('Background sprite (optional, e.g. haven_facade_04)');
    const [sl, spawns] = inp('Extra spawn names (comma separated)');
    const [xl, link] = inp('Link from current room with an exit (spawn name in new room; empty = no link)');
    const create = document.createElement('button'); create.textContent = 'Create room';
    el.tpl.onchange = () => { const t = templates.find(x => x.id === el.tpl.value); if (!t) return; const d = t.defaults; w.value = d.w; h.value = d.h; top.value = d.top; bottom.value = d.bottom; zoom.value = d.zoom; cam.value = d.camera; };
    create.onclick = () => {
      const v = { id: id.value.trim(), name: name.value.trim(), w: +w.value, h: +h.value, top: +top.value, bottom: +bottom.value, zoom: +zoom.value || 1, camera: cam.value, background: bg.value.trim() };
      if (!/^[a-z0-9_]+$/.test(v.id)) return S.note('Room id: snake_case letters, digits and _.');
      if (S.doc.rooms.some(r => r.id === v.id)) return S.note(`Room "${v.id}" already exists in this level.`);
      if (!(v.w > 0 && v.h > 0 && v.top < v.bottom)) return S.note('Width/height must be positive and floor top above floor bottom.');
      const t = templates.find(x => x.id === el.tpl.value), room = fillTemplate(t, v), from = S.currentRoom();
      for (const s of spawns.value.split(',').map(x => x.trim()).filter(Boolean)) room.spawns[s] = { x: S.r2(v.w - 40), y: S.r2((v.top + v.bottom) / 2) };
      S.edit(() => {
        S.doc.rooms.push(room);
        const back = link.value.trim();
        if (back) {
          room.spawns[back] = room.spawns[back] || { x: S.r2(Math.min(40, v.w / 4)), y: S.r2((v.top + v.bottom) / 2) };
          const fromSpawn = S.uniqueId('from_' + room.id); (from.spawns ||= {})[fromSpawn] = { x: S.r2(from.size.w - 40), y: S.r2(((from.floor?.top ?? 190) + (from.floor?.bottom ?? 340)) / 2) };
          (from.exits ||= []).push({ id: S.uniqueId('to_' + room.id), kind: 'door', area: { x: S.r2(from.size.w - 30), y: from.floor?.top ?? 190, w: 30, h: 16 }, to_room: room.id, to_spawn: back });
          room.exits.push({ id: S.uniqueId('to_' + from.id), kind: 'door', area: { x: 0, y: v.top, w: 30, h: 16 }, to_room: from.id, to_spawn: fromSpawn });
        }
      });
      S.roomList(); S.switchRoom(room.id); graph();
      S.note(`Created room ${room.id} from template ${t.id}${link.value.trim() ? ' with exits both ways' : ''}. Save validates it.`);
    };
    f.append(tl, il, nl, g, bgl, sl, xl, create); panel.append(f);
  }
  function duplicateRoom() {
    const r = S.currentRoom(), id = prompt('New room id', S.uniqueId(r.id + '_copy')); if (!id) return;
    if (!/^[a-z0-9_]+$/.test(id) || S.doc.rooms.some(x => x.id === id)) return S.note('Pick a new snake_case room id.');
    const c = S.copy(r); c.id = id; c.name = (r.name || r.id) + ' (copy)';
    // object ids are unique across the level: rename them and remap references inside the copy
    const ids = {}, walk = o => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { if (typeof o.id === 'string' && o !== c) ids[o.id] = null; Object.values(o).forEach(walk); } };
    walk(c); const taken = new Set(); for (const k of Object.keys(ids)) { ids[k] = S.uniqueId(k + '_' + id.split('_').pop(), taken); taken.add(ids[k]); }
    const remap = o => { if (Array.isArray(o)) o.forEach(remap); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (typeof v === 'string' && ids[v] && (k === 'id' || ['prop', 'of', 'npc', 'light', 'target'].includes(k))) o[k] = ids[v]; else remap(v); } };
    remap(c); if (c.style?.grid) c.style.grid = [S.doc.rooms.length, 0];
    const refs = S.narrativeRefs({ props: c.props || [], npcs: c.npcs || [], triggers: c.triggers || [], exits: [], colliders: [], lights: [], background: [] });
    if (refs.length && !confirm(`The room has ${refs.length} global reference(s) (flags, dialogue, items…). OK keeps them in the copy; Cancel removes those effects from it.`)) S.stripNarrative({ props: c.props || [], npcs: c.npcs || [], triggers: c.triggers || [] });
    S.edit(() => { S.doc.rooms.push(c); }); S.roomList(); S.switchRoom(id); graph(); S.note(`Duplicated ${r.id} as ${id}: ids renamed, exits still lead where the original's do (no exit leads here yet).`);
  }
  async function graph() {
    if (!el.svg || !S.doc) return;
    let g; try { g = await S.post('/api/graph', { path: S.path, document: S.doc }); } catch (e) { el.issues.textContent = e.message; return; }
    const nodes = g.nodes, n = nodes.length, W = 360, H = 300, pos = {};
    // layout: rooms with a style.grid use it when the grid leaves room for labels; otherwise a circle
    let grid = S.doc.rooms.filter(r => Array.isArray(r.style?.grid)).length === n && n > 1;
    if (grid) { const xs = S.doc.rooms.map(r => r.style.grid[0]); grid = (W - 80) / Math.max(1, Math.max(...xs) - Math.min(...xs)) >= 70; }
    nodes.forEach((d, i) => {
      if (grid) { const r = S.doc.rooms.find(x => x.id === d.id), gs = S.doc.rooms.map(x => x.style.grid); const xs = gs.map(q => q[0]), ys = gs.map(q => q[1]);
        const sx = (W - 80) / Math.max(1, Math.max(...xs) - Math.min(...xs)), sy = (H - 80) / Math.max(1, Math.max(...ys) - Math.min(...ys));
        pos[d.id] = { x: 40 + (r.style.grid[0] - Math.min(...xs)) * sx, y: 40 + (r.style.grid[1] - Math.min(...ys)) * Math.min(sy, 60) + (Math.max(...ys) === Math.min(...ys) ? (H - 80) / 2 : 0) };
      } else { const a = 2 * Math.PI * i / Math.max(1, n) - Math.PI / 2; pos[d.id] = { x: W / 2 + Math.cos(a) * (W / 2 - 50), y: H / 2 + Math.sin(a) * (H / 2 - 35) }; }
    });
    const ns = 'http://www.w3.org/2000/svg', svg = el.svg; svg.replaceChildren(); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const defs = document.createElementNS(ns, 'defs'); defs.innerHTML = '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#8be2da"/></marker>'; svg.append(defs);
    const bad = new Set(g.issues.filter(i => i.severity === 'error').map(i => i.room)), warn = new Set(g.issues.map(i => i.room));
    for (const e of g.edges) { const a = pos[e.from], b = pos[e.to]; if (!a || !b || e.from === e.to) continue;
      const l = document.createElementNS(ns, 'line'); const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
      l.setAttribute('x1', a.x + dx / len * 18); l.setAttribute('y1', a.y + dy / len * 18); l.setAttribute('x2', b.x - dx / len * 20); l.setAttribute('y2', b.y - dy / len * 20);
      l.setAttribute('stroke', e.via === 'exit' ? '#8be2da' : '#b99cff'); l.setAttribute('stroke-width', '1.5'); if (e.conditional) l.setAttribute('stroke-dasharray', '4 3'); l.setAttribute('marker-end', 'url(#arr)');
      const t = document.createElementNS(ns, 'title'); t.textContent = `${e.from} → ${e.to}${e.spawn ? '#' + e.spawn : ''} (${e.via}${e.conditional ? ', conditional' : ''})`; l.append(t); svg.append(l); }
    for (const d of nodes) { const p = pos[d.id], gg = document.createElementNS(ns, 'g'); gg.style.cursor = 'pointer'; gg.onclick = () => S.switchRoom(d.id);
      const c = document.createElementNS(ns, 'circle'); c.setAttribute('cx', p.x); c.setAttribute('cy', p.y); c.setAttribute('r', 16);
      c.setAttribute('fill', d.id === S.currentRoom().id ? '#2f5d63' : '#1b2632'); c.setAttribute('stroke', bad.has(d.id) ? '#ff6b6b' : warn.has(d.id) ? '#ffd77a' : d.id === g.start.room ? '#8cff9e' : '#526477'); c.setAttribute('stroke-width', 2);
      const t = document.createElementNS(ns, 'text'); t.setAttribute('x', p.x); t.setAttribute('y', p.y + 30); t.setAttribute('text-anchor', 'middle'); t.textContent = d.id.length > 16 ? d.id.slice(0, 15) + '…' : d.id;
      const ti = document.createElementNS(ns, 'title'); ti.textContent = `${d.name || d.id}\nspawns: ${d.spawns.join(', ') || 'none'}`; gg.append(c, t, ti); svg.append(gg); }
    el.issues.replaceChildren(...(g.issues.length ? g.issues.map(i => Object.assign(document.createElement('div'), { className: i.severity, textContent: `${i.severity}: ${i.room ?? ''} · ${i.message}` })) : [Object.assign(document.createElement('div'), { textContent: 'No broken exits, missing spawns or unreachable rooms found.' })]));
    S.roomGraph = g;
  }
  S.rooms = { graph, duplicateRoom, fillTemplate, get templates() { return templates; } };
  S.register({ id: 'rooms', title: 'Rooms', mount(panel) {
    const h = document.createElement('strong'); h.textContent = 'Connectivity (derived from exits, scripted moves and cinematics)';
    const gw = document.createElement('div'); gw.className = 'graph'; el.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); gw.append(el.svg);
    el.issues = document.createElement('div'); el.issues.className = 'issues';
    const legend = document.createElement('div'); legend.className = 'hint'; legend.textContent = 'cyan = exit, violet = scripted/cinematic, dashed = conditional; red ring = error, yellow = warning, green = start. Click a room to open it.';
    const dup = document.createElement('button'); dup.textContent = 'Duplicate current room'; dup.onclick = duplicateRoom;
    const nh = document.createElement('strong'); nh.textContent = 'New room';
    panel.append(h, gw, legend, el.issues, dup, nh); form(panel);
  } });
  S.on('tab', async id => { if (id !== 'rooms') return; if (!templates.length) { try { templates = (await S.api('/api/templates')).templates; el.tpl.replaceChildren(...templates.map(t => Object.assign(document.createElement('option'), { value: t.id, textContent: t.title }))); el.tpl.onchange(); } catch (e) { S.note(e.message); } } graph(); });
  S.on('level', () => { if (document.querySelector('#tabs [data-tab=rooms]')?.classList.contains('on')) graph(); });
  S.on('room', () => { if (document.querySelector('#tabs [data-tab=rooms]')?.classList.contains('on')) graph(); });
})();
