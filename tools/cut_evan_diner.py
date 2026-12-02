#!/usr/bin/env python3
"""Build Evan's approved diner seating from his existing Study poses.

The original cast atlas stays intact. The shared request owns the chair mask,
animation and placement used by both gameplay and the review renderer.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
REQUEST = ROOT / "art/requests/evan_diner_preview.json"
META = ROOT / "art/atlases/prototype/atlas_meta.json"


def extract(config):
    meta = json.loads(META.read_text(encoding="utf-8"))[config["source_meta"]]
    atlas = Image.open(ROOT / config["source_atlas"]).convert("RGBA")
    cell = config["cell"]
    mask = Image.new("L", (cell, cell))
    ImageDraw.Draw(mask).polygon([tuple(p) for p in config["chair_removal_polygon"]], fill=255)
    derived = Image.new("RGBA", (config["columns"] * cell, cell))
    clean = config["chair_armrest_cleanup"]
    rx, ry, rw, rh = clean["rect"]
    for index, frame in enumerate(config["frames"]):
        number = meta["names"].index(frame)
        x, y = (number % meta["cols"]) * cell, (number // meta["cols"]) * cell
        image = atlas.crop((x, y, x + cell, y + cell))
        image.putalpha(ImageChops.multiply(image.getchannel("A"), mask))
        pixels = np.array(image)
        region = pixels[ry:ry+rh, rx:rx+rw, :3].astype(np.int16)
        chair = ((region.mean(-1) > clean["min_mean_rgb"]) &
                 ((region.max(-1) - region.min(-1)) < clean["max_channel_spread"]))
        pixels[ry:ry+rh, rx:rx+rw, 3][chair] = 0
        derived.paste(Image.fromarray(pixels), (index * cell, 0))
    return derived


def main():
    config = json.loads(REQUEST.read_text(encoding="utf-8"))
    output = ROOT / config["output_atlas"]
    extract(config).save(output, optimize=True)
    meta = json.loads(META.read_text(encoding="utf-8"))
    names = ["seat" + str(i) for i in range(len(config["frames"]))]
    meta[config["atlas"]] = {
        "src": output.name, "cell": config["cell"], "ax": config["ax"],
        "ay": config["ay"], "cols": config["columns"], "names": names,
        "anims": {"idle": names}, "fps": {"idle": config["fps"]},
        "seating": {k: config[k] for k in ("anchor", "mirror", "depth_offset")},
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("OK: Evan diner atlas built from the approved four poses")


if __name__ == "__main__":
    main()
