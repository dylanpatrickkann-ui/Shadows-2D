'use strict';
// Asset browser: searchable catalog of everything the engine can place (kit frames, characters and cast actors,
// costume/animation sets, painted plates, portraits, effects), with lifecycle badges from the AI context registries.
// Browsing uses small cached thumbnails (/api/thumb*); placed assets are drawn by the engine from the runtime atlas.
(() => {
  const S = window.Studio, CATS = [['all', 'All'], ['prop', 'Props'], ['furniture', 'Furniture'], ['background', 'Backgrounds'], ['character', 'Characters'], ['costume', 'Costumes & anims'], ['effect', 'Effects'], ['item', 'Items'], ['ui', 'UI'], ['portrait', 'Portraits']];
  const FILTERS = [['any', 'Any status'], ['placeholder', 'Placeholders'], ['superseded', 'Superseded'], ['upgrade', 'Pending upgrade'], ['approved', 'Approval on record'], ['unrecorded', 'No approval record'], ['level', 'Used in this level']];
  let catalog = null, cat = 'all', filter = 'any', query = '', limit = 120, current = null, el = {};
  const thumb = it => it.kind === 'kit_frame' ? `/api/thumb?kit=${encodeURIComponent(it.kit)}&frame=${encodeURIComponent(it.id)}&s=96`
    : it.kind === 'portrait' ? `/api/thumb_portrait?char=${encodeURIComponent(it.char)}&expr=${encodeURIComponent(it.expression)}&s=96`
    : it.kind === 'plate' ? `/api/thumb_plate?path=${encodeURIComponent(it.image)}&s=160`
    : it.kind === 'cast_actor' ? `/api/thumb_anim?meta=${encodeURIComponent(it.meta)}&actor=${encodeURIComponent(it.actor)}&anim=${encodeURIComponent(Object.keys(it.anims)[0] || '')}&s=96`
    : it.kind === 'anim_set' ? `/api/thumb_anim?meta=${encodeURIComponent(it.meta)}&anim=${encodeURIComponent(Object.keys(it.anims)[0] || '')}&s=96`
    : it.preview ? '/repo/' + it.preview.replace(/^ai_context\//, 'ai_context/') : '';
  const badge = it => it.placeholder ? ['placeholder', 'placeholder'] : it.superseded ? ['superseded', 'superseded'] : it.upgrade === 'handoff_pending' ? ['upgrade', 'upgrade pending']
    : /approved|integrated|canonical|library/.test(it.approval || '') ? ['approved', it.approval] : null;
  function usedHere(it) {
    const d = S.doc; if (!d) return false; const s = JSON.stringify(d);
    return it.kind === 'kit_frame' ? s.includes(JSON.stringify(it.id)) : it.kind === 'character' ? s.includes(`"character":${JSON.stringify(it.id)}`) : it.kind === 'plate' ? s.includes(it.image) : false;
  }
  function matches(it) {
    if (cat !== 'all' && it.cat !== cat) return false;
    if (filter === 'placeholder' && !it.placeholder) return false;
    if (filter === 'superseded' && !it.superseded) return false;
    if (filter === 'upgrade' && it.upgrade !== 'handoff_pending') return false;
    if (filter === 'approved' && (!it.approval || it.approval === 'not_recorded')) return false;
    if (filter === 'unrecorded' && it.approval && it.approval !== 'not_recorded') return false;
    if (filter === 'level' && !usedHere(it)) return false;
    if (!query) return true;
    const hay = [it.name, it.id, it.kit, it.role, it.cat, it.meta, it.owner, ...(it.tags || [])].join(' ').toLowerCase();
    return query.split(/\s+/).every(w => hay.includes(w));
  }
  function list() {
    if (!catalog) return;
    const items = catalog.items.filter(matches); el.count.textContent = `${items.length} asset(s)`;
    el.grid.replaceChildren(...items.slice(0, limit).map(card));
    if (items.length > limit) { const more = document.createElement('button'); more.textContent = `Show ${Math.min(120, items.length - limit)} more`; more.onclick = () => { limit += 120; list(); }; el.grid.append(more); }
  }
  function card(it) {
    const d = document.createElement('div'); d.className = 'asset' + (current && current.key === it.key ? ' sel' : ''); d.draggable = placeable(it); d.dataset.key = it.key; d.title = `${it.name} · ${it.cat}${it.kit ? ' · ' + it.kit : ''}`;
    const src = thumb(it);
    if (it.kind === 'cast_actor' || it.kind === 'anim_set') { const a = document.createElement('div'); a.className = 'anim'; a.style.backgroundImage = `url("${src}")`; a.style.width = a.style.height = '78px'; a.style.backgroundSize = 'auto 78px'; d.append(a); }
    else { const img = document.createElement('img'); img.loading = 'lazy'; img.alt = it.name; if (src) img.src = src; d.append(img); }
    const n = document.createElement('div'); n.className = 'nm'; n.textContent = it.name; d.append(n);
    const b = badge(it); if (b) { const s = document.createElement('span'); s.className = 'badge ' + b[0]; s.textContent = b[1]; d.append(s); }
    d.onclick = () => show(it);
    d.ondragstart = ev => { ev.dataTransfer.setData('application/x-shadows-asset', it.key); ev.dataTransfer.setData('text/plain', it.key); ev.dataTransfer.effectAllowed = 'copy'; };
    return d;
  }
  const placeable = it => it.kind === 'kit_frame' || ((it.kind === 'character' || it.kind === 'cast_actor') && it.placeable_npc) || it.kind === 'plate';
  function row(t, k, v) { const tr = document.createElement('tr'); const a = document.createElement('td'), b = document.createElement('td'); a.textContent = k; b.textContent = v; tr.append(a, b); t.append(tr); }
  function show(it) {
    current = it; for (const c of el.grid.children) c.classList?.toggle('sel', c.dataset.key === it.key);
    const box = el.detail; box.replaceChildren();
    const h = document.createElement('strong'); h.textContent = it.name; box.append(h);
    const t = document.createElement('table');
    row(t, 'id', it.id); row(t, 'category', `${it.cat} (${it.kind})`);
    if (it.kit) row(t, 'kit / atlas', `${it.kit} → ${it.atlas}`);
    if (it.image) row(t, 'file', it.image);
    if (it.atlas && it.kind !== 'kit_frame') row(t, 'atlas', it.atlas);
    if (it.px) row(t, 'size (atlas px)', it.px.join(' × '));
    if (it.logical) row(t, 'size (logical px)', `${it.logical.join(' × ')} (density ${it.res})`);
    if (it.cell) row(t, 'cell', `${it.cell.join('×')} @x${it.res} → ${it.logical_cell.join('×')} logical`);
    if (it.anchor) row(t, 'anchor', Array.isArray(it.anchor) ? `feet at (${it.anchor.join(', ')}) atlas px` : it.anchor);
    if (it.role) row(t, 'role', it.role); if (it.tags?.length) row(t, 'tags', it.tags.join(', '));
    row(t, 'approval', it.approval || '—'); if (it.resolution) row(t, 'resolution', `${it.resolution}${it.upgrade && it.upgrade !== 'none_recorded' ? ' · ' + it.upgrade : ''}`);
    if (it.engine) row(t, 'engine', it.engine); if (it.loaded !== undefined) row(t, 'loaded by engine', it.loaded ? 'yes' : 'no');
    if (it.superseded) row(t, 'lifecycle', 'superseded (an active replacement exists)'); if (it.placeholder) row(t, 'lifecycle', 'placeholder: no runtime art yet');
    if (it.packages) row(t, 'packages', it.packages.join(', ') || 'none'); if (it.levels) row(t, 'levels', it.levels.join(', ') || '—');
    if (it.lifecycle && Object.keys(it.lifecycle).length) row(t, 'art records', Object.entries(it.lifecycle).map(([k, v]) => `${k} ${v}`).join(', '));
    if (it.notes) row(t, 'notes', it.notes);
    box.append(t);
    if (it.anims && (it.kind === 'cast_actor' || it.kind === 'anim_set')) {
      // animation preview: the server sends one strip per animation; it is stepped here (no full atlas download)
      const pick = document.createElement('select'); for (const a of Object.keys(it.anims)) { const o = document.createElement('option'); o.value = a; o.textContent = `${a} (${it.anims[a]})`; pick.append(o); }
      const view = document.createElement('div'); view.className = 'anim'; let timer = null;
      const play = () => { clearInterval(timer); const a = pick.value, n = it.anims[a], url = `/api/thumb_anim?meta=${encodeURIComponent(it.meta)}${it.actor ? '&actor=' + encodeURIComponent(it.actor) : ''}&anim=${encodeURIComponent(a)}&s=96`;
        view.style.backgroundImage = `url("${url}")`; let i = 0; view.style.backgroundPosition = '0 0'; timer = setInterval(() => { i = (i + 1) % n; view.style.backgroundPosition = `${-i * 96}px 0`; }, 1000 / 8); };
      pick.onchange = play; play(); const r = document.createElement('div'); r.className = 'row'; r.append(pick, view); box.append(r);
      el.stop = () => clearInterval(timer);
    } else if (it.kind === 'character' && it.preview) { const img = document.createElement('img'); img.src = thumb(it); img.style.maxWidth = '100%'; box.append(img); }
    const acts = document.createElement('div'); acts.className = 'row';
    if (placeable(it)) {
      const place = document.createElement('button'); place.textContent = it.kind === 'plate' ? 'Use as room plate' : 'Place at view centre'; place.onclick = () => placeAt(it, null); acts.append(place);
      if (it.kind !== 'plate') { const rep = document.createElement('button'); rep.textContent = 'Replace selected'; rep.onclick = () => replace(it); acts.append(rep); }
    } else if ((it.kind === 'character' || it.kind === 'cast_actor') && !it.placeable_npc) {
      const n = document.createElement('span'); n.className = 'hint'; n.textContent = 'Not placeable: no content/npcs record for this actor (tools/new.py npc …).'; acts.append(n);
    }
    if (it.kind === 'character' || it.kind === 'cast_actor' || it.kind === 'anim_set') { const r = document.createElement('button'); r.textContent = 'Use as scale reference'; r.onclick = () => S.emit('reference', it); acts.append(r); }
    const cp = document.createElement('button'); cp.textContent = 'Copy id'; cp.onclick = () => navigator.clipboard?.writeText(it.id); acts.append(cp);
    box.append(acts);
  }
  // ---------- placing and replacing ----------
  const WALL_ROLES = new Set(['wall', 'wall_decor', 'window', 'mural', 'poster', 'sign', 'wall_fixture', 'wall_fill']);
  function objectFor(it, at) {
    if (it.kind === 'kit_frame') {
      const o = { id: S.uniqueId(it.id), sprite: it.id, atlas: it.atlas, pos: { x: at.x, y: at.y }, solid: false };
      if (WALL_ROLES.has(it.role)) o.layer = 'wall'; if (it.blend) o.blend = it.blend; return ['props', o];
    }
    if (it.kind === 'character' || it.kind === 'cast_actor') return ['npcs', { id: S.uniqueId(it.id), character: it.id, pos: { x: at.x, y: at.y }, facing: 'left', anim: 'idle' }];
    return null;
  }
  function floorClamp(r, y) { return Math.min(Math.max(y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 1); }
  function placeAt(it, world) {
    const r = S.currentRoom(), c = world || S.bridge().viewCenter(), at = { x: S.r2(c.x), y: S.r2(floorClamp(r, c.y)) };
    if (it.kind === 'plate') return usePlate(it);
    const o = objectFor(it, at); if (!o) return S.note('This asset is not placeable.');
    let p; S.edit(() => { (r[o[0]] ||= []).push(o[1]); p = [o[0], r[o[0]].length - 1]; });
    S.select(p); S.note(`Placed ${it.name} as ${o[0] === 'props' ? 'prop' : 'NPC'} "${o[1].id}" at (${at.x}, ${at.y}). Set footprint/solid for collisions.`);
  }
  function usePlate(it) {
    const r = S.currentRoom(), px = it.px || [r.size.w, r.size.h];
    S.edit(() => { const h = S.r2(r.size.w * px[1] / px[0]), bottom = (r.floor?.bottom ?? 340) + 4; r.painted = { ...(r.painted || {}), image: it.image, top: r.painted?.top ?? S.r2(bottom - h), height: r.painted?.height ?? h }; });
    S.note(`Room plate set to ${it.image}. Adjust painted.top/height in Room settings so the floor line matches.`);
  }
  function replace(it) {
    const paths = S.selPaths(); if (!paths.length) return S.note('Select the object to replace first.');
    const r = S.currentRoom(); let n = 0, skipped = 0;
    S.edit(() => { for (const p of paths) { const t = S.typeOf(p), v = S.get(r, p);
      if ((t === 'prop' || t === 'background') && it.kind === 'kit_frame') { v.sprite = it.id; v.atlas = it.atlas; delete v.states; n++; }
      else if (t === 'npc' && (it.kind === 'character' || it.kind === 'cast_actor') && it.placeable_npc) { v.character = it.id; n++; }
      else skipped++; } });
    S.note(`Replaced ${n} object(s) with ${it.name}; position, id, scale, layer, footprint and other fields kept.${skipped ? ` ${skipped} skipped (different kind).` : ''} Check footprints/colliders if the size changed.`);
  }
  S.on('drop', m => { if (!catalog) return; const it = catalog.items.find(x => x.key === m.data); if (!it) return S.note('Dropped data is not a catalog asset.'); if (!placeable(it)) return S.note(`${it.name} can't be placed in a room.`); placeAt(it, m.world); });
  S.assets = { get catalog() { return catalog; }, placeAt, replace, show, find: key => catalog?.items.find(x => x.key === key) };
  S.register({ id: 'assets', title: 'Assets', mount(panel) {
    const bar = document.createElement('div'); bar.className = 'asset-bar';
    const q = document.createElement('input'); q.type = 'search'; q.placeholder = 'Search id, kit, role, tag…'; q.oninput = () => { query = q.value.trim().toLowerCase(); limit = 120; list(); };
    const f = document.createElement('select'); for (const [k, v] of FILTERS) { const o = document.createElement('option'); o.value = k; o.textContent = v; f.append(o); } f.onchange = () => { filter = f.value; limit = 120; list(); };
    bar.append(q, f);
    const chips = document.createElement('div'); chips.className = 'chips';
    for (const [k, v] of CATS) { const b = document.createElement('button'); b.className = 'chip' + (k === cat ? ' on' : ''); b.textContent = v; b.dataset.cat = k; b.onclick = () => { cat = k; limit = 120; for (const c of chips.children) c.classList.toggle('on', c === b); list(); }; chips.append(b); }
    el.count = document.createElement('div'); el.count.className = 'hint';
    el.grid = document.createElement('div'); el.grid.className = 'asset-grid';
    el.detail = document.createElement('div'); el.detail.className = 'detail'; el.detail.textContent = 'Pick an asset to inspect it; drag it into the room or use Place.';
    const help = document.createElement('p'); help.textContent = 'Thumbnails are cached previews; the room always renders the original runtime atlas. Lifecycle badges come from ai_context/registry (read-only).';
    panel.append(bar, chips, el.count, el.grid, el.detail, help);
  } });
  S.on('tab', async id => { if (id !== 'assets' || catalog) return; try { el.count.textContent = 'Loading catalog…'; catalog = await S.api('/api/assets'); for (const it of catalog.items) if (it.kind === 'kit_frame') { Object.assign(it, catalog.kits[it.kit]); it.logical = [Math.round(it.px[0] / it.res * 10) / 10, Math.round(it.px[1] / it.res * 10) / 10]; it.anchor = 'bottom-centre (pos = feet / base)'; } list(); } catch (e) { el.count.textContent = e.message; } });
  S.on('level', () => { if (catalog && filter === 'level') list(); });
})();
