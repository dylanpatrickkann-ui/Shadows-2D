"""Cut frames out of a labelled presentation board and normalise them to engine cells.

Pipeline per section (one labelled panel of the board):
  1. segment foreground on the section crop (segment.foreground)
  2. drop the label (blobs whose right edge is inside the label zone)
  3. frames = tall blobs; small blobs (effects, particles) join the nearest frame
     or, with "slots", the section is split into N evenly spaced columns, each cut
     moved to the emptiest column nearby
  4. strip the baked-in ground shadow, find the ground row
  5. horizontal anchor from a regular grid fitted to the frames' ground-contact centres
     (keeps the artist's frame-to-frame registration, removes per-blob jitter)
  6. one scale per sheet; resample (premultiplied box filter) into a cell with the
     anchor at (ax, ay); hard alpha (0/255)
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from .segment import foreground, blobs, strip_ground_shadow


def _drop_specks(layer, frac=0.003, keep_min=6):
    a = layer[..., 3] > 0
    lab, n = ndi.label(a, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndi.sum(a, lab, range(1, n + 1))
        kill = np.isin(lab, np.nonzero(sizes < max(keep_min, sizes.max() * frac))[0] + 1)
        layer[kill, 3] = 0
    return layer


def drop_dim_glow(layer, vmax=80, blue=10, tint="blue", ahead=None):
    """Soft painted glow around spell effects: dim tinted pixels. The figure's
    outlines are near-neutral, so they survive. tint="purple" matches magenta glow
    (r and b above g); with `ahead`, only pixels that many px in front of the feet
    are touched (keeps dark jeans/tattoos on the body)."""
    out = layer.copy()
    rgb = out[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if tint == "purple":
        glow = (rgb.max(-1) < vmax) & (r - g > 6) & (b - g > blue)
    else:
        glow = (rgb.max(-1) < vmax) & (b - r > blue)
    if ahead is not None:
        a = out[..., 3] > 0
        ys = np.nonzero(a.any(1))[0]
        if len(ys):
            band = a[max(ys[0], ys[-1] - 6): ys[-1] + 1]
            cx = np.nonzero(band.any(0))[0].mean()
            glow[:, : int(cx + ahead)] = False
    out[glow, 3] = 0
    return _drop_specks(out)


def drop_light_bg(layer):
    """Light-background sheets: hole filling also captures background enclosed between
    limbs, and edges carry a pale fringe. Remove near-white neutral pixels, then peel
    one ring of pale neutral edge pixels."""
    out = layer.copy()
    rgb = out[..., :3].astype(int)
    chroma = rgb.max(-1) - rgb.min(-1)
    out[(rgb.min(-1) > 212) & (chroma < 22), 3] = 0
    a = out[..., 3] > 0
    edge = a & ~ndi.binary_erosion(a)
    out[edge & (rgb.min(-1) > 175) & (chroma < 18), 3] = 0
    return _drop_specks(out)


def drop_effect_halo(layer, ahead, vmax=0x48, grow=7):
    """Bright neutral effects (white sigils) are painted with a dim grey halo that
    turns into a dark rim under hard alpha. Remove dim neutral pixels near bright
    effect pixels that lie `ahead` px or more in front of the feet (the body's own
    white vestments are left alone)."""
    out = layer.copy()
    a = out[..., 3] > 0
    if not a.any():
        return out
    rgb = out[..., :3].astype(int)
    ys = np.nonzero(a.any(1))[0]
    band = a[max(ys[0], ys[-1] - 6): ys[-1] + 1]
    cx = np.nonzero(band.any(0))[0].mean()
    chroma = rgb.max(-1) - rgb.min(-1)
    bright = a & (rgb.min(-1) > 150) & (chroma < 40)
    bright[:, : int(cx + ahead)] = False
    zone = ndi.binary_dilation(bright, iterations=grow)
    out[zone & (rgb.max(-1) < vmax) & (chroma < 18), 3] = 0
    return _drop_specks(out)


def _frame_layer(img, mask, box):
    x0, y0, x1, y1 = box
    layer = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    layer[..., :3] = img[y0:y1, x0:x1, :3]
    layer[..., 3] = np.where(mask, 255, 0)
    return layer


def _slot_split(fg, count):
    cols = fg.sum(0)
    xs = np.nonzero(cols)[0]
    xa, xb = xs[0], xs[-1] + 1
    w = (xb - xa) / count
    cuts = [xa]
    for k in range(1, count):
        c = int(round(xa + k * w))
        r = max(3, int(w * 0.22))
        lo, hi = max(cuts[-1] + 5, c - r), min(xb - 5, c + r)
        seg = cols[lo:hi]
        c = lo + int(np.argmin(seg)) if len(seg) else c
        cuts.append(c)
    cuts.append(xb)
    out = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        m = np.zeros_like(fg)
        m[:, a:b] = fg[:, a:b]
        out.append(m)
    return out


def cut_section(img, sec, opts, matte_min=None, t=14.0):
    """Return list of frame dicts for one section, in left-to-right order."""
    x0, y0, x1, y1 = sec
    x0 += opts.get("left", 0)
    y0 = opts.get("top", y0)
    y1 = opts.get("bottom", y1)
    x1 = opts.get("right", x1)
    crop = img[y0:y1, x0:x1]
    fg, _ = foreground(crop, matte_min=matte_min, t=t, global_bg=opts.get("global_bg", False),
                       open_flat_holes=opts.get("open_flat_holes", 0))
    bl, lab = blobs(fg, merge=opts.get("merge", 5), min_px=12)
    label_w = opts.get("label_w", 0)
    labels = [b for b in bl if b["x1"] <= label_w]
    rest = [b for b in bl if b["x1"] > label_w]
    notes = []
    for b in labels:
        fg[lab == b["id"]] = False
    if not rest:
        return [], ["no frames found"]
    hmax = max(b["y1"] - b["y0"] for b in rest)
    count = opts.get("count")
    if opts.get("slots"):
        masks = _slot_split(fg, count)
        masks = [m for m in masks if m.sum() > 50]
    else:
        tall = [b for b in rest if (b["y1"] - b["y0"]) >= opts.get("tall_frac", 0.55) * hmax]
        small = [b for b in rest if b not in tall]
        tall.sort(key=lambda b: b["x0"])
        masks = [(lab == b["id"]) for b in tall]
        for s in small:
            # attach to nearest frame by horizontal bbox gap
            gaps = [max(0, max(t_["x0"] - s["x1"], s["x0"] - t_["x1"])) for t_ in tall]
            j = int(np.argmin(gaps))
            if gaps[j] <= opts.get("attach_gap", 40):
                masks[j] |= (lab == s["id"])
            else:
                notes.append(f"dropped stray blob at x{s['x0']+x0}-{s['x1']+x0} y{s['y0']+y0}-{s['y1']+y0}")
    frames = []
    for m in masks:
        layer = _frame_layer(crop, m, (0, 0, crop.shape[1], crop.shape[0]))
        if opts.get("drop_glow"):
            layer = drop_dim_glow(layer, **opts["drop_glow"])
        if opts.get("drop_effect_halo"):
            layer = drop_effect_halo(layer, **opts["drop_effect_halo"])
        if opts.get("light_bg"):
            layer = drop_light_bg(layer)
        if opts.get("strip_shadow", True):
            layer = strip_ground_shadow(layer)
        a = layer[..., 3] > 0
        if not a.any():
            continue
        ys = np.nonzero(a.any(1))[0]
        xs = np.nonzero(a.any(0))[0]
        g = ys[-1]
        band = a[max(ys[0], g - max(3, int((g - ys[0]) * 0.1))): g + 1]
        cx = float(np.nonzero(band.any(0))[0].mean()) if band.any() else float(xs.mean())
        frames.append({
            "layer": layer, "origin": (x0, y0), "ground": int(g), "contact_x": cx,
            "bbox": (int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(g) + 1),
            "h": int(g - ys[0] + 1),
        })
    frames.sort(key=lambda f: f["bbox"][0])
    # grid-fitted anchors
    n = len(frames)
    cxs = np.array([f["contact_x"] for f in frames])
    bcs = np.array([(f["bbox"][0] + f["bbox"][2]) / 2 for f in frames])
    if n >= 3 and not opts.get("no_grid"):
        # slope/phase from bbox centres (stable across a cycle); the row is then
        # shifted so its feet sit on the anchor on average
        i = np.arange(n)
        b_, a_ = np.polyfit(i, bcs, 1)
        grid = a_ + b_ * i
        grid += np.median(cxs - grid)
        for f, gx in zip(frames, grid):
            f["anchor_x"] = float(gx)
    else:
        for f in frames:
            f["anchor_x"] = f["contact_x"]
    return frames, notes


def normalise(frame, scale, cell=112, ax=56, ay=108):
    """Resample one frame into a cell; returns (RGBA uint8 array, clipped_px)."""
    layer = frame["layer"]
    pad = int(np.ceil(cell / scale)) + 4
    L = np.zeros((layer.shape[0] + 2 * pad, layer.shape[1] + 2 * pad, 4), np.uint8)
    L[pad:pad + layer.shape[0], pad:pad + layer.shape[1]] = layer
    axs = frame["anchor_x"] + pad
    gys = frame["ground"] + 1 + pad
    bx0 = axs - ax / scale
    by0 = gys - ay / scale
    box = (bx0, by0, bx0 + cell / scale, by0 + cell / scale)
    im = Image.fromarray(L, "RGBA").convert("RGBa")
    out = np.array(im.resize((cell, cell), Image.BOX, box=box).convert("RGBA"))
    # hard alpha
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
    out[out[..., 3] == 0, :3] = 0
    # clipping check: opaque source pixels that fall outside the cell box
    a = L[..., 3] > 0
    ys, xs = np.nonzero(a)
    inside = (xs >= box[0]) & (xs + 1 <= box[2]) & (ys >= box[1]) & (ys + 1 <= box[3])
    clipped = int((~inside).sum())
    return out, clipped
