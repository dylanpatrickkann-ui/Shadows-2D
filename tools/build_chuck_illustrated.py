#!/usr/bin/env python3
"""Build Chuck's standing/action and diner atlases from the four approved sheets."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from build_haven_illustrated import hip_x
from cut_character_sheet import cut_frame
from cut_library_pieces import anchor_x, scale_img

ROOT = Path(__file__).resolve().parents[1]
ATLAS_DIR = ROOT / 'art/atlases/prototype'
REQUEST = ROOT / 'art/requests/chuck_illustrated_candidate.json'


def write_atlas(atlas_id, tiles, geometry, columns, playback):
    cell, (ax, ay), density = geometry
    rows = (len(tiles) + columns - 1) // columns
    atlas = Image.new('RGBA', (cell * columns, cell * rows))
    for i, (name, (sprite, anchor)) in enumerate(tiles.items()):
        x, y = round(ax - anchor), ay - sprite.height
        if min(x, y) < 0 or x + sprite.width > cell or sprite.height == 0:
            raise ValueError(f'{name} exceeds the atlas cell')
        atlas.alpha_composite(sprite, ((i % columns) * cell + x, (i // columns) * cell + y))
    for names in playback['anims'].values():
        if not names or set(names) - tiles.keys():
            raise ValueError(f'Invalid animation in {atlas_id}: {names}')
    filename = atlas_id + '_illustrated.png'
    atlas.save(ATLAS_DIR / filename, optimize=True)
    return dict(src=filename, cell=cell, ax=ax, ay=ay, res=density, cols=columns,
                names=list(tiles), **playback)


def main():
    spec = json.loads(REQUEST.read_text())
    geometry = (spec['target_cell'], spec['target_anchor'], spec['target_atlas_density'])
    target = spec['target_logical_height'] * geometry[2]
    diner = json.loads((ROOT / 'art/requests/chuck_diner_sheet.json').read_text())
    seated_keys = {f['name'] for f in diner['frames']}
    standing, seated = {}, {}
    references = dict(core='idle_source0', movement='land1', investigation_diner='investigate0',
                      sidearm='sidearm0')
    for board_id, board in spec['boards'].items():
        path = ROOT / board['path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != board['sha256']:
            raise ValueError(f'Source hash mismatch: {path}')
        pixels = np.asarray(Image.open(path).convert('RGB'), dtype=np.int16)
        crops = {}
        for frame in board['frames']:
            crop = dict(frame, keep='main')
            # The middle row of this sheet ends at y=690, below its nominal grid.
            if board_id == 'investigation_diner' and frame['rect'][1] == 341:
                crop['rect'] = [frame['rect'][0], 341, frame['rect'][2], 355]
            crops[frame['name']] = cut_frame(pixels, {'matte': board['backing']}, crop)
        scale = target / crops[references[board_id]].height
        for key, crop in crops.items():
            in_booth = key in seated_keys
            # Align planted shoes in the booth; align hips for standing motion.
            # Coffee close-ups use a larger source model than the first seated row.
            effective = (60 * geometry[2] / crops['seat_idle'].height if in_booth else scale)
            if key in ('coffee_hold', 'coffee_sip', 'coffee_rest', 'seat_think'):
                effective = 61 * geometry[2] / crops['coffee_rest'].height
            if key in ('investigate4', 'investigate5'):
                effective = target / crops['investigate4'].height
            anchor = anchor_x(crop, 'base') if in_booth else hip_x(crop)
            tile = (scale_img(crop, effective, soft=True), anchor * effective)
            (seated if in_booth else standing)[key.replace('_source', '')] = tile
    if (len(standing), len(seated)) != (46, 6):
        raise ValueError('Expected 46 standing/action and six seated poses')
    modes = dict(idle=4, walk=8, talk=4, run=8, jump=4, land=2, investigate=6, sidearm=8)
    anims = {mode: [f'{mode}{i}' for i in range(count)] for mode, count in modes.items()}
    anims.update(call_radio=['call_radio'], watch_cover=['watch_cover'])
    fps = dict(idle=2, walk=8, talk=4, run=11, jump=7, land=6, investigate=3, sidearm=7,
               call_radio=1, watch_cover=1)
    path = ATLAS_DIR / 'atlas_meta.json'
    meta = json.loads(path.read_text())
    meta['chuck'] = write_atlas('chuck', standing, geometry, 8, dict(anims=anims, fps=fps))
    meta['chuck_diner'] = write_atlas('chuck_diner', seated, geometry, 6,
                                      {k: diner[k] for k in ('anims', 'fps', 'seating')})
    path.write_text(json.dumps(meta, indent=2) + '\n')


if __name__ == '__main__':
    main()
