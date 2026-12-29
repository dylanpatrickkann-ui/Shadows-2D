// What the page's character framework makes of the real content, for engine/godot/tests/rules.gd to compare with runtime/charfx.gd:
// every costume with every action and animation, every portrait, every paired action. node looks.cjs <content.json> <out.json>
const fs = require('fs'), path = require('path');
const CharFX = require(path.resolve(__dirname, '../../engine/shared/charfx.js'));
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const L = CharFX.library({ META: D.SHEETS, COSTUMES: D.COSTUMES, ACTIONS: D.SACTIONS, PAIRED: D.PAIRED, ATTACH: D.ATTACH, PORT: D.PORT, CHARS: D.CHARS });
const an = a => a && [a.frames.map(f => f.f), a.frames.map(f => Math.round(f.ms * 1000) / 1000), a.loop, a.hold_last, a.mirror, a.shadow, a.priority], out = { animations: [], actions: [], portraits: [], pairs: [] };
const ids = new Set(['nothing_like_it']); for (const c in D.COSTUMES) for (const a in CharFX.sheetOf(L, c).anims) ids.add(a);
for (const c in D.COSTUMES) {
  const ch = D.COSTUMES[c].character;
  for (const a of ids) { const r = CharFX.resolveAnimation(L, c, a); if (r.via !== 'fallback' || a === 'nothing_like_it') out.animations.push([c, a, r.ok, r.via, r.costume, an(r.anim)]); }
  for (const a in D.SACTIONS) { const r = CharFX.resolveAction(L, ch, c, a); out.actions.push([ch, c, a, r.ok, r.ok ? [r.animId, r.sourceCostume, r.once, r.hold, r.priority, r.interruptible, r.lock, r.prop, r.fx, r.expression] : null]); }
  const S = (D.PORT.chars || {})[ch] || {};
  for (const e of [null, 'puzzled', ...Object.keys(S)]) { const r = CharFX.resolvePortrait(L, ch, c, e); out.portraits.push([ch, c, e, r ? r.key : null]); }
}
for (const p in D.PAIRED) for (const a of [null, ...Object.keys((D.PAIRED[p].combined || {}).animations || {})]) {
  const bind = Object.fromEntries(Object.keys(D.PAIRED[p].participants).map(r => [r, r])), q = CharFX.pairedPlan(L, p, bind, a);
  out.pairs.push([p, a, q.ok, q.combined && q.combined.animId, q.ok ? CharFX.pairedPositions(q, { x: 100, z: 20, face: -1 }, 'restore') : null]);
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
console.log(`${out.animations.length} animations, ${out.actions.length} actions, ${out.portraits.length} portraits, ${out.pairs.length} paired`);
