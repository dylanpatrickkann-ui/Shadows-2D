/* Shadows 2D quest runtime (shadows2d.quest/1). design/rules/narrative.md "Quests"
 *
 * One pure module (no DOM, no engine globals) used by three hosts:
 *   - the engine: tools/build_prototype.py inlines it at the "@include engine/shared/questfx.js" marker; quest masters are
 *     injected as QUESTS (planning records are never injected);
 *   - Shadows 2D Studio: served at /shared/questfx.js;
 *   - tests: node require()s it (tests/questfx/questfx_node.cjs).
 * tools/questfx.py mirrors it for validation, the CLI and the progression simulator; tests/questfx/vectors.json is the
 * conformance suite both implementations must pass.
 *
 * State lives ONLY in the host's story flags (the engine's S.flags, saved by the existing save and checkpoint code):
 *   quest:<id>:active            started (accepted)
 *   quest:<id>:obj:<objective>   objective complete (latched)
 *   quest:<id>:done              completed           quest:<id>:failed    failed (only where designed)
 *   quest:<id>:paid              rewards granted for the current run (exactly once)
 *   quest:<id>:archived          archived in the journal
 *   quest:<id>:ev:<item>         readable evidence archived when its key item was cleaned up
 *   quest:<id>:run:<n>           completed runs (repeatable quests)
 *   quest:<id>:retry:<objective> an objective's fail_if fired and its retry ran (cleared when fail_if stops holding)
 * Derived states: unavailable | available | active | ready (to turn in) | completed | failed | archived.
 *
 * Host interface H: {quests, flags, cond(c), runEffects(list), hasItem(id), takeItem(id), party: [ids], level: id,
 *   set(flag), clear(flag), notify(kind, data)?}. set/clear default to writing H.flags.
 */
const QuestFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.quest/1';
  const K = (q, k) => 'quest:' + q + ':' + k;
  const STATES = ['unavailable', 'available', 'active', 'ready', 'completed', 'failed', 'archived'];
  // objective types and the trigger each derives when it names a target (only mechanics the engine already has)
  const TYPES = {
    talk: { on: t => t.npc ? ['npc', { npc: t.npc }] : t.dialogue ? ['dialogue_node', Object.assign({ dialogue: t.dialogue }, t.node ? { node: t.node } : {})] : null },
    reach: { on: t => t.room ? ['room_enter', Object.assign({ room: t.room }, t.level ? { level: t.level } : {})] : null },
    inspect: {}, discover: { cond: t => t.flag ? { flag: t.flag } : null },
    acquire: { cond: t => t.item ? { has_item: t.item } : null },
    deliver: {}, activate: {}, repair: {},
    use_utility: { on: t => t.utility ? ['utility', { utility: t.utility }] : null },
    defeat: { on: t => t.room ? ['encounter_clear', Object.assign({ room: t.room }, t.encounter ? { encounter: t.encounter } : {})] : null },
    clear_encounter: { on: t => t.room ? ['encounter_clear', Object.assign({ room: t.room }, t.encounter ? { encounter: t.encounter } : {})] : null },
    survive: { on: t => t.room ? ['encounter_clear', Object.assign({ room: t.room }, t.encounter ? { encounter: t.encounter } : {})] : null },
    complete_dialogue: { on: t => t.dialogue ? ['dialogue_node', Object.assign({ dialogue: t.dialogue }, t.node ? { node: t.node } : {})] : null },
    complete_cinematic: { on: t => t.cinematic ? ['cinematic_end', { cinematic: t.cinematic }] : null },
    complete_quest: { cond: t => t.quest ? { quest: { id: t.quest, state: 'completed' } } : null },
    condition: {},
    // Phase 7A (followers, design/rules/followers.md): escort completes when the follower arrives (room, optional marker);
    // protect completes on the encounter clear only while the follower is still with the leader (no NPC health exists).
    escort: { on: t => t.npc && t.room ? ['follower_arrive', Object.assign({ npc: t.npc, room: t.room }, t.marker ? { marker: t.marker } : {})] : null },
    protect: { on: t => t.room ? ['encounter_clear', Object.assign({ room: t.room }, t.encounter ? { encounter: t.encounter } : {})] : null,
               guard: t => t.npc ? { follower: { id: t.npc, with_leader: true } } : null },
  };

  const host = H => { if (!H.set) H.set = f => { H.flags[f] = 1; }; if (!H.clear) H.clear = f => { delete H.flags[f]; }; return H; };
  const Q = (H, id) => (H.quests || {})[id];
  const on = (H, f) => !!H.flags[f];
  const stagesOf = q => q.stages && q.stages.length ? q.stages : [{ id: 'main', objectives: q.objectives || [] }];
  const allObjectives = q => stagesOf(q).flatMap((s, si) => (s.objectives || []).map(o => Object.assign({ stage: s.id, si }, o)));
  const leadOk = (q, H) => !q.lead || !H.party || H.party.includes(q.lead);
  const objDone = (H, q, oid) => on(H, K(q.id, 'obj:' + oid));
  const triggerOf = o => o.on || (TYPES[o.type] && TYPES[o.type].on && o.target ? TYPES[o.type].on(o.target) : null);
  const condOf = o => o.complete_if || (TYPES[o.type] && TYPES[o.type].cond && o.target ? TYPES[o.type].cond(o.target) : null);
  // a trigger completes the objective only while its guard holds (`while`, or the one its type derives)
  const guardOf = o => o.while || (TYPES[o.type] && TYPES[o.type].guard && o.target ? TYPES[o.type].guard(o.target) : null);

  // a stage is satisfied when every required objective outside a group is done and every group has a done member
  function stageSatisfied(H, q, s) {
    const objs = s.objectives || [], groups = {};
    for (const o of objs) {
      if (o.group) { (groups[o.group] = groups[o.group] || []).push(o); continue; }
      if (!o.optional && !objDone(H, q, o.id)) return false;
    }
    for (const g in groups) if (!groups[g].some(o => objDone(H, q, o.id))) return false;
    return true;
  }
  function currentStage(H, q) { const S = stagesOf(q); for (let i = 0; i < S.length; i++) if (!stageSatisfied(H, q, S[i])) return i; return S.length; }
  function requiredDone(H, q) { return currentStage(H, q) >= stagesOf(q).length; }
  // an objective can progress when its quest is active, its stage is current or earlier and its requirements are done
  function objectiveOpen(H, q, o) {
    if (objDone(H, q, o.id)) return false;
    if (o.si > currentStage(H, q)) return false;
    for (const r of o.requires || []) if (!objDone(H, q, r)) return false;
    if (o.group) { const st = stagesOf(q)[o.si]; if ((st.objectives || []).some(x => x.group === o.group && x.id !== o.id && objDone(H, q, x.id))) return false; }   // an alternative already chosen
    return true;
  }

  function state(id, H) {
    host(H); const q = Q(H, id); if (!q) return 'unavailable';
    if (on(H, K(id, 'archived'))) return 'archived';
    if (on(H, K(id, 'done'))) return 'completed';
    if (on(H, K(id, 'failed'))) return 'failed';
    if (on(H, K(id, 'active'))) return requiredDone(H, q) && q.turn_in ? 'ready' : 'active';
    if (q.available_if && !H.cond(q.available_if)) return 'unavailable';
    return 'available';
  }

  function notify(H, kind, data) { if (H.notify) try { H.notify(kind, data); } catch (e) { /* presentation only */ } }

  function start(id, H) {
    host(H); const q = Q(H, id); const s = state(id, H);
    if (!q || s !== 'available') return false;
    H.set(K(id, 'active')); notify(H, 'quest', { quest: id, state: 'active' });
    runEffects(H, q.on_start);
    progress(H, q);
    return true;
  }
  function completeObjective(id, oid, H, force) {
    host(H); const q = Q(H, id); if (!q || state(id, H) !== 'active' && state(id, H) !== 'ready') return false;
    const o = allObjectives(q).find(x => x.id === oid); if (!o || objDone(H, q, oid)) return false;
    if (!force && !objectiveOpen(H, q, o)) return false;
    H.set(K(id, 'obj:' + oid)); notify(H, 'objective', { quest: id, objective: oid });
    runEffects(H, o.on_complete);
    if (o.group) for (const x of allObjectives(q)) if (x.group === o.group && x.id !== oid && x.on_skip) runEffects(H, x.on_skip);
    return true;
  }
  function cleanup(H, q, how) {
    for (const it of q.items || []) {
      const iid = typeof it === 'string' ? it : it.id, to = typeof it === 'object' && it.transfer_to;
      if (to && Q(H, to) && !['completed', 'failed', 'archived'].includes(state(to, H))) continue;   // ownership moves to the successor
      if (typeof it === 'object' && it.evidence && H.hasItem(iid)) H.set(K(q.id, 'ev:' + iid));
      if (H.hasItem(iid)) H.takeItem(iid);
    }
  }
  // the completion transaction: idempotent; rewards exactly once per run; quest items cleaned up with it
  function complete(id, H, force) {
    host(H); const q = Q(H, id); if (!q) return false;
    const s = state(id, H);
    if (s !== 'active' && s !== 'ready') return false;
    if (!force && !requiredDone(H, q)) return false;
    H.set(K(id, 'done'));
    cleanup(H, q, 'complete');
    if (!on(H, K(id, 'paid'))) { H.set(K(id, 'paid')); runEffects(H, q.rewards); }
    let n = 1; while (on(H, K(id, 'run:' + n))) n++; H.set(K(id, 'run:' + n));
    runEffects(H, q.on_complete);
    notify(H, 'quest', { quest: id, state: 'completed' });
    return true;
  }
  function fail(id, H) {
    host(H); const q = Q(H, id); const s = state(id, H);
    if (!q || !q.can_fail || (s !== 'active' && s !== 'ready')) return false;   // failure only where designed
    H.set(K(id, 'failed')); cleanup(H, q, 'fail'); runEffects(H, q.on_fail); notify(H, 'quest', { quest: id, state: 'failed' });
    return true;
  }
  function archive(id, H) { host(H); const s = state(id, H); if (s !== 'completed' && s !== 'failed') return false; H.set(K(id, 'archived')); return true; }
  // repeatable quests: a finished run returns to available (completed runs and rewards stay recorded per run)
  function reset(id, H) {
    host(H); const q = Q(H, id); if (!q || !q.repeatable) return false;
    const s = state(id, H); if (s !== 'completed' && s !== 'archived') return false;
    let runs = 0; while (on(H, K(id, 'run:' + (runs + 1)))) runs++;
    if (q.repeatable.max && runs >= q.repeatable.max) return false;
    for (const f of Object.keys(H.flags)) if (f.startsWith(K(id, '')) && !/:run:\d+$/.test(f) && !/:ev:/.test(f)) H.clear(f);
    return true;
  }
  function runEffects(H, list) { if (list && list.length && H.runEffects) H.runEffects(list); }

  // poll: auto starts, latched objective conditions, failure, completion without a turn-in
  function progress(H, q) {
    if (!leadOk(q, H)) return;
    const s = state(q.id, H);
    if (s !== 'active' && s !== 'ready') return;
    if (q.fail_if && H.cond(q.fail_if)) { fail(q.id, H); return; }
    // objective-level failure (Phase 7A): `retry` runs on_fail once per failure and keeps the objective open; otherwise the
    // quest fails (only where designed: can_fail). The retry latch clears when fail_if stops holding.
    for (const o of allObjectives(q)) {
      if (!o.fail_if) continue;
      const rk = K(q.id, 'retry:' + o.id);
      if (!objectiveOpen(H, q, o)) { if (on(H, rk)) H.clear(rk); continue; }
      if (!H.cond(o.fail_if)) { if (on(H, rk)) H.clear(rk); continue; }
      if (on(H, rk)) continue;
      H.set(rk); notify(H, 'objective_failed', { quest: q.id, objective: o.id, retry: !!o.retry }); runEffects(H, o.on_fail);
      if (!o.retry && fail(q.id, H)) return;
    }
    let changed = true, guard = 0;
    while (changed && guard++ < 32) {
      changed = false;
      for (const o of allObjectives(q)) {
        const c = condOf(o);
        if (c && objectiveOpen(H, q, o) && H.cond(c)) { completeObjective(q.id, o.id, H); changed = true; }
      }
    }
    if (!q.turn_in && requiredDone(H, q) && (!q.complete_if || H.cond(q.complete_if))) complete(q.id, H);
  }
  // Quests run in their own hub only (author, 2026-12-28): one of another level is neither polled, nor told what happens, nor listed. Its flags
  // stay, so coming back resumes it. A host without `here(quest)` (tests, tools) runs every quest.
  const isHere = (q, H) => !H.here || H.here(q);
  function tick(H) {
    host(H);
    for (const id in H.quests || {}) {
      const q = H.quests[id]; if (!isHere(q, H)) continue;
      if (q.start && q.start.when && leadOk(q, H) && state(id, H) === 'available' && H.cond(q.start.when)) start(id, H);
      progress(H, q);
    }
  }
  // event-style triggers (the engine's evHook types) complete objectives that name them
  function match(tr, data) { const P = tr[1] || {}; for (const k in P) if (P[k] !== data[k]) return false; return true; }
  let depth = 0;
  function hook(type, data, H) {
    if (depth > 6) return; depth++;
    try { hook1(type, data, H); } finally { depth--; }
  }
  function hook1(type, data, H) {
    host(H); data = Object.assign({ level: H.level }, data || {});
    for (const id in H.quests || {}) {
      const q = H.quests[id]; if (!isHere(q, H) || !leadOk(q, H)) continue;
      const s = state(id, H); if (s !== 'active' && s !== 'ready') continue;
      for (const o of allObjectives(q)) { const tr = triggerOf(o), g = guardOf(o); if (tr && tr[0] === type && match(tr, data) && objectiveOpen(H, q, o) && (!g || H.cond(g))) completeObjective(id, o.id, H); }
      progress(H, q);
    }
  }

  // effect {"quest": {...}}: start | objective (+ quest) | complete | fail | archive | reset
  function effect(v, H) {
    host(H); if (!v || typeof v !== 'object') return false;
    if (v.start) return start(v.start, H);
    if (v.objective) return completeObjective(v.quest, v.objective, H, !!v.force);
    if (v.complete) return complete(v.complete, H, !!v.force);
    if (v.fail) return fail(v.fail, H);
    if (v.archive) return archive(v.archive, H);
    if (v.reset) return reset(v.reset, H);
    return false;
  }
  // conditions {"quest": {"id", "state": s | [s...]}} and {"objective": {"quest", "id", "done": true}}
  function cond(k, v, H) {
    host(H);
    if (k === 'quest') { const s = state(v.id, H), want = v.state == null ? 'completed' : v.state; return Array.isArray(want) ? want.includes(s) : s === want; }
    if (k === 'objective') { const q = Q(H, v.quest); const d = !!q && objDone(H, q, v.id); return v.done === false ? !d : d; }
    return true;
  }
  function explain(k, v, H) {
    host(H);
    if (k === 'quest') return `quest ${v.id} is ${state(v.id, H)} (needs ${Array.isArray(v.state) ? v.state.join(' or ') : v.state == null ? 'completed' : v.state})`;
    const q = Q(H, v.quest); return `objective ${v.quest}/${v.id} is ${q && objDone(H, q, v.id) ? 'done' : 'not done'}`;
  }
  // put a quest into a state (Studio preview and playtest configuration only; never used by gameplay)
  function force(id, st, H) {
    host(H); const q = Q(H, id); if (!q) return false;
    for (const f of Object.keys(H.flags)) if (f.startsWith(K(id, ''))) H.clear(f);
    if (st === 'available' || st === 'unavailable') return true;
    H.set(K(id, 'active'));
    if (st === 'ready' || st === 'completed' || st === 'archived' || st === 'failed') { for (const o of allObjectives(q)) if (!o.optional && (!o.group || !allObjectives(q).some(x => x.group === o.group && x.id < o.id))) H.set(K(id, 'obj:' + o.id)); }
    if (st === 'completed' || st === 'archived') { H.set(K(id, 'done')); H.set(K(id, 'paid')); H.set(K(id, 'run:1')); }
    if (st === 'archived') H.set(K(id, 'archived'));
    if (st === 'failed') H.set(K(id, 'failed'));
    return true;
  }
  function objectives(id, H) {
    host(H); const q = Q(H, id); if (!q) return [];
    return allObjectives(q).map(o => ({ id: o.id, stage: o.stage, title: o.title || o.id, type: o.type, optional: !!o.optional, group: o.group || null,
      done: objDone(H, q, o.id), open: objectiveOpen(H, q, o) }));
  }
  // journal rows (hidden quests stay hidden until active)
  function summary(H) {
    host(H); const out = [];
    for (const id in H.quests || {}) {
      const q = H.quests[id], s = state(id, H);
      if (q.category === 'hidden' && (s === 'available' || s === 'unavailable')) continue;
      out.push({ id, title: q.title || id, state: s, lead: q.lead || null, category: q.category || 'side', objectives: objectives(id, H),
        evidence: (q.items || []).filter(i => typeof i === 'object' && i.evidence && on(H, K(id, 'ev:' + i.id))).map(i => i.id) });
    }
    return out;
  }
  /* Player-facing journal (Phase 7A; design/rules/quest-journal.md). Derived from quest state only: no second store.
   * Shows started quests (active, ready, completed, failed, archived) of leads in the party; never available or
   * unavailable ones (undiscovered), never later stages, never `hidden` objectives before they complete, never the
   * alternatives a choice closed. opts: {tracked: quest id}. */
  function journal(H, opts) {
    host(H); opts = opts || {}; const out = [];
    for (const id in H.quests || {}) {
      const q = H.quests[id], s = state(id, H);
      if (s === 'available' || s === 'unavailable' || !leadOk(q, H) || !isHere(q, H)) continue;
      const cur = currentStage(H, q), fin = s === 'completed' || s === 'failed' || s === 'archived', stg = stagesOf(q);
      const objs = [];
      for (const o of allObjectives(q)) {
        const d = objDone(H, q, o.id), op = !fin && objectiveOpen(H, q, o);
        if (o.si > cur && !d) continue;
        if (o.hidden && !d) continue;
        if (fin && !d) continue;
        if (!d && !op) { if (o.group || (o.requires || []).some(r => !objDone(H, q, r))) continue; }
        objs.push({ id: o.id, title: o.title || o.id, stage: o.stage, done: d, open: op, optional: !!o.optional, type: o.type });
      }
      const J = q.journal || {}, sc = q.scope || {};
      out.push({ id, title: q.title || id, state: s, section: s === 'ready' ? 'active' : s, category: q.category || 'side',
        mandatory: !!q.mandatory || q.category === 'main', lead: q.lead || null, hub: sc.hub || null, level: sc.level || null,
        stage: stg[Math.min(cur, stg.length - 1)] && !fin ? (stg[Math.min(cur, stg.length - 1)].title || null) : null,
        text: (s === 'completed' || s === 'archived') ? (J.completed || J.summary || '') : s === 'failed' ? (J.failed || J.summary || '') : (J.summary || ''),
        objectives: objs, items: (q.items || []).map(i => typeof i === 'string' ? i : i.id).filter(i => H.hasItem && H.hasItem(i)),
        evidence: (q.items || []).filter(i => typeof i === 'object' && i.evidence && on(H, K(id, 'ev:' + i.id))).map(i => i.id),
        tracked: opts.tracked === id, turn_in: s === 'ready' });
    }
    const rank = { active: 0, completed: 1, failed: 2, archived: 3 };
    return out.sort((a, b) => rank[a.section] - rank[b.section] || (b.mandatory - a.mandatory) || String(a.hub || '').localeCompare(String(b.hub || '')) || a.title.localeCompare(b.title));
  }
  return { VERSION, STATES, TYPES: Object.keys(TYPES), key: K, state, journal, start, completeObjective, complete, fail, archive, reset, tick, hook, effect, cond, explain, force,
    objectives, summary, stages: stagesOf, allObjectives, triggerOf, condOf, guardOf };
})();
if (typeof module !== 'undefined') module.exports = QuestFX;
