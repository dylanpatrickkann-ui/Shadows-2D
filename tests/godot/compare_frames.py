#!/usr/bin/env python3
"""Compare build/godot/frames_js (the page) with build/godot/frames_gd (the Godot stage), room by room.

    python tests/godot/compare_frames.py [--sheet out.jpg name ...]

Numbers per room: mean absolute difference (0-255, all channels), share of pixels that differ by more than 24 in any channel,
and SSIM on luminance (block mean, 8 px windows). The limits of a pass are in LIMITS; rooms over them are listed in
tests/godot/picture_known.json with the reason, and a room that is not listed there fails the run.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
JS, GD = ROOT / "build/godot/frames_js", ROOT / "build/godot/frames_gd"
LIMITS = {"mad": 3.0, "off": 3.0, "ssim": 0.95}


def ssim(a, b):
    a, b = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) for x in (a, b))
    m = lambda x: cv2.blur(x, (8, 8))
    ma, mb = m(a), m(b)
    va, vb, cab = m(a * a) - ma * ma, m(b * b) - mb * mb, m(a * b) - ma * mb
    return float((((2 * ma * mb + 6.5025) * (2 * cab + 58.5225)) / ((ma ** 2 + mb ** 2 + 6.5025) * (va + vb + 58.5225))).mean())


def measure(name):
    a, b = cv2.imread(str(JS / f"{name}.png")), cv2.imread(str(GD / f"{name}.png"))
    if a is None or b is None:
        return None
    d = cv2.absdiff(a, b)
    return {"mad": round(float(d.mean()), 2), "off": round(float((d.max(axis=2) > 24).mean() * 100), 2), "ssim": round(ssim(a, b), 4)}


def ok(m):
    return m and m["mad"] <= LIMITS["mad"] and m["off"] <= LIMITS["off"] and m["ssim"] >= LIMITS["ssim"]


def sheet(out, names):
    rows = []
    for n in names:
        a, b = (cv2.resize(cv2.imread(str(d / f"{n}.png")), (640, 363), interpolation=cv2.INTER_AREA) for d in (JS, GD))
        d = np.clip(cv2.absdiff(a, b).astype(np.int32) * 3, 0, 255).astype(np.uint8)
        row = np.hstack([a, b, d])
        cv2.putText(row, n, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 4)
        cv2.putText(row, n, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        rows.append(row)
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


def strip():
    """Whole frames, HUD included. Text is set in another font on a page without web fonts, so pictures are compared small and blurred:
    the share of points that differ by more than 28 of 255. Exceptions with reasons: strip_known.json."""
    known = json.loads((Path(__file__).parent / "strip_known.json").read_text())
    small = lambda x: cv2.GaussianBlur(cv2.resize(x, (480, 272), interpolation=cv2.INTER_AREA), (5, 5), 0)
    res = {}
    for j in json.loads((ROOT / "build/godot/strip.job.json").read_text()):
        a, b = (cv2.imread(str(ROOT / f"build/godot/{d}/{j['name']}.png")) for d in ("strip_js", "strip_gd"))
        res[j["name"]] = 100.0 if b is None else round(float((cv2.absdiff(small(a), small(b)).max(axis=2) > 28).mean() * 100), 2)
    over = {k: v for k, v in sorted(res.items(), key=lambda q: -q[1]) if v > 2.0}
    new = [k for k in over if not any(k.startswith(p) for p in known)]
    for k, v in over.items():
        print(f"  {k:36} {v:6}%  {next((t for p, t in known.items() if k.startswith(p)), 'NOT EXPLAINED')}")
    print(f"frames: {len(res) - len(over)}/{len(res)} within 2%, {len(over) - len(new)} known differences, {len(new)} unexplained; median {np.median(list(res.values())):.2f}%")
    return 1 if new or not res else 0


def main():
    if "--strip" in sys.argv:
        return strip()
    if "--sheet" in sys.argv:
        i = sys.argv.index("--sheet")
        return sheet(sys.argv[i + 1], sys.argv[i + 2:])
    known = json.loads((Path(__file__).parent / "picture_known.json").read_text()) if (Path(__file__).parent / "picture_known.json").exists() else {}
    res = {p.stem: measure(p.stem) for p in sorted(JS.glob("*.png"))}
    (ROOT / "build/godot/pictures.json").write_text(json.dumps(res, indent=1))
    good = [n for n in res if ok(res[n])]
    new = [n for n in res if n not in good and n not in known]
    for n, m in sorted(res.items(), key=lambda q: -(q[1] or {"mad": 999})["mad"]):
        if n not in good:
            print(f"  {n:58} {m}  {known.get(n, 'NOT EXPLAINED')}")
    print(f"pictures: {len(good)}/{len(res)} rooms within limits, {len(res) - len(good) - len(new)} known differences, {len(new)} unexplained; "
          f"median mad {np.median([m['mad'] for m in res.values() if m]):.2f}, median ssim {np.median([m['ssim'] for m in res.values() if m]):.4f}")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
