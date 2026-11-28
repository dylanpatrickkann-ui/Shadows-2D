"""Character-specific palette fixes, applied to cut frames (never to the source)."""
import numpy as np

# Brown ramp sampled from Evan's hoodie on art/reference/evan_alex_portraits_v4.png
# (median warm pixel per 15-step luma band). (luma, (r, g, b))
_EVAN_BROWN = [(10, (26, 11, 9)), (17, (32, 13, 11)), (32, (49, 28, 25)), (47, (60, 36, 33)),
               (62, (101, 55, 40)), (77, (116, 62, 43)), (92, (129, 80, 62)), (107, (148, 96, 75)),
               (122, (170, 112, 85))]


def _ramp(lum, ramp):
    xs = np.array([p[0] for p in ramp], float)
    out = np.zeros(lum.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(lum, xs, [p[1][c] for p in ramp])
    return out


def hoodie_mask(rgb):
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    lum = (r + g + b) / 3
    return ((lum >= 14) & (lum <= 100) & (r - g >= 2) & (r - g <= 22)
            & (b - r >= -10) & (b - r <= 12) & (b >= g))


def evan_hoodie_brown(layer):
    """Base sheet draws the hoodie charcoal/purple; approved portraits make it brown."""
    out = layer.copy()
    rgb = out[..., :3]
    m = hoodie_mask(rgb) & (out[..., 3] > 0)
    lum = rgb[..., :3].astype(float).mean(-1)
    rgb[m] = np.clip(_ramp(lum[m], _EVAN_BROWN), 0, 255).astype(np.uint8)
    return out
