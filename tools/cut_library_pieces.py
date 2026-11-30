#!/usr/bin/env python3
"""Cut a source-art handoff into the master art library and an engine atlas, from a crop manifest.

    python tools/cut_library_pieces.py art/requests/alex_bedroom_extraction.json

The manifest (format shadows2d.art_extraction/1) lists every piece as a rectangle on an untouched board in
art/source/. For each piece:
  1. Matte removal. "magenta": key out the magenta backing everywhere in the rect (open apertures included), widen
     the key one pixel into anti-aliased fringe, then despill remaining magenta tint (e.g. through window glass).
     "border": flood-fill from the rect border through pixels within TOL of the panel colour, so dark outlines
     and dark clothing inside the object survive (same approach as tools/cut_env_pieces.py).
     "alpha_soft": RGBA boards with painted soft alpha (mist, clouds) keep it as is (pair with "soft_alpha": true).
     "none": keep the rectangle opaque (tiles, painted backdrops such as a skyline).
     Optional per piece: "erase": [[x, y, w, h], ...] clears board rects of a neighbouring piece inside the rect;
     "dark_key": n also clears near-black board pixels (max channel <= n) enclosed by a lamp halo;
     "keep": "largest" keeps only the largest connected part (drops slivers of neighbours);
     "knockout": "cool" makes bluish glass/sky pixels transparent (a day window becomes a frame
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


def load(path, cache={}, rgba=False):
    k = (path, rgba)
    if k not in cache:
        cache[k] = np.asarray(Image.open(ROOT / path).convert('RGBA' if rgba else 'RGB')).astype(np.int16)
    return cache[k]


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


def matte_skyfill(sub, tol=10):
    """Painted parallax strips with a baked sky (Level 5): grow the sky from the top edge through neighbours that
    differ by <= tol (follows the gradient, stops at building outlines), then keep only opaque parts that touch the
    bottom edge (buildings stand on it; stars, moon and cloud specks inside the sky drop out)."""
    h, w = sub.shape[:2]
    sky = np.zeros((h, w), bool)
    sky[0] = True
    for y in range(1, h):
        up = sky[y - 1] & (np.abs(sub[y] - sub[y - 1]).max(-1) <= tol)
        row = up.copy()
        for _ in range(2):                                   # spread sideways along the row
            nb = np.zeros(w, bool)
            nb[1:] |= row[:-1] & (np.abs(sub[y, 1:] - sub[y, :-1]).max(-1) <= tol)
            nb[:-1] |= row[1:] & (np.abs(sub[y, :-1] - sub[y, 1:]).max(-1) <= tol)
            row |= nb
        sky[y] = row
    alpha = ~sky
    lab, n = ndi.label(alpha)
    if n:
        keep = set(np.unique(lab[-1])) - {0}
        alpha = np.isin(lab, list(keep))
    return sub, alpha


def matte_alpha(sub, threshold=110):
    """RGBA boards (Level 5 Beyond sheets): the board's own alpha, minus magenta-tinted fringe, despilled."""
    rgb, a = sub[..., :3].copy(), sub[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mag = np.minimum(r, b) - g
    alpha = (a > threshold) & ~((mag > 70) & (r > 150) & (b > 150))
    spill = np.clip(mag - 25, 0, None)
    rgb[..., 0] -= spill
    rgb[..., 2] -= spill
    return np.clip(rgb, 0, 255), alpha


def matte_alpha_soft(sub):
    """Clean RGBA boards with painted soft edges (Haven atmospheric layers: mist, cloud banks): keep the board's own
    alpha as 0..1 (no hard key, so fine mist survives); colour under alpha 0 is zeroed. Use with "soft_alpha": true."""
    rgb, a = sub[..., :3].copy(), sub[..., 3].astype(np.float32) / 255
    a[a < 6 / 255] = 0
    rgb[a == 0] = 0
    return rgb, a


def matte_luma(sub):
    """Light line art on a dark board (Evan's sketched hallucinations): alpha from brightness above the board,
    soft (0..1 float); colour becomes the paper-white line colour. Use with "soft_alpha": true."""
    rgb = sub[..., :3].astype(np.float32)
    lum = rgb.mean(-1)
    bgl = np.percentile(lum, 35)
    a = np.clip((lum - bgl - 6) / 110, 0, 1)
    return np.clip(rgb * 0 + np.array([232, 228, 218]), 0, 255).astype(np.int16), a


def matte_glow(sub):
    """Bright art on a black board (Alex's black/red hallucinations): soft alpha from the brightest channel above
    the board, source colour kept (normalised up so faint pixels keep their hue). Use with "soft_alpha": true."""
    rgb = sub[..., :3].astype(np.float32)
    mx = rgb.max(-1)
    bg = np.percentile(mx, 30)
    a = np.clip((mx - bg - 8) / 120, 0, 1)
    col = rgb / np.maximum(mx[..., None], 1) * np.maximum(mx[..., None], 140)
    return np.clip(col, 0, 255).astype(np.int16), a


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
    if d['op'] == 'relabel':
        return relabel(full[d['from']], d)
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


def relabel(im, d):
    """Replace generated board text (e.g. out-of-Haven destinations on a departures board): each "blank" rect
    (x, y, w, h in full-resolution piece px) is filled with the colour sampled at its left edge, then "lines" of new
    text are drawn there with PIL's bitmap font, scaled to the rect height. Source boards are untouched."""
    from PIL import ImageFont
    out = im.copy()
    g = ImageDraw.Draw(out)
    font = ImageFont.load_default()
    for (x, y, w, h), text in zip(d['blank'], d['lines']):
        col = out.getpixel((max(0, x - 1), y + h // 2))
        g.rectangle([x, y, x + w - 1, y + h - 1], fill=col)
        if not text:
            continue
        tw, th = g.textbbox((0, 0), text, font=font)[2:]
        t = Image.new('RGBA', (tw + 2, th + 2))
        ImageDraw.Draw(t).text((1, 0), text, font=font, fill=tuple(d.get('color', [236, 214, 150])) + (255,))
        k = max(1, int((h * .8) // max(1, th)))
        t = t.resize((t.width * k, t.height * k), Image.NEAREST)
        if t.width > w:
            t = t.resize((w, max(1, round(t.height * w / t.width))), Image.NEAREST)
        out.paste(t, (x + 2, y + (h - t.height) // 2), t)
    return out


def cut(piece, sheets):
    sh = sheets[piece['sheet']]
    mode = piece.get('matte') or sh['matte']
    a = load(sh['path'], rgba=mode in ('alpha', 'alpha_soft'))
    x, y, w, h = piece['rect']
    pad = 0 if mode in ('none', 'skyfill') else PAD
    x0, y0 = max(0, x - pad), max(0, y - pad)
    sub = a[y0:y + h + pad, x0:x + w + pad]
    if mode == 'border':
        rgb, alpha = matte_border(sub, piece.get('tol', TOL))
    elif mode == 'skyfill':
        rgb, alpha = matte_skyfill(sub, piece.get('tol', 10))
    else:
        rgb, alpha = {'magenta': matte_magenta, 'none': matte_none, 'alpha': matte_alpha, 'alpha_soft': matte_alpha_soft, 'luma': matte_luma, 'glow': matte_glow}[mode](sub)
    for ex, ey, ew, eh in piece.get('erase', []):  # board rects of a neighbouring piece inside this rect
        ys_, xs_ = np.mgrid[y0:y0 + alpha.shape[0], x0:x0 + alpha.shape[1]]
        alpha = np.where((xs_ >= ex) & (xs_ < ex + ew) & (ys_ >= ey) & (ys_ < ey + eh), 0, alpha)
    if piece.get('dark_key'):                    # enclosed board background inside a painted lamp halo (flood fill can't reach it)
        alpha = alpha & (rgb.max(-1) > piece['dark_key'])
    if piece.get('keep') == 'largest':           # only the largest part (2 px bridging): drops neighbours' slivers
        solid = (alpha > 0.1) if alpha.dtype != bool else alpha
        lab, n = ndi.label(ndi.binary_dilation(solid, iterations=2))
        if n > 1:
            big = 1 + int(np.argmax(ndi.sum(solid, lab, range(1, n + 1))))
            alpha = np.where(lab == big, alpha, 0 if alpha.dtype != bool else False)
    if piece.get('knockout') == 'cool':
        alpha = knockout_cool(rgb, alpha)
    if mode == 'none':                            # exact rectangle, no padding
        rgb, alpha = rgb[y - y0:y - y0 + h, x - x0:x - x0 + w], alpha[y - y0:y - y0 + h, x - x0:x - x0 + w]
    if mode == 'skyfill':                         # keep the full strip width so repeats tile at the authored period
        ys = np.nonzero(alpha.any(1))[0]
        rgb, alpha = rgb[ys.min():], alpha[ys.min():]
    else:
        ys, xs = np.nonzero(alpha > (0.08 if alpha.dtype != bool else 0))
        if not len(ys):
            raise SystemExit(f"{piece['id']}: nothing left after matte removal")
        rgb, alpha = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rgba = np.dstack([rgb, np.clip(alpha * 255, 0, 255)]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    if piece.get('rotate'):
        im = im.rotate(piece['rotate'], expand=True)
    return im


def scale_img(im, s, soft=False):
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    a = np.asarray(im).astype(np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    chans = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.BOX)) for i in range(4)]
    al = chans[3]
    rgb = np.dstack([np.where(al > 1e-4, c / np.maximum(al, 1e-4), 0) for c in chans[:3]])
    hard = al if soft else (al >= .5)
    out = np.dstack([np.clip(rgb * 255, 0, 255), np.clip(hard * 255, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def anchor_x(im, mode):
    if mode == 'left':
        return 0
    if mode == 'center':
        return im.width / 2
    if mode == 'right':
        return im.width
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
            world[p['id']] = scale_img(full[p['id']], scale[p['id']], p.get('soft_alpha', False))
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
                     **{k: p[k] for k in ('pool', 'blend', 'emissive', 'kind') if k in p},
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
