#!/usr/bin/env python3
"""Corrected working copies of the approved Tulio ship boards (2026-12-28). The originals are never written.

    python tools/derive_tulio_ship.py [--check]      --check: the committed copies are what this file makes

  hull_open.png          TS-01B without its painted grate: the hatch is a prop with states, so the deck under it must be bare
  couronne_harbor.webp   TS-07B with the Church's own device (two links) for the two roof crosses and the round window, and the
                         Empire's (crowned eagle in laurel) for the provisional wreaths on the banners and the pennant. Both devices are
                         the approved ones of imp_heraldry_kit, reduced; nothing is redrawn.
  rig_<body>.png         TS-06C/D/E without the cut faces ("caps") at the joints that lie on top, so limbs run into each other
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
SRC = ROOT / "art/source/tulio_ship_2026_12_28/original_pngs"
OUT = ROOT / "art/sheets/tulio_ship/derived"
PLATES = ROOT / "art/rooms/tulio_ship"
MAGENTA = (252, 4, 252)


def board(rel):
    want = {q["archive_path"]: q["sha256"] for q in json.loads((SRC.parent / "PROVENANCE.json").read_text())["assets"]}
    p = SRC / rel
    if hashlib.sha256(p.read_bytes()).hexdigest() != want["original_pngs/" + rel]:
        raise SystemExit(f"{rel}: not the approved bytes")
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)


def soft(shape, box, edge):
    """1 inside the box, falling to 0 over `edge` px outside it"""
    x, y, w, h = box
    m = np.zeros(shape[:2], np.float32)
    m[y:y + h, x:x + w] = 1
    return np.clip(1 - ndi.distance_transform_edt(m == 0) / edge, 0, 1)[..., None]


def hull():
    px = board("01_ship/02_ts01b_bare_hull.png")
    box = (786, 447, 176, 58)          # the grate, its frame and shadow
    from_x = 250                       # the same planks, aft: the seams run level, so rows stay on rows
    a = soft(px.shape, box, 7)
    return px * (1 - a) + np.roll(px, -from_x, 1) * a


def kit_piece(name):
    k = json.loads((ROOT / "art/atlases/prototype/imp_heraldry_kit.json").read_text())
    f = k["frames"][name]
    r = f.get("res", 1)
    im = Image.open(ROOT / "art/atlases/prototype" / k["atlas"]).convert("RGBA")
    return im.crop((int(f["x"]), int(f["y"]), int(f["x"] + f["w"] * r), int(f["y"] + f["h"] * r)))


def shrink(im, h):
    a = np.asarray(im).astype(np.float32) / 255
    pm = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]])
    w = max(1, round(im.width * h / im.height))
    ch = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.BOX)) for i in range(4)]
    return np.dstack(ch)


def stamp(px, dev, cx, y):
    h, w = dev.shape[:2]
    x = round(cx - w / 2)
    px[y:y + h, x:x + w] = px[y:y + h, x:x + w] * (1 - dev[..., 3:]) + dev[..., :3] * 255


def heal(px, box):
    """a small mark on a plain ground: each row runs on from the pixels left of it to those right of it"""
    x, y, w, h = box
    L, R = px[y:y + h, x - 3:x].mean(1), px[y:y + h, x + w:x + w + 3].mean(1)
    u = np.linspace(0, 1, w)[None, :, None]
    px[y:y + h, x:x + w] = L[:, None] * (1 - u) + R[:, None] * u


def heal_cloth(px, box):
    """the same down the cloth of a banner, whose sides are too close to the wall"""
    x, y, w, h = box
    a, b = px[y - 3:y, x:x + w].mean(0), px[y + h:y + h + 3, x:x + w].mean(0)
    u = np.linspace(0, 1, h)[:, None, None]
    px[y:y + h, x:x + w] = a[None] * (1 - u) + b[None] * u


def harbor():
    px = board("06_vistas/21_ts07b_couronne_harbor.png")
    altar = kit_piece("imp_shrine_portable_chain_altar")
    links = altar.crop((round(altar.width * .415), 0, round(altar.width * .60), round(altar.height * .37)))     # the gilt links over the altar
    for cross, cx, y, h in (((1413, 107, 13, 13), 1419, 105, 16), ((1471, 146, 13, 13), 1477, 144, 17)):
        heal(px, cross)
        stamp(px, shrink(links, h), cx, y)
    yy, xx = np.mgrid[0:px.shape[0], 0:px.shape[1]]
    glass = (xx - 1477.5) ** 2 + (yy - 196.5) ** 2 < 8.6 ** 2
    px[glass] = np.median(px[glass], axis=0)
    stamp(px, shrink(links, 15), 1477.5, 189)
    flag = kit_piece("imp_banner_wall_banner")
    w, h = flag.size
    eagle = np.asarray(flag.crop((round(w * .26), round(h * .17), round(w * .74), round(h * .70)))).copy()
    r, g = eagle[..., 0].astype(int), eagle[..., 1].astype(int)
    eagle[..., 3] = np.where(g > r * .45, eagle[..., 3], 0)        # the gold, without the cloth it is sewn on
    eagle = Image.fromarray(eagle)
    for box, cx, y, h in (((902, 338, 20, 28), 912, 337, 25), ((2069, 266, 25, 32), 2081, 268, 28), ((580, 238, 19, 11), 590, 237, 11)):
        (heal if box[3] < box[2] else heal_cloth)(px, box)
        stamp(px, shrink(eagle, h), cx, y)
    return px


# caps to take away, as (cell, u, v) of a point on each: 4 x 4 cells row by row as in the handoff's rig map
CELLS = ["torso", "pelvis", "arm_near", "arm_far", "forearm_near", "forearm_far", "hand_open", "hand_grip",
         "thigh_near", "thigh_far", "calf_near", "calf_far", "foot_near", "foot_far", "hand_fist", "hand_point"]
CAPS = {"torso": [(.52, .055)], "pelvis": [(.5, .055)], "arm_near": [(.80, .08), (.28, .92)], "arm_far": [(.80, .08), (.27, .92)],
        "forearm_near": [(.66, .92)], "forearm_far": [(.67, .92)], "thigh_near": [(.33, .945)], "thigh_far": [(.40, .945)],
        "calf_near": [(.38, .945)], "calf_far": [(.39, .945)]}
LEGS = {"lean": [(.35, .945), (.84, .885)], "heavy": [(.28, .88), (.85, .86)], "clothed": [(.25, .938), (.80, .917)]}      # the pelvis's two, which differ
BODIES = {"lean": "05_crew/18_ts06c_lean_body_rig.png", "heavy": "05_crew/19_ts06d_heavy_body_rig.png", "clothed": "05_crew/20_ts06e_clothed_body_rig.png"}


def cells(px):
    """box of every part, found from its own pixels"""
    mag = np.minimum(px[..., 0], px[..., 2]) - px[..., 1]
    lab, n = ndi.label(ndi.binary_dilation(mag < 90, iterations=2))
    out = {}
    for i, s in enumerate(ndi.find_objects(lab)):
        y0, x0, h, w = s[0].start, s[1].start, s[0].stop - s[0].start, s[1].stop - s[1].start
        if w * h > 4000:
            out[CELLS[int((y0 + h / 2) // 256) * 4 + int((x0 + w / 2) // 384)]] = (x0, y0, w, h)
    if len(out) != 16:
        raise SystemExit(f"{len(out)} parts found, 16 expected")
    return out


def rig(body):
    px = board(BODIES[body])
    lum = px.mean(-1)
    B = cells(px)
    for part, pts in CAPS.items():
        pts = pts + (LEGS[body] if part == "pelvis" else [])
        x, y, w, h = B[part]
        sub, s = px[y:y + h, x:x + w], lum[y:y + h, x:x + w]
        back = np.minimum(sub[..., 0], sub[..., 2]) - sub[..., 1] > 60
        ink = ndi.gaussian_filter(s, .6) < (84 if part == "pelvis" else 100)         # outlines and the seam round the cap
        dark = s - ndi.gaussian_filter(s, 5) < -13     # the thinner seam on skin
        free = ~(back | ink | dark)
        lab, plain = ndi.label(free)[0], ndi.label(~(back | ink))[0]
        gone = np.zeros_like(back)
        for u, v in pts:
            cy, cx = int(v * h), int(u * w)
            for L in (lab, plain):         # the slim caps are all "seam" to the finer test
                q = L[max(0, cy - 5):cy + 6, max(0, cx - 5):cx + 6]
                ids = np.bincount(q[q > 0].ravel())
                if len(ids):
                    break
            else:
                raise SystemExit(f"{body} {part}: no cap at {u}, {v}")
            face = ndi.binary_fill_holes(L == ids.argmax())
            if face.sum() > .22 * w * h:
                raise SystemExit(f"{body} {part}: the cap at {u}, {v} runs into the limb ({face.sum() / w / h:.2f})")
            gone |= ndi.binary_dilation(face, iterations=4)
        sub[gone] = MAGENTA
    return px


def png(px, webp=False):
    b = io.BytesIO()
    im = Image.fromarray(np.clip(np.round(px), 0, 255).astype(np.uint8))
    im.save(b, "WEBP", lossless=True, quality=100, method=4) if webp else im.save(b, "PNG", optimize=True)
    return b.getvalue(), np.asarray(im)


def main():
    check = "--check" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    PLATES.mkdir(parents=True, exist_ok=True)
    bad = []
    for name, make in {"hull_open.png": hull, "couronne_harbor.webp": harbor, **{f"rig_{b}.png": (lambda b=b: rig(b)) for b in BODIES}}.items():
        data, px = png(make(), name.endswith("webp"))
        p = (PLATES if name.endswith("webp") else OUT) / name
        if check:       # by pixels: encoders differ between versions
            if not p.exists() or not np.array_equal(np.asarray(Image.open(p).convert("RGB")), px):
                bad.append(name)
        else:
            p.write_bytes(data)
    print("out of date: " + ", ".join(bad) if bad else "OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
