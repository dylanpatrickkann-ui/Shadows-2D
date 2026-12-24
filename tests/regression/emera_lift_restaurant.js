// Emera's lift ride and Uncle Pai's (content/levels/emera_lift_restaurant; design/levels/emera_lift_restaurant/INTEGRATION.md):
// bay -> lift -> restaurant -> Skyway Bar. Order, registration and hand-overs; Director timings are free to change.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, IDS = ['cine_el_ascent', 'cine_el_arrival', 'cine_el_meal', 'cine_el_departure'];
  const run = s => { for (let i = 0; i < Math.round(s / dt); i++) step(dt); };
  const prop = id => room.props.find(q => q.id === id), pose = () => S.cine?.actors.emera?.pose || null;
  const faults = () => CDIAG.filter(d => d.code !== 'audio_no_backend');
  const fresh = () => { HERO = 'emera'; begin('elift'); keys = {}; pressed = {}; CDIAG.length = 0; };
  const last = a => a[a.length - 1];
  const push = (a, v) => { if (last(a) !== v) a.push(v); };
  try {
    // --- the bay hands over
    HERO = 'emera'; begin('bay'); keys = {}; pressed = {}; S.flags.bay_scrap_test = 1; S.flags.bay_call_ignored = 1;
    runEffects(ROOMS.drone_bay.triggers.find(q => q.id === 'bay_lift').effects); run(1.6);
    ok('taking the bay lift starts the ride, as Emera, with her flags', LEVEL === 'elift' && HERO === 'emera' && S.flags.bay_lift && S.flags.bay_call_ignored, {LEVEL, HERO});
    ok('the hand-over is saved, so a reload resumes on the lift', readSave()?.level === 'emera_lift_restaurant', readSave()?.level);

    // --- whole chain, played
    fresh(); run(.1);
    ok('the ascent starts by itself', S.cine?.id === IDS[0], S.cine?.id);
    const missing = IDS.flatMap(id => Object.entries(CINE[id].poses || {}).flatMap(([k, q]) => q.frames.filter(f => !(NSH[q.atlas] || {})[f]).map(f => id + ':' + f)));
    ok('all authored pose frames resolve', !missing.length, missing);
    const seq = [], poses = {}, lines = [], bowls = []; let n = 0, up = false, still = true, lead = null, phoneOnLift = false, voicemailOnLift = false,
      hx = p.x, hz = p.z, bagTwice = false, spoonTwice = false, feet = new Set(), dividerBehind = null, farmAt = null, readAt = null;
    const c0 = prop('carriage').elev, far0 = LEVELS.elift.rooms.lift_shaft.props.find(q => q.id === 'farm').elev; let prevFarm = far0;
    while (LEVEL === 'elift' && n++ < 60 * 200) {
      pressed = n % 50 === 0 ? {use: 1} : {}; step(dt); const id = S.cine?.id; if (id) push(seq, id);
      const q = pose(); if (id && q) push(poses[id] = poses[id] || [], q);
      if (id === IDS[0]) { const f = prop('farm').elev; if (f > prevFarm + 1e-6) up = true; prevFarm = f;
        if (prop('carriage').elev !== c0 || p.x !== hx || p.z !== hz) still = false;
        if (S.phone) phoneOnLift = true; if (dlg.length) voicemailOnLift = true;
        if (farmAt === null && f < 250) farmAt = S.cine.clock; if (readAt === null && q === 'phone_read') readAt = S.cine.clock;
        const I = room.props.map(P => P.id); dividerBehind = I.indexOf('divider_top_0') < I.indexOf('carriage') && I.indexOf('divider_top_0') > I.indexOf('farm'); }
      if (id === IDS[2]) { feet.add(p.x.toFixed(2) + ',' + p.z.toFixed(2));
        const held = /^eat_(dip|raise|sip|swallow|rest)$/.test(q); if (held && !prop('utensils').hid) spoonTwice = true;
        const b = ['full', 'half', 'empty'].filter(k => !prop('bowl_' + k).hid); push(bowls, b.join('+'));
        if (dlg[0]) push(lines, dlg[0].s); }
      if (id === IDS[3] && /^go_(take_bag|shoulder|adjust|step)$/.test(q) && !prop('backpack').hid) bagTwice = true;
    }
    pressed = {};
    ok('ascent, arrival, meal, departure play once each, in order', JSON.stringify(seq) === JSON.stringify(IDS), seq);
    ok('scenery only travels down; carriage and Emera never move', !up && still, {up, still});
    ok('the farm level arrives before she reads the phone; the floor divider passes behind the carriage', farmAt !== null && farmAt < readAt && dividerBehind, {farmAt, readAt, dividerBehind});
    ok('on the lift she sees the notification and plays nothing', phoneOnLift && !voicemailOnLift, {phoneOnLift, voicemailOnLift});
    ok('phone check order: reach, take, read, look up, dismiss, lower', (poses[IDS[0]] || []).join() === 'phone_reach,phone_take,phone_read,phone_look_up,phone_dismiss,phone_lower', poses[IDS[0]]);
    ok('bowl goes full, half, empty', bowls.filter(b => !b.includes('+')).join() === 'full,half,empty', bowls);
    ok('the spoon is never on the table and in her hand; the bag never on the floor and in her hand', !spoonTwice && !bagTwice, {spoonTwice, bagTwice});
    ok('she keeps one seat for the whole meal and message', feet.size === 1, [...feet]);
    const M = poses[IDS[2]] || [], i0 = M.indexOf('vm_reach');
    ok('the message comes after the soup: reach, read, listen, worry, alarm, lower', M.slice(i0).join() === 'vm_reach,vm_read,vm_listen,vm_worry,vm_alarm,vm_lower' && !M.slice(i0).some(q => q.startsWith('eat')), M);
    const src = ['n1', 'n2'].flatMap(k => TREES.dlg_mr_voicemail.nodes[k].s.map(l => l[1]));
    ok("the message is the maintenance room's own text, each line once", JSON.stringify(lines) === JSON.stringify(src), lines);
    ok('departure starts on the lowered phone and skips the phone-at-ear cell', (poses[IDS[3]] || []).join() === 'vm_lower,go_rise,go_take_bag,go_shoulder,go_adjust,go_step', poses[IDS[3]]);
    ok('it ends in the Skyway Bar with Alex in control and every flag kept', LEVEL === 'skybar' && HERO === 'alex' && ['el_lift_done', 'el_arrived', 'el_message_heard', 'el_left_restaurant'].every(f => S.flags[f]), {LEVEL, HERO, f: S.flags});
    ok('no Director faults in normal play', !faults().length, faults());
    run(1); ok('the bar is playable: no cinematic, script or phone left over', !S.cine && !S.run && !S.phone && !p.kin && running, {c: S.cine?.id, r: !!S.run});

    // --- skip every shot
    fresh(); run(.3); n = 0; const sk = [];
    while (LEVEL === 'elift' && n++ < 60 * 40) { if (S.cine) { push(sk, S.cine.id); if (!S.cine.skipping) S.cine.skipReq = 1; } step(dt); }
    ok('skipping every shot reaches the bar with the same flags', LEVEL === 'skybar' && JSON.stringify(sk) === JSON.stringify(IDS) && S.flags.el_message_heard && S.flags.el_left_restaurant && !dlg.length, {LEVEL, sk});

    // --- reload in the restaurant
    fresh(); run(.3); S.cine.skipReq = 1; n = 0; while (S.cine?.id !== IDS[1] && n++ < 600) step(dt); run(1.5);
    const sv = readSave();
    ok('arriving at the restaurant saves there', sv.cp.room === 'uncle_pai' && sv.flags.el_lift_done && !sv.flags.el_arrived, {cp: sv.cp, f: sv.flags});
    loadGame(sv); run(.5);
    ok('a reload replays the arrival, not the lift', rk === 'uncle_pai' && S.cine?.id === IDS[1], {rk, c: S.cine?.id});

    // --- abort never strands her
    fresh(); run(1); endCine('abort'); run(.5);
    ok('abort returns control and restores the scenery', !S.cine && !camShot && !p.kin && Math.abs(prop('farm').elev - far0) < 1e-6 && running, {elev: prop('farm').elev, far0});
    pressed = {use: 1}; step(dt); pressed = {}; run(.2);
    ok('the ride can be started again', S.cine?.id === IDS[0], S.cine?.id);
    if (S.cine) endCine('abort');
  } catch (e) { ok('probe ran', false, String(e && e.stack || e)); }
  HERO = 'evan'; begin('littest'); keys = {}; pressed = {}; CDIAG.length = 0;
  return {checks};
})()
