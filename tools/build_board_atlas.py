#!/usr/bin/env python3
"""Cut approved handoff boards into runtime atlases from one reviewed manifest (2026-12-04 Haven / Steamworks handoffs).

    python tools/build_board_atlas.py build   art/requests/<id>.board_atlas.json [--check]
    python tools/build_board_atlas.py propose art/requests/<id>.board_atlas.json   # crop proposals + overlays (review aid)

Manifest (shadows2d.board_atlas/1)
  "sources": {key: {"path", "sha256", "matte", "ramp", "grid": [cols, rows]}}   boards are immutable (hash checked)
      matte  "backdrop" RGB board on a baked light checkerboard / near-white (or "dark": true, near-black) backdrop:
                        flat backdrop regions (border-connected and large enclosed holes) removed, soft unmixed rim
         "magenta"  soft key of a flat magenta backing (alpha from the magenta excess, backing unmixed, despill)
             "alpha"    RGBA board: stored alpha remapped by "ramp" [lo, hi] (drops background haze, keeps soft edges);
                        optional "alpha_from": {"path", "sha256", "offset"} takes the edges of a pixel-aligned earlier board
             "white_fx" RGB board on a baked near-white backdrop (no real alpha): emissive art (fire, sparks, Aether) is
                        unmixed from white; with "steam": true the region is filled and feathered so pale steam keeps
                        its body instead of turning hollow
  "casts": [ uniform-cell character atlases, loaded like the illustrated cast (density "res", logical cell w x h, feet
             anchor at "anchor" in logical px; mirrored frames stay centred because ax = cell width / 2)
      {"id", "atlas", "meta_id", "cell": [w, h], "anchor": [ax, ay], "density", "cols", "lazy_levels", "notes",
       "characters": {char: {"height": logical px of the median "reference" pose, "source_heights": {source: px},
                             "reference": [frame names], "anchor": "base_feet"|"hip"|"bottom_center"|"pair"|"center",
                             "frames": [{"name", "source", "rect", "anchor", "keep", "dx", "lift", "mirror",
                                         "contacts": {what: [[x, y] board px, ...]} -> meta "contacts", logical px from the anchor,
                                         "dropped": {"of": earlier frame, "rect", "erase"}: a thing lying loose in that drawing
                                                    (a weapon let go) stays where it lies while this one is shown}],
                             "anims", "fps", "hold_last", "no_mirror", "occlusion_only", "status", "notes",
                             "left": {frame: left-facing drawing shown instead of the mirrored frame}}}}]
  anims may name another character's drawings of the same sheet as "<char>__<frame>" (the crow every crow uses, and Yarth)
  "kits": [ packed prop atlases (frames {x, y in atlas px; w, h logical; res}) merged into HENV.frames like every kit
      {"id", "atlas", "json", "im", "density", "notes",
       "pieces": [{"id", "source", "rect", "height" | "width" (logical) | "scale_of": piece id | "scale_group",
                   "role", "tags", "keep", "blend", "anchor", "emissive", "anim", "notes"}]}]
Outputs are generated (re-run instead of editing): atlas PNGs, atlas_meta.json entries / kit JSON, and a review library
art/sheets/<library>/ with frames.json (crop boxes, scales, anchors, provenance) and small contact sheets. Full-resolution
crops are NOT written to the repository: they are reproducible from the source board and the rect (repository-size rule,
design/levels/haven_art_2026-12-04/INTEGRATION.md).
"""
import hashlib
import json
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
META_P = ROOT / 'art/atlases/prototype/atlas_meta.json'
PAD = 6          # source px read around a rect so soft edges are not cut
APAD = 4         # transparent atlas px around every packed kit frame (no bleeding under filtering)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------------------- mattes
def matte_magenta(px):
    """Soft magenta key (same model as tools/build_alex_illustrated.py): alpha from the magenta excess min(R,B)-G,
    the backing colour unmixed from partial pixels, residual spill pulled toward neutral. Pink/purple subject colour has
    a small excess and stays opaque; only pixels close to the backing are keyed."""
    px = px[..., :3].astype(np.float32)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    mag = np.minimum(r, b) - g
    hard = (mag > 90) & (r > 150) & (b > 150)
    bg = np.median(px[hard], axis=0) if hard.sum() > 50 else np.array([245., 10., 245.])
    bg_mag = max(120.0, float(min(bg[0], bg[2]) - bg[1]))
    lo = np.where(np.minimum(r, b) > 200, 8.0, 45.0)
    alpha = np.clip((bg_mag - mag) / (bg_mag - lo), 0, 1)
    alpha[mag <= lo] = 1.0
    a = np.maximum(alpha, 1e-3)[..., None]
    rgb = (px - (1 - alpha[..., None]) * bg) / a
    spill = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 8, 0, None) * (alpha < .98)
    rgb[..., 0] -= spill
    rgb[..., 2] -= spill
    alpha[alpha < .06] = 0
    return np.clip(rgb, 0, 255), alpha


def matte_alpha(px, ramp=(40, 200)):
    px = px.astype(np.float32)
    lo, hi = ramp
    alpha = np.clip((px[..., 3] - lo) / (hi - lo), 0, 1)
    rgb = px[..., :3]
    # magenta-tinted fringe some RGBA boards carry from their generator: key it like the magenta boards
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mag = np.minimum(r, b) - g
    alpha = np.where((mag > 90) & (r > 150) & (b > 150), 0, alpha)
    return rgb, alpha


def checker_model(px):
    """Per-pixel backdrop luminance of a baked checkerboard: period, phase and the two tones fitted on the visible
    backdrop (bright, unsaturated, flat). A uniform near-white backdrop comes out as a constant map."""
    g = px[..., :3].astype(np.float32).mean(-1)
    sat = px[..., :3].max(-1).astype(np.float32) - px[..., :3].min(-1)
    bgl = (sat < 12) & (g > 222)
    ys, xs = np.nonzero(bgl)
    if len(ys) < 500:
        return np.full(g.shape, 252.0, np.float32)
    sel = np.random.default_rng(0).choice(len(ys), min(len(ys), 60000), replace=False)
    ys, xs, gv = ys[sel], xs[sel], g[ys[sel], xs[sel]]
    lo, hi = np.percentile(gv, 10), np.percentile(gv, 90)
    best = (np.abs(gv - np.median(gv)).mean(), None)
    if hi - lo > 6:
        for P in range(4, 49):
            for ox in range(0, P, max(1, P // 8)):
                for oy in range(0, P, max(1, P // 8)):
                    par = (((xs + ox) // P) + ((ys + oy) // P)) % 2
                    t0, t1 = np.median(gv[par == 0]), np.median(gv[par == 1])
                    err = np.abs(gv - np.where(par == 0, t0, t1)).mean()
                    if err < best[0]:
                        best = (err, (P, ox, oy, t0, t1))
    H, W = g.shape
    if best[1] is None:
        return np.full(g.shape, float(np.median(gv)), np.float32)
    P, ox, oy, t0, t1 = best[1]
    yy, xx = np.mgrid[0:H, 0:W]
    return np.where((((xx + ox) // P) + ((yy + oy) // P)) % 2 == 0, t0, t1).astype(np.float32)


def matte_white_fx(px, steam=False, checker=False, gain=1.0):
    """Art on a baked near-white backdrop (Steamworks effects board, values 247-255 with faint noise).
    Emissive: for each pixel the smallest alpha that explains it as a colour over white, a = max_c (W - O_c) / W,
    colour unmixed F = W - (W - O) / a. Saturated fire, sparks and Aether cores come out opaque with their own colour;
    their glow falls off to transparent. Steam is pale grey on white, so its interior would vanish under that model:
    the steam region (anything measurably darker than the backdrop, closed and hole-filled) is feathered into a soft
    body alpha (0.82 max) and its own shading kept as colour."""
    W = checker_model(px)[..., None] if checker else 252.0
    px = px[..., :3].astype(np.float32)
    d = np.clip(W - px, 0, None)
    a_em = np.clip(d.max(-1) / (W[..., 0] if checker else W), 0, 1)
    a_em = np.clip((a_em - 0.035) / 0.965, 0, 1)                 # backdrop noise (+-5) is not art
    if steam:
        Wl = W[..., 0] if checker else W
        dark = (Wl - px.mean(-1)) > 9
        reg = ndi.binary_closing(dark, iterations=6)
        reg = ndi.binary_fill_holes(reg)
        reg = ndi.binary_opening(reg, iterations=2)
        body = ndi.gaussian_filter(reg.astype(np.float32), 5) * 0.82
        shade = np.clip((Wl - px.mean(-1)) / 120, 0, 1)
        alpha = np.clip(np.maximum(body * (0.55 + 0.45 * shade) + shade * .35, a_em * 0), 0, 1)
        alpha[~ndi.binary_dilation(reg, iterations=8)] = 0
        rgb = np.clip(px * 0.98, 0, 255)                          # steam keeps its own pale shading
        alpha[alpha < .04] = 0
        return rgb, alpha
    if gain != 1.0:                      # opt-in (Veraken 2026-12-19): denser, paler glow, so it does not turn olive on dark rooms
        a_em = np.clip(a_em * gain, 0, 1)
    a = np.maximum(a_em, 1e-3)[..., None]
    rgb = W - d / a
    a_em[a_em < .03] = 0
    return np.clip(rgb, 0, 255), a_em


def backdrop_holes(px, bg, lum_min=236, sd_max=9.0):
    """Opt-in ("holes": true; Wilderness EDK 2026-12-12): small see-through gaps in foliage on a near-white backdrop that
    the flat-region test misses because they are a few px wide between ink outlines. A gap = a bright (mean >= lum_min),
    neutral (mean saturation < 6.5: cream petals are warmer) component, flat in itself (own std < sd_max), NOT embedded in other bright paint (its
    2 px ring is mostly dark/colour), so white petals, blossom and birch bark keep their highlights."""
    g = px.mean(-1)
    sat = px.max(-1) - px.min(-1)
    cand = (g > 228) & (sat < 18) & ~bg
    lab, n = ndi.label(cand)
    if not n:
        return np.zeros_like(bg)
    idx = range(1, n + 1)
    area = ndi.sum(np.ones_like(g), lab, idx)
    mg, sd, ms = ndi.mean(g, lab, idx), ndi.standard_deviation(g, lab, idx), ndi.mean(sat, lab, idx)
    bright = (g > 228) & ~bg
    ok = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        if not (area[i] >= 4 and mg[i] >= lum_min and sd[i] < sd_max and ms[i] < 6.5):
            continue
        y0, x0 = max(0, sl[0].start - 3), max(0, sl[1].start - 3)
        m = lab[y0:sl[0].stop + 3, x0:sl[1].stop + 3] == i + 1
        ring = ndi.binary_dilation(m, iterations=2) & ~m
        if bright[y0:sl[0].stop + 3, x0:sl[1].stop + 3][ring].mean() < .35:
            ok.append(i + 1)
    return np.isin(lab, ok)


def matte_backdrop(px, dark=False, flat_std=3.0, min_area=300, feather=1.6, light_min=222, holes=False):
    """RGB board on a baked backdrop: a near-white / light-grey checkerboard (most 2026-12-05 boards) or, with dark=True,
    a near-black matte. Background = backdrop-coloured pixels that are locally flat (painted whites carry texture),
    grown from the border AND from enclosed holes large enough to be real gaps (between an arm and the body).
    The boundary is soft: alpha from a short distance feather, colour unmixed from the local backdrop colour, so
    antialiased outlines keep their weight without a white (or black) fringe."""
    px = px[..., :3].astype(np.float32)
    mx, mn = px.max(-1), px.min(-1)
    like = (mx < 26) if dark else ((mx - mn < 14) & (mn > light_min))
    g = px.mean(-1)
    std = np.sqrt(np.clip(ndi.uniform_filter(g * g, 3) - ndi.uniform_filter(g, 3) ** 2, 0, None))
    flat = like & (std < flat_std) | (like & ndi.binary_erosion(like, iterations=1))
    lab, n = ndi.label(like)
    if n:
        area = ndi.sum(np.ones_like(g), lab, range(1, n + 1))
        flatfrac = ndi.mean(flat.astype(np.float32), lab, range(1, n + 1))
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        ok = [i + 1 for i in range(n) if (i + 1 in border and area[i] > 30) or (area[i] >= min_area and flatfrac[i] > .6)]
        bg = np.isin(lab, ok)
        # small enclosed gaps (between curls, fingers, straps): only when flat, the exact backdrop tones seen on the
        # border, and close to the silhouette. Painted whites (eyes, coats, paper) are shaded or off the palette.
        if bg.any():
            tones = np.unique(np.round(g[bg] / 2) * 2)
            cnt = np.array([(np.round(g[bg] / 2) * 2 == t).sum() for t in tones])
            tones = tones[cnt > cnt.sum() * .02]
            near_bg = ndi.distance_transform_edt(~bg) < 70
            mean_g = ndi.mean(g, lab, range(1, n + 1))
            sd_g = ndi.standard_deviation(g, lab, range(1, n + 1))
            com = ndi.labeled_comprehension(near_bg, lab, range(1, n + 1), np.mean, float, 0)
            small = [i + 1 for i in range(n) if i + 1 not in ok and area[i] >= 4 and flatfrac[i] > .7 and sd_g[i] < 4
                     and com[i] > .5 and (np.abs(tones - mean_g[i]).min() if len(tones) else 99) < 4]
            bg |= np.isin(lab, small)
    else:
        bg = np.zeros(like.shape, bool)
    bg = ndi.binary_opening(bg, iterations=1) | (bg & ndi.binary_erosion(bg, iterations=2))
    if holes:
        bg |= backdrop_holes(px, bg)
    dist = ndi.distance_transform_edt(~bg)                      # px from the backdrop, inside the subject
    alpha = np.clip(dist / feather, 0, 1)
    # rim (<= rim px): strand and fringe pixels are a mix of the backdrop and the nearby subject colour; alpha by colour
    # between the local backdrop luminance and the darkest subject luminance nearby (hair against the checker)
    rim = (dist > 0) & (dist <= 3)
    if rim.any() and not dark:
        Bl = g if not bg.any() else g[tuple(ndi.distance_transform_edt(~bg, return_indices=True)[1])]
        S_ = ndi.grey_erosion(np.where(bg, 255, g), size=7)
        ac = np.clip((Bl - g) / np.maximum(Bl - S_, 12), 0, 1)
        alpha = np.where(rim & (g > S_ + 8), np.minimum(alpha, np.maximum(ac, .0)), alpha)
    # local backdrop colour (nearest backdrop pixel) for unmixing the soft rim
    _, (iy, ix) = ndi.distance_transform_edt(~bg, return_indices=True)
    B = px[iy, ix] if bg.any() else np.full_like(px, 0 if dark else 250)
    a = np.maximum(alpha, 1e-3)[..., None]
    rgb = np.where(alpha[..., None] < 1, (px - (1 - a) * B) / a, px)
    alpha[alpha < .05] = 0
    return np.clip(rgb, 0, 255), alpha


def apply_matte(sub, S):
    m = S['matte']
    if m == 'magenta':
        rgb, a = matte_magenta(sub)
        if S.get('keep_violet'):         # opt-in (Imperial Settlement 2026-12-19): violet paint (flowers, dyed cloth, glass) has
            px = sub[..., :3].astype(np.float32)     # more blue than red, the backing does not: keep it opaque in its own colour.
            core = ndi.distance_transform_edt(a > .06) > 1.5     # the antialiased rim next to the backing stays keyed
            v = core & (a > .3) & (px[..., 2] - px[..., 0] > S['keep_violet'])
            rgb, a = np.where(v[..., None], px, rgb), np.where(v, 1.0, a).astype(np.float32)
        if S.get('solid_core'):          # opt-in (Subterranean EDK 2027-01-01): paint as violet as the backing itself (an amethyst geode)
            core = ndi.distance_transform_edt(a > .06) > S['solid_core']     # deeper than n px inside the silhouette nothing is backing
            rgb, a = np.where(core[..., None], sub[..., :3].astype(np.float32), rgb), np.where(core, 1.0, a).astype(np.float32)
        if S.get('despill_edge'):        # opt-in: magenta baked into opaque outline pixels of downscaled boards
            band = (ndi.distance_transform_edt(a > .5) <= S['despill_edge']) & (a > 0)
            ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 6, 0, None) * band
            if S.get('spill_ref'):       # opt-in (Subterranean EDK 2027-01-01): the subject's own colour (cream silk, brown earth) has less
                fr, fg, fb = S['spill_ref']       # blue than green, so a tint of the backing hides below the neutral limit above
                ex = np.clip(rgb[..., 2] - rgb[..., 1] * fb / fg, 0, None) * band
                ex = np.minimum(ex, np.clip(rgb[..., 0] - rgb[..., 1] * min(1.0, fr / fg), 0, None))
            rgb[..., 0] -= ex
            rgb[..., 2] -= ex
        return rgb, a
    if m == 'alpha':
        rgb, a = matte_alpha(sub, tuple(S.get('ramp', (40, 200))))
        if S.get('despill_edge'):        # opt-in (Veraken 2026-12-19): magenta baked into the soft rim of an RGBA board
            rgb = rgb.copy()
            band = (ndi.distance_transform_edt(a > .5) <= S['despill_edge']) & (a > 0)
            ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 6, 0, None) * band
            rgb[..., 0] -= ex
            rgb[..., 2] -= ex
        if S.get('despeckle'):           # opt-in (Imperial EDK 2026-12-12): faint isolated generator speckles on RGBA FX
            n_px, a_max = S['despeckle']    # boards: parts of <= n_px pixels whose peak alpha stays below a_max are dropped
            lab, n = ndi.label(a > 0)
            if n:
                size = ndi.sum(np.ones_like(a), lab, range(1, n + 1))
                peak = ndi.maximum(a, lab, range(1, n + 1))
                drop = np.nonzero((size <= n_px) & (peak * 255 < a_max))[0] + 1
                a = a * ~np.isin(lab, drop)
        return rgb, a
    if m == 'backdrop':
        return matte_backdrop(sub, S.get('dark', False), S.get('flat_std', 3.0), S.get('min_area', 300), S.get('feather', 1.6), S.get('light_min', 222), S.get('holes', False))
    if m == 'white_fx':
        return matte_white_fx(sub, S.get('steam', False), S.get('checker', False), S.get('gain', 1.0))
    if m == 'none':                      # opaque painted plate (panorama): kept whole
        return sub[..., :3].astype(np.float32), np.ones(sub.shape[:2], np.float32)
    raise SystemExit(f'unknown matte {m}')


def grade(rgb, gain):
    """Opt-in "grade": [r, g, b] of a source (Act II boards 2026-12-30): multipliers that bring one board to the colours of the
    character's first board, so a figure drawn on sixteen boards does not change colour from one pose to the next."""
    return np.clip(np.array(rgb, np.float32) * np.array(gain, np.float32), 0, 255)


def isolate(alpha, keep, min_frac=0.002, grow=2):
    """Drop specks. keep='main': the largest connected part (plus nothing else); 'all': every part above min_frac."""
    if keep == 'none':
        return alpha
    solid = alpha > .35
    lab, n = ndi.label(ndi.binary_dilation(solid, iterations=grow) if grow > 0 else solid)
    if n <= 1:
        return alpha
    mass = ndi.sum(alpha, lab, range(1, n + 1))
    ok = {int(np.argmax(mass)) + 1} if keep == 'main' else {i + 1 for i, m in enumerate(mass) if m >= mass.sum() * min_frac}
    return alpha * np.isin(lab, list(ok))


class Board:
    _cache = {}

    def __init__(self, key, S):
        self.key, self.S = key, S
        p = ROOT / S['path']
        if S.get('sha256') and sha(p) != S['sha256']:
            raise SystemExit(f'{p}: SHA-256 mismatch (sources are immutable)')
        with Image.open(p) as im:
            self.px = np.asarray(im.convert('RGBA' if S['matte'] == 'alpha' else 'RGB'))
        if 'alpha_from' in S:                    # edges of another board of the same drawing (its alpha only, never its colour):
            q = S['alpha_from']                  # for a revision whose own alpha carries a painted halo
            if sha(ROOT / q['path']) != q['sha256']:
                raise SystemExit(f"{q['path']}: SHA-256 mismatch (sources are immutable)")
            dx, dy = q.get('offset', (0, 0))
            with Image.open(ROOT / q['path']) as im:
                self.px = np.dstack([self.px[..., :3], np.roll(np.asarray(im.convert('RGBA'))[..., 3], (dy, dx), (0, 1))])
        self.matte = S['matte']
        self.h, self.w = self.px.shape[:2]

    @classmethod
    def get(cls, key, S):
        if key not in cls._cache:
            cls._cache[key] = Board(key, S)
        return cls._cache[key]

    def cut(self, rect, keep='all', erase=(), matte_opts=None):
        x, y, w, h = rect
        x0, y0, x1, y1 = max(0, x - PAD), max(0, y - PAD), min(self.w, x + w + PAD), min(self.h, y + h + PAD)
        sub = self.px[y0:y1, x0:x1].copy()
        rgb, alpha = apply_matte(sub, {**self.S, **matte_opts} if matte_opts else self.S)   # per-piece matte overrides
        for gx, gy, gw, gh in self.S.get('glow_boxes', ()):    # opt-in (Veraken 2026-12-19): emissive art painted into a backdrop
            a0, b0 = max(0, gy - y0), max(0, gx - x0)             # board (board coordinates): unmixed from white inside these boxes
            a1, b1 = max(0, gy + gh - y0), max(0, gx + gw - x0)
            if sub[a0:a1, b0:b1].size:
                r_, a_ = matte_white_fx(sub[a0:a1, b0:b1], gain=1.6)
                rgb = np.array(rgb, np.float32)
                rgb[a0:a1, b0:b1], alpha[a0:a1, b0:b1] = r_, a_
        if self.S.get('grade'):
            rgb = grade(rgb, self.S['grade'])
        # nothing outside the reviewed rect (+PAD) belongs to this frame; a neighbour's limb inside PAD is removed by
        # "keep" or an explicit erase box (board coordinates)
        for ex, ey, ew, eh in erase:
            alpha[max(0, ey - y0):max(0, ey + eh - y0), max(0, ex - x0):max(0, ex + ew - x0)] = 0
        if keep == 'canvas':                     # animation frame: keep the exact reviewed rect (fixed canvas, no jitter)
            bx0, by0, bx1, by1 = x - x0, y - y0, x - x0 + w, y - y0 + h
            rgb = rgb * (alpha[..., None] > 0)
            rgba = np.dstack([rgb, alpha * 255])[by0:by1, bx0:bx1]
            return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA'), [int(x), int(y), int(w), int(h)]
        alpha = isolate(alpha, keep)
        ys, xs = np.nonzero(alpha > 0)
        if not len(ys):
            raise SystemExit(f'{self.key}: empty crop at {rect}')
        bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        rgb = rgb * (alpha[..., None] > 0)
        rgba = np.dstack([rgb, alpha * 255])[by0:by1, bx0:bx1]
        im = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA')
        return im, [int(x0 + bx0), int(y0 + by0), int(bx1 - bx0), int(by1 - by0)]


# ------------------------------------------------------------------------------------------------------- measurement
def body_mask(im):
    a = np.asarray(im)[..., 3] > 128
    lab, n = ndi.label(a)
    if n > 1:
        a = lab == (int(np.argmax(ndi.sum(a, lab, range(1, n + 1)))) + 1)
    return a


def body_height(im):
    ys = np.nonzero(body_mask(im).any(1))[0]
    return float(ys[-1] - ys[0] + 1)


def anchor_of(im, mode):
    """(x, y) in crop px of the point that sits on the actor position."""
    m = body_mask(im)
    ys, xs = np.nonzero(m)
    bottom = float(ys.max() + 1)
    if mode in ('base_feet', 'feet'):
        cut_y = ys.max() - max(2, (ys.max() - ys.min()) * .12)
        return float(xs[ys >= cut_y].mean()), bottom
    if mode in ('hip', 'pair'):
        top, h = ys.min(), ys.max() - ys.min() + 1
        c = []
        for row in m[round(top + h * .50):round(top + h * .60)]:
            r = np.flatnonzero(row)
            if len(r):
                c.append((r.min() + r.max()) / 2)
        return (float(statistics.median(c)) if c else m.shape[1] / 2), bottom
    if mode == 'bottom_center':
        return (xs.min() + xs.max() + 1) / 2, bottom
    if mode == 'center':          # hover constructs: body centroid, bottom of the body
        return float(xs.mean()), bottom
    if mode == 'centroid':        # flying: the body's centre of mass sits on the anchor (bob and tilt stay centred)
        return float(xs.mean()), float(ys.mean())
    raise SystemExit(f'unknown anchor {mode}')


def scale_img(im, s):
    """Premultiplied area resample (soft alpha kept: antialiased edges, glow and smoke survive)."""
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    a = np.asarray(im).astype(np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    filt = Image.BOX if s < 1 else Image.LANCZOS
    ch = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), filt)) for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    rgb = np.dstack([np.where(al > 1e-4, c / np.maximum(al, 1e-4), 0) for c in ch[:3]])
    al[al < 1.5 / 255] = 0
    return Image.fromarray(np.dstack([np.clip(rgb * 255, 0, 255), al * 255]).astype(np.uint8), 'RGBA')


# --------------------------------------------------------------------------------------------------------- building
def build_cast(M, C, check, report):
    D = C['density']
    cw, ch = C['cell']
    ax, ay = C['anchor']
    if abs(ax - cw / 2) > 1e-6:
        raise SystemExit(f"{C['id']}: anchor x must be the cell centre (mirrored frames are flipped around it)")
    CW, CH, AX, AY = round(cw * D), round(ch * D), ax * D, ay * D
    cells, names, chars, frames_rec = [], [], {}, {}
    # "board_heights": {source: logical px}: one scale per board (median of every actor's reference poses on it), so
    # actors drawn together keep their natural size differences (an older resident shorter than a broad one)
    board_scale, char_logical, chars_scales = {}, {}, {}
    for src, Hb in C.get('board_heights', {}).items():
        meds = []
        for cid, A in C['characters'].items():
            refs = [F for F in A['frames'] if F.get('source') == src and F['name'] in A.get('reference', [F['name']])]
            for F in refs:
                im, _ = Board.get(src, M['sources'][src]).cut(F['rect'], F.get('keep', A.get('keep', 'all')), F.get('erase', ()))
                meds.append(body_height(im))
        board_scale[src] = Hb * D / statistics.median(meds)
    for cid, A in C['characters'].items():
        crops, lies = {}, {}
        for F in A['frames']:
            if 'image' in F:                     # a carried-over cell (no new art for that slot), placed below
                continue
            S = M['sources'][F['source']]
            im, box = Board.get(F['source'], S).cut(F['rect'], F.get('keep', A.get('keep', 'all')), F.get('erase', ()))
            if F.get('mirror'):                  # art drawn facing left: stored facing right like every other cell, so
                im = im.transpose(Image.FLIP_LEFT_RIGHT)   # a Director "face: left" shows it as drawn (2026-12-20)
            crops[F['name']] = (im, box, F)
        # one scale per (character, board): the median height of the reference poses on that board -> logical height
        scales = {}
        srcs = sorted({F['source'] for F in A['frames'] if 'image' not in F}, key=lambda q: (q in A.get('match', {}), q))  # deterministic (set order varies per run)
        for src in srcs:                         # primary boards first, matched boards after
            refs = [n for n in A.get('reference', []) if crops[n][2]['source'] == src] or \
                   [F['name'] for F in A['frames'] if F['source'] == src]
            med = statistics.median(body_height(crops[n][0]) for n in refs)
            if src in A.get('source_scales', {}):  # opt-in (Act II boards 2026-12-30): logical px per board px, from the size of the head:
                scales[src] = A['source_scales'][src] * D     # boards of seated, kneeling and lying drawings have no height to go by
            elif src in A.get('match', {}):        # e.g. a walk board: this actor's own height on its idle board x factor
                prim, fac = A['match'][src]
                scales[src] = char_logical[cid, prim] * fac * D / med
            elif A.get('scale_with'):            # share another actor's scale on this board
                scales[src] = chars_scales[A['scale_with']][src]
            elif src in board_scale and 'height' not in A:
                scales[src] = board_scale[src]
            else:
                H = A.get('source_heights', {}).get(src, A['height'])
                scales[src] = H * D / med
            char_logical[cid, src] = med * scales[src] / D
        chars_scales[cid] = scales
        for F in A['frames']:
            if F.get('emit') is False:
                continue
            if 'image' in F:
                # legacy cell kept for a slot the handoff does not redraw: nearest-neighbour to the atlas density, its
                # own feet anchor (cell px) on the shared anchor, so it stands exactly where the old frame stood
                L = Image.open(ROOT / F['image']).convert('RGBA')
                k = F.get('image_scale', D)
                L = L.resize((L.width * k, L.height * k), Image.NEAREST)
                lx, ly = F['image_anchor']
                cell = Image.new('RGBA', (CW, CH))
                cell.alpha_composite(L, (max(0, round(AX - lx * k)), max(0, round(AY - ly * k))))
                nm = F['name'] if C.get('flat') else f"{cid}__{F['name']}"
                cells.append(cell); names.append(nm)
                frames_rec[nm] = dict(source=F['image'], legacy=True, scale=k, notes=F.get('notes', ''))
                continue
            im, box, _ = crops[F['name']]
            s = scales[F['source']] * F.get('scale', 1.0)
            sim = scale_img(im, s)
            mode = F.get('anchor', A.get('anchor', 'base_feet'))
            fx, fy = anchor_of(sim, mode)
            if 'anchor_px' in F:                    # reviewed manual anchor (crop px at source scale)
                fx, fy = F['anchor_px'][0] * s, F['anchor_px'][1] * s
            x = round(AX - fx + F.get('dx', 0) * D)
            y = round(AY - fy - F.get('lift', 0) * D)
            over = [max(0, -x), max(0, -y), max(0, x + sim.width - CW), max(0, y + sim.height - CH)]
            if any(over):
                report.append(f"OVERFLOW {C['id']}:{cid}.{F['name']} by {over} atlas px (cell {CW}x{CH})")
            cell = Image.new('RGBA', (CW, CH))
            cell.alpha_composite(sim, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
            lies[F['name']] = (F['source'], box, s, x, y)
            if 'dropped' in F:                      # opt-in (Imperial irregulars 2026-12-31): see the docstring; approved pixels, moved nowhere
                q = F['dropped']
                k, b0, s0, x0, y0 = lies[q['of']]
                loose, b1 = Board.get(k, M['sources'][k]).cut(q['rect'], 'main', q.get('erase', ()))
                loose = scale_img(loose, s0)
                at = (round(x0 + (b1[0] - b0[0]) * s0), round(y0 + (b1[1] - b0[1]) * s0))
                if min(at) < 0 or at[0] + loose.width > CW or at[1] + loose.height > CH:
                    report.append(f"OVERFLOW {C['id']}:{cid}.{F['name']} dropped piece at {at}")
                cell.alpha_composite(loose, (max(0, at[0]), max(0, at[1])))
            nm = F['name'] if C.get('flat') else f"{cid}__{F['name']}"
            cells.append(cell)
            names.append(nm)
            if 'contacts' in F:                     # opt-in (tow rope 2026-12-28): board points that touch a rope, a rail ...,
                flip = lambda q: box[2] - (q[0] - box[0]) if F.get('mirror') else q[0] - box[0]  # noqa: E731   as logical px from the anchor
                held = {k: [[round((x + flip(q) * s - AX) / D, 2), round((y + (q[1] - box[1]) * s - AY) / D, 2)] for q in v]
                        for k, v in F['contacts'].items()}
                A.setdefault('_contacts', {})[nm] = held
            frames_rec[nm] = dict(source=M['sources'][F['source']]['path'], rect=F['rect'], crop_box=box,
                                  scale=round(s, 5), anchor_mode=mode, placed=[x, y, sim.width, sim.height],
                                  logical_height=round(body_height(sim) / D, 1))
        ent = {k: A[k] for k in ('anims', 'fps', 'hold_last', 'no_mirror', 'no_shadow', 'status', 'notes', 'occlusion_only',
                                 'seated', 'pair', 'role') if k in A}
        ent['anims'] = {a: [f if C.get('flat') or '__' in f else f'{cid}__{f}' for f in fr] for a, fr in A.get('anims', {}).items()}
        if A.get('_contacts'):
            ent['contacts'] = A['_contacts']
        if 'left' in A:                          # {right-facing frame: its own left-facing drawing (a "mirror": true frame)}
            ent['left'] = {(k if C.get('flat') else f'{cid}__{k}'): (v if C.get('flat') else f'{cid}__{v}') for k, v in A['left'].items()}
        ent['scale_per_source'] = {k: round(v, 5) for k, v in scales.items()}
        chars[cid] = ent
    cols = C.get('cols') or max(1, min(len(cells), 4096 // CW))
    rows = (len(cells) + cols - 1) // cols
    if cols * CW > 4096 or rows * CH > 4096:
        raise SystemExit(f"{C['id']}: atlas {cols * CW}x{rows * CH} exceeds 4096 (split the cast)")
    atlas = Image.new('RGBA', (cols * CW, rows * CH))
    for i, c in enumerate(cells):
        atlas.paste(c, ((i % cols) * CW, (i // cols) * CH))
    meta = dict(src=Path(C['atlas']).name, cell=CH, cw=CW, ax=AX, ay=AY, res=D, cols=cols, names=names, chars=chars,
                _notes=f"GENERATED by tools/build_board_atlas.py from {M['_path']} ({C['id']}). " + C.get('notes', ''))
    if 'lazy_levels' in C:   # keep an explicit [] too (reproducible meta; the engine treats absent and [] alike)
        meta['lazy_levels'] = C['lazy_levels']
    if C.get('flat'):                            # one actor, plain frame names (a story NPC sheet such as darcy)
        (one,) = chars.values()
        meta.pop('chars')
        meta.update({k: v for k, v in one.items() if k != 'scale_per_source'})
        meta['scale_per_source'] = one['scale_per_source']
        for k, v in C.get('extra_meta', {}).items():
            meta[k] = v
    if not check:
        save_atlas(atlas, ROOT / C['atlas'])
    report.append(f"{C['id']}: {len(cells)} frames, {cols}x{rows} cells of {CW}x{CH} -> {atlas.width}x{atlas.height}")
    return meta, frames_rec, cells, names


def register_on_band(a, b, band=.3, search=None):
    """Offset (dx, dy) placing b on a so their lower `band` (the part that does not change between states: base, feet,
    casters, sill) overlaps best (alpha IoU, brute force at reduced size)."""
    k = max(1, max(a.width, a.height) // 160)
    A = np.asarray(a.resize((max(1, a.width // k), max(1, a.height // k)), Image.BOX))[..., 3] > 100
    B = np.asarray(b.resize((max(1, b.width // k), max(1, b.height // k)), Image.BOX))[..., 3] > 100
    ha, hb = A.shape[0], B.shape[0]
    A_ = np.zeros_like(A); A_[int(ha * (1 - band)):] = A[int(ha * (1 - band)):]
    B_ = np.zeros_like(B); B_[int(hb * (1 - band)):] = B[int(hb * (1 - band)):]
    best = (-1, 0, 0)
    R = search or max(4, max(A.shape) // 4)
    base_dx, base_dy = (A.shape[1] - B.shape[1]) // 2, A.shape[0] - B.shape[0]
    for dy in range(base_dy - R // 2, base_dy + R // 2 + 1):
        for dx in range(base_dx - R, base_dx + R + 1):
            H_ = max(A.shape[0], dy + B.shape[0]) - min(0, dy); W_ = max(A.shape[1], dx + B.shape[1]) - min(0, dx)
            ca = np.zeros((H_, W_), bool); cb = np.zeros((H_, W_), bool)
            oy, ox = -min(0, dy), -min(0, dx)
            ca[oy:oy + A.shape[0], ox:ox + A.shape[1]] = A_
            cb[oy + dy:oy + dy + B.shape[0], ox + dx:ox + dx + B.shape[1]] = B_
            u = (ca | cb).sum()
            iou = (ca & cb).sum() / u if u else 0
            if iou > best[0]:
                best = (iou, dx, dy)
    return best[1] * k, best[2] * k


def save_atlas(im, path):
    """.webp atlases are lossless WebP (about 30% smaller than optimised PNG, bit-exact; lossy WebP's chroma subsampling
    smears fine painted detail, so it is never used); .png stays PNG."""
    tmp = path.with_name('.' + path.name + '.tmp')      # atomic: readers (studio, tests, QC) never see a partial atlas
    if path.suffix == '.webp':
        im.save(tmp, 'WEBP', lossless=True, method=6, quality=100, exact=True)
    else:
        im.save(tmp, 'PNG', optimize=True)
    tmp.replace(path)


def write_text_atomic(path, text):
    path = Path(path)
    tmp = path.with_name('.' + path.name + '.tmp')
    tmp.write_text(text)
    tmp.replace(path)


def pack_shelves(items, maxw=4096):
    """Simple shelf packer: tallest first. items: [(key, w, h)] -> {key: (x, y)}, (W, H)."""
    order = sorted(items, key=lambda t: (-t[2], -t[1]))
    x = y = sh = 0
    W = 0
    pos = {}
    for k, w, h in order:
        if x + w > maxw:
            x, y, sh = 0, y + sh, 0
        pos[k] = (x, y)
        x += w
        sh = max(sh, h)
        W = max(W, x)
    return pos, (W, y + sh)


def build_kit(M, K, check, report):
    report = report
    D = K['density']
    crops, scales, recs = {}, {}, {}
    for P in K['pieces']:
        S = M['sources'][P['source']]
        im, box = Board.get(P['source'], S).cut(P['rect'], P.get('keep', 'all'), P.get('erase', ()), P.get('matte_opts'))
        if P.get('mirror'):                  # opt-in (Emera's lift 2026-12-24): the opposite-hand fitting (a lamp on the right rail)
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if P.get('rotate'):
            im = im.rotate(P['rotate'], expand=True)
        if P.get('shear'):                   # opt-in (Blue Rose 2026-12-20): y += shear * x, verticals stay vertical; the
            k = P['shear']                   # canvas grows by |shear| * width (a rail drawn level fitted to a sloping rim)
            c = max(0.0, -k * im.width)
            H = im.height + int(round(abs(k) * im.width))
            im = im.transform((im.width, H), Image.AFFINE, (1, 0, 0, -k, 1, -c), resample=Image.BICUBIC)
        crops[P['id']] = (im, box)
    # "native_max": N (opt-in, Wilderness EDK 2026-12-12): every piece keeps its own source density (source px per logical
    # px) up to N. Pieces drawn coarser than N are never upscaled (frame res = their native density); denser pieces are
    # area-reduced to exactly N, the most any room displays (render scale 2 x zoom). Frame res is per frame, as before.
    nat = K.get('native_max')
    res_of = {}
    for P in K['pieces']:                     # explicit sizes first, then pieces that share another piece's scale
        im = crops[P['id']][0]
        if 'height' in P:
            scales[P['id']] = P['height'] * D / im.height
        elif 'width' in P:
            scales[P['id']] = P['width'] * D / im.width
        elif 'scale' in P:
            scales[P['id']] = P['scale'] * D
    for P in K['pieces']:
        if P['id'] not in scales:
            ref = P.get('scale_of')
            if ref not in scales:
                raise SystemExit(f"{K['id']}.{P['id']}: no size (height/width/scale/scale_of)")
            scales[P['id']] = scales[ref]
    if nat:
        for P in K['pieces']:
            ppl = D / scales[P['id']]          # source px per logical px
            res_of[P['id']] = min(ppl, nat)
            scales[P['id']] = res_of[P['id']] / ppl
    sprites = {}
    for P in K['pieces']:
        sim = crops[P['id']][0] if nat and abs(scales[P['id']] - 1) < 1e-9 else scale_img(crops[P['id']][0], scales[P['id']])
        if P.get('pair_of'):                   # state pairs share a canvas: same size, aligned bottom-centre
            pass
        sprites[P['id']] = sim
    # state pairs: pad every member of a group to one canvas so swaps never jump (aligned bottom + anchor x)
    groups = {}
    for P in K['pieces']:
        if P.get('pair'):
            groups.setdefault(P['pair'], []).append(P['id'])
    if nat:                                   # native density + state pairs: one density per group (the coarsest member's),
        for g, ids in groups.items():         # so the shared canvas is the same logical size for every state
            r = min(res_of[i] for i in ids)
            for i in ids:
                if res_of[i] > r + 1e-9:
                    sprites[i] = scale_img(sprites[i], r / res_of[i])
                    scales[i] *= r / res_of[i]
                    res_of[i] = r
    for g, ids in groups.items():
        how = next((P.get('align', 'bottom_center') for P in K['pieces'] if P['id'] == ids[0]), 'bottom_center')
        band = next((P.get('stable_band', .3) for P in K['pieces'] if P['id'] == ids[0]), .3)
        offs = {ids[0]: (0, 0)}
        for i in ids[1:]:
            if how == 'register':                 # state swap registered on the stable lower part of the object
                offs[i] = register_on_band(sprites[ids[0]], sprites[i], band)
            else:
                offs[i] = None
        # canvas holding every member at its offset
        boxes = []
        for i in ids:
            s = sprites[i]
            if how == 'register':
                ox, oy = offs[i]
            else:
                ox = 0 if how == 'bottom_left' else (sprites[ids[0]].width - s.width) if how == 'bottom_right' else (sprites[ids[0]].width - s.width) / 2
                oy = sprites[ids[0]].height - s.height
            boxes.append((i, round(ox), round(oy)))
        x0 = min(b[1] for b in boxes); y0 = min(b[2] for b in boxes)
        x1 = max(b[1] + sprites[b[0]].width for b in boxes); y1 = max(b[2] + sprites[b[0]].height for b in boxes)
        for i, ox, oy in boxes:
            c = Image.new('RGBA', (x1 - x0, y1 - y0))
            c.alpha_composite(sprites[i], (ox - x0, oy - y0))
            sprites[i] = c
        report.append(f"{K['id']} state group {g}: {how} offsets {[(b[0], b[1], b[2]) for b in boxes]}")
    pos, (W, H) = pack_shelves([(k, s.width + 2 * APAD, s.height + 2 * APAD) for k, s in sprites.items()])
    if H > 4096:
        raise SystemExit(f"{K['id']}: atlas {W}x{H} exceeds 4096; split the kit or lower its density")
    atlas = Image.new('RGBA', (W, H))
    frames = {}
    for P in K['pieces']:
        s = sprites[P['id']]
        x, y = pos[P['id']]
        atlas.paste(s, (x + APAD, y + APAD))
        if P.get('wrap'):                      # opt-in (Subterranean EDK 2027-01-01): a repeating piece ("x" or "xy") carries its own other end
            a = np.pad(np.asarray(s), ((APAD, APAD), (APAD, APAD), (0, 0)), 'wrap')        # in the margin: mipmaps blend across the edge, and
            if P['wrap'] == 'x':               # a transparent margin draws a hairline at every repeat
                a = a.copy()
                a[:APAD], a[-APAD:] = 0, 0
            atlas.paste(Image.fromarray(a, 'RGBA'), (x, y))
        Dp = round(res_of[P['id']], 4) if nat else D
        f = dict(x=x + APAD, y=y + APAD, w=round(s.width / Dp, 2), h=round(s.height / Dp, 2), res=Dp, im=K['im'],
                 role=P.get('role', 'prop'))
        for k in ('tags', 'blend', 'kind', 'emissive', 'anim', 'occlusion_only', 'place', 'notes', 'pool', 'no_mirror', 'pivot', 'footprint', 'collision',
                  'family', 'asset', 'anchors', 'sockets', 'layer', 'icon_of'):   # Imperial EDK metadata (opt-in, copied as given)
            if k in P:
                f[k] = P[k]
        frames[P['id']] = f
        recs[P['id']] = dict(source=M['sources'][P['source']]['path'], rect=P['rect'], crop_box=crops[P['id']][1],
                             scale=round(scales[P['id']], 5), logical=[f['w'], f['h']])
        if nat:
            recs[P['id']]['native_density'] = round(res_of[P['id']] / scales[P['id']], 4)   # source px per logical px
    out = dict(format='shadows2d.kit_atlas/1', id=K['id'], atlas=Path(K['atlas']).name, im=K['im'], density=D,
               _notes=f"GENERATED by tools/build_board_atlas.py from {M['_path']} ({K['id']}). Frame x,y are atlas px; w,h are "
                      f"logical (engine) px; res = atlas px per logical px. " + K.get('notes', ''),
               frames=frames)
    if 'anims' in K:
        out['anims'] = K['anims']
    if not check:
        save_atlas(atlas, ROOT / K['atlas'])
        write_text_atomic(ROOT / K['json'], json.dumps(out, indent=1) + '\n')
    report.append(f"{K['id']}: {len(frames)} pieces -> {W}x{H} (density {D})")
    return recs, sprites


def contact(title, items, path, D, bgs=((236, 232, 226), (34, 30, 42)), per_row=12, maxh=110):
    """Review sheet: every frame on a light and a dark ground at one small scale (JPEG, small)."""
    if not items:
        return
    th = [(n, im) for n, im in items]
    sc = min(1.0, maxh / max(im.height for _, im in th))
    cell_w = max(40, int(max(im.width for _, im in th) * sc) + 6)
    cell_h = int(maxh) + 16
    rows = (len(th) + per_row - 1) // per_row
    sheet = Image.new('RGB', (per_row * cell_w, rows * cell_h * 2 + 18), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((4, 3), title, fill=(0, 0, 0))
    for half, bg in enumerate(bgs):
        for i, (n, im) in enumerate(th):
            x, y = (i % per_row) * cell_w, 18 + (half * rows + i // per_row) * cell_h
            d.rectangle([x, y, x + cell_w - 1, y + cell_h - 1], fill=bg)
            t = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BOX)
            base = Image.new('RGBA', t.size, bg + (255,))
            base.alpha_composite(t)
            sheet.paste(base.convert('RGB'), (x + 3, y + cell_h - 14 - t.height))
            d.text((x + 2, y + cell_h - 12), n[-18:], fill=(200, 60, 40) if half else (40, 40, 140))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, quality=82)


def build(man_path, check=False):
    M = json.loads((ROOT / man_path).read_text())
    M['_path'] = str(man_path)
    report, lib = [], ROOT / M['library']
    meta = json.loads(META_P.read_text())
    frames_json = dict(format='shadows2d.board_atlas_frames/1', manifest=str(man_path), casts={}, kits={})
    for C in M.get('casts', []):
        m, rec, cells, names = build_cast(M, C, check, report)
        meta[C['meta_id']] = m
        frames_json['casts'][C['id']] = rec
        if not check:
            # contact: logical size x2 so relative scale between actors is visible
            items = [(n.split('__', 1)[-1] if len(C['characters']) == 1 else n, c) for n, c in zip(names, cells)]
            contact(f"{C['id']} (cells at one scale; anchor line = feet)", items, lib / f"contact_{C['id']}.jpg", C['density'], maxh=150)
    for K in M.get('kits', []):
        rec, sprites = build_kit(M, K, check, report)
        frames_json['kits'][K['id']] = rec
        if not check:
            contact(f"{K['id']} (world size, one scale)", list(sprites.items()), lib / f"contact_{K['id']}.jpg", K['density'], maxh=130)
    if not check:
        write_text_atomic(META_P, json.dumps(meta, indent=2) + '\n')
        lib.mkdir(parents=True, exist_ok=True)
        write_text_atomic(lib / 'frames.json', json.dumps(frames_json, indent=1) + '\n')
    for r in report:
        print(' ', r)
    bad = [r for r in report if r.startswith('OVERFLOW')]
    if bad:
        raise SystemExit(f'{len(bad)} frame(s) overflow their cell')


# --------------------------------------------------------------------------------------------------------- proposals
def components(board, dil=8, min_px=400):
    rgb, alpha = apply_matte(board.px, board.S)
    solid = alpha > .3
    lab, n = ndi.label(ndi.binary_dilation(solid, iterations=dil))
    objs = ndi.find_objects(lab)
    out = []
    for i, sl in enumerate(objs):
        m = (lab[sl] == i + 1) & solid[sl]
        if m.sum() < min_px:
            continue
        ys, xs = np.nonzero(m)
        y0, x0 = sl[0].start + ys.min(), sl[1].start + xs.min()
        y1, x1 = sl[0].start + ys.max() + 1, sl[1].start + xs.max() + 1
        out.append(dict(rect=[int(x0), int(y0), int(x1 - x0), int(y1 - y0)], px=int(m.sum()),
                        c=[float((x0 + x1) / 2), float((y0 + y1) / 2)]))
    return out


def grid_rects(board, cols, rows, dil=8):
    """Union of the components whose centre lies in each grid cell (reading order)."""
    comps = components(board, dil)
    cw, ch = board.w / cols, board.h / rows
    cells = {}
    for c in comps:
        k = (min(cols - 1, int(c['c'][0] // cw)), min(rows - 1, int(c['c'][1] // ch)))
        cells.setdefault(k, []).append(c['rect'])
    out = {}
    for k, rs in cells.items():
        x0 = min(r[0] for r in rs); y0 = min(r[1] for r in rs)
        x1 = max(r[0] + r[2] for r in rs); y1 = max(r[1] + r[3] for r in rs)
        out[k] = [x0, y0, x1 - x0, y1 - y0]
    return out


def overlay(board, rects, path, labels=None):
    rgb, alpha = apply_matte(board.px, board.S)
    base = Image.fromarray(np.clip(rgb * alpha[..., None] + np.array([90, 90, 96]) * (1 - alpha[..., None]), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(base)
    for i, r in enumerate(rects):
        x, y, w, h = r
        d.rectangle([x, y, x + w, y + h], outline=(255, 40, 40), width=3)
        d.text((x + 4, y + 2), str(labels[i] if labels else i), fill=(255, 255, 0))
    base.thumbnail((1400, 1400))
    path.parent.mkdir(parents=True, exist_ok=True)
    base.save(path, quality=80)


def propose(man_path):
    M = json.loads((ROOT / man_path).read_text())
    out = Path('/tmp/board_proposals') / Path(man_path).stem
    for k, S in M['sources'].items():
        b = Board.get(k, S)
        if 'grid' in S:
            cols, rows = S['grid']
            g = grid_rects(b, cols, rows, S.get('dil', 8))
            keys = sorted(g, key=lambda t: (t[1], t[0]))
            print(k, {f'{c},{r}': g[(c, r)] for c, r in keys})
            overlay(b, [g[q] for q in keys], out / f'{k}.jpg', [f'{c},{r}' for c, r in keys])
        else:
            comps = components(b, S.get('dil', 10))
            comps.sort(key=lambda c: (round(c['c'][1] / S.get('row_h', 120)), c['c'][0]))
            print(k, [c['rect'] for c in comps])
            overlay(b, [c['rect'] for c in comps], out / f'{k}.jpg')
    print('overlays in', out)


if __name__ == '__main__':
    cmd, man = sys.argv[1], sys.argv[2]
    if cmd == 'build':
        build(man, '--check' in sys.argv)
    elif cmd == 'propose':
        propose(man)
    else:
        raise SystemExit(__doc__)
