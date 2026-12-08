'use strict';
// Scale reference: a real character drawn by the engine's own sprite frames at the room's hero scale and camera zoom,
// with measured height and width in authored level units. Editor state only (localStorage): it is never written into
// a level (the server also refuses any room key starting with "_editor").
(() => {
  const S = window.Studio, KEY = 'shadows2d.scaleRef';
  let el = {};
  const state = () => S.bridge().ref;
  function save() { const R = state(); if (R) localStorage.setItem(KEY, JSON.stringify({ key: R.key, kind: R.kind, scale: R.scale, measure: R.measure, alpha: R.alpha, face: R.face })); }
  function fill() {
    const b = S.bridge(); if (!b || !el.pick) return; const choices = b.refChoices(), cur = state();
    el.pick.replaceChildren(...choices.map(c => Object.assign(document.createElement('option'), { value: c.key, textContent: `${c.label}${c.kind === 'hero' ? ' (hero)' : ''}`, dataset: { kind: c.kind } })));
    if (cur) el.pick.value = cur.key;
  }
  function ensure(key, kind) {
    const b = S.bridge(), r = S.currentRoom(), c = b.viewCenter();
    const keep = b.ref; b.ref = { visible: true, key, kind, x: keep?.x ?? S.r2(c.x), y: keep?.y ?? S.r2(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 2)), scale: keep?.scale ?? 1, measure: keep?.measure ?? true, alpha: keep?.alpha ?? .85, face: keep?.face ?? 1 };
    sync(); save(); b.overlay();
  }
  function sync() {
    const R = state(); if (!el.x) return;
    if (R && el.pick.querySelector(`option[value="${R.key}"]`)) el.pick.value = R.key;
    el.toggle.textContent = R?.visible ? 'Hide reference' : 'Show reference';
    el.x.value = R?.x ?? ''; el.y.value = R?.y ?? ''; el.scale.value = R?.scale ?? 1; el.measure.checked = R?.measure !== false;
    const m = R?.visible ? S.bridge().refMeasure() : null;
    el.info.textContent = m ? `${R.key}: ${m.h.toFixed(1)} level units tall × ${m.w.toFixed(1)} wide (opaque pixels of the idle frame, room hero_scale ${S.currentRoom()?.hero_scale ?? 1}, reference scale ${R.scale}). Doorways are usually ≥ 1.15× this height.` : 'No reference shown.';
  }
  S.register({ id: 'reference', title: 'Scale ref', mount(panel) {
    const p = document.createElement('p'); p.textContent = 'Place a real character in the room to judge furniture, doorway and building proportions. Drag its pink cross in the view. Not saved, never exported.';
    el.pick = document.createElement('select');
    el.toggle = document.createElement('button');
    el.toggle.onclick = () => { const R = state(); if (R && R.visible) { R.visible = false; S.bridge().overlay(); sync(); } else ensure(el.pick.value || 'evan', el.pick.selectedOptions[0]?.dataset.kind || 'hero'); };
    el.pick.onchange = () => ensure(el.pick.value, el.pick.selectedOptions[0]?.dataset.kind);
    const f = document.createElement('div'); f.className = 'form two';
    const num = (label, key, step) => { const l = document.createElement('label'); l.textContent = label; const i = document.createElement('input'); i.type = 'number'; i.step = step; i.onchange = () => { const R = state(); if (!R) return; R[key] = Number(i.value); S.bridge().overlay(); sync(); save(); }; l.append(i); f.append(l); return i; };
    el.x = num('X', 'x', '1'); el.y = num('Y (depth)', 'y', '1'); el.scale = num('Extra scale', 'scale', '0.05');
    const ml = document.createElement('label'); el.measure = document.createElement('input'); el.measure.type = 'checkbox'; el.measure.onchange = () => { const R = state(); if (R) { R.measure = el.measure.checked; S.bridge().overlay(); save(); } }; ml.append(el.measure, ' Show measurements'); f.append(ml);
    const flip = document.createElement('button'); flip.textContent = 'Face other way'; flip.onclick = () => { const R = state(); if (R) { R.face = -(R.face || 1); S.bridge().overlay(); save(); } };
    const here = document.createElement('button'); here.textContent = 'Move to view centre'; here.onclick = () => { const R = state(); if (!R) return; const c = S.bridge().viewCenter(), r = S.currentRoom(); R.x = S.r2(c.x); R.y = S.r2(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 2)); S.bridge().overlay(); sync(); };
    el.info = document.createElement('div'); el.info.className = 'detail';
    const r = document.createElement('div'); r.className = 'row'; r.append(el.toggle, flip, here);
    panel.append(p, el.pick, r, f, el.info);
  } });
  S.on('ref', sync);
  S.on('tab', id => { if (id === 'reference') { fill(); sync(); } });
  S.on('level', () => { const b = S.bridge(); try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && !b.ref) b.ref = { ...s, visible: false }; } catch (e) { /* ignore */ } fill(); sync(); });
  S.on('room', () => { const R = state(); if (R && R.visible) { const c = S.bridge().viewCenter(), r = S.currentRoom(); R.x = S.r2(c.x); R.y = S.r2(Math.min(Math.max(c.y, r.floor?.top ?? 190), (r.floor?.bottom ?? 340) - 2)); } sync(); });
  S.on('reference', it => {
    const choices = S.bridge().refChoices(), keys = choices.map(c => c.key);
    const key = keys.includes(it.id) ? it.id : keys.includes(it.meta) ? it.meta : (it.packages || []).find(k => keys.includes(k));
    if (!key) return S.note(`${it.name}: no loaded sprite sheet to use as a reference here.`);
    document.querySelector('#tabs [data-tab=reference]').click(); ensure(key, choices.find(c => c.key === key).kind); el.pick.value = key;
  });
})();
