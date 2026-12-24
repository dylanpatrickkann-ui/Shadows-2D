// Maintenance room on the approved art of 2026-12-24 (tools/layout_maintenance_room.py; design/levels/maintenance_room/INTEGRATION.md).
// Registration, order and hand-overs; Director timings are free to change. The gate-by-gate walk is in hospital_escape.js.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, IDS = Object.keys(CINE).filter(k => k.startsWith('cine_mr_'));
  const prop = id => room.props.find(q => q.id === id), shown = id => { const P = prop(id); return !!P && !P.hid && (!P.cond || cond(P.cond)); };
  const npc = id => npcsHere().find(q => q.id === id), faults = () => CDIAG.filter(d => d.code !== 'audio_no_backend');
  const fresh = flags => { try { localStorage.removeItem(SAVE_KEY) } catch (e) {} HERO = 'evan'; begin('maintenance'); keys = {}; pressed = {}; CDIAG.length = 0; for (const f of flags || []) S.flags[f] = 1; syncStoryGrants(); };
  const pose = k => S.cine?.actors[k]?.pose || null;
  const HELD = ['phone_pickup', 'phone_dial', 'phone_listen', 'phone_voicemail', 'phone_return'], ALEX_HD = new Set(Object.values(CINE).flatMap(c => Object.entries(c.poses || {}).filter(([, q]) => q.atlas === 'alex_maint').map(([k]) => k)));
  const trig = id => runEffects(room.triggers.find(q => q.id === id).effects);
  const bad = {}, note = (k, v) => { (bad[k] = bad[k] || []).length < 3 && bad[k].push(v) };
  const seen = {};
  const watch = () => { if (LEVEL !== 'maintenance') return; const c = S.cine, e = pose('evan'), a = pose('alex');
    if (c) { (seen[c.id] = seen[c.id] || new Set()); for (const q of [e, a, pose('rose')]) if (q) seen[c.id].add(q) }
    if (a && ALEX_HD.has(a) && (c.actors.alex.face ?? npc('alex')?.face) < 0) (seen.left = seen.left || new Set()).add(a);
    if (!!(e && HELD.includes(e)) !== shown('phone_off')) note('phone', [c?.id, e, shown('phone_off')]);
    if (shown('phone') === shown('phone_off')) note('phone_double', c?.id);
    if ((shown('cord') || shown('cord_low')) !== shown('phone_off') || (shown('cord') && shown('cord_low'))) note('cord', [c?.id, e]);
    if (['cabinet', 'cabinet_fallen', 'cabinet_tipping', 'cabinet_landed'].filter(shown).length !== 1) note('cabinet', [c?.id, dlg[0]?.node]);
    if (!S.flags.mr_coast_revealed && shown('window_coast')) note('coast_early', c?.id);
    if (npc('rose') && !S.flags.mr_land_seen) note('rose_early', c?.id);
    if (npc('alex') && npc('alex_dressed')) note('two_alex', c?.id);
    if (S.flags.mr_clothes_given && ['clothes_carry', 'clothes_hold', 'clothes_present'].includes(pose('rose'))) note('bundle_twice', pose('rose'));
    if (p.y > .5 && !c) note('off_floor', p.y) };
  const play = (max = 60 * 120) => { let n = 0; do { pressed = n % 9 === 0 ? {use: 1} : {}; step(dt); watch() } while (LEVEL === 'maintenance' && (S.cine || S.run || dlg.length) && n++ < max); if (LEVEL === 'maintenance') { const x0 = p.x; keys = {left: true}; for (let i = 0; i < 12; i++) step(dt); keys = {}; if (blocker(x0, p.z, p.y) || x0 - p.x < 8) note('trapped', [x0, p.z]); p.x = x0 }
    return n < max };
  const part = id => { const P = prop(id); p.x = P.cx + 9; p.z = P.zf; p.vx = p.vz = 0; const r = useUtility('telekinesis', P); if (!r.ok) return r; let tether = false;
    for (let i = 0; i < 90; i++) { step(dt); watch(); tether = tether || (S.tkFlights.length && p.pose?.n === 'reach') } return utilityFlag('placed', P) && tether && !p.pose };
  try {
    fresh(); step(dt);
    const lost = IDS.flatMap(id => Object.entries(CINE[id].poses || {}).flatMap(([k, q]) => q.frames.filter(f => !(NSH[q.atlas] || {})[f]).map(f => id + ':' + k)));
    ok('12 cinematics, all authored pose frames resolve', IDS.length === 12 && !lost.length, {n: IDS.length, lost});
    ok('kit frames resolve and no clinic stand-in is drawn', room.props.every(P => !P.env || HF(P.env)) && !room.props.some(P => /clinic|bedroom_door/.test(P.env || '')) && !(room.bg || []).length);
    ok('opens on clouds, cabinet up, phone on the hook, clock on the wall, no Rose, sheet blank', shown('window') && !shown('window_coast') && shown('cabinet') && shown('phone') && shown('clock') && HF(prop('clock').env) && !npc('rose') && shown('paper') && !shown('paper_layout'));
    {const c = prop('window').composite, d = prop('window_coast').composite; ok('both window states share one frame', c.width === d.width && c.height === d.height && prop('window').cx === prop('window_coast').cx && prop('window').elev === prop('window_coast').elev)}
    {const P = prop('tendril'), f = HF(P.env), M = room.magick, C = CINE.cine_mr_first_reach.release, hx = jx(C.x) - M.hand[0], hy = sy(jz(C.y), M.hand[1]);
      ok("Evan's tendril is rooted at his drawn hand", Math.abs(P.cx - hx) <= 1.5 && Math.abs(sy(P.zf, P.elev) - hy) <= 5 && Array.isArray(f.pivot) && f.pivot[0] > f.w / 2, {dx: P.cx - hx, dy: sy(P.zf, P.elev) - hy, pivot: f.pivot, w: f.w})}

    {const P = prop('phone_off'), c = prop('cord'), w = c.composite, C = CINE.cine_mr_voicemail.intro.find(q => q.place?.actor === 'evan').place, top = sy(P.zf, P.elev), cb = sy(c.zf, c.elev), hand = sy(jz(C.y), 55);
      ok('the phone hangs at the reach of his hand and the cord box spans hand to plate', Math.abs(top - hand) < 9 && c.cx - jx(w.width) / 2 < jx(C.x) + 6 && c.cx + jx(w.width) / 2 > P.cx - 4 && cb > top + 10 && cb - jx(w.height) < top, {top, hand, cb})}
    // --- the whole scene, played
    for (const id of ['mr_help', 'mr_draw', 'mr_draw_2']) { trig(id); if (!play()) note('stuck', id) }
    ok('two drawing states stay on the desk', shown('paper_layout') && shown('paper_detail') && !shown('paper_done'));
    trig('mr_draw_3'); if (!play()) note('stuck', 'mr_draw_3');
    ok('the last stroke runs on into the discovery', S.flags.l_maint_sketch_done && S.flags.mr_coached && shown('paper_done') && seen.cine_mr_discovery?.has('first_reach') && seen.cine_mr_discovery.has('reach_failed') && !S.flags.mr_awakened, Object.keys(seen));
    keys.utility = true; pressed = {utility: 1}; for (let i = 0; i < 40; i++) step(dt);
    ok('holding U shows the focus pose only', S.mrFocus && p.pose?.n === 'focus' && !S.cine && !S.flags.mr_awakened);
    keys.utility = false; step(dt); ok('letting go starts the reach', S.cine?.id === 'cine_mr_first_reach', S.cine?.id); if (!play()) note('stuck', 'first_reach');
    ok('both boys awakened, combat still off', S.flags.mr_awakened && S.flags.awakening_evan && S.flags.awakening_alex && S.dis.has('offense') && !(room.enemies || []).length);
    ok('parts 2 and 3: reach pose and tether while the part flies, then released', part('part_2') === true && part('part_3') === true && S.goal === 'Talk to Alex.', S.goal);
    ok('the third part stays optional and still works', part('part_1') === true);
    trig('mr_practice_done'); if (!play()) note('stuck', 'cabinet');
    ok('the cabinet stays down', shown('cabinet_fallen') && S.flags.mr_cabinet_down);
    loadGame(); step(dt); ok('... and after a reload, with all three parts in the bin', shown('cabinet_fallen') && !shown('cabinet') && [1, 2, 3].every(i => utilityFlag('placed', prop('part_' + i)) && Math.abs(prop('part_' + i).cx - prop('bin_slot_' + i).cx) < 1));
    for (const id of ['mr_cabinet', 'mr_phone', 'mr_window_chat']) { trig(id); if (!play()) note('stuck', id) }
    ok('phone back on the hook after the call', S.flags.l_maint_voicemail_left && shown('phone') && !shown('phone_off') && !shown('cord'));
    trig('mr_window'); if (!play(60 * 200)) note('stuck', 'window');
    ok('land, Rose, clothes, then the drone bay as Emera', LEVEL === 'bay' && HERO === 'emera' && S.flags.mr_coast_revealed && S.flags.mr_land_seen && S.flags.mr_clothes_given, {LEVEL, HERO});
    const used = {evan: new Set(), alex: new Set(), rose: new Set()}; for (const id of IDS) for (const [k, q] of Object.entries(CINE[id].poses || {})) if (seen[id]?.has(k)) for (const f of q.frames) used[q.atlas.split('_')[0]]?.add(f);
    ok('every approved key pose is staged', used.evan.size === 18 && used.alex.size === 12 && used.rose.size === 6, {evan: used.evan.size, alex: used.alex.size, rose: used.rose.size,
      left: ['evan', 'alex', 'rose'].flatMap(w => Object.keys(NSH[w + '_maint']).filter(f => !used[w].has(f)))});
    ok('left-facing Alex uses the approved poses, flipped, and stands in them too', seen.left?.size >= 2 && !META.alex_maint.no_mirror && LEVELS.maintenance.rooms.maintenance.npcs.find(n => n.id === 'alex').idleSheet === 'alex_maint' && !!NSH.alex_maint[META.alex_maint.anims.idle[0]]?.[1], seen.left && [...seen.left]);
    ok('off-hook plate and one cord exactly while the receiver is drawn in his hand', !bad.phone && !bad.phone_double && !bad.cord, bad);
    ok('one cabinet, one Alex, one bundle at any time', !bad.cabinet && !bad.two_alex && !bad.bundle_twice, bad);
    ok('no land and no Rose before their cue; nobody left off the floor; Evan can walk away after every beat', !bad.trapped && !bad.coast_early && !bad.rose_early && !bad.off_floor && !bad.stuck, bad);
    ok('no missing art, prop or actor', !faults().length, faults().slice(0, 5));

    // --- skip and abort
    const DONE = {cine_mr_argument: ['mr_help_done'], cine_mr_draw_1: ['mr_stroke_1'], cine_mr_draw_2: ['mr_stroke_2'], cine_mr_draw_3: ['l_maint_sketch_done', 'mr_coached'], cine_mr_first_reach: ['mr_awakened'], cine_mr_cabinet: ['mr_cabinet_down'],
      cine_mr_privacy: ['l_maint_voicemail_left'], cine_mr_future: ['mr_window_chat_done'], cine_mr_land: ['mr_coast_revealed', 'mr_land_seen', 'mr_clothes_given']};
    const res = Object.entries(DONE).map(([id, want]) => { fresh(); startCine(id); step(dt); let n = 0; while (LEVEL === 'maintenance' && (S.cine || dlg.length || CX) && n++ < 1200) { if (S.cine) S.cine.skipReq = 1; pressed = dlg[0]?.ch ? {use: 1} : {}; step(dt) } return want.every(f => S.flags[f]) ? null : [id, n, S.cine?.id] }).filter(Boolean);
    ok('skipping any beat gives the same story flags', !res.length, res);
    fresh(); startCine('cine_mr_privacy'); for (let i = 0; i < 200; i++) { pressed = {use: i % 12 === 0 ? 1 : 0}; step(dt) } endCine('abort'); step(dt);
    ok('an aborted call leaves the phone on the hook and no flag', shown('phone') && !shown('phone_off') && !shown('cord') && !S.flags.l_maint_voicemail_left);
  } catch (e) { ok('no exception', false, String(e && e.stack || e)) }
  return {checks, info: {}};
})()
