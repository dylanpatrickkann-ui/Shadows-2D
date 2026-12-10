/* Shadows 2D runtime diagnostics (Phase 7C; design/rules/diagnostics.md).
 *
 * One pure module (no DOM, no engine globals): bounded ring buffers the engine feeds cheaply during play, and the
 * assembly of a compact, reproducible diagnostic package from a host snapshot. Inlined by tools/build_prototype.py at
 * "@include engine/shared/diagfx.js"; required by node tests. tools/diag.py reads, summarises and replays packages.
 *
 * Recording (always on, bounded, O(1) per call):
 *   frame(dt, keys, pressed)  one entry per frame only when input is held or pressed (and the dt of every frame since
 *                             the last anchor, run-length encoded) -> deterministic replay from the anchor
 *   anchor(save, where)       a save snapshot (serialize()) taken on room entry / level start / load; inputs restart
 *   note(kind, data)          state transitions (room, level, dialogue, cinematic, quest, encounter, follower, flag)
 *   error(message, stack)     uncaught errors and rejections; console errors; engine diagnostics (cineDiag codes)
 *   perf(ms)                  frame CPU times (last 120)
 * Privacy: a package holds game state, input keys, engine errors and a small screenshot; never storage other than the
 * game's own save, cookies, credentials, URL parameters outside the engine's own (assets, trim, render_scale) or any
 * environment data except the browser's user-agent string.
 */
const DiagFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.diagnostic/1';
  function ring(max) { const a = []; return { push(x) { a.push(x); if (a.length > max) a.shift(); }, all() { return a.slice(); }, clear() { a.length = 0; }, get size() { return a.length; } }; }
  function create(o) {
    o = o || {};
    const D = { n: 0, anchorFrame: 0, anchor: null, inputs: ring(o.inputs || 3600), dts: [], notes: ring(o.notes || 300), errors: ring(o.errors || 40), perf: ring(120), lastKeys: '' };
    const keyStr = keys => Object.keys(keys || {}).filter(k => keys[k]).sort().join(',');
    return {
      get frameNo() { return D.n; },
      frame(dt, keys, pressed) {
        D.n++;
        const ks = keyStr(keys), ps = Object.keys(pressed || {}).filter(k => pressed[k] != null && pressed[k] !== false);
        const last = D.dts[D.dts.length - 1];
        const q = Math.round(dt * 1e6) / 1e6;
        if (last && last[0] === q) last[1]++; else D.dts.push([q, 1]);
        if (D.dts.length > 4000) D.dts.shift();
        if (ks || ps.length || ks !== D.lastKeys) D.inputs.push([D.n - D.anchorFrame, ks, ps.length ? Object.fromEntries(ps.map(k => [k, pressed[k]])) : 0]);
        D.lastKeys = ks;
      },
      anchor(save, where) { D.anchor = { save, where, frame: D.n }; D.anchorFrame = D.n; D.inputs.clear(); D.dts = []; D.lastKeys = ''; },
      note(kind, data) { D.notes.push({ f: D.n, kind, ...(data || {}) }); },
      error(message, stack, kind) { D.errors.push({ f: D.n, kind: kind || 'error', message: String(message).slice(0, 400), stack: String(stack || '').split('\n').slice(0, 12).join('\n') }); },
      perf(ms) { D.perf.push(+ms.toFixed(2)); },
      // host snapshot -> package (the engine fills `state`; this module adds the recorded history and the repro recipe)
      package(state, extra) {
        const inputs = D.inputs.all(), frames = D.n - D.anchorFrame;
        return Object.assign({ format: VERSION, created: extra && extra.created, note: extra && extra.note || '' }, state, {
          history: { notes: D.notes.all(), errors: D.errors.all(), frame_ms: D.perf.all() },
          repro: { anchor: D.anchor, frames, dts: D.dts.slice(), inputs,
            how: D.anchor ? `Load anchor.save (loadGame), then step ${frames} frames with the recorded dt, setting keys/pressed from inputs ([frame since anchor, held keys, pressed]): ./shadows diag repro <file>` : 'No anchor recorded yet (enter a room first).' } });
      },
      reset() { D.n = 0; D.anchorFrame = 0; D.anchor = null; D.inputs.clear(); D.dts = []; D.notes.clear(); D.errors.clear(); D.perf.clear(); D.lastKeys = ''; },
      _state: D,
    };
  }
  // replay helper (node / page): expand run-length dts into per-frame values
  function dtsOf(rep) { const out = []; for (const [dt, n] of rep.dts || []) for (let i = 0; i < n; i++) out.push(dt); return out; }
  return { VERSION, create, dtsOf };
})();
if (typeof module !== 'undefined') module.exports = DiagFX;
