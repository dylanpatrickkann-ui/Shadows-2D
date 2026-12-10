/* Shadows 2D followers (Phase 7A; design/rules/followers.md).
 *
 * Pure steering and bookkeeping (no DOM, no engine globals), inlined by tools/build_prototype.py at
 * "@include engine/shared/followfx.js" and required by node tests (tests/phase7/followfx_node.cjs). The engine owns the
 * NPC object, its drawing and animation (existing NPC code), collision (env.blocked) and room membership.
 *
 * A follower is a story NPC that walks after the controlled character. It is NOT a party member: it is never
 * controllable, has no combat stats, never enters S.party and never fights. Record (saved in S.followers):
 *   {id, state, room, x, z, face, dist, speed, transitions, avail, dest, tpl}
 *   state: follow | wait | goto | separated | dismissed
 *   transitions: may it change rooms with the leader (only where explicitly permitted: true | [room ids])
 *   avail: optional condition; while false the follower holds where it is (conditional availability)
 *   dest: {room, x, z, marker} for goto (named destination markers resolve in the engine)
 *   tpl: the NPC data it was created from (so it can be re-created after a load, a room change or a hand-over)
 * Movement is a straight steer toward a slot behind the leader with axis sliding along obstacles; a follower that stays
 * blocked (narrow passage) or falls too far behind rejoins at the nearest free slot behind the leader. No pathfinding.
 */
const FollowFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.follower/1';
  const STATES = ['follow', 'wait', 'goto', 'separated', 'dismissed'];
  const DEF = { dist: 48, speed: 210, catchup: 520, stuck_s: 1.2, arrive: 10 };   // runtime px; speed = the hero's walking speed
  function make(id, tpl, at, o) {
    o = o || {};
    return { id, state: 'follow', room: at.room, x: at.x, z: at.z, face: at.face || 1, dist: o.distance || DEF.dist, speed: o.speed || DEF.speed,
      transitions: o.transitions == null ? false : o.transitions, avail: o.if || null, dest: null, stuck: 0, tpl };
  }
  const canTransit = (f, room) => f.transitions === true || (Array.isArray(f.transitions) && f.transitions.includes(room));
  // candidate slots behind the leader (then beside, then ahead) at the follow distance
  function slots(f, L) {
    const b = -(L.face || 1), d = f.dist;
    return [[b * d, 0], [b * d, d * .5], [b * d, -d * .5], [0, d * .6], [0, -d * .6], [-b * d, 0], [b * d * 2, 0]].map(([dx, dz]) => ({ x: L.x + dx, z: L.z + dz }));
  }
  function freeSlot(f, L, env) { for (const s of slots(f, L)) if (!env.blocked(s.x, s.z)) return s; return { x: L.x, z: L.z }; }
  // one movement step toward (tx, tz); slides along an axis when the direct move is blocked
  function steer(f, tx, tz, sp, dt, env) {
    const dx = tx - f.x, dz = tz - f.z, d = Math.hypot(dx, dz);
    if (d < 1e-6) return { moved: false, d };
    const k = Math.min(1, sp * dt / d), nx = f.x + dx * k, nz = f.z + dz * k;
    if (!env.blocked(nx, nz)) { f.x = nx; f.z = nz; }
    else if (Math.abs(dx) > .5 && !env.blocked(nx, f.z)) f.x = nx;
    else {
      // blocked along x: step sideways (in depth) at full speed to get round the obstacle's end
      const st = sp * dt, side = Math.abs(dz) > st ? Math.sign(dz) : (f.side || 1);
      if (!env.blocked(f.x, f.z + side * st)) { f.z += side * st; f.side = side; }
      else if (!env.blocked(f.x, f.z - side * st)) { f.z -= side * st; f.side = -side; }
      else return { moved: false, d, progress: 0, blocked: true };
    }
    if (Math.abs(dx) > 2) f.face = dx > 0 ? 1 : -1;
    const d2 = Math.hypot(tx - f.x, tz - f.z);
    return { moved: true, d, progress: d - d2 };
  }
  /* One frame. L = leader {x, z, face, room}; env = {blocked(x, z), dt, cond(c)}. Returns events:
   *   {walking, arrived (goto reached), rejoined (caught up by relocation), held (unavailable)} */
  function step(f, L, env) {
    const dt = env.dt || 1 / 60, ev = { walking: false };
    if (f.state === 'dismissed' || f.state === 'wait' || f.state === 'separated') { f.stuck = 0; return ev; }
    if (f.avail && env.cond && !env.cond(f.avail)) { ev.held = true; return ev; }
    if (f.state === 'goto') {
      if (!f.dest || f.dest.room !== f.room) return ev;   // destination in another room: the engine moves it on a transition
      const r = steer(f, f.dest.x, f.dest.z, f.speed, dt, env);
      ev.walking = r.moved;
      if (r.d <= DEF.arrive) { f.state = 'wait'; ev.arrived = f.dest.marker || true; f.stuck = 0; return ev; }
      f.stuck = r.blocked || r.progress < f.speed * dt * .25 ? f.stuck + dt : 0;
      if (f.stuck > DEF.stuck_s * 2) { f.x = f.dest.x; f.z = f.dest.z; f.state = 'wait'; f.stuck = 0; ev.arrived = f.dest.marker || true; ev.rejoined = true; }
      return ev;
    }
    // follow: only in the leader's room
    if (f.room !== L.room) return ev;
    const g = slots(f, L)[0], d = Math.hypot(L.x - f.x, L.z - f.z);
    if (d > DEF.catchup) { const s = freeSlot(f, L, env); f.x = s.x; f.z = s.z; f.stuck = 0; ev.rejoined = true; return ev; }
    if (d <= f.dist * 1.15) { f.stuck = 0; if (Math.abs(L.x - f.x) > 4) f.face = L.x > f.x ? 1 : -1; return ev; }
    const sp = f.speed * (d > f.dist * 3 ? 1.6 : 1);
    const r = steer(f, g.x, g.z, sp, dt, env);
    ev.walking = r.moved;
    f.stuck = r.blocked || r.progress < sp * dt * .25 ? f.stuck + dt : 0;   // no real progress (pinned, or sliding in circles) counts as stuck
    if (f.stuck > DEF.stuck_s) { const s = freeSlot(f, L, env); f.x = s.x; f.z = s.z; f.stuck = 0; ev.rejoined = true; }
    return ev;
  }
  /* Leader changed room: followers that may transit come along (placed at a free slot behind the leader's arrival);
   * the others stay behind as `separated`. Returns [{id, moved, separated}]. Never duplicates, never deletes. */
  function transition(list, from, to, L, env) {
    const out = [];
    for (const f of list) {
      if (f.state === 'dismissed' || f.room !== from) continue;
      if (f.state === 'follow' && canTransit(f, to) && (!f.avail || !env.cond || env.cond(f.avail))) {
        f.room = to; const s = freeSlot(f, L, env); f.x = s.x; f.z = s.z; f.stuck = 0; out.push({ id: f.id, moved: true });
      } else if (f.state === 'follow') { f.state = 'separated'; out.push({ id: f.id, separated: true }); }
    }
    return out;
  }
  // scripted control
  function command(f, cmd, arg) {
    if (cmd === 'dismiss') f.state = 'dismissed';
    else if (cmd === 'wait') f.state = 'wait';
    else if (cmd === 'follow') { f.state = 'follow'; f.stuck = 0; }
    else if (cmd === 'goto') { f.state = 'goto'; f.dest = arg; f.stuck = 0; }
    else if (cmd === 'place') { f.room = arg.room; f.x = arg.x; f.z = arg.z; if (f.state === 'separated' || f.state === 'goto') f.state = 'wait'; }
    else return false;
    return true;
  }
  // reunion: a separated or waiting follower in the leader's room rejoins when the leader comes close
  function reunite(f, L, radius) { if ((f.state === 'separated') && f.room === L.room && Math.hypot(L.x - f.x, L.z - f.z) <= (radius || 70)) { f.state = 'follow'; return true; } return false; }
  // condition {"follower": {"id", "state": s | [s], "room": id, "with_leader": bool}}
  function cond(v, list, L) {
    const f = list.find(x => x.id === v.id);
    if (!f) return v.state === 'none' || (Array.isArray(v.state) && v.state.includes('none'));
    if (v.state != null && !(Array.isArray(v.state) ? v.state.includes(f.state) : f.state === v.state)) return false;
    if (v.room != null && f.room !== v.room) return false;
    if (v.with_leader != null && (f.room === L.room && f.state !== 'dismissed') !== !!v.with_leader) return false;
    return true;
  }
  const save = list => list.map(f => Object.assign({}, f, { stuck: 0, side: undefined }));
  return { VERSION, STATES, DEF, make, step, transition, command, reunite, cond, save, canTransit, freeSlot };
})();
if (typeof module !== 'undefined') module.exports = FollowFX;
