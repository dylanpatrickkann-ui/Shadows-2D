// A plain bot fights every regional boss of Act II, Tulio, and the campaign's special objectives through the game's own inputs (keys /
// pressed, no state edits, no invulnerability), at the approved level floor for the hubs. It proves that each can be won, that losing
// leaves a way to try again, and that nothing locks up. It says nothing about balance: all numbers are placeholders.
(() => {
  const checks = [], times = {}, DT = 1 / 60, R0 = Math.random; let seed = 7; Math.random = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  const FIGHTS = [['act2_couronne_mist', 'cm_court', 'cm_mist_tulio'], ['act2_e1_first_camp', 'e1_ground', 'e1_q1_duel'], ['act2_e2_ostet', 'e2_mast', 'e2_q1_mage'], ['act2_e3_hopes_crossing', 'e3_pass', 'e3_q1_goff'], ['act2_e4_fourth_camp', 'e4_den', 'e4_q2_stag'], ['act2_e5_veyrac', 'e5_road', 'e5_q2_knight'],
    ['act2_a1_alainne', 'a1_road', 'a1_q1_bandits'], ['act2_a2_calais', 'a2_cottage', 'a2_q1_hunter'], ['act2_a3_geralt_manor', 'a3_village', 'a3_q1_inquisitor'], ['act2_a4_bellereve', 'a4_hideout', 'a4_q1_captain'], ['act2_a5_mireval', 'a5_gate', 'a5_q2_warden'],
    ['act2_s1_refugee_camp', 's1_depot', 's1_q1_horror'], ['act2_s2_ardenne', 's2_site', 's2_q1_entity'], ['act2_s3_fort_grossir', 's3_arena', 's3_q1_warhawk'], ['act2_s4_valcroix', 's4_outpost', 's4_q2_fight'], ['act2_s5_monte', 's5_settlement', 's5_q4_choir'],
    ['act2_e1_first_camp', 'e1_temple', 'e1_q5_phantoms'], ['act2_e3_hopes_crossing', 'e3_shelter', 'e3_q3_phantoms'], ['act2_couronne_mist', 'cm_slums', 'cm_mist_run'], ['act2_a5_mireval', 'a5_race', 'a5_q4_run'], ['act2_e1_first_camp', 'e1_ground', 'e1_q1_pebbles'], ['act2_e1_first_camp', 'e1_ground', 'e1_q1_blindfold'], ['act2_e3_hopes_crossing', 'e3_valley', 'e3_q2_station_a'], ['act2_couronne_outskirts', 'co_gate', 'co_gate_hold']];
  const press = k => { pressed[k] = true; }; let t0 = 0;
  function bot() { keys = {}; if (dlg.length || S.utilityModal) { if (Math.floor(t0 * 3) % 2) { if (dlg[0] && dlg[0].ch) pressed.pick = 0; else press('use'); } return; }
    const R = (S.enc || {}).resolution || {}, foes = (room.enemies || []).filter(e => !e.dead && !e.yielded && !e.hidden && (e.disp || 'hostile') === 'hostile' && !e.illusion), near = foes.map(e => [Math.hypot(e.x - p.x, e.z - p.z), e]).sort((a, b) => a[0] - b[0])[0];
    if (R.type === 'escape') { keys.right = true; if (p.z < jz(286)) keys.down = true; if (Math.abs(p.vx) < 8 && Math.floor(t0 * 2) % 2) press('jump'); return; }
    if (HERO === 'evan' && CH().toggles && !precogToggle() && t0 < 3) press('toggle');
    if (S.drill) { const T = foes[0], s = (room.aiShots || [])[0]; if (T && Math.sign(T.x - p.x) !== p.face) { keys[T.x > p.x ? 'right' : 'left'] = true; return; } if (!s && T && Math.abs(T.x - p.x) > jx(230)) keys[T.x > p.x ? 'right' : 'left'] = true; if (s) { const d = (s.x - p.x) * p.face; if (d < 90 && d > 0) { keys[p.z > jz(290) ? 'up' : 'down'] = true; press('dash'); } } return; }
    const zone = (room.aiZones || []).find(z => z.t < z.delay + z.dur && Math.hypot(z.x - p.x, (z.z - p.z) / .6) < z.r + 14); if (zone) { keys[p.x < zone.x ? 'left' : 'right'] = true; press('dash'); return; }
    if (near && near[1].ph === 'tell' && near[1].t < .16 && near[0] < 150) { keys[near[1].z > p.z ? 'up' : 'down'] = true; press('dash'); return; }
    const spells = HERO === 'sophetia', want = spells ? 190 : 40; if (!near) return; const e = near[1], dx = e.x - p.x;
    if (Math.abs(e.z - p.z) > 8) keys[e.z > p.z ? 'down' : 'up'] = true; if (Math.abs(dx) > want) keys[dx > 0 ? 'right' : 'left'] = true; else if (spells && Math.abs(dx) < 90) keys[dx > 0 ? 'left' : 'right'] = true;
    if ((Math.abs(dx) <= want + 10 || spells) && Math.abs(e.z - p.z) < 16) { if (Math.sign(dx) !== p.face && !p.atk) keys = { [dx > 0 ? 'right' : 'left']: true }; else { press('attack'); press('art1'); } } if (spells && room.npcs.length) press('art2'); }
  try { for (const [lv, rm, id] of FIGHTS) { let ko = 0, err = null, over = false; t0 = 0; keys = {}; pressed = {}; seed = 7; beginA2L(lv); const ch = CH(); ch.level = HERO === 'sophetia' ? 5 : 6; ch.pending = 0; refreshStat(); p.hp = STAT.maxHp;
      const s = ROOMS[rm].spawns, st = Object.values(s)[0]; for (const t_ of ROOMS[rm].triggers) t_.once = true, t_.fired = true;   // only this fight: the story around it is act2_campaign.js's business
      Object.assign(p, { x: st.x, z: st.z, y: 0, vx: 0, vz: 0 }); S.cp = { room: rm, x: st.x, z: st.z }; S.flags['act2_' + lv.split('_')[1] + '_arrived'] = 1; enter(rm); snapCam(); if (id === 'cm_mist_run') S.flags['quest:act2_cm_mist:obj:call'] = 1;
      if (A2LV[lv].rooms.find(r => r.id === rm).skate) { S.dis.delete('board'); p.board = true; }
      const go = () => startEncounter(id, null), h0 = evHook; let won = false; go(); const en = S.enc;
      try { while (t0 < 420) { bot(); const hp = p.hp; step(DT); hitstop = 0; t0 += DT; if (S.flags['enc:' + lv + ':' + rm + ':' + id + ':cleared'] || (/pebbles|blindfold/.test(id) && !S.enc && Object.keys(S.flags).some(f => f.endsWith(id + ':solved')))) { won = true; break; } if (!S.enc && !won) { ko++; if (ko > 6) break; if (rk !== rm) enter(rm); go(); if (!S.enc) { over = true; break; } } } } catch (e) { err = String(e.stack).split('\n').slice(0, 3); }
      times[id] = Math.round(t0) + ' s, ' + ko + ' retries'; checks.push({ name: id + ': can be won through ordinary inputs', ok: !err && won && !!en, got: err || { t: Math.round(t0), ko, over, rk, foes: (room.enemies || []).filter(e => !e.dead).map(e => e.k + ':' + Math.round(e.hp / e.max * 100) + '%:' + e.state + '@' + Math.round(e.x / K)) } }); } }
  finally { Math.random = R0; keys = {}; pressed = {}; S.utilityModal = null; try { localStorage.removeItem(SAVE_KEY); } catch (e) { } HERO = 'evan'; begin('errand'); }
  return { checks, out: times };
})()
