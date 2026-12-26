/* Sophetia's light magic, drawn as vectors (design/rules/act2-systems.md "Light rendering"). No image files: every shape is
 * computed from geometry and time, so it stays sharp at any render scale. White light with a faint warm edge; gold is the
 * Chain's colour and never appears here. Geometry functions are pure (tests/act2); draw functions take a 2D context. */
const LightMagic = (() => {
  'use strict';
  const CORE = '#ffffff', EDGE = '#f3ecd8', DEEP = 'rgba(214,226,255,';
  const TAU = Math.PI * 2;
  // points of a regular star polygon {n/k}
  const star = (n, k, r, a0 = -Math.PI / 2) => Array.from({ length: n }, (_, i) => { const a = a0 + (i * k % n) / n * TAU; return [Math.cos(a) * r, Math.sin(a) * r]; });
  // a rune: short strokes on a 3x3 grid chosen by an integer seed (abstract marks, not a story alphabet)
  function rune(seed, s) { const P = [[-1, -1], [0, -1], [1, -1], [-1, 0], [0, 0], [1, 0], [-1, 1], [0, 1], [1, 1]], out = []; let q = (seed * 2654435761) >>> 0;
    let a = q % 9; for (let i = 0; i < 4; i++) { q = (q * 1103515245 + 12345) >>> 0; const b = (a + 1 + (q >>> 8) % 8) % 9; out.push([P[a][0] * s, P[a][1] * s, P[b][0] * s, P[b][1] * s]); a = b; } return out; }
  // a beam tapers in from the hand and flares at the end: outline polygon of half-width w along (x0,y0)-(x1,y1)
  function beamOutline(x0, y0, x1, y1, w, n = 10) { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, up = [], dn = [];
    for (let i = 0; i <= n; i++) { const u = i / n, h = w * (u < .12 ? .35 + u / .12 * .65 : 1) * (1 + .12 * Math.sin(u * 14)); up.push([x0 + dx * u + nx * h, y0 + dy * u + ny * h]); dn.unshift([x0 + dx * u - nx * h, y0 + dy * u - ny * h]); } return up.concat(dn); }
  // where light goes between beads: consecutive segments, nearest first, each bead once
  function beadPath(beads) { const L = beads.slice(), out = []; let c = L.shift(); while (c) { out.push(c); if (!L.length) break; let k = 0; for (let i = 1; i < L.length; i++) if (Math.hypot(L[i].x - c.x, L[i].z - c.z) < Math.hypot(L[k].x - c.x, L[k].z - c.z)) k = i; c = L.splice(k, 1)[0]; } return out; }
  const poly = (c, pts) => { c.beginPath(); pts.forEach((q, i) => c[i ? 'lineTo' : 'moveTo'](q[0], q[1])); c.closePath(); };
  function glow(c, x, y, r, a) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(255,255,255,' + a + ')'); g.addColorStop(.35, DEEP + a * .5 + ')'); g.addColorStop(1, DEEP + '0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  // ring of runes on the floor (squash = perspective)
  function ring(c, x, y, r, squash, t, a, n = 10) { c.save(); c.translate(x, y); c.scale(1, squash); c.globalAlpha = a; c.strokeStyle = CORE; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke(); c.lineWidth = 1; c.strokeStyle = EDGE; c.beginPath(); c.arc(0, 0, r * .84, 0, TAU); c.stroke();
    c.save(); c.rotate(t * .15); c.globalAlpha = a * .5; poly(c, star(8, 3, r * .84)); c.stroke(); c.restore();
    c.rotate(-t * .2); c.globalAlpha = a; c.lineWidth = 1.6; for (let i = 0; i < n; i++) { c.save(); c.rotate(i / n * TAU); c.translate(r * .92, 0); c.rotate(Math.PI / 2); for (const s of rune(i + 3, r * .035 + 1.5)) { c.beginPath(); c.moveTo(s[0], s[1]); c.lineTo(s[2], s[3]); c.stroke(); } c.restore(); } c.restore(); }
  function bolt(c, x, y, vx, vy, r, t) { const L = Math.hypot(vx, vy) || 1, ux = vx / L, uy = vy / L; c.save(); c.globalCompositeOperation = 'lighter'; glow(c, x, y, r * 3, .55); c.globalAlpha = .8; c.fillStyle = EDGE; poly(c, [[x + ux * r * 1.6, y + uy * r * 1.6], [x - uy * r * .6, y + ux * r * .6], [x - ux * r * 4.5, y - uy * r * 4.5], [x + uy * r * .6, y - ux * r * .6]]); c.fill(); c.globalAlpha = 1; c.fillStyle = CORE; c.translate(x, y); c.rotate(t * 6); poly(c, star(4, 1, r * .75)); c.fill(); c.restore(); }
  function beam(c, x0, y0, x1, y1, w, a, t) { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = a * .35; c.fillStyle = 'rgb(214,226,255)'; poly(c, beamOutline(x0, y0, x1, y1, w)); c.fill(); c.globalAlpha = a; c.fillStyle = CORE; poly(c, beamOutline(x0, y0, x1, y1, w * .32)); c.fill();
    c.strokeStyle = EDGE; c.lineWidth = 1; c.globalAlpha = a * .7; for (let k = 0; k < 2; k++) { c.beginPath(); for (let i = 0; i <= 24; i++) { const u = i / 24, h = Math.sin(u * 18 - t * 22 + k * Math.PI) * w * .7; c[i ? 'lineTo' : 'moveTo'](x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + h); } c.stroke(); }
    glow(c, x0, y0, w * 2.2, a * .7); glow(c, x1, y1, w * 2.8, a * .8); c.restore(); }
  function shield(c, x, y, f, t) { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = .12 + .16 * f; c.fillStyle = CORE; c.beginPath(); c.ellipse(x, y, 28, 48, 0, 0, TAU); c.fill(); c.globalAlpha = .4 + .5 * f; c.strokeStyle = CORE; c.lineWidth = 1.8; c.stroke(); c.lineWidth = 1; c.strokeStyle = EDGE; for (let i = -2; i <= 2; i++) { const h = 48 * Math.sqrt(1 - (i / 3) ** 2); c.beginPath(); c.ellipse(x + Math.sin(t * .8) * 2, y + i * 16, 28 * Math.sqrt(Math.max(0, 1 - (i * 16 / 48) ** 2)), 4, 0, 0, TAU); c.stroke(); } c.restore(); }
  function mirror(c, x, y, face, left, t) { c.save(); c.globalCompositeOperation = 'lighter'; c.translate(x + face * 24, y); c.scale(face * .35, 1); c.globalAlpha = .35; c.fillStyle = CORE; poly(c, star(6, 1, 40)); c.fill(); c.globalAlpha = .95; c.strokeStyle = CORE; c.lineWidth = 2; c.stroke(); c.rotate(t); c.globalAlpha = .6; poly(c, star(6, 2, 30)); c.stroke(); c.restore(); c.save(); c.fillStyle = CORE; for (let i = 0; i < left; i++) { c.beginPath(); c.arc(x + face * 24 - 8 + i * 6, y - 48, 1.8, 0, TAU); c.fill(); } c.restore(); }
  function web(c, beads, Y, a, t) { c.save(); c.globalCompositeOperation = 'lighter'; c.lineWidth = 1.2; c.strokeStyle = EDGE; c.globalAlpha = a * .45; for (let i = 0; i < beads.length; i++) for (let j = i + 1; j < beads.length; j++) { c.beginPath(); c.moveTo(beads[i].x, Y(beads[i].z)); c.lineTo(beads[j].x, Y(beads[j].z)); c.stroke(); }
    const P = beadPath(beads); if (P.length > 1) { const n = P.length, u = (t * 3) % n, i = Math.floor(u), A = P[i], B = P[(i + 1) % n], k = u - i; beam(c, A.x, Y(A.z), A.x + (B.x - A.x) * k, Y(A.z) + (Y(B.z) - Y(A.z)) * k, 3, a, t); }
    for (const b of beads) { glow(c, b.x, Y(b.z), 11, a * .8); c.globalAlpha = a; c.fillStyle = CORE; c.save(); c.translate(b.x, Y(b.z)); c.rotate(t * 2); poly(c, star(4, 1, 4.5)); c.fill(); c.restore(); } c.restore(); }
  // the scrying bowl: rings settle, then a thin light leans toward the bearing; confidence sets how much it wavers
  function bowl(c, x, y, r, t, u, dir, conf) { c.save(); c.fillStyle = '#10141f'; c.beginPath(); c.ellipse(x, y, r, r * .42, 0, 0, TAU); c.fill(); c.strokeStyle = '#8a8270'; c.lineWidth = 6; c.stroke(); c.beginPath(); c.ellipse(x, y, r - 4, r * .42 - 4, 0, 0, TAU); c.clip(); c.globalCompositeOperation = 'lighter'; c.strokeStyle = CORE;
    for (let i = 0; i < 5; i++) { const q = ((t * .35 + i / 5) % 1); c.globalAlpha = (1 - q) * .35 * (1.2 - u); c.lineWidth = 1.5; c.beginPath(); c.ellipse(x, y, r * q, r * .42 * q, 0, 0, TAU); c.stroke(); }
    const s = dir === 'left' ? -1 : dir === 'right' ? 1 : 0, wob = Math.sin(t * 5) * (1 - conf) * 26 + Math.sin(t * 2.1) * (1 - conf) * 14; if (s && u > .3) { const a = (u - .3) / .7; beam(c, x, y, x + s * r * .78 * a, y + wob * .4, 3 + conf * 3, a * (.4 + .6 * conf), t); } else glow(c, x, y, 26, .4); c.restore(); }
  return { star, rune, beamOutline, beadPath, ring, bolt, beam, shield, mirror, web, bowl, glow };
})();
if (typeof module !== 'undefined') module.exports = LightMagic;
