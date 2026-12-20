// Fang's Point blocking level, its wrench, hostage and boarding beats and the assembled Blue Rose (content/levels/test_fangs_point; design/levels/fangs_point/INTEGRATION.md).
// Checks what must stay true while the author retunes it: the trigger plays it once, the hit reactions start when the
// wrench arrives, poses resolve, control returns, skip and abort are clean, a restart resets it. No timing is asserted.
(async () => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, F = 'test_fp_wrench_thrown', ID = 'cine_fp_wrench_throw', J = CINE[ID];
  const run = s => { for (let i = 0; i < Math.round(s / dt); i++) step(dt); };
  const prop = id => room.props.find(q => q.id === id), vis = () => npcsHere().map(n => n.id).filter(i => i.startsWith('fp_')).sort().join();
  const fresh = () => { beginFP('wrench'); keys = {}; pressed = {}; CDIAG.length = 0; run(.3); };
  const use = () => { p.x = jx(188); p.z = jz(212); p.vx = p.vz = 0; run(.1); pressed = {use: 1}; step(dt); pressed = {}; };
  const toEnd = () => { let n = 0; while (S.cine && n++ < 60 * 60) step(dt); return n * dt; };
  const free = () => { const x0 = p.x; keys = {right: true}; run(.4); keys = {}; return p.x - x0; };
  const chain = J.end; J.end = J.end.filter(e => !e.cinematic);   // the wrench checks run without the hostage beat that follows it
  try {
    fresh(); for (let i = 0; i < 200 && !(SPR.emera_illustrated?.idle0 && NSH.emera_throw?.emera_throw__throw_ready); i++) await new Promise(r => setTimeout(r, 25));   // the opt-in sheet is cut after the level asks for it
    fresh();
    ok('the room opens with Emera on her approved illustrated sheet', rk === 'fp_lower_dock' && HERO === 'emera' && heroSpriteKey() === 'emera_illustrated', [rk, HERO, heroSpriteKey()]);
    const setOf = a => SPR[a] || NSH[a] || {};
    const miss = Object.entries(J.poses).flatMap(([k, P]) => P.frames.filter(f => !setOf(P.atlas)[f]).map(f => k + ':' + f));
    ok('every pose frame resolves', !miss.length, miss);
    ok('Sophetia and Evan have their own sheets (no stand-in passer-by)', room.npcs.filter(n => n.id.startsWith('fp_')).every(n => n.sheet && NSH[n.sheet] && META[n.sheet].anims.idle), room.npcs.map(n => [n.id, n.sheet, n.code]));
    ok('Sophetia and Evan play the approved paired frames (no stand-ins left)', Object.entries(J.poses).every(([k, P]) => k.startsWith('emera_') ? P.atlas === 'emera_throw' : /^(sophetia|evan)_fpw$/.test(P.atlas)) && !Object.values(J.poses).some(P => P.art_needed));
    const w0 = {cx: prop('wrench').cx, elev: prop('wrench').elev, wy: prop('wrench').wy};
    use();
    ok('the wrench interaction starts the beat', S.cine?.id === ID, S.cine?.id);
    let drop = null, contact = null, hit = null, n = 0;
    while (S.cine && n++ < 60 * 60) { const P = prop('wrench'); drop = {x: P.cx, z: P.zf, wy: P.wy}; step(dt); if (!S.cine) break;
      const pose = cineActor('sophetia').pose; if (pose === 'soph_hit' && hit == null) { hit = S.cine.clock; const so = cineObj(cineActor('sophetia')).x, ev = cineObj(cineActor('evan')).x; contact = {gap: Math.abs(P.cx - so) / K, grip: (ev - so) / K, evan: cineActor('evan').pose}; } }
    ok('the hit lands on the grip (Sophetia\'s hand on Evan\'s wrist) and frees Evan on the same frame', contact && Math.abs(contact.gap - 17) < 4 && Math.abs(contact.grip - 33.5) < 1.5 && contact.evan === 'evan_free', contact);
    ok('the dropped wrench hands over to the floor wrench without a jump', drop && Math.hypot(drop.x - prop('wrench_floor').cx, drop.z - prop('wrench_floor').zf) < 1 && Math.abs(drop.wy - prop('wrench_floor').wy) < 1, drop);
    ok('it finishes: control, camera and poses are handed back', !S.cine && !camShot && !p.kin && !p.hidden && !p.pose && free() > 5, {cine: S.cine?.id, camShot, kin: p.kin});
    ok('the outcome stays: actors and wrench where the beat left them', S.flags[F] && vis() === 'fp_evan_after,fp_sophetia_after', vis());
    ok('the bench wrench is back in its authored place (hidden by its flag)', Math.abs(prop('wrench').cx - w0.cx) < .01 && Math.abs(prop('wrench').elev - w0.elev) < .01 && prop('wrench').wy === w0.wy && !prop('wrench').mv);
    ok('no missing pose, prop or camera diagnostics', !CDIAG.length, CDIAG);
    use(); ok('it plays once: the trigger does not fire again', !S.cine, S.cine?.id);
    for (const d of [1 / 144, 1 / 60, 1 / 30, 1 / 20]) {   // the wrench is drawn in her hand until release: never two, never none
      fresh(); use(); let two = 0, none = 0, rel = null, fly = null, hit = null, free_ = null, i = 0;
      while (S.cine && i++ < 9000) { step(d); if (!S.cine) break; const a = cineActor('emera').pose || '', P = prop('wrench'), held = /ready|aim|raise/.test(a);
        if (held && !P.hid) two++; if (!held && P.hid) none++;
        if (a === 'emera_release' && rel == null) rel = i; if (P.mv && fly == null) fly = i;
        if (cineActor('sophetia').pose === 'soph_hit' && hit == null) hit = i; if (cineActor('evan').pose === 'evan_free' && free_ == null) free_ = i; }
      ok('one wrench at every frame, release and contact in step (' + Math.round(1 / d) + ' fps)', !two && !none && rel != null && rel === fly && hit != null && hit === free_, {two, none, rel, fly, hit, free_}); }
    fresh(); ok('restart resets the beat', !S.flags[F] && vis() === 'fp_evan,fp_sophetia' && !S.cine, vis());
    for (const at of [.1, 1.2, 3.3, 3.8]) { fresh(); use(); run(at); S.cine.skipReq = 1; const took = toEnd();
      ok('skip at ' + at + ' s ends in the same state, at once', took < .2 && S.flags[F] && vis() === 'fp_evan_after,fp_sophetia_after' && !prop('wrench').mv && Math.abs(prop('wrench').cx - w0.cx) < .01 && !camShot && free() > 5, {took, vis: vis()}); }
    fresh(); use(); run(3.2); endCine('abort');
    ok('abort applies no outcome and puts everything back', !S.flags[F] && vis() === 'fp_evan,fp_sophetia' && !prop('wrench').mv && Math.abs(prop('wrench').cx - w0.cx) < .01 && !camShot);
    fresh(); use(); run(3.2); fresh(); ok('restart in mid-flight is clean', !S.cine && !S.flags[F] && !prop('wrench').mv && Math.abs(prop('wrench').cx - w0.cx) < .01);
    // ----- the connected level (2026-12-20): rooms, leads, hand-overs and the shared spatial frame
    const at = (x, y) => { p.x = jx(x); p.z = jz(y); p.vx = p.vz = 0; run(.1); };
    const useAt = (x, y) => { at(x, y); pressed = {use: 1}; step(dt); pressed = {}; };
    const until = (f, s = 12) => { let n = 0; while (!f() && n++ < s / dt) step(dt); return !!f(); };
    const here = () => ({rk, HERO, cine: S.cine?.id, flags: Object.keys(S.flags).filter(k => k.startsWith('test_fp_'))});
    J.end = chain;
    for (const skip of [false, true]) { const tag = skip ? ' (skipping every cinematic)' : '';
      const cine = id => { const on = until(() => S.cine?.id === id, 6); if (on && skip) { run(.2); S.cine.skipReq = 1; } return on && until(() => S.cine?.id !== id, 20); };
      beginFP('walk'); keys = {}; pressed = {}; CDIAG.length = 0; run(.3);
      ok('the level opens on Evan in the concourse' + tag, rk === 'fp_skyport' && HERO === 'evan' && !S.dis.has('attack'), here());
      keys = {right: true}; const arrived = until(() => rk === 'fp_checkpoint'); keys = {}; ok('he walks through to the checkpoint' + tag, arrived, here());
      run(.6); at(140, 215); run(.3); const g = S.enc?.mobs[0];
      ok('the registered Guardian starts and the room locks' + tag, g?.k === 'guardian' && g.hp === ENEMIES.guardian.stats.hp && exitLocked(room.exits[0]), [g?.k, g?.hp]);
      killEnemy(g); ok('its defeat plays the collapse' + tag, until(() => S.flags.test_fp_guardian_down, 12) && cine('cine_fp_split'), here());
      ok('control passes to Sophetia at the landing' + tag, until(() => rk === 'fp_service_corridor' && !S.run) && HERO === 'sophetia' && S.party.join() === 'sophetia' && heroSpriteKey() === 'sophetia_standin' && S.dis.has('attack'), here());
      ok('she can walk' + tag, free() > 5); useAt(350, 206);
      ok('the doorknob beat plays from the door' + tag, cine('cine_fp_doorknob') && S.flags.test_fp_door_open, here());
      ok('control passes to Emera on the dock' + tag, until(() => rk === 'fp_lower_dock' && !S.run) && HERO === 'emera' && heroSpriteKey() === 'emera_illustrated', here());
      use(); ok('the one wrench cinematic plays inside the level' + tag, cine(ID) && S.flags[F], here());
      ok('the hostage beat follows and all three board the Blue Rose' + tag, cine('cine_fp_hostage') && S.flags.test_fp_boarded, here());
      ok('control passes to Alex at the corridor' + tag, until(() => rk === 'fp_observation' && !S.run) && HERO === 'alex', here());
      keys = {right: true}; const seen = until(() => S.cine?.id === 'cine_fp_window'); keys = {}; ok('the window cinematic starts where he reaches it' + tag, seen && cine('cine_fp_window'), here());
      ok('the airship beat closes the level' + tag, until(() => rk === 'fp_lower_dock', 8) && cine('cine_fp_airship') && until(() => !running || S.done, 4), here());
      ok('no missing pose, prop or camera diagnostics in the level' + tag, !CDIAG.length, CDIAG.slice(0, 4)); }
    J.end = chain;
    {beginFP('wrench'); run(.3); const B = room.props.filter(q => /^br_/.test(q.id)), parts = B.filter(q => !/^br_drive_/.test(q.id)), drives = B.filter(q => /^br_drive_/.test(q.id));
      ok('the Blue Rose: every part shares one origin and registers by its frame pivot', parts.length === 6 && parts.every(q => q.jxp === parts[0].jxp && q.jyp === parts[0].jyp && q.elev === parts[0].elev && Array.isArray(HF(propSprite(q))?.pivot)), parts.map(q => [q.id, q.jxp, q.elev]));
      ok('six independently switchable drives, each with the six approved states', drives.length === 6 && drives.every(q => ['off', 'on', 'burnt', 'open', 'rep_closed', 'rep_open'].every(a => HF(q.anims?.[a]?.frames?.[0]))), drives.map(q => q.id));
      ok('hull and gate swap states (damaged hull, open gate) on the same registration', ['br_hull', 'br_gate'].every(id => Object.values(prop(id).anims).every(a => HF(a.frames[0])?.pivot)), null);
      ok('deck layering: far rail and hull paint behind deck actors, near rail and gate in front', prop('br_rail_far').sortOff < prop('br_hull').sortOff + 1e-9 && prop('br_hull').sortOff < 0 && prop('br_rail_near_bow').sortOff >= 0 && prop('br_gate').sortOff > 0);
      const H = CINE.cine_fp_hostage, miss = Object.entries(H.poses).flatMap(([k, P]) => P.frames.filter(f => !(NSH[P.atlas] || {})[f]).map(f => k + ':' + f));
      ok('every hostage and boarding pose frame resolves', !miss.length, miss);
      const R = LFPT.rooms.find(r => r.id === 'fp_lower_dock'), npc = id => R.npcs.find(n => n.id === id);
      ok('aboard: Emera held 11 px ahead of Sophetia, all three standing on the deck', npc('fp_emera_aboard').pos.x - npc('fp_sophetia_aboard').pos.x === 11 && ['fp_sophetia_aboard', 'fp_emera_aboard', 'fp_evan_aboard'].every(i => npc(i).elevation === 36));}
    beginFP('guardian'); run(.4); keys = {tab: true}; switchChar(); keys = {}; ok('a story lead cannot be switched away', HERO === 'evan' && S.party.length === 1);
    {const W = FP_WORLD, near = (a, b, d) => Math.abs(a - b) <= d;
      ok('spatial frame: window over window, door behind door, landing under the collapse', near(W.fp_observation + 261, W.fp_lower_dock + 243, 6) && near(W.fp_service_corridor + 385, W.fp_lower_dock + 58, 6)
        && near(W.fp_checkpoint + ROOMS.fp_checkpoint.props.find(q => q.id === 'split_rubble').jxp, W.fp_service_corridor + ROOMS.fp_service_corridor.spawns.landing.x / K, 12) && near(W.fp_checkpoint + ROOMS.fp_checkpoint.jw, W.fp_observation, 2), W);}
    {const bad = []; for (const l in LEVELS) if (l !== 'fptest') for (const r of Object.values(LEVELS[l].rooms || {})) for (const q of r.props || []) if (HFPB.frames[q.env]) bad.push(l + '/' + r.id + '/' + q.id);
      ok('the blocking kit (with its placeholder ship) is used by the test level only', !bad.length, bad);}
  } catch (e) { ok('probe ran', false, String(e && e.stack || e)); }
  J.end = chain;
  HERO = 'evan'; begin('littest'); keys = {}; pressed = {}; CDIAG.length = 0;   // leave a hero that exists in the running level
  return {checks};
})()
