#!/usr/bin/env python3
"""Hospital escape + mining-drone bay (2026-12-01 handoff): painted plates, aligned state overlays and props -> engine atlases.

    python tools/cut_escape_scenes.py art/requests/escape_scenes_extraction.json

Manifest (shadows2d.escape_scene_extraction/1): "atlases" {id: {png, json, im, width}}, "library" (review output folder),
"pieces" [...] in four kinds. Sources in art/source/ are only read; every output is generated (re-run instead of editing).

  plate    {"id", "atlas", "kind": "plate", "source", "scale"}
           Whole actor-free painted room scaled by one factor (BOX average, opaque) to engine px, so it sits at the same
           scale as the 66-68 px heroes (scale measured on a hero in the matching staging composite; see manifest notes).
           Recorded as {"plate": {"scale", "w", "h"}} so layouts can place it and its overlays.
  overlay  {"id", "atlas", "kind": "overlay", "plate", "source", "base", "threshold", "close", "dilate", "keep", "rect", "soft"}
           A state layer for a plate: pixels where the staging composite "source" differs from the clean "base" (max
           channel > threshold, morphologically closed/dilated, optionally limited to "rect" [x, y, w, h] in source px and
           to the largest connected part), taken from "source". Composite and base must be pixel-aligned renders of the
           same room (checked: the median difference outside the mask is reported). The full-size masked canvas is scaled
           with the plate's exact factor and size, then trimmed, so the layer lands on the plate's own pixels:
           {"place": {"x", "y"}} = top-left in plate engine px. Use only where the changed pixels form an object that is
           not drawn elsewhere (foreground props absent from the plate; a staged actor shown while the hero is hidden).
  prop     {"id", "atlas", "kind": "prop", "source", "rect", "threshold", "scale", "pair", "align"}
           A separate object from an RGBA sheet: the sheet's own alpha above "threshold" (largest part + parts touching
           its box), premultiplied box resample, hard alpha. "pair" members share one canvas (same height/width,
           aligned "center"|"base"|"left") so state swaps never jump.
  crop     {"id", "atlas", "kind": "crop", "source", "rect", "tol", "scale"}: small object on an opaque painted
           composite, background removed by flood fill from the rect border (largest part kept).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut_library_pieces import matte_border, scale_img  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PAD = 2


def rgba(path):
    return Image.open(ROOT / path).convert('RGBA')


def trim(im):
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a)
    if not len(ys):
        raise SystemExit('empty piece')
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)), (int(xs.min()), int(ys.min()))


def largest_plus(mask):
    lab, n = ndi.label(mask)
    if n < 2:
        return mask
    sizes = ndi.sum(mask, lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    ys, xs = ndi.find_objects(lab)[big - 1]
    keep = lab == big
    for i, (sy, sx) in enumerate(ndi.find_objects(lab)):
        if sx.start < xs.stop and sx.stop > xs.start and sy.start < ys.stop and sy.stop > ys.start and sizes[i] >= 20:
            keep |= lab == i + 1
    return keep


def plate(P):
    im = Image.open(ROOT / P['source']).convert('RGB')
    w, h = round(im.width * P['scale']), round(im.height * P['scale'])
    out = im.resize((w, h), Image.BOX).convert('RGBA')
    return out, {'plate': {'scale': P['scale'], 'w': w, 'h': h, 'source_size': [im.width, im.height]}}


def overlay(P, plates):
    src = np.asarray(Image.open(ROOT / P['source']).convert('RGB')).astype(np.int16)
    base_im = Image.open(ROOT / P['base']).convert('RGB')
    if base_im.size != (src.shape[1], src.shape[0]):           # 1 px width mismatch between two renders of the bay
        base_im = base_im.resize((src.shape[1], src.shape[0]), Image.LANCZOS)
    base = np.asarray(base_im).astype(np.int16)
    d = np.abs(src - base).max(-1)
    m = d > P.get('threshold', 40)
    if P.get('open'):
        m = ndi.binary_opening(m, iterations=P['open'])
    if P.get('close'):
        m = ndi.binary_closing(m, iterations=P['close'])
    m = ndi.binary_fill_holes(m)
    if P.get('rect'):
        x, y, w, h = P['rect']
        r = np.zeros_like(m)
        r[y:y + h, x:x + w] = True
        m &= r
    if P.get('keep') == 'largest':
        m = largest_plus(m)
    if P.get('dilate'):
        m = ndi.binary_dilation(m, iterations=P['dilate'])
        if P.get('rect'):
            m &= r
    resid = float(np.median(d[~ndi.binary_dilation(m, iterations=6)]))
    canvas = np.dstack([src, m * 255]).astype(np.uint8)
    pl = plates[P['plate']]['plate']
    big = Image.fromarray(canvas, 'RGBA')
    sx, sy = pl['w'] / big.width, pl['h'] / big.height
    if abs(sx - pl['scale'] * pl['source_size'][0] / big.width) > .01:
        raise SystemExit(f"{P['id']}: source size does not match plate {P['plate']}")
    a = np.asarray(big).astype(np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    ch = [np.asarray(Image.fromarray(pm[..., i]).resize((pl['w'], pl['h']), Image.BOX)) for i in range(4)]
    al = ch[3]
    rgb = np.dstack([np.where(al > 1e-4, c / np.maximum(al, 1e-4), 0) for c in ch[:3]])
    alpha = al if P.get('soft') else (al >= .5)
    small = Image.fromarray(np.dstack([np.clip(rgb * 255, 0, 255), np.clip(alpha * 255, 0, 255)]).astype(np.uint8), 'RGBA')
    t, (ox, oy) = trim(small)
    return t, {'place': {'x': ox, 'y': oy}, 'plate_id': P['plate'], 'residual_median': resid,
               'mask_px': int(m.sum())}


def prop(P):
    im = np.asarray(rgba(P['source'])).astype(np.int16)
    x, y, w, h = P['rect']
    sub = im[y:y + h, x:x + w]
    a = largest_plus(sub[..., 3] > P.get('threshold', 128))
    piece = Image.fromarray(np.dstack([sub[..., :3], a * 255]).astype(np.uint8), 'RGBA')
    piece, _ = trim(piece)
    return scale_img(piece, P['scale']), {}


def crop(P):
    im = np.asarray(Image.open(ROOT / P['source']).convert('RGB')).astype(np.int16)
    x, y, w, h = P['rect']
    rgb, a = matte_border(im[y:y + h, x:x + w], P.get('tol', 18))
    a = largest_plus(a)
    piece, _ = trim(Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA'))
    return scale_img(piece, P['scale']), {}


def unify_pairs(out, pieces):
    groups = {}
    for P in pieces:
        if P.get('pair'):
            groups.setdefault(P['pair'], []).append(P)
    for g, members in groups.items():
        W = max(out[P['id']][0].width for P in members)
        H = max(out[P['id']][0].height for P in members)
        for P in members:
            im, info = out[P['id']]
            c = Image.new('RGBA', (W, H))
            al = P.get('align', 'center')
            dx = 0 if al == 'left' else W - im.width if al == 'right' else (W - im.width) // 2
            c.paste(im, (dx, H - im.height), im)
            out[P['id']] = (c, {**info, 'pair': g})


def pack(items, width):
    x = y = row = 0
    pos = {}
    for k, im in items:
        if x + im.width > width:
            x, y, row = 0, y + row + PAD, 0
        pos[k] = (x, y)
        x += im.width + PAD
        row = max(row, im.height)
    return pos, y + row


def main():
    man = Path(sys.argv[1])
    M = json.loads((ROOT / man).read_text(encoding='utf-8'))
    out, plates = {}, {}
    for P in M['pieces']:
        k = P['kind']
        if k == 'plate':
            out[P['id']] = plate(P)
            plates[P['id']] = out[P['id']][1]
        elif k == 'overlay':
            out[P['id']] = overlay(P, plates)
        elif k == 'prop':
            out[P['id']] = prop(P)
        elif k == 'crop':
            out[P['id']] = crop(P)
        else:
            raise SystemExit(f"unknown kind {k}")
    unify_pairs(out, M['pieces'])
    lib = ROOT / M['library']
    (lib / 'world').mkdir(parents=True, exist_ok=True)
    report = []
    for aid, A in M['atlases'].items():
        mine = [P for P in M['pieces'] if P['atlas'] == aid]
        items = sorted(((P['id'], out[P['id']][0]) for P in mine), key=lambda t: -t[1].height)
        pos, H = pack(items, A['width'])
        atlas = Image.new('RGBA', (A['width'], H))
        frames = {}
        for P in mine:
            im, info = out[P['id']]
            x, y = pos[P['id']]
            atlas.paste(im, (x, y), im)
            im.save(lib / 'world' / f"{P['id']}.png")
            f = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'role': P.get('role', 'decor'), 'im': A['im'], 'kind': P['kind'],
                 'src': [Path(P['source']).name, *(P.get('rect') or [])]}
            for key in ('plate', 'place', 'plate_id', 'pair'):
                if key in info:
                    f[key] = info[key]
            frames[P['id']] = f
            report.append({'id': P['id'], 'atlas': aid, 'kind': P['kind'], 'w': im.width, 'h': im.height,
                           **{k: v for k, v in info.items() if k in ('residual_median', 'mask_px', 'place')}})
        atlas.save(ROOT / A['png'], optimize=True)
        (ROOT / A['json']).write_text(json.dumps({'_notes': f'GENERATED by tools/cut_escape_scenes.py from {man.as_posix()}. Frames are engine px '
                                                  '(scale 1), drawn bottom-centre as props or left/bottom as background plates; overlays carry "place" '
                                                  '(top-left in their plate, engine px).', 'frames': frames}, indent=1) + '\n', encoding='utf-8')
        # review sheet: every piece at 2x on a mid grey
        k = 2
        sheet = Image.new('RGB', (atlas.width * k, atlas.height * k + 4), (96, 96, 104))
        sheet.paste(atlas.resize((atlas.width * k, atlas.height * k), Image.NEAREST), (0, 0), atlas.resize((atlas.width * k, atlas.height * k), Image.NEAREST))
        d = ImageDraw.Draw(sheet)
        for P in mine:
            x, y = pos[P['id']]
            d.text((x * k + 2, y * k + 2), P['id'], fill=(255, 255, 160))
        sheet.save(lib / f'preview_{aid}.png')
        # plates with every overlay of theirs composited at its place (alignment check)
        for P in mine:
            if P['kind'] != 'plate':
                continue
            comp = out[P['id']][0].copy()
            for Q in mine:
                if Q['kind'] == 'overlay' and Q['plate'] == P['id']:
                    im, info = out[Q['id']]
                    comp.alpha_composite(im, (info['place']['x'], info['place']['y']))
            comp.resize((comp.width * 2, comp.height * 2), Image.NEAREST).save(lib / f'check_{P["id"]}_overlays.png')
        print(f"{aid}: {len(mine)} pieces -> {A['png']} ({atlas.width}x{atlas.height})")
    (lib / 'pieces.json').write_text(json.dumps({'_notes': f'GENERATED by tools/cut_escape_scenes.py from {man.as_posix()}', 'pieces': report}, indent=1) + '\n', encoding='utf-8')
    for r in report:
        if 'residual_median' in r and r['residual_median'] > 12:
            print(f"  warn: overlay {r['id']} residual median {r['residual_median']:.1f} (composite and base may not be aligned)")


if __name__ == '__main__':
    main()
