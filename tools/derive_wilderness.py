#!/usr/bin/env python3
"""Derived runtime boards for the Wilderness EDK (2026-12-12): seamless ground materials, ground-transition decals,
seam-repaired parallax strips, sky gradients and re-matted particle sprites. Deterministic; reads only the approved,
hash-checked originals in art/source/wilderness_edk_v1/ and writes lossless RGBA boards to art/sheets/wilderness_derived/
plus the manifest art/requests/wilderness_derived.board_atlas.json, which tools/build_board_atlas.py packs.

    python tools/derive_wilderness.py            # write the derived boards, previews and the manifest
    python tools/build_board_atlas.py build art/requests/wilderness_derived.board_atlas.json

What is derived and why (record: design/levels/wilderness_edk/INTEGRATION.md):
  tiling    every frame that is repeated edge to edge (floor tiles, trail bands, parallax strips) gets an INTEGER logical
            width (its native density becomes px / width), so repeats land on whole logical px: no hairline seams.
  ground    WLD_01's nine squares are "seamless intent only": each is inset 3 px (magenta frame spill), then made to tile
            with a half-period offset cross-fade (the visible edges come from the original's interior, the centre cross
            from the original, a wide smooth blend between them). 3x3 repeat previews are written for review.
  decals    feathered dirt/mud/litter/gravel/moss patches and an x-periodic trail band cut from the tiled materials, so
            terrain transitions are painted over the floor tile in the cached backdrop (current floor renderer: one tile).
  parallax  WLD_14A-C strips matted from magenta (tools/build_board_atlas.matte_magenta), separator rows removed, and
            each strip's two ends cross-faded over 12% of its width so it repeats without a seam.
  sky       one vertical gradient per set (A temperate, B golden, C cool mist): top colour picked by hand, horizon colour
            measured from the strip set's own far haze, so the separate sky layer matches the strips' lighting.
  particles leaves, grass seeds, dandelion fluff and firefly bodies from WLD_12 (magenta soft key). Glows, pollen and fog
            wisps are not used: their alpha cannot be recovered from RGB; the emitter draws them procedurally.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_board_atlas as B  # noqa: E402

SRC = ROOT / 'art/source/wilderness_edk_v1'
OUT = ROOT / 'art/sheets/wilderness_derived'
MAN = ROOT / 'art/requests/wilderness_derived.board_atlas.json'
PROV = json.loads((SRC / 'PROVENANCE.json').read_text()) if (SRC / 'PROVENANCE.json').exists() else {}

GROUND = [('grass', [24, 24, 385, 385]), ('forest_soil', [434, 24, 386, 385]), ('leaf_litter', [844, 24, 386, 385]),
          ('packed_dirt', [24, 434, 385, 385]), ('mud', [434, 434, 386, 385]), ('gravel', [845, 434, 385, 385]),
          ('moss', [24, 844, 385, 385]), ('rocky_earth', [434, 845, 386, 384]), ('sparse_grass', [845, 844, 385, 385])]
STRIPS = ['snow_peaks', 'rocky_mountains', 'rolling_hills', 'deciduous_treeline', 'conifer_treeline', 'near_woodland']
STRIP_RECTS = {
    'a': [[3, 16, 1768, 120], [3, 149, 1768, 132], [3, 322, 1768, 104], [3, 444, 1768, 129], [3, 583, 1768, 136], [3, 738, 1768, 146]],
    'b': [[3, 24, 1653, 113], [3, 152, 1653, 133], [3, 312, 1653, 117], [3, 441, 1653, 135], [3, 585, 1653, 140], [3, 742, 1653, 189]],
    'c': None,   # filled from the board (same layout family as B)
}
STRIP_H = [64, 84, 76, 92, 104, 128]           # logical heights (far -> near); scaled at native density, never upscaled
PARALLAX = [.08, .18, .32, .50, .65, .85]       # handoff starting values (camera_factor = 1 - parallax)
SKY_TOP = {'a': (118, 158, 204), 'b': (132, 156, 196), 'c': (128, 142, 158)}
PARTICLES = {
    'leaf': [[17, 32, 165, 108], [185, 28, 127, 119], [313, 27, 122, 121], [438, 33, 142, 108], [581, 47, 126, 80],
             [721, 18, 154, 136], [892, 19, 129, 125], [1040, 19, 116, 129], [1172, 19, 128, 133], [1309, 25, 119, 103],
             [1421, 28, 96, 116]],
    'seed': [[18, 337, 97, 97], [158, 351, 56, 82], [222, 337, 96, 105], [393, 341, 106, 94], [578, 363, 121, 81],
             [799, 328, 143, 124], [947, 355, 107, 95], [1042, 336, 96, 92]],
    'fluff': [[55, 473, 77, 89], [177, 476, 80, 87], [307, 476, 64, 90], [417, 470, 103, 92], [582, 480, 54, 86],
              [709, 482, 40, 51], [859, 478, 65, 88]],
    'firefly': [[41, 710, 110, 85], [192, 709, 107, 86], [363, 700, 117, 96], [545, 713, 116, 79], [730, 710, 79, 82],
                [884, 713, 97, 79]],
}
PART_SIZE = {'leaf': 7, 'seed': 8, 'fluff': 7, 'firefly': 5}   # logical px of the longer side


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(name, mode='RGB'):
    p = SRC / name
    exp = (PROV.get('files') or {}).get(name, {}).get('sha256') if isinstance(PROV.get('files'), dict) else None
    if exp and sha(p) != exp:
        raise SystemExit(f'{p}: SHA-256 mismatch (sources are immutable)')
    return np.asarray(Image.open(p).convert(mode))


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    tmp = p.with_name('.' + p.name + '.tmp')
    im.save(tmp, 'PNG')
    tmp.replace(p)
    return p


def smooth_ramp(n):
    t = np.linspace(0, 1, n)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------------------ ground
def make_tileable(a, blend=.30):
    """half-period offset cross-fade: edges from the offset copy (continuous across the wrap), centre from the original."""
    H, W = a.shape[:2]
    off = np.roll(np.roll(a, H // 2, 0), W // 2, 1).astype(np.float32)
    def w1(n):
        x = np.abs(np.linspace(-1, 1, n))
        return np.clip((1 - x) / blend, 0, 1) ** 1.5
    m = np.minimum(w1(H)[:, None], w1(W)[None, :])
    m = m * m * (3 - 2 * m)
    return np.clip(a.astype(np.float32) * m[..., None] + off * (1 - m[..., None]), 0, 255).astype(np.uint8)


def periodic_noise(h, w, seed, scale=24):
    """smooth noise, periodic in x (tiles along a repeat_x band)."""
    rng = np.random.default_rng(seed)
    gw, gh = max(2, w // scale), max(2, h // scale + 2)
    g = rng.random((gh, gw)).astype(np.float32)
    g = np.concatenate([g, g[:, :1]], 1)
    n = np.asarray(Image.fromarray(g).resize((w + w // gw, h), Image.BICUBIC))[:, :w]
    return (n - n.min()) / max(1e-6, n.max() - n.min())


def patch_mask(h, w, seed):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    n = periodic_noise(h, w, seed, 18)
    v = 1 - r + (n - .5) * .55
    return np.clip((v - .08) / .32, 0, 1)


def ground(board, pieces, report):
    tiles = {}
    for name, (x, y, w, h) in GROUND:
        sq = board[y + 3:y + h - 3, x + 3:x + w - 3]
        s = min(sq.shape[:2])
        sq = sq[:s, :s]
        t = make_tileable(sq)
        tiles[name] = t
        save(Image.fromarray(t, 'RGB').convert('RGBA'), f'ground_{name}.png')
        prev = np.tile(t, (3, 3, 1))
        Image.fromarray(prev).resize((s * 3 // 2, s * 3 // 2), Image.BOX).save(OUT / f'preview_tile3x3_{name}.jpg', quality=85)
        # seam check: mean abs difference across the wrap vs. inside the tile
        wrap = float(np.abs(t[:, 0].astype(int) - t[:, -1].astype(int)).mean() + np.abs(t[0].astype(int) - t[-1].astype(int)).mean()) / 2
        inner = float(np.abs(t[:, s // 2].astype(int) - t[:, s // 2 - 1].astype(int)).mean())
        report.append(f'ground {name}: {s}px tile, wrap step {wrap:.1f} vs interior step {inner:.1f}')
        pieces.append(dict(id=f'wld_ground_{name}', source=f'ground_{name}', rect=[0, 0, s, s], width=round(s / 4),
                           role='floor', keep='none', tags=['wilderness', 'ground', 'tile', 'seamless'],
                           notes='floor tile: {"sprite": id, "floor": true}; seamless by cross-fade (3x3 preview in art/sheets/wilderness_derived)'))
    # trail band (repeat_x): packed dirt with feathered, x-periodic edges; plus a grass-lip band for the far edge
    for name, src, hpx, seed in (('trail_dirt', 'packed_dirt', 150, 3), ('trail_mud', 'mud', 120, 5), ('trail_litter', 'leaf_litter', 130, 7)):
        t = tiles[src]
        s = t.shape[1]
        band = np.tile(t, (2, 1, 1))[:hpx]
        n = periodic_noise(hpx, s, seed, 20)
        y = np.linspace(0, 1, hpx)[:, None]
        edge = np.minimum(y, 1 - y) * 2
        a = np.clip((edge + (n - .5) * .5 - .12) / .30, 0, 1)
        save(Image.fromarray(np.dstack([band, (a * 255).astype(np.uint8)]), 'RGBA'), f'decal_{name}.png')
        pieces.append(dict(id=f'wld_decal_{name}', source=f'decal_{name}', rect=[0, 0, s, hpx], width=round(s / 4), role='floor_decal',
                           keep='none', tags=['wilderness', 'ground', 'transition', 'repeat_x'],
                           notes='background entry with "repeat_x": true across the floor band (feathered, x-periodic)'))
    for k, (name, src, w, h) in enumerate((('patch_dirt', 'packed_dirt', 520, 240), ('patch_dirt_small', 'forest_soil', 300, 140),
                                           ('patch_mud', 'mud', 420, 200), ('patch_litter', 'leaf_litter', 460, 220),
                                           ('patch_gravel', 'gravel', 380, 180), ('patch_moss', 'moss', 360, 170),
                                           ('patch_rocky', 'rocky_earth', 420, 200), ('patch_grass', 'grass', 440, 200))):
        t = tiles[src]
        big = np.tile(t, (2, 2, 1))[:h, :w]
        a = patch_mask(h, w, 11 + k)
        save(Image.fromarray(np.dstack([big, (a * 255).astype(np.uint8)]), 'RGBA'), f'decal_{name}.png')
        pieces.append(dict(id=f'wld_decal_{name}', source=f'decal_{name}', rect=[0, 0, w, h], width=round(w / 4, 2), role='floor_decal',
                           keep='all', tags=['wilderness', 'ground', 'transition', 'patch'],
                           notes='soft-edged material patch painted over the floor tile (background entry, pos = left/bottom)'))


# ---------------------------------------------------------------------------------------------------------- parallax
def strip_rects_from_board(px):
    rgb, a = B.matte_magenta(px)
    solid = a > .5
    prof = solid.mean(1)
    rows = prof > .02
    out, i = [], 0
    while i < len(rows):
        if rows[i]:
            j = i
            while j < len(rows) and rows[j]:
                j += 1
            if j - i > 40:
                out.append([3, i, px.shape[1] - 6, j - i])
            i = j
        else:
            i += 1
    return out


def clean_separator(rgb, a):
    """drop full-width separator rows (thin uniform lines between strips) at the strip's top/bottom."""
    H = a.shape[0]
    for side in (range(0, min(14, H)), range(H - 1, max(H - 15, -1), -1)):
        for y in side:
            row = rgb[y][a[y] > .5]
            if a[y].mean() > .9 and len(row) and row.std(0).mean() < 9:
                a[y] = 0
            else:
                break
    return rgb, a


def seam_fix(rgba, frac=.12):
    H, W = rgba.shape[:2]
    k = int(W * frac)
    t = smooth_ramp(k)[None, :, None]
    body = rgba[:, k:].astype(np.float32).copy()
    a_end, a_start = rgba[:, W - k:].astype(np.float32), rgba[:, :k].astype(np.float32)
    # premultiplied blend so silhouettes cross-fade without dark halos
    def pm(x):
        return np.dstack([x[..., :3] * x[..., 3:4] / 255, x[..., 3:4]])
    m = pm(a_end) * (1 - t) + pm(a_start) * t
    al = m[..., 3:4]
    rgb = np.where(al > 0, m[..., :3] * 255 / np.maximum(al, 1e-3), 0)
    body[:, -k:] = np.dstack([rgb, al])
    return np.clip(body, 0, 255).astype(np.uint8)


def parallax(pieces, report):
    for v in ('a', 'b', 'c'):
        px = load(f'WLD_14{v.upper()}.png')
        rects = STRIP_RECTS[v] or strip_rects_from_board(px)
        if len(rects) != 6:
            raise SystemExit(f'WLD_14{v.upper()}: expected 6 strips, found {len(rects)}')
        haze = []
        for i, (x, y, w, h) in enumerate(rects):
            sub = px[max(0, y - 2):y + h + 2, x:x + w]
            rgb, a = B.matte_magenta(sub)
            rgb, a = clean_separator(rgb, a)
            ys = np.nonzero(a.max(1) > .05)[0]
            rgb, a = rgb[ys.min():ys.max() + 1], a[ys.min():ys.max() + 1]
            rgba = np.dstack([rgb, a * 255]).astype(np.uint8)
            before = float(np.abs(rgba[:, 0, :3].astype(int) - rgba[:, -1, :3].astype(int)).mean())
            fixed = seam_fix(rgba)
            after = float(np.abs(fixed[:, 0, :3].astype(int) - fixed[:, -1, :3].astype(int)).mean())
            name = f'parallax_{v}_{STRIPS[i]}'
            save(Image.fromarray(fixed, 'RGBA'), f'{name}.png')
            report.append(f'parallax {v} {STRIPS[i]}: {fixed.shape[1]}x{fixed.shape[0]} px, end-to-end colour step {before:.1f} -> {after:.1f}')
            pieces.append(dict(id=f'wld_px_{v}_{STRIPS[i]}', source=name, rect=[0, 0, fixed.shape[1], fixed.shape[0]], width=round(fixed.shape[1] * STRIP_H[i] / fixed.shape[0]),
                               role='parallax', keep='none', tags=['wilderness', 'parallax', f'set_{v}', f'parallax_{PARALLAX[i]}'],
                               notes=f'motion layer: travel_factor 0, camera_factor {1 - PARALLAX[i]:.2f} (parallax {PARALLAX[i]}), repeat_x; ordinary weather haze, not Beyond Mist'))
            if i == 0:
                op = (a > .9)
                lum = rgb.mean(-1)
                sel = op & (lum > np.percentile(lum[op], 85))
                haze = np.median(rgb[sel], 0)
        top = np.array(SKY_TOP[v], np.float32)
        hz = np.array(haze, np.float32)
        Hs = 320
        t = smooth_ramp(Hs)[:, None] ** .8
        col = top[None] * (1 - t) + hz[None] * t
        img = np.repeat(col[:, None, :], 8, 1)
        save(Image.fromarray(np.dstack([img, np.full(img.shape[:2], 255.)]).astype(np.uint8), 'RGBA'), f'sky_{v}.png')
        report.append(f'sky {v}: top {tuple(int(c) for c in top)} -> horizon {tuple(int(c) for c in hz)} (measured haze)')
        pieces.append(dict(id=f'wld_sky_{v}', source=f'sky_{v}', rect=[0, 0, 8, Hs], height=320, role='sky', keep='none',
                           tags=['wilderness', 'sky', f'set_{v}'], notes='separate sky layer: background entry with repeat_x; 1 atlas px per logical px is ample for a smooth gradient'))


# --------------------------------------------------------------------------------------------------------- particles
def particles(pieces, report):
    px = load('WLD_12.png')
    tiles = []
    for kind, rects in PARTICLES.items():
        for i, (x, y, w, h) in enumerate(rects):
            sub = px[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4]
            rgb, a = B.matte_magenta(sub)
            a = B.isolate(a, 'main' if kind in ('leaf', 'firefly') else 'all')
            if kind == 'fluff':          # fine filaments: the magenta key leaves pink halos; neutralise the hue, keep the alpha
                l = rgb.mean(-1, keepdims=True)
                rgb = l * .85 + rgb * .15 + np.array([4, 2, 0])
            ys, xs = np.nonzero(a > 0)
            rgb, a = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            tiles.append((f'{kind}_{i:02d}', np.dstack([rgb * (a[..., None] > 0), a * 255]).astype(np.uint8)))
    # one board, shelf-packed (rects recorded for the manifest)
    pos, (W, H) = B.pack_shelves([(n, t.shape[1] + 8, t.shape[0] + 8) for n, t in tiles], maxw=2048)
    board = np.zeros((H, W, 4), np.uint8)
    for n, t in tiles:
        x, y = pos[n]
        board[y + 4:y + 4 + t.shape[0], x + 4:x + 4 + t.shape[1]] = t
        kind = n.split('_')[0]
        L = PART_SIZE[kind]
        size = {'width': L} if t.shape[1] >= t.shape[0] else {'height': L}
        pieces.append(dict(id=f'wld_fx_{n}', source='particles', rect=[x + 4, y + 4, t.shape[1], t.shape[0]], **size, role='particle',
                           keep='all', tags=['wilderness', 'particle', kind], blend='normal',
                           notes='emitter sprite (content/rules/ambient presets); drawn rotated/faded by the ambient emitter'))
    save(Image.fromarray(board, 'RGBA'), 'particles.png')
    report.append(f'particles: {len(tiles)} sprites (leaf {len(PARTICLES["leaf"])}, seed {len(PARTICLES["seed"])}, fluff '
                  f'{len(PARTICLES["fluff"])}, firefly {len(PARTICLES["firefly"])}); glows/pollen/fog wisps procedural')


def main():
    report = []
    ground_pieces, px_pieces, fx_pieces = [], [], []
    ground(load('WLD_01.png'), ground_pieces, report)
    parallax(px_pieces, report)
    particles(fx_pieces, report)
    sources = {}
    for P in ground_pieces + px_pieces + fx_pieces:
        k = P['source']
        if k not in sources:
            p = OUT / f'{k}.png'
            sources[k] = {'path': str(p.relative_to(ROOT)), 'sha256': sha(p), 'matte': 'alpha', 'ramp': [0, 255]}
    common = {'density': 1, 'native_max': 4}
    M = {'format': 'shadows2d.board_atlas/1', 'id': 'wilderness_derived', 'density': 4, 'library': 'art/sheets/wilderness_derived',
         '_notes': 'GENERATED by tools/derive_wilderness.py from the approved art/source/wilderness_edk_v1 boards (derived, not raw art). '
                   'Re-run the deriver, then build this manifest. Record: design/levels/wilderness_edk/INTEGRATION.md.',
         'sources': sources,
         'kits': [
             {'id': 'wld_ground_kit', 'atlas': 'art/atlases/prototype/wld_ground_kit_atlas.webp', 'json': 'art/atlases/prototype/wld_ground_kit.json',
              'im': 34, **common, 'notes': 'Wilderness ground: 9 seamless materials (density 4) + feathered transition decals.', 'pieces': ground_pieces},
             {'id': 'wld_parallax_kit', 'atlas': 'art/atlases/prototype/wld_parallax_kit_atlas.webp', 'json': 'art/atlases/prototype/wld_parallax_kit.json',
              'im': 35, **common, 'notes': 'Wilderness parallax sets A (temperate), B (golden), C (cool mist): 6 seam-repaired strips each + sky gradient.', 'pieces': px_pieces},
             {'id': 'wld_particles_kit', 'atlas': 'art/atlases/prototype/wld_particles_kit_atlas.webp', 'json': 'art/atlases/prototype/wld_particles_kit.json',
              'im': 36, **common, 'notes': 'Ambient emitter sprites (leaves, seeds, dandelion fluff, firefly bodies).', 'pieces': fx_pieces},
         ]}
    B.write_text_atomic(MAN, json.dumps(M, indent=1) + '\n')
    (OUT / 'derive_report.txt').write_text('\n'.join(report) + '\n')
    for r in report:
        print(' ', r)


if __name__ == '__main__':
    main()
