// Fang's Point blocking level, its wrench, hostage and boarding beats and the assembled Blue Rose (content/levels/fangs_point; design/levels/fangs_point/INTEGRATION.md).
// Checks what must stay true while the author retunes it: the trigger plays it once, the hit reactions start when the
// wrench arrives, poses resolve, control returns, skip and abort are clean, a restart resets it. No timing is asserted.
(async () => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, F = 'fp_wrench_thrown', ID = 'cine_fp_wrench_throw', J = CINE[ID];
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
    const here = () => ({rk, HERO, cine: S.cine?.id, flags: Object.keys(S.flags).filter(k => k.startsWith('fp_'))});
    J.end = chain;
    for (const skip of [false, true]) { const tag = skip ? ' (skipping every cinematic)' : '';
      const cine = id => { const on = until(() => S.cine?.id === id, 6); if (on && skip) { run(.2); S.cine.skipReq = 1; } return on && until(() => S.cine?.id !== id, 60); };
      beginFP('walk'); keys = {}; pressed = {}; CDIAG.length = 0; run(.3);
      ok('the level opens on Evan in the concourse' + tag, rk === 'fp_skyport' && HERO === 'evan' && !S.dis.has('attack'), here());
      keys = {right: true}; const arrived = until(() => rk === 'fp_checkpoint'); keys = {}; ok('he walks through to the checkpoint' + tag, arrived, here());
      run(.6); at(140, 215); run(.3); const g = S.enc?.mobs[0];
      ok('the registered Guardian starts and the room locks' + tag, g?.k === 'guardian' && g.hp === ENEMIES.guardian.stats.hp && exitLocked(room.exits[0]), [g?.k, g?.hp]);
      killEnemy(g); ok('its defeat plays the collapse' + tag, until(() => S.flags.fp_guardian_down, 12) && cine('cine_fp_split'), here());
      ok('control passes to Sophetia at the landing' + tag, until(() => rk === 'fp_service_corridor' && !S.run && !S.cine, 40) && S.flags.fp_split && HERO === 'sophetia' && S.party.join() === 'sophetia' && heroSpriteKey() === 'sophetia_standin' && S.dis.has('attack'), here());
      ok('she can walk' + tag, free() > 5); useAt(350, 206);
      ok('the doorknob beat plays from the door' + tag, cine('cine_fp_doorknob') && S.flags.fp_door_open, here());
      ok('control passes to Emera on the dock' + tag, until(() => rk === 'fp_lower_dock' && !S.run) && HERO === 'emera' && heroSpriteKey() === 'emera_illustrated', here());
      use(); ok('the one wrench cinematic plays inside the level' + tag, cine(ID) && S.flags[F], here());
      ok('the hostage beat follows and all three board the Blue Rose' + tag, cine('cine_fp_hostage') && S.flags.fp_boarded, here());
      ok('control passes to Alex at the corridor' + tag, until(() => rk === 'fp_observation' && !S.run && !S.cine, 40) && S.flags.fp_xeras_dock && HERO === 'alex', here());
      keys = {right: true}; const seen = until(() => S.cine?.id === 'cine_fp_window'); keys = {}; ok('the window cinematic starts where he reaches it' + tag, seen && cine('cine_fp_window'), here());
      ok('strike, gunship, drives, fall and sea follow and close the level' + tag, until(() => S.cine?.id === 'cine_fp_airship', 90) && S.flags.fp_alex_restrained && cine('cine_fp_airship') && until(() => !running || S.done, 60) && S.flags.fp_fallen, here());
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
      const propVisible = q => !q.cond || cond(q.cond); S.flags.fp_plank_withdrawn = 1; ok('withdrawing the plank (flag fp_plank_withdrawn) hides all three layers and nothing else', G.every(q => !propVisible(q)) && B.every(q => propVisible(q))); delete S.flags.fp_plank_withdrawn;
      // play the beat: wrench (skipped) -> hostage; sample every frame
      fresh(); use(); run(.3); S.cine.skipReq = 1; until(() => S.cine?.id === 'cine_fp_hostage', 4);
      const st = {foot: 0, footAt: null, grip: 0, gripAt: null, order: 0, onPlank: {emera: 0, sophetia: 0, evan: 0}, rail: 0, ends: null};
      const A = k => { const o = cineObj(cineActor(k)); return {x: o.x / K, d: o.z / K + 190, h: (o.y || 0) / K, key: o.z / K + 190 + (o.sortOff || 0) / K}; };
      let n = 0; while (S.cine?.id === 'cine_fp_hostage' && n++ < 60 * 20) { tick(); if (S.cine?.id !== 'cine_fp_hostage') break;
        const a = {emera: A('emera'), sophetia: A('sophetia'), evan: A('evan')};
        for (const k in a) { const q = a[k]; if (q.x > XP + .5 && q.x < XT - .5 && q.d > 183) { st.onPlank[k]++; const e = Math.abs(q.h - surf(q.x)); if (e > st.foot) { st.foot = e; st.footAt = [k, q]; } } }
        const e = a.emera, so = a.sophetia;
        if (so.x > XP - 11 && e.d > 183 && cineActor('emera').pose?.startsWith('emera_escort')) { const g = Math.max(Math.abs(e.x - so.x - 11), Math.abs((so.d - so.h) - (e.d - e.h) - .5)); if (g > st.grip) { st.grip = g; st.gripAt = [e, so]; } if (so.key <= e.d) st.order++; }
        if (e.d < 183 && e.h > 30 && key(G[2]) < e.d) st.rail++; }
      ok('everyone climbs on the plank (feet on its surface within 0.6 px, never sliding at the wrong height)', st.foot < .6 && Object.values(st.onPlank).every(v => v > 10), st);
      ok('the hostage grip holds on the slope: Emera 11 px ahead, the flat-dock screen offset, within 1 px', st.grip < 1, st);
      ok('Sophetia stays in front of Emera all the way up (her hands over the wrist and ear)', !st.order, st.order);
      ok('lineup on deck inside the gate: Emera 11 px ahead of Sophetia, everyone at deck height behind the ship\'s near rail', S.flags.fp_boarded && npcsHere().some(q => q.id === 'fp_emera_aboard') && !CDIAG.length, {flags: Object.keys(S.flags), diag: CDIAG.slice(0, 3)});
      const g0 = G.map(q => [q.cx, q.zf, q.elev]), b0 = room.props.filter(q => /^br_/.test(q.id)).map(q => [q.id, q.cx, q.zf, q.elev, q.animName || null]);
      for (const at of [1, 4.2, 5.6, 6.4, 7.0, 7.6]) { fresh(); use(); run(.3); S.cine.skipReq = 1; until(() => S.cine?.id === 'cine_fp_hostage', 4); { let c = 0; while (S.cine.clock < at && c++ < 60 * 20) tick(); } const was = S.cine?.id; if (S.cine) S.cine.skipReq = 1; let took = 0; while (S.cine?.id === 'cine_fp_hostage' && took < 5) { step(dt); took += dt; }
        const aboard = ['fp_sophetia_aboard', 'fp_emera_aboard', 'fp_evan_aboard'].every(i => npcsHere().some(q => q.id === i) || rk !== 'fp_lower_dock');
        ok('hostage beat: skip at ' + at + ' s ends boarded at once, gangplank and ship untouched', was === 'cine_fp_hostage' && took < .3 && S.flags.fp_boarded && aboard && G.every((q, i) => q.cx === g0[i][0] && q.zf === g0[i][1] && q.elev === g0[i][2]) && !CDIAG.length, {at, was, took, aboard, diag: CDIAG.slice(0, 2)}); }
      fresh(); use(); run(.3); S.cine.skipReq = 1; until(() => S.cine?.id === 'cine_fp_hostage', 4); until(() => S.cine.clock >= 7.2, 20); endCine('abort');
      ok('hostage beat: abort mid-crossing applies no outcome and puts actors, gangplank and ship back', !S.flags.fp_boarded && vis() === 'fp_evan_after,fp_sophetia_after' && G.every((q, i) => q.cx === g0[i][0] && q.zf === g0[i][1]) && room.props.filter(q => /^br_/.test(q.id)).every((q, i) => q.cx === b0[i][1] && q.zf === b0[i][2] && (q.animName || null) === b0[i][4]), {vis: vis(), gate: prop('br_gate').animName});}
    // ----- the approved continuation (2026-12-24): Xeras, the shove and collapse, the retreat, the floor cut, the descent
    {const IDS = ['cine_fp_split', 'cine_fp_floor_cut', 'cine_fp_fall'], sheet = ['fp_split_cast', 'fp_split_pairs'];
      const split = () => { beginFP('guardian'); keys = {}; pressed = {}; run(.3); if (S.enc) S.enc.mobs.length = 0; S.enc = null; S.flags.fp_guardian_down = 1; at(300, 215); CDIAG.length = 0; said.length = 0; startCine(IDS[0]); };
      split(); for (let i = 0; i < 200 && !(NSH.xeras_fps && NSH.fp_shove_pair && NSH.fp_descent_pair); i++) await new Promise(q => setTimeout(q, 25));
      const miss = IDS.concat('cine_fp_doorknob').flatMap(id => Object.entries(CINE[id].poses || {}).flatMap(([k, P]) => P.frames.filter(f => !(SPR[P.atlas] || NSH[P.atlas] || {})[f]).map(f => id + '/' + k + ':' + f)));
      ok('continuation: every pose frame resolves', !miss.length, miss);
      ok('no stand-in poses in the continuation, the doorknob plays the approved poses', IDS.concat('cine_fp_doorknob').every(id => !Object.values(CINE[id].poses || {}).some(P => P.art_needed)));
      const seq = [], twin = {evan: 0, alex: 0}, beams = []; let mir = 0, n = 0, fall = null, up = null;
      split(); const vNow = id => { const a = cineActor(id); return a && !cineObj(a)?.cineHid && !cineObj(a)?.hidden ? a.pose || 'default' : null; };
      while ((S.cine || S.run) && n++ < 60 * 90) { const id = S.cine?.id; if (id && seq[seq.length - 1] !== id) seq.push(id);
        if (id === IDS[0]) { const e = vNow('evan'), a = vNow('alex'); if (/^e_(reach|contact)/.test(e || '') && a) twin.alex++; if (cineObj(cineActor('xeras'))?.face < 0) mir++; if (S.cine.beams?.length) beams.push(S.cine.clock); }
        tick(); }
      ok('split, floor cut and descent chain on their own and hand control to Sophetia', seq.join() === IDS.join() && !S.cine && rk === 'fp_service_corridor' && HERO === 'sophetia' && S.flags.fp_split && S.flags.fp_landed, [seq, rk, HERO]);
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
        if (!done || HERO !== 'sophetia' || !S.flags.fp_split || dlg.length || camShot || CDIAG.length || free() < 5) bad.push([T, rk, HERO, S.cine?.id, dlg.length, CDIAG.slice(0, 2)]); }
      ok('skip at six points of the split always lands on Sophetia below, in control', !bad.length, bad);
      for (const id of IDS.slice(1)) { split(); until(() => S.cine?.id === id, 60); run(.3); if (S.cine) S.cine.skipReq = 1; const done = until(() => !S.cine && !S.run && rk === 'fp_service_corridor', 6);
        ok('skip during ' + id + ' ends in the same place', done && HERO === 'sophetia' && S.flags.fp_split && !dlg.length && free() > 5, here()); }
      split(); run(1.2); endCine('abort'); ok('abort applies no outcome and leaves Evan in the checkpoint', !S.flags.fp_split && rk === 'fp_checkpoint' && HERO === 'evan' && !camShot && free() > 5, here());
      ok('Xeras\'s overhead sweep is registered for later: nothing in the level refers to it', !/xeras_sweep/.test(JSON.stringify(CINE) + JSON.stringify(LFPT)));}
    // ----- the finale (2026-12-24): window, strike, gunship, fall, sea
    {const FIN = ['cine_fp_xeras_dock', 'cine_fp_window', 'cine_fp_below', 'cine_fp_strike', 'cine_fp_airship', 'cine_fp_plummet', 'cine_fp_falling', 'cine_fp_splashdown'];
      const start = (u, id) => { beginFP(u); keys = {}; pressed = {}; run(.2); if (id) { if (S.cine) endCine('abort'); if (u === 'window') S.flags.fp_at_window = 1; startCine(id); } CDIAG.length = 0; said.length = 0; };
      start('window'); for (let i = 0; i < 400 && !(NSH.rose_fpw && NSH.fp_shoulder_pair && NSH.emera_fpr && NSH.haven_mech_soldier && Object.keys(NSH.sadem || {}).length > 20); i++) await new Promise(q => setTimeout(q, 25));
      const miss = FIN.flatMap(id => Object.entries(CINE[id].poses || {}).flatMap(([k, P]) => P.frames.filter(f => !(SPR[P.atlas] || NSH[P.atlas] || {})[f]).map(f => id + '/' + k + ':' + f)));
      ok('finale: every pose frame resolves, none is a stand-in', !miss.length && !FIN.some(id => Object.values(CINE[id].poses || {}).some(P => P.art_needed)), miss.slice(0, 6));
      // props shown by the cinematics exist with their animations and frames
      const bad = []; for (const id of FIN.concat('cine_fp_split', 'cine_fp_doorknob')) { const R = LFPT.rooms.find(q => q.id === CINE[id].room); const walk = o => { if (Array.isArray(o)) return o.forEach(walk); if (!o || typeof o !== 'object') return; if (o.prop && typeof o.prop === 'object') { const P = R.props.find(q => q.id === o.prop.id); if (!P) bad.push(id + ':' + o.prop.id); else if (o.prop.anim && !(P.anims || {})[o.prop.anim]) bad.push(id + ':' + P.id + '.' + o.prop.anim); } Object.values(o).forEach(walk); }; walk([CINE[id].intro, CINE[id].cues, CINE[id].outro]); }
      ok('every prop and prop animation the cinematics ask for exists', !bad.length, bad.slice(0, 8));
      const W = LFPT.rooms, dock = W.find(q => q.id === 'fp_lower_dock'), gun = dock.props.find(q => q.id === 'gunship'), rv = W.find(q => q.id === 'fp_exterior').props.find(q => q.id === 'reveal'), hull = HF('br_hull').w;
      ok('the gunship is 100 ft against the Blue Rose\'s 36 (2.78 to 1), beside the dock and from outside', Math.abs(HF('hgs_side').w * gun.scale / hull - 2.78) < .02 && Math.abs(HF('hgs_reveal_3q').w * (rv.scale || 1) / hull - 2.78) < .02, [HF('hgs_side').w * gun.scale / hull, HF('hgs_reveal_3q').w / hull]);
      const fr = dock.props.find(q => q.id === 'hangar_front'), s = 643.87 / 2172; ok('the crane layer registers on the plate and is painted over the gunship, under the Blue Rose', Math.abs(fr.pos.x - fr.composite.width / 2 - 820 * s) < .01 && Math.abs(fr.pos.y - fr.elev - (42.37 + 214.62)) < .01 && fr.layer === 'wall' && gun.layer === 'wall' && dock.props.indexOf(fr) > dock.props.indexOf(gun) && !dock.props.find(q => q.id === 'br_hull').layer);
      // the strike: order, one drawing per person, weapons
      start('window', 'cine_fp_window'); const seq = []; let alexTwice = 0, sademTwice = 0, knife = 0, n = 0, hitAt = null, rosePoses = [];
      while (n++ < 60 * 120 && !(S.cine?.id === 'cine_fp_airship')) { const id = S.cine?.id; if (id && seq[seq.length - 1] !== id) seq.push(id);
        if (id === 'cine_fp_strike') { const a = cineActor('alex').pose || '', d = cineActor('sadem'), r = cineActor('rose').pose, dn = cineObj(d); if (a.startsWith('p_') && !dn.cineHid && S.cine.clock) sademTwice++; if (rosePoses[rosePoses.length - 1] !== r) rosePoses.push(r); const K1 = prop('rose_knife'); if (!K1.hid && /knife|guard|last|r_hit$/.test(r)) knife++; const G1 = prop('rose_pistol'); if (!G1.hid && /aim|fire|ready|empty|lower|volley/.test(r)) knife++; }
        tick(); }
      ok('window, the glance below and the strike chain, then the dock', seq.join() === 'cine_fp_window,cine_fp_below,cine_fp_strike' && S.cine?.id === 'cine_fp_airship' && HERO === 'emera' && S.flags.fp_alex_restrained, [seq, S.cine?.id]);
      ok('one Sadem while the shoulder drawing plays; no weapon is drawn twice', sademTwice <= 1 && !knife, [sademTwice, knife]);
      ok('Rose falls once, in order, and stays down', rosePoses.slice(-5).join() === 'r_hit,r_lift,r_fall,r_slump,r_down', rosePoses);
      const L1 = ['Alex: How much further?', 'Man in a lab coat: I do hope so. The general has many questions for her.', 'Alex: No.', 'Evan: Alex!', 'Alex: You said you’d save us.', '…: Maim. Consume. Devour—', 'Alex: No!', 'The doctor: Excellent work, C-49.', 'Alex: Evan!'].map(q => said.indexOf(q));
      ok('the lines play once, in the manuscript\'s order', L1.every((v, i) => v >= 0 && (!i || v > L1[i - 1])) && new Set(said).size === said.length, [L1, said.slice(0, 60)]);
      ok('no diagnostics at the window', !CDIAG.length, CDIAG.slice(0, 4));
      // the fall: the ship is one body, four of six drives die, one is brought back
      start('finale'); const drv = p0 => ['p1', 'p2', 'p3', 's1', 's2', 's3'].map(q => prop(p0 + 'drive_' + q)?.animName || 'on'); const order = []; let after = null, repaired = null, bodies = 0, rigged = 0, apart = 0; n = 0;
      while ((S.cine || S.run || CX) && running && n++ < 60 * 90) { const id = S.cine?.id; if (id && order[order.length - 1] !== id) order.push(id);
        const q = S.cine?.rigs?.ship; if (q) { rigged++; const pre = {cine_fp_airship: 'br_', cine_fp_plummet: 'brx_', cine_fp_falling: 'brs_', cine_fp_splashdown: 'brw_'}[id]; const need = room.props.filter(x => x.id.startsWith(pre) && x.id !== 'br_crate_a'); if (!need.every(x => q.props.has(x.id)) || !['sophetia', 'emera', 'evan'].every(k => q.actors.has(cineActor(k).ref))) apart++; if (Math.abs(q.cur.rot) > 5) bodies++;
          if (id === 'cine_fp_airship' && q.cur.rot < -4) after = drv('br_'); if (id === 'cine_fp_falling' && S.cine.clock > 10.5) repaired = drv('brs_'); }
        tick(); }
      ok('gunship, plummet, fall and sea chain and end the level', order.join() === FIN.slice(4).join() && !running && S.flags.fp_fallen, [order, running]);
      ok('ship, drives, rails and all three aboard share one transform, tilted for most of the fall', rigged > 600 && bodies > 200 && !apart, {rigged, bodies, apart});
      ok('four of six drives die (both forward pairs), then one is brought back: three run', after?.filter(q => q === 'on').length === 2 && after[2] === 'on' && after[5] === 'on' && repaired?.filter(q => /^(on|rep_open)$/.test(q)).length === 3 && repaired[1] === 'rep_open', [after, repaired]);
      ok('no diagnostics in the fall', !CDIAG.length, CDIAG.slice(0, 4));
      {start('finale'); until(() => S.cine?.rigs?.ship?.cur.rot < -2, 60); const q = S.cine.rigs.ship, H1 = prop('br_hull'), x0 = H1.cx, pt = [q.pv[0] + 100, q.pv[1]], m = cineRigPt(q, pt), d = Math.hypot(m[0] - cineRigPt(q, q.pv)[0], m[1] - cineRigPt(q, q.pv)[1]); endCine('abort');
        ok('a rig is rigid and only a drawing: distances hold, and abort leaves every prop where it was', Math.abs(d - 100 * q.cur.scale) < 1e-6 && prop('br_hull').cx === x0 && !S.cine && !S.flags.fp_fallen); }
      const stuck = []; for (const [u, id, Ts] of [['window', 'cine_fp_window', [.3, 2.4, 6]], ['window', 'cine_fp_strike', [.4, 6.2, 9]], ['wrench', 'cine_fp_xeras_dock', [.4, 1.6]], ['finale', null, [.5, 6, 9.8, 12, 15, 20, 24]]]) for (const T of Ts) { start(u, id); if (u === 'wrench') S.flags.fp_boarded = 1; let c = 0; while (S.cine && c++ < T / dt) tick(); const at = S.cine?.id; if (S.cine) S.cine.skipReq = 1;
        const good = u === 'finale' ? until(() => !running, 8) : u === 'wrench' ? until(() => rk === 'fp_observation' && HERO === 'alex' && !S.run && !S.cine, 8) : until(() => S.cine?.id === 'cine_fp_airship', 8) && S.flags.fp_alex_restrained; if (!good || dlg.length > 8 || CDIAG.length) stuck.push([u, at, T, rk, HERO, S.cine?.id, CDIAG.slice(0, 1)]); }
      ok('skip at fifteen points of the finale always lands in the right place', !stuck.length, stuck);}
    {const tele = h => { const c = CHARS[h], need = c.utility_requires?.telepathy; const f0 = S.flags[need]; delete S.flags[need]; S.dis = new Set(); S.flags['awakening_' + h] = 1; if (HERO !== h) setLead(h); const shut = useUtility('telepathy', null).reason; S.flags[need] = 1; const open = useUtility('telepathy', null).reason; if (!f0) delete S.flags[need]; return [need, shut, open]; };
      beginFP('guardian'); run(.2); const a = tele('alex'), e = tele('evan'); ok('Telepathy opens with its own story flag, not with the Awakening (GDD 6, G1): Alex at the split, Evan in Act II', a.join() === 'power_telepathy_send_alex,not_learned,' && e.join() === 'power_telepathy_evan,not_learned,' && ['end', 'skip_end'].every(k => CINE.cine_fp_split[k].some(q => q.set_flag === 'power_telepathy_send_alex')) && Object.keys(CINE).filter(k => JSON.stringify(CINE[k]).includes('"set_flag":"power_telepathy_evan"')).every(k => /^cine_a2_br_/.test(k)), [a, e]); }
    {beginFP('descent'); run(.3); S.marks = 7; S.inv = [{id: 'x', name: 'x'}]; setLead('emera'); const e = [S.roster, S.marks, S.inv.length]; setLead('evan'); ok('each lead keeps their own group\'s pockets inside the level', e.join() === 'emera,0,0' && S.roster === 'main' && S.rosters.sophetia.marks === 7 && S.rosters.sophetia.inv.length === 1, [e, S.roster, S.rosters]); }
    beginFP('guardian'); run(.4); keys = {tab: true}; switchChar(); keys = {}; ok('a story lead cannot be switched away', HERO === 'evan' && S.party.length === 1);
    {const W = FP_WORLD, near = (a, b, d) => Math.abs(a - b) <= d;
      ok('spatial frame: window over window, door behind door, landing under the floor cut', near(W.fp_observation + 261, W.fp_lower_dock + 243, 6) && near(W.fp_service_corridor + 385, W.fp_lower_dock + 58, 6)
        && near(W.fp_checkpoint + 353, W.fp_service_corridor + ROOMS.fp_service_corridor.spawns.landing.x / K, 12) && near(W.fp_checkpoint + ROOMS.fp_checkpoint.jw, W.fp_observation, 2), W);}
    {const bad = []; for (const l in LEVELS) if (l !== 'fangs') for (const r of Object.values(LEVELS[l].rooms || {})) for (const q of r.props || []) if (KITS.fangs_point_blocking.frames[q.env]) bad.push(l + '/' + r.id + '/' + q.id);
      ok('the blocking kit (with its placeholder ship) is used by the test level only', !bad.length, bad);}
  } catch (e) { ok('probe ran', false, String(e && e.stack || e)); }
  J.end = chain;
  HERO = 'evan'; begin('littest'); keys = {}; pressed = {}; CDIAG.length = 0;   // leave a hero that exists in the running level
  return {checks};
})()
