// Phase 7B asset lifetime policy, run UNPINNED (tests/perf/test_phase7b.py): ownership holds, cinematic holds, level sheets
// (load with their level, release after it, late-load safety net), the bounded "cached" tier, the prefetch cap and the
// profiler's rows / bounded event log.
(async () => {
  const checks = [], ok = (name, c, got) => checks.push({ name, ok: !!c, got: c ? undefined : got });
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const settle = async (max = 30000) => { const t0 = performance.now(); while (AM.blocking() && performance.now() - t0 < max) await sleep(4); };
  const idle = async (n = 40) => { for (let i = 0; i < n; i++) await sleep(5); };
  const st = k => (AM.E.get(AM.key(k)) || {}).state || 'unregistered';
  const sheetKeys = q => LEVEL_SHEETS[q].srcs;
  const ready = q => sheetKeys(q).every(k => st(k) === 'ready');
  AM.profile(true);
  await settle();
  // ---- level sheets: not at boot, loaded with their level, released after it
  // the page boots into Level 1 (errand), which shows Chuck and Level 5 cast commuters: those load with it; the others do not
  ok('boot (Level 1): only the level sheets Level 1 uses are decoded', ready('chuck') && ready('level5_cast') && !ready('darcy') && !ready('hospital_escape_cast') && !ready('haven_dock_cast'),
    Object.keys(LEVEL_SHEETS).map(q => [q, sheetKeys(q).map(st)]));
  HERO = 'alex'; begin('sneak'); await settle(); await idle();
  ok('Level 4: Darcy\'s sheet is loaded for the level', ready('darcy'), sheetKeys('darcy').map(st));
  ok('Level 4: other levels\' sheets stay unloaded', !ready('hospital_escape_cast') && !ready('chuck_diner'));
  HERO = 'evan'; begin('arkham'); await settle(); await idle();
  ok('Level 3: Darcy\'s sheet released on the level change, its frames dropped', !ready('darcy') && !Object.keys(NSH.darcy).length, [sheetKeys('darcy').map(st), Object.keys(NSH.darcy).length]);
  const late0 = AM.late.size;
  const f = NSH.darcy.idle0;   // a frame read before its sheet was requested: the safety net loads it and reports it
  await settle(); await idle(60);
  ok('late-load safety net: the sheet is requested at once and reported', f === undefined && AM.late.size > late0 && [...AM.late].some(x => x.startsWith('darcy:')) && sheetKeys('darcy').every(k => ['ready', 'loading', 'queued'].includes(st(k))),
    { late: [...AM.late], st: sheetKeys('darcy').map(st) });
  // ---- holds: an owner protects an asset from release until it lets go
  const e = AM.E.get(sheetKeys('darcy')[0]); await AM.done(e);
  AM.hold('test_owner', [e.k]);
  ok('hold: release is refused while an owner holds the asset', AM.release(e) === false && e.state === 'ready' && AM.stats.protected > 0);
  AM.unhold('test_owner');
  ok('unhold: the asset can be released again', AM.release(e) === true && e.state === 'idle');
  // ---- cinematic hold
  keep: {
    const id = Object.keys(CINE).find(k => CINE[k].room === rk && !CINE[k].attach);
    if (!id) { ok('cinematic hold (no cinematic in this room; skipped)', true); break keep; }
    startCine(id);
    ok('a running cinematic holds the room\'s assets', AM.holds.has('cine:' + id) && [...AM.need].every(k => AM.held(k)));
    endCine('abort');
    ok('...released when it ends', !AM.holds.has('cine:' + id));
  }
  // ---- bounded cache: Alex's outfit sheets (cached) are evicted over budget only when Alex is not in the party
  HERO = 'alex'; begin('party'); await settle(); await idle(80);
  const tank = AM.key(LAZY_SHEETS.alex_scenes.src);
  ok('cached: Alex\'s scene sheet loaded while he plays', st(tank) === 'ready', st(tank));
  HERO = 'evan'; begin('study'); await settle(); await idle(40);
  ok('cached: over budget and Alex not in the party, his scene sheet is released (bounded cache)', !S.party.includes('alex') && st(tank) !== 'ready', { st: st(tank), party: S.party, dec: AM.decoded() });
  HERO = 'alex'; begin('party'); await settle(); await idle(120);
  ok('cached: back with Alex, the sheet loads again', st(tank) === 'ready', st(tank));
  ok('shared assets are never released', [...AM.E.values()].filter(x => x.scope === 'shared').every(x => x.state === 'ready' || x.state === 'error'));
  // ---- prefetch cap
  const cap0 = AM.policy.prefetch_cap_mb, sk0 = AM.stats.prefetch_skipped || 0;
  AM.policy.prefetch_cap_mb = 0.001; HERO = 'evan'; begin('errand'); enter('diner'); await settle();
  ok('prefetch cap: speculative prefetch is skipped beyond the cap', (AM.stats.prefetch_skipped || 0) > sk0 && AM.want.size === 0, { skipped: AM.stats.prefetch_skipped, want: AM.want.size });
  AM.policy.prefetch_cap_mb = cap0;
  // ---- profiler
  const rows = AM.profileRows();
  const need = ['id', 'source', 'scope', 'category', 'w', 'h', 'encoded_bytes', 'est_decoded_bytes', 'load_ms', 'decode_ms', 'hits', 'misses', 'owners', 'resident_ms', 'last_used_ms_ago', 'releases', 'duplicate_loads', 'errors', 'held_by'];
  ok('profiler rows carry every tracked field', rows.length > 50 && need.every(k => k in rows[0]), Object.keys(rows[0] || {}));
  ok('profiler: event log is bounded', AM.P.log.length <= AM.P.max);
  ok('profiler: loads, cache hits / de-duplicated requests and releases are counted', AM.stats.misses > 0 && AM.stats.hits + AM.stats.dedup > 0 && AM.stats.released > 0, AM.stats);
  AM.profile(false);
  return { checks };
})()
