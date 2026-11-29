#!/usr/bin/env python3
"""Cut individual environment pieces from raw asset sheets into the Haven kit atlas.

    python tools/cut_env_pieces.py

Each piece is a rectangle on a raw sheet in art/source/. The dark matte is removed by flood-filling from the
rectangle's border (pixels within TOL of the sheet's matte colour), so dark details inside the piece survive.
The piece is scaled to a target height in game px (draw at scale 1, like the rest of the library), alpha is made
binary at 128 after premultiplied resampling, and it is packed into a strip appended below the existing frames of
haven_kit_atlas.png. Frames get `im: 1` and a role, and land in haven_kit.json. Re-running replaces this tool's
strip and frames only (frames named in PIECES); existing frames never move.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / 'art/atlases/prototype'
SHEETS = {'int': 'art/source/2026-11-28_arkham_interior_asset_sheet_v1.png',
          'ext': 'art/source/2026-11-28_arkham_district_tileset_v1.png'}
TOL = 10
STRIP_Y = 424  # the kit atlas held frames down to here before this tool; its strip starts here
# (sheet, [x, y, w, h] on the sheet, frame name, role, target height in game px)
PIECES = [
    ('int', [11, 492, 268, 135], 'haven_ark_sofa_01', 'prop', 42),
    ('int', [301, 500, 122, 127], 'haven_ark_armchair_01', 'prop', 40),
    ('int', [827, 515, 85, 103], 'haven_ark_sidetable_01', 'prop', 30),
    ('int', [942, 505, 197, 118], 'haven_ark_table_01', 'prop', 34),
    ('int', [1161, 498, 80, 130], 'haven_ark_chair_01', 'prop', 40),
    ('int', [640, 201, 116, 160], 'haven_ark_window_01', 'wall', 84),
    ('int', [134, 206, 100, 160], 'haven_ark_door_01', 'wall', 92),
    ('int', [249, 205, 101, 161], 'haven_ark_door_02', 'wall', 92),
    ('int', [408, 8, 185, 185], 'haven_ark_lift_01', 'wall', 100),
    ('int', [1114, 763, 128, 125], 'haven_ark_bin_01', 'prop', 34),
    ('int', [195, 959, 62, 71], 'haven_ark_plant_01', 'prop', 30),
    ('int', [109, 954, 71, 76], 'haven_ark_plant_02', 'prop', 40),
    ('int', [929, 638, 197, 89], 'haven_ark_shelf_01', 'wall', 34),
    ('int', [348, 945, 121, 68], 'haven_ark_painting_01', 'wall', 28),
    ('int', [721, 1041, 71, 78], 'haven_ark_radiator_01', 'prop', 30),
    ('int', [340, 1062, 45, 46], 'haven_ark_sconce_01', 'wall', 22),
    ('ext', [13, 421, 222, 173], 'haven_ark_entry_01', 'entrance', 122),
    ('ext', [249, 855, 181, 130], 'haven_ark_shopfront_01', 'storefront', 118),
    ('ext', [12, 853, 221, 131], 'haven_ark_shopfront_02', 'storefront', 118),
    ('ext', [971, 991, 96, 92], 'haven_ark_planter_01', 'prop', 40),
    ('ext', [13, 998, 144, 112], 'haven_ark_utility_01', 'prop', 44),
    ('ext', [170, 1009, 87, 101], 'haven_ark_utility_02', 'prop', 52),
    ('ext', [1188, 857, 42, 126], 'haven_ark_terminal_01', 'prop', 76),
]


def matte_of(a):
    b = np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)])
    return np.median(b, 0)


def cut(a, m, rect, th):
    x, y, w, h = rect; P = 3
    sub = a[max(0, y - P):y + h + P, max(0, x - P):x + w + P]
    near = np.abs(sub - m).max(2) <= TOL
    lab, _ = ndi.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ~np.isin(lab, list(border))
    fl, fn = ndi.label(fg); sizes = ndi.sum(fg, fl, range(1, fn + 1))
    keep = fl == (np.argmax(sizes) + 1); near_main = ndi.binary_dilation(keep, iterations=6)
    for i, s in enumerate(sizes, 1):
        if s >= 20 and (near_main & (fl == i)).any(): keep |= fl == i
    ys, xs = np.nonzero(keep); sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; keep = keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rgba = np.dstack([sub, keep * 255]).astype(np.float32); rgba[..., :3] *= rgba[..., 3:4] / 255
    im = Image.fromarray(rgba.clip(0, 255).astype(np.uint8), 'RGBA')
    s = th / im.height; nw = max(1, round(im.width * s))
    sm = np.asarray(im.resize((nw, th), Image.LANCZOS)).astype(np.float32); al = sm[..., 3:4]
    rgb = np.where(al > 0, sm[..., :3] * 255 / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([rgb, np.where(al >= 128, 255, 0)]).clip(0, 255).astype(np.uint8), 'RGBA')


def main():
    src = {k: np.asarray(Image.open(ROOT / v).convert('RGB')).astype(np.int16) for k, v in SHEETS.items()}
    mat = {k: matte_of(v) for k, v in src.items()}
    kit = json.loads((A / 'haven_kit.json').read_text())
    atlas = Image.open(A / 'haven_kit_atlas.png').convert('RGBA')
    base = atlas.crop((0, 0, atlas.width, STRIP_Y))
    cuts = [(n, ro, cut(src[sh], mat[sh], rect, th), sh, rect) for sh, rect, n, ro, th in PIECES]
    W = atlas.width; x = y = 0; row_h = 0; place = []
    for n, ro, im, sh, rect in cuts:
        if x + im.width > W: x = 0; y += row_h + 2; row_h = 0
        place.append((n, ro, im, x, y, sh, rect)); x += im.width + 2; row_h = max(row_h, im.height)
    out = Image.new('RGBA', (W, STRIP_Y + y + row_h)); out.paste(base, (0, 0))
    for n, ro, im, px, py, sh, rect in place:
        out.alpha_composite(im, (px, STRIP_Y + py))
        kit['frames'][n] = {'x': px, 'y': STRIP_Y + py, 'w': im.width, 'h': im.height, 'role': ro, 'im': 1,
                            'src': [SHEETS[sh].rsplit('/', 1)[1]] + rect}
    out.save(A / 'haven_kit_atlas.png', optimize=True)
    (A / 'haven_kit.json').write_text(json.dumps(kit, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(place)} pieces; atlas {out.size}')


if __name__ == '__main__':
    main()
