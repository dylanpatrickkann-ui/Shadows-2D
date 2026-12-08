// Character & animation framework: conformance vectors + runtime behaviour of engine/shared/charfx.js (node, no browser).
// Run: node tests/charfx/charfx_node.cjs   (also part of `./shadows test`, suite "character framework").
const path = require('path'), fs = require('fs');
const CharFX = require('../../engine/shared/charfx.js');
const fx = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixture.json'), 'utf8'));
const V = JSON.parse(fs.readFileSync(path.join(__dirname, 'vectors.json'), 'utf8')).vectors;
const checks = [];
const check = (name, ok, got) => checks.push({ name, ok: !!ok, got });
const lib = () => CharFX.library(JSON.parse(JSON.stringify(fx)));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// ---- conformance vectors (shared with tools/charfx.py)
for (const v of V) {
  const L = lib(); let got, ok = true;
  if (v.fn === 'animation') {
    const r = CharFX.resolveAnimation(L, v.args[0], v.args[1], { strict: !!v.args[2] });
    got = { ok: r.ok, via: r.via, costume: r.costume, fallback: r.fallback, hold: r.hold, frames: r.anim && r.anim.frames.map(f => f.f), ms: r.anim && r.anim.frames.map(f => Math.round(f.ms)),
      markers: r.anim && r.anim.markers, priority: r.anim && r.anim.priority, loop: r.anim && r.anim.loop, hold_last: r.anim && r.anim.hold_last };
    for (const k in v.expect) if (!same(got[k], v.expect[k])) ok = false;
  } else if (v.fn === 'action') {
    const r = CharFX.resolveAction(L, ...v.args); got = { ok: r.ok, animId: r.animId, via: r.via, source: r.source, sourceCostume: r.sourceCostume };
    for (const k in v.expect) if (!same(got[k], v.expect[k])) ok = false;
  } else if (v.fn === 'portrait') {
    const r = CharFX.resolvePortrait(L, ...v.args); got = r ? r.key : null; ok = same(got, v.expect);
  } else if (v.fn === 'costume') {
    got = CharFX.resolveCostume(L, ...v.args); ok = same(got, v.expect);
  } else if (v.fn === 'identity') {
    got = CharFX.identityOf(L, v.args[0]); ok = same(got, v.expect);
  } else if (v.fn === 'paired') {
    const r = CharFX.pairedPlan(L, v.args[0], v.args[1], v.args[2]);
    got = { ok: r.ok, combined: r.combined ? r.combined.animId : null, hidden: Object.fromEntries(r.participants.map(q => [q.role, q.hidden])),
      frames: Object.fromEntries(r.participants.filter(q => q.anim).map(q => [q.role, q.anim.frames.map(f => f.f)])) };
    for (const k in v.expect) if (!same(got[k], v.expect[k])) ok = false;
  }
  check('vector: ' + v.name, ok, got);
}

// ---- diagnostics: missing animations are explicit, deduplicated, and name the costume
{
  const L = lib(); const seen = []; L.onDiagnostic = d => seen.push(d);
  CharFX.resolveAnimation(L, 'tchar_captive', 'cast'); CharFX.resolveAnimation(L, 'tchar_captive', 'cast');
  check('missing animation produces one explicit diagnostic', seen.length === 1 && seen[0].code === 'missing_animation' && seen[0].costume === 'tchar_captive' && seen[0].anim === 'cast', seen);
  const r = CharFX.resolveAnimation(L, 'tchar_captive', 'cast');
  check('incompatible visual fallback prevented: no frame of another costume', r.anim.frames.every(f => fx.META.hero_a_captive.names.includes(f.f)), r.anim.frames);
}

// ---- appearance: identity is separate from costume
{
  const L = lib();
  const a = CharFX.resolveAppearance(L, 'tchar', { costume: 'tchar_captive', animation: 'walk', expression: 'happy' });
  const b = CharFX.resolveAppearance(L, 'tchar', { costume: 'tchar_default', animation: 'walk', expression: 'happy' });
  check('appearance switch keeps the character id', a.character === 'tchar' && b.character === 'tchar' && a.costume !== b.costume, [a.costume, b.costume]);
  check('appearance resolves sheet, animation and portrait together', a.sheet.atlas === 'hero_a_captive' && a.animation.anim.frames[0].f === 'walk0' && a.portrait === null && b.portrait.key === 'happy');
}

// ---- controller: priorities, one-shot completion, holds, watchdog, markers, reset
{
  const L = lib(), cast = CharFX.resolveAnimation(L, 'tchar_default', 'cast').anim, walk = CharFX.resolveAnimation(L, 'tchar_default', 'walk').anim;
  const ev = []; const C = CharFX.controller({ on: (t, e) => ev.push(t + ':' + (t === 'marker' ? e.name : e.state || '')) });
  check('request accepted on an idle controller', C.request({ state: 'cast', anim: cast, priority: 20, once: true }).accepted);
  check('lower priority cannot interrupt', !C.request({ state: 'walk', anim: walk, priority: 0 }).accepted);
  check('higher priority interrupts', C.request({ state: 'hit', anim: walk, priority: 30, once: true }).accepted && C.cur.state === 'hit');
  C.reset();
  C.request({ state: 'cast', anim: cast, priority: 20, once: true });
  C.update(0.05); check('frame timing follows variable durations (50 ms -> frame 0)', C.frame().index === 0);
  C.update(0.1); check('150 ms -> frame 1', C.frame().index === 1);
  C.update(0.2); check('350 ms -> frame 2 and the marker fired', C.frame().index === 2 && ev.includes('marker:release'), ev);
  C.update(0.3); check('one-shot completes and restores (no current state)', C.cur === null && ev.includes('complete:cast'), ev);
  C.request({ state: 'sit', anim: walk, priority: 10, once: true, hold: true, owner: 'script:1' });
  C.update(1); check('hold stays after its last frame', C.cur && C.cur.holding);
  C.release('script:2'); check('release by another owner is ignored', !!C.cur);
  C.release('script:1'); check('release by its owner ends the hold', C.cur === null);
  C.request({ state: 'stuck', anim: walk, priority: 40, once: false, duration: 1, interruptible: false });
  check('non-interruptible state refuses a normal request', !C.request({ state: 'x', anim: walk, priority: 50 }).accepted);
  for (let i = 0; i < 80; i++) C.update(0.1);
  check('watchdog frees a state that never completes', C.cur === null && ev.some(e => e.startsWith('watchdog')), ev.slice(-3));
  C.request({ state: 'sit', anim: walk, priority: 10, hold: true, once: true, owner: 'cine' });
  C.reset('room_change'); check('reset (scene interruption) leaves no state', C.cur === null);
  C.request({ state: 'death', anim: walk, priority: 60, once: true, hold: true });
  check('death is terminal until reset', !C.request({ state: 'idle', anim: walk, priority: 99 }).accepted);
  C.reset(); check('reset clears death', C.request({ state: 'idle', anim: walk, priority: 0 }).accepted);
}

// ---- frameAt: loops wrap, one-shots clamp
{
  const L = lib(), cast = CharFX.resolveAnimation(L, 'tchar_default', 'cast').anim;
  check('loop wraps', CharFX.frameAt(cast, 650, false).index === 0);
  check('one-shot clamps to the last frame', CharFX.frameAt(cast, 9999, true).index === 2);
}

// ---- attachments follow anchors (per-frame > costume), hide per animation, mirror with facing
{
  const L = lib(), cast = CharFX.resolveAnimation(L, 'tchar_default', 'cast').anim, walk = CharFX.resolveAnimation(L, 'tchar_default', 'walk').anim;
  const f0 = CharFX.attachmentPose(L, { attachment: 'tprop', costume: 'tchar_default', anim: cast, frame: 0, face: 1 });
  const f1 = CharFX.attachmentPose(L, { attachment: 'tprop', costume: 'tchar_default', anim: cast, frame: 1, face: 1 });
  const m1 = CharFX.attachmentPose(L, { attachment: 'tprop', costume: 'tchar_default', anim: cast, frame: 1, face: -1 });
  check('per-frame anchor wins', f0.ok && f0.x === 13 && f0.y === -40, f0);
  check('costume anchor otherwise', f1.ok && f1.x === 11 && f1.y === -38, f1);
  check('mirrored with facing', m1.ok && m1.x === -11 && m1.flip, m1);
  const h = CharFX.attachmentPose(L, { attachment: 'tprop', costume: 'tchar_default', anim: walk, frame: 0, face: 1 });
  check('animation hides attachments', h.ok && h.hidden, h);
  const c = CharFX.attachmentPose(L, { attachment: 'tprop', costume: 'tchar_captive', anim: walk, frame: 0, face: 1 });
  check('costume without the held object refuses it', !c.ok && c.diagnostics[0].code === 'incompatible_attachment', c.diagnostics);
  const m = CharFX.attachmentPose(L, { attachment: 'tprop', costume: 'tchar_formal', anim: null, frame: 0, face: 1 });
  check('missing anchor is a diagnostic, never a guess', !m.ok && m.diagnostics[0].code === 'missing_anchor', m.diagnostics);
}

// ---- paired positions: synchronized placement and clean restoration
{
  const L = lib(), plan = CharFX.pairedPlan(L, 'tsit_together', { a: 'hero', b: 'npc' });
  const pos = CharFX.pairedPositions(plan, { x: 100, z: 20, face: -1 });
  check('track offsets follow the anchor facing', pos.b.x === 70 && pos.b.face === 1 && pos.a.x === 100, pos);
  const sup = CharFX.pairedPlan(L, 'tsupport', { supporter: 'hero', supported: 'npc' }, 'walk');
  const rest = CharFX.pairedPositions(sup, { x: 200, z: 10, face: 1 }, 'restore');
  check('restore places the supported character beside the supporter', rest.supported.x === 180 && rest.supported.z === 14, rest);
  check('combined plan carries the combined sheet frames', sup.combined.anim.frames.map(f => f.f).join() === 'p_walk0,p_walk1');
}

// ---- real content: every costume's default animation resolves; Alex's captivity/hospital costume never plays hoodie art
{
  const root = path.resolve(__dirname, '../..');
  const dir = (sub, suf) => Object.fromEntries(fs.readdirSync(path.join(root, 'content', sub)).filter(f => f.endsWith('.' + suf + '.json') && !f.startsWith('_')).map(f => { const j = JSON.parse(fs.readFileSync(path.join(root, 'content', sub, f), 'utf8')); return [j.id, j]; }));
  const L = CharFX.library({ META: JSON.parse(fs.readFileSync(path.join(root, 'art/atlases/prototype/atlas_meta.json'), 'utf8')), COSTUMES: dir('costumes', 'costume'),
    ACTIONS: dir('actions', 'action'), PAIRED: dir('paired_actions', 'paired'), ATTACH: dir('attachments', 'attachment'), PORT: JSON.parse(fs.readFileSync(path.join(root, 'art/atlases/prototype/portraits.json'), 'utf8')) });
  const bad = Object.keys(L.COSTUMES).filter(c => !CharFX.resolveAnimation(L, c, 'idle').ok);
  check('content: every costume resolves idle (own, substitute or hold policy)', bad.length === 0, bad);
  const r = CharFX.resolveAnimation(L, 'alex_hospital_gown', 'cast');
  check('content: hospital Alex asked to cast plays hospital idle, never hoodie frames', r.via === 'fallback' && r.costume === 'alex_hospital_gown', r.via);
  check('content: tank-top portraits keep the legacy prefix', CharFX.resolvePortrait(L, 'alex', 'alex_tank_top', 'smirk').key === 'tank_top_smirk' && CharFX.resolvePortrait(L, 'alex', 'alex_hoodie', 'smirk').key === 'smirk');
  const p = CharFX.pairedPlan(L, 'evan_supports_alex', { supporter: 'hero', supported: 'alex_hospital' }, 'walk');
  check('content: Evan supporting Alex resolves the combined walk', p.ok && p.combined.anim.frames.length === 6, p.diagnostics);
  check('content: Evan casts with his own sketch identity, Alex with shadows', CharFX.resolveAction(L, 'evan', 'evan_default', 'cast').fx === 'pencil_sketch' && CharFX.resolveAction(L, 'alex', 'alex_hoodie', 'cast').fx === 'shadow_manifestation');
}

for (const c of checks) console.log((c.ok ? 'PASS ' : 'FAIL ') + c.name + (c.ok ? '' : ' ' + JSON.stringify(c.got)));
console.log(`${checks.filter(c => c.ok).length}/${checks.length} checks passed (charfx node)`);
process.exitCode = checks.every(c => c.ok) ? 0 : 1;
