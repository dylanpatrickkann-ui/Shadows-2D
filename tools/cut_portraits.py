#!/usr/bin/env python3
"""Crop expression panels from the approved portrait sheets (lossless, no resampling).

    python tools/cut_portraits.py

Writes art/sheets/portraits/<character>/<character>_<name>.png, portraits.json, and a
review contact sheet in build/art_review/portraits.png. Sources are never modified.
"""
import hashlib, json, os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, "tools/artcut/specs/portraits_2026-11-28.json")
MANIFEST = os.path.join(ROOT, "art/approved_assets_2026-11-28.json")
OUT = os.path.join(ROOT, "art/sheets/portraits")


def main():
    spec = json.load(open(SPEC))
    man = {a["id"]: a for a in json.load(open(MANIFEST))["assets"]}
    inset = spec["inset"]
    index, thumbs = {"format": "shadows2d.portraits/1", "generated_by": "tools/cut_portraits.py", "portraits": []}, []
    for sh in spec["sheets"]:
        src = os.path.join(ROOT, sh["src"])
        if hashlib.sha256(open(src, "rb").read()).hexdigest() != man[sh["asset"]]["sha256"]:
            raise SystemExit(f"{sh['src']}: hash differs from manifest")
        im = Image.open(src).convert("RGB")
        for g in sh["groups"]:
            boxes = [(c[0] + inset, r[0] + inset, c[1] - inset, r[1] - inset) for r in g["rows"] for c in g["cols"]]
            if len(boxes) != len(g["names"]):
                raise SystemExit(f"{g['character']} {g['kind']}: {len(boxes)} boxes, {len(g['names'])} names")
            w = min(b[2] - b[0] for b in boxes)
            h = min(b[3] - b[1] for b in boxes)
            d = os.path.join(OUT, g["character"])
            os.makedirs(d, exist_ok=True)
            for b, n in zip(boxes, g["names"]):
                x0 = b[0] + ((b[2] - b[0]) - w) // 2
                y0 = b[1] + ((b[3] - b[1]) - h) // 2
                box = (x0, y0, x0 + w, y0 + h)
                pid = f"{g['character']}_{n}"
                crop = im.crop(box)
                crop.save(os.path.join(d, pid + ".png"), optimize=True)
                thumbs.append((pid, crop))
                index["portraits"].append({"id": pid, "character": g["character"], "kind": g["kind"], "name": n,
                                           "file": f"art/sheets/portraits/{g['character']}/{pid}.png",
                                           "size": [w, h], "source": sh["src"], "source_box": list(box)})
            print(f"{g['character']} {g['kind']}: {len(boxes)} panels at {w}x{h}")
    json.dump(index, open(os.path.join(OUT, "portraits.json"), "w"), indent=1)
    # review sheet
    T = 150
    cols = 12
    rows = (len(thumbs) + cols - 1) // cols
    rv = Image.new("RGB", (cols * T, rows * (T + 14)), (30, 30, 36))
    dr = ImageDraw.Draw(rv)
    for i, (pid, c) in enumerate(thumbs):
        r, k = divmod(i, cols)
        t = c.copy(); t.thumbnail((T, T))
        rv.paste(t, (k * T, r * (T + 14)))
        dr.text((k * T + 2, r * (T + 14) + T), pid[:24], fill=(220, 220, 200))
    os.makedirs(os.path.join(ROOT, "build/art_review"), exist_ok=True)
    rv.save(os.path.join(ROOT, "build/art_review/portraits.png"))


if __name__ == "__main__":
    main()
