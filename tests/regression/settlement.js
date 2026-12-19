// Imperial Settlement Kit v1, Veraken approved art and pilot civilians (design/levels/imperial_settlement/INTEGRATION.md,
// design/characters/veraken_art/INTEGRATION.md). Evaluated inside the engine scope (harness.py) on level test_settlement.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  const into = k => { HERO = 'evan'; begin('settest'); enter(k); snapCam(); quiet(); };
  const set = Object.keys(HENV.frames).filter(k => k.startsWith('imp_set_'));
  ok('8 settlement kits registered', KITS_12.filter(q => /^imp_set_.*_kit$/.test(q.k)).length === 8);
  ok('126 settlement pieces on slots 53-60', set.length === 126 && set.every(k => HF(k).im >= 53 && HF(k).im <= 60), set.length);
  ok('every kit slot points at its own atlas', [...set, 'veraken_fx_links'].every(k => { const q = KITS_12[HF(k).im - 12]; return q && (k === 'veraken_fx_links' ? q.k === 'veraken_chain_fx' : q.k.startsWith('imp_set_')); }));
  ok('the six rural homes (IMP_01, approved 2026-12-19) are in the buildings kit', ['thatched_cottage', 'timber_family_home', 'stone_farmhouse', 'cottage_woodshed', 'weathered_dwelling', 'two_story_village_home'].every(k => HF('imp_set_' + k) && HF('imp_set_' + k).im === 53));
  ok('6 Chain FX pieces', Object.keys(HENV.frames).filter(k => k.startsWith('veraken_fx_')).length === 6);
  ok('heraldic pieces carry the heraldry tag', HF('imp_set_weapon_rack').tags.includes('heraldry') && HF('imp_set_inn').tags.includes('heraldry'));

  const missing = [], errs = [], anims = [];
  into('set_scale');
  for (const k in ROOMS) {
    for (const P of ROOMS[k].props) if (P.env && !HF(P.env)) missing.push(k + ':' + P.env);
    for (const n of ROOMS[k].npcs) { const A = META[n.actor]; if (!A || !A.anims[n.anim] || A.anims[n.anim].some(f => !META[A._cast].names.includes(f))) anims.push(k + ':' + n.id); }
    try { enter(k); snapCam(); quiet(); t = 1; draw(); } catch (e) { errs.push(k + ': ' + e.message); }
  }
  ok('all room sprites resolve', !missing.length, missing.slice(0, 8));
  ok('every NPC animation names existing cast frames', !anims.length, anims.slice(0, 8));
  ok('all seven rooms draw', !errs.length && Object.keys(ROOMS).length === 7, errs);

  for (const [a, b] of [['timber_door_closed', 'timber_door_open'], ['shutters_closed', 'shutters_open']]) {
    const A = HF('imp_set_' + a), B = HF('imp_set_' + b);
    ok(`state pair ${a}/${b}: one canvas and density`, A.w === B.w && A.h === B.h && A.res === B.res, [A.w, B.w, A.h, B.h]);
  }
  { into('set_scale'); const d = room.props.find(P => P.id.endsWith('_door'));
    S.flags.test_settlement_open = true; const o = propSprite(d); S.flags.test_settlement_open = false; const c = propSprite(d);
    ok('door sprite follows its flag', o === 'imp_set_timber_door_open' && c === 'imp_set_timber_door_closed', [o, c]); }

  const h = n => HF('imp_set_' + n).h;
  ok('scale: door 2.2-2.7 m, bench under 1.2 m, two-storey houses 8-10 m', h('timber_door_closed') > 85 && h('timber_door_closed') < 105 && h('wood_bench') < 47 && h('inn') > 310 && h('inn') < 390, [h('timber_door_closed'), h('wood_bench'), h('inn')]);

  // Veraken: casts, proportions, identity
  const V = META.veraken, H = META.veraken_hood;
  ok('Veraken casts: 102 hood-down, 30 hood-up, 18 paired frames', META.veraken_cast.names.length === 102 && META.veraken_hood_cast.names.length === 30 && META.veraken_pairs.names.length === 18);
  ok('core families present', ['idle', 'walk', 'run', 'sneak', 'talk', 'cast', 'hit', 'pickup', 'reach', 'jump', 'roll', 'climb_side', 'climb_rear'].every(a => V.anims[a]) && ['idle', 'walk', 'run', 'sneak', 'hood_up', 'hood_down'].every(a => H.anims[a]));
  ok('both costumes are the same character', COSTUMES.veraken_default.character === 'veraken' && COSTUMES.veraken_hood.character === 'veraken');
  ok('no gameplay numbers changed by the art', CHARS.veraken.base.hp === 60 && CHARS.veraken.abilities.length === 0);

  // pilot civilians
  const civ = Object.keys(META.imperial_civilians.chars);
  ok('28 pilot civilians (8 Ostet, 9 Calais, 11 Ardenne)', civ.length === 28 && ['ostet', 'calais', 'ardenne'].map(p => civ.filter(c => c.includes(p)).length).join() === '8,9,11', civ.length);
  ok('civilians are static idles', civ.every(c => Object.keys(META[c].anims).join() === 'idle'));
  ok('new casts stay level-scoped (no boot or story-level load)', ['veraken_cast', 'veraken_hood_cast', 'veraken_pairs', 'imperial_civilians'].every(k => !(META[k].lazy_levels || []).length));
  return { checks };
})()
