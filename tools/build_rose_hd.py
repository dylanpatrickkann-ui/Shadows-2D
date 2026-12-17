#!/usr/bin/env python3
"""Rose HD integration (approved handoff of 2026-12-03): cut the 18 approved animation boards into Rose's runtime
atlases at the illustrated hero density, from one reviewed manifest.

    python tools/build_rose_hd.py            # build atlases, atlas_meta entries and the review library
    python tools/build_rose_hd.py --check    # rebuild in memory and compare with the committed atlases and meta (exit 1 on drift)

Manifest: art/requests/rose_hd.json (format shadows2d.rose_hd/1)
  "boards": {key: {"path", "sha256", "grid": [cols, rows], "empty": [1-based cells],
                   "scale": {"reference": [cells], "height": logical px}            one scale per board from standing poses
                          | {"relative": board, "k": f, "basis": "..."}}}         crouched boards: k x that board's scale
  "legacy": {key: {"atlas", "names"}}   frozen 1x cells kept for keys the approved boards do not redraw (reported)
  "targets": [{"id", "meta_id", "atlas", "cell": [w, h], "anchor": [ax, ay], "cols", "prefix", "overlay_of",
               "frames": [{"name", "board", "cell" (reading order, 0-based), "anchor": "feet"|"hip", "flip",
                           "ground": cell (airborne: keep the board's vertical offset from that grounded pose)}
                          | {"name", "legacy", "key"}],
               "anims", "fps", "hold_last", "extra_meta", "notes"}]

Extraction (no fixed crop rectangles: the grid names a pose, not its bounding box): each board is keyed once with the
repository's soft magenta matte, the backing tint left in edge pixels is removed inside a thin band
(min(R,B)-G excess, so the maroon coat and brown hair keep their colour), every connected part is assigned whole to the
grid cell holding its mass centre (hair strands, phone and multitool light stay with their pose; nothing of a
neighbour is taken), and specks below "min_part_px" are dropped. Frames are scaled once per board with the
premultiplied area resample of tools/build_board_atlas.py (soft edges kept) and placed with the hero anchor:
"feet" = centre of the boots on the floor line, "hip" = hip centre over the anchor with the soles on the floor (walk,
run, crouch walk), "ground" = airborne frames keep the vertical offset the board draws between them and a grounded
pose of the same row (the tucked jump keeps its height instead of dropping to the floor).
Outputs are generated (rerun instead of editing): atlases (lossless WebP), atlas_meta.json entries, and
art/sheets/rose_hd/ (frames.json with every crop box, scale, anchor and source; contact sheets on light and dark).
"""
import hashlib
import io
import json
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_board_atlas as BA   # noqa: E402  (matte, resample and atomic writers shared with the board pipeline)

MANIFEST = ROOT / 'art/requests/rose_hd.json'
META_P = ROOT / 'art/atlases/prototype/atlas_meta.json'
MAX_SIDE = 4096          # tools/build_board_atlas.py cast limit (one texture per atlas on every target GPU)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------------- extraction
class Board:
    def __init__(self, key, S, matte):
        self.key, self.S = key, S
        p = ROOT / S['path']
        if sha(p) != S['sha256']:
            raise SystemExit(f'{p}: SHA-256 mismatch (approved sources are immutable)')
        px = np.asarray(Image.open(p).convert('RGB'))
        self.h, self.w = px.shape[:2]
        rgb, a = BA.matte_magenta(px)
        band = matte.get('despill_band', 3)
        if band:
            edge = (ndi.distance_transform_edt(a > .5) <= band) & (a > 0)
            ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1], 0, None) * edge
            rgb[..., 0] -= ex
            rgb[..., 2] -= ex
        self.rgb, self.a = rgb, a
        cols, rows = S['grid']
        self.xs = [round(i * self.w / cols) for i in range(cols + 1)]
        self.ys = [round(i * self.h / rows) for i in range(rows + 1)]
        self.cols, self.rows = cols, rows
        # connected parts (linked across hairline gaps), each assigned whole to the cell of its mass centre
        solid = a > matte.get('solid', .5)
        lab, n = ndi.label(ndi.binary_dilation(solid, iterations=matte.get('link_px', 3)))
        lab = lab * (a > 0)
        self.lab = lab
        idx = range(1, n + 1)
        mass = ndi.sum(a, lab, idx)
        com = ndi.center_of_mass(a, lab, idx)
        self.owner = {}
        self.warnings = []
        objs = ndi.find_objects(lab)
        for i, (m, c, sl) in enumerate(zip(mass, com, objs), 1):
            if m < matte.get('min_part_px', 40) or sl is None:
                continue
            col = min(cols - 1, int(c[1] * cols / self.w))
            row = min(rows - 1, int(c[0] * rows / self.h))
            cell = row * cols + col
            self.owner.setdefault(cell, []).append(i)
            hgt, wid = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if hgt > 1.15 * self.h / rows or wid > 1.15 * self.w / cols:
                self.warnings.append(f'{key}: a part of cell {cell} spans {wid}x{hgt} px (larger than one cell)')
        self._cache = {}

    def crop(self, cell):
        """(RGBA image, [x, y, w, h] on the board) of every part whose mass centre lies in this cell."""
        if cell in self._cache:
            return self._cache[cell]
        parts = self.owner.get(cell)
        if not parts:
            raise SystemExit(f'{self.key}: cell {cell} is empty')
        m = np.isin(self.lab, parts)
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        a = (self.a * m)[y0:y1, x0:x1]
        rgb = self.rgb[y0:y1, x0:x1] * (a[..., None] > 0)
        im = Image.fromarray(np.clip(np.dstack([rgb, a * 255]), 0, 255).astype(np.uint8), 'RGBA')
        out = (im, [int(x0), int(y0), int(x1 - x0), int(y1 - y0)])
        self._cache[cell] = out
        return out

    def cell_top(self, cell):
        return self.ys[cell // self.cols]


def body_mask(im):
    return BA.body_mask(im)


def anchor_x(im, mode):
    m = body_mask(im)
    ys, xs = np.nonzero(m)
    top, bot = ys.min(), ys.max()
    if mode == 'hip':
        c = []
        for row in m[round(top + (bot - top) * .50):round(top + (bot - top) * .60)]:
            r = np.flatnonzero(row)
            if len(r):
                c.append((r.min() + r.max()) / 2)
        return float(statistics.median(c))
    # feet: centre of the boots (lowest 10 % of the body), so a stationary pose stands still whatever the coat does
    cut = bot - max(2, (bot - top) * .10)
    return float(xs[ys >= cut].mean())


def sole(im):
    """Lowest opaque row (alpha > 50 %) + 1, in crop px: the floor contact."""
    ys = np.nonzero(np.asarray(im)[..., 3] > 128)[0]
    return float(ys.max() + 1)


# ---------------------------------------------------------------------------------------------------------- building
def board_scales(M, boards, D):
    scales, notes = {}, {}
    order = sorted(M['boards'], key=lambda k: 'relative' in M['boards'][k]['scale'])
    for key in order:
        sc = M['boards'][key]['scale']
        if 'reference' in sc:
            hs = [BA.body_height(boards[key].crop(c)[0]) for c in sc['reference']]
            scales[key] = sc['height'] * D / statistics.median(hs)
            notes[key] = f"standing reference cells {sc['reference']} (median {statistics.median(hs):.0f} px) -> {sc['height']} logical"
        else:
            scales[key] = scales[sc['relative']] * sc['k']
            notes[key] = f"{sc['k']} x {sc['relative']} ({sc.get('basis', '')})"
    return scales, notes


def build_target(M, T, boards, scales, legacy, D):
    cw, ch = T['cell']
    ax, ay = T['anchor']
    if abs(ax - cw / 2) > 1e-6:
        raise SystemExit(f"{T['id']}: anchor x must be the cell centre (frames are mirrored around it)")
    CW, CH, AX, AY = round(cw * D), round(ch * D), round(ax * D), round(ay * D)
    pre = T.get('prefix', '')
    cells, names, rec, problems = [], [], {}, []
    for F in T['frames']:
        name = pre + F['name']
        cell = Image.new('RGBA', (CW, CH))
        if 'legacy' in F:
            L = legacy[F['legacy']]
            i = L['names'].index(F['key'])
            c = L['cell']
            src = L['image'].crop(((i % L['cols']) * c, (i // L['cols']) * c, (i % L['cols'] + 1) * c, (i // L['cols'] + 1) * c))
            k = CW // c
            src = src.resize((c * k, c * k), Image.NEAREST)
            cell.alpha_composite(src, (round(AX - L['ax'] * k), round(AY - L['ay'] * k)))
            rec[name] = dict(legacy=L['atlas'], key=F['key'], scale=k, filter='nearest',
                             notes=F.get('notes', 'legacy 1x cell kept: no approved HD pose matches this key'))
        else:
            b = boards[F['board']]
            im, box = b.crop(F['cell'])
            if F.get('flip'):
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            s = scales[F['board']]
            sim = BA.scale_img(im, s)
            mode = F.get('anchor', 'feet')
            fx = anchor_x(sim, mode)
            fy = sole(sim)
            lift = 0.0
            if 'ground' in F:          # airborne: the board's own offset from a grounded pose of the same row
                g_im, g_box = b.crop(F['ground'])
                g_floor = g_box[1] + sole(g_im)
                f_floor = box[1] + sole(im)
                lift = max(0.0, (g_floor - f_floor) * s)
            x = round(AX - fx)
            y = round(AY - fy - lift)
            over = [max(0, -x), max(0, -y), max(0, x + sim.width - CW), max(0, y + sim.height - CH)]
            if any(over):
                problems.append(f"OVERFLOW {T['id']}.{name} by {over} atlas px")
            cell.alpha_composite(sim, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
            rec[name] = dict(board=F['board'], source=b.S['path'], cell=F['cell'], crop_box=box, flip=bool(F.get('flip')),
                             scale=round(s, 5), anchor=mode, placed=[x, y, sim.width, sim.height],
                             lift_logical=round(lift / D, 2), logical_height=round(BA.body_height(sim) / D, 1))
        cells.append(cell)
        names.append(name)
    cols = T['cols']
    rows = (len(cells) + cols - 1) // cols
    if cols * CW > MAX_SIDE or rows * CH > MAX_SIDE:
        raise SystemExit(f"{T['id']}: atlas {cols * CW}x{rows * CH} exceeds {MAX_SIDE} (split the target)")
    atlas = Image.new('RGBA', (cols * CW, rows * CH))
    for i, c in enumerate(cells):
        atlas.paste(c, ((i % cols) * CW, (i // cols) * CH))
    meta = dict(src=Path(T['atlas']).name, cell=CH, ax=AX, ay=AY, res=D, cols=cols, names=names)
    if CW != CH:
        meta['cw'] = CW
    meta['anims'] = {a: [pre + f for f in fr] for a, fr in T['anims'].items()}
    if T.get('fps'):
        meta['fps'] = T['fps']
    for k in ('hold_last', 'no_mirror'):
        if T.get(k):
            meta[k] = T[k]
    meta.update(T.get('extra_meta', {}))
    meta['_notes'] = f"GENERATED by tools/build_rose_hd.py from art/requests/rose_hd.json ({T['id']}). " + T.get('notes', '')
    return atlas, meta, rec, cells, names, problems


def webp_bytes(im):
    buf = io.BytesIO()
    im.save(buf, 'WEBP', lossless=True, method=6, quality=100, exact=True)
    return buf.getvalue()


def contact(title, items, path, D, logical_h=130):
    """Each cell at 2x logical size on light and dark, feet line marked: relative scale and footing are visible."""
    try:
        font = ImageFont.truetype('DejaVuSans.ttf', 11)
    except OSError:
        font = ImageFont.load_default()
    per = 12
    k = 2 / D
    tw = round(items[0][1].width * k)
    th = round(items[0][1].height * k)
    rows = (len(items) + per - 1) // per
    sheet = Image.new('RGB', (per * tw, 18 + rows * 2 * (th + 14)), (24, 22, 28))
    d = ImageDraw.Draw(sheet)
    d.text((4, 3), title, fill=(240, 230, 210), font=font)
    for i, (n, c) in enumerate(items):
        small = c.resize((tw, th), Image.LANCZOS)
        for j, bg in enumerate(((232, 228, 220), (38, 34, 46))):
            X, Y = (i % per) * tw, 18 + (i // per) * 2 * (th + 14) + j * (th + 14)
            tile = Image.new('RGBA', (tw, th), bg + (255,))
            tile.alpha_composite(small)
            sheet.paste(tile.convert('RGB'), (X, Y + 12))
            d.text((X + 2, Y), n, fill=(200, 190, 170), font=font)
    sheet.save(path, quality=88)


def build(check=False):
    M = json.loads(MANIFEST.read_text())
    if M.get('format') != 'shadows2d.rose_hd/1':
        raise SystemExit('unexpected manifest format')
    if M.get('approval', {}).get('status') != 'approved':
        raise SystemExit('rose_hd: source approval is not recorded as approved')
    D = M['density']
    boards = {k: Board(k, S, M['matte']) for k, S in sorted(M['boards'].items())}
    legacy = {}
    for k, L in M.get('legacy', {}).items():
        lm = json.loads((ROOT / L['names']).read_text())
        legacy[k] = dict(lm, atlas=L['atlas'], image=Image.open(ROOT / L['atlas']).convert('RGBA'))
    scales, scale_notes = board_scales(M, boards, D)
    meta_all = json.loads(META_P.read_text())
    lib = ROOT / M['library']
    frames_json = dict(format='shadows2d.rose_hd_frames/1', manifest='art/requests/rose_hd.json', density=D,
                       board_scales={k: dict(scale=round(v, 5), basis=scale_notes[k]) for k, v in sorted(scales.items())},
                       targets={})
    problems, drift, report, cells_by = [], [], [], {}
    for b in boards.values():
        problems += [w for w in b.warnings]
    for T in M['targets']:
        atlas, meta, rec, cells, names, probs = build_target(M, T, boards, scales, legacy, D)
        problems += probs
        frames_json['targets'][T['id']] = rec
        cells_by[T['meta_id']] = dict(zip(names, cells))
        data = webp_bytes(atlas)
        out = ROOT / T['atlas']
        if check:
            if not out.is_file() or out.read_bytes() != data:
                drift.append(T['atlas'])
            if meta_all.get(T['meta_id']) != meta:
                drift.append(f"atlas_meta.json#{T['meta_id']}")
        else:
            tmp = out.with_name('.' + out.name + '.tmp')
            tmp.write_bytes(data)
            tmp.replace(out)
            meta_all[T['meta_id']] = meta
            lib.mkdir(parents=True, exist_ok=True)
            contact(f"{T['id']}: {len(names)} cells, density {D}, feet line = floor", list(zip(names, cells)),
                    lib / f"contact_{T['id']}.jpg", D)
        report.append(f"{T['id']}: {len(names)} frames -> {atlas.width}x{atlas.height} ({len(data) / 1e6:.1f} MB lossless WebP, "
                      f"{len(names) * atlas.width // T['cols'] * atlas.height // ((len(names) + T['cols'] - 1) // T['cols']) * 4 / 1e6:.0f} MB decoded frames)")
    if not check:
        BA.write_text_atomic(META_P, json.dumps(meta_all, indent=2) + '\n')
        for chk in M.get('scale_checks', []):     # native-density strips: faces, hands and boots compared across boards
            strip = [cells_by[t][n] for t, n in chk['frames']]
            W = sum(c.width // 2 for c in strip)
            sheet = Image.new('RGBA', (W, strip[0].height // 2), (205, 205, 210, 255))
            x = 0
            for c in strip:
                sheet.alpha_composite(c.resize((c.width // 2, c.height // 2), Image.LANCZOS), (x, 0))
                x += c.width // 2
            sheet.convert('RGB').save(lib / f"scale_check_{chk['id']}.png")
        BA.write_text_atomic(lib / 'frames.json', json.dumps(frames_json, indent=1) + '\n')
    for r in report + problems:
        print(' ', r)
    if any(p.startswith('OVERFLOW') for p in problems):
        raise SystemExit('frames overflow their cells')
    if drift:
        print('DRIFT: ' + ', '.join(drift))
        return 1
    print('check OK' if check else 'built')
    return 0


if __name__ == '__main__':
    sys.exit(build('--check' in sys.argv[1:]))
