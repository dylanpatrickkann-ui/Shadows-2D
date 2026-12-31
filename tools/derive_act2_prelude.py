#!/usr/bin/env python3
"""Working copies of the approved Act II prelude boards (art/source/act2_prelude_2026_12_30). The originals are never written.

    python tools/derive_act2_prelude.py [--check]      --check: the committed copies are what this file makes

  art/rooms/couronne/{gate,wall}_mirrored.webp   COU-04 and COU-06 turned round: 2.17 leaves the city to the right, and the furrow of 2.16 is where Veraken shows it.
                                                 Turned here, not in the engine, because a painted room has no mirror
  art/sheets/act2_prelude/derived/guard_<x>_<board>.png
                                                 the Imperial guard's boards (IMP-02 to IMP-04) wearing another of the approved heads (IMP-05),
                                                 laid over the drawn head at its own size. No line is redrawn
"""
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
SRC = ROOT / "art/source/act2_prelude_2026_12_30"
OUT, PLATES = ROOT / "art/sheets/act2_prelude/derived", ROOT / "art/rooms/couronne"
BACK = (252, 4, 252)
# the drawn helmet of every figure: left, top, width (board px); measured by eye on the boards
HELMETS = {"IMP-02": [(195, 45, 56), (637, 45, 58), (1092, 45, 54), (1538, 45, 56), (208, 489, 57), (651, 489, 56), (1088, 489, 59), (1528, 489, 57)],
           "IMP-03": [(205, 29, 69), (790, 33, 71), (1356, 32, 75), (218, 469, 71), (798, 482, 76), (1391, 469, 70)],
           "IMP-04": [(144, 36, 59), (848, 46, 72), (213, 520, 63), (796, 432, 63), (1316, 588, 64)]}          # not the third: he looks at the ground
HEADS = {"b": (518, 41, 303, 356), "c": (962, 41, 303, 356), "d": (985, 475, 263, 366)}
CHIN = 0.80            # share of a head drawing above the collar


def board(i):
    q = next(q for q in json.loads((SRC / "PROVENANCE.json").read_text(encoding="utf-8"))["files"] if q["asset_id"] == i)
    b = (SRC / q["path"]).read_bytes()
    if hashlib.sha256(b).hexdigest() != q["sha256"]:
        raise SystemExit(f"{i}: not the approved bytes")
    return Image.open(io.BytesIO(b)).convert("RGB")


def mirrored(i):
    return board(i).transpose(Image.FLIP_LEFT_RIGHT)


def headed(who, i):
    from build_board_atlas import apply_matte, scale_img
    im = board(i)
    x, y, w, h = HEADS[who]
    rgb, a = apply_matte(np.asarray(board("IMP-05").crop((x, y, x + w, y + h))), {"matte": "magenta", "despill_edge": 3})
    head = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    for hx, hy, hw in HELMETS[i]:
        k = hw / 303                                     # one scale for all heads: the open helmet is narrower than the brimmed one
        q = scale_img(head, k)
        px = np.array(im)
        top, left, wide = hy - 4, hx - 5, hw + 10
        low = hy + round(356 * k * CHIN)
        px[top:low, left:left + wide] = BACK
        im = Image.fromarray(px)
        im.paste(q.convert("RGB"), (hx + round((303 - w) * k * .62), hy), q.getchannel("A"))
    return im


MADE = {PLATES / "gate_mirrored.webp": lambda: mirrored("COU-04"), PLATES / "wall_mirrored.webp": lambda: mirrored("COU-06"),
        **{OUT / f"guard_{w}_march.png": (lambda w=w: headed(w, "IMP-02")) for w in HEADS},
        OUT / "guard_b_drill.png": lambda: headed("b", "IMP-03"), OUT / "guard_b_hurt.png": lambda: headed("b", "IMP-04")}


def main():
    check, bad = "--check" in sys.argv, []
    for f, make in MADE.items():
        im = make()
        if check:
            if not f.exists() or not np.array_equal(np.asarray(Image.open(f).convert("RGB")), np.asarray(im)):
                bad.append(f.name)
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        im.save(f, **({"lossless": True, "quality": 100, "method": 6} if f.suffix == ".webp" else {"optimize": True}))
        print(f"{f.relative_to(ROOT)}: {im.size}")
    if bad:
        raise SystemExit("differs from what this file makes: " + ", ".join(bad))


if __name__ == "__main__":
    main()
