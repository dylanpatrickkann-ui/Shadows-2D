// Character & animation framework in the engine (design/rules/character-appearance.md), evaluated by harness.py.
// Phase 4 acceptance tests 1-12, 15 and 16 (the Studio workbench and coverage reports have their own suites).
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const waitFor = async (pred, max = 20000) => { const t0 = performance.now(); while (!pred() && performance.now() - t0 < max) await sleep(20); return pred(); };
  // lazy costume sheets decode asynchronously: request every costume's art first (the probe may run alone)
  cfxPrefetch(Object.keys(COSTUMES));
  await waitFor(() => Object.keys(COSTUMES).every(id => cfxSheet(id)));
  const checks = [], ok = (name, v, got) => checks.push({name, ok: !!v, got: v ? undefined : got});
  const dt = 1 / 60, run = n => { for (let i = 0; i < n && running; i++) step(dt); };
  const J = o => JSON.stringify(o);
  const identity = () => J({hero: HERO, chars: S.chars, party: S.party, inv: S.inv, marks: S.marks, stat: STAT, char: CHARS[HERO], abilities: ABILITIES, rules: RULES});
  const fx = (k, v) => runEffects([{[k]: v}]);
  const diag = (code, costume) => CFX.diagnostics.some(d => d.code === code && (!costume || d.costume === costume));
  const clearDlg = () => { dlg = []; };

  // ---- 1. appearance switch keeps gameplay identity (Alex, Level 4: legacy tank-top rule -> explicit hoodie -> back)
  HERO = 'alex'; begin('sneak'); clearDlg(); run(2);
  ok('legacy level rule: Level 4 Alex wears the tank-top costume', heroCostume() === 'alex_tank_top' && heroSpriteKey() === 'alex_tank_top', [heroCostume(), heroSpriteKey()]);
  ok('legacy outfit portraits resolve through the costume', portraitFor({pc: 'alex', pe: 'smirk'}) === PORT.chars.alex.tank_top_smirk);
  const id0 = identity();
  fx('appearance', {character: 'alex', costume: 'alex_hoodie'}); run(2); draw();
  ok('explicit appearance switches the sheet', heroSpriteKey() === 'alex' && heroCostume() === 'alex_hoodie', heroSpriteKey());
  ok('portrait follows the costume', portraitFor({pc: 'alex', pe: 'smirk'}) === PORT.chars.alex.smirk);
  ok('1. gameplay identity unchanged (hero, stats, abilities, progression, inventory)', identity() === id0);
  fx('appearance', {character: 'alex', costume: null}); run(1);
  ok('clearing the appearance returns to the legacy rule', heroSpriteKey() === 'alex_tank_top');
  fx('appearance', {character: 'alex', costume: 'rose_field'});
  ok("another character's costume is refused", !S.appearance.alex && diag('unknown_costume'));

  // ---- 2. existing levels render through the compatibility layer (same sheet as the legacy path, no errors)
  const levels = [['party', 'alex'], ['sneak', 'alex'], ['errand', 'evan'], ['awakening', 'evan'], ['infil', 'rose'], ['study', 'evan'], ['bay', 'emera']];
  const compat = [];
  for (const [lv, h] of levels) {
    HERO = h; begin(lv); clearDlg(); run(3);
    for (const k of Object.keys(ROOMS).slice(0, 12)) { enter(k); draw(); if (heroSpriteKey() !== heroSpriteKeyLegacy()) compat.push([lv, k, heroSpriteKey(), heroSpriteKeyLegacy()]); }
  }
  ok('2. every room of 7 levels draws with the legacy hero sheet when no appearance is set', compat.length === 0, compat);
  HERO = 'evan'; begin('awakening'); clearDlg();
  const corr = Object.keys(ROOMS).find(k => ROOMS[k].heroSprite === 'evan_alex_hospital'); enter(corr); draw();
  ok('legacy hero_sprite room maps to the combined costume', heroCostume() === 'evan_alex_hospital_pair', heroCostume());

  // ---- 3. costume-specific animations and portraits
  HERO = 'rose'; begin('infil'); clearDlg();
  const dis = Object.keys(ROOMS).find(k => ROOMS[k].heroOutfit === 'rose_hospital'); enter(dis); run(2);
  ok('3. Rose in the staff disguise resolves her disguise costume and sheet', heroCostume() === 'rose_hospital' && heroSpriteKey() === 'rose_hospital');
  ok('costume action resolves to the disguise animation', CharFX.resolveAction(CFX, 'rose', 'rose_hospital', 'use_item').animId === 'staff_pass');

  // ---- 4. missing animations produce explicit diagnostics
  dlg = [{who: heroName(), s: 'Testing.'}]; draw(); clearDlg();
  ok('4. talking in a costume without talk frames is reported (rose_hospital/talk)', CFX.diagnostics.some(d => d.code === 'missing_animation' && d.costume === 'rose_hospital' && d.anim === 'talk'));

  // ---- 5. incompatible visual fallbacks are prevented
  HERO = 'alex'; begin('sneak'); clearDlg(); run(2);
  ok('5. tank top cannot play the hoodie-only pickup action', !cfxAct('hero', 'pick_up') && !p.act && heroSpriteKey() === 'alex_tank_top');
  {
    HERO = 'evan'; begin('awakening'); clearDlg(); enter('hospital_subject_room');
    const n = room.npcs.find(q => q.actor === 'alex_hospital');
    ok('hospital Alex asked for cast does not resolve (no hoodie frames)', !cfxAct(n.id, 'cast') && !n.act);
  }

  // ---- 6. priorities and transitions
  HERO = 'alex'; begin('party'); clearDlg(); run(2);
  ok('reaction starts', cfxAct('hero', 'recoil') && p.act.state === 'recoil');
  ok('6. a lower-priority emote cannot interrupt a reaction', !cfxAct('hero', 'gesture') && p.act.state === 'recoil');
  const kneelOk = cfxAct('hero', 'collapse') || true;   // alex_hoodie has no collapse art: the request is simply refused
  ok('unresolved actions never replace the current state', p.act.state === 'recoil');

  // ---- 7. one-shot actions complete and restore normal control
  let g = 0; while (p.act && g++ < 600) step(dt);
  ok('7a. one-shot completed', !p.act && g < 600, g);
  ok('pick_up starts and locks control', cfxAct('hero', 'pick_up') && p.act.lock);
  const x0 = p.x; keys = {right: true}; step(dt); keys = {};
  ok('input ignored while the action owns control', Math.abs(p.x - x0) < .01);
  g = 0; while (p.act && g++ < 600) step(dt);
  keys = {right: true}; run(10); keys = {};
  ok('7. after completion the hero moves again', !p.act && p.x > x0 + 1, [p.x, x0]);

  // ---- 8 + 9. paired actions: synchronized tracks, combined sprite never duplicates participants
  HERO = 'evan'; begin('study'); clearDlg();
  enter('testing_wing'); run(2);
  const av = room.npcs.find(q => q.actor === 'alex_scene_b');
  ok('tracks pair starts (Evan and Alex sit together)', av && cfxPair({id: 'sit_together', actors: {left: 'hero', right: av.id}}), CFX.diagnostics.slice(-3));
  run(37);
  ok('8. tracks stay on one clock', S.pair && p.ctl.cur && av.ctl.cur && Math.abs(p.ctl.cur.t - av.ctl.cur.t) < 1e-9, [p.ctl.cur?.t, av.ctl.cur?.t]);
  ok('participant placed at its relative offset', Math.abs(av.x - (p.x + 34 * (p.face > 0 ? 1 : -1))) < .01 && av.face === -p.face);
  draw();
  const inv0 = J(S.inv), chars0 = J(S.chars);
  cfxEndPair('complete');
  ok('clean restoration: independent actors, nothing locked', !S.pair && !p.act && !av.act && !av.pairHidden);
  ok('identities and inventories preserved through the paired action', J(S.inv) === inv0 && J(S.chars) === chars0 && HERO === 'evan');
  {
    HERO = 'evan'; begin('awakening'); clearDlg(); enter('hospital_subject_room'); run(2);
    const n = room.npcs.find(q => q.actor === 'alex_hospital');
    ok('combined pair starts (Evan supporting Alex)', cfxPair({id: 'evan_supports_alex', actors: {supporter: 'hero', supported: n.id}, anim: 'idle'}), CFX.diagnostics.slice(-3));
    const alexFrames = new Set(Object.values(NSH[n.sheet] || {}).flat()), pairFrames = new Set(Object.values(S.pair.sheet.SS).flat());
    const real = ctx.drawImage; let alexDraws = 0, pairDraws = 0;
    ctx.drawImage = function (im, ...a) { if (alexFrames.has(im)) alexDraws++; if (pairFrames.has(im)) pairDraws++; return real.call(this, im, ...a); };
    try { drawNpc(n); drawHero(); } finally { ctx.drawImage = real; }   // the bound participant and the hero (other conditional Alex NPCs of the room are separate actors)
    ok('9. combined sprite drawn once; the represented NPC is not drawn', pairDraws === 1 && alexDraws === 0, {pairDraws, alexDraws});
    keys = {right: true}; run(20); keys = {};
    ok('the supported character follows the supporter', n.x === p.x && n.pairHidden);
    // ---- 12. scene interruption: room change ends the pair and restores both actors
    const other = Object.keys(ROOMS).find(k => k !== rk);
    enter(other);
    ok('12a. room change ends the paired action and unhides the participant', !S.pair && !n.pairHidden && !p.pairHidden);
  }

  // ---- 10. attachments follow their anchors (per-frame/costume anchors, mirrored); missing anchors are never guessed
  HERO = 'alex'; begin('party'); clearDlg(); run(2);
  fx('attach', {actor: 'hero', attachment: 'ichor_vial_held'});
  const blits = []; const realBlit = hBlitS;
  hBlitS = (g_, n, x, y, s) => { const T = g_.getTransform(); blits.push({n, e: T.e, f: T.f, a: T.a}); return realBlit(g_, n, x, y, s); };
  try {
    blits.length = 0; draw();
    ok('no hand anchor on the approved hoodie art: the vial is not drawn', !blits.some(b => b.n === 'hvi_ichor_vial_cork_full') && diag('missing_anchor', 'alex_hoodie'));
    COSTUMES.alex_hoodie.anchors.hand_r = [14, -40];   // test-only anchor
    p.face = 1; blits.length = 0; drawHeroUnscaled();
    const r1 = blits.find(b => b.n === 'hvi_ichor_vial_cork_full');
    p.face = -1; blits.length = 0; drawHeroUnscaled();
    const r2 = blits.find(b => b.n === 'hvi_ichor_vial_cork_full');
    const base = ctx.getTransform();
    ok('10. attachment drawn at the anchor and mirrored with facing', r1 && r2 && Math.abs((r1.e - r2.e) - 28 * base.a) < 1.5 && r2.a < 0, {r1, r2, a: base.a});
    fx('detach', {actor: 'hero'}); blits.length = 0; drawHeroUnscaled();
    ok('detach removes it', !blits.some(b => b.n === 'hvi_ichor_vial_cork_full'));
  } finally { hBlitS = realBlit; delete COSTUMES.alex_hoodie.anchors.hand_r; }

  // ---- 11. appearance survives save, checkpoint and level hand-over
  HERO = 'alex'; begin('sneak'); clearDlg(); run(2);
  fx('appearance', {character: 'alex', costume: 'alex_hoodie'}); fx('expression', {character: 'alex', expression: 'smirk'});
  fx('checkpoint', true);
  const sv = serialize();
  ok('saved: explicit costume and expression', sv.appearance && sv.appearance.alex === 'alex_hoodie' && sv.expressions.alex === 'smirk');
  begin('sneak'); clearDlg();
  ok('a new game has no explicit appearance', !Object.keys(S.appearance || {}).length && heroCostume() === 'alex_tank_top');
  loadGame(sv); run(2);
  ok('11. restored from the checkpoint save', S.appearance.alex === 'alex_hoodie' && heroSpriteKey() === 'alex' && portraitFor({pc: 'alex'}) === PORT.chars.alex.smirk);
  loadGame({...sv, appearance: {alex: 'no_such_costume', evan: 'alex_hoodie'}});
  ok('invalid saved costumes are dropped on load', !Object.keys(S.appearance).length);
  {
    const carry = {hp: 10, inv: [], marks: 0, earned: 0, flags: {}, seen: {}, from: 'sneak', chars: S.chars, hero: 'alex', appearance: {alex: 'alex_hoodie'}};
    LEVEL = 'party'; reset(carry);
    ok('level hand-over carries the appearance', S.appearance.alex === 'alex_hoodie');
  }
  const noAppearanceSave = (() => { begin('party'); return serialize(); })();
  ok('saves without an appearance are unchanged (no new keys)', !('appearance' in noAppearanceSave) && !('expressions' in noAppearanceSave));

  // ---- 12. scripted holds never stay locked
  HERO = 'alex'; begin('party'); clearDlg(); run(2);
  fx('script', [{action: {action: 'kneel'}}, {wait: .3}]);
  run(4); ok('script started a held kneel', p.act && p.act.state === 'kneel');
  run(60); ok('12b. the hold is released when its script ends', !S.run && !p.act);
  cfxAct('hero', 'kneel', {}, 'cine:test'); ok('a hold owned by a scene', p.act && p.act.state === 'kneel');
  enter(Object.keys(ROOMS).find(k => k !== rk));
  ok('12c. room change interrupts it', !p.act);
  cfxAct('hero', 'kneel', {}, 'cine:test'); loadGame(serialize());
  ok('12d. reload from a save interrupts it', !p.act);

  // ---- 15. combat timing and balance unchanged by an explicit appearance
  const jab = () => { HERO = 'evan'; begin('aitest'); clearDlg(); run(3); pressed = {attack: 1}; step(dt); let n = 0; while (p.atk && n++ < 300) step(dt); return n; };
  const t0 = jab();
  const ab0 = J(ABILITIES), ru0 = J(RULES);
  HERO = 'evan'; begin('aitest'); clearDlg(); fx('appearance', {character: 'evan', costume: 'evan_default'});
  pressed = {attack: 1}; step(dt); let t1 = 0; while (p.atk && t1++ < 300) step(dt);
  ok('15. jab duration identical with an explicit costume', t0 > 0 && t0 === t1, [t0, t1]);
  ok('abilities and combat rules untouched', J(ABILITIES) === ab0 && J(RULES) === ru0);

  // ---- 16. artwork resolution preserved: the costume uses the runtime atlas frames themselves (no resampling)
  HERO = 'alex'; begin('party'); clearDlg();
  const sh = cfxSheet('alex_hoodie');
  ok('16. costume frames are the approved atlas canvases at full density', sh && sh.SS === SPR.alex && frameW(sh.SS.idle0[0]) === (META.alex.acell || META.alex.cell) && sh.SS.idle0[0].res === META.alex.res,
     sh && [sh.SS.idle0[0].width, META.alex.acell, sh.SS.idle0[0].res]);

  // ---- no placeholder flash: an appearance whose art is not decoded keeps the previous sheet
  HERO = 'alex'; begin('party'); clearDlg(); run(1);
  const savedSheet = SPR.alex_tank_top; SPR.alex_tank_top = {};   // simulate "not decoded yet"
  fx('appearance', {character: 'alex', costume: 'alex_tank_top'});
  ok('pending costume keeps the previous sheet (no placeholder)', heroSpriteKey() === 'alex');
  SPR.alex_tank_top = savedSheet;
  ok('then switches once decoded', heroSpriteKey() === 'alex_tank_top');

  return {checks};
})()
