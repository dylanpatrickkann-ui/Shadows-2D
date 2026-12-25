#!/usr/bin/env python3
"""Cut the hangar plate's own foreground (crane girder, trolley, wires, hook, arch, columns) as an occlusion layer.

    python tools/extract_plate_foreground.py [--check]

Nothing is redrawn: RGB is copied pixel for pixel from the plate and only alpha is computed, so the layer registers on the
plate exactly (same source px, crop offset in BOX). Ships pass between the plate and this layer in room fp_lower_dock.
Steel, brass and wire are dark in blue; the dawn sky, even at its most orange, is not. Below the arch only the hook and the
right-hand arch are foreground, so the distant towers and the bridge (also dark) are left out by region.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'art/source/fangs_point_recovered_2026_12_19/steampunk_hangar_over_a_cloudlit_dawn.png'
OUT = ROOT / 'art/atlases/prototype/fp_hangar_foreground.webp'
BOX = (820, 0, 2172, 724)          # source px; the dock floor (from 499) is kept whole: ships rise from behind its edge
LO, HI = 92, 132                    # blue: at or below LO solid, at or above HI sky
SOLID = [(820, 0, 1500, 502), (1500, 130, 1545, 502),    # rock and column left of the lattice: solid whatever the lamp on it says
         (820, 499, 2172, 724)]    # floor
OPEN = [(1668, 130), (2172, 130), (2172, 499), (1668, 499)]            # the open sky under the arch
KEEP = [[(1668, 130), (1790, 130), (1735, 148), (1700, 172), (1668, 215)],   # left arch
        [(1780, 125), (1960, 125), (1960, 152), (1780, 162)],                # trolley feet
        [(1862, 120), (1898, 120), (1900, 296), (1858, 296)],                # wires, block, hook
        [(2060, 125), (2172, 125), (2172, 250), (2150, 215), (2110, 160)]]   # right arch


def build():
    im = np.asarray(Image.open(SRC).convert('RGB'))
    a = np.clip((HI - im[..., 2].astype(float)) / (HI - LO), 0, 1)
    lum = im.astype(float).mean(-1)
    a = np.where((im[..., 0] > 200) & (lum > 150) & (im[..., 2] > 100), 0, a)
    m = Image.new('L', (im.shape[1], im.shape[0]), 255)
    d = ImageDraw.Draw(m)
    d.polygon(OPEN, fill=0)
    for p in KEEP:
        d.polygon(p, fill=255)
    a = a * (np.asarray(m) / 255)
    for x0, y0, x1, y1 in SOLID:
        a[y0:y1, x0:x1] = 1
    out = np.dstack([im, np.round(a * 255).astype(np.uint8)])
    x0, y0, x1, y1 = BOX
    return Image.fromarray(out[y0:y1, x0:x1], 'RGBA')


def main():
    img = build()
    if '--check' in sys.argv:
        same = OUT.exists() and np.array_equal(np.asarray(Image.open(OUT).convert('RGBA'))[..., 3], np.asarray(img)[..., 3])
        print('OK' if same else f'STALE: {OUT.relative_to(ROOT)}')
        return 0 if same else 1
    img.save(OUT, lossless=True, exact=True)
    print(f'Wrote {OUT.relative_to(ROOT)} {img.size} from plate {hashlib.sha256(SRC.read_bytes()).hexdigest()[:12]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
