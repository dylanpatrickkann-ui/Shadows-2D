// Gamepad probes (design/rules/gamepad.md). Evaluated inside the engine's block scope (see harness.py).
// navigator.getGamepads is replaced by a fake standard-mapping pad for the duration of the probe.
(() => {
  const checks = [];
  const ok = (name, cond, got) => checks.push({ name, ok: !!cond, got: cond ? undefined : got });
  const DT = 1 / 60;
  const realGet = navigator.getGamepads;
  let pads = [];
  Object.defineProperty(navigator, 'getGamepads', { value: () => pads, configurable: true });
  const rumbles = [];
  const mk = id => ({ id, connected: true, mapping: 'standard', axes: [0, 0, 0, 0],
    buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })),
    vibrationActuator: { playEffect: (k, o) => { rumbles.push([k, o]); return Promise.resolve(); } } });
  const pad = mk('Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b13)');
  const btn = (i, d) => { pad.buttons[i] = { pressed: d, value: d ? 1 : 0 }; };
  const frame = () => { padPoll(); step(DT); pressed = {}; };
  const tapBtn = i => { btn(i, true); frame(); btn(i, false); frame(); };
  const tapBtnNR = i => { btn(i, true); padPoll(); btn(i, false); padPoll(); };
  const start = (lvl, hero) => { HERO = hero; begin(lvl); keys = {}; pressed = {}; toast.t = 0; banner = 0; fade = 0; bcur = null; bq = []; dlg = []; };
  try {
    // 1. no pad
    pads = []; padPoll();
    ok('no controller: pad stays off', !PAD.on, PAD.on);

    // 2. connect, stick moves the hero
    start('errand', 'evan');
    pads = [pad]; padPoll();
    ok('a standard pad is picked up', PAD.on && PAD.style === 'xbox', [PAD.on, PAD.style]);
    const x0 = p.x;
    pad.axes[0] = 0.9; for (let i = 0; i < 30; i++) frame();
    ok('left stick right holds "right" and moves the hero', keys.right && p.x > x0 + 20, [keys.right, x0, p.x]);
    ok('stick input switches hints to pad glyphs', PAD.mode === 'pad' && kp('E', G(0)) === 'A', [PAD.mode, kp('E', G(0))]);
    pad.axes[0] = 0; frame();
    ok('releasing the stick releases "right"', !keys.right, keys.right);
    pad.axes[0] = 0.2; padPoll();
    ok('stick inside the dead zone does nothing', !keys.right && !keys.left, [keys.right, keys.left]);
    pad.axes[0] = 0; padPoll();

    // 3. stick flicks never double-tap dash; d-pad double tap does
    p.dash = null;
    for (const v of [0.9, 0, 0.9]) { pad.axes[0] = v; padPoll(); step(DT); }
    ok('two quick stick flicks do not dash', !p.dash, p.dash);
    pad.axes[0] = 0; frame(); for (let i = 0; i < 40; i++) frame();
    p.dash = null;
    btn(15, true); padPoll(); step(DT); btn(15, false); padPoll(); step(DT); btn(15, true); padPoll();
    ok('d-pad double tap dashes like the keys', !!p.dash, [p.dash, lastTap]);
    btn(15, false); frame(); for (let i = 0; i < 40; i++) frame();

    // 4. buttons → actions
    btn(0, true); padPoll();
    ok('A away from anything to use binds jump', PAD.bound[0] === 'jump' && keys.jump, [PAD.bound[0], keys.jump]);
    step(DT); btn(0, false); frame(); for (let i = 0; i < 60; i++) frame();
    btn(5, true); btn(2, true); padPoll();
    ok('RB + X binds Art slot 3', PAD.bound[2] === 'art3', PAD.bound[2]);
    btn(5, false); btn(2, false); frame();
    btn(2, true); padPoll();
    ok('X alone binds attack', PAD.bound[2] === 'attack', PAD.bound[2]);
    btn(2, false); frame(); for (let i = 0; i < 60; i++) frame();

    // 5. menu: Start opens, B closes, a held button never re-fires in the new context
    tapBtn(9);
    ok('Start opens the menu', S.invOpen, S.invOpen);
    const tab0 = MENU.tab; tapBtn(15);
    ok('d-pad right changes menu tab', MENU.tab !== tab0, [tab0, MENU.tab]);
    tapBtn(1);
    ok('B closes the menu', !S.invOpen, S.invOpen);
    btn(1, true); frame(); tapBtn(9);
    ok('B held from the world (dash) does not close a menu opened over it', S.invOpen && PAD.bound[1] === 'dash', [S.invOpen, PAD.bound[1]]);
    btn(1, false); frame(); tapBtn(1);
    ok('a fresh B press then closes it', !S.invOpen, S.invOpen);

    // 6. A interacts when there is something to use
    const npc = npcsHere()[0] || null;
    if (npc) {
      p.x = npc.x + 20; p.z = npc.z; p.y = 0; frame();
      if (padCanUse()) { btn(0, true); padPoll(); ok('A next to someone binds use', PAD.bound[0] === 'use', PAD.bound[0]); btn(0, false); padPoll(); }
    }
    dlg = []; S.talkNpc = null;

    // 7. glyph styles, keyboard hand-back, rumble
    ok('PlayStation pads get PlayStation glyphs', padStyle('DualSense Wireless Controller (Vendor: 054c Product: 0ce6)') === 'ps' && padStyle('Wireless Controller (STANDARD GAMEPAD)') === 'ps');
    ok('Nintendo pads get Nintendo glyphs', padStyle('Pro Controller (Vendor: 057e Product: 2009)') === 'nin');
    dispatchEvent(new KeyboardEvent('keydown', { code: 'F13' }));
    ok('a key press hands hints back to the keyboard', PAD.mode === 'kb' && kp('E', G(0)) === 'E', PAD.mode);
    PAD.mode = 'pad'; padRumble(.5, 100);
    ok('rumble plays on the active pad', rumbles.length === 1 && rumbles[0][0] === 'dual-rumble', rumbles);
    PAD.mode = 'kb'; padRumble(.5, 100);
    ok('no rumble while the keyboard is in use', rumbles.length === 1, rumbles.length);

    // 8. disconnect releases everything
    pad.axes[0] = 0.9; frame(); pads = []; padPoll();
    ok('unplugging releases held directions', !PAD.on && !keys.right, [PAD.on, keys.right]);

    // 9. title screen navigation
    running = false;
    const st = document.getElementById('start'); const wasHidden = st.hidden; st.hidden = false;
    pads = [pad]; pad.axes[0] = 0; PAD.raw = []; padPoll();
    document.querySelectorAll('.padfocus').forEach(b => b.classList.remove('padfocus'));
    tapBtnNR(13); const f1 = document.querySelector('#start .padfocus');
    tapBtnNR(13); const f2 = document.querySelector('#start .padfocus');
    ok('d-pad highlights then moves between title buttons', f1 && f2 && f1 !== f2, [f1 && f1.id, f2 && f2.id]);
    let clicked = null; const h = e => { clicked = e.target.id; e.stopImmediatePropagation(); };
    f2.addEventListener('click', h, { capture: true, once: true });
    const oc = f2.onclick; f2.onclick = null;
    tapBtnNR(0);
    f2.onclick = oc;
    ok('A presses the highlighted title button', clicked === f2.id, clicked);
    f2.classList.remove('padfocus'); st.hidden = wasHidden;
  } catch (e) {
    checks.push({ name: 'probe crashed', ok: false, got: String(e && e.stack || e) });
  } finally {
    pads = []; padPoll(); PAD.mode = 'kb';
    delete navigator.getGamepads; if (navigator.getGamepads !== realGet) Object.defineProperty(navigator, 'getGamepads', { value: realGet, configurable: true });
  }
  return { checks };
})()
