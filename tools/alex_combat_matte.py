#!/usr/bin/env python3
"""Background removal and frame segmentation for the Alex combat handoff (2026-12-11).

Imported by tools/build_alex_combat.py. Mattes reuse tools/build_board_atlas.py where they fit:

  alpha     RGBA sheet: stored alpha remapped through a ramp (drops background haze), colour of the soft rim
            de-contaminated (the generator leaves the old backdrop colour, brown or white, in partial pixels).
  backdrop  RGB sheet on a flat near-white backdrop: build_board_atlas.matte_backdrop for the body (soft unmixed rim),
            and near the backdrop the light-grey tails of shadow wisps are unmixed from white (alpha from darkness), so
            they fade instead of keeping a grey fringe.
  gradient  RGB sheet on a smooth painted backdrop (frenzy_02_right: brown smoke gradient plus the rectangular seam of
            the merged frame 4). The backdrop is estimated per frame as a smooth field (normalised convolution of the
            pixels known to be backdrop), the subject is segmented with GrabCut seeded from that model, and partial
            pixels are unmixed from the local backdrop colour.

Segmentation: connected parts of the matte are assigned whole to the nominal grid cell that holds their mass centre
(effects crossing a boundary stay with their frame); `erase` boxes and `assign` overrides in the request handle the
rest.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import build_board_atlas as BBA


def _decontaminate(rgb, alpha, bgcol=None, reach=4):
    """Partial pixels keep the backdrop colour the generator painted under them. Where a backdrop colour is known,
    unmix it; otherwise pull rim colour toward the nearest solid pixel in proportion to transparency."""
    if bgcol is not None:
        a = np.maximum(alpha, 1e-3)[..., None]
        un = (rgb - (1 - a) * bgcol) / a
        return np.where((alpha[..., None] < .98) & (alpha[..., None] > .02), np.clip(un, 0, 255), rgb)
    solid = alpha > .9
    if not solid.any():
        return rgb
    d, (iy, ix) = ndi.distance_transform_edt(~solid, return_indices=True)
    near = rgb[iy, ix]
    w = np.clip(1 - alpha, 0, 1)[..., None] * (d[..., None] <= reach)
    return rgb * (1 - w) + near * w


def matte_alpha(px, ramp=(40, 200), rim_bg=None):
    rgb, alpha = BBA.matte_alpha(px, ramp)
    rgb = _decontaminate(rgb, alpha, None if rim_bg is None else np.array(rim_bg, np.float32))
    return rgb, alpha


def matte_backdrop(px, light_min=222, fx_band=6, feather=1.6):
    rgb, alpha = BBA.matte_backdrop(px, False, 3.0, 300, feather, light_min)
    src = px[..., :3].astype(np.float32)
    bg = alpha <= 0
    if bg.any():
        dist = ndi.distance_transform_edt(~bg)
        W = 252.0
        d = np.clip(W - src, 0, None)
        a_fx = np.clip((d.max(-1) / W - .035) / .965, 0, 1)
        sat = src.max(-1) - src.min(-1)
        light = (src.min(-1) > 150) & (sat < 40)
        band = (dist > 0) & (dist <= fx_band) & light
        a2 = np.where(band, np.minimum(alpha, a_fx * 1.4), alpha)
        a = np.maximum(a2, 1e-3)[..., None]
        un = W - d / a
        rgb = np.where(band[..., None], np.clip(un, 0, 255), rgb)
        alpha = np.where(a2 < .04, 0, a2)
    return rgb, alpha


def _smooth_bg(px, known, sigma=40):
    w = ndi.gaussian_filter(known.astype(np.float32), sigma)
    out = np.empty_like(px, dtype=np.float32)
    for c in range(3):
        out[..., c] = ndi.gaussian_filter(px[..., c] * known, sigma) / np.maximum(w, 1e-4)
    return out


def matte_gradient(px, rects, panels=(), sigma=24, thr=(10, 34), edge=40.0, pocket=18.0):
    """Smooth painted backdrop (frenzy_02_right). The figure is drawn with outlines and texture; the backdrop and its
    painted glow are smooth. Per frame rect: the backdrop is flood-filled from the rect border through pixels without
    a colour edge (so the orange glow around the fists, which has no outline, goes with the backdrop), enclosed smooth
    pockets that match the backdrop colour join it (gaps between an arm and the body, between tendril strands), and the
    soft rim is unmixed from a smooth backdrop field estimated from the flooded pixels. `panels` are polygons of a
    pasted backdrop panel (the merged frame 4 sits on a darker rectangle): each panel is its own backdrop field and its
    edge is not an outline."""
    H, W = px.shape[:2]
    src = px[..., :3].astype(np.float32)
    part = np.zeros((H, W), np.uint8)
    if panels:
        from PIL import ImageDraw
        pim = Image.new('L', (W, H), 0)
        for k, poly in enumerate(panels):
            ImageDraw.Draw(pim).polygon([tuple(p) for p in poly], fill=k + 1)
        part = np.asarray(pim)
    seam = ndi.binary_dilation(ndi.morphological_gradient(part, size=3) > 0, iterations=7)
    rgb = np.zeros_like(src)
    alpha = np.zeros((H, W), np.float32)
    for (x, y, w, h, seeds) in rects:
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        sub = src[y0:y1, x0:x1]
        P, SM = part[y0:y1, x0:x1], seam[y0:y1, x0:x1]
        gs = ndi.gaussian_filter(sub, (1, 1, 0))
        mag = np.sqrt(sum(ndi.sobel(gs[..., c], 1) ** 2 + ndi.sobel(gs[..., c], 0) ** 2 for c in range(3)))
        E = ndi.binary_dilation(mag > edge, iterations=1)
        # the panel edge is a backdrop seam, not an outline: it does not stop the flood unless the figure is there
        E_seam = E & SM & (mag < edge * 14)
        E &= ~E_seam
        lab, n = ndi.label(~E)
        border = np.zeros(E.shape, bool)
        border[:3], border[-3:], border[:, :3], border[:, -3:] = True, True, True, True
        bg = np.isin(lab, list(set(np.unique(lab[border & ~E])) - {0}))
        for sx, sy, sw, sh in seeds:                                  # reviewed "figure here" boxes never flood
            bg[max(0, sy - y0):max(0, sy + sh - y0), max(0, sx - x0):max(0, sx + sw - x0)] = False
        B = np.zeros_like(sub)
        for k in np.unique(P):
            inside = P == k
            B[inside] = _smooth_bg(sub, bg & inside, sigma)[inside]
        dist = np.sqrt(((sub - B) ** 2).sum(-1))
        # enclosed pockets that look like the backdrop
        rest = ~E & ~bg & (lab > 0)
        pl, pn = ndi.label(rest)
        if pn:
            md = ndi.mean(dist, pl, range(1, pn + 1))
            pa = ndi.sum(rest, pl, range(1, pn + 1))
            bg |= np.isin(pl, [i + 1 for i in range(pn) if md[i] < pocket and pa[i] >= 120])
        bg |= SM & (mag < edge * 14)                                 # the seam band itself is backdrop
        fg = ~bg
        fg = ndi.binary_opening(fg, iterations=1) | (fg & ndi.binary_erosion(fg, iterations=1))
        core = ndi.binary_erosion(fg, iterations=2)
        a_col = np.clip((dist - thr[0]) / (thr[1] - thr[0]), 0, 1)
        a = np.where(core, 1.0, np.where(fg, np.maximum(a_col, np.clip(ndi.distance_transform_edt(fg) / 3, 0, 1) * .6), 0.0))
        a[a < .05] = 0
        am = np.maximum(a, 1e-3)[..., None]
        un = np.where(a[..., None] < 1, (sub - (1 - am) * B) / am, sub)
        keep = a > alpha[y0:y1, x0:x1]
        rgb[y0:y1, x0:x1][keep] = np.clip(un, 0, 255)[keep]
        alpha[y0:y1, x0:x1][keep] = a[keep]
    return rgb, alpha


def seeds_hit(m, seeds, x0, y0):
    for sx, sy, sw, sh in seeds:
        if m[max(0, sy - y0):max(0, sy + sh - y0), max(0, sx - x0):max(0, sx + sw - x0)].any():
            return True
    return False


def apply(px, spec, rects=None):
    m = spec['matte']
    if m == 'alpha':
        return matte_alpha(px, tuple(spec.get('ramp', (40, 200))), spec.get('rim_bg'))
    if m == 'backdrop':
        return matte_backdrop(px[..., :3], spec.get('light_min', 222), spec.get('fx_band', 6))
    if m == 'gradient':
        return matte_gradient(px[..., :3], rects, spec.get('panels', ()), spec.get('sigma', 24), tuple(spec.get('thr', (10, 34))), spec.get('edge', 40.0), spec.get('pocket', 18.0))
    raise SystemExit(f'unknown matte {m}')


def segment(alpha, grid, min_mass=40, assign=None, join=3, mode='nearest'):
    """Label connected parts (alpha > 0.03, grown by `join` px so a wisp touching its trail stays whole) and give each
    to the grid cell that holds its alpha-weighted centre. Returns a label image and {cell index: [labels]}.
    `assign` = {"x,y": cell} moves the part under a sheet point to another cell."""
    H, W = alpha.shape
    cols, rows = grid
    m = alpha > .03
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=join) if join else m)
    lab = lab * m
    idx = range(1, n + 1)
    mass = ndi.sum(alpha, lab, idx)
    cy, cx = np.array(ndi.center_of_mass(alpha, lab, idx)).T if n else (np.array([]), np.array([]))
    cells = {}
    cell_of = lambda i: int(min(cols - 1, cx[i] * cols // W) + cols * min(rows - 1, cy[i] * rows // H))
    # the largest part in each cell is that frame's main silhouette; every other part goes to the frame whose main
    # silhouette is nearest (a trailing wisp that crosses into the neighbour's cell stays with its own frame)
    mains = {}
    if mode != 'cell':
        # the N largest parts are the frame silhouettes, numbered in reading order: row from the centre height,
        # then left to right inside the row (a wide frame's centre may sit in its neighbour's nominal cell)
        big = [i for i in np.argsort(-mass)[:cols * rows] if mass[i] >= min_mass]
        rowsof = {}
        for i in big:
            rowsof.setdefault(int(min(rows - 1, cy[i] * rows // H)), []).append(i)
        for r, lst in rowsof.items():
            for k, i in enumerate(sorted(lst, key=lambda i: cx[i])):
                mains[r * cols + min(k, cols - 1)] = i + 1
    small = len(mains) == 0 or mode == 'cell'
    dts = {} if small else {c: ndi.distance_transform_edt(lab != l) for c, l in mains.items()}
    for i in range(n):
        if mass[i] < min_mass:
            continue
        if i + 1 in mains.values():
            c = next(k for k, v in mains.items() if v == i + 1)
        elif not dts:
            c = cell_of(i)
        else:
            pts = lab == i + 1
            c = min(dts, key=lambda k: dts[k][pts].min())
            # an isolated part far from every silhouette (a modular item made of loose fragments) stays in its cell
            if dts[c][pts].min() > 120:
                c = cell_of(i)
        cells.setdefault(c, []).append(i + 1)
    for key, c in (assign or {}).items():
        x, y = map(int, key.split(','))
        l = int(lab[y, x])
        if l:
            for v in cells.values():
                if l in v:
                    v.remove(l)
            cells.setdefault(int(c), []).append(l)
    return lab, cells
