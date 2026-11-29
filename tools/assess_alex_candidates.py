#!/usr/bin/env python3
"""Frame-by-frame assessment of the Level 4 Alex candidate animation boards (never touches alex_atlas.png).

    python tools/assess_alex_candidates.py

For each candidate row listed in ROWS: segment the frames on the board (border flood-fill against the near-white
or dark backing, connected components), measure each frame (height, width, base, whether it touches props/backing
baked into the frame), normalise the frames that are isolated actors to Alex's live convention (66 px standing
height measured on the row's first frame, 112 px cells, feet x56 y108) into a CANDIDATE atlas
art/sheets/level4/alex_candidates/alex_l4_candidates.png, and write report.json + compare.png (each normalised frame
next to the live idle0). Verdicts come from the handoff notes and the per-frame checks; nothing here is wired into
the engine. Rows marked reject are measured only.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut_library_pieces import scale_img, anchor_x  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'art/sheets/level4/alex_candidates'
PS = 'art/source/level4/alex_personal_and_ladder_candidate.png'
BA = 'art/source/level4/alex_bedroom_actions_candidate.png'
ES = 'art/source/level4/alex_escape_storyboard_candidate.png'
# (row id, board, band [x0,y0,x1,y1], labelled frame count, verdict, reason)
ROWS = [
    ('spray', PS, [380, 10, 1500, 195], 6, 'candidate', 'isolated actor; hoodie on (matches the live hoodie atlas, but the novel has a T-shirt here); baked light backing keyed'),
    ('phone', PS, [380, 200, 1500, 385], 6, 'candidate', 'isolated actor; hoodie on (same wardrobe note as spray)'),
    ('hoodie_equip', PS, [380, 395, 1500, 580], 8, 'reject', 'T-shirt base differs from the live atlas (always hoodied); mid-frames hold a loose garment that merges with the body'),
    ('window_exit', PS, [405, 595, 1480, 785], 8, 'reject', 'window frame baked into every frame; wardrobe changes mid-action (T-shirt -> hoodie)'),
    ('ladder', PS, [405, 795, 1520, 1010], 8, 'reject', 'ladder baked into every frame and overlaps the actor; no clean rung/ground pivot. Fallback: scripted descent with live poses'),
    ('bedroom_seated', BA, [0, 55, 1774, 280], 8, 'reject', 'chair, desk, lamp and stereo composited behind/in front of the actor'),
    ('bedroom_rise', BA, [0, 360, 1774, 578], 8, 'reject', 'composited furniture; hoodie on before collection'),
    ('bedroom_open_window', BA, [0, 658, 1774, 858], 8, 'reject', 'sliding sash differs from the approved window state; window baked in'),
    ('storyboard', ES, [0, 0, 1536, 1024], 0, 'reference', 'storyboard only: labelled counts differ from visible frames, timeline order wrong, dumpster model differs from approved states, look-back is a portrait'),
]


def frames_in(board, band):
    a = np.asarray(Image.open(ROOT / board).convert('RGB')).astype(np.int16)
    x0, y0, x1, y1 = band
    sub = a[y0:y1, x0:x1]
    edge = np.concatenate([sub[:2].reshape(-1, 3), sub[-2:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    near = np.abs(sub - bg).max(-1) <= 16
    lab, _ = ndi.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ~np.isin(lab, list(border))
    big = ndi.binary_dilation(fg, iterations=4)
    l2, n = ndi.label(big)
    out = []
    for i, sl in enumerate(ndi.find_objects(l2)):
        ys, xs = sl
        if (xs.stop - xs.start) < 30 or (ys.stop - ys.start) < 60:
            continue
        m = fg[sl] & (l2[sl] == i + 1)
        rgb = sub[sl]
        out.append((xs.start + x0, ys.start + y0, rgb, m))
    out.sort(key=lambda r: r[0])
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    live = Image.open(ROOT / 'art/atlases/prototype/alex_atlas.png').crop((0, 0, 112, 112))
    la = np.asarray(live)[..., 3] > 0
    live_h = int(np.ptp(np.nonzero(la.any(1))[0]) + 1)
    report, cells, names = [], [], []
    for rid, board, band, labelled, verdict, why in ROWS:
        entry = {'row': rid, 'board': board, 'labelled_frames': labelled, 'verdict': verdict, 'reason': why, 'frames': []}
        if verdict == 'reference':
            report.append(entry)
            continue
        fr = frames_in(board, band)
        entry['visible_frames'] = len(fr)
        scale = None
        for k, (x, y, rgb, m) in enumerate(fr):
            h, w = m.shape
            f = {'i': k, 'rect': [int(x), int(y), int(w), int(h)], 'touches_band_edge': bool(m[0].any() or m[-1].any())}
            if verdict == 'candidate':
                im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8), 'RGBA')
                ys = np.nonzero(m.any(1))[0]
                im = im.crop((0, int(ys.min()), w, int(ys.max()) + 1))
                if scale is None:
                    scale = live_h / im.height
                s_im = scale_img(im, scale)
                c = Image.new('RGBA', (112, 112))
                px = int(round(56 - anchor_x(s_im, 'base')))
                c.paste(s_im, (px, 108 - s_im.height), s_im)
                f.update({'normalised': f'{rid}{k}', 'h': s_im.height, 'w': s_im.width, 'fits_cell': 0 <= px and px + s_im.width <= 112})
                cells.append(c); names.append(f'{rid}{k}')
            entry['frames'].append(f)
        if scale:
            entry['scale'] = round(scale, 4)
        entry['count_matches_label'] = entry.get('visible_frames') == labelled
        report.append(entry)
    atlas = Image.new('RGBA', (16 * 112, ((len(cells) + 15) // 16) * 112))
    for i, c in enumerate(cells):
        atlas.paste(c, ((i % 16) * 112, (i // 16) * 112))
    atlas.save(OUT / 'alex_l4_candidates.png', optimize=True)
    k = 2
    cmp_ = Image.new('RGB', ((len(cells) + 1) * 112 * k, 112 * k + 14), (70, 70, 82)); d = ImageDraw.Draw(cmp_)
    for j, (nm, t) in enumerate([('LIVE idle0', live)] + list(zip(names, cells))):
        cmp_.paste(t.resize((112 * k, 112 * k), Image.NEAREST), (j * 112 * k, 14), t.resize((112 * k, 112 * k), Image.NEAREST))
        d.text((j * 112 * k + 2, 1), nm, fill=(255, 255, 200))
    cmp_.save(OUT / 'compare.png')
    (OUT / 'report.json').write_text(json.dumps({'_notes': 'GENERATED by tools/assess_alex_candidates.py. Candidate frames are NOT in the engine; the live alex_atlas.png is canonical and unchanged.', 'live_height': live_h, 'names': names, 'rows': report}, indent=1) + '\n')
    for e in report:
        print(f"{e['row']:20s} {e['verdict']:9s} labelled {e['labelled_frames']} visible {e.get('visible_frames', '-')}")


if __name__ == '__main__':
    main()
