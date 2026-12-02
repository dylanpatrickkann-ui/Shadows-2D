#!/usr/bin/env python3
"""Fog overlays for Haven rooms: generate fog banks, merge sprites into fog, preview in a room.

    python tools/fog.py bank   [--shape bank|ribbon|sheet] [--width 480] [--height 96] [--thickness .6]
                               [--opacity .75] [--billow .35] [--seed 1] [--tile] ... -o out.png
    python tools/fog.py merge  FOG.png --sprite SRC@X,Y[,key=value...] [...] [--opacity .6] [--fade .4]
                               [--haze .3] [--embed .5] -o out.png
    python tools/fog.py preview LEVEL ROOM FOG.png --at X,Y [--zoom-fog] -o out.png

Python + Pillow + numpy; no browser. Output is straight-alpha RGBA PNG at engine px (1 px = 1 world px), like the
hand-painted mist_bank_* / mist_ribbon_* frames in haven_dock_kit_atlas. Every PNG gets a sidecar <name>.fog.json with
the exact parameters, so a fog can be regenerated or tweaked. See tools/FOG.md.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

DEFAULT_COLOR = '#98a8bf'  # mean colour of the painted Haven mist banks


# ---------------------------------------------------------------- noise
def _smooth(t):
    return t * t * (3 - 2 * t)


def smoothstep(e0, e1, x):
    """Hermite step from e0 to e1 (edges may be arrays; equal edges give a hard step)."""
    span = np.asarray(e1, np.float64) - e0
    safe = np.where(span == 0, 1, span)
    return np.where(span == 0, (x >= e0).astype(np.float64), _smooth(np.clip((x - e0) / safe, 0, 1)))


def fbm1(n, feature, rng, octaves=4, period=None):
    """1-D fractal value noise in [0,1] over n samples; features ~`feature` px; wraps when period is set."""
    out = np.zeros(n)
    amp, total = 1.0, 0.0
    x = np.arange(n) + .5
    for o in range(octaves):
        size = max(2.0, feature / (2 ** o))
        cells = max(1, int(round((period or n) / size)))
        size = (period or n) / cells
        lat = rng.random(cells + 1)
        if period:
            lat[-1] = lat[0]
        u = x / size
        i = np.floor(u).astype(int)
        t = _smooth(u - i)
        if period:
            i = i % cells
        else:
            i = np.minimum(i, cells - 1)
        out += amp * (lat[i] * (1 - t) + lat[i + 1] * t)
        total += amp
        amp *= .5
    return out / total


def fbm2(w, h, feature, rng, octaves=4, tile=False):
    """2-D fractal value noise in [0,1], shape (h, w); wraps horizontally when tile."""
    out = np.zeros((h, w))
    amp, total = 1.0, 0.0
    xs, ys = np.arange(w) + .5, np.arange(h) + .5
    for o in range(octaves):
        size = max(2.0, feature / (2 ** o))
        cx = max(1, int(round(w / size))) if tile else int(math.ceil(w / size)) + 1
        sx = w / cx if tile else size
        cy = int(math.ceil(h / size)) + 1
        lat = rng.random((cy + 1, cx + 1))
        if tile:
            lat[:, -1] = lat[:, 0]
        u, v = xs / sx, ys / size
        iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
        tu, tv = _smooth(u - iu), _smooth(v - iv)
        if tile:
            iu = iu % cx
        a = lat[np.ix_(iv, iu)] * (1 - tu) + lat[np.ix_(iv, iu + 1)] * tu
        b = lat[np.ix_(iv + 1, iu)] * (1 - tu) + lat[np.ix_(iv + 1, iu + 1)] * tu
        out += amp * (a * (1 - tv)[:, None] + b * tv[:, None])
        total += amp
        amp *= .5
    return out / total


def puff_profile(n, feature, rng, period=None):
    """Rounded crests in px: the upper envelope of squashed circular puffs (height 0.6 x radius), mean removed."""
    x = np.arange(n) + .5
    out = np.zeros(n)
    count = max(2, int(round(n / max(4.0, feature * .4))))
    for _ in range(count):
        c = rng.random() * n
        r = feature * (.15 + .35 * rng.random())
        d = x - c
        if period:
            d = (d + period / 2) % period - period / 2
        out = np.maximum(out, .6 * r * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)))
    return out - out.mean()


def hex_rgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float64) / 255


# ---------------------------------------------------------------- fog banks
SHAPES = ('bank', 'ribbon', 'sheet')


def make_fog(width=480, height=96, shape='bank', thickness=.6, opacity=.75, billow=.45, puffs=.5, feature=None, softness=None,
             bottom_soft=None, taper=.2, texture=.35, color=DEFAULT_COLOR, highlight=None, seed=1, tile=False,
             levels=0, pixel=1):
    """A fog overlay as an RGBA PIL image (straight alpha).

    thickness  0..1   how much of the height the fog fills (bank/sheet: from the bottom; ribbon: band height)
    opacity    0..1   peak alpha
    billow     0..1   how much the top edge (ribbon: the band) rises and falls along x
    puffs      0..1   rounded cumulus-like crests on the top edge (0 = smooth waves only)
    feature    px     size of the billows (default: ~height)
    softness   px     width of the soft top edge (default: 18% of the fog's thickness, at least 2)
    bottom_soft px    soft bottom edge for banks (default 8% of height)
    taper      0..0.5 share of the width over which the ends thin out (ignored when tile)
    texture    0..1   inner density variation
    highlight  hex    crest colour (default: colour lifted 25% toward white)
    tile              wrap horizontally so the image repeats seamlessly (repeat_x layers)
    levels     int    quantise alpha to this many steps (0 = smooth, like the painted mist)
    pixel      int    generate at 1/pixel resolution and scale up (chunkier pixels)
    """
    if shape not in SHAPES:
        raise ValueError('shape must be one of ' + ', '.join(SHAPES))
    if not (0 < thickness <= 1.5):
        raise ValueError('thickness must be in (0, 1.5]')
    if not (0 <= opacity <= 1):
        raise ValueError('opacity must be in [0, 1]')
    pixel = max(1, int(pixel))
    W, H = max(1, int(math.ceil(width / pixel))), max(1, int(math.ceil(height / pixel)))
    rng = np.random.default_rng(seed)
    feat = (feature or .7 * height) / pixel
    T = thickness * H                                     # mean fog height in px
    soft = (softness / pixel) if softness is not None else max(2.0, .18 * min(T, H))
    period = W if tile else None
    n1 = fbm1(W, feat, rng, period=period)
    n2 = fbm1(W, feat * .6, rng, period=period)
    pf = puff_profile(W, feat, rng, period=period)
    crest_px = puffs * billow * 1.6 * pf                        # rounded puffs on the top edge, px
    tex = fbm2(W, H, max(4.0, feat * .35), rng, tile=tile)
    grain = fbm2(W, H, 3.0, rng, octaves=2, tile=tile)
    x = np.arange(W) + .5
    y = (np.arange(H) + .5)[:, None]
    if tile or taper <= 0:
        tap = np.ones(W)
    else:
        tw = max(1.0, taper * W)
        tap = _smooth(np.clip(x / tw, 0, 1)) * _smooth(np.clip((W - x) / tw, 0, 1))
    if shape == 'ribbon':
        half = np.clip(.5 * T * (1 + billow * (2 * n1 - 1)) + .5 * crest_px, .05 * T, 2 * T) * tap
        cy = H / 2 + (2 * n2 - 1) * billow * .25 * H
        depth = half[None, :] - np.abs(y - cy[None, :])          # px inside the band
        edge = smoothstep(-soft / 2, soft / 2, depth)
        inner = np.clip(depth / np.maximum(half[None, :], 1), 0, 1)
        crest = 1 - np.clip((y - (cy - half)[None, :]) / np.maximum(half[None, :], 1), 0, 1)
        a = edge * (.75 + .25 * inner)
    else:
        h = np.clip(T * (1 + billow * (2 * n1 - 1)) + crest_px, .05 * T, 3 * T) * tap
        top = H - h
        depth = y - top[None, :]                                  # px below the top edge
        if shape == 'bank':
            edge = smoothstep(-soft / 2, soft / 2, depth)
            bs = (bottom_soft / pixel) if bottom_soft is not None else max(1.5, .08 * H)
            bottom = smoothstep(0, bs, H - y)
            inner = np.clip(depth / np.maximum(.55 * h[None, :], 1), 0, 1)
            a = edge * bottom * (.7 + .3 * inner)
        else:  # sheet: haze that thickens toward the bottom
            ramp = np.maximum(h[None, :] * .7, soft)
            a = smoothstep(-soft / 2, ramp, depth)
        crest = 1 - np.clip(depth / np.maximum(.35 * h[None, :], 1), 0, 1)
    a = a * (1 - texture * (1 - tex))
    a = np.clip(a * opacity, 0, 1)
    if levels and levels > 1:
        a = np.round(a * (levels - 1)) / (levels - 1)
    base = hex_rgb(color)
    hi = hex_rgb(highlight) if highlight else base + (1 - base) * .25
    k = (np.clip(crest, 0, 1) * (.6 + .4 * tex))[..., None]
    rgb = base * (1 - k) + hi * k
    rgb = rgb * (1 + .05 * (grain[..., None] - .5))           # faint grain, like the painted mist
    out = np.concatenate([np.clip(rgb, 0, 1), a[..., None]], axis=-1)
    im = Image.fromarray(np.round(out * 255).astype(np.uint8), 'RGBA')
    if pixel > 1:
        im = im.resize((W * pixel, H * pixel), Image.NEAREST).crop((0, 0, width, height))
    return im


# ---------------------------------------------------------------- premultiplied helpers
def to_pm(im):
    a = np.asarray(im.convert('RGBA'), np.float64) / 255
    a[..., :3] *= a[..., 3:4]
    return a


def from_pm(px):
    a = px[..., 3:4]
    rgb = np.where(a > 0, px[..., :3] / np.where(a > 0, a, 1), 0)
    return Image.fromarray(np.round(np.clip(np.concatenate([rgb, a], -1), 0, 1) * 255).astype(np.uint8), 'RGBA')


def over(top, bottom):
    return top + bottom * (1 - top[..., 3:4])


def fog_color(fog_pm):
    a = fog_pm[..., 3]
    if a.sum() <= 0:
        return hex_rgb(DEFAULT_COLOR)
    return fog_pm[..., :3].sum(axis=(0, 1)) / a.sum()


# ---------------------------------------------------------------- sprites
def load_sprite(src, engine=None):
    """A sprite and its anchor (x, y inside the image) from a PNG path or an engine atlas frame.

    path/to/file.png        anchor bottom-centre
    <env frame>             any environment/kit frame (haven_lamp_01, mist_bank_a, ...): anchor bottom-centre
    PROPS:<row>_<col>       prop-board cell (haven_props.png, the PROPR table): anchor bottom-centre
    <ATLAS>:<frame>         character atlas cell (SPR:evan:idle0, NS:x7, NSH:chuck_diner:seat_idle): anchor at the
                            sheet's feet (ax, ay), so the position is where the feet stand
    """
    p = Path(src)
    if p.suffix.lower() == '.png':
        if not p.is_file():
            raise ValueError('sprite file not found: %s' % src)
        im = Image.open(p).convert('RGBA')
        return im, (im.width / 2, im.height)
    from roomrender.engine import Engine
    E = engine or Engine(ROOT)
    if ':' in src:
        key, name = src.rsplit(':', 1)
        if key == 'PROPS':
            q = E.PROPR.get(name)
            if not q:
                raise ValueError('prop-board cell %r not in PROPR' % name)
            im = Image.open(ROOT / E.PROPS_FILE).convert('RGBA').crop((q[0], q[1], q[0] + q[2], q[1] + q[3]))
            return im, (im.width / 2, im.height)
        if key not in E.atlases:
            raise ValueError('unknown atlas %r; e.g. SPR:evan, NS, NSH:chuck_diner, EVX, CHK' % key)
        if not E.has_frame(key, name):
            raise ValueError('frame %r not in atlas %s' % (name, key))
        A = E.atlases[key]
        meta = E.META.get(key.split(':', 1)[1], {}) if key.startswith('NSH:') else {}
        ax = meta.get('ax', A['meta'].get('ax', E.META['alex']['ax']))
        ay = meta.get('ay', A['meta'].get('ay', E.META['alex']['ay']))
        pic = E.frame(key, name)
        return from_pm(pic.px.astype(np.float64)), (ax, ay)
    f = E.HENV['frames'].get(src)
    if not f:
        raise ValueError('sprite %r is not a .png path, an environment frame or ATLAS:frame' % src)
    im = Image.open(ROOT / E.ENV_FILES[f.get('im') or 0]).convert('RGBA').crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h']))
    return im, (im.width / 2, im.height)


def transparency(sprite_pm, opacity=1.0, fade=0.0, fade_from='bottom', haze=0.0, haze_color=None):
    """The transparency effect applied before merging.

    opacity    0..1  overall alpha multiplier
    fade       0..1  share of the sprite's visible height over which it dissolves to nothing (fade_from: bottom/top)
    haze       0..1  pull colour toward the fog colour (atmospheric depth), keeping alpha
    """
    px = sprite_pm.copy()
    a = px[..., 3]
    rows = np.where(a.max(axis=1) > 0)[0]
    if fade > 0 and len(rows):
        y0, y1 = rows[0], rows[-1] + 1
        span = max(1.0, fade * (y1 - y0))
        y = np.arange(px.shape[0]) + .5
        d = (y1 - y) if fade_from == 'bottom' else (y - y0)
        px *= _smooth(np.clip(d / span, 0, 1))[:, None, None]
    if haze > 0:
        c = haze_color if haze_color is not None else hex_rgb(DEFAULT_COLOR)
        px[..., :3] = px[..., :3] * (1 - haze) + c * px[..., 3:4] * haze
    return px * opacity


def split_fog(fog_pm, embed):
    """Front/back fog layers whose stack equals the fog (embed may be a per-pixel array).

    back alpha 1-(1-a)^(1-e), front alpha 1-(1-a)^e: front over back gives back exactly alpha a, so the fog keeps
    its opacity everywhere; e is the share of the fog that sits in front of a sprite.
    """
    a = np.clip(fog_pm[..., 3:4], 0, 1)
    e = embed[..., None] if isinstance(embed, np.ndarray) else embed
    col = np.where(a > 0, fog_pm[..., :3] / np.where(a > 0, a, 1), 0)
    af = 1 - (1 - a) ** e
    ab = 1 - (1 - a) ** (1 - e)
    return np.concatenate([col * af, af], -1), np.concatenate([col * ab, ab], -1)


def merge(fog, sprites, engine=None):
    """Merge sprites into a fog image after the transparency effect.

    sprites: list of dicts {src, at: (x, y), opacity, fade, fade_from, haze, embed, scale, flip}; `at` is where the
    sprite's anchor lands in fog px (bottom-centre, or a character's feet). Later sprites are nearer. Result:
    front fog (embed share) over the sprites over the back fog, so with no sprite the fog is unchanged.
    Returns (RGBA image, placements).
    """
    base = to_pm(fog)
    H, W = base.shape[:2]
    fc = fog_color(base)
    stack = np.zeros_like(base)
    E = np.zeros((H, W))
    placed = []
    for s in sprites:
        embed = float(s.get('embed', .5))
        if not 0 <= embed <= 1:
            raise ValueError('embed must be in [0, 1]')
        im, (ax, ay) = load_sprite(s['src'], engine)
        scale = s.get('scale', 1) or 1
        if scale != 1:
            im = im.resize((max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))), Image.NEAREST)
            ax, ay = ax * scale, ay * scale
        if s.get('flip'):
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
            ax = im.width - ax
        spm = transparency(to_pm(im), s.get('opacity', 1), s.get('fade', 0), s.get('fade_from', 'bottom'),
                           s.get('haze', 0), fc)
        x0, y0 = int(round(s['at'][0] - ax)), int(round(s['at'][1] - ay))
        sx0, sy0, dx0, dy0 = max(0, -x0), max(0, -y0), max(0, x0), max(0, y0)
        w, h = min(im.width - sx0, W - dx0), min(im.height - sy0, H - dy0)
        if w <= 0 or h <= 0:
            raise ValueError('sprite %s at %s lies outside the %dx%d fog' % (s['src'], tuple(s['at']), W, H))
        layer = np.zeros_like(base)
        layer[dy0:dy0 + h, dx0:dx0 + w] = spm[sy0:sy0 + h, sx0:sx0 + w]
        stack = over(layer, stack)
        E = np.where(layer[..., 3] > 0, embed, E)
        placed.append({'src': s['src'], 'at': list(s['at']), 'box': [dx0, dy0, w, h]})
    front, back = split_fog(base, E)
    return from_pm(over(front, over(stack, back))), placed


def parse_sprite_spec(spec, defaults):
    """SRC@X,Y[,key=value...] -> dict."""
    if '@' not in spec:
        raise ValueError('sprite spec %r needs @X,Y' % spec)
    src, rest = spec.rsplit('@', 1)
    parts = rest.split(',')
    if len(parts) < 2:
        raise ValueError('sprite spec %r needs @X,Y' % spec)
    d = dict(defaults, src=src, at=(float(parts[0]), float(parts[1])))
    for kv in parts[2:]:
        if kv == 'flip':
            d['flip'] = True
            continue
        k, _, v = kv.partition('=')
        if k not in ('opacity', 'fade', 'fade_from', 'haze', 'embed', 'scale'):
            raise ValueError('unknown sprite option %r in %r' % (k, spec))
        d[k] = v if k == 'fade_from' else float(v)
    return d


# ---------------------------------------------------------------- preview in a room
def preview(level, room, fog, at, output, zoom_fog=True, **render_kw):
    """Composite a fog PNG into a full-room render. at = (x, y) in level units: x = left edge, y = bottom edge
    (the same convention as kit background entries {sprite, pos})."""
    import render_room
    out, r = render_room.render(level, room, output, **render_kw)
    with Image.open(out) as im:
        base = im.convert('RGBA')
    z = r.V.zoom if zoom_fog else 1
    f = fog.convert('RGBA')
    if z != 1:
        f = f.resize((int(round(f.width * z)), int(round(f.height * z))), Image.NEAREST)
    sx, sy = r.w2s(r.jx(at[0]), r.FT + r.jz(at[1]))
    base.paste(f, (int(round(sx)), int(round(sy - f.height))), f)  # over an opaque render
    base.convert('RGB').save(out)
    return out, r


# ---------------------------------------------------------------- CLI
def save(im, out, params):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)
    out.with_suffix('.fog.json').write_text(json.dumps(params, indent=2) + '\n', encoding='utf-8')
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    b = sub.add_parser('bank', help='generate a fog bank / ribbon / sheet PNG')
    b.add_argument('--shape', choices=SHAPES, default='bank')
    b.add_argument('--width', type=int, default=480)
    b.add_argument('--height', type=int, default=96)
    b.add_argument('--thickness', type=float, default=.6, help='share of the height the fog fills (0-1; >1 overflows the top)')
    b.add_argument('--opacity', type=float, default=.75, help='peak alpha 0-1')
    b.add_argument('--billow', type=float, default=.45, help='rise and fall of the top edge 0-1')
    b.add_argument('--puffs', type=float, default=.5, help='rounded cumulus crests on the top edge 0-1')
    b.add_argument('--feature', type=float, help='billow size in px (default: 70%% of the height)')
    b.add_argument('--softness', type=float, help='soft top edge in px')
    b.add_argument('--bottom-soft', type=float, help='soft bottom edge in px (bank)')
    b.add_argument('--taper', type=float, default=.2, help='share of the width over which the ends thin out')
    b.add_argument('--texture', type=float, default=.35, help='inner density variation 0-1')
    b.add_argument('--color', default=DEFAULT_COLOR)
    b.add_argument('--highlight', help='crest colour (default: colour lifted toward white)')
    b.add_argument('--seed', type=int, default=1)
    b.add_argument('--tile', action='store_true', help='seamless horizontally (for repeat_x layers)')
    b.add_argument('--levels', type=int, default=0, help='quantise alpha to N steps (0 = smooth)')
    b.add_argument('--pixel', type=int, default=1, help='chunky pixel size')
    b.add_argument('--variants', type=int, default=1, help='write N variants with seeds seed..seed+N-1 (_v1, _v2 ...)')
    b.add_argument('-o', '--output', type=Path, default=ROOT / 'build/fog/fog_bank.png')

    m = sub.add_parser('merge', help='merge sprites into a fog PNG after a transparency effect')
    m.add_argument('fog', type=Path, help='fog PNG (e.g. from "bank")')
    m.add_argument('--sprite', action='append', default=[],
                   help='SRC@X,Y[,opacity=..,fade=..,fade_from=top,haze=..,embed=..,scale=..,flip]; X,Y = anchor in fog px')
    m.add_argument('--spec', type=Path, help='JSON {"sprites": [{"src", "at": [x, y], ...}]} instead of/added to --sprite')
    m.add_argument('--opacity', type=float, default=.7, help='default sprite opacity')
    m.add_argument('--fade', type=float, default=.35, help='default share of sprite height dissolving into the fog')
    m.add_argument('--fade-from', choices=('bottom', 'top'), default='bottom')
    m.add_argument('--haze', type=float, default=.3, help='default pull toward the fog colour')
    m.add_argument('--embed', type=float, default=.5, help='default share of the fog in front of the sprite')
    m.add_argument('-o', '--output', type=Path, default=ROOT / 'build/fog/fog_merged.png')

    p = sub.add_parser('preview', help='show a fog PNG inside a full-room render (tools/render_room.py)')
    p.add_argument('level')
    p.add_argument('room')
    p.add_argument('fog', type=Path)
    p.add_argument('--at', required=True, help='X,Y in level units: left edge, bottom edge (like kit background pos)')
    p.add_argument('--no-zoom', action='store_true', help='do not scale the fog by the room zoom')
    p.add_argument('--spawn')
    p.add_argument('--no-hero', action='store_true')
    p.add_argument('-o', '--output', type=Path)

    a = ap.parse_args(argv)
    try:
        if a.cmd == 'bank':
            params = {k: getattr(a, k) for k in ('shape', 'width', 'height', 'thickness', 'opacity', 'billow', 'puffs', 'feature',
                                                 'softness', 'bottom_soft', 'taper', 'texture', 'color', 'highlight',
                                                 'tile', 'levels', 'pixel')}
            for i in range(max(1, a.variants)):
                seed = a.seed + i
                out = a.output if a.variants <= 1 else a.output.with_name('%s_v%d%s' % (a.output.stem, i + 1, a.output.suffix))
                print(save(make_fog(seed=seed, **params), out, dict(params, seed=seed, tool='fog.py bank')).resolve())
        elif a.cmd == 'merge':
            if not a.fog.is_file():
                raise ValueError('fog image not found: %s' % a.fog)
            defaults = {'opacity': a.opacity, 'fade': a.fade, 'fade_from': a.fade_from, 'haze': a.haze, 'embed': a.embed}
            sprites = [parse_sprite_spec(s, defaults) for s in a.sprite]
            if a.spec:
                for s in json.loads(a.spec.read_text(encoding='utf-8')).get('sprites', []):
                    sprites.append(dict(defaults, **s, at=tuple(s['at'])))
            if not sprites:
                raise ValueError('give at least one --sprite or a --spec')
            im, placed = merge(Image.open(a.fog), sprites)
            params = {'tool': 'fog.py merge', 'fog': str(a.fog), 'sprites': [dict(s, at=list(s['at'])) for s in sprites],
                      'placed': placed}
            print(save(im, a.output, params).resolve())
        else:
            at = tuple(float(v) for v in a.at.split(','))
            out = a.output or ROOT / 'build/fog' / ('preview_%s_%s.png' % (a.level, a.room.replace(',', '_')))
            out, r = preview(a.level, a.room, Image.open(a.fog), at, out, zoom_fog=not a.no_zoom,
                             spawn=a.spawn, hero=not a.no_hero)
            print(Path(out).resolve())
    except (ValueError, OSError) as e:
        ap.exit(1, 'fog.py: %s\n' % e)


if __name__ == '__main__':
    main()
