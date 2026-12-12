#!/usr/bin/env python3
"""Build Alex's combat art (handoff 2026-12-11) from art/requests/alex_combat.json.

    python tools/build_alex_combat.py            # write the atlases, metadata and review library
    python tools/build_alex_combat.py --check    # rebuild in memory and verify the committed outputs match
    python tools/build_alex_combat.py --review   # also write full-size review sheets to build/alex_combat_review/

Outputs (generated; re-run instead of editing):
  art/atlases/prototype/alex_combat_atlas.webp + alex_combat.json        body frames (packed, trimmed, density 4)
  art/atlases/prototype/alex_combat_fx_atlas.webp + alex_combat_fx.json  standalone effects (packed, density 4)
  art/sheets/alex_combat/frames.json                                    provenance: source rects, scales, anchors
  art/sheets/alex_combat/contact_<dark|light>.webp                      contact sheets at gameplay scale x2

Frame record (both JSONs, kit-compatible for tools/art_qc.py): x, y = atlas px; w, h = logical px (atlas px / res);
res = density; ox, oy = logical offset of the frame's top-left from the actor root (feet anchor) when facing right.
Body frames live in a virtual 448 x 448 cell with the feet at (224, 432) like the existing Alex atlas (ox = x_in_cell -
224, oy = y_in_cell - 432, both / res), but are stored trimmed: only the pixels that hold art cost memory.
"""
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import alex_combat_matte as M  # noqa: E402
import build_board_atlas as BBA  # noqa: E402

REQ = ROOT / 'art/requests/alex_combat.json'
ATL = ROOT / 'art/atlases/prototype'
LIB = ROOT / 'art/sheets/alex_combat'
PAD = 2               # transparent atlas px around every packed frame
ATLAS_W = 4096


def sha(b):
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------------------------------------------------- sheets
class Sheet:
    def __init__(self, key, spec, src_dir, manifest):
        self.key, self.spec = key, spec
        self.path = src_dir / spec['file']
        self.id = spec.get('sheet', key)
        man = manifest.get(self.id)
        raw = self.path.read_bytes()
        if man and sha(raw) != man['sha256']:
            raise SystemExit(f'{self.path}: SHA-256 differs from the handoff manifest (sources are immutable)')
        self.grid = tuple((man or {}).get('nominal_grid_cols_rows', spec.get('grid', (3, 2))))
        with Image.open(io.BytesIO(raw)) as im:
            px = np.asarray(im.convert('RGBA'))
        rects = None
        if spec['matte'] == 'gradient':
            rects = [tuple(r) + ([],) for r in spec['rects']]
        self.rgb, self.alpha = M.apply(px, spec, rects)
        self.H, self.W = self.alpha.shape
        self.lab, self.cells = M.segment(self.alpha, self.grid, mode=spec.get('segment', 'cell' if key.startswith('fx') else 'nearest'))

    def frame(self, i):
        """Frame i (1-based): RGBA float arrays cropped to its parts, plus the crop origin in sheet px."""
        ls = self.cells.get(i - 1, [])
        if not ls:
            raise SystemExit(f'{self.key}: frame {i} is empty')
        fs = self.spec.get('frames', {}).get(str(i), {})
        m = np.isin(self.lab, ls)
        if 'drop_detached_right_of' in fs:
            main = max(ls, key=lambda l: (self.lab == l).sum())
            X = fs['drop_detached_right_of']
            for l in ls:
                if l == main:
                    continue
                ys, xs = np.nonzero(self.lab == l)
                if xs.mean() > X:
                    m &= self.lab != l
        for ex, ey, ew, eh in fs.get('erase', []):
            m[ey:ey + eh, ex:ex + ew] = False
        a = self.alpha * m
        ys, xs = np.nonzero(a > 0)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        return self.rgb[y0:y1, x0:x1], a[y0:y1, x0:x1], (int(x0), int(y0))


def silhouette(a):
    """Main body silhouette: the largest part of the opaque (> 0.5) matte."""
    m = a > .5
    lab, n = ndi.label(m)
    if n > 1:
        m = lab == int(np.argmax(ndi.sum(m, lab, range(1, n + 1)))) + 1
    return m


def measures(a):
    m = silhouette(a)
    ys, xs = np.nonzero(m)
    top, bot = ys.min(), ys.max() + 1
    h = bot - top
    band = m[max(top, bot - max(6, int(h * .06))):bot]
    cols = band.any(0)
    lab, n = ndi.label(cols)
    feet = []
    for i in range(1, n + 1):
        cx = np.nonzero(lab == i)[0]
        if len(cx) >= 4:
            feet.append((cx.min(), cx.max()))
    rear = (feet[0][0] + feet[0][1]) / 2 if feet else float(xs.mean())
    mid = (feet[0][0] + feet[-1][1]) / 2 if feet else float(xs.mean())
    hip_rows = m[top + int(h * .45):top + int(h * .58)]
    hc = [((np.flatnonzero(r).min() + np.flatnonzero(r).max()) / 2) for r in hip_rows if r.any()]
    hip = float(np.median(hc)) if hc else float(xs.mean())
    # front point (the leading hand of a cast or a punch): the rightmost silhouette pixel above the hips
    up = m[top:top + int(h * .62)]
    cx = np.nonzero(up.any(0))[0]
    fx_ = float(cx.max()) if len(cx) else float(xs.max())
    fy_ = float(top + np.nonzero(up[:, int(fx_)])[0].mean()) if len(cx) else float(top)
    return dict(height=float(h), bottom=float(bot), top=float(top), rear=float(rear), mid=float(mid), hip=hip, nfeet=len(feet), front=(fx_, fy_))


def resample(rgb, a, s):
    """Premultiplied resample of a float frame by s (area filter when shrinking)."""
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8), 'RGBA')
    return BBA.scale_img(im, s)


# ---------------------------------------------------------------------------------------------------------- packing
def pack(images, width=ATLAS_W):
    """Shelf packer, tallest first. images: {name: PIL RGBA}. Returns positions {name: (x, y)} and atlas size."""
    order = sorted(images, key=lambda n: (-images[n].height, n))
    x = y = shelf = 0
    pos = {}
    for n in order:
        w, h = images[n].width + 2 * PAD, images[n].height + 2 * PAD
        if x + w > width:
            x, y, shelf = 0, y + shelf, 0
        pos[n] = (x + PAD, y + PAD)
        x += w
        shelf = max(shelf, h)
    return pos, (width, y + shelf)


def write_atlas(images, path):
    pos, (W, H) = pack(images)
    H = (H + 3) // 4 * 4
    at = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for n, im in images.items():
        at.paste(im, pos[n])
    buf = io.BytesIO()
    at.save(buf, 'WEBP', lossless=True, quality=100, method=4, exact=False)
    return pos, (W, H), buf.getvalue(), at


# ---------------------------------------------------------------------------------------------------------- build
def build(review=False):
    R = json.loads(REQ.read_text())
    src_dir = ROOT / R['source_dir']
    manifest = {a['id']: a for a in json.loads((src_dir / 'manifest.json').read_text())['assets']}
    D = R['density']
    sheets = {k: Sheet(k, v, src_dir, manifest) for k, v in R['body'].items()}
    frames = {k: [sh.frame(i) for i in range(1, 7)] for k, sh in sheets.items()}
    meas = {k: [measures(f[1]) for f in fr] for k, fr in frames.items()}

    # scale: standing (existing idle) and guard reference heights in atlas px
    g = R['guard_ratio_from']
    gm = meas[g['sheet']]
    guard_h = R['standing_height'] * gm[g['guard'] - 1]['height'] / gm[g['standing'] - 1]['height']
    scale = {}

    def scale_of(k):
        if k in scale:
            return scale[k]
        ref = R['body'][k]['ref']
        h = meas[k][ref[0] - 1]['height']
        if ref[1] == 'guard':
            s = guard_h / h
        elif ref[1] == 'standing':
            s = R['standing_height'] / h
        else:                                   # [frame, other sheet, its frame]: same pose, same drawn height
            s = scale_of(ref[1]) * meas[ref[1]][ref[2] - 1]['height'] / h
        scale[k] = s
        return s

    for k in sheets:
        scale_of(k)

    # root offset from the rear foot, from the combat-idle guard (atlas px)
    ci = meas['combat_idle'][0]
    rear_to_root = (ci['mid'] - ci['rear']) * scale['combat_idle']

    out_imgs, out_meta, prov = {}, {}, {}
    for k, sh in sheets.items():
        s = scale[k]
        spec = R['body'][k]
        mode = spec['anchor']
        ref_i = spec['ref'][0] - 1
        cols, rows = sh.grid
        cw, ch = sh.W / cols, sh.H / rows
        rb = {}
        for i, (rgb, a, (x0, y0)) in enumerate(frames[k]):
            rb.setdefault(i // cols, []).append(meas[k][i]['bottom'] + y0)
        rowbase = {r: float(np.median(v)) for r, v in rb.items()}
        # cell mode: the reference frame's rear foot, relative to its cell, places every frame of the sheet
        rx0, ry0 = frames[k][ref_i][2]
        cell_off = meas[k][ref_i]['rear'] + rx0 - (ref_i % cols) * cw
        for i, (rgb, a, (x0, y0)) in enumerate(frames[k]):
            mm = meas[k][i]
            fs = spec.get('frames', {}).get(str(i + 1), {})
            r = i // cols
            base_y = rowbase[r] if fs.get('row_baseline') else mm['bottom'] + y0       # sheet px
            if mode == 'rear_foot':
                root_x = (mm['rear'] + x0) + rear_to_root / s
            elif mode == 'hip':
                root_x = mm['hip'] + x0
            elif mode == 'cell':
                root_x = (i % cols) * cw + cell_off + rear_to_root / s
            else:
                raise SystemExit(f'{k}: unknown anchor {mode}')
            im = resample(rgb, a, s)
            name = f'{k}{i}'
            ox = (x0 - root_x) * s / D
            oy = (y0 - base_y) * s / D
            out_imgs[name] = im
            out_meta[name] = dict(w=im.width / D, h=im.height / D, res=D, ox=round(ox, 3), oy=round(oy, 3),
                                  hand=[round((mm['front'][0] + x0 - root_x) * s / D, 2), round((mm['front'][1] + y0 - base_y) * s / D, 2)])
            prov[name] = dict(sheet=sh.id, frame=i + 1, source_rect=[x0, y0, int(a.shape[1]), int(a.shape[0])], scale=round(s, 5),
                              anchor=mode, root_src=[round(root_x, 1), round(base_y, 1)], height_atlas_px=round(mm['height'] * s, 1))

    # ------------------------------------------------------------------ effects
    fx_imgs, fx_meta = {}, {}
    fxsheets = {}
    for k, spec in R['fx'].items():
        if 'from_body' in spec:
            continue
        sh = Sheet(k, spec, src_dir, manifest)
        fxsheets[k] = sh
        n = sh.grid[0] * sh.grid[1]
        fr = [sh.frame(i) for i in range(1, n + 1)]
        fit = spec['fit']
        if fit[0] == 'width':
            ss = [fit[1] * D / max(f[1].shape[1] for f in fr)] * n
        elif fit[0] == 'width_of_frame':
            ss = [fit[2] * D / fr[fit[1] - 1][1].shape[1]] * n
        elif fit[0] == 'max_side_each':
            ss = [fit[1] * D / max(f[1].shape) for f in fr]
        names = [f'{k}_{spec["names"][i]}' for i in range(n)] if 'names' in spec else [f'{k}{i}' for i in range(n)]
        # one pivot for an animated sheet (the effect does not jump between frames): union box of all frames,
        # aligned on the sheet's cells
        cols = sh.grid[0]
        cw, ch = sh.W / cols, sh.H / sh.grid[1]
        loc = [(x0 - (i % cols) * cw, y0 - (i // cols) * ch, f_a.shape[1], f_a.shape[0]) for i, (_, f_a, (x0, y0)) in enumerate(fr)]
        for i, (rgb, a, (x0, y0)) in enumerate(fr):
            s = ss[i]
            piv = spec.get('pivots', {}).get(spec['names'][i], spec['pivot']) if 'names' in spec else spec['pivot']
            if 'names' in spec:          # modular items: each is its own static piece
                lx, ly, lw, lh = 0, 0, a.shape[1], a.shape[0]
                bx = {'center': lw / 2, 'bottom_center': lw / 2, 'left_center': 0, 'right_center': lw}[piv]
                by = {'center': lh / 2, 'bottom_center': lh, 'left_center': lh / 2, 'right_center': lh / 2}[piv]
                ox, oy = -bx * s / D, -by * s / D
            else:
                ux0 = min(l[0] for l in loc)
                uy0 = min(l[1] for l in loc)
                ux1 = max(l[0] + l[2] for l in loc)
                uy1 = max(l[1] + l[3] for l in loc)
                if piv == 'center':
                    px_, py_ = (ux0 + ux1) / 2, (uy0 + uy1) / 2
                elif piv == 'rear_center':
                    px_, py_ = ux0, (uy0 + uy1) / 2
                elif piv == 'eye':                # bolt: the drawn red eye of the widest frame is the collision centre
                    px_, py_ = (ux0 + ux1) / 2, (uy0 + uy1) / 2
                    eye = _eye(fr, loc)
                    if eye:
                        px_, py_ = eye
                ox = (loc[i][0] - px_) * s / D
                oy = (loc[i][1] - py_) * s / D
            im = resample(rgb, a, s)
            fx_imgs[names[i]] = im
            fx_meta[names[i]] = dict(w=im.width / D, h=im.height / D, res=D, ox=round(ox, 3), oy=round(oy, 3))
            prov[names[i]] = dict(sheet=sh.id, frame=i + 1, source_rect=[x0, y0, int(a.shape[1]), int(a.shape[0])], scale=round(s, 5), pivot=piv)

    # grasp tendril from the baked body frames: everything right of the wrist, feathered at the cut
    for k, spec in R['fx'].items():
        if 'from_body' not in spec:
            continue
        body = spec['from_body']
        s = scale[body]
        for j, fi in enumerate(spec['frames']):
            rgb, a, (x0, y0) = frames[body][fi - 1]
            cut = spec['split_x'][str(fi)] - x0
            xs = np.arange(a.shape[1])[None, :]
            w = np.clip((xs - cut) / spec['feather'] + .5, 0, 1)
            a2 = a * w
            ys_, xs_ = np.nonzero(a2 > .02)
            bx0, by0, bx1, by1 = xs_.min(), ys_.min(), xs_.max() + 1, ys_.max() + 1
            im = resample(rgb[by0:by1, bx0:bx1], a2[by0:by1, bx0:bx1], s)
            name = f'{k}{j}'
            # pivot: the cut point (the hand), vertically at the tendril's mass centre near the cut
            col = a2[:, max(0, int(cut)):int(cut) + 20]
            cy = float((np.arange(a.shape[0])[:, None] * col).sum() / max(col.sum(), 1e-6))
            fx_imgs[name] = im
            fx_meta[name] = dict(w=im.width / D, h=im.height / D, res=D, ox=round((bx0 - cut) * s / D, 3), oy=round((by0 - cy) * s / D, 3),
                                 length=round((bx1 - cut) * s / D, 3))
            prov[name] = dict(sheet=R['body'][body].get('sheet', body), frame=fi, source_rect=[int(x0 + bx0), int(y0 + by0), int(bx1 - bx0), int(by1 - by0)],
                              scale=round(s, 5), cut_x=spec['split_x'][str(fi)])
        # hand point of the baked frame (logical, from the root): where the tendril starts on the body
        for fi in spec['frames']:
            rgb, a, (x0, y0) = frames[body][fi - 1]
            nm = f'{body}{fi - 1}'
            col = a[:, max(0, spec['split_x'][str(fi)] - x0):spec['split_x'][str(fi)] - x0 + 20]
            cy = float((np.arange(a.shape[0])[:, None] * col).sum() / max(col.sum(), 1e-6))
            fx_meta[f'{k}{spec["frames"].index(fi)}']['hand'] = [round(out_meta[nm]['ox'] + (spec['split_x'][str(fi)] - x0) * s / D, 3),
                                                                 round(out_meta[nm]['oy'] + cy * s / D, 3)]

    return R, out_imgs, out_meta, fx_imgs, fx_meta, prov, scale, guard_h, frames, sheets


def _eye(fr, loc):
    """Centre of the red eye in the widest bolt frame, in cell coordinates."""
    i = max(range(len(fr)), key=lambda i: fr[i][1].shape[1])
    rgb, a, _ = fr[i]
    red = (rgb[..., 0] > 150) & (rgb[..., 1] < 90) & (rgb[..., 2] < 90) & (a > .5)
    if red.sum() < 5:
        return None
    ys, xs = np.nonzero(red)
    return loc[i][0] + float(xs.mean()), loc[i][1] + float(ys.mean())


ANIMS = None


def anims_of(names):
    out = {}
    for n in names:
        base = n.rstrip('0123456789')
        out.setdefault(base, []).append(n)
    return {k: sorted(v, key=lambda n: int(n[len(k):]) if n[len(k):].isdigit() else 0) for k, v in out.items()}


def main():
    check = '--check' in sys.argv
    review = '--review' in sys.argv
    R, imgs, meta, fximgs, fxmeta, prov, scale, guard_h, frames, sheets = build(review)
    outs = {}
    pos, size, data, at = write_atlas(imgs, None)
    for n, p in pos.items():
        meta[n] = dict(x=p[0], y=p[1], **meta[n])
    body = {
        '_notes': 'GENERATED by tools/build_alex_combat.py from art/requests/alex_combat.json (do not edit). Packed, trimmed body '
                  'frames of Alex\'s combat animations at density 4 (448 cell, feet 224,432 like alex_atlas). ox, oy: logical '
                  'offset of the frame\'s top-left from the feet anchor, facing right.',
        'format': 'shadows2d.packed_frames/1', 'image': 'alex_combat_atlas.webp', 'res': R['density'], 'cell': R['cell'],
        'anchor': R['anchor'], 'size': list(size),
        'frames': {n: meta[n] for n in sorted(meta)}, 'anims': anims_of(sorted(meta)),
        'aliases': {k: v for k, v in R.get('aliases', {}).get('body', {}).items()},
    }
    outs[ATL / 'alex_combat_atlas.webp'] = data
    outs[ATL / 'alex_combat.json'] = (json.dumps(body, indent=1) + '\n').encode()
    fpos, fsize, fdata, fat = write_atlas(fximgs, None)
    for n, p in fpos.items():
        fxmeta[n] = dict(x=p[0], y=p[1], **fxmeta[n])
    fx = {
        '_notes': 'GENERATED by tools/build_alex_combat.py from art/requests/alex_combat.json (do not edit). Alex\'s standalone '
                  'shadow effects at density 4. ox, oy: logical offset of the frame\'s top-left from the effect pivot (facing right).',
        'format': 'shadows2d.packed_frames/1', 'image': 'alex_combat_fx_atlas.webp', 'res': R['density'], 'size': list(fsize),
        'frames': {n: fxmeta[n] for n in sorted(fxmeta)}, 'anims': anims_of(sorted(fxmeta)),
        'aliases': {k: v for k, v in R.get('aliases', {}).get('fx', {}).items()},
    }
    outs[ATL / 'alex_combat_fx_atlas.webp'] = fdata
    outs[ATL / 'alex_combat_fx.json'] = (json.dumps(fx, indent=1) + '\n').encode()
    lib = {'_notes': 'GENERATED by tools/build_alex_combat.py: per-frame provenance (source rect in the approved sheet, scale, anchor).',
           'guard_height_atlas_px': round(guard_h, 2), 'standing_height_atlas_px': R['standing_height'],
           'sheet_scale': {k: round(v, 5) for k, v in scale.items()}, 'frames': prov}
    outs[LIB / 'frames.json'] = (json.dumps(lib, indent=1) + '\n').encode()
    # contact sheets at 2x gameplay scale (density 4 -> 0.5)
    for tone, col in (('dark', (28, 24, 34, 255)), ('light', (214, 206, 198, 255))):
        outs[LIB / f'contact_{tone}.webp'] = contact(imgs, meta, col)
    if check:
        bad = [str(p.relative_to(ROOT)) for p, b in outs.items() if not p.is_file() or p.read_bytes() != b]
        if bad:
            raise SystemExit('outdated (re-run tools/build_alex_combat.py): ' + ', '.join(bad))
        print(f'alex_combat: OK ({len(meta)} body frames, {len(fxmeta)} effect frames)')
        return
    for p, b in outs.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
    print(f'alex_combat: {len(meta)} body frames -> {size[0]}x{size[1]}; {len(fxmeta)} effect frames -> {fsize[0]}x{fsize[1]}')
    print('guard height', round(guard_h, 1), 'scales', {k: round(v, 3) for k, v in scale.items()})
    if review:
        rd = ROOT / 'build/alex_combat_review'
        rd.mkdir(parents=True, exist_ok=True)
        for tone, col in (('dark', (28, 24, 34, 255)), ('light', (214, 206, 198, 255))):
            for k in R['body']:
                strip(imgs, meta, [f'{k}{i}' for i in range(6)], col, 1.0).save(rd / f'{k}_{tone}.png')
            fxk = sorted({n.rstrip('0123456789') if not n.startswith('fx_mod_') else 'fx_mod' for n in fxmeta})
            for k in fxk:
                ns = [n for n in sorted(fxmeta) if (n.startswith('fx_mod_') if k == 'fx_mod' else n.rstrip('0123456789') == k)]
                strip(fximgs, fxmeta, ns, col, 1.0, fx=True).save(rd / f'{k}_{tone}.png')


def strip(imgs, meta, names, col, k, fx=False):
    """Frames side by side on their common root at scale k of the atlas (1.0 = density 4), with the root line."""
    D = 4
    ox = [meta[n]['ox'] * D * k for n in names]
    oy = [meta[n]['oy'] * D * k for n in names]
    ws = [imgs[n].width * k for n in names]
    hs = [imgs[n].height * k for n in names]
    left = min(ox)
    right = max(o + w for o, w in zip(ox, ws))
    top = min(oy)
    bot = max(max(o + h for o, h in zip(oy, hs)), 8)
    cw = int(right - left) + 20
    H = int(bot - top) + 30
    out = Image.new('RGBA', (cw * len(names), H), col)
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    for i, n in enumerate(names):
        im = imgs[n] if k == 1 else imgs[n].resize((max(1, int(imgs[n].width * k)), max(1, int(imgs[n].height * k))), Image.LANCZOS)
        X = i * cw + 10 - left
        Y = 10 - top
        out.alpha_composite(im, (int(round(X + ox[i])), int(round(Y + oy[i]))))
        d.line([(i * cw, Y), ((i + 1) * cw, Y)], fill=(0, 200, 120, 255))
        d.line([(X, Y - 6), (X, Y + 6)], fill=(255, 60, 60, 255), width=2)
        d.text((i * cw + 4, H - 14), n, fill=(255, 255, 0, 255))
    return out


def contact(imgs, meta, col):
    names = sorted(imgs)
    groups = anims_of(names)
    rows = []
    for k, ns in groups.items():
        rows.append(strip(imgs, meta, ns, col, .5))
    W = max(r.width for r in rows)
    H = sum(r.height for r in rows)
    out = Image.new('RGBA', (W, H), col)
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    buf = io.BytesIO()
    out.save(buf, 'WEBP', quality=82, method=4)
    return buf.getvalue()


if __name__ == '__main__':
    main()
