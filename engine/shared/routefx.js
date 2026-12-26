/* Shadows 2D campaign routes (design/rules/act2-systems.md "Routes"): Evan, Alex and Sophetia each keep their own place,
 * inventory, money, goal and followers; levels and Arts already live per character. Pure bookkeeping: the engine takes and
 * restores the snapshots. Which hub order is allowed is author decision A1 (open), so `order` is a data parameter. */
const RouteFX = (() => {
  'use strict';
  const FIELDS = ['level', 'cp', 'goal', 'inv', 'marks', 'earned', 'roster', 'rosters', 'party', 'followers'];
  const copy = x => x === undefined ? undefined : JSON.parse(JSON.stringify(x));
  const make = (leads, o) => ({ v: 1, active: null, order: (o && o.order) || 'free', leads: Object.fromEntries(leads.map(l => [l, { hub: 0, hubs: (o && o.hubs) || 5, done: false, snap: null }])) });
  function snapshot(save) { const s = {}; for (const k of FIELDS) if (save[k] !== undefined) s[k] = copy(save[k]); return s; }
  // may this lead be played now? "tiered": nobody starts hub N+1 before every lead has finished hub N
  function canPlay(R, lead) {
    const L = R.leads[lead]; if (!L || L.done) return false;
    return R.order !== 'tiered' || L.hub <= Math.min(...Object.values(R.leads).map(x => x.done ? Infinity : x.hub));
  }
  const playable = R => Object.keys(R.leads).filter(l => canPlay(R, l));
  function store(R, lead, save) { if (R.leads[lead]) R.leads[lead].snap = snapshot(save); }
  /* the save object that puts `lead` in control: shared story flags and characters from `save`, everything else from the
   * lead's own snapshot (or `entry`, where the route starts). Never copies another lead's items, money, party or goal. */
  function resume(R, lead, save, entry) {
    const L = R.leads[lead], snap = L && L.snap, src = snap || entry; if (!src || !src.level) return null;
    const out = copy(save);
    for (const k of FIELDS) delete out[k];
    Object.assign(out, { inv: [], marks: 0, earned: 0, party: [lead], cp: null, goal: null }, copy(src), { hero: lead });
    return out;
  }
  function finishHub(R, lead) {
    const L = R.leads[lead]; if (!L || L.done) return { ok: false };
    L.hub++; if (L.hub >= L.hubs) { L.done = true; L.snap = null; }
    return { ok: true, done: L.done, all: allDone(R), next: playable(R) };
  }
  const allDone = R => Object.values(R.leads).every(l => l.done);
  const cond = (R, v) => { if (!R) return false; if (v.all_done != null) return allDone(R) === !!v.all_done; const L = R.leads[v.lead]; if (!L) return false;
    if (v.done != null && L.done !== !!v.done) return false; if (v.hub_gte != null && L.hub < v.hub_gte) return false; if (v.playable != null && canPlay(R, v.lead) !== !!v.playable) return false; if (v.active != null && (R.active === v.lead) !== !!v.active) return false; return true; };
  return { FIELDS, make, snapshot, canPlay, playable, store, resume, finishHub, allDone, cond };
})();
if (typeof module !== 'undefined') module.exports = RouteFX;
