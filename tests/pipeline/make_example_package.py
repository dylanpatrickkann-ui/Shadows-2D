#!/usr/bin/env python3
"""Build a small, synthetic shadows2d.art_package/1 zip for the pipeline tests and the docs.

    python tests/pipeline/make_example_package.py OUT.zip [--approval approved|candidate] [--variant N]

Two boards: a 4-pose character animation board (transparent, figures drawn as simple shapes) and a 3-piece prop
board. The art is placeholder geometry, generated deterministically; it never enters the game unless approved
through `shadows art import --approve` into a scratch root (the tests use a temporary root).
"""
import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EXAMPLE_MANIFEST = HERE.parent.parent / "design/infrastructure/examples/art_package.example.json"


def figure(d, x0, pose, tint):
    """A 160x600 stick-ish figure standing on y=590 (feet line)."""
    cx = x0 + 80
    d.ellipse([cx - 32, 40, cx + 32, 110], fill=tint)                       # head
    d.rectangle([cx - 40, 110, cx + 40, 380], fill=tint)                    # body
    arm = [(-70, 170), (-80, 260), (70, 170), (90, 120 + pose * 40)][pose % 4]
    d.line([cx - 40, 140, cx - 40 + arm[0], 140 + arm[1] - 60], fill=tint, width=22)
    d.line([cx + 40, 140, cx + 60, 300 - pose * 20], fill=tint, width=22)
    stride = [0, 18, 36, 18][pose]
    d.line([cx - 20, 380, cx - 20 - stride, 590], fill=tint, width=26)
    d.line([cx + 20, 380, cx + 20 + stride, 590], fill=tint, width=26)


def boards(variant=0):
    ch = Image.new("RGBA", (1100, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(ch)
    for i in range(4):
        figure(d, 40 + i * 260, i, (60 + variant * 7, 70, 110, 255))
    pr = Image.new("RGBA", (900, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(pr)
    d.rectangle([40, 120, 260, 380], fill=(120, 90, 60, 255))                # crate
    d.line([40, 120, 260, 380], fill=(80, 60, 40, 255), width=10)
    d.ellipse([340, 160, 520, 380], fill=(90, 110, 80, 255))                 # barrel
    d.rectangle([610, 60, 640, 380], fill=(60, 60, 70, 255))                 # lamp post
    d.ellipse([580, 30, 670, 100], fill=(240, 210, 120, 255))
    out = {}
    for k, im in (("courier_walk_board.png", ch), ("courier_props_board.png", pr)):
        b = io.BytesIO(); im.save(b, "PNG", optimize=False); out[k] = b.getvalue()
    return out


def manifest(approval="approved"):
    M = json.loads(EXAMPLE_MANIFEST.read_text(encoding="utf-8"))
    M["approval"]["status"] = approval
    return M


def make(out, approval="approved", variant=0, mutate=None):
    M = manifest(approval)
    if mutate:
        mutate(M)
    files = boards(variant)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("art_package.json", json.dumps(M, indent=1))
        for k, b in files.items():
            z.writestr(k, b)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--approval", default="approved"); ap.add_argument("--variant", type=int, default=0)
    a = ap.parse_args()
    print(make(a.out, a.approval, a.variant))
