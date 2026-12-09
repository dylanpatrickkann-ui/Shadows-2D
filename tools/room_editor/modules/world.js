'use strict';
// Encounters, interactions and exploration (Shadows 2D Studio; Infrastructure Phase 6B; design/rules/narrative.md).
// Edits the open level's room JSON through Studio.edit (one undo step per change; saved by the main Save, which is
// validated and revision-checked). Enemy spawns are ordinary room objects: they show in the live room preview and are
// dragged like props. Enemy types and behaviour modules come from the registered catalog; no stat, damage, health or
// reward value is proposed by the editor. Interaction kinds are the engine's existing utilities, marked by who may use
// them (Book Two utilities are dormant in Book One). Findings come from tools/worldfx.py on the server.
(() => {
  const S = window.Studio;
  const W = {};   // test hook: window.Studio.world
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  const btn = (t, fn, title) => { const b = $('button', { textContent: t, title: title || t }); b.onclick = fn; return b; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const json = v => JSON.stringify(v);
  let cat = null, el = {}, last = null, overlay = false;

  const room = () => S.currentRoom();
  const uid = (list, base) => { const ids = new Set(list); let i = 1, s = base; while (ids.has(s)) s = base + '_' + (++i); return s; };
  const encs = () => (room() && room().encounters) || [];
  const allSpawnIds = () => S.doc.rooms.flatMap(r => (r.encounters || []).flatMap(e => (e.waves || []).flatMap(w => (w.spawns || []).map(s => s.id)))).filter(Boolean);

  W.addEncounter = (id, opts) => S.edit(() => { const r = room(); r.encounters = r.encounters || []; id = uid(r.encounters.map(e => e.id), id || 'encounter');
    r.encounters.push({ id, lock_room: true, waves: [{ spawns: [] }], on_clear: [], ...(opts || {}) }); last = id; }, 'encounter');
  W.addWave = (eid, wave) => S.edit(() => { const e = encs().find(x => x.id === eid); if (!e) throw Error('no encounter ' + eid); e.waves.push({ spawns: [], ...(wave || {}) }); }, 'encounter');
  W.addSpawn = (eid, wi, enemy, pos, extra) => S.edit(() => {
    if (!cat.enemies[enemy]) throw Error(enemy + ' is not a registered enemy type');
    const e = encs().find(x => x.id === eid); if (!e) throw Error('no encounter ' + eid); const w = e.waves[wi || 0]; if (!w) throw Error('no wave ' + wi);
    const r = room(), p = pos || { x: Math.round((r.size.w || 800) / 2), y: Math.round(((r.floor?.top ?? 190) + (r.floor?.bottom ?? 340)) / 2) };
    w.spawns.push({ id: uid(allSpawnIds(), enemy), enemy_type: enemy, pos: p, ...(extra || {}) });
  }, 'encounter');
  W.setEncounter = (eid, fn) => S.edit(() => { const e = encs().find(x => x.id === eid); if (!e) throw Error('no encounter ' + eid); fn(e); }, 'encounter');
  W.deleteEncounter = eid => S.edit(() => { const r = room(); r.encounters = (r.encounters || []).filter(e => e.id !== eid); if (!r.encounters.length) delete r.encounters; }, 'encounter');
  // interactions: set or remove a utility block on the selected prop / NPC / exit (format checked by the validator)
  W.setInteraction = (path, kind, cfg) => S.edit(() => { const o = S.get(room(), path); if (!o) throw Error('nothing at ' + path.join('/'));
    if (cfg == null) delete o[kind]; else { if (kind === 'telekinesis') o.tags = [...new Set([...(o.tags || []), 'telekinesis'])]; o[kind] = cfg; } }, 'interaction');
  W.check = async () => { const r = await S.post('/api/world/check', { path: S.path, document: S.doc, room: null }); last = r; findings(r); if (overlay) showOverlay(r.points); return r; };
  function showOverlay(points) { const b = S.bridge(); if (!b) return; b.explore = overlay ? { points } : null; if (!b.playing) b.redraw(); }
  W.overlay = async on => { overlay = on; el.ov.checked = on; const r = await W.check(); showOverlay(r.points); return r.points; };

  function findings(r) {
    const F = r.findings.filter(f => f.severity !== 'info'), room_id = room() && room().id;
    const here = F.filter(f => f.where.includes(': ' + room_id + '/'));
    el.find.replaceChildren($('div', { className: 'hint', textContent: `${F.length} finding(s) in this level, ${here.length} in this room` }),
      ...here.concat(F.filter(f => !here.includes(f))).slice(0, 40).map(f => $('div', { className: f.severity, textContent: `${f.severity} [${f.code}] ${f.where.replace(/^.*?: /, '')}: ${f.msg}` })));
    const pts = r.points.filter(p => p.room === room_id);
    el.points.replaceChildren(...(pts.length ? pts.map(p => $('div', { className: 'hint', style: 'text-transform:none', textContent:
      `${p.mandatory ? '◆ mandatory' : p.reward ? '● reward' : '○ optional'} · ${p.kind} ${p.id || ''}${p.needs.length ? ' · needs ' + p.needs.join('/') : ''}${p.if ? ' · conditional' : ''}${p.sets.length ? ' · sets ' + p.sets.join(', ') : ''}${p.gives.length ? ' · gives ' + p.gives.join(', ') : ''}` }))
      : [$('div', { className: 'hint', textContent: 'No interaction points in this room.' })]));
  }
  function render() {
    if (!el.list || !S.doc || !cat) return;
    const r = room(); if (!r) return;
    el.list.replaceChildren(...encs().map(e => {
      const enemy = $('select'); opt(enemy, Object.entries(cat.enemies).map(([k, v]) => [k, `${k}${v.bestiary ? ' · ' + v.bestiary.name : ''}${v.status ? ' (' + v.status + ')' : ''}`]));
      const wave = $('select'); opt(wave, e.waves.map((w, i) => [i, `wave ${i}${w.when ? ' when ' + json(w.when) : ''}${w.manual ? ' (manual)' : ''}`]));
      const field = (label, key, ph) => { const i = $('input', { value: e[key] == null ? '' : json(e[key]), placeholder: ph || '', style: 'width:100%;font:11px monospace' });
        i.onchange = () => { try { const v = i.value.trim() ? JSON.parse(i.value) : null; W.setEncounter(e.id, x => { if (v == null) delete x[key]; else x[key] = v; }); } catch (err) { S.note('JSON: ' + err.message); } };
        return $('label', { className: 'hint', style: 'display:block;text-transform:none' }, label, i); };
      const flag = (label, key) => { const c = $('input', { type: 'checkbox', checked: !!e[key] }); c.onchange = () => W.setEncounter(e.id, x => { if (c.checked) x[key] = true; else delete x[key]; }); return $('label', { className: 'hint' }, c, ' ' + label); };
      const spawns = e.waves.flatMap((w, wi) => (w.spawns || []).map((s, si) => $('div', { className: 'hint', style: 'text-transform:none;cursor:pointer', textContent: `w${wi} · ${s.id || '?'} · ${s.enemy_type} @ ${s.pos ? s.pos.x + ',' + s.pos.y : '?'}${s.boss ? ' · boss' : ''}${s.face ? ' · faces ' + s.face : ''}${s.stats ? ' · stats (balance value)' : ''}`,
        onclick: () => S.select(['encounters', encs().indexOf(e), 'waves', wi, 'spawns', si]) })));
      return $('div', { className: 'detail' }, $('div', { className: 'row' }, $('b', { textContent: e.id }), flag('lock room', 'lock_room'), flag('auto start', 'auto_start'), btn('✕', () => W.deleteEncounter(e.id))),
        $('div', { className: 'row' }, enemy, wave, btn('+ spawn', () => W.addSpawn(e.id, +wave.value, enemy.value)), btn('+ wave', () => W.addWave(e.id))),
        ...spawns, field('on clear (effects; e.g. checkpoint, set_flag, a quest objective)', 'on_clear'), field('reactions (enemy-ai.md: start / wave / enemy_died / tick / clear)', 'reactions'),
        field('reset effects (knockout)', 'reset_effects'), field('anchors {name:{x,y}}', 'anchors'));
    }));
    // interaction authoring for the selection
    const sel = S.selection.length === 1 ? S.selection[0] : null, kind = sel && S.typeOf(sel), o = sel && S.get(r, sel);
    const kinds = Object.entries(cat.interactions).filter(([k, v]) => (kind === 'prop' && /prop/.test(v.on)) || (kind === 'npc' && /npc/.test(v.on)) || (kind === 'exit' && v.on === 'exit'));
    if (!o || !kinds.length) { el.inter.replaceChildren($('div', { className: 'hint', textContent: 'Select one prop, NPC or exit in the room to author its interaction.' })); }
    else el.inter.replaceChildren($('div', { className: 'hint', style: 'text-transform:none', textContent: `${kind} ${o.id || ''}` }), ...kinds.map(([k, v]) => {
      const i = $('input', { value: o[k] ? json(o[k]) : '', placeholder: '{…} (see content-format.md / utilities-alpha.md)', style: 'width:100%;font:11px monospace' });
      i.onchange = () => { try { W.setInteraction(sel, k, i.value.trim() ? JSON.parse(i.value) : null); } catch (err) { S.note('JSON: ' + err.message); } };
      return $('label', { className: 'hint', style: 'display:block;text-transform:none;' + (v.book_one ? '' : 'opacity:.7') }, `${k} · ${v.owners.join('/') || '?'}${v.book_one ? '' : ' · ' + v.note}`, i); }));
  }

  S.register({ id: 'world', title: 'Encounters', async mount(panel) {
    el.list = $('div'); el.inter = $('div'); el.find = $('div', { className: 'issues' }); el.points = $('div', { className: 'issues' });
    el.ov = $('input', { type: 'checkbox' }); el.ov.onchange = () => W.overlay(el.ov.checked);
    panel.append($('h3', { textContent: 'Encounters, interactions, exploration' }),
      $('p', { className: 'hint', textContent: 'Edits this room (Save JSON writes it). Enemy types and AI modules are the registered ones; stats and rewards are never proposed. Spawns appear in the room preview and drag like props.' }),
      $('div', { className: 'row' }, btn('+ encounter', () => W.addEncounter()), btn('Check level', W.check), $('label', {}, el.ov, ' exploration overlay')),
      el.list, $('h4', { textContent: 'Interaction of the selection' }), el.inter,
      $('details', { open: true }, $('summary', { textContent: 'Interaction points in this room' }), el.points),
      $('details', { open: true }, $('summary', { textContent: 'Findings (tools/worldfx.py)' }), el.find));
    try { cat = await S.api('/api/world/catalog'); } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Catalog failed: ' + e.message })); return; }
    for (const ev of ['level', 'room', 'select', 'options']) S.on(ev, () => { render(); if (overlay && ev !== 'select') W.check(); });
    render(); W.ready = true;
  } });
  Object.assign(W, { render });
  Object.defineProperties(W, { catalog: { get: () => cat }, last: { get: () => last } });
  S.world = W;
})();
