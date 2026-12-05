#!/usr/bin/env python3
"""Build an illustrated NPC package (master sheet, runtime atlas, metadata, previews) from a manifest.

    python tools/build_illustrated_npc.py art/requests/xeras_illustrated.json
    python tools/build_illustrated_npc.py art/requests/sadem_illustrated.json [--check]

Manifest (shadows2d.illustrated_npc/1): immutable source boards with SHA-256, explicit frame rectangles in reading order,
per-sheet scale calibration from a standing reference, anchor rule per frame family, optional prop separation, portrait
cells and the runtime mapping. Outputs, all derived (sources are never edited):

  art/sheets/<id>_illustrated/full/<sheet>/<frame>.png   transparent crops at source resolution
  art/sheets/<id>_illustrated/<id>_master.png            consolidated master sheet (+ <id>_master.json regions)
  art/sheets/<id>_illustrated/frames.json                provenance, crop boxes, scales, anchors, cells
  art/sheets/<id>_illustrated/contact.png, preview/*.gif  numbered extraction preview, animation previews
  art/atlases/prototype/<atlas>.png + atlas_meta.json     runtime atlas (density 4, 112 logical cell, feet 56,108)

Shared extraction helpers (alpha matte, speck removal, measurements, scaling) live in tools/build_alex_illustrated.py.
"""
import json
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_alex_illustrated import (anchor, body_height, cut, scale_img, sha)  # noqa: E402

ATLAS_DIR = ROOT / 'art/atlases/prototype'


def separate_prop(full, prop, tol):
    """Remove a known prop (e.g. the terminal console) from a frame where the actor touches it.

    The clean prop image is slid over the frame; at the best match, frame pixels that agree with the prop within `tol`
    (mean RGB difference) are the prop and leave the actor layer; pixels that differ (a hand in front of the screen) stay.
    Returns the actor image and the prop's top-left in frame coordinates."""
    F = np.asarray(full).astype(np.float32)
    P = np.asarray(prop).astype(np.float32)
    ph, pw = P.shape[:2]
    pm = P[..., 3] > 128
    best = None
    for y in range(0, F.shape[0] - ph + 1, 2):
        for x in range(0, F.shape[1] - pw + 1, 2):
            win = F[y:y + ph, x:x + pw]
            m = pm & (win[..., 3] > 128)
            if m.sum() < pm.sum() * .6:
                continue
            d = np.abs(win[..., :3] - P[..., :3]).mean(-1)[m].mean()
            if best is None or d < best[0]:
                best = (d, x, y)
    if best is None:
        raise ValueError('prop not found')
    _, bx, by = best
    for y in range(max(0, by - 2), min(F.shape[0] - ph, by + 2) + 1):          # refine to 1 px
        for x in range(max(0, bx - 2), min(F.shape[1] - pw, bx + 2) + 1):
            win = F[y:y + ph, x:x + pw]
            m = pm & (win[..., 3] > 128)
            d = np.abs(win[..., :3] - P[..., :3]).mean(-1)[m].mean()
            if d < best[0]:
                best = (d, x, y)
    _, bx, by = best
    out = F.copy()
    win = out[by:by + ph, bx:bx + pw]
    diff = np.abs(win[..., :3] - P[..., :3]).mean(-1)
    is_prop = (P[..., 3] > 8) & (diff < tol)
    win[..., 3] = np.where(is_prop, 0, win[..., 3])
    # thin outline/glow remnants of the prop (1-3 px lines where its edges blend with the hand) are opened away;
    # the hand is a solid blob and survives
    from scipy import ndimage as ndi
    solid = win[..., 3] > 40
    opened = ndi.binary_opening(solid, iterations=3)
    win[..., 3] = np.where(solid & ~opened & (P[..., 3] > 8), 0, win[..., 3])
    out[by:by + ph, bx:bx + pw] = win
    actor = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
    # keep the actor's main body plus parts touching it (the hand); drop console fringe left behind
    a = np.asarray(actor)[..., 3] > 40
    from scipy import ndimage as ndi
    lab, n = ndi.label(ndi.binary_dilation(a, iterations=1))
    if n > 1:
        keep = int(np.argmax(ndi.sum(a, lab, range(1, n + 1)))) + 1
        arr = np.asarray(actor).copy()
        arr[..., 3] = np.where(lab == keep, arr[..., 3], 0)
        actor = Image.fromarray(arr, 'RGBA')
    bb = actor.getbbox()
    return actor.crop(bb), (bx - bb[0], by - bb[1]), round(float(best[0]), 2)


def extract(M):
    crops, records = {}, {}
    for sid, S in M['sheets'].items():
        path = ROOT / S['file']
        if sha(path) != S['sha256']:
            raise SystemExit(f'{path}: SHA-256 mismatch (sources are immutable)')
        with Image.open(path) as src:
            if list(src.size) != S['size_px']:
                raise SystemExit(f'{path}: dimensions changed')
            board = np.asarray(src.convert('RGBA'))
        ramp = tuple(S.get('alpha_ramp', M.get('alpha_ramp', [20, 230])))
        for F in S['frames']:
            x, y, w, h = F['rect']
            if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > board.shape[1] or y + h > board.shape[0]:
                raise SystemExit(f'{sid}.{F["id"]}: rectangle outside the source')
            im, box = cut(board, F['rect'], 'alpha', F.get('keep', S.get('keep', 'all')), ramp)
            crops[sid, F['id']] = im
            records[sid, F['id']] = dict(crop_box=box)
    for pid, P in M.get('props', {}).items():           # props: a clean instance, then separation where they overlap
        crops['prop', pid] = crops[P['sheet'], P['clean_frame']]
        for sid, fid in P.get('separate', []):
            actor, at, err = separate_prop(crops[sid, fid], crops['prop', pid], P.get('tolerance', 40))
            crops[sid, fid] = actor
            records[sid, fid]['prop'] = dict(id=pid, at_in_crop=list(at), match_error=err)
    return crops, records


def calibrate(M, crops):
    D, H = M['density'], M['standing_height']
    scales, notes = {}, {}
    for sid, S in M['sheets'].items():
        if S['kind'] == 'portraits':
            continue
        R = S['scale_ref']
        frames = R.get('frames') or [f['id'] for f in S['frames']]
        ref = statistics.median(body_height(crops[sid, f]) for f in frames)
        k = R.get('factor', 1.0)
        scales[sid] = H * k * D / ref
        notes[sid] = f"{R['method']}: {frames} median {ref:.0f} px = {H} x {k} logical" + (f" ({R['note']})" if 'note' in R else '')
    return scales, notes


def register(M, crops, scales):
    D = M['density']
    AX, AY = M['anchor']
    placed = {}
    for sid, S in M['sheets'].items():
        if S['kind'] == 'portraits':
            continue
        for F in S['frames']:
            mode = S['anchors'].get(F['id'], S['anchors']['default'])
            src = crops[sid, F['id']]
            ax, ay = anchor(src, mode)
            s = scales[sid]
            dx, dy = F.get('offset', [0, 0])
            placed[sid, F['id']] = dict(sprite=scale_img(src, s, soft=True), x=round(AX - ax * s + dx * D),
                                        y=round(AY - ay * s + dy * D), mode=mode, anchor_src=[round(ax, 1), round(ay, 1)], scale=s)
    return placed


def master_sheet(M, crops, scales, out_png, out_json):
    """All frames at one character scale, feet on a shared baseline in uniform cells, one row per sheet; portraits in
    their own region below at source resolution. The master scale is the finest source density among the animation
    boards (smallest atlas-per-source factor), so no animation board is reduced; the reference view is reduced to it."""
    ref_scale = min(scales[s] for s, S in M['sheets'].items() if S['kind'] not in ('portraits', 'reference'))
    pad = 24
    rows, regions = [], {}
    for sid, S in M['sheets'].items():
        if S['kind'] == 'portraits':
            continue
        k = scales[sid] / ref_scale                      # source px -> master px
        if S['kind'] == 'reference':
            k = min(k, 1.0)
        items = []
        for F in S['frames']:
            im = crops[sid, F['id']]
            mode = S['anchors'].get(F['id'], S['anchors']['default'])
            ax, ay = anchor(im, mode)
            sm = im if abs(k - 1) < 1e-3 else scale_img(im, k, soft=True)
            items.append((F['id'], sm, ax * k, ay * k))
        rows.append((sid, items))
    up = max(max(ay for *_, ay in items) for _, items in rows)
    down = max(max(sm.height - ay for _, sm, _, ay in items) for _, items in rows)
    half = max(max(max(ax, sm.width - ax) for _, sm, ax, _ in items) for _, items in rows)
    cw, ch = int(2 * half + 2 * pad), int(up + down + 2 * pad)
    ncols = max(len(items) for _, items in rows)
    P = M['sheets'][next(s for s, S in M['sheets'].items() if S['kind'] == 'portraits')]
    pcrops = [crops[P_id, c['id']] for P_id in [next(s for s, S in M['sheets'].items() if S['kind'] == 'portraits')] for c in P['frames']]
    pw = max(im.width for im in pcrops) + pad
    ph = max(im.height for im in pcrops) + pad
    W = max(ncols * cw, len(pcrops) * pw)
    Ht = len(rows) * ch + ph + 40
    sheet = Image.new('RGBA', (W, Ht))
    for r, (sid, items) in enumerate(rows):
        for c, (fid, sm, ax, ay) in enumerate(items):
            x0, y0 = c * cw, r * ch
            sheet.alpha_composite(sm, (round(x0 + pad + half - ax), round(y0 + pad + up - ay)))
            regions[f'{sid}.{fid}'] = dict(cell=[x0, y0, cw, ch], foot=[round(x0 + pad + half), round(y0 + pad + up)])
    py = len(rows) * ch + 40
    pid = next(s for s, S in M['sheets'].items() if S['kind'] == 'portraits')
    for i, (c, im) in enumerate(zip(P['frames'], pcrops)):
        sheet.alpha_composite(im, (i * pw + pad // 2, py + pad // 2))
        regions[f'{pid}.{c["id"]}'] = dict(portrait=[i * pw + pad // 2, py + pad // 2, im.width, im.height], expression=c['expression'])
    sheet.save(out_png, optimize=True)
    out_json.write_text(json.dumps(dict(
        _notes='GENERATED by tools/build_illustrated_npc.py. Sprite cells: one row per source sheet, frames left to right in '
               'manifest order, feet on the cell foot point; all sprites at one master scale (master_px_per_logical). '
               'Portrait region below the sprite rows at source resolution. Reference views keep their own row.',
        size=[W, Ht], cell=[cw, ch], master_px_per_logical=round(M['density'] / ref_scale, 4),
        master_standing_height_px=round(M['standing_height'] * M['density'] / ref_scale),
        portrait_region=[0, py, W, ph], regions=regions), indent=1) + '\n')


def pack(M, placed, A):
    D = M['density']
    cell = M['logical_cell'] * D
    ax, ay = M['anchor']
    cols = A.get('cols', 8)
    names = list(A['frames'])
    if len(names) != len(set(names)):
        raise SystemExit('duplicate runtime names')
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cell, rows * cell))
    report = {}
    for i, name in enumerate(names):
        sid, fid = A['frames'][name].split('.', 1)
        P = placed[sid, fid]
        sw, sh = P['sprite'].size
        if P['x'] < 0 or P['y'] < 0 or P['x'] + sw > cell or P['y'] + sh > cell:
            raise SystemExit(f'{name} ({sid}.{fid}): {sw}x{sh} at ({P["x"]},{P["y"]}) exceeds the {cell}px cell')
        sheet.alpha_composite(P['sprite'], ((i % cols) * cell + P['x'], (i // cols) * cell + P['y']))
        report[name] = dict(source=f'{sid}.{fid}', box=[P['x'], P['y'], sw, sh])
    for mode, seq in A['anims'].items():
        missing = [n for n in seq if n not in A['frames']]
        if missing:
            raise SystemExit(f'animation {mode}: missing frames {missing}')
    sheet.save(ATLAS_DIR / A['src'], optimize=True)
    entry = dict(src=A['src'], cell=cell, ax=ax, ay=ay, res=D, cols=cols, names=names, anims=A['anims'], fps=A['fps'])
    for k in ('hold_last', 'no_mirror', 'no_shadow', 'eye', 'props', 'status', 'source', 'replaces'):
        if k in A:
            entry[k] = A[k]
    return entry, report


def contact(M, placed, path):
    items = list(placed.items())
    tw, cols = 150, 10
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw, rows * (tw * 2 + 16)), (24, 22, 28))
    d = ImageDraw.Draw(sheet)
    for i, ((sid, fid), P) in enumerate(items):
        X, Y = (i % cols) * tw, (i // cols) * (tw * 2 + 16)
        for j, ground in enumerate([(236, 232, 224), (34, 32, 40)]):
            tile = Image.new('RGBA', (448, 448), ground + (255,))
            tile.alpha_composite(P['sprite'], (max(0, P['x']), max(0, P['y'])))
            ImageDraw.Draw(tile).line([(0, M['anchor'][1]), (448, M['anchor'][1])], fill=(200, 60, 60, 255))
            ImageDraw.Draw(tile).line([(M['anchor'][0], 300), (M['anchor'][0], 448)], fill=(60, 160, 200, 255))
            sheet.paste(tile.convert('RGB').resize((tw, tw), Image.LANCZOS), (X, Y + 16 + j * tw))
        d.text((X + 3, Y + 2), f'{i:02d} {sid}.{fid}'[:26], fill=(255, 236, 180))
    sheet.save(path, optimize=True)


def preview(M, placed, name, refs, fps, path):
    frames = []
    for ref in refs:
        sid, fid = ref.split('.', 1)
        P = placed[sid, fid]
        tile = Image.new('RGBA', (448, 448), (52, 50, 64, 255))
        ImageDraw.Draw(tile).line([(0, M['anchor'][1]), (448, M['anchor'][1])], fill=(90, 88, 104, 255), width=2)
        tile.alpha_composite(P['sprite'], (max(0, P['x']), max(0, P['y'])))
        img = tile.convert('RGB').resize((224, 224), Image.LANCZOS)
        ImageDraw.Draw(img).text((6, 4), name, fill=(240, 230, 210))
        frames.append(img)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0)


def portrait_library(M, crops, records):
    """Dialogue portraits: the cleaned transparent crops become art/sheets/<id>/portraits/<id>_portrait_<expr>.png plus
    the library portraits.json read by tools/build_portrait_atlas.py (same format as tools/crop_portraits.py)."""
    sid = next(s for s, S in M['sheets'].items() if S['kind'] == 'portraits')
    S = M['sheets'][sid]
    lib = ROOT / f"art/sheets/{M['id']}/portraits"
    lib.mkdir(parents=True, exist_ok=True)
    cells = []
    for F in S['frames']:
        cid = f"{M['id']}_portrait_{F['expression']}"
        path = lib / f'{cid}.png'
        crops[sid, F['id']].save(path, optimize=True)
        cells.append(dict(id=cid, rect=F['rect'], crop_box=records[sid, F['id']]['crop_box'], status=F.get('status', 'library'),
                          **({'notes': F['notes']} if 'notes' in F else {}), path=str(path.relative_to(ROOT))))
    (lib / 'portraits.json').write_text(json.dumps(dict(
        _notes=f'GENERATED by tools/build_illustrated_npc.py from art/requests/{M["id"]}_illustrated.json (alpha-cleaned crops)',
        source=S['file'], cells=cells), indent=1) + '\n')
    tiles = [crops[sid, F['id']] for F in S['frames']]
    th = 240
    sheet = Image.new('RGB', (sum(round(t.width * th / t.height) for t in tiles), th), (20, 18, 24))
    x = 0
    for t in tiles:
        r = t.resize((round(t.width * th / t.height), th), Image.LANCZOS)
        sheet.paste(r, (x, 0), r)
        x += r.width
    sheet.save(lib / 'contact.png')


def build(manifest, check_only=False):
    M = json.loads((ROOT / manifest).read_text())
    # archive kept outside the repository (boards are hash-checked one by one); verified only when a copy is present
    if (ROOT / M['archive']['path']).exists() and sha(ROOT / M['archive']['path']) != M['archive']['sha256']:
        raise SystemExit('archive SHA-256 mismatch')
    crops, records = extract(M)
    scales, notes = calibrate(M, crops)
    placed = register(M, crops, scales)
    if check_only:
        print(M['id'], 'sources, rectangles and calibration OK:', len(crops), 'images')
        return
    out = ROOT / f"art/sheets/{M['id']}_illustrated"
    (out / 'preview').mkdir(parents=True, exist_ok=True)
    for (sid, fid), im in crops.items():
        d = out / 'full' / sid
        d.mkdir(parents=True, exist_ok=True)
        im.save(d / f'{fid}.png', optimize=True)
    master_sheet(M, crops, scales, out / f"{M['id']}_master.png", out / f"{M['id']}_master.json")
    meta_path = ATLAS_DIR / 'atlas_meta.json'
    meta = json.loads(meta_path.read_text())
    reports = {}
    for aid, A in M['runtime'].items():
        entry, rep = pack(M, placed, A)
        meta[A['meta_key']] = entry
        reports[aid] = dict(meta_key=A['meta_key'], src=entry['src'], frames=rep)
    for pid, P in M.get('props', {}).items():           # runtime prop at the same density (separate image)
        spr = scale_img(crops['prop', pid], scales[P['sheet']], soft=True)
        spr.save(ATLAS_DIR / P['runtime_png'], optimize=True)
        reports[f'prop:{pid}'] = dict(png=P['runtime_png'], logical_size=[round(spr.width / M['density'], 1), round(spr.height / M['density'], 1)])
    meta_path.write_text(json.dumps(meta, indent=2) + '\n')
    frames = {}
    for sid, S in M['sheets'].items():
        frames[sid] = dict(file=S['file'], sha256=S['sha256'], kind=S['kind'], action=S['action'], frames={})
        if sid in scales:
            frames[sid].update(scale=round(scales[sid], 5), scale_note=notes[sid])
        for F in S['frames']:
            rec = dict(rect=F['rect'], crop_box=records[sid, F['id']]['crop_box'], full=f"art/sheets/{M['id']}_illustrated/full/{sid}/{F['id']}.png")
            if 'prop' in records[sid, F['id']]:
                rec['prop'] = records[sid, F['id']]['prop']
            if (sid, F['id']) in placed:
                P = placed[sid, F['id']]
                rec.update(anchor=P['mode'], anchor_src=P['anchor_src'], cell_box=[P['x'], P['y'], *P['sprite'].size],
                           logical_size=[round(P['sprite'].width / M['density'], 1), round(P['sprite'].height / M['density'], 1)])
            frames[sid]['frames'][F['id']] = rec
    (out / 'frames.json').write_text(json.dumps(dict(_notes=f'GENERATED by tools/build_illustrated_npc.py {manifest}',
                                                     archive=M['archive'], excluded=M.get('excluded', []), sheets=frames,
                                                     atlases=reports), indent=1) + '\n')
    contact(M, placed, out / 'contact.png')
    portrait_library(M, crops, records)
    for name, P in M.get('previews', {}).items():
        preview(M, placed, name, P['frames'], P['fps'], out / 'preview' / f'{name}.gif')
    for sid in scales:
        print(f'{sid:16s} scale {scales[sid]:.4f}  {notes[sid]}')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for m in args:
        build(m, '--check' in sys.argv)
