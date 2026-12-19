// Fang's Point wrench beat, blocking pass (content/levels/test_fangs_point; design/levels/fangs_point/INTEGRATION.md).
// Checks what must stay true while the author retunes it: the trigger plays it once, the hit reactions start when the
// wrench arrives, poses resolve, control returns, skip and abort are clean, a restart resets it. No timing is asserted.
(async () => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, F = 'test_fp_wrench_thrown', ID = 'cine_fp_wrench_throw', J = CINE[ID];
  const run = s => { for (let i = 0; i < Math.round(s / dt); i++) step(dt); };
  const prop = id => room.props.find(q => q.id === id), vis = () => npcsHere().map(n => n.id).filter(i => i.startsWith('fp_')).sort().join();
  const fresh = () => { HERO = 'emera'; begin('fptest'); keys = {}; pressed = {}; CDIAG.length = 0; run(.3); };
  const use = () => { p.x = jx(98); p.z = jz(212); p.vx = p.vz = 0; run(.1); pressed = {use: 1}; step(dt); pressed = {}; };
  const toEnd = () => { let n = 0; while (S.cine && n++ < 60 * 60) step(dt); return n * dt; };
  const free = () => { const x0 = p.x; keys = {right: true}; run(.4); keys = {}; return p.x - x0; };
  try {
    fresh(); for (let i = 0; i < 200 && !(SPR.emera_illustrated?.idle0 && NSH.emera_throw?.emera_throw__throw_ready); i++) await new Promise(r => setTimeout(r, 25));   // the opt-in sheet is cut after the level asks for it
    fresh();
    ok('the room opens with Emera on her approved illustrated sheet', rk === 'fp_lower_dock' && HERO === 'emera' && heroSpriteKey() === 'emera_illustrated', [rk, HERO, heroSpriteKey()]);
    const setOf = a => SPR[a] || NSH[a] || {};
    const miss = Object.entries(J.poses).flatMap(([k, P]) => P.frames.filter(f => !setOf(P.atlas)[f]).map(f => k + ':' + f));
    ok('every pose frame resolves', !miss.length, miss);
    ok('Sophetia and Evan have their own sheets (no stand-in passer-by)', room.npcs.filter(n => n.id.startsWith('fp_')).every(n => n.sheet && NSH[n.sheet] && META[n.sheet].anims.idle), room.npcs.map(n => [n.id, n.sheet, n.code]));
    ok('Sophetia and Evan stand-in poses say which art they wait for', Object.entries(J.poses).every(([k, P]) => k.startsWith('emera_') || P.art_needed));
    const w0 = {cx: prop('wrench').cx, elev: prop('wrench').elev, wy: prop('wrench').wy};
    use();
    ok('the wrench interaction starts the beat', S.cine?.id === ID, S.cine?.id);
    let drop = null, contact = null, hit = null, n = 0;
    while (S.cine && n++ < 60 * 60) { const P = prop('wrench'); drop = {x: P.cx, z: P.zf, wy: P.wy}; step(dt); if (!S.cine) break;
      const pose = cineActor('sophetia').pose; if (pose === 'soph_hit' && hit == null) { hit = S.cine.clock; contact = {gap: Math.abs(P.cx - cineObj(cineActor('sophetia')).x) / K, evan: cineActor('evan').pose}; } }
    ok('the hit lands with the wrench at Sophetia and frees Evan on the same frame', contact && contact.gap < 14 && contact.evan === 'evan_free', contact);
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
  } catch (e) { ok('probe ran', false, String(e && e.stack || e)); }
  HERO = 'evan'; begin('littest'); keys = {}; pressed = {}; CDIAG.length = 0;   // leave a hero that exists in the running level
  return {checks};
})()
