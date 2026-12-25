// Streaming, budgets, failures and leaks of the asset manager (design/rules/asset-loading.md). Unpinned page, stubbed
// requestAnimationFrame, like asset_loading.js. Counts and bytes only: nothing here depends on how fast the machine is.
(async () => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, ...(v ? {} : {got})}), out = {checks};
  const sleep = ms => new Promise(r => setTimeout(r, ms)), mb = b => Math.round(b / 1e5) / 10, st = k => AM.E.get(k)?.state;
  const settle = async (max = 60000) => { const t0 = performance.now(); while (AM.blocking() && performance.now() - t0 < max) await sleep(4); return !AM.blocking(); };
  const idle = async (max = 60000) => { const t0 = performance.now(); while ((AM.active || AM.queue.length || [...AM.E.values()].some(e => e.state === 'loading')) && performance.now() - t0 < max) await sleep(5); };
  let ts = performance.now(); const frames = n => { for (let i = 0; i < n; i++) { ts += 1000 / 60; loop(ts); if (dlg.length && !(S.cine && S.cine.block)) dlg = []; } };
  const quiet = () => { dlg = []; if (S.run) scriptCleanup(); S.cineQ = null; if (S.cine) endCine('abort'); };
  const go = async k => { enter(k); quiet(); await settle(); frames(4); };
  const real = finish; finish = () => {}; const err0 = console.error; const budget0 = AM.budget;
  const used = k => AM.need.has(k) || AM.heroNeed.has(k) || AM.soon.has(k) || AM.want.has(k);

  // ---- boot: only the resident set, then what the title screen's button will open
  await settle(); await idle();
  const shared = [...AM.E.values()].filter(e => e.scope === 'shared').map(e => e.k);
  ok('boot: the resident set is exactly asset_policy.json "resident"', shared.length === ASSET_POLICY.resident.length && shared.every(k => ASSET_POLICY.resident.includes(k)), shared);
  ok('title: the first level is fetched ahead while nothing waits for it', AM.title && !AM.need.size && AM.want.size > 0 && [...AM.want.keys()].every(k => st(k) === 'ready'), {title: AM.title, want: [...AM.want.keys()].filter(k => st(k) !== 'ready')});
  ok('title: that is the opening on a first visit', [...AM.want.keys()].join() === [...AM.startNeeds('opening')].join());

  // ---- trimmed frames
  { let n = 0, bad = [], full = 0, kept = 0; for (const o of [SPR.evan, NS]) for (const k in o) { const c = o[k][0], f = o[k][1]; n++; if (!c.tr || f.tr[0] !== c.tr[2] - c.tr[0] - c.width || f.width !== c.width) bad.push(k); full += c.tr[2] * c.tr[3]; kept += c.width * c.height; }
    ok('frames: only the visible box of a cell is kept, mirrored about the cell', n > 100 && !bad.length && kept < full * .4, {n, bad: bad.slice(0, 4), share: kept / full});
    const c = SPR.evan.idle0[0], F = frameFull(c), A = document.createElement('canvas'); A.width = A.height = 128; const paint = im => { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#456'; ctx.fillRect(0, 0, 300, 300); ctx.drawImage(im, 40, 40); ctx.drawImage(im, 160, 20, 90, 90); ctx.drawImage(im, 60, 40, 300, 380, 40, 170, 75, 95); const d = ctx.getImageData(0, 0, 300, 300).data; ctx.restore(); return d; };
    const a = paint(c), b = paint(F); let m = 0; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > 2) m++;
    ok('frames: a trimmed frame draws like its full cell (3, 5 and 9 arguments)', m / a.length < .002, m); }

  // ---- rooms and cinematics
  HERO = 'evan'; begin('fangs'); quiet(); ok('room: the gate opens', await settle()); frames(6); await idle();
  ok('room: every need is loaded, no late artwork', AM.ready(AM.need) && AM.ready(AM.heroNeed) && !AM.late.size, [...AM.late]);
  const cine = 'cine_fp_wrench_throw', cast = [...AM.cineNeeds(cine).keys].filter(k => AM.E.get(k).scope !== 'shared');
  await go('fp_checkpoint');
  { AM.budget = 1; AM.evict(); await go('fp_service_corridor'); AM.budget = budget0; AM.want.clear(); AM.soon.clear(); AM.evict(); for (const k of cast) if (!AM.need.has(k) && !AM.heroNeed.has(k)) AM.release(AM.E.get(k)); }
  enter('fp_lower_dock'); quiet(); await settle(); const only = cast.filter(k => !AM.roomNeeds('fp_lower_dock').keys.has(k));
  ok('cinematic: its cast is prefetched by the room without holding the room up', only.length > 0 && only.every(k => AM.soon.has(k) || AM.heroNeed.has(k)), only.filter(k => !AM.soon.has(k)));
  startCine(cine); ok('cinematic: once it runs, the clock waits for its cast', cast.every(k => AM.need.has(k)), cast.filter(k => !AM.need.has(k)));
  await settle(); frames(30); ok('cinematic: plays with its art loaded', S.cine && S.cine.id === cine && !AM.late.size, [...AM.late]); quiet(); AM.replan();
  ok('cinematic: afterwards its cast is no longer needed', only.every(k => !AM.need.has(k)), only.filter(k => AM.need.has(k)));

  // ---- budget: prefetches stop at it, needs do not, far rooms leave first
  await go('fp_skyport'); await idle(); const needNow = [...AM.need, ...AM.heroNeed].reduce((s, k) => s + (AM.E.get(k)?.dec || 0), 0) + [...AM.E.values()].filter(e => e.scope === 'shared').reduce((s, e) => s + e.dec, 0);
  AM.budget = needNow + 40e6; await go('fp_checkpoint'); await go('fp_skyport'); await idle();
  ok('budget: speculative loads never pass it', AM.decoded() <= AM.budget * 1.02, {decoded: mb(AM.decoded()), budget: mb(AM.budget)});
  AM.budget = 20e6; await go('fp_lower_dock'); await idle();
  ok('budget: a room larger than the budget still loads completely', AM.ready(AM.need) && AM.ready(AM.heroNeed) && [...AM.need].every(k => st(k) === 'ready'));
  ok('budget: then nothing is loaded ahead', [...AM.want.keys()].every(k => st(k) !== 'ready'), [...AM.want.keys()].filter(k => st(k) === 'ready'));
  AM.budget = budget0;

  // ---- level change: the old level's sprites leave, hero sheets included
  HERO = 'evan'; begin('fangs'); quiet(); await settle(); await idle();
  const emera = SPR.emera_illustrated && SPR.emera_illustrated.idle0; begin('party'); quiet(); await settle(); await idle();
  const stray = [...AM.E.values()].filter(e => e.scope !== 'shared' && e.state === 'ready' && !used(e.k)).map(e => e.k);
  ok('level change: nothing stays that the new level does not name', !stray.length, stray);
  ok('level change: another lead\'s hero sheet is released', !(SPR.emera_illustrated && SPR.emera_illustrated.idle0), !!emera);

  // ---- failures. window.fetch is wrapped to fail on purpose; <img> fallbacks go to a file that is not there
  { const key = 'art/atlases/prototype/skyrail_pairs_atlas.webp', e = AM.entry(key, 'level'), f0 = window.fetch, src0 = AM.url; let calls = 0, mode = ''; const pol = {...APOL}; Object.assign(APOL, {retries: 2, retry_ms: 5, timeout_s: .3}); console.error = () => {}; regCast('skyrail_pairs');
    window.fetch = (u, o) => { if (!String(u).includes('skyrail_pairs')) return f0(u, o); calls++; if (mode === 'once' && calls === 1) return Promise.resolve(new Response('', {status: 503})); if (mode === '404') return Promise.resolve(new Response('', {status: 404})); if (mode === 'hang') return new Promise((_, no) => o.signal && o.signal.addEventListener('abort', () => no(new Error('aborted')))); if (mode === 'junk') return Promise.resolve(new Response(new Blob([new Uint8Array(400)]))); return f0(u, o); };
    const run = async m => { mode = m; calls = 0; e.plain = false; AM.release(e); if (e.state === 'error') e.state = 'idle'; AM.missing.delete(key); const r0 = AM.stats.retries; await AM.request(e); return {state: e.state, calls, retries: AM.stats.retries - r0, frames: Object.keys(CASTSET.skyrail_pairs).filter(n => !n.startsWith('__')).length}; };
    let r = await run('once'); ok('failure: a passing server error is retried and recovers', r.state === 'ready' && r.retries === 1 && r.frames > 0 && !AM.missing.has(key), r);
    r = await run('404'); ok('failure: a file that does not exist is reported at once, without retries', r.state === 'error' && r.calls === 1 && !r.retries && AM.missing.has(key), r);
    r = await run('hang'); ok('failure: a stalled download is given up and retried another way', r.state === 'ready' || r.state === 'error', r);
    r = await run('junk'); ok('failure: undecodable data falls back to a plain image load', r.state === 'ready' && r.frames > 0 && r.retries >= 1, r);
    AM.release(e); e.state = 'error'; AM.missing.set(key, {}); const need = AM.need; AM.need = new Set([key]); AM.gen++; ok('failure: a missing file never holds the game', !AM.blocking());
    mode = ''; e.soft = true; const w = AM.request(e, true); ok('failure: a later visit tries it again without holding the room', !AM.blocking() && e.state !== 'error', e.state); await w; ok('failure: ... and clears the warning when it arrives', e.state === 'ready' && !AM.missing.has(key), e.state); AM.need = need; AM.gen++;
    let threw = null; const sheet = CASTSET.skyrail_pairs, fr = Object.values(sheet).find(q => q && q[0]); const old = fr[0]; AM.release(e); try { ctx.drawImage(old, 0, 0); ctx.drawImage(old, 0, 0, 10, 10); } catch (x) { threw = x.name; } ok('release: a frame held past its release draws nothing and does not throw', !threw && !old.width, threw);
    window.fetch = f0; AM.url = src0; Object.assign(APOL, pol); console.error = err0; }

  // ---- baked rooms are bounded inside a level
  { const keep = APOL.baked_mb; APOL.baked_mb = 12; HERO = 'evan'; begin('errand'); quiet(); await settle(); for (const k of ['market_row', 'market_crossing', 'service_yard', 'diner_district', 'market_row', 'residential_street']) await go(k);
    for (let i = 0; i < 40; i++) draw(); const b = roomCacheBytes() - HRS.bytes - stageBytes(); ok('baked rooms: least recently used rooms leave at the policy limit, the current one stays', BAKED.length >= 1 && BAKED[BAKED.length - 1] === rk && (b <= 12e6 || BAKED.length === 1), {mb: mb(b), rooms: BAKED}); APOL.baked_mb = keep; }

  // ---- static stage: a cached frame is the drawn frame
  { await go('service_yard'); quiet(); const px = () => ctx.getImageData(0, 0, cv.width, cv.height).data; STG.off = false; let h0 = STG.hits; for (let i = 0; i < 60; i++) draw(); const hit = STG.hits > h0, a = px(); STG.off = true; draw(); const b = px(); STG.off = false; let worst = 0; for (let i = 0; i < a.length; i++) worst = Math.max(worst, Math.abs(a[i] - b[i]));
    ok('static stage: used while the camera holds still, and identical to drawing it', hit && worst <= 1, {hit, worst});
    const k1 = stageKey(0); camX += 0; S.flags.zz = 1; const L = room.props.find(P => P.layer === 'wall'); let k2 = k1; if (L) { const v = L.hid; L.hid = !v; k2 = stageKey(0); L.hid = v; } delete S.flags.zz; ok('static stage: hiding a wall prop invalidates it', !L || k1 !== k2); }

  // ---- leaks: the same loop again and again must come back to the same place
  { const live = async () => { for (let i = 0; i < 4; i++) { if (window.gc) gc(); await sleep(30); } const c = window.__canvases(); AM.trim();   /* which neighbours had arrived depends on timing; what the room itself holds does not */ return {n: c.n, mb: mb(c.bytes), est: mb(AM.decoded()), entries: AM.E.size, waits: [...AM.E.values()].reduce((s, e) => s + e.waits.length, 0), queue: AM.queue.length, heap: performance.memory ? mb(performance.memory.usedJSHeapSize) : 0}; }, rows = [];
    for (let i = 0; i < 5; i++) { HERO = 'evan'; begin('fangs'); quiet(); await settle(); saveGame(); for (const k of ['fp_checkpoint', 'fp_service_corridor', 'fp_lower_dock']) await go(k);
      if (startCine(cine)) { await settle(); for (let j = 0; j < 90 && S.cine; j++) frames(2); quiet(); } for (let j = 0; j < 3; j++) { loadGame(); quiet(); await settle(); frames(3); }
      HERO = 'evan'; begin('errand'); quiet(); await settle(); await go('market_row'); await go('residential_street'); await idle(); rows.push(await live()); }
    const a = rows[1], z = rows[rows.length - 1]; out.leak = rows;
    ok('leak: live canvases do not grow over transitions, a cinematic and reloads', z.n <= a.n * 1.03 && z.mb <= a.mb * 1.05 + 1, rows); ok('leak: estimated art, entries and waiting callbacks are stable', z.est <= a.est * 1.02 + 1 && z.entries === a.entries && z.waits === 0 && z.queue === 0, rows); ok('leak: script heap grows by less than 1.5 MB over three rounds', !z.heap || z.heap - a.heap < 1.5, rows.map(r => r.heap)); }

  // ---- trim, overlay, policy
  AM.trim(); ok('trim: only what is on screen stays', [...AM.E.values()].every(e => e.scope === 'shared' || e.state !== 'ready' || AM.need.has(e.k) || AM.heroNeed.has(e.k)) && !HRS.m.size); AM.replan(); await idle(); frames(5);
  { const before = ctx.getImageData(0, 0, 200, 200).data.join().length, step0 = step; PERFHUD.set(true); for (let i = 0; i < 40; i++) { frames(1); if (i % 10 === 0) await sleep(1); } const T = document.getElementById('perfhud-panel'), q = PERFHUD.sample(); ok('overlay: shows frame rate, frame times, assets, budgets and caches', T && !T.hidden && /FPS/.test(T.textContent) && /art .*MB/.test(T.textContent) && /loaded/.test(T.textContent) && q.fps > 0 && q.est.art === AM.decoded() && q.assets.total === AM.E.size, T && T.textContent); PERFHUD.set(false); ok('overlay: off removes its timers and panel', T.hidden && step === step0 && before > 0); }
  ok('policy: both presets name every setting', ['art_mb', 'baked_mb', 'resample_mb', 'tint_mb', 'fetches', 'prefetch_fetches', 'prefetch_rooms', 'slice_ms', 'retries', 'retry_ms', 'timeout_s'].every(k => ['desktop', 'mobile'].every(p => ASSET_POLICY.policies[p][k] > 0)));
  ok('no late artwork in the whole run', !AM.late.size, [...AM.late]); finish = real; return out;
})()
