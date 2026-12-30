#!/usr/bin/env python3
"""Working copies of the approved Act II boards (2026-12-30) that the atlas builder cannot use as they are. The originals are never written.

    python tools/derive_act2_approved.py [--check]      --check: the committed copies are what this file makes

  hx04_coils.png, yarth11_intrusion.png   the two green boards, keyed: the builder knows magenta only
  yarth10_seal_floor.png                  the seal's three states laid on the floor (the rooms look down on it at about 20 degrees)
  yarth08_form.png, yarth09_fx.png, xd03_whisky.png, ac04_damage.png, xd05_attendant.png, xd06_alex.png
                                          smoke, glass, dust and hairline cracks are see-through: the backing shows in the paint and is unmixed there
  hx01_rose_cuff.png                      HX-01 with the cuff of its first two drawings on the wrist that wears it in the third and in HX-02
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
SRC = ROOT / "art/source/act2_approved_2026_12_30"
OUT = ROOT / "art/sheets/act2_approved/derived"
FLOOR = .34          # height of a circle lying on the floor, as part of its width


def board(i):
    q = next(q for q in json.loads((SRC / "PROVENANCE.json").read_text(encoding="utf-8"))["files"] if q["asset_id"] == i)
    p = SRC / q["path"]
    if hashlib.sha256(p.read_bytes()).hexdigest() != q["sha256"]:
        raise SystemExit(f"{i}: not the approved bytes")
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)


def green(i, light=False):
    """alpha from how much greener than anything else a pixel is, the backing unmixed, what green is left taken out"""
    px = board(i)
    ex = px[..., 1] - np.maximum(px[..., 0], px[..., 2])
    hard = ex > 120
    bg = np.median(px[hard], axis=0)
    a = np.clip(1 - (ex - 6) / (float(bg[1] - max(bg[0], bg[2])) - 6), 0, 1)
    if light:                                       # a glow painted over the backing: the eye reads its brightness, not the green under it
        a = np.where(a < .9, a ** 1.6, a)
    a[a < .05] = 0
    k = np.maximum(a, 1e-3)[..., None]
    rgb = (px - (1 - a[..., None]) * bg) / k
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]))
    solid = ndi.distance_transform_edt(a > .5) > 4
    rgb = np.where(solid[..., None], np.dstack([px[..., 0], np.minimum(px[..., 1], np.maximum(px[..., 0], px[..., 2]) + 8), px[..., 2]]), rgb)
    return np.dstack([np.clip(rgb, 0, 255) * (a[..., None] > 0), a * 255])


def clear(i, boxes=None, gain=1., black=False):
    """see-through paint on magenta: whatever is more magenta than the paint itself is backing. Outside `boxes` the usual key."""
    from build_board_atlas import apply_matte
    px = board(i)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    mag = np.minimum(r, b) - g
    bg = np.median(px[(mag > 150)], axis=0)
    a = np.clip(1 - (mag - 5) / (float(min(bg[0], bg[2]) - bg[1]) - 5), 0, 1)
    k = np.maximum(a, 1e-3)[..., None]
    rgb = np.clip((px - (1 - a[..., None]) * bg) / k, 0, 255)
    over = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1], 0, None)[..., None]
    rgb = np.clip(rgb - over * np.array([1, 0, 1]), 0, 255)
    if black:                                   # smoke: black paint, whatever the unmixing leaves of it
        rgb = rgb.mean(-1, keepdims=True) * np.array([.93, .92, 1.05])
    a = np.clip(a * gain, 0, 1)
    a[a < .05] = 0
    if boxes:
        rk, ak = apply_matte(px.astype(np.uint8), {"matte": "magenta", "despill_edge": 4})
        m = np.zeros(a.shape, bool)
        for x, y, w, h in boxes:
            m[y:y + h, x:x + w] = True
        rgb, a = np.where(m[..., None], rgb, rk), np.where(m, a, ak)
    return np.dstack([rgb * (a[..., None] > 0), a * 255]).clip(0, 255)


def seal():
    im = Image.fromarray(clear("YARTH-10").astype(np.uint8), "RGBA")
    x = np.asarray(im).astype(np.float32) / 255
    pm = np.dstack([x[..., :3] * x[..., 3:], x[..., 3:]])
    size = (im.width, round(im.height * FLOOR))
    ch = [np.asarray(Image.fromarray(pm[..., k]).resize(size, Image.BOX)) for k in range(4)]
    al = np.clip(ch[3], 1e-4, 1)
    return np.dstack([*(c / al * 255 for c in ch[:3]), ch[3] * 255]).clip(0, 255)


def cuff():
    """both first drawings: the near wrist made whole again from the forearm beside it, the same cuff put round the other wrist"""
    px = board("HX-01")
    out = px.copy()
    put(px, out, (320, 303, 42, 44), (37, -12), (314, 248), .82)
    put(px, out, (843, 313, 44, 40), (31, -17), (795, 251), .82, piece=(320, 303, 42, 44))
    return out


def ring(px, box):
    """the cuff itself inside a box: grey, neither skin nor cloth nor backing"""
    x, y, w, h = box
    c = px[y:y + h, x:x + w]
    grey = (c.max(-1) - c.min(-1) < 34) | (c.max(-1) < 60)
    lab, n = ndi.label(ndi.binary_closing(grey, iterations=2))
    size = ndi.sum(np.ones(lab.shape), lab, range(1, n + 1))
    return ndi.binary_fill_holes(lab == int(np.argmax(size)) + 1)


def put(px, out, box, arm, to, k, piece=None):
    x, y, w, h = box
    m = ring(px, box)
    if piece:                                   # this cuff runs into the drawn outline: take it out as an oval, and use the other one's drawing
        yy, xx = np.mgrid[0:h, 0:w]
        m = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2 < 1
    a, b, c, d = piece or box
    piece = Image.fromarray(np.dstack([px[b:b + d, a:a + c], ring(px, (a, b, c, d)) * 255]).astype(np.uint8), "RGBA")
    hole = np.clip(ndi.gaussian_filter(ndi.binary_dilation(np.pad(m, 6), iterations=4).astype(np.float32), 1.2), 0, 1)[..., None]
    y0, x0, (dx, dy) = y - 6, x - 6, arm                    # `arm`: from the wrist toward the elbow, where the same arm is bare
    skin = px[y0 + dy:y0 + dy + h + 12, x0 + dx:x0 + dx + w + 12]
    out[y0:y0 + h + 12, x0:x0 + w + 12] = out[y0:y0 + h + 12, x0:x0 + w + 12] * (1 - hole) + skin * hole
    piece = piece.resize((round(c * k), round(d * k)), Image.LANCZOS)
    q = np.asarray(piece).astype(np.float32)
    x0, y0 = round(to[0] - piece.width / 2), round(to[1] - piece.height / 2)
    al = q[..., 3:] / 255
    out[y0:y0 + piece.height, x0:x0 + piece.width] = out[y0:y0 + piece.height, x0:x0 + piece.width] * (1 - al) + q[..., :3] * al


MADE = {"hx04_coils.png": lambda: green("HX-04"), "yarth11_intrusion.png": lambda: green("YARTH-11", light=True), "yarth10_seal_floor.png": seal, "hx01_rose_cuff.png": cuff,
        "yarth08_form.png": lambda: clear("YARTH-08", gain=1.25, black=True), "yarth09_fx.png": lambda: clear("YARTH-09", gain=1.25, black=True), "xd03_whisky.png": lambda: clear("XD-03", gain=1.15), "ac04_damage.png": lambda: clear("AC-04", gain=1.1),
        "xd05_attendant.png": lambda: clear("XD-05", [(458, 540, 104, 72), (788, 620, 34, 44)], 1.2),
        "xd06_alex.png": lambda: clear("XD-06", [(1352, 90, 62, 62), (290, 548, 62, 66), (820, 670, 62, 66)], 1.2)}


def main():
    sys.path.insert(0, str(ROOT / "tools"))
    check, bad = "--check" in sys.argv, []
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in MADE.items():
        px = make()
        im = Image.fromarray(px.round().astype(np.uint8), "RGBA" if px.shape[-1] == 4 else "RGB")
        f = OUT / name
        if check:
            if not f.exists() or not np.array_equal(np.asarray(Image.open(f)), np.asarray(im)):
                bad.append(name)
            continue
        b = io.BytesIO()
        im.save(b, "PNG", optimize=True)
        f.write_bytes(b.getvalue())
        print(f"{name}: {im.size}")
    if bad:
        raise SystemExit("differs from what this file makes: " + ", ".join(bad))


if __name__ == "__main__":
    main()
