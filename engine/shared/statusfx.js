/* Shadows 2D status effects (design/rules/act2-systems.md "Status effects"; source book-one-status-effects.md).
 * Pure lifecycle module (no DOM, no engine globals), inlined by tools/build_prototype.py and required by
 * tests/act2/act2_modules_node.cjs. A target holds a plain map {id: {t, T, acc, mag}}; definitions are data.
 * The same status never stacks: equal refreshes, stronger replaces, weaker is ignored. Different ones coexist. */
const StatusFX = (() => {
  'use strict';
  const KEYS = ['move', 'attack_speed', 'physical_out', 'magic_out', 'eldritch_out', 'damage_out', 'damage_in', 'eldritch_in',
    'accuracy', 'dodge', 'sanity_regen', 'sanity_cost', 'mana_cost', 'resource_cost'];
  // ctx: {warlock, eldritch, mechanical, mana, boss, resist(kind) -> 0..1, immune(id) -> bool, imm: control immunity left (s)}
  const side = (d, ctx) => (ctx.warlock ? d.warlock : d.other) || null;
  function refuses(d, id, ctx) {
    if (ctx.immune && ctx.immune(id)) return 'immune';
    const im = d.immune || [];
    if ((im.includes('mechanical') && ctx.mechanical) || (im.includes('warlock') && ctx.warlock)) return 'immune';
    if (d.requires === 'mana' && !ctx.mana) return 'no_mana';
    if (d.requires === 'eldritch_user' && !(ctx.warlock || ctx.eldritch)) return 'not_eldritch';
    if ((d.tags || []).includes('hard_control') && ctx.imm > 0) return 'control_immunity';
    return null;
  }
  function apply(R, map, id, o, ctx) {
    o = o || {}; ctx = ctx || {};
    const d = R.statuses[id]; if (!d) return { ok: false, reason: 'unknown' };
    const no = refuses(d, id, ctx); if (no) return { ok: false, reason: no };
    if (d.needs_magnitude && !(o.magnitude > 0)) return { ok: false, reason: 'needs_magnitude' };
    let T = o.duration != null ? o.duration : d.duration_s;
    if (!(T > 0)) return { ok: false, reason: 'needs_duration' };
    const tags = d.tags || [];
    if (ctx.resist && (tags.includes('control') || tags.includes('hard_control') || id === 'slowed')) {
      T *= 1 - Math.min(1, ctx.resist(id === 'rooted' ? 'root' : id === 'slowed' ? 'slow' : 'stun') || 0);
      if (T <= 1e-6) return { ok: false, reason: 'resisted' };
    }
    const mag = o.magnitude != null ? o.magnitude : 1, cur = map[id];
    if (cur && cur.mag > mag + 1e-9) return { ok: false, reason: 'weaker' };
    if (cur) { cur.t = cur.mag < mag ? T : Math.max(cur.t, T); cur.T = cur.t; cur.mag = mag; return { ok: true, refreshed: true }; }
    map[id] = { t: T, T, acc: 0, mag };
    if (id === 'intoxicated') delete map.hangover;   // prototype default: drinking again replaces the hangover
    return { ok: true };
  }
  /* host: {dot(id, hpFraction), heal(hpFraction), sanity(delta), mana(fraction), expired(id)} */
  function tick(R, map, dt, ctx, host) {
    const step = R.tick_s || 1;
    for (const id of Object.keys(map)) {
      const s = map[id], d = R.statuses[id]; if (!s) continue;
      if (!d) { delete map[id]; continue; }
      const run = Math.min(dt, s.t); s.t -= dt; s.acc += run;
      const S = side(d, ctx) || {}, dot = d.dot || S.dot;
      while (s.acc >= step - 1e-6) {
        s.acc -= step;
        if (dot) { let f = dot.hp_fraction_per_s * step; if (ctx.boss) f = Math.min(f, R.boss_dot_cap_fraction_per_s * step); host.dot && host.dot(id, f); }
        if (d.heal_from_magnitude && host.heal) host.heal(s.mag * step);
        if (S.sanity_per_s && host.sanity) host.sanity(S.sanity_per_s * step);
        if (d.mana && host.mana) host.mana(d.mana.fraction_per_s * step);
      }
      if (s.t <= 1e-6 && map[id] === s) { delete map[id]; host.expired && host.expired(id); if (d.then) apply(R, map, d.then, {}, ctx); }
    }
  }
  function mods(R, map, ctx) {
    const m = { no_move: false, no_act: false, no_conventional_cast: false }; for (const k of KEYS) m[k] = 1;
    for (const id in map) {
      const d = R.statuses[id]; if (!d) continue;
      for (const src of [d.mods, (side(d, ctx || {}) || {}).mods]) for (const k in src || {}) m[k] *= src[k];
      if (d.magnitude_mod) m[d.magnitude_mod.key] *= Math.max(0, 1 + d.magnitude_mod.sign * map[id].mag);
      if (d.no_move) m.no_move = true; if (d.no_act) m.no_act = true; if (d.no_conventional_cast) m.no_conventional_cast = true;
    }
    return m;
  }
  // cure by id or by tag. A purification (tag "magical") never removes "bound": that status carries the tag "chain".
  function cure(R, map, v) {
    const out = [], ids = v.ids || [], tags = v.tags || [];
    for (const id of Object.keys(map)) { const d = R.statuses[id]; if (ids.includes(id) || (d && tags.some(q => (d.tags || []).includes(q)))) { delete map[id]; out.push(id); } }
    return out;
  }
  return { KEYS, apply, tick, mods, cure, refuses };
})();
if (typeof module !== 'undefined') module.exports = StatusFX;
