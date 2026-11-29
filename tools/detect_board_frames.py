#!/usr/bin/env python3
"""Propose frame rectangles on an illustrated animation board (dark or flat panels) for a crop manifest.

    python tools/detect_board_frames.py <board.png> <bands.json> [--out proposals.json] [--debug debug.png]

bands.json: {"bands": [{"name", "y": [y0, y1], "x": [x0, x1], "gap": 10, "tol": 22, "min_h": 20, "mode": "row"|"2d"}]}
Within each band, pixels that differ from the panel colour (median of the band) by more than tol are grouped into
connected components; components closer than "gap" horizontally are merged into one frame (a figure with a loose
hair strand or a hand). Thin separator lines (any side < 4 px or aspect > 25) are ignored. Output: per band the frame
rects [x, y, w, h] left to right, which a human then reviews (props touching the figure stay inside the rect and
must be excluded with a narrower rect or "keep": "main" in the cutter). A review aid only: never writes manifests.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi


def frames_in_band(a, B):
    (y0, y1), (x0, x1) = B['y'], B['x']
    sub = a[y0:y1, x0:x1]
    bg = np.median(sub.reshape(-1, 3), 0)
    m = np.abs(sub - bg).max(-1) > B.get('tol', 22)
    lab, n = ndi.label(m)
    boxes = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        ys, xs = sl
        h, w = ys.stop - ys.start, xs.stop - xs.start
        if min(h, w) < 4 or max(h, w) / max(1, min(h, w)) > 25 or (lab[sl] == i + 1).sum() < B.get('min_px', 30):
            continue
        boxes.append([xs.start, ys.start, xs.stop, ys.stop])
    boxes.sort()
    if B.get('mode') == '2d':                    # prop boards: merge boxes that touch in 2D (several rows per band)
        g = B.get('gap', 4)
        changed = True
        while changed:
            changed = False
            out_ = []
            for b in boxes:
                for m_ in out_:
                    if b[0] < m_[2] + g and m_[0] < b[2] + g and b[1] < m_[3] + g and m_[1] < b[3] + g:
                        m_[:] = [min(m_[0], b[0]), min(m_[1], b[1]), max(m_[2], b[2]), max(m_[3], b[3])]
                        changed = True
                        break
                else:
                    out_.append(list(b))
            boxes = out_
        boxes.sort(key=lambda b: (b[1] // 40, b[0]))
        return [[x0 + b[0], y0 + b[1], b[2] - b[0], b[3] - b[1]] for b in boxes if b[3] - b[1] >= B.get('min_h', 20) or b[2] - b[0] >= B.get('min_h', 20)]
    merged = []
    for b in boxes:
        if merged and b[0] - merged[-1][2] < B.get('gap', 10):
            m_ = merged[-1]
            merged[-1] = [min(m_[0], b[0]), min(m_[1], b[1]), max(m_[2], b[2]), max(m_[3], b[3])]
        else:
            merged.append(b)
    out = [[x0 + b[0], y0 + b[1], b[2] - b[0], b[3] - b[1]] for b in merged if b[3] - b[1] >= B.get('min_h', 20)]
    return out


def main():
    board, bands = sys.argv[1], json.loads(Path(sys.argv[2]).read_text())
    args = sys.argv[3:]
    a = np.asarray(Image.open(board).convert('RGB')).astype(np.int16)
    res = {B['name']: frames_in_band(a, B) for B in bands['bands']}
    if '--out' in args:
        Path(args[args.index('--out') + 1]).write_text(json.dumps(res, indent=1) + '\n')
    if '--debug' in args:
        im = Image.open(board).convert('RGB')
        d = ImageDraw.Draw(im)
        for name, rs in res.items():
            for k, (x, y, w, h) in enumerate(rs):
                d.rectangle([x, y, x + w, y + h], outline=(0, 255, 120))
                d.text((x + 1, y + 1), f'{name[:6]}{k}', fill=(255, 255, 0))
        im.save(args[args.index('--debug') + 1])
    for name, rs in res.items():
        print(f'{name:22s} {len(rs):2d}  ' + ' '.join(f'{r}' for r in rs))


if __name__ == '__main__':
    main()
