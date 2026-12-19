#!/usr/bin/env python3
"""Veraken approved art package generator: 28 handoff PNGs -> art_package.json (casts + Chain FX kit).

    python tools/veraken_art.py package <unzipped Veraken dir> [--out build/veraken_package]   # then ./shadows art import

Every sheet holds six poses in a loose 3x2 layout. Figures are found by connected parts (never blind 512 px cells), parts
belong to the cell holding the figure's centre, and a neighbour reaching into a rect is erased.
Scale: hood-down standing height = 55 logical px (Evan 68, Alex 66). Sheets without an upright pose are drawn at a larger
px scale, so each sheet has its own factor measured from the head height (hair top to chin) against the idle sheet (SCALE).
Anchors: gait cycles stand on their row's common ground line (airborne poses keep their lift) and are aligned on the head, so
the cape never shifts the body; climbs hang on the hip; lying and seated poses on their bottom centre; pairs are whole sprites.
Record: design/characters/veraken_art/INTEGRATION.md. No mechanics, stats or ability timing are defined here.
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_board_atlas as B  # noqa: E402

PKG_ID = 'veraken_approved_2026_12_14'
STAND, IDLE_PX = 55.0, 490.0
BASE = STAND / IDLE_PX                        # logical px per source px on the idle sheet
DENSITY = 4
CELL, ANCHOR = [80, 68], [40, 63]
PCELL, PANCHOR = [112, 80], [56, 75]

# sheet: (matte options, scale divisor against the idle sheet, anchor mode, frame names)
G = 'gait'
HOLES = {'holes': True}                      # white backing seen through the torn cloak
KEEP_MAIN = {'hood/dialogue'}                # faint veil remnants beside the figure
SHEETS = {
    'movement/idle': (HOLES, 1, 'base_feet', ['idle0', 'idle1', 'idle2', 'idle_blink', 'idle3', 'idle4']),
    'movement/walk': (HOLES, 1, G, [f'walk{i}' for i in range(6)]),
    'movement/sprint': ({}, 1.18, G, [f'run{i}' for i in range(6)]),
    'movement/sneak': ({}, 1.25, G, [f'sneak{i}' for i in range(6)]),
    'movement/jump_land': ({}, 1.18, 'hip', ['jump_anticipate', 'jump_launch', 'jump_ascend', 'jump_tuck', 'jump_descend', 'jump_land']),
    'movement/dodge_roll': ({}, 1.3, 'bottom_center', [f'roll{i}' for i in range(6)]),
    'movement/climb_side': ({'despill_edge': 2}, 1.03, 'hip', [f'climb_side{i}' for i in range(6)]),
    'movement/climb_rear': ({'despill_edge': 2}, 1.03, 'hip', [f'climb_rear{i}' for i in range(6)]),
    'interaction/pickup_ground': (HOLES, 1, 'base_feet', [f'pickup{i}' for i in range(6)]),
    'interaction/reach_waist': ({}, 1, 'base_feet', [f'reach{i}' for i in range(6)]),
    'interaction/scouting': ({'despill_edge': 4}, 1.22, 'base_feet', ['scout_peek', 'scout_advance', 'scout_alert', 'scout_look_back', 'scout_stop', 'scout_duck']),
    'interaction/dialogue': ({}, 1, 'base_feet', ['talk_curious', 'talk_confused', 'talk_excited', 'talk_worried', 'talk_defiant', 'talk_mischief']),
    'interaction/camp': ({}, 1.58, 'bottom_center', ['camp_sit', 'camp_eat', 'camp_laugh', 'camp_listen', 'camp_rest', 'camp_sleep']),
    'combat/chain_cast_clean': (HOLES, 1.005, 'base_feet', [f'cast{i}' for i in range(6)]),
    'combat/chain_barrier_baked': ({**HOLES, 'glow_boxes': [[350, 512, 120, 284], [818, 512, 168, 284]]}, 1.005, 'base_feet', [f'barrier{i}' for i in range(6)]),
    'combat/hit_recovery': (HOLES, 1.015, 'base_feet', ['hit_ready', 'hit_recoil', 'hit_stumble', 'hit_crouch', 'hit_rise', 'hit_recover']),
    'combat/exhaustion_recovery': ({}, 1.155, 'bottom_center', ['exhaust_slump', 'exhaust_lie', 'exhaust_wake', 'exhaust_sit', 'exhaust_rise', 'exhaust_stand']),
    'hood/dialogue': ({'ramp': [222, 248]}, 1, 'base_feet', ['idle0', 'talk_clutch', 'idle1', 'talk_open', 'talk_defiant', 'talk_hips']),
    'hood/walk': ({}, 1.005, G, [f'walk{i}' for i in range(6)]),
    'hood/sprint': ({}, 1.18, G, [f'run{i}' for i in range(6)]),
    'hood/sneak': ({}, 1.25, G, [f'sneak{i}' for i in range(6)]),
    'hood/transition': ({}, 1.005, 'base_feet', [f'hood{i}' for i in range(6)]),
}
NOTES = {'movement/climb_rear': 'warmer colour cast than the side climb (source)', 'interaction/pickup_ground': 'pouch is painted into frames 2-3',
         'combat/chain_barrier_baked': 'chain glow baked: scripted scenes; gameplay should prefer cast0-5 + veraken_chain_fx'}
# pairs: sheet -> (actor, logical height of the adult in the reference frame, reference frame, names)
PAIRS = {
    'cinematic/evan_veraken': ('pair_evan_veraken', 68.0, 0, ['explain', 'crouch_talk', 'shoulder', 'question', 'hug', 'proud']),
    'cinematic/evan_drawing_lesson': ('pair_evan_veraken_drawing', 39.8, 0, ['watch', 'sketch', 'pass_pencil', 'veraken_draws', 'show_drawing', 'praise']),
    'cinematic/alex_veraken': ('pair_alex_veraken', 66.0, 0, ['tease', 'fist_bump', 'ruffle', 'laugh', 'comfort', 'protect']),
}
FX = [('links', 22), ('projectile', 44), ('lash', 46), ('binding_loop', 34), ('shield_ring', 27), ('fragments', 26)]     # logical width, DRAFT
LIGHT = ['movement/idle', 'movement/walk', 'interaction/pickup_ground', 'combat/chain_cast_clean', 'combat/chain_barrier_baked', 'combat/hit_recovery']
MAGENTA = ['movement/climb_rear', 'cinematic/evan_drawing_lesson']


def key(s):
    return s.replace('/', '_')


def matte_of(s):
    return 'magenta' if s in MAGENTA else 'backdrop' if s in LIGHT else 'alpha'


def split(alpha, figures_min=20000, cut_columns=()):
    """own[y, x] = cell 1..6 (reading order): figures go to the cell of their centre, loose parts to the nearest figure."""
    H, W_ = alpha.shape
    solid = alpha > .35
    for (y0, y1, a, b) in cut_columns:            # two poses touching: separate them on the emptiest column of the gap
        col = a + int(np.argmin(solid[y0:y1, a:b].sum(0)))
        solid[y0:y1, col:col + 2] = False
    lab, n = ndi.label(solid)
    area = np.bincount(lab.ravel(), minlength=n + 1)
    obj = ndi.find_objects(lab)
    own = np.zeros_like(lab)
    big = [i for i in range(1, n + 1) if area[i] >= figures_min]
    for i in big:
        cy, cx = (obj[i - 1][0].start + obj[i - 1][0].stop) / 2, (obj[i - 1][1].start + obj[i - 1][1].stop) / 2
        own[lab == i] = 1 + int(cy >= H / 2) * 3 + min(2, int(cx // (W_ / 3)))
    near = ndi.distance_transform_edt(own == 0, return_distances=False, return_indices=True)
    for i in range(1, n + 1):
        if area[i] >= 6 and i not in big:
            s = lab == i
            own[s] = np.bincount(own[near[0][s], near[1][s]]).argmax()
    return own


def rect_erase(own, k, pad=B.PAD, band=8):
    ys, xs = np.nonzero(own == k)
    if not len(ys):
        raise SystemExit(f'cell {k} is empty')
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    ax, ay = max(0, x0 - pad), max(0, y0 - pad)
    sub = own[ay:y1 + pad, ax:x1 + pad]
    alien = (sub > 0) & (sub != k)
    alien = ndi.binary_dilation(alien, iterations=3) & (sub != k)
    er = []
    for b in range(0, alien.shape[0], band):
        runs, _ = ndi.label(alien[b:b + band].any(0))
        for (sl,) in ndi.find_objects(runs):
            er.append([int(ax + sl.start), int(ay + b), int(sl.stop - sl.start), int(min(band, alien.shape[0] - b))])
    return [x0, y0, x1 - x0, y1 - y0], er


def frames_of(sheet, S, names, mode, figures_min=20000, cuts=()):
    bd = B.Board(key(sheet), S)
    own = split(B.apply_matte(bd.px, S)[1], figures_min, cuts)
    out = []
    for k in range(1, 7):
        r, er = rect_erase(own, k)
        F = {'name': names[k - 1], 'source': key(sheet), 'rect': r}
        if er:
            F['erase'] = er
        keep = 'main' if sheet in KEEP_MAIN else 'all'
        if keep != 'all':
            F['keep'] = keep
        im, box = bd.cut(r, keep, er)
        out.append((F, im, box))
    if mode == G:
        head, hip = [], []
        for F, im, box in out:
            m = B.body_mask(im)
            ys, xs = np.nonzero(m)
            head.append(float(np.median(xs[ys < ys.min() + (ys.max() - ys.min()) * .14])))
            hip.append(B.anchor_of(im, 'hip')[0])
        off = float(np.mean(np.array(hip) - np.array(head)))
        for i, (F, im, box) in enumerate(out):
            row = out[:3] if i < 3 else out[3:]
            ground = max(q[2][1] + q[2][3] for q in row)
            F['anchor_px'] = [round(head[i] + off, 1), float(ground - box[1])]
    else:
        for F, im, box in out:
            F['anchor'] = mode
    return out


def package(src, out):
    src, out = Path(src), Path(out)
    man = json.loads((src / 'manifest.json').read_text())
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    files, specs = [], {}
    for e in man:
        s = e['file'][:-4]
        p = out / (key(s) + '.png')
        shutil.copy2(src / e['file'], p)
        if Image.open(p).size != (e['width'], e['height']):
            raise SystemExit(f'{p}: size differs from the manifest')
        F = {'path': p.name, 'key': key(s), 'kind': 'pair' if s.startswith('cinematic') else 'effects' if s.startswith('vfx') else 'character_sheet',
             'matte': matte_of(s), 'notes': f"{e['file']} ({e['source_filename']}): {e['notes']}"}
        if s == 'vfx/chain_elements':
            F.update(matte='white_fx', checker=True, gain=1.6)
        if s == 'combat/chain_cast_baked':
            F['matte'] = 'backdrop'
            F['notes'] += ' Archived, not sliced: dark gradient backdrop with soft glow cannot be keyed cleanly.'
        F.update(SHEETS[s][0] if s in SHEETS else {})
        files.append(F)
        specs[s] = {'path': str(p), **{k: v for k, v in F.items() if k in ('matte', 'ramp', 'despill_edge', 'checker', 'holes', 'glow_boxes', 'gain')}}
    ROOT_, B.ROOT = B.ROOT, Path('/')             # Board opens absolute staging paths here
    chars = {'veraken': dict(sheets=[s for s in SHEETS if not s.startswith('hood/')]), 'veraken_hood': dict(sheets=[s for s in SHEETS if s.startswith('hood/')])}
    for c, A in chars.items():
        fr, sh = [], {}
        for s in A.pop('sheets'):
            _, div, mode, names = SHEETS[s]
            got = frames_of(s, specs[s], names, mode)
            ref = B.body_height(got[0][1])
            sh[key(s)] = (round(ref * BASE / div, 4), got[0][0]['name'])
            for F, _, _ in got:
                if s in NOTES:
                    F['notes'] = NOTES[s]
                fr.append(F)
            print(f"{s}: logical heights {[round(B.body_height(i) * BASE / div, 1) for _, i, _ in got]} erase {[len(F.get('erase', [])) for F, _, _ in got]}")
        A.update(height=STAND, source_heights={k: v[0] for k, v in sh.items()}, reference=[v[1] for v in sh.values()], anchor='base_feet', frames=fr)
    run = lambda n, k=6: [f'{n}{i}' for i in range(k)]   # noqa: E731
    chars['veraken'].update(
        anims={'idle': ['idle0', 'idle1', 'idle0', 'idle3', 'idle_blink', 'idle0', 'idle2', 'idle4'], 'walk': run('walk'), 'run': run('run'), 'sneak': run('sneak'),
               'jump': ['jump_anticipate', 'jump_launch', 'jump_ascend', 'jump_tuck', 'jump_descend', 'jump_land'], 'roll': run('roll'),
               'climb_side': run('climb_side'), 'climb_rear': run('climb_rear'), 'pickup': run('pickup'), 'reach': run('reach'),
               'talk': ['talk_curious', 'talk_confused', 'talk_excited'],
               **{n: [n] for n in SHEETS['interaction/dialogue'][3] + SHEETS['interaction/scouting'][3] + SHEETS['interaction/camp'][3]},
               'cast': run('cast'), 'barrier': run('barrier'), 'hit': ['hit_recoil', 'hit_stumble', 'hit_crouch', 'hit_rise', 'hit_recover'],
               'exhaust': ['exhaust_slump', 'exhaust_lie'], 'exhaust_recover': ['exhaust_wake', 'exhaust_sit', 'exhaust_rise', 'exhaust_stand']},
        fps={'idle': 2, 'walk': 8, 'run': 11, 'sneak': 7, 'jump': 8, 'roll': 12, 'climb_side': 7, 'climb_rear': 7, 'pickup': 5, 'reach': 7, 'talk': 1, 'cast': 8, 'barrier': 7,
             'hit': 7, 'exhaust': 1.5, 'exhaust_recover': 2},
        hold_last=['jump', 'roll', 'pickup', 'reach', 'cast', 'barrier', 'hit', 'exhaust', 'exhaust_recover'], role='npc',
        status='approved', notes='Hood down (default). Discrete poses (talk_*, scout_*, camp_*) are held states, not loops. Frame rates are DRAFT.')
    chars['veraken_hood'].update(
        anims={'idle': ['idle0', 'idle1'], 'walk': run('walk'), 'run': run('run'), 'sneak': run('sneak'), 'talk': ['talk_open', 'talk_clutch', 'idle1'],
               'talk_defiant': ['talk_defiant'], 'talk_hips': ['talk_hips'], 'hood_up': ['hood0', 'hood1', 'hood2', 'hood3'], 'hood_down': ['hood3', 'hood4', 'hood5']},
        fps={'idle': .5, 'walk': 8, 'run': 11, 'sneak': 7, 'talk': 1, 'hood_up': 5, 'hood_down': 5}, hold_last=['hood_up', 'hood_down'], role='npc', status='approved',
        notes='Hood up, plus the hood transition (hood0 and hood5 are hood down). Frame rates are DRAFT.')
    pchars = {}
    for s, (actor, H, ref, names) in PAIRS.items():
        cuts = [(512, 1024, 480, 545)] if s.endswith('drawing_lesson') else ()
        got = frames_of(s, specs[s], names, 'pair', 15000, cuts)
        for i, (F, im, _) in enumerate(got):           # whole composition: centred between both figures, on the ground line
            ys, xs = np.nonzero(np.asarray(im)[..., 3] > 128)
            F.pop('anchor')
            F['anchor_px'] = [float(xs.min() + xs.max() + 1) / 2, float(ys.max() + 1)]
        pchars[actor] = dict(height=H, reference=[names[ref]], anchor='pair', frames=[F for F, _, _ in got], anims={n: [n] for n in names} | {'hold': [names[0]]},
                             fps={}, pair=True, no_shadow=names + ['hold'], status='approved', notes='Whole paired poses; never split the figures. Discrete held poses, not a loop.')
        print(s, 'widths', [F['rect'][2] for F, _, _ in got], 'erase', [len(F.get('erase', [])) for F, _, _ in got])
    own = split(B.apply_matte(B.Board('fx', specs['vfx/chain_elements']).px, specs['vfx/chain_elements'])[1], 1200)
    pieces = []
    for k, (n, w) in enumerate(FX, 1):
        r, er = rect_erase(own, k)
        r = [max(0, r[0] - 8), max(0, r[1] - 8), r[2] + 16, r[3] + 16]
        P = {'id': 'veraken_fx_' + n, 'source': 'vfx_chain_elements', 'rect': r, 'width': w, 'role': 'fx', 'kind': 'fx', 'emissive': True, 'tags': ['chain_faith', 'fx'],
             'notes': 'size DRAFT; presentation only, timing and gameplay effect are not defined'}
        if er:
            P['erase'] = er
        pieces.append(P)
    B.ROOT = ROOT_
    cast = lambda i, c, cell, anc, cols, note: {'id': i, 'atlas': f'art/atlases/prototype/{i}_atlas.webp', 'meta_id': i, 'cell': cell, 'anchor': anc, 'density': DENSITY,   # noqa: E731
                                              'cols': cols, 'lazy_levels': [], 'notes': note, 'characters': c}
    M = {'format': 'shadows2d.art_package/1', 'id': PKG_ID, 'title': 'Veraken approved art', 'received': '2026-12-14', 'author': 'ChatGPT',
         'approval': {'status': 'approved', 'by': 'author', 'date': '2026-12-14',
                      'notes': 'Handoff README: "All images in this archive are raw approved source artwork". Tulio/Veraken art and superseded variants are excluded by the handoff.'},
         'files': files,
         'targets': {'casts': [cast('veraken_cast', {'veraken': chars['veraken']}, CELL, ANCHOR, 12, 'Veraken, hood down (default).'),
                               cast('veraken_hood_cast', {'veraken_hood': chars['veraken_hood']}, CELL, ANCHOR, 10, 'Veraken, hood up + hood transition.'),
                               cast('veraken_pairs', pchars, PCELL, PANCHOR, 6, 'Paired scene poses: Evan/Veraken, drawing lesson, Alex/Veraken.')],
                     'kits': [{'id': 'veraken_chain_fx', 'atlas': 'art/atlases/prototype/veraken_chain_fx_atlas.webp', 'json': 'art/atlases/prototype/veraken_chain_fx.json',
                               'im': 61, 'density': 1, 'native_max': 8.0, 'notes': 'Chain magic elements (golden), separate from gameplay effects.', 'pieces': pieces}]}}
    (out / 'art_package.json').write_text(json.dumps(M, indent=1) + '\n')
    print(out, len(files), 'files')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['package']:
        package(a[1], a[a.index('--out') + 1] if '--out' in a else ROOT / 'build/veraken_package')
    else:
        print(__doc__)
