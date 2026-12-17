#!/usr/bin/env python3
"""Build Alex's illustrated art package from art/requests/alex_illustrated.json.

    python tools/build_alex_illustrated.py            # extract, normalise, pack, write metadata
    python tools/build_alex_illustrated.py --check    # verify sources and rebuild nothing

Inputs are the immutable approved boards in art/source/alex_illustrated_2026-12-03/ (December 3, 2026 handoff,
AlexImages.zip). The manifest holds every source rectangle, the per-sheet scale calibration and the anchor rule of
each frame family. Outputs:

  art/sheets/alex_illustrated/full/<outfit>/<sheet>/<frame>.png   transparent crops at source resolution
  art/sheets/alex_illustrated/frames.json                         provenance, crop boxes, scale, anchors, cells
  art/sheets/alex_illustrated/contact_<outfit>.png                numbered extraction previews (light/dark)
  art/sheets/alex_illustrated/preview/*.gif                       short animation previews
  art/atlases/prototype/<atlas>.png + atlas_meta.json entries     runtime atlases (density 4, 112 logical cell)

Scale: one body scale per sheet, derived from a standing reference (or a documented pose factor / board length /
visual calibration when a sheet has no standing pose). Frames are never resized to a common bounding-box height.
Anchors: hips for standing locomotion, the planted feet for actions, the board for skateboard frames, the body's centre of mass
for the back-view ladder, and one shared anchor for the two-person hospital frames. Spell, mist and prop pixels stay in
the frame but never enter scale or anchor measurements.
"""
import hashlib
import json
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from cut_library_pieces import scale_img  # noqa: E402

REQUEST = ROOT / 'art/requests/alex_illustrated.json'
OUT = ROOT / 'art/sheets/alex_illustrated'
ATLAS_DIR = ROOT / 'art/atlases/prototype'
PAD = 6


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------------------------------------- matte
def matte_magenta(sub):
    """Soft key for a flat magenta backing: alpha from the magenta excess, then the backing is unmixed.

    Subject pixels have little or no magenta excess (min(R,B) - G); the backing has ~240. Partial pixels (hair,
    spray mist, the anti-aliased silhouette) get partial alpha and their colour is recovered by removing the
    backing's contribution, so edges carry no pink fringe on light or dark ground."""
    px = sub.astype(np.float32)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    mag = np.minimum(r, b) - g
    hard_bg = (mag > 90) & (r > 150) & (b > 150)
    bg = np.median(px[hard_bg], axis=0) if hard_bg.sum() > 50 else np.array([245., 10., 245.])
    bg_mag = max(120.0, float(min(bg[0], bg[2]) - bg[1]))
    # Magenta excess a subject pixel may have: purple knit and denim reach ~45. Bright pinkish pixels (min(R,B) > 200)
    # are spray mist or highlights blended with the backing, never subject colour, so they key from a lower floor.
    lo = np.where(np.minimum(r, b) > 200, 8.0, 45.0)
    alpha = np.clip((bg_mag - mag) / (bg_mag - lo), 0, 1)
    alpha[mag <= lo] = 1.0
    a = np.maximum(alpha, 1e-3)[..., None]
    rgb = (px - (1 - alpha[..., None]) * bg) / a
    # residual spill on nearly opaque edge pixels: pull R and B down toward G by the remaining excess
    spill = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 8, 0, None) * (alpha < .98)
    rgb[..., 0] -= spill
    rgb[..., 2] -= spill
    alpha[alpha < .06] = 0
    return np.clip(rgb, 0, 255), alpha


def matte_alpha(sub, ramp=(40, 200)):
    """RGBA boards whose figures sit on a hidden backdrop: the stored alpha is the matte, but the body is ~240 and a
    faint haze (alpha 1-40) surrounds it. Remap so the body is opaque and the haze disappears (ramp: alpha mapped to
    0 at ramp[0] and to 1 at ramp[1])."""
    px = sub.astype(np.float32)
    lo, hi = ramp
    alpha = np.clip((px[..., 3] - lo) / (hi - lo), 0, 1)
    return px[..., :3], alpha


def _backing(cand, min_area):
    """Backing candidates that touch the border, plus enclosed candidate holes of at least min_area px (gaps between
    an arm and the body)."""
    lab, n = ndi.label(cand)
    if n == 0:
        return cand
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    area = ndi.sum(cand, lab, range(1, n + 1))
    return np.isin(lab, [i + 1 for i in range(n) if (i + 1) in border or area[i] >= min_area])


def matte_black(sub, thresh=4, hole_area=40, soft=10):
    """Pure-black backing (2026-12-17 sheet A): the backing is near-zero pixels reachable from the border (+ enclosed
    near-zero holes). Dark linework (> thresh) is never keyed, so outlines stay opaque; only boundary pixels that are
    themselves barely above black (<= soft) get a partial alpha."""
    px = sub[..., :3].astype(np.float32)
    v = px.max(2)
    bg = _backing(v <= thresh, hole_area)
    alpha = (~bg).astype(np.float32)
    edge = (~bg) & ndi.binary_dilation(bg) & (v <= soft)
    alpha[edge] = np.clip((v[edge] - thresh) / (soft - thresh + 1), .25, 1)
    rgb = np.where(alpha[..., None] > 0, px / np.maximum(alpha, 1e-3)[..., None], 0)
    return np.clip(rgb, 0, 255), alpha


def matte_checker(sub, light=243, chroma=8, ink=200, close=2, hole_area=60, mist=None, mist_far=4, mist_blur=0.0):
    """Baked near-white checkerboard (2026-12-17 sheets B and D; squares differ by only a few levels, so no colour key).
    1) backing: light, neutral pixels connected to the border (+ large enclosed holes);
    2) figure core: everything enclosed by the dark outline (lum < ink, closed by `close` px so a hairline gap where
       spray meets the body does not open the pale tank top to the backing);
    3) every other pixel is unmixed against the local backing colour. Its foreground colour is the nearest core pixel
       within mist_far px (anti-aliased outline) or, farther out, the sheet's mist colour (spray), whose alpha is
       smoothed by mist_blur because the checker modulates faint mist square by square."""
    px = sub[..., :3].astype(np.float32)
    lum = px.mean(2)
    back = _backing((lum >= light) & (px.max(2) - px.min(2) <= chroma), hole_area)
    W = np.full(px.shape, 252.0, np.float32)
    if back.any():
        idx = ndi.distance_transform_edt(~back, return_distances=False, return_indices=True)
        W = ndi.uniform_filter(px[idx[0], idx[1]], size=(9, 9, 1))
    dark = lum < ink
    core = ndi.binary_fill_holes(ndi.binary_closing(dark, iterations=close) | dark) & ~back
    outer = ~core
    dist, ind = ndi.distance_transform_edt(outer, return_indices=True)
    F = px[ind[0], ind[1]]
    far = dist > mist_far
    if mist is not None:
        F[far] = np.array(mist, np.float32)
    d = W - F
    a_out = np.clip(((W - px) * d).sum(2) / np.maximum((d * d).sum(2), 1.0), 0, 1)
    if mist is not None and mist_blur:
        sm = ndi.gaussian_filter(np.where(outer & far, a_out, 0), mist_blur)
        wt = ndi.gaussian_filter((outer & far).astype(np.float32), mist_blur)
        a_out = np.where(far, sm / np.maximum(wt, 1e-3), a_out)
    a_out[a_out < np.where(far, .07, .05)] = 0
    alpha = np.where(outer, a_out, 1.0).astype(np.float32)
    alpha[back] = 0
    rgb = np.where(outer[..., None], (px - (1 - alpha[..., None]) * W) / np.maximum(alpha, 1e-3)[..., None], px)
    low = outer & (alpha > 0) & (alpha < .35)          # faint mist: its own colour (unmixing would amplify checker noise)
    rgb[low] = F[low]
    return np.clip(rgb, 0, 255), alpha


def isolate(alpha, keep, min_frac=0.002):
    """Drop specks. keep='main': the largest connected part only; 'all': every part above min_frac of the mass;
    'none': keep every pixel (soft spray mist that never reaches the solid threshold)."""
    if keep == 'none':
        return alpha
    solid = alpha > .35
    lab, n = ndi.label(ndi.binary_dilation(solid, iterations=2))
    if n <= 1:
        return alpha
    mass = ndi.sum(alpha, lab, range(1, n + 1))
    if keep == 'main':
        ok = {int(np.argmax(mass)) + 1}
    else:
        ok = {i + 1 for i, m in enumerate(mass) if m >= mass.sum() * min_frac}
    return alpha * np.isin(lab, list(ok))


def cut(board, rect, matte, keep, ramp=(40, 200), min_alpha=0.0, params=None):
    x, y, w, h = rect
    x0, y0 = max(0, x - PAD), max(0, y - PAD)
    x1, y1 = min(board.shape[1], x + w + PAD), min(board.shape[0], y + h + PAD)
    sub = board[y0:y1, x0:x1]
    if matte == 'magenta':
        rgb, alpha = matte_magenta(sub[..., :3])
    elif matte == 'black':
        rgb, alpha = matte_black(sub, **(params or {}))
    elif matte == 'checker':
        rgb, alpha = matte_checker(sub, **(params or {}))
    else:
        rgb, alpha = matte_alpha(sub, ramp)
    alpha = isolate(alpha, keep)
    alpha[alpha < min_alpha] = 0                     # optional: invisible remnants would only stretch the crop box
    ys, xs = np.nonzero(alpha > 0)
    if not len(ys):
        raise ValueError(f'empty crop at {rect}')
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgb = rgb * (alpha[..., None] > 0)
    rgba = np.dstack([rgb, alpha * 255])[by0:by1, bx0:bx1]
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA'), [int(x0 + bx0), int(y0 + by0), int(bx1 - bx0), int(by1 - by0)]


# --------------------------------------------------------------------------------------------- measurement
def body_mask(im):
    """Opaque pixels of the largest part: excludes detached spell tendrils, mist and props from measurement."""
    a = np.asarray(im)[..., 3] > 128
    lab, n = ndi.label(a)
    if n > 1:
        a = lab == (int(np.argmax(ndi.sum(a, lab, range(1, n + 1)))) + 1)
    return a


def body_height(im, top_cut=None):
    m = body_mask(im)
    ys = np.nonzero(m.any(1))[0]
    return float(ys[-1] - (top_cut if top_cut is not None else ys[0]) + 1)


def hip_x(m, lo=.50, hi=.58):
    ys = np.nonzero(m.any(1))[0]
    top, h = ys[0], ys[-1] - ys[0] + 1
    c = []
    for row in m[round(top + h * lo):round(top + h * hi)]:
        xs = np.flatnonzero(row)
        if len(xs):
            c.append((xs.min() + xs.max()) / 2)
    return float(statistics.median(c)) if c else m.shape[1] / 2


def base_x(m, frac=.12):
    ys, xs = np.nonzero(m)
    cut_y = ys.max() - max(2, (ys.max() - ys.min()) * frac)
    return float(xs[ys >= cut_y].mean())


def board_extent(im):
    """Left/right of the skateboard: the widest run in the lowest 7% of the figure (deck + wheels)."""
    m = np.asarray(im)[..., 3] > 128
    ys = np.nonzero(m.any(1))[0]
    band = m[int(ys[-1] - (ys[-1] - ys[0]) * .07):ys[-1] + 1]
    cols = np.flatnonzero(band.any(0))
    return float(cols.min()), float(cols.max() + 1)



def anchor(im, mode):
    m = body_mask(im)
    ys = np.nonzero(m.any(1))[0]
    bottom = float(ys[-1] + 1)
    if mode == 'hip':
        return hip_x(m), bottom
    if mode == 'base_feet':
        return base_x(m), bottom
    if mode == 'board':
        l, r = board_extent(im)
        return (l + r) / 2, float(np.nonzero((np.asarray(im)[..., 3] > 128).any(1))[0][-1] + 1)
    if mode == 'bottom_center':
        cols = np.flatnonzero(m.any(0))
        return (cols.min() + cols.max() + 1) / 2, bottom
    if mode == 'ladder':
        # Back-view climbing: the body's centre of mass (torso-dominated) is the stable point between rungs;
        # the bottom foot and the raised fists alternate from frame to frame.
        return hip_x(m, .45, .6), float(np.nonzero(m)[0].mean())
    if mode == 'pair':
        return hip_x(m, .50, .60), bottom
    raise ValueError(mode)


# --------------------------------------------------------------------------------------------- build
def extract(M):
    crops, records = {}, {}
    for sid, S in M['sheets'].items():
        path = ROOT / S['file']
        if sha(path) != S['sha256']:
            raise SystemExit(f'{path}: SHA-256 mismatch (sources are immutable)')
        with Image.open(path) as src:
            if list(src.size) != S['size_px']:
                raise SystemExit(f'{path}: dimensions changed')
            board = np.asarray(src.convert('RGBA' if S['matte'] == 'alpha' else 'RGB'))
        for F in S['frames']:
            x, y, w, h = F['rect']
            if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > board.shape[1] or y + h > board.shape[0]:
                raise SystemExit(f'{sid}.{F["id"]}: rectangle outside the source')
            im, box = cut(board, F['rect'], S['matte'], F.get('keep', S.get('keep', 'all')), tuple(S.get('alpha_ramp', (40, 200))), S.get('min_alpha', 0.0), S.get('matte_params'))
            crops[sid, F['id']] = im
            records[sid, F['id']] = dict(crop_box=box)
    return crops, records


def calibrate(M, crops):
    """Source pixels -> atlas pixels, one factor per sheet."""
    D = M['density']
    scales, notes = {}, {}
    order = sorted(M['sheets'], key=lambda s: M['sheets'][s]['scale_ref']['method'] == 'same_scale_as')
    for sid in order:
        S = M['sheets'][sid]
        R = S['scale_ref']
        H = M['outfits'][S['outfit']]['standing_height']
        frames = [f['id'] for f in S['frames']]
        meth = R['method']
        if meth in ('standing', 'standing_backview'):
            ref = statistics.median(body_height(crops[sid, f], R.get('top_cut', {}).get(f)) for f in R['frames'])
            k = R.get('factor', 1.0)
            scales[sid] = H * k * D / ref
            notes[sid] = f'reference {R["frames"]} = {ref:.0f} px -> {H} x {k} logical' + (f' ({R["note"]})' if 'note' in R else '')
        elif meth == 'pose_factor':
            med = statistics.median(body_height(crops[sid, f]) for f in frames)
            target = H * R['factor']
            scales[sid] = target * D / med
            notes[sid] = f'median pose height {med:.0f} px = {R["factor"]} x standing'
        elif meth == 'height_px':
            px = body_height(crops[sid, R['frame']])
            scales[sid] = R['logical'] * D / px
            notes[sid] = f'{R["frame"]}: {px:.0f} px = {R["logical"]} logical (visual calibration against the standing scale)'
        elif meth == 'evan_height':
            ref = statistics.median(body_height(crops[sid, f]) for f in R['frames'])
            scales[sid] = M['evan_standing_height'] * D / ref
            notes[sid] = f'Evan standing in {R["frames"]} = {ref:.0f} px -> {M["evan_standing_height"]} logical'
        elif meth == 'same_scale_as':
            scales[sid] = scales[R['sheet']] * R.get('ratio', 1.0)
            notes[sid] = f'same scale as {R["sheet"]}' + (f' x {R["ratio"]}' if 'ratio' in R else '')
        else:
            raise SystemExit(f'{sid}: unknown scale method {meth}')
    return scales, notes


def cell_ref_anchor(M, sid, fid, crops, records, mode_ref):
    """'cell_ref' anchor: the x of the reference frame's planted feet, taken at the same position inside every frame's
    source rectangle, so displacement drawn inside the cells (a backward step, a stagger, a slide off a chair) is kept;
    y is the frame's own lowest body row (the floor)."""
    S = M['sheets'][sid]
    rects = {f['id']: f['rect'] for f in S['frames']}
    ref = S['anchor_ref']
    rax, _ = anchor(crops[sid, ref], mode_ref)
    rel = records[sid, ref]['crop_box'][0] + rax - rects[ref][0]
    ax = rects[fid][0] + rel - records[sid, fid]['crop_box'][0]
    a = np.asarray(crops[sid, fid])[..., 3] > 128
    ay = float(np.nonzero(a.any(1))[0][-1] + 1)          # lowest opaque row of the whole frame
    return ax, ay


def register(M, crops, scales, records=None):
    """Scaled sprite + its position inside a cell (atlas pixels) for every frame."""
    D = M['density']
    AX, AY = M['anchor']
    placed = {}
    for sid, S in M['sheets'].items():
        for F in S['frames']:
            fid = F['id']
            mode = S['anchors'].get(fid, S['anchors']['default'])
            src = crops[sid, fid]
            if mode == 'cell_ref':
                ax, ay = cell_ref_anchor(M, sid, fid, crops, records, S.get('anchor_ref_mode', 'base_feet'))
            else:
                ax, ay = anchor(src, mode)
            s = scales[sid]
            sprite = scale_img(src, s, soft=True)
            dx, dy = F.get('offset', [0, 0])
            off = S.get('anchor_offset', {}).get(mode, [0, 0])
            x = round(AX - ax * s + (dx + off[0]) * D)
            y = round(AY - ay * s + (dy + off[1]) * D)
            placed[sid, fid] = dict(sprite=sprite, x=x, y=y, mode=mode, anchor_src=[round(ax, 1), round(ay, 1)])
    return placed


def resolve(ref, placed):
    sid, fid = ref.split('.', 1)
    return placed[sid, fid]


def legacy_cell(spec, D):
    """A frame carried over from an existing atlas (no new art for that action): nearest-neighbour upscale of the old
    cell into the new density, aligned on the shared logical anchor."""
    meta = json.loads((ATLAS_DIR / 'atlas_meta.json').read_text())
    A = meta[spec['atlas']]
    if spec.get('variant'):
        A = A[spec['variant']]
    im = Image.open(ATLAS_DIR / A['src']).convert('RGBA')
    i = A['names'].index(spec['name'])
    c = A['cell']
    tile = im.crop(((i % A['cols']) * c, (i // A['cols']) * c, (i % A['cols']) * c + c, (i // A['cols']) * c + c))
    res = A.get('res', 1)
    k = D // res
    big = tile.resize((c * k, c * k), Image.NEAREST) if k != 1 else tile
    return big, A['ax'] * k, A['ay'] * k


def underlay_image(U, D):
    """A kit-atlas prop (engine px) at the atlas density, nearest-neighbour like the game's 1:1 kit blits."""
    kit = json.loads((ATLAS_DIR / U['kit']).read_text())['frames'][U['frame']]
    im = Image.open(ATLAS_DIR / U['image']).convert('RGBA').crop((kit['x'], kit['y'], kit['x'] + kit['w'], kit['y'] + kit['h']))
    return im.resize((im.width * D, im.height * D), Image.NEAREST)


def pack(M, placed, atlas_id, A):
    D = M['density']
    cell = A.get('logical_cell', M['logical_cell']) * D
    ax, ay = [v * D for v in A.get('logical_anchor', [M['anchor'][0] // D, M['anchor'][1] // D])]
    cols = A.get('cols', 8)
    names = list(A['frames'])
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cell, rows * cell))
    report = {}
    for i, name in enumerate(names):
        ref = A['frames'][name]
        left, top = (i % cols) * cell, (i // cols) * cell
        if isinstance(ref, dict):          # carried-over legacy cell
            big, lax, lay = legacy_cell(ref, D)
            bx, by = round(ax - lax), round(ay - lay)
            region = Image.new('RGBA', (cell, cell))
            region.alpha_composite(big, (max(0, bx), max(0, by)), (max(0, -bx), max(0, -by)))
            sheet.alpha_composite(region, (left, top))
            report[name] = dict(source=f"legacy:{ref['atlas']}#{ref['name']}", note=ref.get('note', 'no new art for this action'))
            continue
        P = resolve(ref, placed)
        x = P['x'] + ax - M['anchor'][0]
        y = P['y'] + ay - M['anchor'][1]
        sw, sh = P['sprite'].size
        if x < 0 or y < 0 or x + sw > cell or y + sh > cell:
            raise SystemExit(f'{atlas_id}.{name} ({ref}): {sw}x{sh} at ({x},{y}) exceeds the {cell}px cell')
        U = A.get('underlay')
        if U and name in U['frames']:          # scene furniture drawn behind the actor (not part of the approved art)
            prop = underlay_image(U, D)
            ux = round(ax + U['offset'][0] * D - prop.width / 2)
            uy = round(ay + U['offset'][1] * D - prop.height)
            sheet.alpha_composite(prop, (left + ux, top + uy))
        sheet.alpha_composite(P['sprite'], (left + x, top + y))
        report[name] = dict(source=ref, box=[x, y, sw, sh], **({'underlay': U['frame']} if U and name in U['frames'] else {}))
    for mode, seq in A['anims'].items():
        missing = [n for n in seq if n not in A['frames']]
        if missing:
            raise SystemExit(f'{atlas_id}: animation {mode} names missing frames {missing}')
    filename = A['src']
    sheet.save(ATLAS_DIR / filename, optimize=True)
    entry = dict(src=filename, cell=cell, ax=ax, ay=ay, res=D, cols=cols, names=names, anims=A['anims'], fps=A['fps'])
    for k in ('hold_last', 'no_shadow', 'no_mirror', 'aliases', 'outfit', 'switch', 'status', 'source'):
        if k in A:
            entry[k] = A[k]
    return entry, report


def contact(M, crops, placed, outfit, path):
    """Numbered extraction preview: every frame of an outfit on a light and a dark ground, at one scale."""
    items = [(sid, F['id']) for sid, S in M['sheets'].items() if S['outfit'] == outfit for F in S['frames']]
    tw, th = 150, 150
    cols = 12
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw, rows * (th * 2 + 16)), (24, 22, 28))
    d = ImageDraw.Draw(sheet)
    for i, key in enumerate(items):
        P = placed[key]
        spr = P['sprite']
        X, Y = (i % cols) * tw, (i // cols) * (th * 2 + 16)
        for j, ground in enumerate([(236, 232, 224), (34, 32, 40)]):
            tile = Image.new('RGBA', (448, 448), ground + (255,))
            tile.alpha_composite(spr, (max(0, P['x']), max(0, P['y'])))
            ImageDraw.Draw(tile).line([(0, M['anchor'][1]), (448, M['anchor'][1])], fill=(200, 60, 60, 255))
            ImageDraw.Draw(tile).line([(M['anchor'][0], 300), (M['anchor'][0], 448)], fill=(60, 160, 200, 255))
            sheet.paste(tile.convert('RGB').resize((tw, th), Image.LANCZOS), (X, Y + 16 + j * th))
        d.text((X + 3, Y + 2), f'{i:02d} {key[0]}.{key[1]}'[:26], fill=(255, 236, 180))
    sheet.save(path, optimize=True)


def preview(M, placed, name, refs, fps, path, ground=(52, 50, 64)):
    frames = []
    for ref in refs:
        P = resolve(ref, placed)
        tile = Image.new('RGBA', (448, 448), ground + (255,))
        ImageDraw.Draw(tile).line([(0, M['anchor'][1]), (448, M['anchor'][1])], fill=(90, 88, 104, 255), width=2)
        tile.alpha_composite(P['sprite'], (max(0, P['x']), max(0, P['y'])))
        img = tile.convert('RGB').resize((224, 224), Image.LANCZOS)
        ImageDraw.Draw(img).text((6, 4), name, fill=(240, 230, 210))
        frames.append(img)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0)


def build(check_only=False):
    M = json.loads(REQUEST.read_text())
    # The approved ZIP is kept outside the repository (2026-12-04 size pass; still in git history, see "kept"). Every board
    # inside it is checked by its own SHA-256 below, so the archive is only verified when a copy is present.
    arch = ROOT / M['archive']['path']
    if arch.exists() and sha(arch) != M['archive']['sha256']:
        raise SystemExit('archive SHA-256 mismatch')
    for extra in M.get('additional_archives', []):
        if (ROOT / extra['path']).exists() and sha(ROOT / extra['path']) != extra['sha256']:
            raise SystemExit(f"{extra['path']}: archive SHA-256 mismatch")
    crops, records = extract(M)
    scales, notes = calibrate(M, crops)
    placed = register(M, crops, scales, records)
    if check_only:
        print('sources, rectangles and calibration OK:', len(crops), 'frames')
        return
    full = OUT / 'full'
    for (sid, fid), im in crops.items():
        d = full / M['sheets'][sid]['outfit'] / sid
        d.mkdir(parents=True, exist_ok=True)
        im.save(d / f'{fid}.png', optimize=True)
    meta_path = ATLAS_DIR / 'atlas_meta.json'
    meta = json.loads(meta_path.read_text())
    atlas_reports = {}
    for atlas_id, A in M['runtime'].items():
        entry, report = pack(M, placed, atlas_id, A)
        key = A['meta_key']
        if A.get('merge_into_meta'):
            meta[key] = {**meta.get(key, {}), **entry}
        else:
            meta[key] = entry
        atlas_reports[atlas_id] = dict(meta_key=key, src=entry['src'], frames=report)
    meta_path.write_text(json.dumps(meta, indent=2) + '\n')
    frames = {}
    for (sid, fid), P in placed.items():
        S = M['sheets'][sid]
        frames.setdefault(sid, dict(file=S['file'], sha256=S['sha256'], outfit=S['outfit'], scale=round(scales[sid], 5),
                                    scale_note=notes[sid], frames={}))
        spr = P['sprite']
        frames[sid]['frames'][fid] = dict(rect=next(f['rect'] for f in S['frames'] if f['id'] == fid),
                                          crop_box=records[sid, fid]['crop_box'],
                                          full=f"art/sheets/alex_illustrated/full/{S['outfit']}/{sid}/{fid}.png",
                                          anchor=P['mode'], anchor_src=P['anchor_src'],
                                          logical_size=[round(spr.width / M['density'], 1), round(spr.height / M['density'], 1)],
                                          cell_box=[P['x'], P['y'], spr.width, spr.height])
    (OUT / 'frames.json').write_text(json.dumps(dict(
        _notes='GENERATED by tools/build_alex_illustrated.py from art/requests/alex_illustrated.json',
        archive=M['archive'], aliases=M['aliases'], sheets=frames, atlases=atlas_reports), indent=1) + '\n')
    for outfit in M['outfits']:
        contact(M, crops, placed, outfit, OUT / f'contact_{outfit}.png')
    pv = OUT / 'preview'
    pv.mkdir(exist_ok=True)
    for name, P in M.get('previews', {}).items():
        preview(M, placed, name, P['frames'], P['fps'], pv / f'{name}.gif')
    for sid in M['sheets']:
        print(f'{sid:22s} scale {scales[sid]:.4f}  {notes[sid]}')


if __name__ == '__main__':
    build('--check' in sys.argv)
