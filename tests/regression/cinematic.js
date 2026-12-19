// Cinematic mode + dialogue portraits (design/rules/cinematics.md), evaluated by harness.py.
(() => {
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, run = n => { for (let i = 0; i < n && running; i++) step(dt); };  // a finished level stops the game loop
  const interact = () => { pressed = {use: 1}; step(dt); };
  const choose = i => { pressed = {pick: i}; step(dt); };
  const put = ({x, z}) => Object.assign(p, {x, z, y: 0, vx: 0, vz: 0, vy: 0, on: true});
  const way = label => room.things.find(o => o.label === label);
  const advance = () => { while (dlg.length && !dlg[0].ch) interact(); };
  const finishes = []; const realFinish = finish; finish = () => { finishes.push(LEVEL); realFinish(); };
  // drive the scene: choices by label (first otherwise), lines by E, beats by waiting
  const play = (pick, stopAt) => { let g = 0, seen = [];
    while (S.cine && running && g++ < 5000) {
      if (stopAt && stopAt()) return seen;
      if (dlg[0]?.ch && !S.cine.block) { seen.push(dlg[0].ch.map(c => c[0])); const i = dlg[0].ch.findIndex(c => c[0] === pick); choose(i < 0 ? 0 : i); }
      else if (dlg.length && !S.cine.block) interact(); else step(dt); }
    return seen; };
  const toRoof = () => { HERO = 'alex'; begin('party'); advance(); put(way('Walkway')); interact(); put(way('Roof')); interact(); toast.t = 0; };
  const evanSit = () => room.npcs.find(n => n.id === 'evan_sit');

  // ---- rooftop through the real entry ----
  toRoof();
  ok('roof reached through the walkway stairs', rk === '2,-1' && !S.cine);
  const ev = evanSit(), ev0 = {x: ev.x, z: ev.z, y: ev.y, face: ev.face};
  put({x: 752, z: 76}); interact();
  ok('talking to Evan starts the rooftop cinematic, not the plain dialogue', S.cine?.id === 'prologue_rooftop_sit' && !dlg.length);
  const x0 = p.x; keys = {left: true, up: true}; pressed = {jump: 1, attack: 1, utility: 1}; step(dt); keys = {};
  ok('controls are locked during the cinematic', S.cine && !S.invOpen && p.vy === 0 && p.on && !p.atk);
  let g = 0; while (S.cine && S.cine.phase === 'intro' && g++ < 900) step(dt);
  draw();
  ok('intro ends in the two-shot at its own zoom', camShot?.zoom === 3 && V.zoom === 3 && room.camCfg.zoom === 1, [camShot?.zoom, V.zoom]);
  ok('Alex sits on the parapet beside Evan', Math.abs(p.y - ev.y) < .01 && Math.abs(p.z - ev.z) < .5 && Math.abs(ev.x - p.x - 40.5) < .01 && S.cine.actors.alex.pose === 'alex_seated');
  ok('actors keep gameplay relative scale (presentation scale 1, room scale 1)', S.cine.actors.alex.scale === 1 && S.cine.actors.evan.scale === 1 && (room.heroScale ?? 1) === 1 && (ev.visualScale ?? 1) === 1);
  ok('HUD is hidden and the letterbox is in', S.cine.lbOn && LEVELS[LEVEL].cine !== true);
  ok('first line carries an authored expression override', dlg[0]?.s === 'Yo. There you are.' && dlg[0].pe === 'smirk' && portraitFor(dlg[0]) === PORT.chars.alex.smirk);
  interact();
  ok('speaker swap updates the portrait immediately', dlg[0]?.who === 'Evan' && portraitFor(dlg[0]) === PORT.chars.evan.neutral);
  while (dlg.length && !dlg[0].ch) interact();
  ok('opening choice offered', dlg[0]?.ch?.map(c => c[0]).join('|') === "What're you drawing?|C'mon. Come back inside.");
  choose(0);
  const roofLines = new Set();
  g = 0;
  while (S.cine && dlg[0]?.node !== 'contact' && g++ < 400) {
    if (S.cine.block) step(dt);
    else { roofLines.add(dlg[0]?.s); interact(); }
  }
  ok('Alex tries small talk before asking about Chuck', roofLines.has("Yo, so you know Corbin, right?") && roofLines.has("You free tomorrow? Skate park?") && roofLines.has("How's things with your dad?"));
  ok('Evan snaps and Alex backs off before the brush', roofLines.has("I really don't want to talk about it. That's what's up.") && roofLines.has("S'okay, man."));
  step(dt);
  ok('contact beat: the box is hidden and the portrait is off', S.cine.block && !S.cine.portraits && dlg[0]?.node === 'contact');
  const line = dlg[0]; interact(); interact();
  ok('a silent beat ignores advance input (everyone sees the gesture)', dlg[0] === line && S.cine.block);
  const waitPose = pose => {
    for (let n = 0; S.cine?.block && S.cine.actors.evan.pose !== pose && n < 150; n++) step(dt);
    return S.cine?.actors.evan.pose === pose && !!cinePoseFrame(S.cine.actors.evan);
  };
  ok('approved reach frame resolves at the seated anchor', waitPose('evan_reach') && ev.x === ev0.x && ev.z === ev0.z && ev.y === ev0.y);
  ok('approved contact frame faces the knee', waitPose('evan_contact') && ev.face === 1);
  run(12);
  ok('the knee contact holds before the hand withdraws', S.cine.actors.evan.pose === 'evan_contact');
  ok('the hand passes through the reach frame on withdrawal', waitPose('evan_reach'));
  ok('Alex holds his pose while Evan changes his', S.cine.actors.alex.pose === 'alex_seated');
  g = 0; while (S.cine.block && g++ < 400) step(dt);
  ok('Evan pulls back before telling Alex he wants to stop thinking', S.cine.actors.evan.pose === 'evan_seated' && ev.face === 1 && dlg[0]?.who === 'Evan' && dlg[0]?.s === "Look, man. I just… I don't want to think.");
  ok('without ichor only staying is offered', dlg[0]?.ch?.map(c => c[0]).join('|') === 'Stay beside him.');
  choose(0); interact();
  ok('every route ends on "Just one more."', dlg[0]?.s === 'Just one more.' && dlg[0].who === 'Evan' && !portraitFor(dlg[0]));
  interact(); step(dt);
  ok('level finish waits for the held reaction', S.cine?.phase === 'outro' && running && finishes.length === 0);
  run(200);
  ok('normal completion: prologue completion screen, once', !running && finishes.length === 1 && document.getElementById('endh').textContent === 'Prologue complete', [running, finishes.length]);
  ok('completion restores camera, controls, actors and HUD', !S.cine && !camShot && !p.kin && !p.pose && p.y === 0 && ev.x === ev0.x && ev.face === ev0.face);
  ok('story flags recorded', S.flags.prologue_rooftop_evan_completed && S.flags.roof_ichor_offer_not_offered && S.flags.roof_evan_contact_unremarked && !S.flags.roof_ichor_offer_offered);

  // ---- half vial: the offer appears; skip respects unresolved choices and applies the outcome once ----
  HERO = 'alex'; begin('party'); advance(); put(way('Walkway')); interact();
  put(room.npcs.find(n => n.id === 'sketchy')); interact(); advance();
  choose(1); advance(); choose(0); advance(); choose(0); advance(); choose(0); advance(); choose(0); advance();
  ok('setup: Alex carries the half vial', S.inv[0]?.name === 'Ichor (half vial)');
  put(way('Roof')); interact(); put({x: 752, z: 76}); interact(); finishes.length = 0;
  keys = {inv: true}; run(Math.ceil(.7 / dt)); keys = {};
  ok('holding Esc skips staging and stops at the first unresolved choice', S.cine?.skipping && dlg[0]?.ch && dlg[0].node === 'a' && !S.invOpen);
  choose(1);
  g = 0; while (S.cine && !dlg[0]?.ch && g++ < 80) step(dt);
  ok('after the pick the skip fast-forwards to the next choice', S.cine?.skipping && dlg[0]?.node === 'contact' && !S.cine.block);
  ok('the half vial unlocks the offer', dlg[0].ch.map(c => c[0]).includes('Yo. Want a hit?'));
  choose(dlg[0].ch.findIndex(c => c[0] === 'Yo. Want a hit?')); run(30);
  ok('skip completes the scene and the level exactly once', !running && finishes.length === 1 && !S.cine && !camShot, [running, finishes.length, !!S.cine]);
  ok('skip applied the story outcome', S.flags.roof_ichor_offer_offered && S.flags.prologue_rooftop_evan_completed);
  ok('the completion text keeps the vial in his pocket', document.getElementById('endtxt').textContent.includes('Ichor (half vial)'));

  // ---- the on-screen skip control (touch/mouse) ----
  toRoof(); put({x: 752, z: 76}); interact(); draw();
  const R = S.cine.skipRect, rc = cv.getBoundingClientRect();
  cv.dispatchEvent(new PointerEvent('pointerdown', {clientX: rc.left + (R[0] + R[2] / 2) * rc.width / W, clientY: rc.top + (R[1] + R[3] / 2) * rc.height / H, bubbles: true}));
  run(30);
  ok('the skip button skips to the first choice', S.cine?.skipping && dlg[0]?.ch && dlg[0].node === 'a');

  // ---- interruption ----
  toRoof(); const ev2 = evanSit(), e0 = {x: ev2.x, face: ev2.face}; put({x: 752, z: 76}); const px = p.x, pz = p.z; interact();
  g = 0; while (S.cine && S.cine.phase === 'intro' && g++ < 900) step(dt);
  play('', () => dlg[0]?.node === 'contact' && S.cine.block && S.cine.actors.evan.pose === 'evan_reach');
  ok('setup: interrupted mid-gesture', S.cine?.actors.evan.pose === 'evan_reach');
  const save = serialize();
  ok('cinematic state is never saved', !('cine' in save) && !JSON.stringify(save).includes('"cine"') && !JSON.stringify(save).includes('camShot'));
  enter('2,0');
  ok('room change aborts: no cinematic, camera override, dialogue or pose left', !S.cine && !camShot && !dlg.length && !p.kin && !p.pose && p.y === 0);
  enter('2,-1');
  ok('abort restores Evan and Alex where they were', ev2.x === e0.x && ev2.face === e0.face && p.x === px && p.z === pz);
  ok('abort applies no story outcome', !S.flags.prologue_rooftop_evan_completed && running);
  const bx = p.x; keys = {left: true}; run(20); keys = {};
  ok('movement works after an interruption', p.x < bx);
  put({x: 752, z: 76}); interact();
  ok('the scene can be replayed after an interruption', S.cine?.id === 'prologue_rooftop_sit');
  ok('reload during a cinematic restores ordinary play', loadGame(save) && !S.cine && !camShot && !dlg.length);

  // ---- diner booth reuse ----
  HERO = 'evan'; begin('breakfast'); hitstop = 0; keys = {}; pressed = {}; dlg = [];
  put({x: jx(580), z: jz(275)}); step(dt);
  play('', () => false); // no cinematic yet: plain dialogue
  g = 0; while (dlg.length && !S.cine && g++ < 300) { if (dlg[0].ch) choose(0); else interact(); }
  ok('the plate beat attaches a cinematic to the running breakfast dialogue', S.cine?.id === 'diner_booth_plate' && dlg[0]?.node === 'breakfast' && activeHeroSeat());
  step(dt); draw();
  ok('booth two-shot frames Evan and Chuck at zoom 3', V.zoom === 3 && camShot?.zoom === 3, V.zoom);
  const booth = room.props.find(q => q.id === 'diner_chuck_standard_booth'), chuck = room.npcs.find(n => n.id === 'chuck_at_booth');
  const sx = w2s(booth.cx, sy(booth.zf, 0)).x;
  ok('the booth sits mid-frame in the shot', sx > W * .3 && sx < W * .7, sx);
  g = 0; while (S.cine && !(dlg[0]?.node === 'breakfast__3' && dlg[0].li === 3) && g++ < 20) interact();
  step(dt);
  ok('the slide is a silent beat with the gesture pose drawn through the booth seating', S.cine.block && S.cine.actors.chuck.pose === 'chuck_slide' && cinePoseFrame(S.cine.actors.chuck)?.P.booth);
  ok('the booth still draws Chuck with its table-front foreground', drawChuckInBooth(chuck, false, cinePoseFrame(S.cine.actors.chuck).img));
  keys = {inv: true}; run(Math.ceil(.7 / dt)); keys = {};
  ok('skip in the diner stops at the unresolved plate choice', S.cine?.skipping && dlg[0]?.ch?.length === 3 && dlg[0].node === 'breakfast__3');
  choose(1); run(10);
  ok('the cinematic ends at breakfast_finish and hands back to the booth framing', !S.cine && !camShot && dlg[0]?.node === 'breakfast_finish' && activeHeroSeat() && (draw(), V.zoom === 2));
  advance();
  ok('breakfast completes with its flags', S.flags.diner_breakfast_completed && S.flags.l2_breakfast_done && !dlg.length && !activeHeroSeat());
  const dx = p.x; keys = {left: true}; run(20); keys = {};
  ok('movement resumes after breakfast', p.x < dx);

  // ---- portraits in ordinary conversations ----
  HERO = 'evan'; begin('breakfast'); dlg = []; put({x: jx(580), z: jz(275)}); step(dt);
  ok('narration has no portrait', dlg[0]?.who === '' && portraitFor(dlg[0]) === null);
  advance();
  ok('a speaker without portrait art (Chuck) gets the full text layout', dlg[0]?.who === 'Chuck' && portraitFor(dlg[0]) === null && dlg[0].ch);
  choose(0);
  ok("the player's chosen line shows Evan's neutral portrait", dlg[0]?.who === 'Evan' && portraitFor(dlg[0]) === PORT.chars.evan.neutral);
  interact();
  ok('swapping back to Chuck drops the previous face', dlg[0]?.who === 'Chuck' && portraitFor(dlg[0]) === null);
  ok('unknown expression falls back to neutral', portraitFor({who: 'Alex', s: '', pc: 'alex', pe: 'no_such_face'}) === PORT.chars.alex.neutral);
  ok('explicit-use-only variants are never defaults but can be named', PORT.chars.alex.hurt.explicit && portraitFor({who: 'Alex', s: '', pc: 'alex'}) !== PORT.chars.alex.hurt &&
    portraitFor({who: 'Alex', s: '', pc: 'alex', pe: 'hurt'}) === PORT.chars.alex.hurt && PORT.chars.rose.injured.explicit && PORT.chars.rose.with_cap.explicit);
  ok('unknown speakers and narrators get no portrait', portraitFor({who: 'Guy in the stairwell', s: '', pc: 'stairwell_dealer'}) === null && portraitFor({who: '', s: '', pc: null}) === null);
  ok('engine-authored lines resolve unambiguous character names', portraitFor({who: 'Evan', s: 'x'}) === PORT.chars.evan.neutral && portraitFor({who: 'Somebody', s: 'x'}) === null);
  ok('every portrait library has a default neutral', Object.values(PORT.chars).every(c => c.neutral && !c.neutral.explicit) && ['alex', 'evan', 'emera', 'rose'].every(c => PORT.chars[c]));
  // layout: portrait pushes text right; narrow screens enlarge type and keep the box on screen
  const box = d => { dlg = [d]; draw(); return d._rows; };
  const wide = box({who: 'Evan', s: 'Hey.', pc: 'evan', ch: [['One', null, null, false], ['Two', null, null, false]], sel: 0});
  ok('choices render beside a portrait inside the box', wide && wide.length === 2 && wide[1][1] < H);
  const style = cv.style.width; cv.style.width = '360px';
  ok('narrow screens scale the conversation type up', dlgUiScale() > 1.5, dlgUiScale());
  const narrow = box({who: 'Evan', s: 'A longer line of dialogue that has to wrap across several lines on a phone screen without running off the box.', pc: 'evan', ch: [['What are you drawing, man?', null, null, false], ['Come back inside.', null, null, false], ['Stay beside him.', null, null, true]], sel: 0});
  ok('on a narrow screen all choices stay on screen', narrow.length === 3 && narrow[0][0] > 0 && narrow[2][1] <= H, narrow);
  cv.style.width = style; dlg = [];

  // ---- opening reel (2026-12-05): new game -> opening -> prologue_party; skip; direct prologue start ----
  { const party0 = () => { begin('party'); return {room: rk, hero: HERO, marks: S.marks, inv: JSON.stringify(S.inv), flags: JSON.stringify(S.flags), drunk: S.drunk}; };
    const ref = party0(); const intro0 = dlg.map(d => d.s);
    const toParty = max => { let g = 0; while (LEVEL === 'opening' && running && g++ < max) { if (dlg.length && !(S.cine && S.cine.block)) { pressed = {use: 1}; } step(dt); } };
    // the playable Haven morning (haven_morning.js) sits between the Project and Alex's alarm: finish it at once here
    const cross = () => { if (LEVEL === 'morning') { if (S.cine) endCine('abort'); S.nextLevel = 'opening'; realFinish(); } };
    begin('opening'); let g = 0; while (!S.cine && g++ < 300) step(dt);
    ok('new game: the opening starts with its first shot', LEVEL === 'opening' && S.cine?.id === 'cine_op_elysium' && room.hideHero, {LEVEL, id: S.cine?.id});
    const seen = new Set(); { let k = 0; while ((LEVEL === 'opening' || LEVEL === 'morning') && running && k++ < 60 * 400) { cross(); if (S.cine) seen.add(S.cine.id); if (dlg.length && !(S.cine && S.cine.block)) pressed = {use: 1}; step(dt); } }
    const st = {room: rk, hero: HERO, marks: S.marks, inv: JSON.stringify(S.inv), flags: JSON.stringify(S.flags), drunk: S.drunk};
    ok('the full opening plays all thirteen shots in order and hands over to the prologue', seen.size === 13 && LEVEL === 'party', {n: seen.size, LEVEL});
    ok('after the opening the prologue starts exactly like the Prologue button (fresh: Alex, drunk, marks, flags, inventory)', JSON.stringify(st) === JSON.stringify(ref), {st, ref});
    ok('the prologue intro plays once (not twice)', JSON.stringify(dlg.map(d => d.s)) === JSON.stringify(intro0), dlg.map(d => d.s));
    begin('opening'); g = 0; while (!S.cine && g++ < 300) step(dt); run(120);
    S.cine.skipReq = 1; g = 0; while (LEVEL === 'opening' && running && g++ < 600) step(dt);
    ok('skipping a history shot goes to the playable Haven morning (Evan, fresh), never past it', LEVEL === 'morning' && HERO === 'evan' && rk === 'hm_wake' && !Object.keys(S.flags).length, {LEVEL, HERO, rk});
    cross(); g = 0; while (!S.cine && g++ < 300) step(dt); S.cine.skipReq = 1; g = 0; while (LEVEL === 'opening' && running && g++ < 600) step(dt);
    ok('skipping a present-day shot goes straight to a fresh prologue', LEVEL === 'party' && !S.phone && JSON.stringify({room: rk, hero: HERO, marks: S.marks, inv: JSON.stringify(S.inv), flags: JSON.stringify(S.flags), drunk: S.drunk}) === JSON.stringify(ref), {LEVEL});
    begin('opening'); g = 0; while (S.cine?.id !== 'cine_op_phone' && g++ < 60 * 300) { cross(); if (dlg.length && !(S.cine && S.cine.block)) pressed = {use: 1}; step(dt); }
    run(60 * 4); draw();
    ok('the phone close-up draws runtime text (You awake? / unfortunately) over the blank screen', S.phone && S.phone.messages.map(m => m.text).filter(Boolean).join('|') === 'You awake?|unfortunately', S.phone);
    S.cine.skipReq = 1; g = 0; while (LEVEL === 'opening' && running && g++ < 600) step(dt);
    ok('skip from the phone shot clears the phone and starts the prologue', LEVEL === 'party' && !S.phone);
    const d0 = party0(); ok('direct prologue start is unchanged', JSON.stringify(d0) === JSON.stringify(ref));
  }

  finish = realFinish;
  return {checks};
})()
