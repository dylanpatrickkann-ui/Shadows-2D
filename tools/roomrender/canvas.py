"""A small HTML Canvas 2D subset on numpy, enough to replay the engine's room drawing code.

Pixels are premultiplied float32 RGBA in [0, 1]. Supported: affine transforms, save/restore, clip, globalAlpha,
globalCompositeOperation (source-over, source-atop, multiply, lighter), fillRect/strokeRect, paths (rect, arc,
ellipse, lines, quadratic/bezier curves) with fill/stroke, linear and concentric radial gradients, drawImage with
nearest (imageSmoothingEnabled=false) or bilinear sampling, the CSS filters saturate/brightness/grayscale, and
fillText (fallback font; see FONT_NOTE). Anything else raises Unsupported so the caller can report it.
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TAU = math.pi * 2
SS = 4  # supersampling for path coverage


class Unsupported(Exception):
    pass


# ---------- colours ----------
_NAMED = {'white': '#ffffff', 'black': '#000000', 'red': '#ff0000', 'transparent': 'rgba(0,0,0,0)'}
_COLOR_CACHE = {}


def _hsl(h, s, l):
    h = (h % 360) / 360.0
    def f(n):
        k = (n + h * 12) % 12
        a = s * min(l, 1 - l)
        return l - a * max(-1, min(k - 3, 9 - k, 1))
    return f(0), f(8), f(4)


def parse_color(s):
    """CSS colour -> (r, g, b, a) floats, quantised to 8 bits like a canvas fillStyle."""
    if s in _COLOR_CACHE:
        return _COLOR_CACHE[s]
    t = _NAMED.get(s.strip().lower(), s.strip())
    if t.startswith('#'):
        h = t[1:]
        if len(h) in (3, 4):
            h = ''.join(c * 2 for c in h)
        v = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)]
        r = (v[0], v[1], v[2], v[3] if len(v) > 3 else 1.0)
    else:
        m = re.match(r'(rgba?|hsla?)\(([^)]*)\)', t.replace(' ', ''))
        if not m:
            raise Unsupported('colour %r' % s)
        parts = m.group(2).split(',')
        if m.group(1).startswith('rgb'):
            rgb = [float(x[:-1]) * 2.55 if x.endswith('%') else float(x) for x in parts[:3]]
            rgb = [max(0, min(255, round(c))) / 255 for c in rgb]
        else:
            rgb = _hsl(float(parts[0]), float(parts[1].rstrip('%')) / 100, float(parts[2].rstrip('%')) / 100)
            rgb = [round(c * 255) / 255 for c in rgb]
        a = float(parts[3]) if len(parts) > 3 else 1.0
        r = (rgb[0], rgb[1], rgb[2], max(0.0, min(1.0, a)))
    _COLOR_CACHE[s] = r
    return r


def premul(c):
    return np.array([c[0] * c[3], c[1] * c[3], c[2] * c[3], c[3]], np.float32)


# ---------- gradients ----------
class Gradient:
    def __init__(self, kind, args):
        self.kind, self.args, self.stops = kind, args, []
        if kind == 'radial' and (args[0] != args[3] or args[1] != args[4]):
            raise Unsupported('non-concentric radial gradient')

    def addColorStop(self, t, col):
        self.stops.append((float(t), parse_color(col)))

    def colors(self, ux, uy):
        """Premultiplied colours at user-space points (unpremultiplied interpolation, like Skia's canvas default)."""
        a = self.args
        if self.kind == 'linear':
            dx, dy = a[2] - a[0], a[3] - a[1]
            d2 = dx * dx + dy * dy
            t = np.zeros_like(ux) if d2 == 0 else ((ux - a[0]) * dx + (uy - a[1]) * dy) / d2
        else:
            r0, r1 = a[2], a[5]
            dist = np.hypot(ux - a[0], uy - a[1])
            t = (dist - r0) / (r1 - r0) if r1 != r0 else np.zeros_like(ux)
        t = np.clip(t, 0, 1)
        stops = sorted(self.stops, key=lambda s: s[0]) if self.stops else [(0, (0, 0, 0, 0))]
        xs = np.array([s[0] for s in stops], np.float64)
        out = np.empty(t.shape + (4,), np.float32)
        for ch in range(4):
            out[..., ch] = np.interp(t, xs, [s[1][ch] for s in stops])
        out[..., :3] *= out[..., 3:4]
        return out


# ---------- filters ----------
def _filter_matrix(spec):
    """Colour matrix (3x3) for a CSS filter string made of saturate/brightness/grayscale, or None."""
    if not spec or spec == 'none':
        return None
    M = np.eye(3)
    for name, val in re.findall(r'([a-z-]+)\(([^)]*)\)', spec):
        v = float(val.rstrip('%')) / (100 if val.endswith('%') else 1)
        if name == 'brightness':
            F = np.eye(3) * v
        elif name == 'saturate':
            F = np.array([[.213 + .787 * v, .715 - .715 * v, .072 - .072 * v],
                          [.213 - .213 * v, .715 + .285 * v, .072 - .072 * v],
                          [.213 - .213 * v, .715 - .715 * v, .072 + .928 * v]])
        elif name == 'grayscale':
            g = 1 - min(1, v)
            F = np.array([[.2126 + .7874 * g, .7152 - .7152 * g, .0722 - .0722 * g],
                          [.2126 - .2126 * g, .7152 + .2848 * g, .0722 - .0722 * g],
                          [.2126 - .2126 * g, .7152 - .7152 * g, .0722 + .9278 * g]])
        else:
            raise Unsupported('canvas filter %s()' % name)
        M = F @ M
    return M


def apply_filter(px, M):
    """Apply a colour matrix to premultiplied pixels (filters work on unpremultiplied colour)."""
    a = px[..., 3:4]
    safe = np.where(a > 0, a, 1)
    rgb = px[..., :3] / safe
    rgb = np.clip(rgb @ M.T.astype(np.float32), 0, 1)
    out = np.empty_like(px)
    out[..., :3] = rgb * a
    out[..., 3:] = a
    return out


# ---------- fonts ----------
FONT_NOTE = 'text drawn with a local fallback font (the game requests Oswald/Barlow from Google Fonts)'
_FONT_FILES = {
    'bold': ['DejaVuSans-Bold.ttf', 'LiberationSans-Bold.ttf', 'Arial Bold.ttf', 'arialbd.ttf'],
    'regular': ['DejaVuSans.ttf', 'LiberationSans-Regular.ttf', 'Arial.ttf', 'arial.ttf'],
    'italic': ['DejaVuSans-Oblique.ttf', 'LiberationSans-Italic.ttf', 'ariali.ttf'],
    'mono': ['DejaVuSansMono.ttf', 'LiberationMono-Regular.ttf', 'cour.ttf'],
}
_FONT_CACHE = {}


def get_font(spec, scale=1.0):
    m = re.search(r'([\d.]+)px', spec)
    px = max(1, int(round(float(m.group(1)) * scale))) if m else 10
    style = 'mono' if 'monospace' in spec else 'italic' if 'italic' in spec else \
        'bold' if re.search(r'\b(bold|[6-9]00)\b', spec) else 'regular'
    key = (style, px)
    if key not in _FONT_CACHE:
        font = None
        for name in _FONT_FILES[style]:
            try:
                font = ImageFont.truetype(name, px)
                break
            except OSError:
                continue
        if font is None:
            try:
                font = ImageFont.load_default(px)
            except TypeError:
                font = ImageFont.load_default()
        _FONT_CACHE[key] = font
    return _FONT_CACHE[key]


# ---------- canvas ----------
class Canvas:
    def __init__(self, w, h):
        self.width, self.height = int(w), int(h)
        self.px = np.zeros((self.height, self.width, 4), np.float32)
        self._st = dict(T=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0), alpha=1.0, op='source-over', fill=parse_color('#000000'),
                        stroke=parse_color('#000000'), lw=1.0, cap='butt', filter='none', clip=None, smooth=True,
                        font='10px sans-serif', align='start', baseline='alphabetic', dash=[])
        self._stack = []
        self._path = []
        self.notes = set()

    # --- state ---
    def save(self):
        self._stack.append(dict(self._st))

    def restore(self):
        if self._stack:
            self._st = self._stack.pop()

    def __getattr__(self, k):
        raise AttributeError(k)

    @property
    def fillStyle(self):
        return self._st['fill']

    @fillStyle.setter
    def fillStyle(self, v):
        self._st['fill'] = v if isinstance(v, Gradient) else parse_color(v)

    @property
    def strokeStyle(self):
        return self._st['stroke']

    @strokeStyle.setter
    def strokeStyle(self, v):
        self._st['stroke'] = v if isinstance(v, Gradient) else parse_color(v)

    def _prop(name, key):
        return property(lambda s: s._st[key], lambda s, v: s._st.__setitem__(key, v))
    globalAlpha = _prop('globalAlpha', 'alpha')
    globalCompositeOperation = _prop('op', 'op')
    lineWidth = _prop('lineWidth', 'lw')
    lineCap = _prop('lineCap', 'cap')
    filter = _prop('filter', 'filter')
    imageSmoothingEnabled = _prop('smooth', 'smooth')
    font = _prop('font', 'font')
    textAlign = _prop('textAlign', 'align')
    textBaseline = _prop('textBaseline', 'baseline')
    del _prop

    def setLineDash(self, d):
        self._st['dash'] = list(d)

    @staticmethod
    def createLinearGradient(x0, y0, x1, y1):
        return Gradient('linear', (x0, y0, x1, y1))

    @staticmethod
    def createRadialGradient(x0, y0, r0, x1, y1, r1):
        return Gradient('radial', (x0, y0, r0, x1, y1, r1))

    # --- transforms ---
    def setTransform(self, a, b, c, d, e, f):
        self._st['T'] = (float(a), float(b), float(c), float(d), float(e), float(f))

    def transform(self, a, b, c, d, e, f):
        A, B, C, Dd, E, F = self._st['T']
        self._st['T'] = (A * a + C * b, B * a + Dd * b, A * c + C * d, B * c + Dd * d, A * e + C * f + E, B * e + Dd * f + F)

    def translate(self, x, y):
        self.transform(1, 0, 0, 1, x, y)

    def scale(self, x, y):
        self.transform(x, 0, 0, y, 0, 0)

    def rotate(self, r):
        c, s = math.cos(r), math.sin(r)
        self.transform(c, s, -s, c, 0, 0)

    def _dev(self, x, y):
        a, b, c, d, e, f = self._st['T']
        return a * x + c * y + e, b * x + d * y + f

    def _inv(self):
        a, b, c, d, e, f = self._st['T']
        det = a * d - b * c
        if det == 0:
            return None
        return (d / det, -b / det, -c / det, a / det, (c * f - d * e) / det, (b * e - a * f) / det)

    def _axis(self):
        T = self._st['T']
        return T[1] == 0 and T[2] == 0

    # --- paths ---
    def beginPath(self):
        self._path = []

    def _cur(self):
        if not self._path or self._path[-1]['closed']:
            self._path.append({'pts': [], 'closed': False, 'rect': None})
        return self._path[-1]

    def moveTo(self, x, y):
        self._path.append({'pts': [self._dev(x, y)], 'closed': False, 'rect': None})

    def lineTo(self, x, y):
        self._cur()['pts'].append(self._dev(x, y))

    def closePath(self):
        if self._path:
            self._path[-1]['closed'] = True

    def _last_user(self):
        inv = self._inv()
        X, Y = self._path[-1]['pts'][-1]
        return inv[0] * X + inv[2] * Y + inv[4], inv[1] * X + inv[3] * Y + inv[5]

    def quadraticCurveTo(self, cx, cy, x, y):
        sub = self._cur()
        if not sub['pts']:
            sub['pts'].append(self._dev(cx, cy))
        x0, y0 = self._last_user()
        for i in range(1, 17):
            t = i / 16
            u = 1 - t
            sub['pts'].append(self._dev(u * u * x0 + 2 * u * t * cx + t * t * x, u * u * y0 + 2 * u * t * cy + t * t * y))

    def bezierCurveTo(self, c1x, c1y, c2x, c2y, x, y):
        sub = self._cur()
        x0, y0 = self._last_user()
        for i in range(1, 21):
            t = i / 20
            u = 1 - t
            sub['pts'].append(self._dev(u ** 3 * x0 + 3 * u * u * t * c1x + 3 * u * t * t * c2x + t ** 3 * x,
                                        u ** 3 * y0 + 3 * u * u * t * c1y + 3 * u * t * t * c2y + t ** 3 * y))

    def rect(self, x, y, w, h):
        pts = [self._dev(x, y), self._dev(x + w, y), self._dev(x + w, y + h), self._dev(x, y + h)]
        r = None
        if self._axis():
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            r = (min(xs), min(ys), max(xs), max(ys))
        self._path.append({'pts': pts, 'closed': True, 'rect': r})

    def ellipse(self, x, y, rx, ry, rot, a0, a1, ccw=False):
        if rx < 0 or ry < 0:
            raise ValueError('negative radius')
        if not ccw and a1 - a0 >= TAU:
            a1 = a0 + TAU
        elif ccw and a0 - a1 >= TAU:
            a1 = a0 - TAU
        elif not ccw and a1 < a0:
            a1 += TAU * math.ceil((a0 - a1) / TAU)
        elif ccw and a1 > a0:
            a1 -= TAU * math.ceil((a1 - a0) / TAU)
        a, b, c, d, _, _ = self._st['T']
        scale = math.sqrt(abs(a * d - b * c)) or 1
        n = max(12, min(720, int(abs(a1 - a0) * max(rx, ry) * scale / 1.5) + 8))
        cr, sr = math.cos(rot), math.sin(rot)
        sub = self._cur()
        for i in range(n + 1):
            t = a0 + (a1 - a0) * i / n
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            sub['pts'].append(self._dev(x + ex * cr - ey * sr, y + ex * sr + ey * cr))

    def arc(self, x, y, r, a0, a1, ccw=False):
        self.ellipse(x, y, r, r, 0, a0, a1, ccw)

    # --- coverage ---
    def _rect_cov(self, x0, y0, x1, y1):
        """Exact anti-aliased coverage of a device-space rectangle: (bx, by, mask)."""
        X0, Y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
        X1, Y1 = min(self.width, int(math.ceil(x1))), min(self.height, int(math.ceil(y1)))
        if X1 <= X0 or Y1 <= Y0:
            return None
        xs = np.arange(X0, X1, dtype=np.float32)
        ys = np.arange(Y0, Y1, dtype=np.float32)
        cx = np.clip(np.minimum(xs + 1, x1) - np.maximum(xs, x0), 0, 1)
        cy = np.clip(np.minimum(ys + 1, y1) - np.maximum(ys, y0), 0, 1)
        return X0, Y0, np.outer(cy, cx).astype(np.float32)

    def _poly_cov(self, polys, stroke=None):
        pts = [p for poly in polys for p in poly]
        if not pts:
            return None
        pad = (stroke or 0) + 2
        X0 = max(0, int(math.floor(min(p[0] for p in pts) - pad)))
        Y0 = max(0, int(math.floor(min(p[1] for p in pts) - pad)))
        X1 = min(self.width, int(math.ceil(max(p[0] for p in pts) + pad)))
        Y1 = min(self.height, int(math.ceil(max(p[1] for p in pts) + pad)))
        if X1 <= X0 or Y1 <= Y0:
            return None
        if stroke is None:
            return X0, Y0, _nonzero_cov(polys, X0, Y0, X1, Y1)
        im = Image.new('L', ((X1 - X0) * SS, (Y1 - Y0) * SS), 0)
        dr = ImageDraw.Draw(im)
        for poly in polys:
            q = [((x - X0) * SS, (y - Y0) * SS) for x, y in poly]
            if len(q) >= 2:
                w = max(1, int(round(stroke * SS)))
                dr.line(q, fill=255, width=w, joint='curve')
                if self._st['cap'] == 'round':
                    for x, y in (q[0], q[-1]):
                        dr.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
        a = np.asarray(im, np.float32).reshape(Y1 - Y0, SS, X1 - X0, SS).mean(axis=(1, 3)) / 255
        return X0, Y0, a

    def _path_cov(self):
        subs = [s for s in self._path if len(s['pts']) >= 2]
        if not subs:
            return None
        if all(s['rect'] for s in subs):
            # union of anti-aliased rectangles
            acc = None
            for s in subs:
                c = self._rect_cov(*s['rect'])
                if c is None:
                    continue
                acc = c if acc is None else _union(acc, c)
            return acc
        return self._poly_cov([s['pts'] for s in subs])

    # --- painting ---
    def _paint(self, cov, src):
        """Composite `src` (premultiplied colour (4,) or per-pixel array) over the canvas through coverage."""
        if cov is None:
            return
        X0, Y0, m = cov
        h, w = m.shape
        clip = self._st['clip']
        if clip is not None:
            m = m * clip[Y0:Y0 + h, X0:X0 + w]
        m = m * self._st['alpha']
        if not m.any():
            return
        D = self.px[Y0:Y0 + h, X0:X0 + w]
        S = (src.reshape(1, 1, 4) if src.ndim == 1 else src) * m[..., None]
        op = self._st['op']
        if op == 'source-over':
            D *= 1 - S[..., 3:4]
            D += S
        elif op == 'lighter':
            D += S
            np.minimum(D, 1, out=D)
        elif op == 'source-atop':
            Da = D[..., 3:4].copy()
            D[..., :3] = S[..., :3] * Da + D[..., :3] * (1 - S[..., 3:4])
        elif op == 'multiply':
            Sa, Da = S[..., 3:4], D[..., 3:4].copy()
            D[..., :3] = S[..., :3] * (1 - Da) + D[..., :3] * (1 - Sa) + S[..., :3] * D[..., :3]
            D[..., 3:4] = Sa + Da - Sa * Da
        else:
            raise Unsupported('globalCompositeOperation ' + op)

    def _style_src(self, style, cov):
        if isinstance(style, Gradient):
            X0, Y0, m = cov
            h, w = m.shape
            inv = self._inv()
            if inv is None:
                return None
            gx, gy = np.meshgrid(np.arange(X0, X0 + w) + .5, np.arange(Y0, Y0 + h) + .5)
            ux = inv[0] * gx + inv[2] * gy + inv[4]
            uy = inv[1] * gx + inv[3] * gy + inv[5]
            return style.colors(ux, uy)
        return premul(style)

    def fillRect(self, x, y, w, h):
        if w == 0 or h == 0:
            return
        if self._axis():
            X0, Y0 = self._dev(x, y)
            X1, Y1 = self._dev(x + w, y + h)
            cov = self._rect_cov(min(X0, X1), min(Y0, Y1), max(X0, X1), max(Y0, Y1))
        else:
            cov = self._poly_cov([[self._dev(x, y), self._dev(x + w, y), self._dev(x + w, y + h), self._dev(x, y + h)]])
        if cov is not None:
            src = self._style_src(self._st['fill'], cov)
            if src is not None:
                self._paint(cov, src)

    def clearRect(self, x, y, w, h):
        save = self._st['op'], self._st['alpha'], self._st['fill']
        X0, Y0 = self._dev(x, y)
        X1, Y1 = self._dev(x + w, y + h)
        cov = self._rect_cov(min(X0, X1), min(Y0, Y1), max(X0, X1), max(Y0, Y1))
        if cov:
            bx, by, m = cov
            sl = self.px[by:by + m.shape[0], bx:bx + m.shape[1]]
            sl *= (1 - m)[..., None]
        self._st['op'], self._st['alpha'], self._st['fill'] = save

    def fill(self):
        cov = self._path_cov()
        if cov is not None:
            src = self._style_src(self._st['fill'], cov)
            if src is not None:
                self._paint(cov, src)

    def stroke(self):
        a, b, c, d, _, _ = self._st['T']
        lw = self._st['lw'] * math.sqrt(abs(a * d - b * c))
        polys = []
        for s in self._path:
            pts = list(s['pts'])
            if s['closed'] and pts:
                pts.append(pts[0])
            polys.append(pts)
        cov = self._poly_cov(polys, stroke=lw)
        if cov is not None:
            src = self._style_src(self._st['stroke'], cov)
            if src is not None:
                self._paint(cov, src)

    def strokeRect(self, x, y, w, h):
        saved = self._path
        self.beginPath()
        self.moveTo(x, y)
        self.lineTo(x + w, y)
        self.lineTo(x + w, y + h)
        self.lineTo(x, y + h)
        self.closePath()
        if self._axis() and not self._st['dash']:
            # exact: four bands of width lineWidth centred on the edges
            a, _, _, d, _, _ = self._st['T']
            hw = self._st['lw'] / 2
            for rx, ry, rw, rh in ((x - hw, y - hw, w + 2 * hw, 2 * hw), (x - hw, y + h - hw, w + 2 * hw, 2 * hw),
                                   (x - hw, y + hw, 2 * hw, h - 2 * hw), (x + w - hw, y + hw, 2 * hw, h - 2 * hw)):
                X0, Y0 = self._dev(rx, ry)
                X1, Y1 = self._dev(rx + rw, ry + rh)
                cov = self._rect_cov(min(X0, X1), min(Y0, Y1), max(X0, X1), max(Y0, Y1))
                if cov is not None:
                    self._paint(cov, self._style_src(self._st['stroke'], cov))
        else:
            self.stroke()
        self._path = saved

    def clip(self):
        cov = self._path_cov()
        m = np.zeros((self.height, self.width), np.float32)
        if cov is not None:
            X0, Y0, a = cov
            m[Y0:Y0 + a.shape[0], X0:X0 + a.shape[1]] = a
        old = self._st['clip']
        self._st['clip'] = m if old is None else m * old

    # --- images ---
    def drawImage(self, img, *a):
        if img is None:
            return
        px = img.px
        ih, iw = px.shape[:2]
        if len(a) == 2:
            density = getattr(img, 'res', 1)
            sx, sy, sw, sh, dx, dy, dw, dh = 0, 0, iw, ih, a[0], a[1], iw / density, ih / density
        elif len(a) == 4:
            sx, sy, sw, sh, dx, dy, dw, dh = 0, 0, iw, ih, a[0], a[1], a[2], a[3]
        else:
            sx, sy, sw, sh, dx, dy, dw, dh = a
        if sw == 0 or sh == 0 or dw == 0 or dh == 0:
            return
        if sw < 0:
            sx, sw, dx, dw = sx + sw, -sw, dx + dw, -dw
        if sh < 0:
            sy, sh, dy, dh = sy + sh, -sh, dy + dh, -dh
        # clip the source rect to the image (canvas maps the visible part proportionally)
        x0c, y0c, x1c, y1c = max(sx, 0), max(sy, 0), min(sx + sw, iw), min(sy + sh, ih)
        if x1c <= x0c or y1c <= y0c:
            return
        dx, dw = dx + (x0c - sx) * dw / sw, dw * (x1c - x0c) / sw
        dy, dh = dy + (y0c - sy) * dh / sh, dh * (y1c - y0c) / sh
        sx, sy, sw, sh = x0c, y0c, x1c - x0c, y1c - y0c
        M = _filter_matrix(self._st['filter'])
        T = self._st['T']
        # fast path: pixel-exact copy
        if (T[0] == 1 and T[3] == 1 and T[1] == 0 and T[2] == 0 and dw == sw and dh == sh
                and float(sx).is_integer() and float(sy).is_integer() and float(sw).is_integer() and float(sh).is_integer()):
            X0, Y0 = dx + T[4], dy + T[5]
            if float(X0).is_integer() and float(Y0).is_integer():
                X0, Y0, sx, sy, sw, sh = int(X0), int(Y0), int(sx), int(sy), int(sw), int(sh)
                cx0, cy0 = max(0, X0), max(0, Y0)
                cx1, cy1 = min(self.width, X0 + sw), min(self.height, Y0 + sh)
                if cx1 <= cx0 or cy1 <= cy0:
                    return
                src = px[sy + cy0 - Y0:sy + cy1 - Y0, sx + cx0 - X0:sx + cx1 - X0]
                if M is not None:
                    src = apply_filter(src, M)
                self._paint((cx0, cy0, np.ones((cy1 - cy0, cx1 - cx0), np.float32)), src)
                return
        inv = self._inv()
        if inv is None:
            return
        corners = [self._dev(dx, dy), self._dev(dx + dw, dy), self._dev(dx, dy + dh), self._dev(dx + dw, dy + dh)]
        X0 = max(0, int(math.floor(min(c[0] for c in corners))))
        Y0 = max(0, int(math.floor(min(c[1] for c in corners))))
        X1 = min(self.width, int(math.ceil(max(c[0] for c in corners))))
        Y1 = min(self.height, int(math.ceil(max(c[1] for c in corners))))
        if X1 <= X0 or Y1 <= Y0:
            return
        gx, gy = np.meshgrid(np.arange(X0, X1, dtype=np.float64) + .5, np.arange(Y0, Y1, dtype=np.float64) + .5)
        ux = inv[0] * gx + inv[2] * gy + inv[4]
        uy = inv[1] * gx + inv[3] * gy + inv[5]
        fx = (ux - dx) / dw
        fy = (uy - dy) / dh
        inside = ((fx >= 0) & (fx < 1) & (fy >= 0) & (fy < 1)).astype(np.float32)
        if not inside.any():
            return
        u = sx + fx * sw
        v = sy + fy * sh
        lo_x, hi_x = int(math.floor(sx)), int(math.ceil(sx + sw)) - 1
        lo_y, hi_y = int(math.floor(sy)), int(math.ceil(sy + sh)) - 1
        scale_x = abs(dw * math.hypot(T[0], T[1]) / sw)
        scale_y = abs(dh * math.hypot(T[2], T[3]) / sh)
        ox, oy = self._dev(dx, dy)
        exact = (abs(scale_x - 1) < 1e-9 and abs(scale_y - 1) < 1e-9 and T[1] == 0 and T[2] == 0
                 and abs(ox - round(ox)) < 1e-6 and abs(oy - round(oy)) < 1e-6)
        if self._st['smooth'] and not exact:
            u0, v0 = u - .5, v - .5
            iu, iv = np.floor(u0), np.floor(v0)
            fu, fv = (u0 - iu)[..., None].astype(np.float32), (v0 - iv)[..., None].astype(np.float32)
            iu0 = np.clip(iu, lo_x, hi_x).astype(np.int64)
            iu1 = np.clip(iu + 1, lo_x, hi_x).astype(np.int64)
            iv0 = np.clip(iv, lo_y, hi_y).astype(np.int64)
            iv1 = np.clip(iv + 1, lo_y, hi_y).astype(np.int64)
            src = (px[iv0, iu0] * (1 - fu) * (1 - fv) + px[iv0, iu1] * fu * (1 - fv)
                   + px[iv1, iu0] * (1 - fu) * fv + px[iv1, iu1] * fu * fv)
        else:
            iu = np.clip(np.floor(u), lo_x, hi_x).astype(np.int64)
            iv = np.clip(np.floor(v), lo_y, hi_y).astype(np.int64)
            src = px[iv, iu]
        if M is not None:
            src = apply_filter(src, M)
        self._paint((X0, Y0, inside), src)

    # --- text ---
    def measureText(self, s):
        f = get_font(self._st['font'])
        return type('TM', (), {'width': f.getlength(s)})()

    def fillText(self, s, x, y):
        self.notes.add(FONT_NOTE)
        a, b, c, d, _, _ = self._st['T']
        sc = math.sqrt(abs(a * d - b * c)) or 1
        f = get_font(self._st['font'], sc)
        anchor = {'center': 'm', 'right': 'r', 'end': 'r'}.get(self._st['align'], 'l') + \
            {'top': 't', 'middle': 'm', 'bottom': 'b'}.get(self._st['baseline'], 's')
        X, Y = self._dev(x, y)
        l, t, r, bt = f.getbbox(s, anchor=anchor)
        w, h = int(math.ceil(r - l)) + 4, int(math.ceil(bt - t)) + 4
        im = Image.new('L', (w, h), 0)
        ImageDraw.Draw(im).text((2 - l, 2 - t), s, font=f, fill=255, anchor=anchor)
        m = np.asarray(im, np.float32) / 255
        X0, Y0 = int(round(X + l - 2)), int(round(Y + t - 2))
        cx0, cy0 = max(0, X0), max(0, Y0)
        cx1, cy1 = min(self.width, X0 + w), min(self.height, Y0 + h)
        if cx1 <= cx0 or cy1 <= cy0:
            return
        cov = (cx0, cy0, m[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0])
        self._paint(cov, self._style_src(self._st['fill'], cov))

    # --- output ---
    def to_image(self):
        a = self.px[..., 3:4]
        rgb = np.where(a > 0, self.px[..., :3] / np.where(a > 0, a, 1), 0)
        out = np.concatenate([rgb, a], axis=-1)
        return Image.fromarray(np.clip(np.round(out * 255), 0, 255).astype(np.uint8), 'RGBA')


def _nonzero_cov(polys, X0, Y0, X1, Y1):
    """Coverage of closed polygons with the canvas nonzero winding rule (SS x SS samples per pixel)."""
    e = []
    for poly in polys:
        n = len(poly)
        for i in range(n):
            (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
            if ay != by:
                e.append((ax, ay, bx, by))
    W, H = X1 - X0, Y1 - Y0
    out = np.zeros((H * SS, W * SS), np.float32)
    if not e:
        return np.zeros((H, W), np.float32)
    e = np.array(e, np.float64)
    ex0, ey0, ex1, ey1 = e.T
    ylo, yhi = np.minimum(ey0, ey1), np.maximum(ey0, ey1)
    dirn = np.where(ey1 > ey0, 1, -1)
    slope = (ex1 - ex0) / (ey1 - ey0)
    xc = X0 + (np.arange(W * SS) + .5) / SS
    for r in range(H * SS):
        y = Y0 + (r + .5) / SS
        act = (ylo <= y) & (y < yhi)
        if not act.any():
            continue
        xs = ex0[act] + (y - ey0[act]) * slope[act]
        order = np.argsort(xs, kind='stable')
        xs, wd = xs[order], np.cumsum(dirn[act][order])
        idx = np.searchsorted(xs, xc, side='right')
        out[r] = (idx > 0) & (wd[np.maximum(idx - 1, 0)] != 0)
    return out.reshape(H, SS, W, SS).mean(axis=(1, 3))


def _union(c1, c2):
    X0, Y0 = min(c1[0], c2[0]), min(c1[1], c2[1])
    X1 = max(c1[0] + c1[2].shape[1], c2[0] + c2[2].shape[1])
    Y1 = max(c1[1] + c1[2].shape[0], c2[1] + c2[2].shape[0])
    m = np.zeros((Y1 - Y0, X1 - X0), np.float32)
    for X, Y, a in (c1, c2):
        sl = m[Y - Y0:Y - Y0 + a.shape[0], X - X0:X - X0 + a.shape[1]]
        np.maximum(sl, a, out=sl)
    return X0, Y0, m


class Picture:
    """A decoded image (premultiplied float32), drawable like a canvas."""
    def __init__(self, px):
        self.px = px
        self.res = 1
        self.height, self.width = px.shape[:2]

    @classmethod
    def open(cls, path):
        im = Image.open(path).convert('RGBA')
        a = np.asarray(im, np.float32) / 255
        a[..., :3] *= a[..., 3:4]
        return cls(a)

    def crop(self, x, y, w, h, mirror=False):
        """A cell as its own picture (like the engine's per-frame canvases); out-of-range parts are transparent."""
        out = np.zeros((h, w, 4), np.float32)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.width, x + w), min(self.height, y + h)
        if x1 > x0 and y1 > y0:
            out[y0 - y:y1 - y, x0 - x:x1 - x] = self.px[y0:y1, x0:x1]
        return Picture(out[:, ::-1].copy() if mirror else out)
