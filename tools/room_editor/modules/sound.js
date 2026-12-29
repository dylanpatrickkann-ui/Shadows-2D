'use strict';
// Sound (Shadows 2D Studio; tools/audiofx.py): every sound of the game, to listen to, with its state and where it is heard; and the music
// and ambience of the open level and room. The page is silent: "Play in Godot" lets you hear the result.
(() => {
  const S = window.Studio, W = {};   // test hook: window.Studio.sound
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids.filter(k => k != null)); return e; };
  let lib = null, el = {}; const player = new Audio();
  const of = k => lib.sounds.filter(s => s.kind === k), clone = o => JSON.parse(JSON.stringify(o));
  W.load = async () => { lib = await S.api('/api/sounds'); draw(); return lib; };
  W.play = (id, i = 0) => { const s = lib.sounds.find(q => q.id === id); player.src = '/api/sound_file?path=' + encodeURIComponent(s.files[i % s.files.length]); return player.play().catch(() => {}); };
  // field: music | combat_music | ambience; room null: the whole level; value undefined: as the level
  W.assign = async (field, room, value) => {
    const lv = S.doc.id, was = lib.levels[lv] || null, d = was ? clone(was) : {};
    const at = room ? ((d.rooms = d.rooms || {})[room] = d.rooms[room] || {}) : d;
    if (value === undefined) delete at[field]; else at[field] = value;
    if (room && !Object.keys(at).length) delete d.rooms[room];
    try { lib.levels[lv] = await S.post('/api/sounds/level', { level: lv, document: d, was }); el.msg.className = 'hint'; el.msg.textContent = 'Saved.';
      S.post('/api/godot', { level: lv, room: S.currentRoom().id, only_if_open: true }).catch(() => {});
    } catch (e) { el.msg.className = 'error'; el.msg.textContent = e.message; }
    draw(); return lib.levels[lv];
  };
  function choice(field, room) {
    const D = lib.levels[S.doc.id] || {}, at = room ? (D.rooms || {})[room] || {} : D, v = at[field], s = $('select'), now = field === 'ambience' ? (v && v[0] && (v[0].sound || v[0])) : v;
    const items = [[' same', room ? 'as the level' : 'nothing set'], [' none', 'silence'], ...of(field === 'ambience' ? 'ambience' : 'music').map(q => [q.id, q.name + (q.status === 'placeholder' ? ' (placeholder)' : '')])];
    s.append(...items.map(([a, b]) => $('option', { value: a, textContent: b }))); s.value = v === undefined ? ' same' : now || ' none';
    if (field === 'ambience' && v && (v.length > 1 || typeof v[0] === 'object')) { s.disabled = true; s.title = 'Several layers: edit content/level_audio/'; }
    s.onchange = () => W.assign(field, room, s.value === ' same' ? undefined : s.value === ' none' ? (field === 'ambience' ? [] : null) : field === 'ambience' ? [s.value] : s.value);
    return s;
  }
  function draw() {
    if (!lib || !el.list) return;
    const r = S.doc && S.currentRoom(), q = el.find.value.trim().toLowerCase(), n = lib.sounds.filter(s => s.status === 'placeholder').length;
    el.here.replaceChildren(...(S.doc ? [['This level', null], ...(r ? [['Room ' + r.id, r.id]] : [])].map(([t, room]) => $('div', {}, $('b', { textContent: t }),
      ...[['music', 'Music'], ['combat_music', 'In a fight'], ['ambience', 'Ambience']].map(([f, l]) => $('div', { className: 'row', style: 'justify-content:space-between' }, $('span', { className: 'hint', textContent: l }), choice(f, room))))) : []));
    el.count.textContent = `${lib.sounds.length} sounds, ${n} still placeholders (not final audio).`;
    el.list.replaceChildren(...lib.sounds.filter(s => !q || (s.id + ' ' + s.name + ' ' + s.kind + ' ' + s.status).toLowerCase().includes(q)).map(s => {
      const b = $('button', { textContent: '▶', title: 'Listen' }); let i = 0; b.onclick = () => W.play(s.id, i++);
      return $('div', { className: 'row', title: (s.brief || '') + '\n\nHeard: ' + (s.uses.slice(0, 6).join('\n') || 'nowhere') }, b, $('span', { style: 'flex:1;text-transform:none', textContent: s.name }), $('small', { className: 'hint', textContent: `${s.kind} · ${s.status} · ${s.uses.length} uses` })); }));
  }
  S.register({ id: 'sound', title: 'Sound', async mount(panel) {
    const stop = $('button', { textContent: 'Stop' }); stop.onclick = () => player.pause();
    el = { here: $('div'), msg: $('div', { className: 'hint' }), find: $('input', { placeholder: 'filter: music, placeholder, door…' }), count: $('div', { className: 'hint', style: 'text-transform:none' }), list: $('div') };
    el.find.oninput = draw;
    panel.append($('h3', { textContent: 'Sound' }), el.here, el.msg, $('h3', { textContent: 'Library' }), el.count, $('div', { className: 'row' }, el.find, stop), el.list);
    try { await W.load(); W.ready = true; } catch (e) { el.msg.className = 'error'; el.msg.textContent = e.message; }
    for (const ev of ['level', 'room']) S.on(ev, draw);
  } });
  Object.defineProperty(W, 'lib', { get: () => lib });
  S.sound = W;
})();
