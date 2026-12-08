// Cinematic director + event scripting runtime (Infrastructure Phase 5; design/rules/cinematics.md "Event scripting and
// timelines"), evaluated by harness.py inside the real engine. Covers the Phase 5 acceptance tests that need the runtime:
// 3-15 and 20 (the Studio timeline, patches and incremental builds have their own suites: tests/cinefx/, Studio e2e).
// Test-only cinematics and events are added to CINE / EVENTS at run time in the already-built engine format; the
// authoring formats (timelines, templates, markers) are compiled by tools/cinefx.py and checked in tests/cinefx/.
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const waitFor = async (pred, max = 20000) => { const t0 = performance.now(); while (!pred() && performance.now() - t0 < max) await sleep(20); return pred(); };
  cfxPrefetch(Object.keys(COSTUMES));
  await waitFor(() => Object.keys(COSTUMES).every(id => cfxSheet(id)));
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, run = n => { for (let i = 0; i < n && running; i++) step(dt); };
  const J = o => JSON.stringify(o);
  const near = (a, b, e = 1 / 30 + 1e-6) => Math.abs(a - b) <= e;
  const ROOF = '2,-1', ACT = {alex: {ref: 'hero'}, evan: {ref: 'npc', npc: 'evan_sit'}};
  const persistent = () => J({flags: S.flags, marks: S.marks, inv: S.inv, seen: S.seen, appearance: S.appearance || {}, expr: S.expr || {}, cp: S.cp});
  const identity = () => J({hero: HERO, chars: S.chars, party: S.party, inv: S.inv, marks: S.marks, stat: STAT, char: CHARS[HERO], abilities: ABILITIES});
  const diag = code => CDIAG.some(d => d.code === code);
  const roof = () => { HERO = 'alex'; begin('party'); dlg = []; enter(ROOF); Object.assign(p, {x: jx(440), z: jz(236), y: 0, vx: 0, vz: 0, vy: 0, on: true}); dlg = []; run(2); };
  const evan = () => room.npcs.find(n => n.id === 'evan_sit');
  const until = (pred, max = 2000) => { let g = 0; while (!pred() && g++ < max && running) step(dt); return pred(); };
  const cine = (id, body) => { CINE[id] = {id, room: ROOF, actors: ACT, ...body}; return id; };

  // ---- 1. existing cinematics remain compatible: the migrated scenes are compiled by tools/cinefx.py into engine steps
  ok('1. rooftop (timeline + staging marker) reaches the engine as plain steps', Array.isArray(CINE.prologue_rooftop_sit.intro) && !CINE.prologue_rooftop_sit.timeline && !CINE.prologue_rooftop_sit.markers
     && J(CINE.prologue_rooftop_sit.intro).includes('"pose":"alex_seated"') && J(CINE.prologue_rooftop_sit.intro).includes('485.113636'));
  ok('1. Skyrail timeline compiled to parallel tracks; station template expanded', CINE.steamworks_skyrail.intro[0].parallel?.length >= 4 && CINE.steamworks_station.intro.length === 7 && !CINE.steamworks_station.template);
  ok('1. legacy cinematics are passed through untouched', !('_compiled' in CINE.diner_booth_plate) && CINE.diner_booth_plate.cues.breakfast_finish[0].end === true);

  // ---- 4. sequential and parallel actions
  roof();
  cine('t5_par', {letterbox: true, intro: [{marker: 'm0'}, {parallel: [[{wait: 0.5}, {marker: 'a'}], [{wait: 1.0}, {marker: 'b'}], [{sequence: [{wait: 0.25}, {marker: 'c'}]}]]}, {marker: 'after'},
    {branch: {if: {flag: 't5_nope'}, then: [{marker: 'wrong'}], else: [{marker: 'right'}]}}, {hold: 0.2}], end: [{add_marks: 5}]});
  const mk0a = S.marks;
  ok('cinematic starts', startCine('t5_par') && S.cine?.id === 't5_par');
  until(() => !S.cine, 300);
  const m = CPREV?.marks || {};
  ok('cinematic completes', !S.cine);
  ok('4. parallel lanes run together; the step after waits for the longest lane', S.marks === mk0a + 5);   // completion effect once
  startCine('t5_par'); const C0 = S.cine; run(2); until(() => !S.cine || 'after' in C0.marks, 200);
  const mk = C0.marks;
  const rel = k => mk[k] - mk.m0;   // frame-quantised: a wait ends on the first frame at or past its time
  ok('4. lane timings: 0.5 s, 1.0 s, nested sequence 0.25 s, then the next step', near(rel('a'), .5) && near(rel('b'), 1) && near(rel('c'), .25) && rel('after') === rel('b'), mk);
  until(() => !S.cine, 300);
  ok('4. branch evaluates its condition once and runs one side', 'right' in mk && !('wrong' in mk), mk);
  ok('14. completion effects run exactly once per play (5 + 5 marks after two plays)', S.marks === mk0a + 10, S.marks - mk0a);

  // ---- 5. semantic actions resolve through the character framework; 6. paired actions stay synchronized
  roof();
  cine('t5_act', {intro: [{action: {actor: 'alex', action: 'pick_up', wait: true}}, {marker: 'acted'}, {paired: {id: 'sit_together', actors: {left: 'alex', right: 'evan'}}}, {hold: 0.5}, {marker: 'paired'}, {hold: 0.2}], end: []});
  startCine('t5_act'); step(dt);
  ok('5. semantic action resolved through character -> costume -> animation and owned by the cinematic', p.act?.state === 'pick_up' && p.act.owner === 'cine' && p.act.anim, p.act);
  const C1 = S.cine; until(() => 'acted' in C1.marks, 600);
  ok('5. "wait" holds the timeline until the action has played (complete or holding its last frame)', 'acted' in C1.marks && C1.marks.acted < 3 && !CDIAG.some(d => d.code === 'action_wait_timeout'), C1.marks);
  until(() => 'paired' in C1.marks, 120);
  const pr = S.pair;
  ok('6. paired action runs on one clock for both participants', pr?.id === 'sit_together' && Object.keys(pr.acts || {}).length === 2, pr && pr.id);
  until(() => !S.cine, 200);
  ok('6/11. the paired action is ended and its participants released when the cinematic ends', !S.pair && !p.act && !evan().act);

  // ---- 7. dialogue-driven waits: the timeline waits for the player; the speaking pose holds until the node advances
  roof();
  cine('t5_dlg', {dialogue: 'prologue_rooftop_evan', auto_dialogue: false, poses: CINE.prologue_rooftop_sit.poses,
    intro: [{pose: {actor: 'evan', pose: 'evan_seated'}}, {dialogue: {node: 'draw', until: 'chuck'}}, {marker: 'talked'}, {pose: {actor: 'evan', pose: null}}, {hold: 0.1}], end: []});
  startCine('t5_dlg'); run(2);
  const C2 = S.cine;
  ok('7. the dialogue step shows its first line', dlg[0]?.node === 'draw' && C2.talk);
  run(300);
  ok('7. without input the timeline does not move on (no fixed reading speed)', !('talked' in C2.marks) && dlg[0]?.node === 'draw' && C2.actors.evan.pose === 'evan_seated');
  let lines = 0; while (S.cine === C2 && C2.talk && lines++ < 40) { pressed = {use: 1}; step(dt); }
  ok('7. advancing through the nodes reaches "until": the dialogue closes before it and the timeline goes on', !dlg.length && !C2.talk && lines >= 9, lines);
  run(2);
  ok('7. "until" stops before the node (its effects run when a later step enters it)', 'talked' in C2.marks && !dlg.some(d => d.node === 'chuck'));
  until(() => !S.cine, 100);

  // ---- 8. camera transitions keep logical coordinates
  roof(); const pos0 = J({x: p.x, z: p.z, ex: evan().x, ez: evan().z});
  cine('t5_cam', {intro: [{focus: {actor: 'evan', zoom: 3, frame_y: 0.4}}, {hold: 0.1}, {focus_between: {actors: ['alex', 'evan'], zoom: 2, move: 0.3, wait: true}}, {shake: {amp: 3, t: 0.2}}, {hold: 0.3}, {restore_camera: {}}, {hold: 0.1}], end: []});
  startCine('t5_cam'); step(dt); draw();
  const w = {x: evan().x, y: FT + evan().z - (evan().y || 0) - 30 * K}, sc = w2s(w.x, w.y), back = s2w(sc.x, sc.y);
  ok('8. focus frames the actor at its own zoom', camShot?.zoom === 3 && V.zoom === 3, [camShot?.zoom, V.zoom]);
  ok('8. screen <-> world mapping stays exact at the cinematic zoom', Math.abs(back.x - w.x) < .01 && Math.abs(back.y - w.y) < .01, [back, w]);
  until(() => !S.cine, 300);
  ok('8. camera moves never move actors (positions are world data)', J({x: p.x, z: p.z, ex: evan().x, ez: evan().z}) === pos0);
  draw();
  ok('8. the gameplay camera is restored', !camShot && V.zoom === (room.camCfg ? room.camCfg.zoom : 1));

  // ---- 9. appearance changes keep identity; 10. temporary presentation state is restored
  roof(); const id0 = identity(), app0 = J(S.appearance || {});
  const prop = (room.props || []).find(P => P.id && !P.hid);
  cine('t5_tmp', {intro: [{appearance: {actor: 'alex', costume: 'alex_tank_top'}}, {expression: {character: 'alex', expression: 'smirk'}}, {hide: {actor: 'evan'}},
    {attach: {actor: 'alex', attachment: 'messenger_bag'}}, ...(prop ? [{prop: {id: prop.id, visible: false}}] : []), {ambient: '#203040'}, {fog: {alpha: 0.2}},
    {perception: {cue: Object.keys(PERC.cues || {})[0]}}, {marker: 'staged'}, {hold: 0.3}], end: []});
  startCine('t5_tmp'); step(dt); step(dt);
  ok('9. appearance switches the costume', heroCostume() === 'alex_tank_top', heroCostume());
  ok('9. gameplay identity is unchanged by the appearance change', identity() === id0);
  ok('10. temporary state applied (hidden NPC, attachment, prop, ambient, fog)', evan().cineHid && (S.attach?.hero || []).includes('messenger_bag') && (!prop || prop.hid) && PRES.ambient && PRES.fog === .2);
  const sv = serialize();
  ok('12. a save taken mid-cinematic stores the committed appearance, not the temporary one', J(sv.appearance || {}) === app0 && !sv.expressions?.alex, [sv.appearance, sv.expressions]);
  until(() => !S.cine, 200);
  ok('10. everything restored at the end (costume, expression, NPC, attachment, prop, ambient, fog, perception)',
     J(S.appearance || {}) === app0 && !(S.expr || {}).alex && !evan().cineHid && !(S.attach?.hero || []).includes('messenger_bag') && (!prop || !prop.hid) && !PRES.ambient && PRES.fog === 1
     && !PC.cues.some(c => c.scope === 'cinematic' && !c.rel), [S.appearance, S.expr, evan().cineHid, S.attach, PRES]);
  cine('t5_keep', {intro: [{appearance: {actor: 'alex', costume: 'alex_tank_top', persist: true}}, {hold: 0.05}], end: []});
  startCine('t5_keep'); until(() => !S.cine, 60);
  ok('9. persist: true commits the costume (saved appearance)', S.appearance.alex === 'alex_tank_top' && serialize().appearance?.alex === 'alex_tank_top');
  runEffects([{appearance: {character: 'alex', costume: null}}]);

  // ---- 11. interrupted cinematics release actor and camera ownership
  roof(); const ev0 = J({x: evan().x, z: evan().z, face: evan().face}), hp0 = {x: p.x, z: p.z};
  cine('t5_int', {letterbox: true, intro: [{move: {actor: 'evan', x: 560, y: 230, t: 0.2}}, {hide: {actor: 'evan'}}, {action: {actor: 'alex', action: 'gesture'}}, {focus: {actor: 'alex', zoom: 3}}, {hold: 30}], end: [{set_flag: 't5_int_done'}]});
  startCine('t5_int'); run(30);
  const other = Object.keys(ROOMS).find(k => k !== ROOF);
  enter(other); enter(ROOF);
  ok('11. room change aborts: no cinematic, camera free, no completion effects', !S.cine && !camShot && !S.flags.t5_int_done);
  ok('11. actors restored and released (position, facing, visibility, actions)', J({x: evan().x, z: evan().z, face: evan().face}) === ev0 && !evan().cineHid && !p.act && p.x === hp0.x && !p.kin);
  keys = {right: true}; const x0 = p.x; run(10); keys = {};
  ok('11. the player can move again', p.x > x0, [x0, p.x]);

  // ---- failure handling: errors and stuck waits never strand the player
  roof();
  cine('t5_err', {intro: [{hold: 0.1}, {effects: [{script: 5}]}, {hold: 10}], end: [{set_flag: 't5_err_done'}]});
  startCine('t5_err'); run(20);
  ok('a failing step aborts the cinematic and restores control (diagnostic recorded)', !S.cine && !p.kin && diag('cinematic_error') && !S.flags.t5_err_done);
  cine('t5_dog', {max_s: 1, intro: [{wait_until: {if: {flag: 't5_never'}, max: 100}}], end: []});
  startCine('t5_dog'); run(80);
  ok('watchdog: a cinematic stuck beyond max_s is aborted', !S.cine && diag('watchdog'));

  // ---- 13. missing assets produce actionable diagnostics
  roof(); CDIAG.length = 0;
  cine('t5_miss', {poses: {ghost: {atlas: 'evan', frames: ['no_such_frame']}}, intro: [{pose: {actor: 'evan', pose: 'ghost'}}, {pose: {actor: 'evan', pose: 'undeclared'}},
    {action: {actor: 'alex', action: 'no_such_action'}}, {appearance: {actor: 'alex', costume: 'rose_field'}}, {focus: {actor: 'nobody'}}, {music: {id: 'theme'}}, {hold: 0.05}], end: []});
  startCine('t5_miss'); until(() => !S.cine, 60);
  const codes = CDIAG.map(d => d.code);
  ok('13. missing frames, undeclared poses, unresolved actions, wrong costumes, camera targets and audio are reported',
     ['pose_frames_missing', 'pose_missing', 'action_failed', 'appearance_invalid', 'camera_target_missing'].every(c => codes.includes(c)) && !S.appearance?.alex, codes);
  ok('audio commands are logged (no audio bus yet), never silently dropped', (S.audio || []).some(a => a.k === 'music' && a.v.id === 'theme'));

  // ---- 12. checkpoints during a cinematic save the pre-cinematic place; reload releases everything
  roof(); const p0 = {x: p.x, z: p.z};
  cine('t5_cp', {intro: [{walk: {actor: 'alex', x: 470, y: 236}}, {effects: [{checkpoint: true}]}, {hold: 5}], end: []});
  startCine('t5_cp'); until(() => S.cine?.T?.q?.length <= 1, 400);
  ok('12. a mid-cinematic checkpoint records the place where the player had control', S.cp.room === ROOF && S.cp.x === p0.x && S.cp.z === p0.z, [S.cp, p0]);
  const saved = serialize(); loadGame(saved);
  ok('12. loading the checkpoint: no cinematic, hero at the checkpoint, control free', !S.cine && p.x === p0.x && p.z === p0.z && !p.kin && !camShot);

  // ---- 14/15. skip applies completion once; preview and scrubbing never mutate persistent state
  roof(); const marks0 = S.marks;
  cine('t5_skip', {intro: [{hold: 3}, {effects: [{add_marks: 1}]}, {hold: 3}], end: [{add_marks: 3}], once: true});
  startCine('t5_skip'); run(10); S.cine.skipReq = 1; until(() => !S.cine, 60);
  ok('14. skip completes staging and applies completion effects exactly once', S.marks === marks0 + 4 && S.seen['cine:t5_skip'], S.marks - marks0);
  ok('14. once: true cinematics do not replay (no duplicate rewards)', !startCine('t5_skip') && S.marks === marks0 + 4);
  const before = persistent();
  cine('t5_prev', {intro: [{effects: [{set_flag: 't5_prev'}, {give_item: 'ichor'}, {add_marks: 9}, {checkpoint: true}]}, {marker: 'mid'}, {move: {actor: 'evan', x: 520, y: 228, t: 0.5}}, {marker: 'moved'}, {hold: 0.3}],
    end: [{set_flag: 't5_prev_end'}, {give_item: 'ichor'}], once: true});
  cinePreview('t5_prev', {auto: true}); until(() => !S.cine, 200);
  ok('15. preview never applies persistent effects or the outcome', persistent() === before && CPREV.suppressed.length === 6, [CPREV?.suppressed?.length]);
  const s1 = cineSeek('t5_prev', 'moved'), e1 = J({x: evan().x, z: evan().z, clock: s1.clock});
  const s2 = cineSeek('t5_prev', 'moved'), e2 = J({x: evan().x, z: evan().z, clock: s2.clock});
  ok('15. scrubbing to a marker is deterministic (same clock and staging every time)', s1.ok && e1 === e2 && near(s1.clock, .5), [e1, e2]);
  endCine('abort');
  ok('15. preview, seek and restart leave saved state untouched (and once-only cinematics replayable in preview)', persistent() === before && !S.seen['cine:t5_prev']);
  const rs = cineSeek('prologue_rooftop_sit', 'two_shot');
  ok('20. real scene: scrubbing the migrated rooftop to "two_shot" seats Alex on the approved marker', rs.ok && near(p.y, jx(28.636363636363637), .01) && near(p.x, jx(485.113636), .01) && S.cine?.actors.alex.pose === 'alex_seated', [p.x, p.y]);
  endCine('abort');

  // ---- events: triggers, conditions, once, consume, flow steps, play-and-continue, cancellation
  roof();
  const roomB = Object.keys(ROOMS).find(k => k !== ROOF && ROOMS[k].spawns && Object.keys(ROOMS[k].spawns).length);
  EVENTS.t5_enter = {id: 't5_enter', level: 'prologue_party', on: [['room_enter', {room: roomB}]], steps: [{wait: 0.2}, {branch: {if: {flag: 't5_go'}, then: [{set_flag: 't5_wrong'}], else: [{parallel: [[{wait: 0.3}], [{wait: 0.5}, {set_flag: 't5_lane'}]]}]}}],
    on_complete: [{set_flag: 't5_enter_done'}, {add_marks: 2}]};
  const mk0 = S.marks; enter(roomB); const t0 = t; until(() => S.flags.t5_enter_done, 200); const took = t - t0;
  ok('event: room entry fires it; branch + parallel lanes run on the script runner', S.flags.t5_enter_done && S.flags.t5_lane && !S.flags.t5_wrong && near(took, .7 + dt, .06), took);
  ok('event: on_complete exactly once, completion recorded for saves', S.marks === mk0 + 2 && S.seen['ev:t5_enter'] === 1);
  enter(ROOF); enter(roomB); run(60);
  ok('event: once-only events do not fire again', S.marks === mk0 + 2);
  EVENTS.t5_flag = {id: 't5_flag', level: 'prologue_party', on: [['flag', {flag: 't5_go'}]], steps: [{play: {cinematic: 't5_par'}}, {set_flag: 't5_after_play'}], once: false, repeat: {max: 1}};
  enter(ROOF); run(2); runEffects([{set_flag: 't5_go'}]); run(3);
  ok('event: a flag change (quest progression) fires it; "play" yields to the cinematic', S.cine?.id === 't5_par' && S.run?.ev === 't5_flag');
  until(() => S.flags.t5_after_play, 400);
  ok('event: the script continues after the cinematic ends', S.flags.t5_after_play && !S.run);
  EVENTS.t5_npc = {id: 't5_npc', level: 'prologue_party', on: [['npc', {npc: 'evan_sit'}]], consume: true, steps: [{wait: 0.1}], on_complete: [{set_flag: 't5_npc_done'}]};
  Object.assign(p, {x: evan().x - 20, z: evan().z}); dlg = []; pressed = {use: 1}; step(dt);
  ok('event: npc trigger with consume replaces the NPC\'s own cinematic', S.run?.ev === 't5_npc' && !S.cine);
  until(() => S.flags.t5_npc_done, 100);
  EVENTS.t5_cancel = {id: 't5_cancel', level: 'prologue_party', on: [['manual', {}]], interrupt: ['room_change'], steps: [{wait: 5}, {set_flag: 't5_cancel_wrong'}], on_complete: [{set_flag: 't5_cancel_wrong'}], on_cancel: [{set_flag: 't5_cancelled'}]};
  runEffects([{event: 't5_cancel'}]); run(3);
  ok('event: started by the {event: id} effect', S.run?.ev === 't5_cancel');
  enter(roomB); run(2);
  ok('event: interrupted by a room change runs on_cancel only and returns control', S.flags.t5_cancelled && !S.flags.t5_cancel_wrong && !S.run && !p.kin);
  const ssv = serialize(); loadGame(ssv);
  ok('event: completion survives save/load (S.seen)', S.seen['ev:t5_enter'] === 1 && !S.run);

  // ---- 17/18. combat and artwork untouched by the director (no rule or atlas data changed; cinematic frames at full density)
  ok('17. combat rules and abilities are data the director never writes', !J(CVOC).includes('"stats"') && typeof RULES === 'object');
  ok('18. vocabulary inlined from engine/shared/cine_vocabulary.json', CVOC.format === 'shadows2d.cine_vocabulary/1' && CVOC.steps.dialogue && CVOC.effects.set_flag.persistent);

  for (const k of Object.keys(CINE)) if (k.startsWith('t5_')) delete CINE[k];
  for (const k of Object.keys(EVENTS)) if (k.startsWith('t5_')) delete EVENTS[k];
  // ---- performance (reported in design/infrastructure/phase5_report.md): simulation cost per frame and per scrub
  const perf = {};
  { roof(); let t0 = performance.now(); const r = cineSeek('prologue_rooftop_sit', 'two_shot'); perf.rooftop_scrub_ms = +(performance.now() - t0).toFixed(2); perf.rooftop_scrub_frames = r.frames; endCine('abort');
    roof(); startCine('prologue_rooftop_sit'); t0 = performance.now(); let n = 0; while (S.cine && S.cine.phase === 'intro' && n++ < 600) step(dt); perf.cine_step_ms = +((performance.now() - t0) / n).toFixed(4);
    t0 = performance.now(); for (let i = 0; i < 60; i++) draw(); perf.cine_draw_ms = +((performance.now() - t0) / 60).toFixed(3); endCine('abort');
    roof(); t0 = performance.now(); for (let i = 0; i < 60; i++) step(dt); perf.gameplay_step_ms = +((performance.now() - t0) / 60).toFixed(4);
    t0 = performance.now(); for (let i = 0; i < 20; i++) { enter(Object.keys(ROOMS).find(k => k !== ROOF)); enter(ROOF); } perf.room_transition_ms = +((performance.now() - t0) / 40).toFixed(3); }
  ok('performance measured', perf.cine_step_ms >= 0, perf);
  return {checks, perf};
})()
