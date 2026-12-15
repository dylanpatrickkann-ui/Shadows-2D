// Synchronous cost of each ctx.drawImage, grouped by source image and caller, in the heaviest rooms.
(() => {
  const own = ctx.drawImage, ownR = ctx.restore, acc = {}, dt = 1 / 60; let on = false;
  ctx.restore = function () { if (!on) return ownR.call(ctx); const t0 = performance.now(); ownR.call(ctx); const d = performance.now() - t0; const fn = (new Error().stack.split('\n')[2] || '').trim().split(' ')[1]; const k = 'restore @' + fn; const e = acc[k] || (acc[k] = {ms: 0, n: 0}); e.ms += d; e.n++; };
  ctx.drawImage = function (img, ...a) { if (!on) return own(img, ...a); const t0 = performance.now(); const r = own(img, ...a); const d = performance.now() - t0;
    const fn = (new Error().stack.split('\n')[2] || '').trim().split(' ')[1];
    const src = img.src ? img.src.split('/').slice(-1)[0] : (img.constructor.name + ' ' + img.width + 'x' + img.height + (img.res ? ' res' + img.res : ''));
    const k = src + ' @' + fn + ' [' + a.length + ']'; const e = acc[k] || (acc[k] = {ms: 0, n: 0}); e.ms += d; e.n++; return r; };
  const out = {};
  const cases = (window.S2D_DI_CASES || [['errand', 'steamworks_train', null], ['errand', 'steamworks_train', 'steamworks_skyrail'], ['party', '2,-1', null], ['party', '2,-1', 'prologue_rooftop_sit'], ['opening', 'op_project', 'cine_op_project']]);
  for (const [lvl, room_, cine] of cases) {
    begin(lvl); dlg = []; if (S.run) scriptCleanup(); enter(room_); dlg = []; for (let i = 0; i < 3; i++) step(dt);
    if (cine) { if (S.run) scriptCleanup(); S.cineQ = null; if (!S.cine) startCine(cine); for (let i = 0; i < 90 && S.cine; i++) { if (dlg.length && !S.cine.block) pressed = dlg[0].ch ? {pick: 0} : {use: 1}; step(dt); } }
    draw(); for (const k in acc) delete acc[k]; on = true; const N = 30; for (let i = 0; i < N; i++) { step(dt); draw(); } on = false;
    const r = {zoom: V.zoom, cam_moving: !!(S.cine && S.cine.cam && S.cine.cam.t < S.cine.cam.d)}; for (const [k, v] of Object.entries(acc).sort((a, b) => b[1].ms - a[1].ms).slice(0, 8)) r[k] = {ms_per_frame: +(v.ms / N).toFixed(2), calls_per_frame: +(v.n / N).toFixed(1)};
    out[room_ + (cine ? ' ' + cine : '')] = r;
  }
  ctx.drawImage = own; delete ctx.restore; return out;
})()
