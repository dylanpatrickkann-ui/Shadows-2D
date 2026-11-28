"""Foreground segmentation for generated presentation boards (art/source/*).

Never writes to the source image. Everything works on in-memory copies.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def load(path):
    return np.array(Image.open(path).convert("RGBA"))


def local_background(rgb, step=4, size=31):
    """Median-filtered background estimate (window ~step*size px)."""
    small = rgb[::step, ::step].astype(float)
    bg = np.stack([ndi.median_filter(small[..., c], size=size) for c in range(3)], -1)
    bg = np.repeat(np.repeat(bg, step, 0), step, 1)[: rgb.shape[0], : rgb.shape[1]]
    return bg


def foreground(img, mode="dark", t=14.0, matte_min=None, global_bg=False, open_flat_holes=0):
    """Return (mask, dist). mask = solid silhouettes (holes filled), dist = colour distance to bg.
    open_flat_holes=N: re-open filled holes of >= N px whose pixels match the background
    (mean distance < 5), e.g. the inside of a slash arc. Textured dark interiors (hair,
    jeans) have higher distance and stay filled."""
    rgb = img[..., :3].astype(float)
    if global_bg:
        bg = np.broadcast_to(np.median(rgb.reshape(-1, 3), 0), rgb.shape)
    else:
        bg = local_background(rgb)
    d = np.sqrt(((rgb - bg) ** 2).sum(-1))
    m = d > t
    m = ndi.binary_opening(m, iterations=1) | (d > 3 * t)
    if matte_min is not None:
        m &= img[..., 3] >= matte_min
    se = ndi.generate_binary_structure(2, 1)
    pad = 6
    mc = ndi.binary_closing(np.pad(m, pad), structure=se, iterations=4)[pad:-pad, pad:-pad]
    mf = ndi.binary_fill_holes(mc)
    if open_flat_holes:
        holes = mf & ~mc
        lab, n = ndi.label(holes)
        for i in range(1, n + 1):
            r = lab == i
            if r.sum() >= open_flat_holes and d[r].mean() < 5:
                mf &= ~r
    return mf, d


def blobs(mask, merge=6, min_px=40):
    """Connected components after a small dilation (groups hair strands, particles).
    Returns list of dicts with bbox (x0,y0,x1,y1 inclusive-exclusive) and pixel count."""
    lab_d, n = ndi.label(ndi.binary_dilation(mask, iterations=merge))
    lab = lab_d * mask
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        if sl is None:
            continue
        px = int((lab[sl] == i).sum())
        if px < min_px:
            continue
        ys, xs = sl
        out.append({"id": i, "x0": xs.start, "y0": ys.start, "x1": xs.stop, "y1": ys.stop, "px": px})
    return out, lab


def strip_ground_shadow(rgba, band_frac=0.12, dark_max=0x26):
    """Remove the baked-in dark ground shadow: dark pixels, in the bottom band of the
    sprite, whose dark connected region touches the sprite's bottom edge.
    The engine draws its own shadow ellipse."""
    a = rgba[..., 3] > 0
    if not a.any():
        return rgba
    ys = np.nonzero(a.any(1))[0]
    top, bot = ys[0], ys[-1]
    h = bot - top + 1
    y0 = max(top, bot - max(4, int(h * band_frac)))
    rgb = rgba[..., :3].astype(int)
    dark = a & (rgb.max(-1) <= dark_max)
    dark[:y0] = False
    lab, n = ndi.label(dark)
    if n:
        touching = set(np.unique(lab[bot][lab[bot] > 0]).tolist())
        # also anything touching the row just above bottom (shadow can be 2px thick)
        for yy in range(max(y0, bot - 2), bot + 1):
            touching |= set(np.unique(lab[yy][lab[yy] > 0]).tolist())
        kill = np.isin(lab, list(touching))
        out = rgba.copy()
        out[kill, 3] = 0
        # drop specks left behind
        keep = out[..., 3] > 0
        l2, n2 = ndi.label(keep)
        if n2 > 1:
            sizes = ndi.sum(keep, l2, range(1, n2 + 1))
            big = sizes.max()
            small = np.isin(l2, np.nonzero(sizes < max(8, big * 0.002))[0] + 1)
            out[small, 3] = 0
        return out
    return rgba
