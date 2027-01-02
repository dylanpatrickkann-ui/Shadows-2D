#!/usr/bin/env python3
"""Subterranean EDK v1 (SUB-01 to SUB-16): the handoff's proposed crops plus the review of 2027-01-01 -> art package.

    python tools/subterranean_edk.py package <extracted handoff> [--out build/subterranean_package]   # then ./shadows art import
    python tools/subterranean_edk.py map            # asset_map.csv: all 99 pieces, where each is used or why it is not

The handoff (design/levels/subterranean_edk/handoff/) is filed unchanged. Everything that differs from it is in the tables below, so the
atlases can be rebuilt from the originals and the reasons stay readable. Scale: Evan 68 logical px = 1.75 m, 1 m = 38.86 logical px.
Repeating surfaces (floors, wall, stream, bank, rails, parallax) come from tools/derive_subterranean.py.
Record: design/levels/subterranean_edk/INTEGRATION.md.
"""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / 'design/levels/subterranean_edk'
HAND = REC / 'handoff'
PKG_ID = 'subterranean_edk_2027_01_01'
DERIVED = 'subterranean_derived'
KM = 68 / 1.75
FIRST_IM = 89

# ------------------------------------------------------------------------------------------------ review of the proposal
# atlas a piece moves to: originals that rooms replace by a repeating version sit together, so no room decodes them for nothing
MOVE = {**{f'sub_floor_{n}': 'sub_walls_kit' for n in ('dust', 'bedrock', 'damp')},
        **{f'sub_parallax_{n}': 'sub_walls_kit' for n in ('far', 'mid', 'ceiling')},
        **{f'sub_entrance_{n}': 'sub_formations_kit' for n in ('fissure', 'tunnel', 'chamber')}}
SIZE = {   # logical px; the proposal's value and the reason are in INTEGRATION.md "Scale"
    'sub_wall_straight_a': {'height': 184}, 'sub_column_narrow': {'height': 248}, 'sub_column_buttress': {'height': 248}, 'sub_column_double': {'height': 248}, 'sub_fg_column': {'height': 248},
    'sub_fg_left': {'height': 248}, 'sub_fg_right': {'height': 248}}
# the two webs touch on the board: whole silhouettes, and the neighbour's silk removed by hand
RECT = {'sub_web_corner': [52, 87, 446, 422], 'sub_web_barrier': [496, 102, 559, 389]}
ERASE = {'sub_web_corner': [[498, 80, 12, 440], [490, 102, 12, 420]], 'sub_web_barrier': [[480, 80, 18, 21], [480, 95, 16, 420]],
         'sub_tool_shovel': [[676, 337, 190, 10]]}                                                 # the lantern's handle under the shovel
# magenta the soft key leaves: 2 px on every silhouette; whole piece where silk, rope, glass or fur let the backing through
SPILL_ALL = {'sub_egg_sacs', 'sub_rope_hook_coil', 'sub_lantern_miner',
             'sub_bridge_rope_intact', 'sub_bridge_rope_broken', 'sub_hoist_windlass', 'sub_wheelbarrow'}
EARTH, SILK = [139, 109, 100], [226, 205, 182]                                                   # measured on the boards, away from every edge
MATTE = {'sub_crystal_amethyst_geode': {'solid_core': 3, 'despill_edge': 2},
         **{f'sub_web_{n}': {'despill_edge': 400, 'spill_ref': SILK} for n in ('corner', 'barrier')},
         **{n: {'despill_edge': 7, 'spill_ref': EARTH} for n in ('sub_decal_wall_rubble', 'sub_decal_scree', 'sub_decal_bedrock', 'sub_nest', 'sub_burrow', 'sub_animal_bones',
                                                                 'sub_support_debris', 'sub_rail_broken')}}
REGISTER = ('sub_ore_iron', 'sub_ore_copper', 'sub_ore_silver', 'sub_ore_gold', 'sub_support_square', 'sub_cart', 'sub_bridge_rope')
# solid base: (share of the width, depth in m); only what stands on the floor and would stop a person
SOLID = {'sub_stalagmite_single': (.7, .45), 'sub_stalagmite_triple': (.8, .5), 'sub_stalagmite_low': (.85, .35), 'sub_column_narrow': (.7, .5),
         'sub_column_buttress': (.85, .6), 'sub_column_double': (.85, .55), 'sub_boulder_single': (.85, .6), 'sub_boulder_cluster': (.85, .5),
         'sub_cavein_mound': (.9, .7), 'sub_cavein_plug': (.9, .7), 'sub_cavein_slope': (.85, .5),
         **{f'sub_ore_{m}_{s}': (.88, .55) for m in ('iron', 'copper', 'silver', 'gold') for s in ('full', 'depleted')},
         'sub_crystal_calcite': (.85, .45), 'sub_crystal_quartz': (.85, .45), 'sub_crystal_amethyst_geode': (.88, .5), 'sub_crystal_blue_luminous': (.85, .4),
         'sub_fungi_shelf': (.75, .4), 'sub_support_post': (.9, .35), 'sub_support_debris': (.85, .5), 'sub_cart_empty': (.8, .5), 'sub_cart_loaded': (.8, .5),
         'sub_cart_overturned': (.85, .5), 'sub_hoist_windlass': (.8, .5), 'sub_wheelbarrow': (.7, .4), 'sub_ore_sort_trough': (.85, .5),
         'sub_ore_crusher': (.85, .5), 'sub_egg_sacs': (.85, .5)}
# openings: what stands beside the way through, as shares of the width; the threshold stays free
BLOCKS = {'sub_entrance_fissure': [[0, .36], [.7, 1]], 'sub_entrance_tunnel': [[0, .22], [.78, 1]], 'sub_entrance_chamber': [[0, .2], [.84, 1]],
          'sub_support_square': [[0, .2], [.81, 1]], 'sub_support_log': [[0, .18], [.82, 1]], 'sub_support_damaged': [[0, .17], [.7, .91]],
          'sub_burrow': [[0, .42], [.72, 1]]}
GLOW = {'sub_crystal_blue_luminous', 'sub_fungi_turquoise', 'sub_fungi_gold'}


def reviewed():
    """The proposal with the review applied: [(kit spec)]."""
    prop = json.loads((HAND / 'proposed_targets.json').read_text())
    pieces = {p['id']: (k['id'], p) for k in prop['kits'] for p in k['pieces']}
    if len(pieces) != 99:
        raise SystemExit(f'expected 99 proposed pieces, found {len(pieces)}')
    kits = {k['id']: {**k, 'im': FIRST_IM + i, 'pieces': [], 'notes': 'Subterranean EDK v1. Native source density per piece, capped at 4, never upscaled. '
                      'Record: design/levels/subterranean_edk/INTEGRATION.md.'} for i, k in enumerate(prop['kits'])}
    for pid, (kid, p) in pieces.items():
        q = {k: v for k, v in p.items() if k not in ('matte_opts', 'notes')}
        if pid in SIZE:
            q.pop('height', None), q.pop('width', None)
            q.update(SIZE[pid])
        if pid in RECT:
            q['rect'] = RECT[pid]
        if pid in ERASE:
            q['erase'] = ERASE[pid]
        q['matte_opts'] = MATTE.get(pid, {'despill_edge': 400 if pid in SPILL_ALL else 2})
        if q.get('pair') in REGISTER:
            q['align'] = 'register'
        if 'not_beyond' not in q['tags']:
            q['tags'] = [*q['tags'], 'not_beyond']
        if pid in GLOW:
            q['tags'] = [*q['tags'], 'luminous']
        col = {'solid': pid in SOLID, 'pivot': 'ground_contact_center'}
        if pid in SOLID:
            col['share_depth'] = list(SOLID[pid])
        if pid in BLOCKS:
            col['blocks'] = BLOCKS[pid]
        if p['source'] == 'sub_04' or pid in ('sub_support_header', 'sub_support_brace', 'sub_web_corner', 'sub_fg_ceiling', 'sub_parallax_ceiling'):
            col['pivot'] = 'top_mount'
        q['collision'] = col
        kits[MOVE.get(pid, kid)]['pieces'].append(q)
    for k in kits.values():                       # a piece may take its scale only from its own atlas; explicit sizes first
        here = {p['id'] for p in k['pieces']}
        for p in k['pieces']:
            if p.get('scale_of') and p['scale_of'] not in here:
                raise SystemExit(f"{p['id']}: scale_of {p['scale_of']} is in another atlas")
    return list(kits.values())


def footprints(kits, files):
    """share of the width and metres -> logical px, once the crop sizes are known (width of the crop x its scale)."""
    for k in kits:
        size = {p['id']: p for p in k['pieces']}
        for p in k['pieces']:
            ref = size.get(p.get('scale_of'), p)
            s = ref['height'] / (ref['rect'][3] - 3) if 'height' in ref else ref['width'] / (ref['rect'][2] - 3)
            sd = p['collision'].pop('share_depth', None)
            if sd:
                p['collision']['footprint'] = [round(p['rect'][2] * s * sd[0], 1), round(sd[1] * KM, 1)]


def package(src, out):
    src, out = Path(src), Path(out)
    man = json.loads((src / 'art_package.json').read_text())
    sums = dict(reversed(ln.split(None, 1)) for ln in (src / 'SHA256SUMS.txt').read_text().splitlines() if ln.strip())
    if out.exists():
        shutil.rmtree(out)
    (out / 'artwork').mkdir(parents=True)
    for f in man['files']:
        if f['approval'] != 'approved':
            raise SystemExit(f"{f['path']}: not approved")
        b = (src / f['path']).read_bytes()
        if hashlib.sha256(b).hexdigest() != sums[f['path']]:
            raise SystemExit(f"{f['path']}: hash differs from SHA256SUMS.txt")
        (out / f['path']).write_bytes(b)
    kits = reviewed()
    footprints(kits, man['files'])
    man['targets'] = {'casts': [], 'kits': kits}
    (out / 'art_package.json').write_text(json.dumps(man, indent=1) + '\n')
    print(f"{out}: {len(man['files'])} boards, {sum(len(k['pieces']) for k in kits)} pieces in {len(kits)} kits, slots {kits[0]['im']}-{kits[-1]['im']}")


# ---------------------------------------------------------------------------------------------------------------- inventory
REPLACED = {'sub_floor_dust': 'sub_tile_dust', 'sub_floor_bedrock': 'sub_tile_bedrock', 'sub_floor_damp': 'sub_tile_damp', 'sub_wall_straight_a': 'sub_wall_strip',
            'sub_wall_straight_b': 'sub_wall_strip', 'sub_wall_left_end': 'sub_wall_left_join', 'sub_wall_right_end': 'sub_wall_right_join',
            'sub_water_stream_static': 'sub_stream_strip', 'sub_bank_straight': 'sub_bank_strip', 'sub_rail_straight': 'sub_rail_strip',
            'sub_parallax_far': 'sub_backdrop_far', 'sub_parallax_mid': 'sub_backdrop_mid', 'sub_parallax_ceiling': 'sub_backdrop_ceiling'}
LEVELS = ('test_subterranean', 'act2_e2_ostet', 'act2_a1_alainne')


def uses():
    out = {}
    for lv in LEVELS:
        p = ROOT / f'content/levels/{lv}/{lv}.level.json'
        for r in json.loads(p.read_text())['rooms'] if p.exists() else []:
            txt = json.dumps(r)
            for w in set(txt.split('"')):
                if w.startswith('sub_'):
                    out.setdefault(w, []).append(f"{lv}:{r['id']}")
    return out


def write_map():
    man = json.loads((ROOT / f'art/requests/{PKG_ID}.board_atlas.json').read_text())
    prop = {p['id']: p for k in json.loads((HAND / 'proposed_targets.json').read_text())['kits'] for p in k['pieces']}
    U, rows = uses(), []
    for K in man['kits']:
        F = json.loads((ROOT / K['json']).read_text())['frames']
        for q in K['pieces']:
            f, n = F[q['id']], q['id']
            used = U.get(n, []) + U.get(REPLACED.get(n), [])
            how = 'original' if U.get(n) else f'through {REPLACED[n]}' if used else ''
            rows.append({'asset_id': n, 'board': q['source'].upper().replace('_', '-'), 'status': 'integrated' if used else 'registered, unused', 'shown_as': how,
                         'kit': K['id'], 'im': K['im'], 'rect': ' '.join(map(str, q['rect'])), 'rect_changed': '' if q['rect'] == prop[n]['rect'] else 'yes',
                         'logical_w': f['w'], 'logical_h': f['h'], 'height_m': round(f['h'] / KM, 2), 'res': f['res'], 'solid': f['collision']['solid'],
                         'footprint': ' '.join(map(str, f['collision'].get('footprint', []))), 'rooms': ' '.join(sorted(set(used)))})
    rows.sort(key=lambda r: (r['board'], list(prop).index(r['asset_id'])))
    with open(REC / 'asset_map.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'rows;', 'unused:', [r['asset_id'] for r in rows if r['status'] != 'integrated'])
    if len(rows) != 99 or len({r['asset_id'] for r in rows}) != 99:
        raise SystemExit('the inventory must hold 99 different pieces')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['package'] and len(a) > 1:
        package(a[1], a[a.index('--out') + 1] if '--out' in a else ROOT / 'build/subterranean_package')
    elif a[:1] == ['map']:
        write_map()
    else:
        print(__doc__)
