#!/usr/bin/env python3
"""Cut a source-art handoff into the master art library and an engine atlas, from a crop manifest.

    python tools/cut_library_pieces.py art/requests/alex_bedroom_extraction.json

The manifest (format shadows2d.art_extraction/1) lists every piece as a rectangle on an untouched board in
art/source/. For each piece:
  1. Matte removal. "magenta": key out the magenta backing everywhere in the rect (open apertures included), widen
     the key one pixel into anti-aliased fringe, then despill remaining magenta tint (e.g. through window glass).
     "border": flood-fill from the rect border through pixels within TOL of the panel colour, so dark outlines
     and dark clothing inside the object survive (same approach as tools/cut_env_pieces.py).
     "none": keep the rectangle opaque (tiles, painted backdrops such as a skyline).
     Optional per piece: "knockout": "cool" makes bluish glass/sky pixels transparent (a day window becomes a frame
     the room's night exterior shows through); "derive": {"from": id, "op": "lid_fold", ...} builds a derivative
     from another piece instead of cutting (see derive()); "squash": f scales a floor decal's world height by f
     (rugs and runners seen at the oblique floor angle).
  2. Trim to the visible bounds (optional 90-degree rotation).
  3. Library copy at full source resolution: <library>/full/<id>.png  (icon / inspection source; never resized).
  4. World sprite (unless world:false): scaled to its target size in engine px (Alex = 66) with premultiplied box
     resampling and hard alpha at 128 -> <library>/world/<id>.png. scale_group / pair members share the lead's
     scale; pair members also share one canvas, aligned left / center / base (base = centroid of the lowest rows),
     so state swaps (door, window, lamp, chair, stereo) never jump.
  5. World sprites are packed into the atlas PNG + JSON (frames {x,y,w,h,role,im,src}, like haven_kit.json).
  6. <library>/library.json records provenance, class, tags, sizes and Emera candidates; preview_world.png shows
     every world sprite at 3x for review.
Outputs are generated: re-run the tool instead of editing them. Source boards are only read.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
TOL = 14
PAD = 4


def load(path, cache={}):
    if path not in cache:
        cache[path] = np.asarray(Image.open(ROOT / path).convert('RGB')).astype(np.int16)
    return cache[path]


def matte_magenta(sub):
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    mag = np.minimum(r, b) - g
    key = (mag > 90) & (r > 160) & (b > 160)
    fringe = ndi.binary_dilation(key, iterations=1) & (mag > 35)
    alpha = ~(key | fringe)
    rgb = sub.copy()
    spill = np.clip(mag - 25, 0, None)          # pull magenta-tinted pixels back toward neutral
    rgb[..., 0] -= spill
    rgb[..., 2] -= spill
    return np.clip(rgb, 0, 255), alpha


def matte_border(sub, tol=TOL):
    edge = np.concatenate([sub[:2].reshape(-1, 3), sub[-2:].reshape(-1, 3), sub[:, :2].reshape(-1, 3), sub[:, -2:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    near = np.abs(sub - bg).max(-1) <= tol
    lab, _ = ndi.label(near)
    border_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    out = np.isin(lab, list(border_labels))
    alpha = ~out
    lab2, n = ndi.label(alpha)                    # drop specks (label anti-aliasing, panel noise)
    if n:
        sizes = ndi.sum(alpha, lab2, range(1, n + 1))
        keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s >= max(12, 0.01 * sizes.max())])
        alpha &= keep
    return sub, alpha


def matte_none(sub):
    return sub, np.ones(sub.shape[:2], bool)


def knockout_cool(rgb, alpha):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = (r + g + b) / 3
    glass = ((b - r > 12) & (b > 110)) | ((b >= r - 4) & (lum > 95) & (np.abs(r - g) < 22))  # sky + pale blue-grey towers
    glass = ndi.binary_opening(glass, iterations=1) | ((b - r > 12) & (b > 110))
    return alpha & ~glass


def derive(piece, full):
    """Derivative art from an already-cut piece (never from the board), at full resolution.
    lid_fold: the top `lid_frac` of the sprite is the lid; it folds in at the middle, the centre dropping `drop` px
    (fraction of the sprite height). The space it vacates inside the lid outline is filled with the interior colour,
    so the body, footprint and base stay identical to the source piece (state swaps never move)."""
    d = piece['derive']
    src = np.asarray(full[d['from']]).copy()
    if d['op'] != 'lid_fold':
        raise SystemExit(f"{piece['id']}: unknown derive op {d['op']}")
    h, w = src.shape[:2]
    lid = int(round(h * d.get('lid_frac', .3)))
    drop = int(round(h * d.get('drop', .12)))
    out = src.copy()
    a = src[..., 3] > 0
    xs = np.nonzero(a[:lid].any(0))[0]
    x0, x1 = xs.min(), xs.max()
    mid = (x0 + x1) / 2
    inner = np.array(d.get('interior', [26, 24, 20]), np.uint8)
    out[:lid][a[:lid]] = np.r_[inner, 255]                 # vacated lid area reads as the dark inside
    for x in range(x0, x1 + 1):
        k = int(round(drop * (1 - abs(x - mid) / max(1, mid - x0))))
        col = src[:lid, x]
        for y in range(lid):
            if col[y, 3] and y + k < h:
                out[y + k, x] = col[y]
    return Image.fromarray(out, 'RGBA')


def cut(piece, sheets):
    sh = sheets[piece['sheet']]
    a = load(sh['path'])
    x, y, w, h = piece['rect']
    x0, y0 = max(0, x - PAD), max(0, y - PAD)
    sub = a[y0:y + h + PAD, x0:x + w + PAD]
    mode = piece.get('matte') or sh['matte']
    rgb, alpha = matte_border(sub, piece.get('tol', TOL)) if mode == 'border' else {'magenta': matte_magenta, 'none': matte_none}[mode](sub)
    if piece.get('knockout') == 'cool':
        alpha = knockout_cool(rgb, alpha)
    if mode == 'none':                            # exact rectangle, no padding
        rgb, alpha = rgb[y - y0:y - y0 + h, x - x0:x - x0 + w], alpha[y - y0:y - y0 + h, x - x0:x - x0 + w]
    ys, xs = np.nonzero(alpha)
    if not len(ys):
        raise SystemExit(f"{piece['id']}: nothing left after matte removal")
    rgb, alpha = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rgba = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    if piece.get('rotate'):
        im = im.rotate(piece['rotate'], expand=True)
    return im


def scale_img(im, s):
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    a = np.asarray(im).astype(np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    chans = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.BOX)) for i in range(4)]
    al = chans[3]
    rgb = np.dstack([np.where(al > 1e-4, c / np.maximum(al, 1e-4), 0) for c in chans[:3]])
    hard = (al >= .5)
    out = np.dstack([np.clip(rgb * 255, 0, 255), hard * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def anchor_x(im, mode):
    if mode == 'left':
        return 0
    if mode == 'center':
        return im.width / 2
    a = np.asarray(im)[..., 3] > 0                 # base: centroid of the lowest 15% of rows
    rows = max(1, int(im.height * .15))
    ys, xs = np.nonzero(a[-rows:])
    return float(xs.mean()) if len(xs) else im.width / 2


def main():
    man_path = Path(sys.argv[1] if len(sys.argv) > 1 else 'art/requests/alex_bedroom_extraction.json')
    M = json.loads((ROOT / man_path).read_text())
    lib = ROOT / M['library']
    (lib / 'full').mkdir(parents=True, exist_ok=True)
    (lib / 'world').mkdir(parents=True, exist_ok=True)
    ids = [p['id'] for p in M['pieces']]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise SystemExit(f'duplicate ids: {sorted(dup)}')

    full = {}
    for p in sorted(M['pieces'], key=lambda q: 'derive' in q):   # derivatives after their sources
        full[p['id']] = derive(p, full) if 'derive' in p else cut(p, M['sheets'])
        full[p['id']].save(lib / 'full' / f"{p['id']}.png")

    # scale per group: lead = the member with a size; a piece without group or size uses its own size
    groups = {}
    for p in M['pieces']:
        g = p.get('pair') or p.get('scale_group') or p['id']
        groups.setdefault(g, []).append(p)
    scale = {}
    for g, mem in groups.items():
        lead = next((m for m in mem if m.get('size')), None)
        if lead is None:
            if any(m.get('world', True) for m in mem):
                raise SystemExit(f'group {g}: no member has a size')
            continue
        im, sz = full[lead['id']], lead['size']
        s = sz['h'] / im.height if 'h' in sz else sz['w'] / im.width
        for m in mem:
            scale[m['id']] = s

    world = {}
    for p in M['pieces']:
        if p.get('world', True):
            world[p['id']] = scale_img(full[p['id']], scale[p['id']])
            if p.get('squash'):                    # floor decals seen at the oblique floor angle: height x squash
                im = world[p['id']]
                world[p['id']] = scale_img(full[p['id']].resize((full[p['id']].width, max(1, round(full[p['id']].height * p['squash']))), Image.BOX), scale[p['id']])
    for g, mem in groups.items():                  # pairs share a canvas
        mem = [m for m in mem if m.get('pair') and m['id'] in world]
        if len(mem) < 2:
            continue
        ax = {m['id']: anchor_x(world[m['id']], m.get('align', 'center')) for m in mem}
        L = max(ax.values()); R = max(world[i].width - ax[i] for i in ax); Hh = max(world[i].height for i in ax)
        W = int(np.ceil(L + R))
        for i in ax:
            c = Image.new('RGBA', (W, Hh))
            c.paste(world[i], (int(round(L - ax[i])), Hh - world[i].height))
            world[i] = c
    for i, im in world.items():
        im.save(lib / 'world' / f'{i}.png')

    # pack (shelves, tallest first)
    A = M['atlas']; AW = A['width']
    order = sorted(world, key=lambda i: (-world[i].height, i))
    x = y = sh_h = 0; pos = {}
    for i in order:
        w, h = world[i].size
        if x + w > AW:
            x, y, sh_h = 0, y + sh_h + 2, 0
        pos[i] = (x, y); x += w + 2; sh_h = max(sh_h, h)
    atlas = Image.new('RGBA', (AW, y + sh_h))
    for i, (px, py) in pos.items():
        atlas.paste(world[i], (px, py))
    atlas.save(ROOT / A['png'], optimize=True)
    pieces = {p['id']: p for p in M['pieces']}
    frames = {}
    for i in sorted(pos):
        p = pieces[i]
        frames[i] = {'x': pos[i][0], 'y': pos[i][1], 'w': world[i].width, 'h': world[i].height,
                     'role': p.get('role', 'prop'), 'im': A['im'],
                     'src': ['derived:' + p['derive']['from']] if 'derive' in p else [Path(M['sheets'][p['sheet']]['path']).name] + p['rect']}
    (ROOT / A['json']).write_text(json.dumps({'_notes': f'GENERATED by tools/cut_library_pieces.py from {man_path}. Frames are native game size (scale 1), drawn bottom-centre.', 'frames': frames}, indent=1) + '\n')

    entries = []
    for p in M['pieces']:
        i = p['id']
        src = {'derived_from': p['derive']['from'], 'op': p['derive']['op']} if 'derive' in p else {'file': M['sheets'][p['sheet']]['path'], 'rect': p['rect']}
        e = {'id': i, 'class': p['class'], 'tags': p.get('tags', []), 'source': src,
             'full': {'path': f"{M['library']}/full/{i}.png", 'w': full[i].width, 'h': full[i].height}}
        if i in world:
            e['world'] = {'frame': i, 'atlas': A['json'], 'w': world[i].width, 'h': world[i].height, 'scale': round(scale[i], 5)}
        for k in ('pair', 'scale_group', 'emera_candidate', 'notes', 'rotate', 'knockout', 'matte', 'squash'):
            if k in p:
                e[k] = p[k]
        entries.append(e)
    (lib / 'library.json').write_text(json.dumps({'_notes': f'GENERATED by tools/cut_library_pieces.py from {man_path}. Classes and tags are recommendations ({M.get("library_notes", "design/levels/level4_bedroom/MASTER_LIBRARY.md")}): art does not confirm any item, recipe, stat or ownership.', 'skipped': M.get('skipped', []), 'pieces': entries}, indent=1) + '\n')

    # review sheet: every world sprite at 3x on mid grey with its id
    cols, cw, chh = 6, 170, 0
    cells = []
    for i in sorted(world):
        im = world[i].resize((world[i].width * 3, world[i].height * 3), Image.NEAREST)
        cells.append((i, im))
    rows = [cells[k:k + cols] for k in range(0, len(cells), cols)]
    heights = [max(min(im.height, 330) for _, im in r) + 18 for r in rows]
    prev = Image.new('RGB', (cols * cw * 2, sum(heights)), (92, 92, 100)); d = ImageDraw.Draw(prev); yy = 0
    for r, hh in zip(rows, heights):
        for k, (i, im) in enumerate(r):
            prev.paste(im, (k * cw * 2 + 4, yy + 14), im); d.text((k * cw * 2 + 4, yy + 2), f'{i} {world[i].width}x{world[i].height}', fill=(255, 255, 210))
        yy += hh
    prev.save(lib / 'preview_world.png')
    print(f'{len(full)} library pieces ({len(world)} world sprites) -> {M["library"]}; atlas {A["png"]} {atlas.size[0]}x{atlas.size[1]}')


if __name__ == '__main__':
    main()
