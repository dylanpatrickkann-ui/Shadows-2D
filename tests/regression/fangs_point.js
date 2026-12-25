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
    const said = [], tick = () => { if (dlg.length) { const q = dlg[0]; if (said[said.length - 1] !== q.who + ': ' + q.s) said.push(q.who + ': ' + q.s); pressed = {use: 1}; step(dt); pressed = {}; } step(dt); };   // reads each line, then presses on
    const until = (f, s = 12) => { let n = 0; while (!f() && n++ < s / dt) tick(); return !!f(); };
    const here = () => ({rk, HERO, cine: S.cine?.id, flags: Object.keys(S.flags).filter(k => k.startsWith('test_fp_'))});
    J.end = chain;
    for (const skip of [false, true]) { const tag = skip ? ' (skipping every cinematic)' : '';
      const cine = id => { const on = until(() => S.cine?.id === id, 6); if (on && skip) { run(.2); S.cine.skipReq = 1; } return on && until(() => S.cine?.id !== id, 60); };
      beginFP('walk'); keys = {}; pressed = {}; CDIAG.length = 0; run(.3);
      ok('the level opens on Evan in the concourse' + tag, rk === 'fp_skyport' && HERO === 'evan' && !S.dis.has('attack'), here());
      keys = {right: true}; const arrived = until(() => rk === 'fp_checkpoint'); keys = {}; ok('he walks through to the checkpoint' + tag, arrived, here());
      run(.6); at(140, 215); run(.3); const g = S.enc?.mobs[0];
      ok('the registered Guardian starts and the room locks' + tag, g?.k === 'guardian' && g.hp === ENEMIES.guardian.stats.hp && exitLocked(room.exits[0]), [g?.k, g?.hp]);
      killEnemy(g); ok('its defeat plays the collapse' + tag, until(() => S.flags.test_fp_guardian_down, 12) && cine('cine_fp_split'), here());
      ok('control passes to Sophetia at the landing' + tag, until(() => rk === 'fp_service_corridor' && !S.run && !S.cine, 40) && S.flags.test_fp_split && HERO === 'sophetia' && S.party.join() === 'sophetia' && heroSpriteKey() === 'sophetia_standin' && S.dis.has('attack'), here());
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
    // ----- the approved gangplank (2026-12-20 supplement): layers, registration, mooring, foot path, skip and abort
    J.end = chain;
    {beginFP('wrench'); run(.3); const R = LFPT.rooms.find(r => r.id === 'fp_lower_dock'), G = ['brg_plank', 'brg_gate_plate', 'brg_rail_near'].map(prop), B = ['br_hull', 'br_rail_near_bow', 'br_rail_near_stern', 'br_gate'].map(prop);
      const key = q => q.zf / K + (q.sortOff || 0) / K + 190;   // depth key in room px (what the depth sort compares, actors use their depth)
      const fr = q => HF(propSprite(q)), XT = G[0].cx / K, DT = 184.8, XH = 457.23, XP = 441.04;
      const surf = x => x <= XP ? 0 : x <= XH ? 1.5 * (x - XP) / (XH - XP) : 1.5 + 34.5 * (Math.min(x, XT) - XH) / (XT - XH);
      ok('the staged boarding stairs are gone: no stairs or second bridge in the room', !R.props.some(q => /stairs|bridge|gangway/.test(q.id + ' ' + (q.sprite || ''))) && R.props.filter(q => /^brg_/.test(q.id)).length === 3, R.props.map(q => q.id));
      ok('gangplank: three approved layers on one origin, registered by their frame pivots, from their own atlas', G.every(q => q && q.cx === G[0].cx && q.zf === G[0].zf && q.elev === G[0].elev && Array.isArray(fr(q)?.pivot) && fr(q).im === 64));
      ok('gangplank is a dock prop, not parented to the ship (own position)', G[0].cx !== B[0].cx && !G.some(q => q.top));
      const gapL = (B[1].cx - fr(B[1]).pivot[0] + fr(B[1]).w) / K, gapR = (B[2].cx - fr(B[2]).pivot[0]) / K;
      ok('its gate end lands in the side gate: hinge inside the near-rail opening (3.2 ft)', XT > gapL + 4 && XT < gapR - 4 && Math.abs((gapR - gapL) * K / 11.67 - 3.2) < .2, {XT, gapL, gapR});
      const hullBottom = Math.max(...room.props.filter(q => /^br_(hull|drive_p)/.test(q.id)).map(q => { const f = fr(q); return sy(q.zf, 0) - (Array.isArray(f.pivot) ? f.pivot[1] - f.h : 0) - q.elev; }));
      ok('the Blue Rose is moored beyond the dock edge: hull and port drives clear the dock\'s far edge, origin past the hangar column', hullBottom < sy(jz(190), 0) && B[0].cx / K >= 430, {hullBottom, edge: sy(jz(190), 0), x: B[0].cx / K});
      ok('the Blue Rose keeps 36 ft (420 engine px) and its six drives', Math.abs(fr(B[0]).w - 425.87) < .01 && room.props.filter(q => /^br_drive_/.test(q.id)).length === 6);
      const dockEnd = (G[0].cx - fr(G[0]).pivot[0]) / K;
      ok('dock end on the dock at its edge (plate tip within 4 px of the modelled tip, depth 190-200)', Math.abs(dockEnd - XP) < 4 && XP > 0, {dockEnd, XP});
      const kNear = Math.max(...B.slice(1).map(key)), kDrive = Math.max(...room.props.filter(q => /^br_drive_p/.test(q.id)).map(key));
      ok('depth order: ship near rail, gate and drives < plank < everyone on it (from 184.8) < plank near rail < actors on the dock (212)', kNear < key(G[0]) && kDrive < key(G[0]) && key(G[0]) < DT && key(G[2]) > 205 - .01 && key(G[2]) < 212 && key(G[1]) > key(B[0]) && key(G[1]) < 179.8, {kNear, kDrive, plank: key(G[0]), plate: key(G[1]), near: key(G[2])});
      const propVisible = q => !q.cond || cond(q.cond); S.flags.test_fp_plank_withdrawn = 1; ok('withdrawing the plank (flag test_fp_plank_withdrawn) hides all three layers and nothing else', G.every(q => !propVisible(q)) && B.every(q => propVisible(q))); delete S.flags.test_fp_plank_withdrawn;
      // play the beat: wrench (skipped) -> hostage; sample every frame
      fresh(); use(); run(.3); S.cine.skipReq = 1; until(() => S.cine?.id === 'cine_fp_hostage', 4);
      const st = {foot: 0, footAt: null, grip: 0, gripAt: null, order: 0, onPlank: {emera: 0, sophetia: 0, evan: 0}, rail: 0, ends: null};
      const A = k => { const o = cineObj(cineActor(k)); return {x: o.x / K, d: o.z / K + 190, h: (o.y || 0) / K, key: o.z / K + 190 + (o.sortOff || 0) / K}; };
      let n = 0; while (S.cine?.id === 'cine_fp_hostage' && n++ < 60 * 20) { step(dt); if (S.cine?.id !== 'cine_fp_hostage') break;
        const a = {emera: A('emera'), sophetia: A('sophetia'), evan: A('evan')};
        for (const k in a) { const q = a[k]; if (q.x > XP + .5 && q.x < XT - .5 && q.d > 183) { st.onPlank[k]++; const e = Math.abs(q.h - surf(q.x)); if (e > st.foot) { st.foot = e; st.footAt = [k, q]; } } }
        const e = a.emera, so = a.sophetia;
        if (so.x > XP - 11 && e.d > 183 && cineActor('emera').pose?.startsWith('emera_escort')) { const g = Math.max(Math.abs(e.x - so.x - 11), Math.abs((so.d - so.h) - (e.d - e.h) - .5)); if (g > st.grip) { st.grip = g; st.gripAt = [e, so]; } if (so.key <= e.d) st.order++; }
        if (e.d < 183 && e.h > 30 && key(G[2]) < e.d) st.rail++; }
      ok('everyone climbs on the plank (feet on its surface within 0.6 px, never sliding at the wrong height)', st.foot < .6 && Object.values(st.onPlank).every(v => v > 10), st);
      ok('the hostage grip holds on the slope: Emera 11 px ahead, the flat-dock screen offset, within 1 px', st.grip < 1, st);
      ok('Sophetia stays in front of Emera all the way up (her hands over the wrist and ear)', !st.order, st.order);
      ok('lineup on deck inside the gate: Emera 11 px ahead of Sophetia, everyone at deck height behind the ship\'s near rail', S.flags.test_fp_boarded && npcsHere().some(q => q.id === 'fp_emera_aboard') && !CDIAG.length, {flags: Object.keys(S.flags), diag: CDIAG.slice(0, 3)});
      const g0 = G.map(q => [q.cx, q.zf, q.elev]), b0 = room.props.filter(q => /^br_/.test(q.id)).map(q => [q.id, q.cx, q.zf, q.elev, q.animName || null]);
      for (const at of [1, 4.2, 5.6, 6.4, 7.0, 7.6]) { fresh(); use(); run(.3); S.cine.skipReq = 1; until(() => S.cine?.id === 'cine_fp_hostage', 4); run(at); const was = S.cine?.id; if (S.cine) S.cine.skipReq = 1; const took = toEnd();
        const aboard = ['fp_sophetia_aboard', 'fp_emera_aboard', 'fp_evan_aboard'].every(i => npcsHere().some(q => q.id === i) || rk !== 'fp_lower_dock');
        ok('hostage beat: skip at ' + at + ' s ends boarded at once, gangplank and ship untouched', was === 'cine_fp_hostage' && took < .3 && S.flags.test_fp_boarded && aboard && G.every((q, i) => q.cx === g0[i][0] && q.zf === g0[i][1] && q.elev === g0[i][2]) && !CDIAG.length, {at, was, took, aboard, diag: CDIAG.slice(0, 2)}); }
      fresh(); use(); run(.3); S.cine.skipReq = 1; until(() => S.cine?.id === 'cine_fp_hostage', 4); run(6.4); endCine('abort');
      ok('hostage beat: abort mid-crossing applies no outcome and puts actors, gangplank and ship back', !S.flags.test_fp_boarded && vis() === 'fp_evan_after,fp_sophetia_after' && G.every((q, i) => q.cx === g0[i][0] && q.zf === g0[i][1]) && room.props.filter(q => /^br_/.test(q.id)).every((q, i) => q.cx === b0[i][1] && q.zf === b0[i][2] && (q.animName || null) === b0[i][4]), {vis: vis(), gate: prop('br_gate').animName});}
    // ----- the approved continuation (2026-12-24): Xeras, the shove and collapse, the retreat, the floor cut, the descent
    {const IDS = ['cine_fp_split', 'cine_fp_floor_cut', 'cine_fp_fall'], sheet = ['fp_split_cast', 'fp_split_pairs'];
      const split = () => { beginFP('guardian'); keys = {}; pressed = {}; run(.3); if (S.enc) S.enc.mobs.length = 0; S.enc = null; S.flags.test_fp_guardian_down = 1; at(300, 215); CDIAG.length = 0; said.length = 0; startCine(IDS[0]); };
      split(); for (let i = 0; i < 200 && !(NSH.xeras_fps && NSH.fp_shove_pair && NSH.fp_descent_pair); i++) await new Promise(q => setTimeout(q, 25));
      const miss = IDS.concat('cine_fp_doorknob').flatMap(id => Object.entries(CINE[id].poses || {}).flatMap(([k, P]) => P.frames.filter(f => !(SPR[P.atlas] || NSH[P.atlas] || {})[f]).map(f => id + '/' + k + ':' + f)));
      ok('continuation: every pose frame resolves', !miss.length, miss);
      ok('no stand-in poses in the continuation; only Evan\'s two doorknob poses still wait for art', IDS.every(id => !Object.values(CINE[id].poses || {}).some(P => P.art_needed)) && Object.values(CINE.cine_fp_doorknob.poses).filter(P => P.art_needed).length === 2);
      const seq = [], twin = {evan: 0, alex: 0}, beams = []; let mir = 0, n = 0, fall = null, up = null;
      split(); const vNow = id => { const a = cineActor(id); return a && !cineObj(a)?.cineHid && !cineObj(a)?.hidden ? a.pose || 'default' : null; };
      while ((S.cine || S.run) && n++ < 60 * 90) { const id = S.cine?.id; if (id && seq[seq.length - 1] !== id) seq.push(id);
        if (id === IDS[0]) { const e = vNow('evan'), a = vNow('alex'); if (/^e_(reach|contact)/.test(e || '') && a) twin.alex++; if (cineObj(cineActor('xeras'))?.face < 0) mir++; if (S.cine.beams?.length) beams.push(S.cine.clock); }
        tick(); }
      ok('split, floor cut and descent chain on their own and hand control to Sophetia', seq.join() === IDS.join() && !S.cine && rk === 'fp_service_corridor' && HERO === 'sophetia' && S.flags.test_fp_split && S.flags.test_fp_landed, [seq, rk, HERO]);
      ok('one Alex on screen while the joined shove frame is drawn', !twin.alex, twin);
      ok('Xeras is never mirrored (eyepatch and medals stay on their side)', !mir, mir);
      ok('the ring draws its beam before the floor opens', beams.length > 5, beams.length);
      const lines = ['fp_split_talk', 'fp_fall_talk'].map(k => LFPTDLG[k]).filter(Boolean);
      const first = ['Scarred man: Sophetia.', 'Sophetia: Xeras.', 'Evan: Alex!', 'Alex: I’ll find you, man!', 'Xeras: Improved.'].map(q => said.indexOf(q));
      ok('the lines play once, in the manuscript\'s order, and he is named only after Sophetia names him', lines.length === 2 && first.every((v, i) => v >= 0 && (!i || v > first[i - 1])) && new Set(said).size === said.length && !said.slice(0, first[1]).some(q => q.startsWith('Xeras:')), [first, said]);
      ok('no missing pose, prop or camera diagnostics', !CDIAG.length, CDIAG.slice(0, 4));
      ok('she walks away from the landing on her own feet', free() > 5);
      const X = LFPT.rooms.find(q => q.id === 'fp_checkpoint').props.find(q => q.id === 'split_rubble');
      ok('the collapse lies between the party and the door Alex and Rose leave by', X.pos.x > 353 + 30 && X.pos.x < 478 - 20, X.pos.x);
      const bad = []; for (const T of [.2, 3, 5.5, 6.2, 9, 13]) { split(); let c = 0; while (S.cine?.id === IDS[0] && c++ < T / dt) tick(); if (S.cine) S.cine.skipReq = 1; const done = until(() => !S.cine && !S.run && rk === 'fp_service_corridor', 6);
        if (!done || HERO !== 'sophetia' || !S.flags.test_fp_split || dlg.length || camShot || CDIAG.length || free() < 5) bad.push([T, rk, HERO, S.cine?.id, dlg.length, CDIAG.slice(0, 2)]); }
      ok('skip at six points of the split always lands on Sophetia below, in control', !bad.length, bad);
      for (const id of IDS.slice(1)) { split(); until(() => S.cine?.id === id, 60); run(.3); if (S.cine) S.cine.skipReq = 1; const done = until(() => !S.cine && !S.run && rk === 'fp_service_corridor', 6);
        ok('skip during ' + id + ' ends in the same place', done && HERO === 'sophetia' && S.flags.test_fp_split && !dlg.length && free() > 5, here()); }
      split(); run(1.2); endCine('abort'); ok('abort applies no outcome and leaves Evan in the checkpoint', !S.flags.test_fp_split && rk === 'fp_checkpoint' && HERO === 'evan' && !camShot && free() > 5, here());
      ok('Xeras\'s overhead sweep is registered for later: nothing in the level refers to it', !/xeras_sweep/.test(JSON.stringify(CINE) + JSON.stringify(LFPT)));}
    beginFP('guardian'); run(.4); keys = {tab: true}; switchChar(); keys = {}; ok('a story lead cannot be switched away', HERO === 'evan' && S.party.length === 1);
    {const W = FP_WORLD, near = (a, b, d) => Math.abs(a - b) <= d;
      ok('spatial frame: window over window, door behind door, landing under the floor cut', near(W.fp_observation + 261, W.fp_lower_dock + 243, 6) && near(W.fp_service_corridor + 385, W.fp_lower_dock + 58, 6)
        && near(W.fp_checkpoint + 353, W.fp_service_corridor + ROOMS.fp_service_corridor.spawns.landing.x / K, 12) && near(W.fp_checkpoint + ROOMS.fp_checkpoint.jw, W.fp_observation, 2), W);}
    {const bad = []; for (const l in LEVELS) if (l !== 'fptest') for (const r of Object.values(LEVELS[l].rooms || {})) for (const q of r.props || []) if (HFPB.frames[q.env]) bad.push(l + '/' + r.id + '/' + q.id);
      ok('the blocking kit (with its placeholder ship) is used by the test level only', !bad.length, bad);}
  } catch (e) { ok('probe ran', false, String(e && e.stack || e)); }
  J.end = chain;
  HERO = 'evan'; begin('littest'); keys = {}; pressed = {}; CDIAG.length = 0;   // leave a hero that exists in the running level
  return {checks};
})()
