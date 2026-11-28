"""Find the panel grid (thin light divider lines) on a presentation board."""
import numpy as np


def _runs(b):
    out, s = [], None
    for i, v in enumerate(b):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i - 1)); s = None
    if s is not None:
        out.append((s, len(b) - 1))
    return out


def find_sections(img, x_left, x_right, y_top=0, y_bot=None, inset=4, min_size=40):
    """Return section boxes (x0,y0,x1,y1) in reading order, inset from the divider lines."""
    g = img[..., :3].astype(float).mean(2)
    H, W = g.shape
    y_bot = y_bot or H
    region = g[:, x_left:x_right]
    hl = [y for y in range(max(2, y_top), min(H - 2, y_bot))
          if ((region[y] - np.maximum(region[y - 2], region[y + 2])) > 12).mean() > 0.5]
    hr = _runs(np.isin(np.arange(H), hl))
    ycuts = [y_top] + [r[0] for r in hr] + [y_bot]
    yends = [y_top] + [r[1] + 1 for r in hr] + [y_bot]
    out = []
    for i in range(len(ycuts) - 1):
        a, b = yends[i], ycuts[i + 1]
        if b - a < min_size:
            continue
        seg = g[a + inset:b - inset]
        vl = [x for x in range(x_left + 2, x_right - 2)
              if ((seg[:, x] - np.maximum(seg[:, x - 2], seg[:, x + 2])) > 12).mean() > 0.6]
        vr = _runs(np.isin(np.arange(W), vl))
        xs = [x_left] + [v for r in vr for v in (r[0], r[1] + 1)] + [x_right]
        for j in range(0, len(xs), 2):
            c, d = xs[j], xs[j + 1]
            if d - c >= min_size:
                out.append((c + inset, a + inset, d - inset, b - inset))
    return out
