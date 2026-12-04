#!/usr/bin/env python3
"""Build Evan's illustrated runtime assets from art/requests/evan_master.json."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from build_portrait_atlas import main as build_portraits
from cut_library_pieces import anchor_x, matte_magenta, scale_img

ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / 'art/requests/evan_master.json'
ATLAS = ROOT / 'art/atlases/prototype'
SHARED = {'rooftop': 'rooftop_cine', 'study': 'level5_cast',
          'hospital_scene': 'hospital_escape_cast'}
# The paired hospital hero sprite (evan_alex_hospital) is built from the approved two-person sheet by
# tools/build_alex_illustrated.py since the December 3, 2026 Alex handoff; its hospital_player crops stay in
# art/requests/evan_master.json as history and are no longer packed here.
DEDICATED = {'street': 'evan', 'combat': 'evan_attacks', 'diner': 'evan_diner'}


def write_json(path, data, indent=2):
    path.write_text(json.dumps(data, indent=indent) + '\n')


def read_crops(manifest):
    path = ROOT / 'art/source' / manifest['image']
    if hashlib.sha256(path.read_bytes()).hexdigest() != manifest['sha256']:
        raise ValueError(f'{path}: SHA-256 mismatch')
    with Image.open(path) as source:
        if source.format != 'PNG' or list(source.size) != manifest['size_px']:
            raise ValueError(f'{path}: invalid PNG or dimensions')
        board = np.asarray(source.convert('RGB'), dtype=np.int16)
    crops = {}
    for group, frames in manifest['frames'].items():
        for name, (x, y, w, h) in frames.items():
            if min(x, y) < 0 or min(w, h) <= 0 or x+w > board.shape[1] or y+h > board.shape[0]:
                raise ValueError(f'{group}.{name}: rectangle outside source')
            sub = board[y:y+h, x:x+w]
            rgb, alpha = matte_magenta(sub)
            opacity = alpha.astype(np.uint8) * 255
            graphite = manifest.get('graphite_regions', {}).get(f'{group}.{name}')
            if graphite:
                # In the detached effect, darker magenta encodes pencil coverage.
                # Recover those fine strokes before the regular sprite fringe erodes them.
                gx, gy, gw, gh = graphite
                region = np.s_[gy:gy+gh, gx:gx+gw]
                r, _, b = sub[region].transpose(2, 0, 1)
                opacity[region] = np.clip((240 - np.maximum(r, b)) * 2, 0, 255)
                rgb[region] = (48, 43, 52)
            rgba = Image.fromarray(np.dstack((rgb, opacity)).astype(np.uint8))
            bounds = rgba.getbbox()
            if bounds is None:
                raise ValueError(f'{group}.{name}: empty crop')
            crops[group, name] = rgba.crop(bounds)
    if len(crops) != manifest['distinct_source_crops']:
        raise ValueError('Unexpected number of source crops')
    for group, aliases in manifest['aliases'].items():
        for name, target in aliases.items():
            crops[group, name] = crops[tuple(target.split('.', 1))]
    return crops


def register(name, image, settings, density):
    # Positions are relative to the runtime anchor, in logical pixels. The
    # rectangle origin on the source board is extraction padding only.
    family = next((f for f in settings if name.startswith(f)), 'default')
    rules = settings[family]
    scale = rules['scale']
    mode = rules['anchor']
    x, y = rules.get('offset', [0, 0])
    dx, dy = rules.get('frames', {}).get(name, [0, 0])
    image = scale_img(image, scale * density, soft=True)
    if mode == 'hip':
        alpha = np.asarray(image.getchannel('A'))
        mid = round(image.height * .56)
        hip = np.nonzero(alpha[mid-2:mid+3] >= 128)[1]
        pivot = float(hip.mean()) if hip.size else image.width / 2
    else:
        pivot = anchor_x(image, mode)
    return image, round((x+dx)*density-pivot), round((y+dy)*density-image.height)


def build_poses(manifest, crops, meta, groups):
    for group, key in (SHARED | DEDICATED).items():
        if group not in groups:
            continue
        names = [name for g, name in crops if g == group]
        if key == 'evan_attacks' and key not in meta:
            meta[key] = dict(src='evan_attacks.png', cell=112, ax=56, ay=108, cols=7, names=names)
        entry = meta[key]
        if group == 'diner':
            config = json.loads((ROOT / 'art/requests/evan_diner_preview.json').read_text())
            entry.update(names=config['frames'], anims={'idle': config['frames']},
                         fps={'idle': config['fps']},
                         seating={k: config[k] for k in ('anchor', 'mirror', 'depth_offset')})
        path = ATLAS / entry['src']
        if set(names) - set(entry['names']) or (group in DEDICATED and set(names) != set(entry['names'])):
            raise ValueError(f'{key}: runtime names do not match manifest')
        if group in SHARED:
            sheet = Image.open(path).convert('RGBA')
        else:
            previous_density = entry.get('res', 1)
            entry.update({field: entry[field]*4//previous_density for field in ('cell', 'ax', 'ay')})
            entry['res'] = 4
            entry['cols'] = min(entry['cols'], 8)
            cell, cols = entry['cell'], entry['cols']
            sheet = Image.new('RGBA', (cols*cell, ((len(names)+cols-1)//cols)*cell))
        draw_slots(sheet, entry, names, group, crops, manifest)
        sheet.save(path, optimize=True)
        print(f"{key}: {len(names)} frames at {entry.get('res', 1)} atlas px per logical px")
        if group in SHARED:
            # Keep other cast members in the original shared image and load
            # only the replaced cells from the high-density companion.
            density = 2 if group == 'rooftop' else 4
            variant = {field: entry[field]*density for field in ('cell', 'ax', 'ay')}
            variant.update(res=density, cols=min(8, len(names)), names=names,
                           src=f'{key}_evan_illustrated.png')
            cell, cols = variant['cell'], variant['cols']
            image = Image.new('RGBA', (cell*cols, cell*((len(names)+cols-1)//cols)))
            draw_slots(image, variant, names, group, crops, manifest)
            image.save(ATLAS / variant['src'], optimize=True)
            entry['illustrated'] = variant
            for actor, data in entry.get('chars', {}).items():
                if any(name.startswith(actor + '__') for name in names):
                    data.update(status='integrated', source=f"art/source/{manifest['image']}")
                    data.pop('scale', None)
                    data.pop('scales', None)
            print(f"{variant['src']}: {len(names)} illustrated overrides")


def draw_slots(sheet, entry, names, group, crops, manifest):
    cell, cols, density = entry['cell'], entry['cols'], entry.get('res', 1)
    for name in names:
        image, x, y = register(name, crops[group, name], manifest['registration'][group], density)
        x += entry['ax']
        y += entry['ay']
        if min(x, y) < 0 or x+image.width > cell or y+image.height > cell:
            raise ValueError(f'{group}.{name}: pose exceeds cell at {(x, y)} with size {image.size}')
        i = entry['names'].index(name)
        left, top = i % cols * cell, i // cols * cell
        sheet.paste((0, 0, 0, 0), (left, top, left+cell, top+cell))
        sheet.paste(image, (left+x, top+y))


def build_portrait_library(manifest, crops):
    path = ROOT / 'art/requests/evan_portraits.json'
    request = json.loads(path.read_text())
    library = ROOT / request['library']
    cells = []
    contact = Image.new('RGB', (804, 292), (40, 36, 44))
    labels = ImageDraw.Draw(contact)
    for index, cell in enumerate(request['cells']):
        name = cell['id']
        image_path = library / f'{name}.png'
        image = crops['portraits', name].copy()
        image.save(image_path)
        image.thumbnail((128, 128), Image.Resampling.LANCZOS)
        left, top = index % 6 * 134, index // 6 * 146
        contact.paste(image, (left, top + 16), image)
        labels.text((left + 2, top + 2), name.removeprefix('evan_portrait_'), fill='white')
        cells.append({**cell, 'rect': manifest['frames']['portraits'][name],
                      'path': str(image_path.relative_to(ROOT))})
    write_json(library / 'portraits.json', {
        '_notes': 'GENERATED by tools/build_evan_master.py',
        'source': f"art/source/{manifest['image']}", 'cells': cells}, indent=1)
    contact.save(library / 'contact.png')
    build_portraits()


def rebuild(groups=None):
    manifest = json.loads(REQUEST.read_text())
    crops = read_crops(manifest)
    path = ATLAS / 'atlas_meta.json'
    meta = json.loads(path.read_text())
    if groups is None:
        groups = set(manifest['registration']) | {'portraits'}
    build_poses(manifest, crops, meta, groups)
    if 'portraits' in groups:
        build_portrait_library(manifest, crops)
    write_json(path, meta)


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Usage: python tools/build_evan_master.py')
    rebuild()
