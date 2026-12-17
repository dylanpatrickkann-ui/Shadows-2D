#!/usr/bin/env python3
"""Normalise a character animation board (or several boards) into an engine atlas (112 px cells, feet x56 y108).

    python tools/cut_character_sheet.py art/requests/rose_sheet.json
    python tools/cut_character_sheet.py art/requests/rose_sheet.json

Manifest (shadows2d.character_sheet/1): "source" board (magenta backing), "height" = standing height in engine px
measured on the "reference" frame, and "frames": [{"name", "rect"}] in playback order. Every frame:
  1. matte: magenta key + 1 px fringe + despill (same matte as tools/cut_library_pieces.py), or "border" (flood fill
     from the rect border through the panel colour within "tol"; dark illustrated boards),
  2. one shared scale per source board (reference frame's visible height -> "height", or an explicit "scale"),
     premultiplied box resample, hard alpha,
  3. placed in its cell with the lowest opaque row on y = ay-1 and the base (centroid of the lowest 15% of rows) on x = ax.
Multi-board form (2026-11-29, Rose): "sources": {key: {"path", "matte": "magenta"|"border"|"alpha", "threshold" (alpha only), "tol",
"scale" | "height" + "reference"}} and per frame "source": key. Optional per frame: "clip": [x0, x1] (board x range
kept, e.g. to leave a door or terminal drawn beside the figure behind), per source "deshadow": true (clear the grey
ground-shadow bar painted under the boots, bottom 8 rows only), "keep": "main" (keep only the largest
connected part and parts overlapping its box: drops detached FX marks, floor props, falling phones).
"res" (default 1): atlas pixels per logical pixel. A res-2 sheet uses cell 224 / ax 112 / ay 216 and "height" in
atlas px (2 x the engine height); the engine draws it at logical size (design/rules/render-scale.md).
per frame "erase": [[x0, y0, x1, y1], ...] board boxes cleared before "keep" (a row label overlapping the rect).
"deferred": [...] lists reviewed rects that are deliberately NOT emitted (combat rows, prop composites); they are
copied into the report so nothing is silently dropped.
Writes the atlas PNG, adds/updates the "<id>" entry in art/atlases/prototype/atlas_meta.json (names + "anims"), and a
review strip + per-frame report in <library>/. Frames that overflow the cell are reported and fail the run.
The source boards are only read.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut_library_pieces import matte_alpha, matte_magenta, matte_border, scale_img, anchor_x  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def keep_main(alpha):
    lab, n = ndi.label(alpha)
    if n < 2:
        return alpha
    sizes = ndi.sum(alpha, lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    ys, xs = ndi.find_objects(lab)[big - 1]
    keep = np.zeros_like(alpha)
    for i, (sy, sx) in enumerate(ndi.find_objects(lab)):
        inter = sx.start < xs.stop and sx.stop > xs.start and sy.start < ys.stop and sy.stop > ys.start
        if i + 1 == big or (inter and sizes[i] >= 6):
            keep |= lab == i + 1
    return keep


def deshadow(rgb, alpha, rows=8):
    """Clear the grey ground-shadow bar / beige panel rule just under the feet (bottom rows only)."""
    alpha = alpha.copy()
    ys = np.nonzero(alpha.any(1))[0]
    if not len(ys):
        return alpha
    c = rgb.astype(np.int16)
    rng, mx = c.max(-1) - c.min(-1), c.max(-1)
    grey = ((rng < 14) & (mx > 38)) | ((rng < 48) & (mx > 120))   # grey shadow bar or the beige panel rule
    for y in range(ys.max(), max(ys.max() - rows, -1), -1):
        alpha[y] &= ~grey[y]
    return alpha


def cut_frame(src, S, f):
    x, y, w, h = f['rect']
    x0, y0 = max(0, x - 3), max(0, y - 3)
    sub = src[y0:y + h + 3, x0:x + w + 3]
    if S['matte'] == 'alpha':
        rgb, alpha = matte_alpha(sub, S.get('threshold', 110))
    elif S['matte'] == 'magenta':
        rgb, alpha = matte_magenta(sub)
    else:
        rgb, alpha = matte_border(sub, S.get('tol', 22))
    if 'clip' in f:
        c0, c1 = f['clip']
        cols = np.arange(sub.shape[1]) + x0
        alpha = alpha & ((cols >= c0) & (cols < c1))[None, :]
    for ex0, ey0, ex1, ey1 in f.get('erase', []):   # board-space boxes cleared (label fragments inside the rect)
        alpha[max(0, ey0 - y0):max(0, ey1 - y0), max(0, ex0 - x0):max(0, ex1 - x0)] = False
    if S.get('deshadow'):                     # boards that paint a grey ground-shadow bar under the boots
        alpha = deshadow(rgb, alpha)
    if f.get('keep') == 'main':
        alpha = keep_main(alpha)
    ys, xs = np.nonzero(alpha)
    rgb, alpha = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA')


def main():
    man = Path(sys.argv[1])
    M = json.loads((ROOT / man).read_text())
    if M.get('superseded_by'):
        raise SystemExit(f"{man} is superseded by {M['superseded_by']} (rebuild with that manifest's builder)")
    if 'master_group' in M:
        from build_evan_master import rebuild
        rebuild({M['master_group']})
        return
    sources = M.get('sources') or {'main': {'path': M['source'], 'matte': 'magenta', 'height': M['height'], 'reference': M['reference']}}
    boards = {k: np.asarray(Image.open(ROOT / s['path']).convert('RGBA' if s['matte'] == 'alpha' else 'RGB')).astype(np.int16) for k, s in sources.items()}
    cell, ax, ay, cols = M.get('cell', 112), M.get('ax', 56), M.get('ay', 108), M.get('cols', 16)
    first = next(iter(sources))
    crops = {f['name']: cut_frame(boards[f.get('source', first)], sources[f.get('source', first)], f) for f in M['frames']}
    scale = {}
    for k, s in sources.items():
        scale[k] = s['scale'] if 'scale' in s else s['height'] / crops[s['reference']].height
    lib = ROOT / M['library']
    lib.mkdir(parents=True, exist_ok=True)
    n = len(M['frames'])
    atlas = Image.new('RGBA', (cols * cell, ((n + cols - 1) // cols) * cell))
    report, bad = [], []
    for i, f in enumerate(M['frames']):
        sk = f.get('source', first)
        im = scale_img(crops[f['name']], scale[sk])
        bx = anchor_x(im, 'base')
        px, py = int(round(ax - bx + f.get('dx', 0))), ay - im.height + f.get('dy', 0)
        if px < 0 or px + im.width > cell or py < 0 or py + im.height > cell:
            bad.append(f['name'])
        c = Image.new('RGBA', (cell, cell))
        c.paste(im, (px, py), im)
        atlas.paste(c, ((i % cols) * cell, (i // cols) * cell))
        r = {'name': f['name'], 'rect': f['rect'], 'w': im.width, 'h': im.height, 'x0': px, 'notes': f.get('notes', '')}
        if 'sources' in M:
            r.update(source=sk, scale=round(scale[sk], 4), **{k: f[k] for k in ('clip', 'keep', 'dx', 'dy') if k in f})
        report.append(r)
    if bad:
        raise SystemExit(f'frames overflow the {cell}px cell: {bad}')
    atlas.save(ROOT / M['atlas'], optimize=True)
    meta_p = ROOT / 'art/atlases/prototype/atlas_meta.json'
    meta = json.loads(meta_p.read_text())
    meta[M['id']] = {'src': Path(M['atlas']).name, 'cell': cell, 'ax': ax, 'ay': ay, 'cols': cols,
                     'names': [f['name'] for f in M['frames']], 'anims': M['anims'], 'fps': M.get('fps', {})}
    if M.get('res', 1) != 1:   # atlas pixels per logical px: the engine draws each cell at cell/res (render-scale.md)
        meta[M['id']]['res'] = M['res']
    meta_p.write_text(json.dumps(meta, indent=2) + '\n')
    # review strip: every frame at 3x with Alex's idle0 for scale
    alex = Image.open(ROOT / 'art/atlases/prototype/alex_atlas.png').crop((0, 0, 112, 112))
    k = 3
    per_row = M.get('preview_cols', n + 1)
    tiles = [('alex idle0', alex)] + [(f['name'], atlas.crop(((i % cols) * cell, (i // cols) * cell, (i % cols + 1) * cell, (i // cols + 1) * cell))) for i, f in enumerate(M['frames'])]
    tw, th = cell * k // 2, cell * k // 2 + 14
    rows = (len(tiles) + per_row - 1) // per_row
    strip = Image.new('RGB', (min(per_row, len(tiles)) * tw, rows * th), (70, 70, 82))
    d = ImageDraw.Draw(strip)
    for j, (nm, t) in enumerate(tiles):
        X, Y = (j % per_row) * tw, (j // per_row) * th
        t = t.resize((tw, tw), Image.NEAREST)
        strip.paste(t, (X, Y + 14), t)
        d.text((X + 2, Y + 1), nm, fill=(255, 255, 200))
        if 'sources' in M:
            d.line([(X, Y + 14 + ay * k // 2), (X + tw - 1, Y + 14 + ay * k // 2)], fill=(255, 90, 90))
    strip.save(lib / 'preview_frames.png')
    if M.get('preview_loops'):
        # Both panels use native atlas pixels, with the same baseline in each frame.
        by_name = dict(tiles)
        playback, durations = [], []
        for anim in M['preview_loops']:
            for name in M['anims'][anim]:
                sprite = by_name[name]
                panel = Image.new('RGB', (2 * cell, cell + 14), '#e0e4e9')
                panel.paste('#373744', (0, 0, cell, cell + 14))
                for left in (0, cell):
                    panel.paste(sprite, (left, 14), sprite)
                ImageDraw.Draw(panel).text((3, 1), anim, fill='white')
                playback.append(panel)
                durations.append(round(1000 / M.get('fps', {}).get(anim, 7)))
        playback[0].save(lib / 'preview_motion.gif', save_all=True, append_images=playback[1:],
                         duration=durations, loop=0, disposal=2)
    out = {'_notes': f'GENERATED by tools/cut_character_sheet.py from {man}. ' + (f'scale {scale[first]:.4f}' if 'sources' not in M else 'scales per source: ' + ', '.join(f'{k} {v:.4f}' for k, v in scale.items())), 'frames': report}
    if M.get('deferred'):
        out['deferred'] = M['deferred']
    (lib / 'frames.json').write_text(json.dumps(out, indent=1) + '\n')
    print(f"{n} frames, " + ', '.join(f'{k} scale {v:.4f}' for k, v in scale.items()) + f" -> {M['atlas']}")


if __name__ == '__main__':
    main()
