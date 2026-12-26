#!/usr/bin/env python3
"""Trim table for character atlases: the box of non-transparent pixels in every cell.

    python tools/atlas_trim.py            # refresh art/atlases/prototype/atlas_trim.json (only atlases whose file or grid changed)
    python tools/atlas_trim.py --check    # exit 1 if the table is stale
    python tools/atlas_trim.py --verify   # rescan every atlas and prove that nothing visible lies outside a box

The engine cuts each atlas frame into its own canvas (loadAtlas). Most of a cell is transparent padding, so it allocates only
the box and draws it at its offset. The artwork is not touched: a pixel with any alpha is always inside its box. A box is grown by
at least PAD pixels (smooth resampling reads its neighbours) and snapped to multiples of 8 (mip levels stay aligned with the
full cell). tools/build_prototype.py refreshes the table before it injects it; design/rules/asset-loading.md "Frames".
"""
import hashlib
import json
import posixpath
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ATLASES = "art/atlases/prototype"
OUT = ROOT / ATLASES / "atlas_trim.json"
PAD = SNAP = 8


def grids(root=ROOT):
    """{repo path: (cell width, cell height, columns, frame count)} for every grid atlas in atlas_meta.json."""
    out = {}
    for m in json.loads((root / ATLASES / "atlas_meta.json").read_text(encoding="utf-8")).values():
        for a in (m, m.get("illustrated")) if isinstance(m, dict) else ():
            if a and a.get("names") and a.get("src"):
                out[posixpath.normpath(f"{ATLASES}/{a['src']}")] = (a.get("cw") or a["cell"], a["cell"], a["cols"], len(a["names"]))
    return {k: v for k, v in sorted(out.items()) if (root / k).is_file()}


def boxes(path, grid):
    """Flat [x, y, w, h] per frame, in atlas pixels relative to its cell; w = 0 for an empty frame."""
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    cw, ch, cols, n = grid
    alpha = np.asarray(Image.open(path).convert("RGBA"))[..., 3] > 0
    flat = []
    for i in range(n):
        r, c = divmod(i, cols)
        a = alpha[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]
        ys, xs = a.any(1).nonzero()[0], a.any(0).nonzero()[0]
        if not len(ys):
            flat += [0, 0, 0, 0]
            continue
        x0, y0 = max(0, int(xs[0]) - PAD) // SNAP * SNAP, max(0, int(ys[0]) - PAD) // SNAP * SNAP
        x1, y1 = (min(lim, -(-(int(v) + 1 + PAD) // SNAP) * SNAP) for v, lim in ((xs[-1], cw), (ys[-1], ch)))
        flat += [x0, y0, x1 - x0, y1 - y0]
    return flat


def refresh(write=True, force=False):
    """Returns (table, list of refreshed atlases)."""
    old = json.loads(OUT.read_text(encoding="utf-8"))["atlases"] if OUT.is_file() else {}
    new, changed = {}, []
    for rel, grid in grids().items():
        sha = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        e = old.get(rel)
        if force or not e or e["sha256"] != sha or tuple(e["grid"]) != grid:
            changed.append(rel)
            e = {"sha256": sha, "grid": list(grid), "boxes": boxes(ROOT / rel, grid)}
        new[rel] = e
    changed += [k for k in old if k not in new]
    if write and new != old:
        body = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in new.items())
        OUT.write_text('{\n "format": "shadows2d.atlas_trim/1",\n "atlases": {\n' + body + "\n }\n}\n", encoding="utf-8")
    return new, changed


def runtime_table(table):
    """What the page carries: path -> [cell width, cell height, columns, frames, boxes]."""
    return {k: [*v["grid"], v["boxes"]] for k, v in table.items()}


def memory(table):
    """(bytes of full cells, bytes of boxes) decoded as RGBA."""
    full = sum(v["grid"][0] * v["grid"][1] * v["grid"][3] * 4 for v in table.values())
    return full, sum(b[i + 2] * b[i + 3] * 4 for b in (v["boxes"] for v in table.values()) for i in range(0, len(b), 4))


if __name__ == "__main__":
    if "--verify" in sys.argv:
        have = json.loads(OUT.read_text(encoding="utf-8"))["atlases"]
        fresh, _ = refresh(write=False, force=True)
        bad = [k for k in fresh if fresh[k] != have.get(k)]
        print("OK: every visible pixel of", len(fresh), "atlases is inside its box" if not bad else f"MISMATCH: {bad}")
        sys.exit(bool(bad))
    t, ch = refresh(write="--check" not in sys.argv)
    f, b = memory(t)
    print(f"{len(t)} atlases, {len(ch)} {'stale' if '--check' in sys.argv else 'refreshed'}; frames {f / 1e6:.0f} MB as full cells, {b / 1e6:.0f} MB trimmed")
    sys.exit(bool(ch) and "--check" in sys.argv)
