'use strict';
// Cinematic Director (Shadows 2D Studio; Infrastructure Phase 5; design/rules/cinematics.md "Event scripting and timelines").
// Authors cinematic timelines, staging markers and clips, and previews them with the ENGINE's own cinematic runtime in
// the stage preview (bridge.js cine*). Every reading of the data goes through tools/cinefx.py on the server
// (/api/cine/compile: the build's compiler and the validator), so the editor never keeps its own interpretation of the
// format. Preview runs in preview mode: persistent effects and the outcome are listed, never applied. Saves are atomic and
// revision-checked; undo/redo cover every edit; patches (shadows2d.cinematic_patch/1) are previewed before they apply.
(() => {
  const S = window.Studio;
  const W = {};   // test hook: window.Studio.cinematics
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const btn = (t, fn, title) => { const b = $('button', { textContent: t, title: title || t }); b.onclick = fn; return b; };
  const copy = o => JSON.parse(JSON.stringify(o));
  const r2 = n => Math.round(n * 100) / 100;
  const SNAP = 0.05, ROW = 22, HEAD = 78, RULER = 18;
  let V = null, list = [], cur = null, el = {}, sel = null, clipboard = null, past = [], future = [], compileT = 0, pollT = 0;
  const view = { zoom: 60, scroll: 0, hidden: {}, locked: {}, staging: true, auto: true, playhead: 0 };

  // ---------------------------------------------------------------- data
  const tl = () => cur && cur.doc.timeline;
  const tracks = () => (tl() && tl().tracks) || [];
  const allClips = () => tracks().flatMap(t => (t.clips || []).map(c => ({ t, c })));
  const findClip = id => allClips().find(x => x.c.id === id);
  const stepOf = c => { const k = Object.keys(c.step || {})[0]; return [k, k ? c.step[k] : null]; };
  const sched = id => (cur && cur.schedule[id]) || null;
  const uid = base => { const ids = new Set(allClips().map(x => x.c.id)); let i = 1, s = base; while (ids.has(s)) s = base + '_' + (++i); return s; };

  function edit(fn, what) {   // one undoable change, then recompile through the server
    const before = JSON.stringify(cur.doc);
    try { fn(); } catch (e) { cur.doc = JSON.parse(before); note(e.message); return false; }
    if (JSON.stringify(cur.doc) === before) return false;
    past.push(before); if (past.length > 200) past.shift(); future = [];
    note(what || 'edited'); scheduleCompile(); draw(); inspect(); return true;
  }
  W.undo = () => { if (!past.length) return; future.push(JSON.stringify(cur.doc)); cur.doc = JSON.parse(past.pop()); scheduleCompile(); draw(); inspect(); };
  W.redo = () => { if (!future.length) return; past.push(JSON.stringify(cur.doc)); cur.doc = JSON.parse(future.pop()); scheduleCompile(); draw(); inspect(); };
  const dirty = () => cur && JSON.stringify(cur.doc) !== cur.saved;
  const note = s => { if (el.status) el.status.textContent = s; };

  function scheduleCompile() { clearTimeout(compileT); compileT = setTimeout(compile, 150); }
  async function compile() {
    if (!cur) return null;
    const c0 = cur, r = await S.post('/api/cine/compile', { id: cur.id, document: cur.doc });
    if (cur !== c0) return r;   // another cinematic opened while compiling: never stage the old schedule on the new one
    Object.assign(cur, { compiled: r.compiled, schedule: r.schedule || {}, markers: r.markers || {}, segments: r.segments || [], findings: r.findings || [] });
    findings(); stage(); draw(); return r;
  }

  // ---------------------------------------------------------------- loading
  async function open(id) {
    if (dirty() && !confirm('Discard unsaved cinematic changes?')) { el.pick.value = cur.id; return; }
    const d = await S.api('/api/cine/get?id=' + encodeURIComponent(id));
    cur = { id, ...d, saved: JSON.stringify(d.document), doc: d.document };
    past = []; future = []; sel = null; view.playhead = 0; view.scroll = 0; el.pick.value = id;
    // stage: the cinematic's own level and room in the live preview
    if (S.path !== d.level_path) { const L = document.getElementById('level'); L.value = d.level_path; L.onchange(); await waitFor(() => S.path === d.level_path && S.doc); }
    await waitFor(() => { try { return S.bridge() && S.bridge().source; } catch (e) { return false; } });   // the preview may be reloading (hot reload)
    if (S.doc.rooms.some(r => r.id === d.document.room)) S.switchRoom(d.document.room);
    el.info.textContent = `${d.path} · level ${d.level} · room ${d.document.room} · ${d.document.timeline ? 'timeline' : d.document.template ? 'template ' + d.document.template : 'steps'}`;
    findings(); stage(); actorsPanel(); markersPanel(); trackControls(); inspect(); draw(); W.ready = true; note('opened ' + id);
  }
  const waitFor = async (pred, max = 15000) => { const t0 = Date.now(); while (!pred() && Date.now() - t0 < max) await new Promise(r => setTimeout(r, 50)); return pred(); };

  // ---------------------------------------------------------------- staging overlay (markers, paths, shots, draw order)
  function stage() {
    const b = S.bridge(); if (!b || !cur) return;
    if (!view.staging) { b.stage = null; if (!b.playing) b.redraw(); return; }
    const J = cur.compiled || {}, paths = {}, shots = [], start = {};
    for (const n of (cur.room && cur.room.npcs) || []) start[n.id] = { x: n.x, y: n.y };
    const actorRef = k => { const a = (J.actors || {})[k]; return a ? (a.ref === 'hero' ? 'hero' : a.npc) : k; };
    const walk = steps => { for (const st of steps || []) { const [k, v] = [Object.keys(st)[0], Object.values(st)[0]];
      if (k === 'parallel') v.forEach(walk); else if (k === 'sequence') walk(v); else if (k === 'branch') { walk(v.then); walk(v.else); }
      else if (['walk', 'move', 'place'].includes(k) && v && v.x != null) { const r = v.actor; (paths[r] ||= (start[actorRef(r)] ? [start[actorRef(r)]] : [])).push({ x: v.x, y: v.y ?? (paths[r] && paths[r].at(-1) || {}).y }); }
      else if (k === 'path' && v) { const r = v.actor; (paths[r] ||= []).push(...(v.points || []).map(([x, y]) => ({ x, y }))); }
      else if (k === 'shot' && v) shots.push({ ...v, label: 'shot' }); } };
    walk(J.intro); walk(J.outro); for (const c of Object.values(J.cues || {})) walk(c);
    const selShot = sel && stepOf(findClip(sel)?.c || {})[0] === 'shot' ? findClip(sel).c.step.shot : null;
    b.stage = { markers: copy(cur.doc.markers || {}), paths: Object.values(paths), shots: shots.map(s => ({ ...s, sel: selShot && s.x === selShot.x && s.y === selShot.y })),
      actors: Object.values(J.actors || {}).map(a => a.npc).filter(Boolean), drag: null, sel: view.marker || null };
    if (!b.playing) b.redraw();
  }
  S.on('stage', m => {   // drag a staging marker in the live room (bridge.js posts world coordinates in level units)
    if (!cur || !m.marker) return;
    view.marker = m.marker;
    if (m.phase === 'pointerdown') { view.dragFrom = JSON.stringify(cur.doc); return; }
    const mk = (cur.doc.markers || {})[m.marker]; if (!mk || mk.rel) return;
    mk.x = r2(m.world.x); mk.y = r2(m.world.y);
    if (m.phase === 'pointerup' || m.phase === 'pointercancel') {
      if (view.dragFrom && view.dragFrom !== JSON.stringify(cur.doc)) { past.push(view.dragFrom); future = []; scheduleCompile(); note('moved marker ' + m.marker); }
      view.dragFrom = null; markersPanel();
    }
    const b = S.bridge(); if (b.stage && b.stage.markers[m.marker]) Object.assign(b.stage.markers[m.marker], { x: mk.x, y: mk.y });
    if (!b.playing) b.redraw();
  });

  // ---------------------------------------------------------------- timeline view
  function layout() {
    const vis = tracks().filter(t => !view.hidden[t.id]);
    return { vis, h: RULER + vis.length * ROW + 4 };
  }
  const tx = s => HEAD + (s - view.scroll) * view.zoom;
  const ts = x => (x - HEAD) / view.zoom + view.scroll;
  function draw() {
    const cv = el.cv; if (!cv) return;
    const { vis, h } = layout(), g = cv.getContext('2d'), w = cv.clientWidth || 420;
    if (cv.width !== w) cv.width = w; cv.height = Math.max(h, 60); g.clearRect(0, 0, cv.width, cv.height);
    g.font = '11px system-ui'; g.fillStyle = '#0d1219'; g.fillRect(0, 0, cv.width, cv.height);
    if (!cur || !tl()) { g.fillStyle = '#7f93a8'; g.fillText(cur ? 'Steps format: edit as JSON below, or Convert to timeline.' : 'Pick a cinematic.', 8, 30); return; }
    // ruler + timeline markers + sync windows
    g.fillStyle = '#1b2632'; g.fillRect(0, 0, cv.width, RULER); g.fillStyle = '#7f93a8';
    const stepS = view.zoom > 80 ? 0.5 : view.zoom > 30 ? 1 : 5;
    for (let s = Math.ceil(view.scroll / stepS) * stepS; tx(s) < cv.width; s += stepS) { g.fillRect(tx(s), RULER - 5, 1, 5); g.fillText(r2(s) + 's', tx(s) + 2, 11); }
    for (const [n, t] of Object.entries(tl().markers || {})) { g.fillStyle = '#ff9ad5'; g.beginPath(); g.moveTo(tx(t) - 4, 0); g.lineTo(tx(t) + 4, 0); g.lineTo(tx(t), 7); g.fill(); g.fillText(n, tx(t) + 4, RULER + 9); }
    vis.forEach((t, i) => { g.fillStyle = i % 2 ? '#121a23' : '#0f161e'; g.fillRect(0, RULER + i * ROW, cv.width, ROW); });
    g.save(); g.beginPath(); g.rect(HEAD, 0, cv.width - HEAD, cv.height); g.clip();   // clips scroll under the fixed track headers
    vis.forEach((t, i) => {
      const y = RULER + i * ROW;
      for (const c of t.clips || []) {
        const s = sched(c.id) || { start: typeof c.at === 'number' ? c.at : 0, end: (typeof c.at === 'number' ? c.at : 0) + (c.dur || 0) };
        const x0 = tx(s.start), x1 = Math.max(x0 + 6, tx(s.end)), [k] = stepOf(c);
        const sync = s.sync === 'dialogue', bar = s.sync === 'barrier';
        if (bar) { g.fillStyle = '#ffd77a'; g.fillRect(x0 - 1, RULER, 2, h - RULER); g.fillText('⧗ ' + c.id, x0 + 3, y + 14); continue; }
        g.fillStyle = sync ? '#7a4b1c' : s.variable ? '#2f4b63' : c.if ? '#3b2f63' : '#2f5d63'; g.fillRect(x0, y + 3, x1 - x0, ROW - 6);
        if (c.id === sel) { g.strokeStyle = '#fff389'; g.lineWidth = 2; g.strokeRect(x0, y + 3, x1 - x0, ROW - 6); g.lineWidth = 1; }
        g.save(); g.beginPath(); g.rect(x0, y, x1 - x0, ROW); g.clip(); g.fillStyle = '#dae5ef'; g.fillText((sync ? '⏸ ' : '') + (c.if ? '? ' : '') + k + ' ' + c.id, x0 + 3, y + 14); g.restore();
        if (s.revert_at != null) { g.fillStyle = '#8be2da'; g.fillRect(tx(s.revert_at) - 1, y + 3, 2, ROW - 6); }
        if (typeof c.at === 'object') { g.fillStyle = '#ffd77a'; g.fillText('↳', x0 - 9, y + 14); }
      }
    });
    g.fillStyle = '#ff5c5c'; g.fillRect(tx(view.playhead), 0, 2, h);
    g.restore();
    g.fillStyle = '#16202b'; g.fillRect(0, RULER, HEAD - 2, h - RULER);
    vis.forEach((t, i) => { const y = RULER + i * ROW; g.fillStyle = view.locked[t.id] ? '#5b6b7b' : '#a6b6c7'; g.save(); g.beginPath(); g.rect(0, y, HEAD - 4, ROW); g.clip();
      g.fillText((view.locked[t.id] ? '🔒' : '') + t.id, 4, y + 10); g.fillStyle = '#6b7f93'; g.font = '9px system-ui'; g.fillText(t.kind, 4, y + 19); g.font = '11px system-ui'; g.restore(); });
  }
  function hit(x, y) {
    const { vis } = layout(), i = Math.floor((y - RULER) / ROW), t = vis[i]; if (!t || y < RULER) return null;
    for (const c of [...(t.clips || [])].reverse()) { const s = sched(c.id); if (!s) continue; const x0 = tx(s.start), x1 = Math.max(x0 + 6, tx(s.end));
      if (x >= x0 - 3 && x <= x1 + 3) return { t, c, edge: x > x1 - 6 && !s.sync }; }
    return { t, c: null };
  }
  function pointer(cv) {
    let drag = null;
    cv.onpointerdown = e => {
      if (!tl()) return;
      const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      if (y < RULER) { W.seek(Math.max(0, ts(x))); return; }
      const h = hit(x, y); sel = h && h.c ? h.c.id : null; inspect(); stage(); draw();
      if (!h || !h.c || view.locked[h.t.id]) return;
      cv.setPointerCapture(e.pointerId);
      drag = { id: h.c.id, edge: h.edge, x0: x, before: JSON.stringify(cur.doc), at0: h.c.at, dur0: h.c.dur ?? ((sched(h.c.id) || {}).end - (sched(h.c.id) || {}).start) };
    };
    cv.onpointermove = e => {
      if (!drag) return; const r = cv.getBoundingClientRect(), dx = (e.clientX - r.left - drag.x0) / view.zoom, c = findClip(drag.id).c;
      const snap = v => Math.max(0, Math.round(v / SNAP) * SNAP);
      if (drag.edge) c.dur = r2(Math.max(SNAP, snap(drag.dur0 + dx)));
      else if (typeof drag.at0 === 'number') c.at = r2(snap(drag.at0 + dx));
      else if (drag.at0 && typeof drag.at0 === 'object') c.at = { ...drag.at0, offset: r2(snap((drag.at0.offset || 0) + dx)) };
      if (cur.schedule[drag.id]) { const s = cur.schedule[drag.id], len = s.end - s.start; if (!drag.edge && typeof c.at === 'number') { s.start = c.at; s.end = c.at + len; } else if (drag.edge) s.end = s.start + c.dur; }
      draw();
    };
    cv.onpointerup = () => { if (!drag) return; const b = drag.before; drag = null; if (b !== JSON.stringify(cur.doc)) { past.push(b); future = []; scheduleCompile(); inspect(); note('moved clip'); } };
    cv.onwheel = e => { if (!e.ctrlKey && !e.altKey) { view.scroll = Math.max(0, view.scroll + e.deltaY / view.zoom / 2); draw(); e.preventDefault(); return; }
      e.preventDefault(); view.zoom = Math.min(400, Math.max(8, view.zoom * (e.deltaY < 0 ? 1.15 : 1 / 1.15))); el.zoom.value = view.zoom; draw(); };
    cv.ondblclick = e => { const r = cv.getBoundingClientRect(); if (e.clientY - r.top >= RULER) return; const n = prompt('Timeline marker name'); if (!n) return;
      edit(() => { (tl().markers ||= {})[n] = r2(Math.round(ts(e.clientX - r.left) / SNAP) * SNAP); }, 'marker ' + n); };
  }

  // ---------------------------------------------------------------- inspector (clip, step params, dialogue node)
  const V_steps = () => V.steps;
  function paramField(k, name, d, v, set) {
    const A = cur.actors || {}, actorKeys = Object.keys(cur.doc.actors || {}), act = (cur.doc.actors || {})[v.actor] ? A[v.actor] || {} : {};
    const choices = d.type === 'actor' ? actorKeys : d.type === 'marker' ? Object.keys(cur.markers || cur.doc.markers || {}) : d.type === 'dir' ? ['left', 'right']
      : name === 'action' ? act.actions || [] : name === 'pose' ? Object.keys(cur.doc.poses || {}) : name === 'costume' ? act.costumes || []
      : name === 'attachment' ? cur.attachments || [] : name === 'cue' ? cur.cues || [] : k === 'paired' && name === 'id' ? cur.paired || []
      : (k === 'prop' || k === 'prop_frame') && name === 'id' ? (cur.room || {}).props || [] : k === 'light' && name === 'id' ? (cur.room || {}).lights || []
      : (name === 'node' || name === 'until') ? Object.keys((cur.dialogue || {}).nodes || {}) : k === 'expression' && name === 'expression' ? ((A[Object.keys(A).find(a => A[a].character === v.character)] || {}).portraits || []) : null;
    const lab = $('label', { textContent: name + (d.req ? ' *' : '') + ' ' });
    let inp;
    if (d.type === 'bool') { inp = $('input', { type: 'checkbox', checked: !!v[name] }); inp.onchange = () => set(name, inp.checked || undefined); }
    else if (choices) { inp = $('select'); opt(inp, [['', '—'], ...choices.map(c => [c, c])], v[name] ?? ''); inp.onchange = () => set(name, inp.value === '' ? undefined : inp.value); }
    else if (d.type === 'number' || d.type === 'integer') { inp = $('input', { type: 'number', step: 'any', value: v[name] ?? '' }); inp.onchange = () => set(name, inp.value === '' ? undefined : +inp.value); }
    else if (d.type === 'string' || d.type === 'id') { inp = $('input', { value: v[name] ?? '' }); inp.onchange = () => set(name, inp.value || undefined); }
    else { inp = $('input', { value: v[name] === undefined ? '' : JSON.stringify(v[name]), placeholder: 'JSON' }); inp.onchange = () => { try { set(name, inp.value === '' ? undefined : JSON.parse(inp.value)); } catch (e) { note('JSON: ' + e.message); } }; }
    inp.dataset.param = name; lab.append(inp); return lab;
  }
  function inspect() {
    const box = el.insp; if (!box) return; box.replaceChildren();
    if (!cur) return;
    const x = sel && findClip(sel);
    if (!x) { box.append($('p', { className: 'hint', textContent: tl() ? 'Select a clip, or add one at the playhead.' : 'Steps-format cinematic (see JSON below).' })); return; }
    const { t, c } = x, [k, v0] = stepOf(c), spec = V_steps()[k] || { params: {} }, s = sched(c.id) || {};
    const setClip = (f, val) => edit(() => { if (val === undefined || val === null || val === '') delete c[f]; else c[f] = val; }, `clip ${c.id}.${f}`);
    box.append($('div', { className: 'detail' }, $('b', { textContent: `${k} · ${c.id}` }), $('div', { className: 'hint', textContent: spec.doc || '' }),
      $('div', { className: 'hint', textContent: `track ${t.id} · ${s.start ?? '?'}–${s.end ?? '?'} s${s.variable ? ' · variable length' : ''}${s.sync ? ' · sync point (' + s.sync + ')' : ''}${s.revert_at != null ? ' · reverts at ' + s.revert_at + ' s' : ''}` })));
    const f = $('div', { className: 'form' });
    const atIn = $('input', { value: typeof c.at === 'number' ? c.at : JSON.stringify(c.at ?? 0) }); atIn.onchange = () => { let v = atIn.value; try { v = isNaN(+v) ? JSON.parse(v) : +v; } catch (e) { return note('at: seconds, {"after": clip} or {"marker": name}'); } setClip('at', v); };
    const durIn = $('input', { type: 'number', step: 'any', value: c.dur ?? '' }); durIn.onchange = () => setClip('dur', durIn.value === '' ? undefined : +durIn.value);
    const ifIn = $('input', { value: c.if ? JSON.stringify(c.if) : '', placeholder: '{"flag": "..."}' }); ifIn.onchange = () => { try { setClip('if', ifIn.value ? JSON.parse(ifIn.value) : undefined); } catch (e) { note('if: ' + e.message); } };
    const untilIn = $('select'); opt(untilIn, [['', '—'], ['end', 'end of cinematic'], ...allClips().filter(y => stepOf(y.c)[0] === 'dialogue').map(y => [y.c.id, 'dialogue ' + y.c.id])], c.until ?? ''); untilIn.onchange = () => setClip('until', untilIn.value || undefined);
    const revIn = $('input', { type: 'checkbox', checked: !!c.revert }); revIn.onchange = () => setClip('revert', revIn.checked || undefined);
    f.append($('div', { className: 'two' }, $('label', { textContent: 'at ' }, atIn), $('label', { textContent: 'dur ' }, durIn)),
      $('label', { textContent: 'if (condition) ' }, ifIn), $('div', { className: 'two' }, $('label', { textContent: 'hold until ' }, untilIn), $('label', { textContent: ' revert after dur ' }, revIn)));
    // step parameters from the vocabulary
    const set = (name, val) => edit(() => { const st = c.step[k]; if (spec.params._) { c.step[k] = val; return; } if (val === undefined) delete st[name]; else st[name] = val; }, `${c.id}.${name}`);
    if (spec.params._) f.append(paramField(k, '_', spec.params._, { _: v0 }, (n, val) => set('_', val)));
    else for (const [name, d] of Object.entries(spec.params)) f.append(paramField(k, name, d, v0 || {}, set));
    box.append(f);
    if (k === 'action' && v0 && v0.action) {   // the Animation Workbench shows this action as the engine resolves it
      const ch = ((cur.actors || {})[v0.actor] || {}).character;
      box.append($('div', { className: 'row' }, btn('Preview in Animation Workbench', () => S.animation && S.animation.show && S.animation.show(ch, v0.action)), $('span', { className: 'hint', textContent: ch ? `${ch}: ${(cur.actors[v0.actor].actions || []).length} actions resolve` : '' })));
    }
    if (k === 'dialogue') box.append(dialogueInspector(v0 || {}));
  }
  // lightweight dialogue-node inspector (the full graph editor is a later phase)
  function dialogueInspector(v) {
    const N = (cur.dialogue || {}).nodes || {}, out = $('div', { className: 'detail' }, $('b', { textContent: 'Dialogue ' + ((cur.dialogue || {}).id || '(set the cinematic\'s dialogue)') }));
    let n = v.node || Object.keys(N)[0], seen = new Set(), guard = 0;
    while (n && N[n] && !seen.has(n) && guard++ < 12) {
      seen.add(n); const nd = N[n];
      out.append($('div', { className: 'hint', textContent: `${n === v.until ? '⏹ (until) ' : ''}${n} — ${nd.speaker || ''}` }),
        ...nd.lines.map(l => $('div', { textContent: '  ' + l, style: 'font-size:12px;margin-left:8px' })),
        ...(nd.choices || []).map(ch => $('div', { textContent: `  ▸ ${ch.text} → ${ch.next}${ch.if ? ' (if)' : ''}`, style: 'font-size:12px;margin-left:8px;color:#8be2da' })));
      if (n === v.until) break;
      n = nd.next || ((nd.choices || [])[0] || {}).next;
    }
    out.append($('div', { className: 'hint', textContent: 'Lines advance only on player input; the timeline waits here. Stage single lines with cues ("node#N") in the JSON.' }));
    return out;
  }

  // ---------------------------------------------------------------- panels: actors, markers, tracks, findings
  function actorsPanel() {
    const box = el.actors; box.replaceChildren(); if (!cur) return;
    for (const [k, a] of Object.entries(cur.doc.actors || {})) {
      const info = (cur.actors || {})[k] || {};
      box.append($('div', { className: 'row' }, $('code', { textContent: k }), $('span', { className: 'hint', textContent: `${a.ref === 'hero' ? 'hero' : 'npc ' + a.npc} · ${info.character || '?'} · ${(info.costumes || []).length} costumes · ${(info.portraits || []).length} portraits` }),
        btn('×', () => edit(() => { delete cur.doc.actors[k]; }, 'removed actor ' + k), 'Remove actor')));
    }
    const npcSel = $('select'); opt(npcSel, [['', 'add NPC actor…'], ...((cur.room || {}).npcs || []).map(n => [n.id, n.id])]);
    npcSel.onchange = () => { const n = npcSel.value; if (!n) return; edit(() => { (cur.doc.actors ||= {})[n] = { ref: 'npc', npc: n }; }, 'actor ' + n); actorsPanel(); };
    box.append(npcSel);
  }
  function markersPanel() {
    const box = el.markers; box.replaceChildren(); if (!cur) return;
    for (const [n, m] of Object.entries(cur.doc.markers || {})) {
      const num = (f, step) => { const i = $('input', { type: 'number', step: step || 'any', value: m[f] ?? '', style: 'width:64px' }); i.onchange = () => edit(() => { if (i.value === '') delete m[f]; else m[f] = +i.value; }, `marker ${n}.${f}`); return i; };
      const face = $('select'); opt(face, [['', '—'], ['left', 'left'], ['right', 'right']], m.face || ''); face.onchange = () => edit(() => { if (face.value) m.face = face.value; else delete m.face; }, 'marker face');
      box.append($('div', { className: 'row' }, $('code', { textContent: n }), m.rel ? $('span', { className: 'hint', textContent: `rel ${m.rel} +${m.dx || 0},${m.dy || 0}` }) : null,
        'x', num('x'), 'y', num('y'), 'h', num('h'), face, btn('×', () => edit(() => { delete cur.doc.markers[n]; }, 'removed marker ' + n), 'Delete marker')));
    }
    box.append($('div', { className: 'row' }, btn('+ Marker at view centre', () => { const n = prompt('Marker name (snake_case)'); if (!n) return; const c = S.bridge().viewCenter();
      edit(() => { (cur.doc.markers ||= {})[n] = { x: r2(c.x), y: r2(c.y) }; }, 'marker ' + n); markersPanel(); }),
      (() => { const a = $('select'); opt(a, [['', 'apply staging arrangement…'], ...Object.entries(W.staging || {}).map(([k, v]) => [k, v.title])]);
        a.onchange = () => { const id = a.value; if (!id) return; const A = W.staging[id], at = S.bridge().viewCenter(), roles = {}, actors = Object.keys(cur.doc.actors || {});
          Object.keys(A.roles).forEach((r, i) => { if (actors[i]) roles[r] = actors[i]; });
          edit(() => { (cur.doc.staging ||= []).push({ arrangement: id, at: { x: r2(at.x), y: r2(at.y) }, roles, place: false }); }, 'staging ' + id); a.value = ''; };
        return a; })()));
  }
  function trackControls() {
    const box = el.tracks; box.replaceChildren(); if (!cur || !tl()) return;
    for (const t of tracks()) box.append($('label', { className: 'row' },
      (() => { const c = $('input', { type: 'checkbox', checked: !view.hidden[t.id], title: 'visible' }); c.onchange = () => { view.hidden[t.id] = !c.checked; draw(); }; return c; })(),
      (() => { const c = $('input', { type: 'checkbox', checked: !!view.locked[t.id], title: 'locked' }); c.onchange = () => { view.locked[t.id] = c.checked; draw(); }; return c; })(),
      $('span', { textContent: `${t.id} (${t.kind}) 🔒` })));
    const kind = $('select'); opt(kind, Object.keys(V.track_kinds).map(k => [k, k]));
    box.append($('div', { className: 'row' }, kind, btn('+ Track', () => { const id = prompt('Track id', kind.value); if (!id) return; edit(() => tl().tracks.push({ id, kind: kind.value, clips: [] }), 'track ' + id); trackControls(); addClipChoices(); })));
    addClipChoices();
  }
  function addClipChoices() {
    if (!el.addTrack) return; opt(el.addTrack, tracks().map(t => [t.id, t.id]));
    const t = tracks().find(x => x.id === el.addTrack.value) || tracks()[0], K = t && V.track_kinds[t.kind];
    const ok = Object.entries(V.steps).filter(([k, s]) => s.runner.includes('cinematic') && (!K || (K.steps ? K.steps.includes(k) : (K.categories.includes(s.category) || s.category === 'flow' || (t.kind === 'dialogue' && k === 'dialogue')))));
    opt(el.addStep, ok.map(([k, s]) => [k, k + (s.support === 'no_backend' ? ' (logged only)' : '')]));
  }
  function defaultStep(k) {
    const spec = V.steps[k], v = {}, actors = Object.keys(cur.doc.actors || {}), c = S.bridge().viewCenter();
    if (spec.params._) return { [k]: spec.params._.type === 'number' ? 1 : spec.params._.type === 'bool' ? true : spec.params._.type === 'steps' ? [] : spec.params._.type === 'lanes' ? [[], []] : '' };
    for (const [n, d] of Object.entries(spec.params)) if (d.req) v[n] = d.type === 'actor' ? actors[0] : d.type === 'number' ? (n === 'x' ? r2(c.x) : n === 'y' ? r2(c.y) : 1) : d.type === 'bool' ? true : d.type === 'cond' ? { flag: '' } : d.type === 'marker' ? Object.keys(cur.doc.markers || {})[0] : d.type === 'points' ? [[r2(c.x), r2(c.y)]] : d.type === 'point' ? { x: r2(c.x), y: r2(c.y) } : n === 'node' ? Object.keys((cur.dialogue || {}).nodes || {})[0] : '';
    if (k === 'shot' || k === 'focus' || k === 'focus_between') v.zoom = v.zoom ?? 2;
    return { [k]: v };
  }
  W.addClip = (trackId, k, at) => {
    const t = tracks().find(x => x.id === trackId); if (!t) return null;
    if (view.locked[t.id]) { note('track is locked'); return null; }
    const id = uid(k);
    edit(() => { (t.clips ||= []).push({ id, at: r2(at ?? view.playhead), ...(k === 'dialogue' ? { dur: 2 } : {}), step: defaultStep(k) }); }, 'added ' + id);
    sel = id; inspect(); return id;
  };
  function findings() {
    const box = el.find; if (!box) return; box.replaceChildren();
    const F = (cur && cur.findings) || [];
    if (!F.length) box.append($('div', { textContent: cur ? '✓ no findings' : '' }));
    for (const f of F) box.append($('div', { className: f.severity, textContent: `${f.severity === 'error' ? '✖' : '⚠'} [${f.code}]${f.heuristic ? ' (heuristic)' : ''} ${f.msg}` }));
  }

  // ---------------------------------------------------------------- playback (engine runtime, preview mode)
  function timelineTime(st) {   // runtime clock -> timeline time through the '@seg<i>' markers the preview compile adds
    const segs = cur.segments || []; if (!segs.length) return st.clock || 0;
    let i = -1; segs.forEach((s, j) => { if (s.marker in (st.marks || {})) i = j; });
    if (i < 0) return 0;
    const s = segs[i], next = segs[i + 1], syncClip = next && next.after && sched(next.after);
    let t = s.t + (st.clock - st.marks[s.marker]);
    if (syncClip && syncClip.sync === 'dialogue') t = Math.min(t, syncClip.start); else if (next) t = Math.min(t, next.t);
    return t;
  }
  function poll() {
    cancelAnimationFrame(pollT);
    const tick = () => { if (!cur) return; const st = S.bridge().cineState(); W.state = st;
      if (tl()) view.playhead = st.running ? timelineTime(st) : view.playhead;
      el.clock.textContent = `${st.running ? (st.playing ? '▶' : '⏸') : '■'} clock ${(st.clock ?? 0).toFixed(2)} s · timeline ${view.playhead.toFixed(2)} s${st.talk ? ' · waiting for dialogue' : ''}${st.line ? ' · "' + st.line.s.slice(0, 40) + '"' : ''}`;
      el.supp.textContent = st.suppressed.length ? 'Preview skipped (persistent / outcome): ' + st.suppressed.map(e => Object.keys(e)[0]).join(', ') : '';
      const d = st.diag.filter(x => x.code !== 'audio_no_backend' || true).slice(-6); el.diag.textContent = d.length ? 'Runtime: ' + d.map(x => x.code + (x.pose ? ' ' + x.pose : x.action ? ' ' + x.action : x.step ? ' ' + x.step : '')).join(' · ') : '';
      draw(); if (st.running) pollT = requestAnimationFrame(tick); };
    pollT = requestAnimationFrame(tick);
  }
  W.play = async (paused) => { await compile(); const st = S.bridge().cinePlay(cur.id, await previewData(), { auto: view.auto, paused }); poll(); return st; };
  W.pause = () => { const st = S.bridge().cinePause(S.bridge().playing); poll(); return st; };
  W.stop = () => { const st = S.bridge().cineStop(); view.playhead = 0; poll(); stage(); return st; };
  W.frame = n => { const st = S.bridge().cineStepFrames(n || 1); poll(); return st; };
  async function previewData() { return (await S.post('/api/cine/compile', { id: cur.id, document: cur.doc })).compiled; }
  W.seek = async target => {   // deterministic: restart + fixed-step simulation to the segment start, then the remaining time
    const J = await previewData();
    let r;
    if (typeof target === 'string') r = S.bridge().cineSeekTo(cur.id, J, target, {});
    else { const segs = cur.segments || []; let i = 0; segs.forEach((s, j) => { if (s.t <= target + 1e-6) i = j; });
      const s = segs[i]; r = s ? S.bridge().cineSeekTo(cur.id, J, s.marker, { extra: Math.max(0, target - s.t) }) : S.bridge().cineSeekTo(cur.id, J, target, {});
      view.playhead = target; }
    poll(); return r;
  };

  // ---------------------------------------------------------------- save, export, patches, conversion
  W.save = async () => {
    try { const r = await S.post('/api/cine/save', { id: cur.id, document: cur.doc, revision: cur.revision });
      cur.revision = r.revision; cur.saved = JSON.stringify(cur.doc); cur.findings = r.findings; findings(); note('saved ' + cur.id); return r; }
    catch (e) { note('Not saved: ' + e.message); return { error: e.message }; }
  };
  W.godot = async () => { if (!cur) return; if (JSON.stringify(cur.doc) !== cur.saved) { const r = await W.save(); if (!r || r.error) return; }
    return S.godot({ cinematic: cur.id }); };
  W.exportContext = async () => {
    let annotated = null; try { annotated = await lightShot(S.bridge().annotate()); } catch (e) { /* no screenshot */ }
    const r = await fetch('/api/cine/context', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Editor-Token': S.token }, body: JSON.stringify({ id: cur.id, annotated }) });
    if (!r.ok) { note('Export failed: ' + (await r.json()).error); return null; }
    const blob = await r.blob(), a = $('a', { href: URL.createObjectURL(blob), download: cur.id + '__cinematic_context.zip' }); a.click(); note('exported context package'); return blob.size;
  };
  // the context screenshot is a reference image for ChatGPT, not game art: logical 960 px wide, JPEG (game artwork is untouched)
  const lightShot = url => new Promise(res => { const im = new Image(); im.onload = () => { const w = Math.min(960, im.width), c = $('canvas', { width: w, height: Math.round(im.height * w / im.width) });
    c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); res(c.toDataURL('image/jpeg', 0.85)); }; im.onerror = () => res(null); im.src = url; });
  W.checkPatch = async patch => { const r = await S.post('/api/cine/patch', { patch, document: cur.doc, revision: cur.revision }); W.lastPatch = r; return r; };
  W.applyPatch = async patch => {
    try { const r = await W.checkPatch(patch);
      el.patchOut.textContent = r.changes.map(c => JSON.stringify(c)).join('\n') + (r.findings.length ? '\n' + r.findings.map(f => `${f.severity}: [${f.code}] ${f.msg}`).join('\n') : '');
      if (!r.ok) { note('Patch has errors: not applied'); return r; }
      edit(() => { cur.doc = r.document; }, `patch applied (${r.changes.length} change(s)); review, then Save`); markersPanel(); actorsPanel(); trackControls(); return r; }
    catch (e) { el.patchOut.textContent = e.message; note('Patch rejected: ' + e.message); return { error: e.message }; }
  };
  const BLOCK = { wait: v => v, hold: v => v, move: v => v.t || 0, shot: v => v.wait ? v.move || 0 : 0, fade: v => v.wait ? v.duration || 0 : 0 };
  W.convert = () => {   // steps-format intro -> one sequential track: same order, same holds (variable steps keep their place)
    if (tl() || !cur.doc.intro) return false;
    edit(() => { let t = 0; const clips = cur.doc.intro.map((st, i) => { const k = Object.keys(st)[0], v = st[k], c = { id: 'c' + (i + 1) + '_' + k, at: r2(t), step: st };
      const b = BLOCK[k] ? BLOCK[k](v) : ['walk', 'path', 'action', 'paired', 'wait_until', 'dialogue', 'parallel', 'sequence', 'branch'].includes(k) ? null : 0;
      if (b === null) { c.dur = 1; t += 1; } else t += b; return c; });
      cur.doc.timeline = { tracks: [{ id: 'sequence', kind: 'gameplay', clips }], markers: {} }; delete cur.doc.intro; }, 'converted to a timeline (one sequential track)');
    trackControls(); return true;
  };
  W.newCinematic = async () => {
    const id = prompt('New cinematic id (snake_case)'); if (!id) return; const room = prompt('Room id', S.doc && document.getElementById('room').value); if (!room) return;
    try { await S.post('/api/cine/new', { level: S.doc.id, id, room, title: id }); await refreshList(); el.pick.value = id; await open(id); } catch (e) { note(e.message); }
  };
  async function refreshList() { const r = await S.api('/api/cine/list'); list = r.cinematics; V = r.vocabulary; W.templates = r.templates; W.staging = r.staging;
    opt(el.pick, [['', 'choose a cinematic…'], ...list.map(c => [c.id, `${c.id} (${c.level} · ${c.format})`])], cur && cur.id); }

  // ---------------------------------------------------------------- clip clipboard and keyboard
  W.copyClip = () => { const x = sel && findClip(sel); if (x) { clipboard = copy(x.c); note('copied ' + x.c.id); } };
  W.pasteClip = () => { if (!clipboard) return; const t = (sel && findClip(sel)?.t) || tracks()[0]; if (!t) return; const c = copy(clipboard); c.id = uid(clipboard.id); c.at = r2(view.playhead);
    edit(() => t.clips.push(c), 'pasted ' + c.id); sel = c.id; inspect(); };
  W.deleteClip = () => { const x = sel && findClip(sel); if (!x || view.locked[x.t.id]) return; edit(() => { x.t.clips = x.t.clips.filter(c => c !== x.c); }, 'deleted ' + x.c.id); sel = null; inspect(); };
  document.addEventListener('keydown', e => {
    if (!el.panel || !el.panel.classList.contains('on') || /INPUT|SELECT|TEXTAREA/.test(document.activeElement?.tagName)) return;
    const k = e.key.toLowerCase(), m = e.ctrlKey || e.metaKey;
    if (m && k === 'z') { e.preventDefault(); e.stopImmediatePropagation(); e.shiftKey ? W.redo() : W.undo(); }
    else if (m && k === 'y') { e.preventDefault(); e.stopImmediatePropagation(); W.redo(); }
    else if (m && k === 'c' && sel) { e.preventDefault(); e.stopImmediatePropagation(); W.copyClip(); }
    else if (m && k === 'v' && clipboard) { e.preventDefault(); e.stopImmediatePropagation(); W.pasteClip(); }
    else if ((k === 'delete' || k === 'backspace') && sel) { e.preventDefault(); e.stopImmediatePropagation(); W.deleteClip(); }
  }, true);

  // ---------------------------------------------------------------- mount
  S.register({ id: 'cinematics', title: 'Director', async mount(panel) {
    el.panel = panel;
    el.pick = $('select'); el.pick.onchange = () => el.pick.value && open(el.pick.value);
    el.info = $('div', { className: 'hint', style: 'overflow-wrap:anywhere;text-transform:none' }); el.status = $('div', { className: 'hint' });
    el.cv = $('canvas', { className: 'timeline', style: 'width:100%;border:1px solid #33414f;border-radius:4px;cursor:pointer' }); pointer(el.cv);
    el.zoom = $('input', { type: 'range', min: 8, max: 400, value: view.zoom }); el.zoom.oninput = () => { view.zoom = +el.zoom.value; draw(); };
    el.clock = $('div', { className: 'hint' }); el.supp = $('div', { className: 'hint' }); el.diag = $('div', { className: 'hint' });
    el.tracks = $('div'); el.actors = $('div'); el.markers = $('div'); el.insp = $('div'); el.find = $('div', { className: 'issues' });
    el.addTrack = $('select'); el.addStep = $('select'); el.addTrack.onchange = addClipChoices;
    const auto = $('input', { type: 'checkbox', checked: view.auto }); auto.onchange = () => { view.auto = auto.checked; };
    const stg = $('input', { type: 'checkbox', checked: view.staging }); stg.onchange = () => { view.staging = stg.checked; stage(); };
    const markSel = $('select'); opt(markSel, [['', 'jump to marker…']]); markSel.onfocus = () => opt(markSel, [['', 'jump to marker…'], ...Object.keys((tl() || {}).markers || {}).map(m => [m, m])]);
    markSel.onchange = () => { if (markSel.value) W.seek(markSel.value); markSel.value = ''; };
    el.json = $('textarea', { rows: 6, style: 'width:100%;font:11px monospace', placeholder: 'document JSON (any format; Apply validates through the compiler)' });
    el.patch = $('textarea', { rows: 4, style: 'width:100%;font:11px monospace', placeholder: 'shadows2d.cinematic_patch/1 (from ChatGPT)' }); el.patchOut = $('pre', { className: 'diff' });
    panel.append(
      $('h3', { textContent: 'Cinematic Director' }),
      $('p', { className: 'hint', textContent: 'Timelines, staging and dialogue sync, previewed with the engine\'s own cinematic runtime. Data is compiled and validated by tools/cinefx.py (the build\'s compiler). Preview never applies persistent effects.' }),
      $('div', { className: 'row' }, el.pick, btn('New…', W.newCinematic), btn('↻', () => cur && open(cur.id), 'Reload from disk')), el.info,
      $('div', { className: 'row' }, btn('▶', () => W.play(false), 'Play (preview)'), btn('⏸', W.pause, 'Pause / resume'), btn('■', W.stop, 'Stop'), btn('⟲', () => W.play(false), 'Restart'), btn('Godot', W.godot, 'Play the saved cinematic in the Godot game'),
        btn('⏭', () => W.frame(1), 'Step one frame'), $('label', {}, auto, ' autoplay dialogue'), markSel),
      el.clock, el.supp, el.diag,
      $('div', { className: 'row' }, $('span', { className: 'hint', textContent: 'zoom' }), el.zoom, btn('↶', W.undo, 'Undo (Ctrl+Z)'), btn('↷', W.redo, 'Redo (Ctrl+Shift+Z)'),
        btn('Copy', W.copyClip), btn('Paste', W.pasteClip), btn('Delete', W.deleteClip)),
      el.cv,
      $('div', { className: 'row' }, el.addTrack, el.addStep, btn('+ Clip at playhead', () => W.addClip(el.addTrack.value, el.addStep.value))),
      $('details', { open: true }, $('summary', { textContent: 'Inspector' }), el.insp),
      $('details', {}, $('summary', { textContent: 'Tracks (visible · locked)' }), el.tracks),
      $('details', {}, $('summary', { textContent: 'Actors and appearance' }), el.actors),
      $('details', { open: true }, $('summary', { textContent: 'Staging: markers and arrangements' }), $('label', {}, stg, ' show staging overlay (drag markers in the room)'), el.markers),
      $('details', { open: true }, $('summary', { textContent: 'Validation' }), el.find),
      $('div', { className: 'row' }, btn('Validate', () => compile()), btn('Save', W.save), btn('Export AI context', W.exportContext), btn('Convert to timeline', W.convert)),
      $('details', {}, $('summary', { textContent: 'Document JSON' }), el.json, $('div', { className: 'row' },
        btn('Load', () => { el.json.value = JSON.stringify(cur.doc, null, 1); }), btn('Apply', () => { try { const d = JSON.parse(el.json.value); edit(() => { cur.doc = d; }, 'applied JSON'); markersPanel(); actorsPanel(); trackControls(); } catch (e) { note('JSON: ' + e.message); } }))),
      $('details', {}, $('summary', { textContent: 'Import patch' }), el.patch, $('div', { className: 'row' }, btn('Preview + apply', () => { try { W.applyPatch(JSON.parse(el.patch.value)); } catch (e) { note('JSON: ' + e.message); } })), el.patchOut),
      el.status);
    S.on('tab', id => { if (id === 'cinematics') { draw(); stage(); } else { const b = S.bridge(); if (b && b.stage) { b.stage = null; if (!b.playing) b.redraw(); } } });
    try { await refreshList(); } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Director data failed: ' + e.message })); return; }
    window.addEventListener('resize', draw);
    // the preview iframe reloads on engine/content changes (hot reload): re-attach the staging overlay to the new bridge
    // ('preview' fires when the reload has finished; the 500 ms check stays as the fallback)
    const reattach = () => { const b = S.bridge && S.bridge(); if (cur && view.staging && el.panel.classList.contains('on') && b && !b.stage && b.source) stage(); };
    S.on('preview', reattach);
    setInterval(reattach, 500);
    W.ready = true;
  } });
  Object.assign(W, { open, compile, select: id => { sel = id; inspect(); stage(); draw(); }, timelineTime, dirty });
  Object.defineProperties(W, { cur: { get: () => cur }, view: { get: () => view } });
  S.cinematics = W;
})();
