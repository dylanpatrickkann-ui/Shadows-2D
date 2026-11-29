#!/usr/bin/env python3
"""Cut 4x4 NPC sheets (rows: idle, talk, walk, gestures) into 112x112 npc_atlas cells and append them to the atlas.

    python tools/cut_npc_sheets.py            # (re)cut the sheets listed in SHEETS and update npc_atlas + atlas_meta

Cells are written to art/sheets/npc_cells/<id>_<anim><n>.png. Each character gets an atlas code (a0, a1, ...) and
cells named <code>_<anim><n> (idle0-3, talk0-3, walk0-3, gest0-3). Re-running replaces that character's cells in place,
so existing atlas indices never move.
"""

# Feet at (56,108); one scale per character from the idle frames' height; x anchored on the upper body.
# Matte: flood-fill from each cell border over pixels within TOL of the sheet's matte colour (so dark clothes and outlines
# that don't touch the border survive); specks dropped; binary alpha at 128 after resampling.
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'art/sheets/npc_cells'; OUT.mkdir(parents=True, exist_ok=True)
# id: (source sheet in art/source, target standing height in game px, atlas code)
SHEETS = {
    'arkham_merrit': ('2026-11-28_arkham_merrit_v1.png', 63, 'a0'),
    'arkham_nessa': ('2026-11-28_arkham_nessa_v1.png', 62, 'a1'),
    'arkham_venn': ('2026-11-28_arkham_venn_v1.png', 57, 'a2'),
    'arkham_kit': ('2026-11-28_arkham_kit_v1.png', 62, 'a3'),
}
CHARS = {k: v[1] for k, v in SHEETS.items()}
ROWS = ['idle', 'talk', 'walk', 'gest']
TOL = 9
def matte(a):
    b = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    return np.median(b, 0)
res = {}
for cid, target in CHARS.items():
    a = np.asarray(Image.open(ROOT / 'art/source' / SHEETS[cid][0]).convert('RGB')).astype(np.int16)
    H, W, _ = a.shape; m = matte(a)
    near = np.abs(a - m).max(2) <= TOL
    cells = []
    for r in range(4):
        for c in range(4):
            y0, y1 = round(r * H / 4), round((r + 1) * H / 4); x0, x1 = round(c * W / 4), round((c + 1) * W / 4)
            sub = a[y0:y1, x0:x1]; nb = near[y0:y1, x0:x1]
            lab, n = ndi.label(nb)
            border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
            bg = np.isin(lab, list(border))
            fg = ~bg
            # keep the main figure + parts close to it (cane sparkles etc.), drop specks
            fl, fn = ndi.label(fg)
            sizes = ndi.sum(fg, fl, range(1, fn + 1))
            if fn == 0: raise SystemExit(f'{cid} r{r}c{c}: empty')
            main = np.argmax(sizes) + 1
            keep = fl == main
            mb = ndi.binary_dilation(keep, iterations=14)
            for i, s in enumerate(sizes, 1):
                if i != main and s >= 12 and (mb & (fl == i)).any(): keep |= fl == i
            ys, xs = np.nonzero(keep)
            cells.append(dict(r=r, c=c, sub=sub, keep=keep, bbox=(xs.min(), ys.min(), xs.max(), ys.max())))
    # one scale per character, from the idle frames' height
    hs = [cl['bbox'][3] - cl['bbox'][1] + 1 for cl in cells if cl['r'] == 0]
    scale = target / float(np.median(hs))
    frames = {}
    for cl in cells:
        x0, y0, x1, y1 = cl['bbox']; sub = cl['sub'][y0:y1 + 1, x0:x1 + 1]; k = cl['keep'][y0:y1 + 1, x0:x1 + 1]
        # x anchor: centre of the upper body (top 45%), so walking legs don't make the figure jitter
        hh = y1 - y0 + 1; ys, xs = np.nonzero(k[:int(hh * .45)])
        ax = (xs.min() + xs.max()) / 2
        rgba = np.dstack([sub, k * 255]).astype(np.float32)
        rgba[..., :3] *= rgba[..., 3:4] / 255  # premultiply
        im = Image.fromarray(rgba.clip(0, 255).astype(np.uint8), 'RGBA')
        nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
        sm = np.asarray(im.resize((nw, nh), Image.LANCZOS)).astype(np.float32)
        al = sm[..., 3:4]
        rgb = np.where(al > 0, sm[..., :3] * 255 / np.maximum(al, 1), 0)
        out = np.dstack([rgb, np.where(al >= 128, 255, 0)]).clip(0, 255).astype(np.uint8)
        cell = Image.new('RGBA', (112, 112))
        px = round(56 - ax * scale); py = 108 - nh + 1
        cell.alpha_composite(Image.fromarray(out, 'RGBA'), (max(0, px), max(0, py)))
        name = f"{ROWS[cl['r']]}{cl['c']}"
        frames[name] = cell
        cell.save(OUT / f'{cid}_{name}.png')
    res[cid] = dict(scale=round(scale, 4), matte=[int(v) for v in m], height=target)
    # contact sheet for review (2x)
    cs = Image.new('RGBA', (112 * 8, 112 * 2), (120, 128, 136, 255))
    for i, (nm, f) in enumerate(frames.items()): cs.alpha_composite(f, ((i % 8) * 112, (i // 8) * 112))
    cs.resize((cs.width * 2, cs.height * 2), Image.NEAREST).save(OUT / f'_review_{cid}.png')
json.dump(res, open(OUT / '_cut.json', 'w'), indent=1)

# append / replace in npc_atlas
A = ROOT / 'art/atlases/prototype'
meta = json.loads((A / 'atlas_meta.json').read_text())
m = meta['npc']; atlas = Image.open(A / m['src']).convert('RGBA'); C, cols = m['cell'], m['cols']
for cid, (_, _, code) in SHEETS.items():
    for an in ROWS:
        for i in range(4):
            name = f'{code}_{an}{i}'
            if name not in m['names']: m['names'].append(name)
            idx = m['names'].index(name); rows = idx // cols + 1
            if atlas.height < rows * C:
                big = Image.new('RGBA', (atlas.width, rows * C)); big.paste(atlas, (0, 0)); atlas = big
            x, y = (idx % cols) * C, (idx // cols) * C
            atlas.paste(Image.new('RGBA', (C, C)), (x, y)); atlas.paste(Image.open(OUT / f'{cid}_{an}{i}.png'), (x, y))
atlas.save(A / m['src'], optimize=True)
(A / 'atlas_meta.json').write_text(json.dumps(meta, separators=(',', ':')) if '\n' not in (A / 'atlas_meta.json').read_text().strip() else json.dumps(meta, indent=2) + ('\n' if (A / 'atlas_meta.json').read_text().endswith('\n') else ''))
print(res, atlas.size, len(m['names']))
