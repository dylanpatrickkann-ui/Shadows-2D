// Story vignette: Skyway Bar, Chapter Four (content/levels/skyway_bar).
// Do not assert director timings; preserve narrative order, controls, perception and outcome.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, ID = 'cine_skyway_bar', F = 'sophetia_met', P = 'l_bar_alex_felt_room', J = CINE[ID];
  const run = s => { for (let i = 0; i < Math.round(s / dt); i++) step(dt); };
  const fresh = () => { begin('skybar'); keys = {}; pressed = {}; CDIAG.length = 0; run(.3); };
  const enterBooth = () => { p.x = jx(180); p.z = jz(224); p.vx = p.vz = 0; run(.1); };
  const faults = () => CDIAG.filter(d => d.code !== 'audio_no_backend');
  try {
    fresh();
    ok('standalone bar opens as Alex, with combat, dash and board disabled', HERO === 'alex' && rk === 'skyway_bar_room' && ['offense', 'dash', 'board'].every(k => S.dis.has(k)));
    ok('only three patrons and two staff besides the booth cast', room.npcs.length === 8, room.npcs.map(n => n.id));
    const missing = Object.entries(J.poses).flatMap(([id, q]) => q.frames.filter(f => !(SPR[q.atlas] || NSH[q.atlas] || {})[f]).map(f => id + ':' + f));
    ok('authored pose frames resolve', !missing.length, missing);
    enterBooth();
    ok('approaching booth starts cinematic', S.cine?.id === ID, S.cine?.id);
    let before = false, after = false, awakening = false, slammed = false, felt = false, eye = false, early = false, sawEnd = false, n = 0;
    while (S.cine && n++ < 12000) {
      const d = dlg[0];
      if (d?.node === 'awakening') awakening = true;
      if (d?.who === 'Old woman') { before = true; early ||= !!S.flags[F]; }
      if (d?.node === 'slam' && cineActor('alex')?.pose === 'alex_slam') slammed = true;
      if (PC?.cues.some(c => c.id === 'skyway_attention')) felt = true;
      if (felt && PC?.ents.length) eye = true;
      if (d?.node === 'sophetia' && d.who === 'Sophetia') after = true;
      if (d?.node === 'last_drink') sawEnd = true;
      pressed = n % 6 === 0 ? {use: 1} : {}; step(dt);
    }
    pressed = {};
    ok('the Awakening explanation, outburst and final drink are reached', awakening && slammed && sawEnd, {awakening, slammed, sawEnd});
    ok('the newcomer is Old woman until her name reveal', before && after && !early, {before, after, early});
    ok('Alex feels the room via a cinematic perception cue and intrusions', felt && eye, {felt, eye});
    ok('natural completion sets both outcome flags and hands over to Fang\'s Point as Evan', LEVEL === 'fangs' && HERO === 'evan' && running && S.flags[F] && S.flags[P], {cine: S.cine?.id, running, flags: S.flags});
    ok('normal playback has no cinematic diagnostic faults', !faults().length, faults());
    fresh(); enterBooth(); run(.2);
    S.cine.skipReq = 1; run(4);
    ok('skip commits the same outcome exactly once', LEVEL === 'fangs' && running && S.flags[F] && S.flags[P], {cine: S.cine?.id, flags: S.flags});
    fresh(); enterBooth(); run(.5); endCine('abort');
    ok('abort restores control, camera and flags', !S.cine && !camShot && !p.kin && !p.pose && !S.flags[F] && !S.flags[P], {flags: S.flags, kin: p.kin});
    p.x = jx(143); p.z = jz(229); run(5);
    enterBooth();
    ok('re-enter after abort restarts the conversation', S.cine?.id === ID, S.cine?.id);
    if (S.cine) endCine('abort');
    fresh();
    ok('restart restores the entry and clears outcome flags', !S.cine && running && !S.flags[F] && !S.flags[P]);
  } catch (e) { ok('probe ran', false, String(e && e.stack || e)); }
  HERO = 'evan'; begin('littest'); keys = {}; pressed = {}; CDIAG.length = 0;
  return {checks};
})()
