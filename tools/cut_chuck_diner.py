#!/usr/bin/env python3
"""Extract Chuck's six diner poses with Pillow and NumPy, without SciPy.

Run: python tools/cut_chuck_diner.py
The approved source is immutable. Crops, scale, loops and anchors live in
art/requests/chuck_diner_sheet.json, using the character-sheet manifest format.
"""
import hashlib
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = 'art/requests/chuck_diner_sheet.json'


def components(mask):
    """Return four-connected foreground components, matching the normalizer."""
    remaining = mask.copy()
    result = []
    height, width = mask.shape
    for y, x in zip(*np.nonzero(mask)):
        if not remaining[y, x]:
            continue
        pending = [(int(y), int(x))]
        remaining[y, x] = False
        pixels = []
        while pending:
            row, col = pending.pop()
            pixels.append((row, col))
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                yy, xx = row + dy, col + dx
                if 0 <= yy < height and 0 <= xx < width and remaining[yy, xx]:
                    remaining[yy, xx] = False
                    pending.append((yy, xx))
        result.append(np.array(pixels))
    return result


def cut(board, frame, source):
    x, y, width, height = frame['rect']
    rgb = np.array(board.crop((x - 3, y - 3, x + width + 3, y + height + 3)).convert('RGB'))
    edge = np.concatenate([rgb[:2].reshape(-1, 3), rgb[-2:].reshape(-1, 3),
                           rgb[:, :2].reshape(-1, 3), rgb[:, -2:].reshape(-1, 3)])
    near = np.abs(rgb.astype(np.int16) - np.median(edge, axis=0)).max(axis=-1) <= source['tol']
    height, width = near.shape
    outside = np.zeros_like(near)
    pending = deque((row, col) for row, col in zip(*np.nonzero(near))
                    if row in (0, height - 1) or col in (0, width - 1))
    while pending:
        row, col = pending.popleft()
        if outside[row, col]:
            continue
        outside[row, col] = True
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            yy, xx = row + dy, col + dx
            if 0 <= yy < height and 0 <= xx < width and near[yy, xx] and not outside[yy, xx]:
                pending.append((yy, xx))
    # The backing also appears in the open gap between Chuck's legs and in
    # decorative title strokes. Remove its purple hue inside enclosed regions.
    r, g, b = rgb.astype(np.int16).transpose(2, 0, 1)
    rg, bg, gmax = source['purple_key']
    purple = (r - g > rg) & (b - g > bg) & (g < gmax)
    parts = components(~outside & ~purple)
    largest = max(parts, key=len)
    low, high = largest.min(axis=0), largest.max(axis=0)
    alpha = np.zeros_like(near)
    for part in parts:
        lo, hi = part.min(axis=0), part.max(axis=0)
        if len(part) >= 6 and np.all(lo <= high) and np.all(hi >= low):
            alpha[part[:, 0], part[:, 1]] = True
    rows, cols = np.nonzero(alpha)
    rgba = np.dstack((rgb, alpha.astype(np.uint8) * 255))
    return Image.fromarray(rgba).crop((cols.min(), rows.min(), cols.max() + 1, rows.max() + 1))


def main():
    manifest = json.loads((ROOT / MANIFEST).read_text(encoding='utf-8'))
    source = manifest['sources']['approved']
    board = Image.open(ROOT / source['path'])
    cell, ax, ay, columns = (manifest[k] for k in ('cell', 'ax', 'ay', 'cols'))
    atlas = Image.new('RGBA', (columns * cell, cell))
    report = []
    tiles = []
    for index, frame in enumerate(manifest['frames']):
        image = cut(board, frame, source)
        size = tuple(max(1, round(length * source['scale'])) for length in image.size)
        image = image.convert('RGBa').resize(size, Image.Resampling.BOX).convert('RGBA')
        pixels = np.array(image)
        pixels[:, :, 3] = np.where(pixels[:, :, 3] >= 128, 255, 0)
        image = Image.fromarray(pixels)
        alpha = pixels[:, :, 3] > 0
        rows, cols = np.nonzero(alpha)
        base = cols[rows >= max(0, rows.max() - max(1, round(image.height * .15)))].mean()
        left = round(ax - base + frame.get('dx', 0))
        top = ay - image.height + frame.get('dy', 0)
        assert left >= 0 and top >= 0 and left + image.width <= cell and top + image.height <= cell, frame['name']
        tile = Image.new('RGBA', (cell, cell))
        tile.paste(image, (left, top))
        atlas.paste(tile, (index * cell, 0))
        tiles.append((frame['name'], tile))
        report.append(dict(name=frame['name'], rect=frame['rect'], w=image.width, h=image.height,
                           x0=left, y0=top, scale=source['scale']))
    atlas.save(ROOT / manifest['atlas'], optimize=True)
    meta_path = ROOT / 'art/atlases/prototype/atlas_meta.json'
    meta = json.loads(meta_path.read_text(encoding='utf-8'))
    meta[manifest['id']] = dict(src=Path(manifest['atlas']).name, cell=cell, ax=ax, ay=ay, cols=columns,
                              names=[frame['name'] for frame in manifest['frames']],
                              anims=manifest['anims'], fps=manifest['fps'], seating=manifest['seating'])
    meta_path.write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    output = ROOT / manifest['library']
    output.mkdir(parents=True, exist_ok=True)
    report_doc = dict(generator='tools/cut_chuck_diner.py', manifest=MANIFEST,
                      source_sha256=hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest(),
                      frames=report, deferred=manifest['deferred'])
    (output / 'frames.json').write_text(json.dumps(report_doc, indent=2) + '\n', encoding='utf-8')
    evan_cell = meta['evan']['cell']
    evan = Image.open(ROOT / 'art/atlases/prototype/evan_atlas.png').crop((0, 0, evan_cell, evan_cell))
    evan = evan.resize((cell, cell), Image.Resampling.LANCZOS)
    review = [('Evan idle', evan)] + tiles
    strip = Image.new('RGB', (cell * 4, (cell + 16) * 2), '#454552')
    draw = ImageDraw.Draw(strip)
    for index, (name, tile) in enumerate(review):
        x, y = (index % 4) * cell, (index // 4) * (cell + 16)
        strip.paste(tile, (x, y + 16), tile)
        draw.text((x + 2, y + 2), name, fill='#fff3c2')
        draw.line((x, y + 16 + ay, x + cell, y + 16 + ay), fill='#bb6d78')
    strip.resize((strip.width * 3, strip.height * 3), Image.Resampling.NEAREST).save(output / 'preview_frames.png')
    print(f'OK: {len(tiles)} seated frames, shared scale {source["scale"]} -> {manifest["atlas"]}')


if __name__ == '__main__':
    main()
