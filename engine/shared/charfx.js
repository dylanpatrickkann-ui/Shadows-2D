/* Shadows 2D character & animation framework (shadows2d.charfx/1). design/rules/character-appearance.md
 *
 * One pure module (no DOM, no engine globals) used by three hosts:
 *   - the engine: tools/build_prototype.py inlines this file into engine/prototype/index.html at the
 *     "@include engine/shared/charfx.js" marker of index.code.html;
 *   - Shadows 2D Studio: the Animation Workbench loads it from /shared/charfx.js;
 *   - tests: node require()s it (tests/charfx/charfx_node.cjs).
 * tools/charfx.py mirrors the resolution rules for validation and coverage reports; tests/charfx/vectors.json is the
 * conformance suite both implementations must pass.
 *
 * Concepts: a CHARACTER (gameplay identity: stats, abilities, progression, CHARS) is separate from a COSTUME (one
 * appearance of that character: runtime sheet, animations, portraits, anchors, held objects). Switching costume never
 * touches gameplay data. Animations resolve inside the costume, through explicit substitutions or explicit
 * inheritance only; a missing animation produces a diagnostic and the costume's own fallback policy, never another
 * costume's art by accident.
 */
const CharFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.charfx/1';
  // Animation priorities (higher wins). Locomotion < interaction < emote < combat/cast < reaction < cinematic < incapacitated < death.
  const PRIORITY = { idle: 0, locomotion: 0, interaction: 10, emote: 15, combat: 20, cast: 20, reaction: 30, cinematic: 40, incapacitated: 50, death: 60 };
  const DEFAULT_FPS = { hero: 7, npc: 4, cast: 4 };   // the engine's legacy defaults per sheet kind (drawHeroUnscaled / npcSheetFrame)
  const FALLBACKS = ['idle', 'hold', 'none', 'error'];

  // ---------------------------------------------------------------- unified animation metadata
  // Canonical record: {id, frames:[{f, ms, anchors?, events?}], loop, hold_last, speed, mirror, interruptible, priority,
  //   on_complete, markers:{name: frameIndex}, total_ms, logical_scale, source}
  function normalizeAnim(id, raw, ctx) {
    ctx = ctx || {};
    const fps = raw.fps || ctx.fps || DEFAULT_FPS[ctx.kind || 'hero'];
    const base = 1000 / fps, dur = raw.durations || null, holds = raw.hold_frames || {};
    const frames = (raw.frames || []).map((fr, i) => {
      const o = typeof fr === 'string' ? { f: fr } : { ...fr };
      if (o.ms == null) o.ms = dur && dur[i] != null ? dur[i] : base;
      if (holds[i] != null) o.ms += holds[i];
      return o;
    });
    const hold = raw.hold_last != null ? !!raw.hold_last : !!ctx.hold_last;
    const loop = raw.loop != null ? !!raw.loop : !(hold || raw.once);
    const total = frames.reduce((a, f) => a + f.ms, 0);
    return {
      id, frames, loop, hold_last: hold, speed: raw.speed || 1,
      mirror: raw.mirror || (ctx.no_mirror ? 'never' : 'auto'),
      interruptible: raw.interruptible != null ? !!raw.interruptible : true,
      priority: typeof raw.priority === 'number' ? raw.priority : PRIORITY[raw.priority] ?? 0,
      on_complete: raw.on_complete || (hold ? 'hold' : loop ? 'loop' : 'restore'),
      markers: raw.markers || {}, anchors: raw.anchors || {}, attachments: raw.attachments || null,
      gameplay_timing: raw.gameplay_timing || null,   // documentation only: combat timing lives in abilities/rules, never here
      total_ms: total, logical_scale: 1 / (ctx.res || 1), source: raw.source || ctx.source || 'authored',
      shadow: raw.shadow != null ? !!raw.shadow : !ctx.no_shadow,
    };
  }

  // Animations of a legacy atlas meta (atlas_meta.json entry, or a cast actor inside "chars"): explicit "anims" +
  // "fps" + "hold_last" + "no_mirror" + "no_shadow"; hero-format sheets without "anims" derive them from frame names.
  function sheetAnims(meta, actor, kind) {
    const out = {}, A = actor ? (meta.chars || {})[actor] || {} : meta;
    const fps = A.fps || {}, hold = A.hold_last || [], nm = A.no_mirror, ns = A.no_shadow || [], res = meta.res || 1;
    const mk = (id, frames, derived) => normalizeAnim(id, { frames, fps: fps[id] }, {
      kind: kind || (actor ? 'cast' : 'hero'), hold_last: hold.includes(id), res,
      no_mirror: nm === true || (Array.isArray(nm) && nm.includes(id)), no_shadow: ns.includes(id),
      source: derived ? 'legacy:names' : 'legacy:anims' });
    if (!actor && (kind || 'hero') === 'hero') {   // hero sheets: <name><n> frame runs are animations (idle0..6, walk0..7)
      const groups = {};
      for (const n of meta.names || []) { const m = /^([a-z].*?[a-z_])(\d+)$/.exec(n); const id = m ? m[1].replace(/_$/, '') : n; (groups[id] ||= []).push(n); }
      for (const id in groups) out[id] = mk(id, groups[id].sort((a, b) => +(a.match(/\d+$/) || [0])[0] - +(b.match(/\d+$/) || [0])[0]), true);
    }
    for (const id in A.anims || {}) out[id] = mk(id, A.anims[id], false);
    return out;
  }

  // ---------------------------------------------------------------- library
  // data: {META, COSTUMES, ACTIONS, PAIRED, ATTACH, PORT, CHARS}
  function library(data) {
    const L = { version: VERSION, META: data.META || {}, COSTUMES: data.COSTUMES || {}, ACTIONS: data.ACTIONS || {},
      PAIRED: data.PAIRED || {}, ATTACH: data.ATTACH || {}, PORT: data.PORT || {}, CHARS: data.CHARS || {},
      byChar: {}, actors: {}, sheets: {}, diagnostics: [], seen: new Set(), onDiagnostic: null };
    for (const id in L.COSTUMES) {
      const c = L.COSTUMES[id]; (L.byChar[c.character] ||= []).push(id);
      for (const a of (c.legacy || {}).actors || []) L.actors[a] = { character: c.character, costume: id };
    }
    return L;
  }
  function diag(L, d) {
    const key = [d.code, d.costume, d.anim, d.action, d.character, d.attachment, d.paired].join('|');
    if (L.seen.has(key)) return d; L.seen.add(key); L.diagnostics.push(d); if (L.onDiagnostic) try { L.onDiagnostic(d); } catch (e) { /* host */ }
    return d;
  }

  // The runtime sheet of a costume: canonical animations (sheet anims merged in order, then authored overrides) and
  // the logical geometry. sheet: {kind: hero|npc|cast, atlas: <META key>, actor?: <cast actor>, merge?: [META keys]}
  function sheetOf(L, costumeId) {
    if (L.sheets[costumeId]) return L.sheets[costumeId];
    const c = L.COSTUMES[costumeId]; if (!c) return null;
    const s = c.sheet || {}, kind = s.kind || 'hero', meta = s.actor ? L.META[s.atlas] : L.META[s.atlas];
    const r = { costume: costumeId, kind, atlas: s.atlas, actor: s.actor || null, anims: {}, frames: new Set(), present: !!meta, res: 1, cell: null, anchor: null };
    if (meta) {
      const res = meta.res || 1; r.res = res;
      // the engine's loadAtlas converts a dense meta to logical units in place (acell/acw keep the atlas cell)
      if (meta.acell) { r.cell = [meta.cw || meta.cell, meta.cell]; r.anchor = [meta.ax, meta.ay]; }
      else { r.cell = [(meta.cw || meta.cell) / res, meta.cell / res]; r.anchor = [meta.ax / res, meta.ay / res]; }
      for (const n of meta.names || []) r.frames.add(n);
      Object.assign(r.anims, sheetAnims(meta, s.actor, kind));
      for (const m of s.merge || []) { const mm = L.META[m]; if (!mm) continue; for (const n of mm.names || []) r.frames.add(n); Object.assign(r.anims, sheetAnims(mm, null, 'hero')); }
    }
    for (const id in c.animations || {}) {
      const a = c.animations[id], base = r.anims[id];
      const raw = Array.isArray(a) ? { frames: a } : { ...a, frames: a.frames || (base ? base.frames.map(f => f.f) : []) };
      if (base && !a.fps && !a.durations && !a.frames) raw.durations = base.frames.map(f => f.ms);
      // an override of a legacy animation keeps its legacy playback (hold_last, mirror, shadow, timing) unless it says otherwise
      r.anims[id] = normalizeAnim(id, raw, { kind, res: r.res, source: 'costume', hold_last: base ? base.hold_last : false,
        no_mirror: base ? base.mirror === 'never' : false, no_shadow: base ? base.shadow === false : false });
    }
    const dims = c.dimensions || {};
    r.height = dims.height || null; r.width = dims.width || null;
    return (L.sheets[costumeId] = r);
  }

  // ---------------------------------------------------------------- identity and appearance
  const identityOf = (L, actorId) => (L.actors[actorId] && L.actors[actorId].character) || (L.CHARS[actorId] || L.byChar[actorId] ? actorId : null);
  function defaultCostume(L, character) {
    const ids = L.byChar[character] || []; return ids.find(id => L.COSTUMES[id].default) || ids[0] || null;
  }
  // state: {costume?, outfit? (legacy level appearance rule), actor? (legacy NPC id)}. Returns a costume id or null.
  function resolveCostume(L, character, state) {
    state = state || {};
    const own = id => id && L.COSTUMES[id] && L.COSTUMES[id].character === character;
    if (state.costume) { if (own(state.costume)) return state.costume; diag(L, { code: 'unknown_costume', severity: 'error', character, costume: state.costume }); }
    if (state.outfit) { const id = (L.byChar[character] || []).find(k => (L.COSTUMES[k].legacy || {}).outfit === state.outfit); if (id) return id; }
    if (state.actor && L.actors[state.actor] && L.actors[state.actor].character === character) return L.actors[state.actor].costume;
    return defaultCostume(L, character);
  }
  // Full appearance: the sheet, animation, portrait, facing and effects for one actor this frame.
  function resolveAppearance(L, character, state) {
    state = state || {};
    const costume = resolveCostume(L, character, state), sh = costume && sheetOf(L, costume);
    const anim = costume ? resolveAnimation(L, costume, state.animation || 'idle') : null;
    return {
      character, costume, sheet: sh ? { kind: sh.kind, atlas: sh.atlas, actor: sh.actor, present: sh.present } : null,
      animation: anim, facing: state.facing || 1,
      portrait: costume ? resolvePortrait(L, character, costume, state.expression) : null,
      effects: [...(state.effects || [])], manifestation: state.manifestation || null,
      condition: state.condition || null, equipment: state.equipment || [],
    };
  }

  // ---------------------------------------------------------------- animation resolution
  // opts.strict: no fallback (actions use it to try candidates). Returns
  // {ok, anim, costume, via: own|substitute|inherit|fallback, hold?, diagnostics}
  function resolveAnimation(L, costumeId, animId, opts) {
    opts = opts || {};
    const c = L.COSTUMES[costumeId]; const out = { ok: false, anim: null, costume: costumeId, via: null, requested: animId, diagnostics: [] };
    if (!c) { out.diagnostics.push(diag(L, { code: 'unknown_costume', severity: 'error', costume: costumeId, anim: animId })); return out; }
    const own = sheetOf(L, costumeId);
    const found = (sh, id) => sh && sh.anims[id] && sh.anims[id].frames.length && sh.anims[id].frames.every(f => sh.frames.has(f.f) || !sh.present) ? sh.anims[id] : null;
    let a = found(own, animId);
    if (a) return Object.assign(out, { ok: true, anim: a, via: 'own' });
    const sub = (c.substitute || {})[animId];
    if (sub && sub !== animId && (a = found(own, sub))) return Object.assign(out, { ok: true, anim: a, via: 'substitute', substitute: sub });
    for (const inh of c.inherits || []) {
      if (!(inh.animations || []).includes(animId)) continue;
      const p = L.COSTUMES[inh.from];
      if (!p || p.character !== c.character) { out.diagnostics.push(diag(L, { code: 'invalid_inheritance', severity: 'error', costume: costumeId, anim: animId, from: inh.from })); continue; }
      if ((a = found(sheetOf(L, inh.from), animId))) return Object.assign(out, { ok: true, anim: a, costume: inh.from, via: 'inherit', from: inh.from });
    }
    out.diagnostics.push(diag(L, { code: 'missing_animation', severity: 'warn', costume: costumeId, character: c.character, anim: animId }));
    if (opts.strict) return out;
    const policy = (c.fallback || {}).missing_animation || 'idle';
    if (policy === 'idle' && animId !== 'idle' && (a = found(own, 'idle'))) return Object.assign(out, { ok: true, anim: a, via: 'fallback', fallback: 'idle' });
    if (policy === 'hold') return Object.assign(out, { ok: true, anim: null, via: 'fallback', fallback: 'hold', hold: true });
    if (policy === 'error') out.diagnostics.push(diag(L, { code: 'missing_animation_fatal', severity: 'error', costume: costumeId, anim: animId }));
    return out;
  }
  // Animation ids a costume can play (own + substitutes + explicit inheritance), for reports and the workbench.
  function costumeAnimations(L, costumeId) {
    const c = L.COSTUMES[costumeId], own = sheetOf(L, costumeId), out = {};
    if (!c || !own) return out;
    for (const id in own.anims) out[id] = { via: 'own', costume: costumeId };
    for (const k in c.substitute || {}) if (!out[k] && own.anims[c.substitute[k]]) out[k] = { via: 'substitute', costume: costumeId, substitute: c.substitute[k] };
    for (const inh of c.inherits || []) for (const id of inh.animations || []) { const p = inh.from && sheetOf(L, inh.from); if (!out[id] && p && p.anims[id] && L.COSTUMES[inh.from].character === c.character) out[id] = { via: 'inherit', costume: inh.from }; }
    return out;
  }

  // ---------------------------------------------------------------- semantic actions
  // costume.actions[action] (string anim id or {anim, prop, fx, expression}) wins; else the action's "candidates" in order.
  function resolveAction(L, character, costumeId, actionId, params) {
    params = params || {};
    const A = L.ACTIONS[actionId], c = L.COSTUMES[costumeId];
    const out = { ok: false, action: actionId, character, costume: costumeId, anim: null, via: null, diagnostics: [] };
    if (!A) { out.diagnostics.push(diag(L, { code: 'unknown_action', severity: 'error', action: actionId, character })); return out; }
    if (!c) { out.diagnostics.push(diag(L, { code: 'unknown_costume', severity: 'error', costume: costumeId, action: actionId })); return out; }
    const map = (c.actions || {})[actionId], spec = typeof map === 'string' ? { anim: map } : map || null;
    const tries = spec ? [spec.anim] : (A.candidates || [actionId]);
    for (const id of tries) {
      const r = resolveAnimation(L, costumeId, id, { strict: true });
      if (r.ok) {
        const kind = params.kind || A.kind || 'one_shot';
        return Object.assign(out, {
          ok: true, anim: r.anim, animId: id, via: spec ? 'costume' : 'candidate', source: r.via, sourceCostume: r.costume, kind,
          once: kind !== 'loop', hold: kind === 'hold' || (params.complete === 'hold'),
          priority: PRIORITY[A.priority] ?? (typeof A.priority === 'number' ? A.priority : PRIORITY.interaction),
          interruptible: A.interruptible !== false, lock: params.lock ?? A.lock_control ?? kind !== 'loop',
          prop: params.prop || (spec && spec.prop) || null, fx: (spec && spec.fx) || ((c.action_fx || {})[actionId]) || null,
          expression: params.expression || (spec && spec.expression) || A.expression || null,
          facing: params.facing || null, target: params.target || null,
          duration: params.duration != null ? params.duration : A.duration ?? null,
          complete: params.complete || A.on_complete || (kind === 'hold' ? 'hold' : 'restore'),
          participants: A.participants || null,
        });
      }
    }
    out.diagnostics.push(diag(L, { code: 'unresolved_action', severity: 'warn', action: actionId, character, costume: costumeId, tried: tries }));
    out.fallback = A.fallback || 'skip';
    return out;
  }

  // ---------------------------------------------------------------- portraits
  // costume.portraits: {set (default: character), prefix, map:{expression: key}, fallback: character_default | costume_neutral | none}
  // Explicit-use-only entries (".explicit") appear only when that expression is requested. Same rules as the legacy
  // engine (outfit prefix first, then the character's expression, then a non-explicit neutral).
  function resolvePortrait(L, character, costumeId, expression, opts) {
    opts = opts || {};
    const c = costumeId && L.COSTUMES[costumeId], P = (c && c.portraits) || {}, set = ((L.PORT || {}).chars || {})[P.set || character];
    if (!set) return null;
    const e = opts.override || expression || null, fb = P.fallback || 'character_default';
    const pick = (k, named) => { const v = k && set[k]; return v && (named || !v.explicit) ? { key: k, entry: v } : null; };
    let r = e && P.map && pick(P.map[e], true); if (r) return r;
    if (P.prefix) { r = pick(P.prefix + (e || 'neutral'), true); if (r) return r; }
    if (fb === 'none') return null;
    if (fb === 'costume_neutral') return P.prefix ? pick(P.prefix + 'neutral', false) : pick('neutral', false);
    r = e && pick(e, true); if (r) return r;
    return pick('neutral', false);
  }

  // ---------------------------------------------------------------- attachments
  // Anchor points are logical px relative to the feet anchor, for a right-facing frame (+x forward, -y up).
  // Lookup: frame anchors -> animation anchors -> costume anchors. Animations may hide (["*"] or ids) or override.
  function attachmentPose(L, q) {
    const A = L.ATTACH[q.attachment], c = L.COSTUMES[q.costume];
    const out = { ok: false, attachment: q.attachment, hidden: false, diagnostics: [] };
    if (!A || !c) { out.diagnostics.push(diag(L, { code: A ? 'unknown_costume' : 'unknown_attachment', severity: 'error', attachment: q.attachment, costume: q.costume })); return out; }
    if (!A.any_costume && !(c.held_objects || []).includes(q.attachment)) {
      out.diagnostics.push(diag(L, { code: 'incompatible_attachment', severity: 'warn', attachment: q.attachment, costume: q.costume })); return out; }
    const anim = q.anim || null, fr = anim && anim.frames[q.frame | 0] || null, cfg = (anim && anim.attachments) || {};
    if ((cfg.hide || []).includes('*') || (cfg.hide || []).includes(q.attachment)) return Object.assign(out, { ok: true, hidden: true });
    const ov = (cfg.override || {})[q.attachment] || {}, name = ov.anchor || q.anchor || A.anchor;
    const pt = (fr && fr.anchors && fr.anchors[name]) || (anim && anim.anchors && anim.anchors[name]) || (c.anchors || {})[name];
    if (!pt) { out.diagnostics.push(diag(L, { code: 'missing_anchor', severity: 'warn', attachment: q.attachment, costume: q.costume, anim: anim && anim.id, anchor: name })); return out; }
    const off = ov.offset || A.offset || [0, 0], f = (q.face || 1) > 0 ? 1 : -1, rot = (ov.rotate ?? A.rotate ?? 0) * f;
    return Object.assign(out, { ok: true, anchor: name, x: (pt[0] + off[0]) * f, y: pt[1] + off[1], flip: f < 0, rotate: rot,
      draw: ov.draw || A.draw || 'front', sprite: A.sprite, scale: A.scale || 1 });
  }

  // ---------------------------------------------------------------- controller (small state machine)
  // One per actor. Base state = gameplay animation chosen by the host. Requests carry a priority; lower priorities
  // never interrupt higher ones; non-interruptible states only yield to "force". One-shots complete and restore;
  // holds wait for release by their owner; every timed state has a watchdog so nothing can lock an actor.
  function controller(opts) {
    opts = opts || {};
    const C = {
      cur: null, t: 0, events: [], watchdog: opts.watchdog ?? 6, maxHold: opts.maxHold ?? 600, terminal: false,
      request(req) {
        const p = req.priority ?? (req.anim && req.anim.priority) ?? 0;
        if (C.terminal && !req.force) return { accepted: false, reason: 'terminal' };
        if (C.cur && !req.force) {
          if (C.cur.priority > p) return { accepted: false, reason: 'priority' };
          if (!C.cur.interruptible) return { accepted: false, reason: 'not_interruptible' };
        }
        if (C.cur) C.emit('interrupted', { by: req.state, reason: 'replaced' });
        const total = req.anim ? req.anim.total_ms / 1000 / (req.anim.speed || 1) : 0;
        C.cur = { state: req.state || 'action', anim: req.anim || null, priority: p, once: req.once ?? !(req.anim && req.anim.loop),
          hold: !!req.hold, interruptible: req.interruptible ?? true, owner: req.owner || null, t: 0, fired: {},
          max: req.maxDuration ?? (req.hold ? C.maxHold : req.duration != null ? req.duration + C.watchdog : total + C.watchdog),
          duration: req.duration ?? null, data: req.data || null, holding: false };
        if (req.state === 'death') C.terminal = true;
        C.emit('start', { state: C.cur.state });
        return { accepted: true };
      },
      update(dt) {
        const s = C.cur; if (!s) return;
        s.t += dt * ((s.anim && s.anim.speed) || 1);
        const a = s.anim, ms = s.t * 1000;
        if (a && a.markers) for (const m in a.markers) { const at = frameStart(a, a.markers[m]); if (!s.fired[m] && ms >= at) { s.fired[m] = 1; C.emit('marker', { name: m, state: s.state }); } }
        const len = s.duration != null ? s.duration : a ? a.total_ms / 1000 : 0;
        if (s.once && s.t >= len) {
          if (s.hold) { if (!s.holding) { s.holding = true; C.emit('holding', { state: s.state }); } }
          else return C.finish('complete');
        }
        if (s.t > s.max) { C.emit('watchdog', { state: s.state, t: s.t }); return C.finish('watchdog'); }
      },
      frame() { const s = C.cur; if (!s || !s.anim) return null; return frameAt(s.anim, s.t * 1000, s.once); },
      finish(reason) { const s = C.cur; if (!s) return; C.cur = null; C.emit(reason === 'complete' ? 'complete' : 'end', { state: s.state, reason, owner: s.owner, data: s.data }); },
      release(owner) { if (C.cur && (!owner || C.cur.owner === owner)) C.finish('released'); },
      interrupt(reason) { if (C.cur) { C.emit('interrupted', { state: C.cur.state, reason }); C.cur = null; } },
      reset(reason) { C.interrupt(reason || 'reset'); C.terminal = false; },
      locked() { return !!C.cur && C.cur.data && C.cur.data.lock; },
      emit(type, e) { C.events.push({ type, ...e }); if (C.events.length > 64) C.events.shift(); if (opts.on) try { opts.on(type, e); } catch (err) { /* host */ } },
    };
    return C;
  }
  function frameStart(a, idx) { let t = 0; for (let i = 0; i < Math.min(idx, a.frames.length); i++) t += a.frames[i].ms; return t; }
  // Frame at time ms: loops wrap, one-shots stop on the last frame.
  function frameAt(a, ms, once) {
    if (!a || !a.frames.length) return null;
    const total = a.total_ms || 1; let t = once || !a.loop ? Math.min(ms, total - 1e-6) : ((ms % total) + total) % total, i = 0;
    while (i < a.frames.length - 1 && t >= a.frames[i].ms) { t -= a.frames[i].ms; i++; }
    return { index: i, name: a.frames[i].f, frame: a.frames[i] };
  }

  // ---------------------------------------------------------------- synchronized multi-character actions
  // paired: {participants:{role:{character, costume?}}, mode: combined|tracks, combined:{costume, animations:{id: anim},
  //   represents:[roles], anchor_role}, tracks:{role:{action|anim, offset:[dx,dz], face: same|opposite, draw}},
  //   restore:{role:{offset:[dx,dz], face}}}
  // bindings: {role: actor key}. Returns a plan the host executes; the host never draws a represented participant.
  function pairedPlan(L, pairedId, bindings, animId) {
    const P = L.PAIRED[pairedId], out = { ok: false, id: pairedId, participants: [], combined: null, diagnostics: [] };
    if (!P) { out.diagnostics.push(diag(L, { code: 'unknown_paired_action', severity: 'error', paired: pairedId })); return out; }
    bindings = bindings || {};
    for (const role in P.participants) if (!bindings[role]) { out.diagnostics.push(diag(L, { code: 'unbound_role', severity: 'error', paired: pairedId, role })); return out; }
    const represented = new Set(P.mode === 'combined' ? (P.combined.represents || Object.keys(P.participants)) : []);
    for (const role in P.participants) {
      const R = P.participants[role], tr = (P.tracks || {})[role] || {};
      const costume = R.costume || defaultCostume(L, R.character);
      let anim = null;
      if (!represented.has(role)) {
        const r = tr.action ? resolveAction(L, R.character, costume, tr.action) : resolveAnimation(L, costume, (tr.animations || {})[animId] || tr.anim || animId || 'idle', { strict: true });
        if (!r.ok) { out.diagnostics.push(...r.diagnostics); out.diagnostics.push(diag(L, { code: 'paired_track_missing', severity: 'warn', paired: pairedId, role, anim: tr.anim || animId })); return out; }
        anim = r.anim;
      }
      out.participants.push({ role, actor: bindings[role], character: R.character, costume, hidden: represented.has(role), anim,
        offset: tr.offset || [0, 0], face: tr.face || 'same', draw: tr.draw ?? 0, restore: (P.restore || {})[role] || null });
    }
    if (P.mode === 'combined') {
      const C = P.combined, id = (C.animations || {})[animId || 'idle'] || animId || 'idle', r = resolveAnimation(L, C.costume, id, { strict: true });
      if (!r.ok) { out.diagnostics.push(...r.diagnostics); return out; }
      out.combined = { costume: C.costume, sheet: sheetOf(L, C.costume), anim: r.anim, animId: id, anchor_role: C.anchor_role || Object.keys(P.participants)[0], represents: [...represented] };
    }
    out.ok = true; out.loop = P.loop !== false; out.interruptible = P.interruptible !== false; out.duration = P.duration ?? null;
    return out;
  }
  // World positions of each participant from the anchor role's position (x, z, face); used both while the action
  // plays (tracks) and on restore (independent actors come back at their restore offsets, facing kept).
  function pairedPositions(plan, anchor, which) {
    const res = {}, f = anchor.face > 0 ? 1 : -1;
    for (const q of plan.participants) {
      const o = which === 'restore' ? (q.restore && q.restore.offset) || q.offset : q.offset;
      const face = (which === 'restore' && q.restore && q.restore.face) || q.face;
      res[q.role] = { x: anchor.x + o[0] * f, z: anchor.z + (o[1] || 0), face: face === 'opposite' ? -f : f };
    }
    return res;
  }

  // ---------------------------------------------------------------- coverage (used by the workbench; tools/charfx.py writes the reports)
  function costumeCoverage(L, costumeId, required) {
    const have = costumeAnimations(L, costumeId), missing = [], present = [];
    for (const id of required || []) (have[id] ? present : missing).push(id);
    return { costume: costumeId, animations: have, required: required || [], present, missing };
  }

  return { VERSION, PRIORITY, DEFAULT_FPS, FALLBACKS, diag, normalizeAnim, sheetAnims, library, sheetOf, identityOf, defaultCostume,
    resolveCostume, resolveAppearance, resolveAnimation, costumeAnimations, resolveAction, resolvePortrait, attachmentPose,
    controller, frameAt, frameStart, pairedPlan, pairedPositions, costumeCoverage };
})();
if (typeof module === 'object' && module && module.exports) module.exports = CharFX;
