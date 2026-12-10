/* Shadows 2D encounter persistence (Phase 7A; design/rules/encounter-persistence.md).
 *
 * One pure module (no DOM, no engine globals), inlined by tools/build_prototype.py at "@include engine/shared/encounterfx.js",
 * required by node tests (tests/phase7/encounterfx_node.cjs) and mirrored by tools/encounterfx.py.
 *
 * An encounter's `persistence` (room master, encounters[]) decides what a clear means:
 *   (absent) "legacy"  behaves exactly as before Phase 7A: it may start again whenever its trigger fires; on_clear runs on
 *                      every clear. The clear is still recorded, so tools and quests can read it.
 *   "once"             nonrepeatable: cleared stays cleared; it never starts again on ordinary revisits.
 *   "repeatable"       may start again after a clear (arenas, practice); `rewards` still pay once.
 *   "resettable"       like once, but `{"encounter": {"reset": ...}}` or its `reset_on` (["level_start"]) re-arm it.
 *   "permanent"        like once, and nothing resets it (bosses, hub set pieces).
 * `rewards` (EFFECT list) pay exactly once per save for every mode; `on_clear` keeps its legacy meaning (every clear).
 *
 * State lives ONLY in the host's story flags, so the existing save, checkpoint (rollback restores the saved flags),
 * hand-over and roster code carries it, and there is no second encounter database:
 *   enc:<level>:<room>:<id>:cleared    cleared at least once (count of clears in S.seen is presentation only)
 *   enc:<level>:<room>:<id>:paid       rewards paid
 * Derived states: unstarted | active | cleared | repeatable (cleared, may start again) | resettable (cleared, re-armable)
 * | completed (permanent).
 *
 * Host H: {flags, level, set(f), clear(f), runEffects(list), active(room, id) -> bool, debug?: {key: state}}.
 * `debug` (Studio playtest only, never saved) overrides the derived state for inspection and forced starts.
 */
const EncounterFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.encounter_state/1';
  const MODES = ['legacy', 'once', 'repeatable', 'resettable', 'permanent'];
  const STATES = ['unstarted', 'active', 'cleared', 'repeatable', 'resettable', 'completed'];
  const key = (level, room, id) => 'enc:' + level + ':' + room + ':' + id;
  const modeOf = en => (en && MODES.includes(en.persistence) ? en.persistence : 'legacy');
  const ref = (H, en, room) => key(H.level, room || en.room, en.id);
  const on = (H, f) => !!H.flags[f];

  function state(en, room, H) {
    const k = ref(H, en, room);
    if (H.debug && H.debug[k]) return H.debug[k];
    if (H.active && H.active(room, en.id)) return 'active';
    if (!on(H, k + ':cleared')) return 'unstarted';
    const m = modeOf(en);
    return m === 'permanent' ? 'completed' : m === 'repeatable' || m === 'legacy' ? 'repeatable' : m === 'resettable' ? 'resettable' : 'cleared';
  }
  // may it start now? (cleared nonrepeatable encounters stay down on ordinary revisits)
  function canStart(en, room, H) { const s = state(en, room, H); return s === 'unstarted' || s === 'repeatable'; }
  // the clear transaction: record, pay rewards once; returns {first, paid}
  function clear(en, room, H) {
    const k = ref(H, en, room), first = !on(H, k + ':cleared');
    H.set(k + ':cleared');
    let paid = false;
    if (en.rewards && en.rewards.length && !on(H, k + ':paid')) { H.set(k + ':paid'); paid = true; if (H.runEffects) H.runEffects(en.rewards); }
    return { first, paid };
  }
  // re-arm (resettable only; repeatable/legacy never need it; once/permanent refuse). Rewards stay paid.
  function reset(en, room, H, force) {
    const m = modeOf(en);
    if (!force && m !== 'resettable') return false;
    H.clear(ref(H, en, room) + ':cleared');
    return true;
  }
  // level start: re-arm resettable encounters configured with reset_on: ["level_start"]
  function onLevelStart(rooms, H) {
    let n = 0;
    for (const room in rooms) for (const en of rooms[room].encounters || [])
      if (modeOf(en) === 'resettable' && (en.reset_on || []).includes('level_start') && reset(en, room, H)) n++;
    return n;
  }
  // effect {"encounter": {"reset": "<room>/<id>"}} | {"encounter": {"clear": "<room>/<id>"}} (scripted resolution)
  function effect(v, rooms, H) {
    if (!v || typeof v !== 'object') return false;
    const which = v.reset || v.clear; if (typeof which !== 'string') return false;
    const [room, id] = which.split('/'); const en = ((rooms[room] || {}).encounters || []).find(e => e.id === id);
    if (!en) return false;
    if (v.reset) return reset(en, room, H);
    clear(en, room, H); return true;
  }
  // condition {"encounter": {"room", "id", "state": s | [s...]}}  ("cleared" also matches completed/repeatable/resettable)
  function cond(v, rooms, H) {
    const en = (((rooms || {})[v.room] || {}).encounters || []).find(e => e.id === v.id) || { id: v.id, persistence: 'legacy' };
    const s = state(en, v.room, H), want = v.state == null ? 'cleared' : v.state;
    const hit = w => w === s || (w === 'cleared' && ['cleared', 'completed', 'repeatable', 'resettable'].includes(s) && on(H, key(H.level, v.room, v.id) + ':cleared'));
    return Array.isArray(want) ? want.some(hit) : hit(want);
  }
  // inspection rows (Studio, diagnostics, CLI)
  function list(rooms, H) {
    const out = [];
    for (const room in rooms) for (const en of rooms[room].encounters || [])
      out.push({ room, id: en.id, key: key(H.level, room, en.id), persistence: modeOf(en), state: state(en, room, H), paid: on(H, key(H.level, room, en.id) + ':paid'), rewards: (en.rewards || []).length });
    return out;
  }
  return { VERSION, MODES, STATES, key, modeOf, state, canStart, clear, reset, onLevelStart, effect, cond, list };
})();
if (typeof module !== 'undefined') module.exports = EncounterFX;
