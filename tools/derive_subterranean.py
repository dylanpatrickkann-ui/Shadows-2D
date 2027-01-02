#!/usr/bin/env python3
"""Repeating surfaces of the Subterranean EDK (2027-01-01), derived from the approved boards: floor tiles, cave wall, stream, bank, rails and
parallax strips. Deterministic; reads only the hash-checked originals in art/source/subterranean_edk_2027_01_01/ and writes lossless RGBA
boards to art/sheets/subterranean_derived/ (generated, not committed) plus art/requests/subterranean_derived.board_atlas.json.

    python tools/derive_subterranean.py
    python tools/build_board_atlas.py build art/requests/subterranean_derived.board_atlas.json

Why: none of the boards' "repeating" pieces closes on itself (derive_report.json holds the step at the join before and after).
How: the two ends are laid over each other and cut along the path where they differ least (image quilting), with a 2 px feather. Every pixel
comes from the original at its own density: nothing is repainted, mirrored, blurred or scaled, so no ghosts of two cross-faded drawings.
  overlap   searched: the width at which the ends agree best
  tiles     closed first left to right, then top to bottom along a path that itself closes left to right
  widths    a whole number of logical px, so repeats meet without a hairline
  joins     the painted wall ends get a cut edge (alpha) that lies on the strip wherever it is placed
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

SRC = ROOT / 'art/source/subterranean_edk_2027_01_01'
OUT = ROOT / 'art/sheets/subterranean_derived'
MAN = ROOT / 'art/requests/subterranean_derived.board_atlas.json'
PKG = ROOT / 'art/requests/subterranean_edk_2027_01_01.board_atlas.json'
IM = 99
WALL_H = 184                # as in tools/subterranean_edk.py
M = json.loads(PKG.read_text())
PIECES = {p['id']: p for k in M['kits'] for p in k['pieces']}


def cut(pid, inset=0):
    """The approved piece as the kit has it, RGBA float at board density."""
    p = PIECES[pid]
    im, _ = B.Board.get(p['source'], M['sources'][p['source']]).cut(p['rect'], p.get('keep', 'all'), p.get('erase', ()), p.get('matte_opts'))
    a = np.asarray(im).astype(np.float32)
    return a[:, inset:a.shape[1] - inset] if inset else a


def pm(a):
    return np.dstack([a[..., :3] * a[..., 3:4] / 255, a[..., 3:4]])


def unpm(a):
    al = a[..., 3:4]
    return np.dstack([np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1e-3), 0), al])


def path(cost, closed=False):
    """Cheapest top-to-bottom path through a cost field (one column per row, steps of at most 1). closed: ends where it began."""
    H, W = cost.shape

    def run(c):
        acc, back = c.copy(), np.zeros((H, W), int)
        for y in range(1, H):
            p = np.stack([np.r_[np.inf, acc[y - 1, :-1]], acc[y - 1], np.r_[acc[y - 1, 1:], np.inf]])
            k = p.argmin(0)
            back[y] = k - 1
            acc[y] += p[k, np.arange(W)]
        return acc, back

    def trace(back, x):
        out = np.zeros(H, int)
        for y in range(H - 1, -1, -1):
            out[y] = x
            x += back[y, x]
        return out
    if not closed:
        acc, back = run(cost)
        x = int(acc[-1].argmin())
        return trace(back, x), float(acc[-1, x]) / H
    best = None
    for s in range(1, W - 1, 2):
        c = cost.copy()
        c[0] = np.inf
        c[0, s] = cost[0, s]
        acc, back = run(c)
        e = float(acc[-1, s])
        if best is None or e < best[1]:
            best = (trace(back, s), e)
    return best[0], best[1] / H


def difference(a, b):
    d = np.abs(a - b)
    return d[..., :3].mean(-1) + d[..., 3] * .8


def blend(a, b, seam, feather=2):
    """a left of the seam, b right of it (premultiplied)."""
    x = np.arange(a.shape[1])[None, :]
    t = np.clip((x - seam[:, None]) / (2 * feather) + .5, 0, 1)[..., None]
    return a * (1 - t) + b * t


def join(a, b, lo, hi, step=2):
    """b after a, overlapping by the width in [lo, hi] at which they agree best. Returns (picture, overlap, cost)."""
    a, b = pm(a), pm(b)
    best = None
    for k in range(lo, min(hi, a.shape[1], b.shape[1]), step):
        s, e = path(difference(a[:, -k:], b[:, :k]))
        e *= 1 + 12 / k                     # a wider overlap gives the path more room; no reward for a sliver
        if best is None or e < best[0]:
            best = (e, k, s)
    e, k, s = best
    return unpm(np.concatenate([a[:, :-k], blend(a[:, -k:], b[:, :k], s), b[:, k:]], 1)), k, e


def close_x(a, lo, hi, step=2, multiple=None):
    """a made to repeat left to right; multiple: the finished width is a multiple of it (whole logical px)."""
    W, p = a.shape[1], pm(a)
    best = None
    for k in range(lo, hi, 1 if multiple else step):
        if multiple and (W - k) % multiple:
            continue
        s, e = path(difference(p[:, W - k:], p[:, :k]))
        e *= 1 + 12 / k
        if best is None or e < best[0]:
            best = (e, k, s)
    e, k, s = best
    return unpm(np.concatenate([blend(p[:, W - k:], p[:, :k], s), p[:, k:W - k]], 1)), k, e


def close_y(a, lo, hi, multiple):
    """a (already closed left to right) made to repeat top to bottom along a path that closes left to right."""
    t = pm(a).transpose(1, 0, 2)
    H = t.shape[1]
    best = None
    for k in range(lo, hi):
        if (H - k) % multiple:
            continue
        c = difference(t[:, H - k:], t[:, :k])
        s, e = path(c)
        if best is None or e * (1 + 12 / k) < best[0]:
            best = (e * (1 + 12 / k), k, c)
    _, k, c = best
    s, e = path(c, closed=True)
    out = np.concatenate([blend(t[:, H - k:], t[:, :k], s), t[:, k:H - k]], 1)
    return unpm(out.transpose(1, 0, 2)), k, e


def wrap_step(a, axis=1):
    """Mean step across the repeat, against the mean step between neighbours inside."""
    p = pm(a)
    p = p if axis == 1 else p.transpose(1, 0, 2)
    return [round(float(difference(p[:, -1:], p[:, :1]).mean()), 1), round(float(difference(p[:, 1:], p[:, :-1]).mean()), 1)]


def save(a, name):
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8), 'RGBA')
    tmp = OUT / f'.{name}.tmp'
    im.save(tmp, 'PNG')
    tmp.replace(OUT / f'{name}.png')
    return im


def main():
    pieces, report = [], {}

    def add(pid, a, width, role, notes, tags=(), keep='none', **k):
        im = save(a, pid)
        if 'tile' in tags or 'repeat_x' in tags:
            k['wrap'] = 'xy' if 'tile' in tags else 'x'
        pieces.append({'id': pid, 'source': pid, 'rect': [0, 0, im.width, im.height], 'width': width, 'role': role, 'keep': keep,
                       'tags': ['subterranean', 'not_beyond', *tags], 'family': 'surfaces', 'collision': {'solid': False}, 'notes': notes, **k})

    for n in ('dust', 'bedrock', 'damp'):                   # the painted squares: 2 px rim of the backing's spill left out
        a = cut(f'sub_floor_{n}')
        a = a[3:-3, 3:-3]
        a[..., 3] = 255
        x, kx, ex = close_x(a, 50, 120, multiple=4)
        t, ky, ey = close_y(x, 50, 120, 4)
        report[f'sub_tile_{n}'] = {'from': f'sub_floor_{n}', 'overlap': [kx, ky], 'cut_cost': [round(ex, 1), round(ey, 1)],
                                   'step_across_repeat_before': [wrap_step(a), wrap_step(a, 0)], 'after': [wrap_step(t), wrap_step(t, 0)]}
        add(f'sub_tile_{n}', t, t.shape[1] // 4, 'floor', 'floor tile: {"sprite": id, "floor": true}; closes in both directions', ['tile', 'repeat'])

    den = (cut('sub_wall_straight_a').shape[0]) / WALL_H     # source px per logical px, the same for the strip and its ends
    A, Bw = cut('sub_wall_straight_a', 3), cut('sub_wall_straight_b', 3)
    h = min(A.shape[0], Bw.shape[0])
    A, Bw = A[-h:], Bw[-h:]
    before = [round(float(difference(pm(A)[:, -1:], pm(Bw)[:, :1]).mean()), 1), round(float(difference(pm(Bw)[:, -1:], pm(A)[:, :1]).mean()), 1)]
    ab, k1, e1 = join(A, Bw, 60, 260, 4)
    strip, k2, e2 = close_x(ab, 60, 260, 4)
    report['sub_wall_strip'] = {'from': ['sub_wall_straight_a', 'sub_wall_straight_b'], 'overlap': [k1, k2], 'cut_cost': [round(e1, 1), round(e2, 1)],
                                'step_at_joins_before': before, 'after': wrap_step(strip)}
    wl = round(strip.shape[1] / den)
    add('sub_wall_strip', strip, wl, 'wall', 'cave wall: background entry with repeat_x; no collision, the room\'s walk line keeps people off it', ['wall', 'repeat_x'])
    for side in ('left', 'right'):                           # the ends: a rough cut edge that lies over the strip at any place
        a = cut(f'sub_wall_{side}_end')
        a = a[:, :-3] if side == 'left' else a[:, 3:]
        H, W = a.shape[:2]
        k = 120
        e = a[:, W - k:] if side == 'left' else a[:, :k][:, ::-1]
        g = ndi.gaussian_filter(e[..., :3].mean(-1), 1.2)
        ink = ndi.gaussian_filter(np.clip(70 - g, 0, None), 1)            # follow the painted cracks: dark pixels are cheap
        s, _ = path(40 - np.minimum(ink, 40) + 1e-3)
        t = np.clip((s[:, None] - np.arange(k)[None]) / 5 + .5, 0, 1)
        e = e.copy()
        e[..., 3] *= t
        a[:, W - k:] = e if side == 'left' else a[:, W - k:]
        if side == 'right':
            a[:, :k] = e[:, ::-1]
        add(f'sub_wall_{side}_join', a, round(W / den, 2), 'wall', 'end of the cave wall, laid over sub_wall_strip: its cut edge follows the painted cracks', ['wall'], keep='all')

    for pid, src, lo, hi, tags in (('sub_stream_strip', 'sub_water_stream_static', 50, 200, ['water', 'baked_water']), ('sub_bank_strip', 'sub_bank_straight', 50, 200, ['bank'])):
        a = cut(src, 3)
        t, k, e = close_x(a, lo, hi)
        d = cut(src).shape[1] / PIECES[src]['width']
        report[pid] = {'from': src, 'overlap': k, 'cut_cost': round(e, 1), 'step_across_repeat_before': wrap_step(a), 'after': wrap_step(t)}
        add(pid, t, round(t.shape[1] / d), 'decal', 'background entry with repeat_x; a picture only, water and its collision are authored in the room', [*tags, 'repeat_x'])

    a = cut('sub_rail_straight', 2)                          # repeats after whole sleepers: the overlap is searched round one sleeper's distance
    t, k, e = close_x(a, 30, 150, 1)
    d = cut('sub_rail_straight').shape[1] / PIECES['sub_rail_straight']['width']
    report['sub_rail_strip'] = {'from': 'sub_rail_straight', 'overlap': k, 'cut_cost': round(e, 1), 'step_across_repeat_before': wrap_step(a), 'after': wrap_step(t)}
    add('sub_rail_strip', t, round(t.shape[1] / d), 'decal', 'track: background entry with repeat_x', ['rail', 'repeat_x'])

    for n in ('far', 'mid', 'ceiling'):
        a = cut(f'sub_parallax_{n}', 3)
        t, k, e = close_x(a, 60, 320, 4)
        d = cut(f'sub_parallax_{n}').shape[1] / PIECES[f'sub_parallax_{n}']['width']
        report[f'sub_backdrop_{n}'] = {'from': f'sub_parallax_{n}', 'overlap': k, 'cut_cost': round(e, 1), 'step_across_repeat_before': wrap_step(a), 'after': wrap_step(t)}
        add(f'sub_backdrop_{n}', t, round(t.shape[1] / d), 'background', 'parallax strip: background entry with motion, camera_factor = 1 - parallax, repeat_x', ['parallax', 'repeat_x'])

    for p in pieces:                                         # repeated three times, for the eye
        if 'repeat_x' in p['tags'] or 'tile' in p['tags']:
            im = Image.open(OUT / f"{p['id']}.png")
            r = np.tile(np.asarray(im), (3 if 'tile' in p['tags'] else 1, 3, 1))
            im = Image.alpha_composite(Image.new('RGBA', (r.shape[1], r.shape[0]), (24, 21, 27, 255)), Image.fromarray(r, 'RGBA')).convert('RGB')
            im.thumbnail((1500, 1500))
            im.save(OUT / f"preview_repeat_{p['id']}.jpg", quality=84)
    (OUT / 'derive_report.json').write_text(json.dumps(report, indent=1) + '\n')
    man = {'format': 'shadows2d.board_atlas/1', 'id': 'subterranean_derived', 'library': 'art/sheets/subterranean_derived',
           '_notes': 'GENERATED by tools/derive_subterranean.py. Do not edit.',
           'sources': {p['id']: {'path': f"art/sheets/subterranean_derived/{p['id']}.png", 'matte': 'alpha', 'ramp': [0, 255],
                                 'sha256': hashlib.sha256((OUT / f"{p['id']}.png").read_bytes()).hexdigest()} for p in pieces},
           'casts': [],
           'kits': [{'id': 'sub_surfaces_kit', 'atlas': 'art/atlases/prototype/sub_surfaces_kit_atlas.webp', 'json': 'art/atlases/prototype/sub_surfaces_kit.json', 'im': IM,
                     'density': 1, 'native_max': 4.0, 'notes': 'Subterranean EDK v1: repeating surfaces derived from the approved boards (tools/derive_subterranean.py).', 'pieces': pieces}]}
    B.write_text_atomic(MAN, json.dumps(man, indent=1) + '\n')
    for k, v in report.items():
        print(k, json.dumps(v))


if __name__ == '__main__':
    main()
