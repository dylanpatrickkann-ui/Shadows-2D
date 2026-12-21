// Bestiary AI pass (2026-12-21) acceptance probes: allegiance and disposition (S04 v1), ambient and fleeing creatures (S05),
// Alex's canid affinity (S06), enemy guard (S11), vanish and emerge (S12), defeat looks (S02) and the Book One roster files.
// design/rules/enemy-ai.md "Allegiance", "Guard", "Vanish". Test room: ai_pen in content/levels/test_enemy_ai/.
// Evaluated inside the engine's block scope (see harness.py). Returns {checks:[{name, ok, got}]}.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const R0 = Math.random;
  const fixRand = v => { Math.random = () => v; };
  const quiet = () => { toast.t = 0; banner = 0; fade = 0; bcur = null; };
  const tick = (n = 1) => { for (let i = 0; i < n; i++) { hitstop = 0; while (dlg.length) dlg.shift(); step(DT); } quiet(); };
  const put = (x, z) => { p.x = x; p.z = z; p.y = 0; p.vx = p.vz = p.vy = 0; p.on = true; p.inv = 0; p.dash = null; p.atk = null; p.hurtT = 0; p.face = 1; };
  const start = (h = 'evan') => { HERO = 'evan'; begin('aitest'); hero(h); keys = {}; pressed = {}; quiet(); bq = []; fixRand(0.999);
    const s = ROOMS.ai_pen.spawns.from_yard; p.x = s.x; p.z = s.z; enter('ai_pen'); quiet(); };
  const hero = id => { if (!S.chars[id]) S.chars[id] = newChar(id); if (!S.party.includes(id)) S.party.push(id); HERO = id; STAT = charStat(HERO); };
  // spawn one enemy of type k at engine coords, as an ambient (non-encounter) actor
  const spawn = (k, x, z, patch) => { const e = { id: null, k, x, z, x0: 30, x1: room.w - 30 }; initEnemy(e, patch ? { ai: patch } : undefined); room.enemies.push(e); return e; };
  const clear = () => { room.enemies = []; room.aiShots = []; room.aiZones = []; S.enc = null; };
  const fresh = (k, x, z, patch) => { clear(); return spawn(k, x, z, patch); };
  const until = (fn, max = 600) => { let i = 0; while (!fn() && i++ < max) tick(1); return fn(); };
  const NEW = ['maintenance_construct', 'loader', 'welder', 'sentinel', 'marshal', 'security_watcher', 'bulwark', 'tick', 'shrike', 'bandit',
    'brigand', 'highwayman', 'poacher', 'hedge_mage', 'levy', 'swordsman', 'spearman', 'archer', 'knight', 'deer', 'rabbit', 'squirrel', 'crow',
    'cow', 'sheep', 'goat', 'pig', 'chicken', 'horse', 'dog', 'fox', 'wolf', 'beyond_crawler', 'beyond_watcher', 'maw', 'whisperer', 'skitterer',
    'tendril', 'beyond_stalker', 'shrieker', 'many_limbed_horror', 'beyond_lost'];
  try {
    start();
    ok('test level has the bestiary pen', rk === 'ai_pen' && !!ROOMS.ai_pen, rk);

    // 1. every Book One roster file loads, runs and draws (placeholder looks) without errors
    { const bad = [];
      for (const k of NEW) { try { const e = fresh(k, 600, 260); put(700, 260); for (let i = 0; i < 90; i++) { hitstop = 0; updAI(e, DT); } t += 1; drawAI(e); e.hp = 0; killEnemy(e); for (let i = 0; i < 30; i++) updAI(e, DT); drawAI(e); }
        catch (err) { bad.push(k + ': ' + err.message); } }
      ok('42 roster enemies exist with an ai block', NEW.every(k => ENEMIES[k] && aiDef(k)), NEW.filter(k => !aiDef(k)));
      ok('each runs 1.5 s, dies and draws without throwing', !bad.length, bad.slice(0, 6)); }

    // 2. ambient encounter: the room fills without combat, a lock or S.enc
    { clear(); start('evan'); const tr = room.triggers.find(t => t.id === 'pen_populate'); put(jx(tr.area.x + 70), jz(tr.area.y + 75)); tick(2);
      const wild = room.enemies.filter(e => ['deer', 'rabbit', 'sheep'].includes(e.k));
      ok('ambient encounters populate the room', room.enemies.length >= 12 && wild.length === 3, room.enemies.map(e => e.k));
      ok('ambient: no S.enc, no exit lock, no combat state', !S.enc && !exitLocked(room.exits[0]) && !S.inCombat, [!!S.enc, S.inCombat]);
      ok('prey start neutral and grazing', wild.every(e => e.disp === 'neutral' && !e.aggro), wild.map(e => [e.k, e.disp, e.st]));
      const mk = room.triggers.find(t => t.id === 'pen_play_alex'); put(jx(mk.area.x + 15), jz(mk.area.y + 18)); tick(2);
      ok('pen marker hands control to Alex (lead effect)', HERO === 'alex', HERO); }

    // 3. prey: provocation -> afraid -> flees off the edge and leaves (no kill, no reward)
    { const d = fresh('deer', 600, 260); put(560, 260);
      ok('deer is neutral and never aggroes when close', (tick(30), d.disp === 'neutral' && !d.aggro && !hostileHere()), [d.disp, d.aggro]);
      aiHurt(d, 1);
      ok('hurt deer turns afraid and runs (flee state)', d.disp === 'afraid' && d.st === 'flee' && !d.aggro, [d.disp, d.st]);
      const x0 = d.x; tick(10);
      ok('it runs away from the hero', d.x > x0, [x0, d.x]);
      ok('it leaves the room past the edge (gone, not killed)', until(() => d.gone, 900) && !d.killCredited, [d.x, d.gone]);
      const d2 = fresh('deer', 600, 260); put(520, 260); p.vx = 260; aiDispUpdate(d2);
      ok('a running hero close by startles it', d2.disp === 'afraid', d2.disp);
      const d3 = fresh('deer', 600, 260, { disposition: { rules: { startled: null } } }); put(560, 260); p.vx = 260; aiDispUpdate(d3); p.vx = 0;
      ok('story-kill patch: no startle (holds for the shot)', d3.disp === 'neutral', d3.disp);
      d3.hp = 0; killEnemy(d3); for (let i = 0; i < 300; i++) updAI(d3, DT);
      ok('deer collapses and keeps a dead pose (collapse + keep_wreck)', ENEMIES.deer.render.death === 'collapse' && ENEMIES.deer.render.keep_wreck && d3.dead && !d3.gone, [d3.dead, d3.gone]); }

    // 4. livestock scatter inside the room and settle
    { const s = fresh('sheep', 600, 260); put(560, 260); aiHurt(s, 1);
      ok('hit sheep scatters but never leaves', s.st === 'scatter' && (tick(200), !s.gone && s.x < room.w + 1), [s.st, s.x]);
      ok('it settles again (neutral) once things calm down', until(() => s.disp === 'neutral', 400), s.disp); }

    // 5. canid affinity: trusts Alex, ordinary instinct for others, flees (never retaliates) if Alex attacks, flees at half HP
    { hero('alex'); const w = fresh('wolf', 600, 260); put(560, 260); tick(60);
      ok('Alex: wolf is friendly, never aggro, no attack', w.disp === 'friendly' && !w.aggro && !w.ph && !hostileHere(), [w.disp, w.aggro, w.ph]);
      hero('evan'); tick(2);
      ok('Evan controlled: the same wolf follows its instinct (hostile, aggro)', w.disp === 'hostile' && w.aggro, [w.disp, w.aggro]);
      hero('alex'); tick(2);
      ok('back to Alex: friendly again', w.disp === 'friendly' && !w.aggro, w.disp);
      aiHurt(w, 1); let attacked = false; for (let i = 0; i < 240; i++) { tick(1); if (w.ph) attacked = true; }
      ok('Alex hits it: afraid and running, never attacks', w.disp === 'afraid' && !attacked && (w.st === 'flee' || w.gone), [w.disp, w.st, attacked]);
      hero('evan'); const w2 = fresh('wolf', 600, 260); put(560, 260); tick(2); w2.hp = w2.max * 0.45; aiHurt(w2, 1);
      ok('any canid flees at half health (Evan fight)', w2.disp === 'afraid' && w2.st === 'flee', [w2.disp, w2.st]);
      hero('alex'); const dg = fresh('dog', 600, 260); put(560, 260); dg.v.follower = 1; aiGoto(dg, 'greet'); tick(40);
      ok('a following dog trails Alex', dg.st === 'follow_alex', dg.st);
      put(900, 300); const before = Math.hypot(dg.x - p.x, dg.z - p.z); tick(90);
      ok('...and keeps up when he moves', Math.hypot(dg.x - p.x, dg.z - p.z) < before - 60, [before, Math.hypot(dg.x - p.x, dg.z - p.z)]);
      ok('mechanical Hounds and other enemies do not get the rule', !(aiDef('sentinel').disposition) && !aiDef('beyond_crawler').disposition.rules.trusts_alex, null); }

    // 6. Beyond: ignores warlocks, hunts others, fights back when a warlock attacks
    { hero('evan'); const c = fresh('beyond_crawler', 600, 260); put(560, 260); tick(30);
      ok('crawler ignores Evan (warlock_kin -> neutral)', c.disp === 'neutral' && !c.aggro && !c.ph, [c.disp, c.aggro]);
      hero('sophetia'); tick(2);
      ok('crawler hunts Sophetia (hostile)', c.disp === 'hostile' && c.aggro, [c.disp, c.aggro]);
      hero('evan'); tick(2); aiHurt(c, 1);
      ok('attacked by Evan it fights back (provoked)', c.disp === 'hostile' && c.provokedBy === 'evan', [c.disp, c.provokedBy]);
      const c2 = fresh('beyond_crawler', 600, 260, { disposition: { rules: { warlock_kin: null } } }); tick(2);
      ok('rare exception: spawn patch removes the kinship rule', c2.disp === 'hostile', c2.disp);
      const sc = sanityChange, calls = []; sanityChange = (id, a, k) => { const r = sc(id, a, k); if (a < 0 && k === 'external') calls.push([id, r]); return r; };
      try { const wt = fresh('beyond_watcher', 600, 260); put(620, 260); hero('evan'); CH().sanity = 80; tick(150);
        ok('a neutral Watcher still presses on a warlock\'s Sanity by watching', wt.disp === 'neutral' && calls.some(([id, r]) => id === 'evan' && r < 0), calls.slice(0, 4));
        calls.length = 0; hero('sophetia'); tick(150);
        ok('non-warlocks lose no Sanity (the effect does nothing for them)', calls.every(([id, r]) => r === 0), calls.slice(0, 4)); }
      finally { sanityChange = sc; }
      hero('evan'); const wh = fresh('whisperer', 600, 260); put(640, 260); fixRand(0.0); tick(5); fixRand(0.999);
      ok('Whisperer speaks the approved line to Evan', wh.say && wh.say.s === 'You could paint the world better.', wh.say); }

    // 7. Imperial faction: stands down for Sophetia, fights the fugitives
    { hero('sophetia'); const l = fresh('levy', 600, 260); put(560, 260); tick(30);
      ok('levy stands easy for Sophetia', l.disp === 'neutral' && !l.aggro && l.st === 'stand_easy', [l.disp, l.st]);
      hero('evan'); tick(2);
      ok('...and fights Evan', l.disp === 'hostile' && l.aggro, l.disp);
      hero('sophetia'); const l2 = fresh('levy', 600, 260); put(560, 260); aiHurt(l2, 1);
      ok('Sophetia attacking it makes it hostile', l2.disp === 'hostile' && l2.aggro, l2.disp); }

    // 8. guard: frontal hits lose most damage, flanks don't, the guard breaks
    { hero('evan'); const s = fresh('sentinel', 600, 260); put(560, 260); s.face = -1; tick(1); aiGoto(s, 'hold_guard'); s.t = 99; for (const k in s.ai.attacks) s.cds[k] = 99; s.rcd = {}; for (let i = 0; i < 9; i++) s.rcd[i] = 99;
      ok('sentinel guards in hold_guard', aiGuarding(s), [s.st, s.ph]);
      const front = aiGuardDmg(s, 100, p.x, 'physical');
      ok('front hit loses 75% (reduce 0.75)', front === 25, front);
      const back = aiGuardDmg(s, 100, s.x + 40, 'physical');
      ok('flanking hit goes through in full', back === 100, back);
      const art = aiGuardDmg(s, 100, p.x, 'eldritch');
      ok('Arts (eldritch) bypass a physical guard', art === 100, art);
      for (let i = 0; i < 3; i++) aiGuardDmg(s, 100, p.x, 'physical');
      ok('fourth guarded hit breaks the guard (guard_broken, open)', s.st === 'guard_broken' && !aiGuarding(s), [s.st]);
      const hp0 = s.hp; p.atk = null; s.face = -1; aiGoto(s, 'hold_guard'); s.t = 99; s.guardHits = 0;
      const sh = { multiplier: 1, damage_type: 'physical' }; const d = artDamage(s, sh);
      ok('combat path applies the guard (artDamage)', d > 0 && d < dmgCalc(STAT.atk * vsMult(s), 1, enemyStats(s).armor, STAT.pierce), [d]); }

    // 9. vanish and emerge: untargetable while hidden, a visible cue first, then it rises behind the hero
    { const st = fresh('beyond_stalker', 600, 260); hero('sophetia'); put(500, 260); p.face = 1; tick(2); aiHide(st);
      ok('hidden: invulnerable and not a strike target', st.hidden && strikeTargets(st.x - 20, st.z, 0, 1, { reach: 400, depth: 400 }).indexOf(st) < 0, [st.hidden, st.invuln]);
      aiEmerge(st, { at: 'behind_player', warn: 0.7 });
      ok('emerge shows a cue for its warning time before it appears', st.emerge && st.hidden && (tick(20), st.hidden), [st.emerge && st.emerge.t]);
      tick(30);
      ok('then it appears behind the hero, hittable', !st.hidden && st.invuln === 0 && st.x < p.x, [st.hidden, st.x, p.x]);
      let drawn = true; try { drawAI(st); } catch (e) { drawn = false; }
      ok('draws after emerging', drawn); }

    // 10. Tick: flies at the hero, warns, bursts and is gone; destroyed early = no burst
    { hero('evan'); const tk = fresh('tick', 700, 260); put(600, 260); const hp0 = p.hp; p.inv = 0;
      ok('Tick warns (tell) before bursting', until(() => tk.ph === 'tell', 300), tk.st);
      until(() => tk.dead, 120);
      ok('it bursts: hero hurt, Tick destroyed', tk.dead && p.hp < hp0, [tk.dead, hp0, p.hp]); }

    // 11. defeat looks and validator vocabulary
    { const looks = { beyond_crawler: 'disperse', sentinel: 'shutdown', deer: 'collapse' };
      ok('defeat looks set: disperse (Beyond), shutdown (constructs), collapse (deer)', Object.entries(looks).every(([k, v]) => ENEMIES[k].render.death === v), null);
      ok('Lost never die: non-lethal defeat', !!ENEMIES.beyond_lost.defeat && (() => { const l = fresh('beyond_lost', 600, 260); l.hp = 0; killEnemy(l); return l.yielded && !l.killCredited; })(), null);
      ok('existing enemies unchanged: no disposition on street_thug, guardian, gunner (always hostile)', ['street_thug', 'guardian', 'construct_gunner'].every(k => !aiDef(k) || !aiDef(k).disposition), null); }
  } catch (err) {
    ok('probe ran without throwing', false, String(err && err.stack || err));
  } finally { Math.random = R0; }
  return { checks };
})()
