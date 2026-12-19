// Imperial EDK (EDK-02) acceptance probes (design/levels/imperial_edk/INTEGRATION.md). Evaluated inside the engine's block
// scope (see harness.py) on the disposable level test_imperial. Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  const into = k => { HERO = 'evan'; begin('imptest'); enter(k); snapCam(); quiet(); };

  // 1. kits registered: 16 kits on image slots 37-52, every frame resolvable, kit animation library loaded
  { const kits = KITS_12.filter(q => /^imp_(?!set_).*_kit$/.test(q.k));
    ok('16 Imperial kits registered (level-scoped)', kits.length === 16, kits.map(q => q.k));
    const n = Object.keys(HENV.frames).filter(k => k.startsWith('imp_') && !k.startsWith('imp_set_')).length;
    ok('372 Imperial frames merged into HENV', n === 372, n);
    ok('11 six-frame kit animations', Object.keys(HANIM).length === 11 && Object.values(HANIM).every(a => a.frames.length === 6 && a.frames.every(f => HF(f))),
       Object.keys(HANIM));
    ok('Imperial frames sit on slots 37-52', Object.keys(HENV.frames).filter(k => k.startsWith('imp_') && !k.startsWith('imp_set_')).every(k => HF(k).im >= 37 && HF(k).im <= 52)); }

  // 2. every prop/background sprite in every validation room exists, and each room draws without throwing
  { const missing = [], errs = [];
    into('imp_scale');
    for (const k in ROOMS) { for (const P of ROOMS[k].props) if (P.env && !HF(P.env)) missing.push(k + ':' + P.env);
      try { enter(k); snapCam(); quiet(); t = 1; draw(); } catch (e) { errs.push(k + ': ' + e.message); } }
    ok('all validation-room sprites resolve', !missing.length, missing.slice(0, 8));
    ok('all six rooms draw', !errs.length && Object.keys(ROOMS).length === 6, errs); }

  // 3. scale against the live Evan (68 logical px): physical sizes, not source-cell sizes
  { const h = n => HF(n).h, w = n => HF(n).w;
    const tests = [['cup < 6 px', h('imp_drink_ceramic_cup') < 6], ['barrel 30-45 px', h('imp_store_barrel_closed') > 30 && h('imp_store_barrel_closed') < 45],
      ['chair 30-45 px', h('imp_furn_wooden_chair') > 30 && h('imp_furn_wooden_chair') < 45], ['bench seat line about 0.45 m', Math.abs(HF('imp_furn_long_bench').h * .85 - 17.5) < 3],
      ['cot length fits a lying adult (> 68 px)', w('imp_bed_folding_cot') > 70 && w('imp_med_imperial_cot') > 70],
      ['family tent 115-150 px', h('imp_tent_family_wall') > 115 && h('imp_tent_family_wall') < 150], ['watchtower 190-230 px', h('imp_fort_watchtower') > 190 && h('imp_fort_watchtower') < 230]];
    for (const [n, c] of tests) ok('scale: ' + n, c); }

  // 4. state pairs share one canvas (swaps never jump): open/closed tents and the gate
  { const pairs = [['imp_tent_family_wall', 'imp_tent_family_wall_open'], ['imp_tent_round_pavilion', 'imp_tent_round_pavilion_open'], ['imp_fort_palisade_gate_closed', 'imp_fort_palisade_gate_open']];
    ok('open/closed variants share a logical canvas', pairs.every(([a, b]) => HF(a).w === HF(b).w && HF(a).h === HF(b).h && HF(a).res === HF(b).res),
       pairs.map(([a, b]) => [HF(a).w, HF(b).w, HF(a).h, HF(b).h])); }

  // 5. fixture flames: kit anim library, numeric pivot (emitter) and random phases that differ between instances
  { into('imp_scale');
    const fl = room.props.filter(P => P.anims && P.animName && P.animName.startsWith('imp_fx_'));
    ok('fixture flames use the shared kit animations', fl.length >= 4, fl.length);
    const ph = new Set(fl.map(P => P.animT.toFixed(3)));
    ok('animation phases are randomised per instance', ph.size === fl.length, [...ph]);
    ok('FX frames carry a numeric emitter pivot', Object.values(HANIM).every(a => Array.isArray(HF(a.frames[0]).pivot)));
    const P = fl[0], s0 = propSprite(P); t += 1 / ((P.anims[P.animName].fps) || 10); const s1 = propSprite(P);
    ok('flame advances frames over time', s0 !== s1, [s0, s1]); }

  // 6. plumes: overlapping one-shot particles keep a continuous column (no visible reset)
  { into('imp_scale'); p.x = jx(1100); p.z = jz(300); snapCam(); draw(); ambReset(); const live = [];
    for (let i = 0; i < 60 * 12; i++) { updAmbient(1 / 60); if (i % 30 === 0) draw(); if (i > 60 * 4 && i % 30 === 0) live.push(AMB.fx.stats.live); }
    ok('smoke/steam/ember plumes stay populated after warm-up', live.length && Math.min(...live) > 0, live);
    ok('plume presets name existing FX frames', ['imp_smoke', 'imp_steam', 'imp_embers'].every(k => AMBP.presets[k] && AMBP.presets[k].seq.every(f => HF(f)))); }

  // 7. gate: closed blocks the passage, open leaves only the towers; the sprite swaps with the flag
  { into('imp_garrison'); const ids = () => solids().filter(b => b.k === 'collider').map(b => b.id);
    S.flags.test_imperial_gate_open = false; const closed = ids();
    S.flags.test_imperial_gate_open = true; const open = ids();
    const gate = room.props.find(P => P.id === 'garrison_gate');
    ok('closed gate blocks (door collider present)', closed.includes('gate_doors') && closed.includes('gate_tower_l'), closed);
    ok('open gate leaves the passage clear (towers only)', !open.includes('gate_doors') && open.includes('gate_tower_r'), open);
    ok('gate sprite follows the flag', propSprite(gate) === 'imp_fort_palisade_gate_open', propSprite(gate));
    S.flags.test_imperial_gate_open = false;
    ok('gate sprite closed again', propSprite(gate) === 'imp_fort_palisade_gate_closed', propSprite(gate)); }

  // 8. distant clusters: hazed, scaled, never solid
  { into('imp_ostet_camp'); const cl = room.props.filter(P => P.env && P.env.startsWith('imp_cluster_'));
    ok('ENC-17 clusters are hazed, scaled decor without collision', cl.length === 3 && cl.every(P => P.haze && P.visualScale < 1 && !P.solid && !room.blocks.some(b => b.prop === P)),
       cl.map(P => [P.env, !!P.haze, P.visualScale, P.solid])); }

  // 9. tabletop sockets: on_top items sort after and sit on their furniture
  { into('imp_tavern'); const tops = room.props.filter(P => P.top);
    ok('tabletop items placed with on_top', tops.length >= 10 && tops.every(P => room.props.find(q => q.id === P.top.of)), tops.length); }
  return { checks };
})()
