'use strict';
// Animation Workbench (Shadows 2D Studio; design/rules/character-appearance.md "Animation Workbench").
// Inspects characters, costumes, animations, portraits, attachments and paired actions with the ENGINE's own runtime
// (/shared/charfx.js = engine/shared/charfx.js): the same costume resolution, inheritance and fallback policies, frame
// timing (variable durations, holds, loops), attachment anchors and paired-action plans as the game. Frames are cut
// from the runtime atlases exactly as the engine's loadAtlas does (cell, cols, res density, mirrored pairs) and drawn
// at their logical size times the zoom, feet on the ground line. Read-only: nothing here writes content.
(() => {
  const S = window.Studio;
  const W = {};   // test hook: window.Studio.animation
  let D = null, L = null, el = {}, imgs = {}, raf = 0, last = 0;
  const st = { character: null, costume: null, anim: 'idle', expr: 'neutral', playing: true, loop: true, speed: 1, t: 0, face: 1, zoom: 2,
    onion: false, anchors: true, ground: true, bg: 'dark', compare: '', attach: '', paired: '', pairedAnim: 'idle', step: null };
  const $ = (tag, props = {}, ...kids) => { const e = document.createElement(tag); Object.assign(e, props); e.append(...kids); return e; };
  const opt = (sel, items, val) => { sel.replaceChildren(...items.map(([v, t]) => $('option', { value: v, textContent: t }))); if (val != null) sel.value = val; };
  const img = url => { if (!url) return null; if (!imgs[url]) { const i = new Image(); i.src = url; i.onload = () => draw(); imgs[url] = i; } return imgs[url]; };

  // ---- frame lookup, as the engine slices: primary sheet, its illustrated replacement cells, then merged sheets
  function frameSource(cid, name) {
    const c = D.COSTUMES[cid], s = c.sheet, keys = [s.atlas, ...(s.merge || [])];
    for (const k of keys) {
      const m = D.META[k]; if (!m) continue;
      const il = m.illustrated;
      if (il && (il.names || []).includes(name)) return src(il, D.urls[k + '#illustrated'], il.names.indexOf(name), m);
      const i = (m.names || []).indexOf(name); if (i >= 0) return src(m, D.urls[k], i, m);
    }
    return null;
  }
  function src(m, url, i, base) {
    const res = m.res || base.res || 1, cell = m.cell, cw = m.cw || cell, cols = m.cols;
    // anchors: an actor of a cast sheet uses the sheet anchor (engine: META[c] = {...chars[c], ax, ay})
    return { im: img(url), sx: (i % cols) * cw, sy: Math.floor(i / cols) * cell, sw: cw, sh: cell, res, ax: (base.ax ?? m.ax) / (base.res || res), ay: (base.ay ?? m.ay) / (base.res || res) };
  }
  function drawFrame(g, cid, name, X, Y, face, alpha) {
    const f = frameSource(cid, name); if (!f || !f.im || !f.im.complete || !f.im.naturalWidth) return null;
    const z = st.zoom, w = f.sw / f.res * z, h = f.sh / f.res * z, left = X - f.ax * z, top = Y - f.ay * z;
    g.save(); g.globalAlpha = alpha ?? 1; g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    if (face < 0) { g.translate(left + w / 2, 0); g.scale(-1, 1); g.drawImage(f.im, f.sx, f.sy, f.sw, f.sh, -w / 2, top, w, h); }   // mirrorPair: flipped inside the cell
    else g.drawImage(f.im, f.sx, f.sy, f.sw, f.sh, left, top, w, h);
    g.restore(); return f;
  }
  // measured logical height: opaque rows of the frame (alpha > 24), in logical px
  const measured = {};
  function measure(cid, name) {
    const k = cid + '|' + name; if (k in measured) return measured[k];
    const f = frameSource(cid, name); if (!f || !f.im || !f.im.complete || !f.im.naturalWidth) return null;
    try {
      const c = $('canvas', { width: f.sw, height: f.sh }), g = c.getContext('2d'); g.drawImage(f.im, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
      const d = g.getImageData(0, 0, f.sw, f.sh).data; let top = -1, bot = -1;
      for (let y = 0; y < f.sh && top < 0; y++) for (let x = 0; x < f.sw; x++) if (d[(y * f.sw + x) * 4 + 3] > 24) { top = y; break; }
      for (let y = f.sh - 1; y >= 0 && bot < 0; y--) for (let x = 0; x < f.sw; x++) if (d[(y * f.sw + x) * 4 + 3] > 24) { bot = y; break; }
      return (measured[k] = top < 0 ? 0 : Math.round((bot - top + 1) / f.res * 10) / 10);
    } catch (e) { return (measured[k] = null); }
  }

  // ---- state helpers (all resolution through CharFX)
  const resolved = () => CharFX.resolveAnimation(L, st.costume, st.anim);
  function currentFrame() {
    const r = resolved(); if (!r.anim) return { r, f: null };
    const once = !st.loop || !r.anim.loop;
    return { r, f: CharFX.frameAt(r.anim, st.step != null ? CharFX.frameStart(r.anim, st.step) + 0.5 : st.t * 1000, once) };
  }
  function setCharacter(ch) {
    st.character = ch; const ids = L.byChar[ch] || []; st.costume = CharFX.defaultCostume(L, ch) || ids[0];
    opt(el.costume, ids.map(id => [id, (D.COSTUMES[id].name || id) + (D.COSTUMES[id].default && !/default/.test(D.COSTUMES[id].name || '') ? ' (default)' : '')]), st.costume); setCostume(st.costume);
  }
  function setCostume(id) {
    st.costume = id; const have = CharFX.costumeAnimations(L, id), names = Object.keys(have).sort();
    opt(el.anim, names.map(a => [a, a + (have[a].via === 'own' ? '' : ` (${have[a].via}${have[a].substitute ? '→' + have[a].substitute : have[a].via === 'inherit' ? ' ' + have[a].costume : ''})`)]), names.includes(st.anim) ? st.anim : names.includes('idle') ? 'idle' : names[0]);
    st.anim = el.anim.value; st.t = 0; st.step = null;
    const P = (D.COSTUMES[id].portraits || {}), set = (D.PORT.chars || {})[P.set || st.character] || {};
    const ex = [...new Set(Object.keys(set).map(k => P.prefix && k.startsWith(P.prefix) ? k.slice(P.prefix.length) : k))].sort();
    opt(el.expr, ex.map(e => [e, e]), ex.includes(st.expr) ? st.expr : 'neutral');
    st.expr = el.expr.value || 'neutral';
    opt(el.attach, [['', '— none —'], ...Object.keys(D.ATTACH).map(a => [a, a + ((D.COSTUMES[id].held_objects || []).includes(a) || D.ATTACH[a].any_costume ? '' : ' (not held by this costume)')])], st.attach);
    info(); draw();
  }
  W.select = (o = {}) => { if (o.character) { el.character.value = o.character; setCharacter(o.character); } if (o.costume) { el.costume.value = o.costume; setCostume(o.costume); }
    if (o.anim) { st.anim = o.anim; el.anim.value = o.anim; st.t = 0; st.step = null; } if (o.expr) st.expr = o.expr; for (const k of ['face', 'zoom', 'loop', 'speed', 'onion', 'compare', 'attach', 'paired', 'pairedAnim', 'playing']) if (k in o) st[k] = o[k];
    info(); draw(); return W.state(); };

  // ---- drawing
  function draw() {
    if (!el.cv || !L || !st.costume) return;
    const g = el.cv.getContext('2d'), Wd = el.cv.width, H = el.cv.height, X = Wd * (st.compare || st.paired ? .36 : .5), Y = H - 40;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, Wd, H);
    if (st.bg === 'dark') { g.fillStyle = '#14101a'; g.fillRect(0, 0, Wd, H); }
    else if (st.bg === 'light') { g.fillStyle = '#e8e2d6'; g.fillRect(0, 0, Wd, H); }
    else { for (let y = 0; y < H; y += 16) for (let x = 0; x < Wd; x += 16) { g.fillStyle = ((x + y) / 16) % 2 ? '#2a2630' : '#3a3540'; g.fillRect(x, y, 16, 16); } }
    if (st.ground) { g.strokeStyle = 'rgba(184,149,96,.8)'; g.beginPath(); g.moveTo(0, Y + .5); g.lineTo(Wd, Y + .5); g.stroke(); g.fillStyle = 'rgba(0,0,0,.3)'; g.beginPath(); g.ellipse(X, Y, 16 * st.zoom, 4 * st.zoom, 0, 0, 7); g.fill(); }
    // logical scale bar: 10 logical px
    g.fillStyle = '#b89560'; g.fillRect(8, H - 12, 10 * st.zoom, 2); g.font = '10px sans-serif'; g.fillText('10 px', 12 + 10 * st.zoom, H - 8);
    if (st.paired) return drawPaired(g, X, Y);
    const { r, f } = currentFrame();
    if (f) {
      if (st.onion) { const n = r.anim.frames.length; for (const [d, a] of [[-1, .28], [1, .18]]) { const j = (f.index + d + n) % n; if (j !== f.index) drawFrame(g, r.costume, r.anim.frames[j].f, X, Y, st.face, a); } }
      attachments(g, r, f, X, Y, 'behind');
      const fs = drawFrame(g, r.costume, f.name, X, Y, st.face);
      attachments(g, r, f, X, Y, 'front');
      if (st.anchors && fs) {
        g.strokeStyle = '#4fd1c5'; g.beginPath(); g.moveTo(X - 8, Y); g.lineTo(X + 8, Y); g.moveTo(X, Y - 8); g.lineTo(X, Y + 8); g.stroke();
        const C = D.COSTUMES[st.costume], pts = { ...(C.anchors || {}), ...(r.anim.anchors || {}), ...((r.anim.frames[f.index] || {}).anchors || {}) };
        for (const k in pts) { const [ax, ay] = pts[k]; g.fillStyle = '#f6ad55'; g.fillRect(X + ax * st.face * st.zoom - 2, Y + ay * st.zoom - 2, 4, 4); g.fillText(k, X + ax * st.face * st.zoom + 4, Y + ay * st.zoom - 4); }
        const z = st.zoom; g.strokeStyle = 'rgba(255,255,255,.25)'; g.strokeRect(X - fs.ax * z, Y - fs.ay * z, fs.sw / fs.res * z, fs.sh / fs.res * z);
      }
    } else { g.fillStyle = '#f56565'; g.font = '13px sans-serif'; g.fillText(r.hold ? 'hold (fallback policy): previous frame stays' : 'no frame: ' + st.anim, 12, 20); }
    if (st.compare && D.COSTUMES[st.compare]) {   // side-by-side scale comparison at the same logical scale
      const X2 = Wd * .72, r2 = CharFX.resolveAnimation(L, st.compare, CharFX.costumeAnimations(L, st.compare)[st.anim] ? st.anim : 'idle'), f2 = r2.anim && CharFX.frameAt(r2.anim, st.t * 1000, false);
      if (f2) drawFrame(g, r2.costume, f2.name, X2, Y, st.face);
      g.fillStyle = '#ccc'; g.font = '11px sans-serif'; g.fillText(st.compare, X2 - 30, 14);
    }
    portrait(g, Wd - 110, 8);
    W.lastDraw = { costume: r.costume, frame: f && f.name, index: f && f.index, via: r.via, face: st.face };
  }
  function attachments(g, r, f, X, Y, layer) {
    if (!st.attach) return;
    const q = CharFX.attachmentPose(L, { attachment: st.attach, costume: st.costume, anim: r.anim, frame: f.index, face: st.face });
    W.lastAttachment = q; if (!q.ok || q.hidden || !q.sprite || q.draw !== layer) return;
    const k = D.kit_frames[q.sprite.frame]; if (!k) return; const im = img(k.src); if (!im || !im.complete) return;
    const z = st.zoom, s = q.scale || 1, w = k.w * s * z, h = k.h * s * z;
    g.save(); g.translate(X + q.x * z, Y + q.y * z); if (q.flip) g.scale(-1, 1); if (q.rotate) g.rotate(q.rotate * Math.PI / 180);
    g.drawImage(im, k.x, k.y, k.w * k.res, k.h * k.res, -w / 2, -h / 2, w, h); g.restore();
  }
  function drawPaired(g, X, Y) {
    const P = D.PAIRED[st.paired], roles = Object.keys(P.participants), bind = Object.fromEntries(roles.map(r => [r, r]));
    const plan = CharFX.pairedPlan(L, st.paired, bind, st.pairedAnim); W.lastPlan = plan;
    if (!plan.ok) { g.fillStyle = '#f56565'; g.font = '13px sans-serif'; g.fillText('paired action does not resolve: ' + plan.diagnostics.map(d => d.code).join(', '), 12, 20); return; }
    if (plan.combined) { const f = CharFX.frameAt(plan.combined.anim, st.t * 1000, !plan.loop); if (f) drawFrame(g, plan.combined.costume, f.name, X, Y, st.face); }
    const pos = CharFX.pairedPositions(plan, { x: X, z: 0, face: st.face });
    for (const q of [...plan.participants].sort((a, b) => a.draw - b.draw)) {
      if (q.hidden || !q.anim) continue;
      const f = CharFX.frameAt(q.anim, st.t * 1000, !plan.loop); if (f) drawFrame(g, q.costume, f.name, X + (pos[q.role].x - X) * st.zoom, Y, pos[q.role].face);
    }
    g.fillStyle = '#ccc'; g.font = '11px sans-serif'; g.fillText(`${plan.combined ? 'combined sprite (' + plan.combined.represents.join(' + ') + ' drawn once)' : 'synchronized tracks'} · ${st.pairedAnim}`, 12, 16);
  }
  function portrait(g, x, y) {
    const r = CharFX.resolvePortrait(L, st.character, st.costume, st.expr); W.lastPortrait = r ? r.key : null; const P = D.PORT;
    if (!r || !P.cell) { g.strokeStyle = '#555'; g.strokeRect(x, y, 96, 96); g.fillStyle = '#888'; g.font = '10px sans-serif'; g.fillText(r ? '' : 'no portrait', x + 18, y + 50); return; }
    const im = img(D.portrait_url); if (!im || !im.complete) return; const c = P.cell, i = r.entry.i;
    g.drawImage(im, (i % P.cols) * c[0], Math.floor(i / P.cols) * c[1], c[0], c[1], x, y, 96, 96 * c[1] / c[0]);
    g.fillStyle = '#ccc'; g.font = '10px sans-serif'; g.fillText(r.key, x, y + 96 * c[1] / c[0] + 12);
  }

  // ---- info panel: timing, dimensions, provenance, diagnostics, coverage
  function info() {
    if (!L || !st.costume) return;
    const C = D.COSTUMES[st.costume], { r, f } = currentFrame(), a = r.anim, sh = CharFX.sheetOf(L, st.costume);
    const rows = [['costume', `${st.costume} · ${C.role}${C.represents ? ' · represents ' + C.represents.join(' + ') : ''}`],
      ['sheet', `${C.sheet.kind} · ${C.sheet.atlas}${C.sheet.actor ? '.' + C.sheet.actor : ''}${C.sheet.merge ? ' + ' + C.sheet.merge.join(', ') : ''}`],
      ['resolution', `${r.via}${r.fallback ? ' (' + r.fallback + ')' : ''}${r.via === 'inherit' ? ' from ' + r.costume : ''}${r.substitute ? ' → ' + r.substitute : ''}`]];
    if (a) {
      rows.push(['playback', `${a.frames.length} frames · ${Math.round(a.total_ms)} ms · ${a.loop ? 'loop' : a.hold_last ? 'one-shot, holds last' : 'one-shot'} · mirror ${a.mirror} · priority ${a.priority}`]);
      rows.push(['frame timing', a.frames.map((x, i) => `${i === (f && f.index) ? '▶' : ''}${x.f} ${Math.round(x.ms)}`).join(' · ')]);
      if (Object.keys(a.markers || {}).length) rows.push(['markers', JSON.stringify(a.markers)]);
      rows.push(['logical cell', sh.cell ? `${sh.cell.map(v => Math.round(v * 10) / 10).join(' × ')} px (atlas density ×${sh.res}; drawn at full resolution)` : '—']);
      const mh = f && measure(r.costume, f.name); rows.push(['measured height', mh != null ? `${mh} logical px${C.dimensions && C.dimensions.height ? ' (recorded ' + C.dimensions.height + ')' : ''}` : '…']);
    }
    const art = C.art || {}; rows.push(['art', [art.status, art.request, art.source].filter(Boolean).join(' · ') || '—']);
    if (art.visual_debt) rows.push(['visual debt', art.visual_debt]);
    if (C.availability) rows.push(['availability', (C.availability.levels || []).join(', ') + (C.availability.narrative ? ' — ' + C.availability.narrative : '')]);
    const warn = L.diagnostics.filter(d => d.costume === st.costume).map(d => `${d.code}${d.anim ? ' ' + d.anim : ''}${d.attachment ? ' ' + d.attachment : ''}${d.anchor ? ' @' + d.anchor : ''}`);
    const cov = W.coverage && W.coverage.costumes[st.costume];
    if (cov) { if (cov.missing_required.length) warn.push('missing (content): ' + cov.missing_required.join(', ')); for (const m of cov.missing_anchors) warn.push(`missing anchor ${m.anchor} for ${m.attachment}`); for (const pa of cov.pending_art) warn.push('pending art: ' + pa); }
    el.info.replaceChildren($('table', {}, ...rows.map(([k, v]) => $('tr', {}, $('td', { textContent: k }), $('td', { textContent: v })))));
    el.warn.replaceChildren(...(warn.length ? [...new Set(warn)].map(w => $('div', { className: 'warn', textContent: '⚠ ' + w })) : [$('div', { textContent: 'No diagnostics for this costume.' })]));
    W.lastInfo = Object.fromEntries(rows); W.lastWarnings = [...new Set(warn)];
  }
  function tick(ts) { raf = requestAnimationFrame(tick); const dt = last ? Math.min(.1, (ts - last) / 1000) : 0; last = ts; if (!st.playing || !el.panel.classList.contains('on')) return; st.t += dt * st.speed; st.step = null; draw(); if ((st.t * 10 | 0) % 3 === 0) info(); }

  W.state = () => ({ ...st, frame: currentFrame().f, via: resolved().via });
  W.stepFrame = d => { const { r, f } = currentFrame(); if (!r.anim) return; const n = r.anim.frames.length; st.playing = false; st.step = (((f ? f.index : 0) + d) % n + n) % n; st.t = CharFX.frameStart(r.anim, st.step) / 1000; draw(); info(); return st.step; };

  S.register({ id: 'animation', title: 'Animation', async mount(panel) {
    el.panel = panel;
    const sel = (label, key) => { const s = $('select'); el[key] = s; return $('label', { className: 'row' }, label + ' ', s); };
    const chk = (label, key) => { const c = $('input', { type: 'checkbox', checked: !!st[key] }); c.onchange = () => { st[key] = c.checked; draw(); info(); }; el[key + 'Box'] = c; return $('label', {}, c, ' ' + label); };
    el.cv = $('canvas', { width: 520, height: 320, className: 'workbench' }); el.cv.style.width = '100%';
    el.info = $('div', { className: 'wb-info' }); el.warn = $('div', { className: 'wb-warn' });
    const btn = (t, fn, title) => $('button', { textContent: t, onclick: fn, title: title || t });
    el.speed = $('input', { type: 'range', min: .1, max: 2, step: .05, value: 1 }); el.speed.oninput = () => { st.speed = +el.speed.value; };
    el.zoomIn = $('input', { type: 'range', min: 1, max: 4, step: 1, value: st.zoom }); el.zoomIn.oninput = () => { st.zoom = +el.zoomIn.value; draw(); };
    panel.append(
      $('h3', { textContent: 'Animation Workbench' }),
      $('p', { className: 'hint', textContent: 'Runs the engine’s character runtime (engine/shared/charfx.js) on the real costumes, atlases and portraits. Read-only.' }),
      sel('Character', 'character'), sel('Costume', 'costume'), sel('Animation', 'anim'), sel('Expression', 'expr'),
      $('div', { className: 'row' }, btn('⏯', () => { st.playing = !st.playing; }, 'Play / pause'), btn('◀', () => W.stepFrame(-1), 'Previous frame'), btn('▶', () => W.stepFrame(1), 'Next frame'),
        btn('⇆', () => { st.face = -st.face; draw(); }, 'Facing / mirroring'), $('label', {}, ' speed ', el.speed), $('label', {}, ' zoom ', el.zoomIn)),
      $('div', { className: 'row' }, chk('loop', 'loop'), chk('onion skin', 'onion'), chk('anchors', 'anchors'), chk('ground', 'ground'), sel('bg', 'bg')),
      sel('Compare with', 'compare'), sel('Attachment', 'attach'), sel('Paired action', 'paired'), sel('Paired animation', 'pairedAnim'),
      el.cv, el.warn, el.info);
    opt(el.bg, [['dark', 'dark'], ['light', 'light'], ['checker', 'checker']], st.bg); el.bg.onchange = () => { st.bg = el.bg.value; draw(); };
    try {
      D = await S.api('/api/charfx/library');
      L = CharFX.library({ META: D.META, COSTUMES: D.COSTUMES, ACTIONS: D.ACTIONS, PAIRED: D.PAIRED, ATTACH: D.ATTACH, PORT: D.PORT });
      W.lib = L; W.data = D;
    } catch (e) { panel.append($('div', { className: 'warn', textContent: 'Workbench data failed: ' + e.message })); return; }
    const chars = Object.keys(L.byChar).sort();
    opt(el.character, chars.map(c => [c, c])); el.character.onchange = () => setCharacter(el.character.value);
    el.costume.onchange = () => setCostume(el.costume.value);
    el.anim.onchange = () => { st.anim = el.anim.value; st.t = 0; st.step = null; info(); draw(); };
    el.expr.onchange = () => { st.expr = el.expr.value; draw(); };
    opt(el.compare, [['', '— none —'], ...Object.keys(D.COSTUMES).sort().map(c => [c, c])]); el.compare.onchange = () => { st.compare = el.compare.value; draw(); };
    el.attach.onchange = () => { st.attach = el.attach.value; draw(); };
    opt(el.paired, [['', '— none —'], ...Object.keys(D.PAIRED).sort().map(p => [p, p])]);
    const pairedAnims = () => { const P = D.PAIRED[st.paired]; const a = P ? Object.keys((P.combined || {}).animations || { idle: 1 }) : ['idle']; opt(el.pairedAnim, a.map(x => [x, x]), a.includes(st.pairedAnim) ? st.pairedAnim : a[0]); st.pairedAnim = el.pairedAnim.value; };
    el.paired.onchange = () => { st.paired = el.paired.value; st.t = 0; pairedAnims(); draw(); }; pairedAnims();
    el.pairedAnim.onchange = () => { st.pairedAnim = el.pairedAnim.value; st.t = 0; draw(); };
    setCharacter(chars.includes('alex') ? 'alex' : chars[0]);
    S.api('/api/charfx/coverage').then(c => { W.coverage = c; info(); }).catch(() => {});
    raf = requestAnimationFrame(tick);
    W.ready = true;
  } });
  // Cinematic Director hook: show a character's semantic action as the engine resolves it (same runtime, same masters)
  W.show = (character, action, costume) => {
    if (!L || !L.byChar[character]) return false;
    el.character.value = character; setCharacter(character);
    if (costume && D.COSTUMES[costume] && D.COSTUMES[costume].character === character) { el.costume.value = costume; setCostume(costume); }
    const r = CharFX.resolveAction(L, character, st.costume, action, {});
    const anim = r.ok ? (r.anim && r.anim.id) || action : action;
    if ([...el.anim.options].some(o => o.value === anim)) { el.anim.value = anim; st.anim = anim; st.t = 0; st.step = null; info(); draw(); }
    const b = document.querySelector('#tabs button[data-tab=animation]'); if (b) b.click();
    return r.ok;
  };
  S.animation = W;
})();
