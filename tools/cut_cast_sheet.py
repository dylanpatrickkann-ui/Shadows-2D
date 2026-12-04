#!/usr/bin/env python3
"""Normalise several actors from several boards into ONE engine atlas (Level 5 cast; reusable for later scenes).

    python tools/cut_cast_sheet.py art/requests/level5_cast.json

Manifest (shadows2d.cast_sheet/1):
  "atlas", "library", "meta_id" (entry written to art/atlases/prototype/atlas_meta.json), "cell", "ax", "ay", "cols"
  "sources": {key: {"path", "matte": "magenta" | "border" (+ "tol") | "alpha" (+ "threshold": RGBA boards with their own
             transparency, e.g. the 2026-12-01 hospital escape sheets) | "atlas" (copy cells of a live atlas, no scaling)}}
  "characters": {char_id: {"source", "height" (engine px of the "reference" frame) | "scale", "reference",
                 "status", "anchor": "base" | "rect", "notes",
                 "frames": [{"name", "rect": [x, y, w, h]} | {"name", "cell": "<live frame>"} |
                            {"name", "rect", "keep": "main"} |
                            {"name", "rect", "with_chair": {"chair": "<frame>", "of": "<seated frame>", "body_dx"}}],
                 "anims": {anim: [frame names]}, "fps": {anim: n}}}
Every character keeps its own scale (heights are authored per character: Xeras taller than the heroes, seated
frames measured on the seated reference). "base" places the centroid of the lowest rows on ax; "rect" keeps the
crop's position inside its rect (aligned boards: chairs in seated composites never jump between frames).
with_chair composes a floor pose with the empty chair standing exactly where the seated composite's chair was, so
a collapse reveals one chair, never two. Optional (2026-12-01, hospital escape): per frame "source" (another source key,
for one actor cut from several boards) with the character's "scales": {source key: scale} (explicit, measured per
board), per frame "lift" (engine px the pose is raised in its cell, e.g. a sleeper on a bed whose feet anchor is the
floor in front of the bed) and "dx" (engine px shift). Frame names in the atlas are "<char>__<frame>"; the meta entry lists each
character's anims (by atlas frame name), fps, ax/ay, status and notes. Source boards are only read.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut_library_pieces import matte_magenta, matte_border, matte_alpha, scale_img, anchor_x  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def crop(src, kind, rect, tol, keep=None, threshold=128):
    x, y, w, h = rect
    sub = src[max(0, y - 3):y + h + 3, max(0, x - 3):x + w + 3]
    rgb, alpha = (matte_magenta(sub) if kind == 'magenta' else matte_alpha(sub, threshold) if kind == 'alpha' else matte_border(sub, tol))
    if keep == 'main':                    # drop slivers of a neighbouring figure (largest part + overlapping parts)
        from cut_character_sheet import keep_main
        alpha = keep_main(alpha)
    ys, xs = np.nonzero(alpha)
    if not len(ys):
        raise SystemExit(f'empty crop {rect}')
    off = (max(0, x - 3) + xs.min() - x, max(0, y - 3) + ys.max() + 1 - (y + h))   # left offset in rect, bottom gap (<=0)
    rgba = np.dstack([rgb, alpha * 255])[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA'), off


def main():
    man = Path(sys.argv[1])
    M = json.loads((ROOT / man).read_text())
    cell, ax, ay, cols = M['cell'], M['ax'], M['ay'], M['cols']
    meta_p = ROOT / 'art/atlases/prototype/atlas_meta.json'
    meta = json.loads(meta_p.read_text())
    srcs = {}
    for k, s in M['sources'].items():
        if s['matte'] == 'atlas':
            srcs[k] = (s, Image.open(ROOT / 'art/atlases/prototype' / meta[s['meta']]['src']).convert('RGBA'))
        else:
            srcs[k] = (s, np.asarray(Image.open(ROOT / s['path']).convert('RGBA' if s['matte'] == 'alpha' else 'RGB')).astype(np.int16))
    tiles, names, report, chars = [], [], [], {}
    for cid, C in M['characters'].items():
        S, src = srcs[C['source']]
        raw = {}
        fsrc = lambda f: srcs[f.get('source', C['source'])]
        if S['matte'] != 'atlas':
            for f in C['frames']:
                FS, fs = fsrc(f)
                raw[f['name']] = crop(fs, FS['matte'], f['rect'], FS.get('tol', 14), f.get('keep'), FS.get('threshold', 128))
            s = C.get('scale') or C['height'] / raw[C['reference']][0].height
        for f in C['frames']:
            if f.get('emit') is False:
                continue
            S = fsrc(f)[0]
            s_f = (C.get('scales') or {}).get(f.get('source', C['source']))
            c = Image.new('RGBA', (cell, cell))
            if S['matte'] == 'atlas':
                m = meta[S['meta']]
                i = m['names'].index(f['cell'])
                t = src.crop(((i % m['cols']) * m['cell'], (i // m['cols']) * m['cell'], (i % m['cols'] + 1) * m['cell'], (i // m['cols'] + 1) * m['cell']))
                c.paste(t, (ax - m['ax'], ay - m['ay']), t)
                w = h = None
            else:
                im0, off = raw[f['name']]
                fs_ = s_f or s
                im = scale_img(im0, fs_)
                if f.get('anchor_override', C.get('anchor')) == 'rect' and 'with_chair' not in f:
                    px = int(round(ax - f['rect'][2] * s / 2 + off[0] * s))
                    py = int(round(ay - im.height + off[1] * s))
                else:
                    px, py = int(round(ax - anchor_x(im, 'base'))), ay - im.height
                px += int(f.get('dx', 0))
                py -= int(f.get('lift', 0))
                if 'with_chair' in f:            # floor pose + the empty chair where the seated chair stood
                    W = f['with_chair']
                    chair = scale_img(raw[W['chair']][0], s)
                    seat_im0, seat_off = raw[W['of']]
                    sx = int(round(ax - [q for q in C['frames'] if q['name'] == W['of']][0]['rect'][2] * s / 2 + seat_off[0] * s))
                    c.paste(chair, (sx + int(W.get('chair_dx', 0)), ay - chair.height), chair)
                    px = sx + int(round(chair.width * W.get('body_dx', .3)))
                    py = ay - im.height + int(W.get('body_dy', 0))
                if px < 0 or px + im.width > cell or py < 0:
                    raise SystemExit(f'{cid}/{f["name"]} overflows the {cell}px cell (x {px}..{px + im.width}, y {py})')
                c.paste(im, (px, py), im)
                w, h = im.size
            tiles.append(c)
            names.append(f'{cid}__{f["name"]}')
            report.append({'char': cid, 'name': f['name'], 'src': f.get('rect') or f.get('cell'), 'w': w, 'h': h,
                           **({'source': f['source']} if 'source' in f else {}), **({'lift': f['lift']} if 'lift' in f else {})})
        chars[cid] = {'anims': {a: [f'{cid}__{n}' for n in fr] for a, fr in C['anims'].items()}, 'fps': C.get('fps', {}),
                      'status': C.get('status', 'candidate'), 'source': srcs[C['source']][0].get('path') or ('atlas:' + srcs[C['source']][0]['meta']),
                      'scale': None if srcs[C['source']][0]['matte'] == 'atlas' else round(s, 4)}
        if C.get('scales'):
            chars[cid]['scales'] = {k: round(v, 4) for k, v in C['scales'].items()}
        if C.get('hold_last'):
            chars[cid]['hold_last'] = C['hold_last']
        if C.get('no_mirror'):
            chars[cid]['no_mirror'] = True
        if C.get('no_shadow'):                 # anims drawn without a floor shadow (poses lifted onto furniture)
            chars[cid]['no_shadow'] = C['no_shadow']
    n = len(tiles)
    atlas = Image.new('RGBA', (cols * cell, ((n + cols - 1) // cols) * cell))
    for i, t in enumerate(tiles):
        atlas.paste(t, ((i % cols) * cell, (i // cols) * cell))
    atlas.save(ROOT / M['atlas'], optimize=True)
    meta[M['meta_id']] = {'src': Path(M['atlas']).name, 'cell': cell, 'ax': ax, 'ay': ay, 'cols': cols, 'names': names, 'chars': chars,
                          '_notes': f'GENERATED by tools/cut_cast_sheet.py from {man}'}
    meta_p.write_text(json.dumps(meta, indent=2) + '\n')
    lib = ROOT / M['library']
    lib.mkdir(parents=True, exist_ok=True)
    (lib / 'frames.json').write_text(json.dumps({'_notes': f'GENERATED by tools/cut_cast_sheet.py from {man}', 'frames': report}, indent=1) + '\n')
    # review sheet: one row per character at 2x with Evan's idle0 for scale, baseline drawn
    if 'master_group' in M:
        from build_evan_master import rebuild
        rebuild({M['master_group']})
        with Image.open(ROOT / M['atlas']) as revised:
            tiles = [revised.crop((i % cols * cell, i // cols * cell,
                                   (i % cols + 1) * cell, (i // cols + 1) * cell))
                     for i in range(n)]
    evan_cell = meta['evan']['cell']
    ev = Image.open(ROOT / 'art/atlases/prototype/evan_atlas.png').crop((0, 0, evan_cell, evan_cell))
    ev = ev.resize((112, 112), Image.Resampling.LANCZOS)
    rows = {}
    for nm, t in zip(names, tiles):
        rows.setdefault(nm.split('__')[0], []).append((nm.split('__')[1], t))
    k = 2
    wmax = max(len(r) for r in rows.values()) + 1
    sheet = Image.new('RGB', (wmax * cell * k // 2 + 10, len(rows) * (cell * k // 2 + 16)), (70, 70, 82))
    d = ImageDraw.Draw(sheet)
    for j, (cid, r) in enumerate(rows.items()):
        y0 = j * (cell * k // 2 + 16)
        e = Image.new('RGBA', (cell, cell))
        e.paste(ev, (ax - 56, ay - 108), ev)
        for i, (nm, t) in enumerate([('evan ref', e)] + r):
            tt = t.resize((cell * k // 2, cell * k // 2), Image.NEAREST)
            sheet.paste(tt, (i * cell * k // 2, y0 + 14), tt)
            d.text((i * cell * k // 2 + 2, y0 + 1), (cid + ' ' if i == 1 else '') + nm, fill=(255, 255, 200))
        d.line([(0, y0 + 14 + ay * k // 2), (sheet.width, y0 + 14 + ay * k // 2)], fill=(255, 90, 90))
    sheet.save(lib / 'preview_cast.png')
    print(f'{n} frames, {len(chars)} actors -> {M["atlas"]} ({atlas.size[0]}x{atlas.size[1]})')


if __name__ == '__main__':
    main()
