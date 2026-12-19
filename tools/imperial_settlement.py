#!/usr/bin/env python3
"""Imperial Settlement Kit v1 art package generator: reviewed crops + physical sizes -> art_package.json.

    python tools/imperial_settlement.py package <unzipped kit dir> [--out build/settlement_package]  # then ./shadows art import
    python tools/imperial_settlement.py map                                                          # asset_map.csv

Crops: design/levels/imperial_settlement/crops_reviewed.json (tools/settlement_crops.py, reviewed on overlays).
Scale: the live Evan stands 68 logical px = 1.75 m, so 1 m = 38.86 logical px (tools/imperial_edk.py, same rules): upright
props by bounding box (height + about a quarter of the ground depth), low/long props by width, buildings so that their doors
read about 2 m, fence/wall/gate pieces and open/closed pairs at one shared board scale. Never upscaled.
IMP_01 (rural homes) is marked "generated" in the handoff; the author approved it on 2026-12-19 (APPROVED_LATER).
Record: design/levels/imperial_settlement/INTEGRATION.md.
"""
import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / 'design/levels/imperial_settlement'
PKG_ID = 'imperial_settlement_v1'
KM = 68 / 1.75

APPROVED_LATER = {'IMP_01_rural_homes': 'approved by the author in chat, 2026-12-19'}
KITS = {   # kit -> (im, boards, notes)
    'imp_set_buildings_kit': (53, ['imp01', 'imp02'], 'rural homes, village shops and homes (baked composites)'),
    'imp_set_street_kit': (54, ['imp03', 'imp07', 'imp13', 'imp20'], 'wells, fountains, signs, lanterns, street furniture, domestic street props'),
    'imp_set_structure_kit': (55, ['imp04', 'imp11', 'imp12'], 'fences, walls, gates, doors, windows, awnings, stairs'),
    'imp_set_market_kit': (56, ['imp05', 'imp06', 'imp21'], 'stalls, goods displays, carts and cargo'),
    'imp_set_trades_kit': (57, ['imp08', 'imp09'], 'smithing and farming equipment'),
    'imp_set_interior_kit': (58, ['imp14', 'imp15'], 'tavern and domestic interiors'),
    'imp_set_civic_kit': (59, ['imp10', 'imp16', 'imp17'], 'civilian magick fixtures, guard checkpoint, mage guild'),
    'imp_set_damage_kit': (60, ['imp18', 'imp19'], 'damaged and ruined variants (not pixel-matched swaps)'),
}
# name: (size, solid depth in m or 0, layer). size = metres tall, ('w', metres wide) or ('of', piece: same board scale)
W, OF = 'w', 'of'
P = {
    'thatched_cottage': (5.6, 1.2), 'timber_family_home': (8.6, 1.2), 'stone_farmhouse': (6.8, 1.2), 'cottage_woodshed': (6.0, 1.2), 'weathered_dwelling': (6.4, 1.2), 'two_story_village_home': (8.4, 1.2),
    'prosperous_home': (9.0, 1.2), 'bakery': (8.6, 1.2), 'tailor': (8.6, 1.2), 'general_store': (7.8, 1.2), 'apothecary': (8.0, 1.2), 'inn': (9.2, 1.2),
    'roofed_well': (3.0, .9), 'open_well': (2.6, .9), 'horse_head_trough': ((W, 2.8), .6), 'wooden_trough': ((W, 2.0), .5), 'wall_fountain': (2.2, .6), 'town_fountain': (3.4, 1.4),
    'split_rail_fence': (1.3, .2), 'wooden_gate': ((OF, 'split_rail_fence'), .2), 'short_fence_return': ((OF, 'split_rail_fence'), .2),
    'low_stone_wall': ((OF, 'split_rail_fence'), .35), 'stone_corner_pillar': ((OF, 'split_rail_fence'), .4), 'double_gate': ((OF, 'split_rail_fence'), .35),
    'trestle_table': (.95, .5), 'striped_stall': (2.6, .7), 'tan_shop_booth': (2.6, .7), 'produce_rack': (1.6, .5), 'textile_stall': (2.6, .7), 'vendor_cart': (2.3, .6),
    'produce_group': (1.0, .4), 'bread_group': (1.0, .4), 'pottery_group': (.9, .4), 'textile_group': (1.0, .4), 'fish_group': (.8, .4), 'herb_group': (1.1, .4),
    'tavern_sign': (1.0, 0, 'wall'), 'smith_sign': (1.0, 0, 'wall'), 'apothecary_sign': (1.0, 0, 'wall'), 'direction_signpost': (2.3, .3), 'street_lantern': (3.0, .3), 'wall_lantern': (.9, 0, 'wall'),
    'forge': (2.7, .8), 'anvil': (1.05, .4), 'bellows': (1.4, .4), 'grindstone': (1.3, .4), 'workbench': (1.25, .5), 'tool_rack': (1.7, .3),
    'plough': ((W, 1.9), .3), 'harrow': ((W, 1.5), .4), 'hay_cart': (2.0, .6), 'scythe_rack': (1.9, .3), 'grain_mill': (1.6, .5), 'beehives': (1.4, .4),
    'crystal_street_lamp': (3.0, .4), 'enchanted_wall_lamp': (.95, 0, 'wall'), 'warded_arch': (3.4, .4), 'healing_shrine': (2.5, .6), 'enchanted_fountain': (2.3, .6), 'guild_marker': (2.5, .3),
    'timber_door_closed': (2.45, 0, 'wall'), 'timber_door_open': ((OF, 'timber_door_closed'), 0, 'wall'), 'ornate_door': (2.7, 0, 'wall'),
    'shutters_closed': (1.5, 0, 'wall'), 'shutters_open': ((OF, 'shutters_closed'), 0, 'wall'), 'gothic_window': (2.0, 0, 'wall'),
    'tile_awning': (1.8, 0, 'wall'), 'cloth_awning': (1.7, 0, 'wall'), 'balcony': (1.9, 0, 'wall'), 'timber_stairs': (2.8, .6), 'stone_stairs': (1.5, .7), 'entry_porch': (3.0, .5),
    'wood_bench': (1.0, .4), 'stone_bench': (1.1, .4), 'noticeboard': (2.4, .3), 'hitching_post': (1.2, .3), 'mounting_block': (1.0, .5), 'civic_lectern': (2.6, .5),
    'serving_counter': (1.3, .6), 'tap_barrel_rack': (1.9, .5), 'tavern_hearth': (2.1, .5), 'dining_table': (1.15, .5), 'bench_chair_group': (1.05, .4), 'bottle_shelf': (1.2, 0, 'wall'),
    'bed': ((W, 2.1), .7), 'wardrobe': (2.1, .4), 'washstand': (1.5, .4), 'kitchen_cupboard': (2.1, .4), 'cooking_hearth': (2.2, .5), 'spinning_wheel': (1.5, .4),
    'weapon_rack': (2.0, .4), 'sentry_shelter': (2.7, .6), 'barricade': (1.25, .4), 'checkpoint_desk': (2.4, .6), 'freestanding_standard': (2.6, .3), 'boom_gate_closed': (1.5, .3),
    'alchemy_station': (1.9, .5), 'enchantment_desk': (2.0, .6), 'scholarly_lectern': (1.7, .4), 'bookcase': (2.2, .4), 'ritual_table': (1.7, .7), 'armillary_sphere': (1.8, .4),
    'broken_window': (1.5, 0, 'wall'), 'broken_door': (2.5, 0, 'wall'), 'collapsed_wall': (1.7, .5), 'torn_stall': (2.5, .7), 'wrecked_cart': (1.5, .5), 'burned_fence': (1.4, .2),
    'ruined_entrance': (3.2, .4), 'ruined_well': (2.8, .8), 'broken_hanging_sign': (1.9, 0, 'wall'), 'ruined_stone_boundary': (1.7, .4), 'broken_double_gate': (2.0, .3), 'collapsed_shelter': (2.6, .8),
    'laundry_line': (2.0, .2), 'flower_window': (1.7, 0, 'wall'), 'kitchen_garden': (1.5, .6), 'doorstep_clutter': (1.4, .5), 'flower_trellis': (2.0, .2), 'laundry_station': (1.3, .4),
    'handcart': (1.3, .5), 'freight_wagon': (1.6, .6), 'covered_wagon': (2.7, .7), 'cargo_pallet': (1.4, .5), 'travel_luggage': (1.2, .5), 'barrel_cart': (1.7, .5),
}
PAIRS = {'timber_door_closed': 'timber_door', 'timber_door_open': 'timber_door', 'shutters_closed': 'shutters', 'shutters_open': 'shutters'}
GROUND_WALL = {'timber_door_closed', 'timber_door_open', 'ornate_door', 'broken_door'}        # wall layer, but standing on the floor line
BLOCKS = {'warded_arch': [[0, .26], [.74, 1]], 'entry_porch': [[0, .22], [.78, 1]]}           # passage between the posts
TAGS = {'imp01': ['building', 'home', 'rural'], 'imp02': ['building', 'shop'], 'imp03': ['water_fixture'], 'imp04': ['fence', 'modular'], 'imp05': ['market', 'stall'], 'imp06': ['market', 'goods'],
        'imp07': ['sign', 'lighting'], 'imp08': ['smithing', 'workshop'], 'imp09': ['farming'], 'imp10': ['imperial_magick', 'not_beyond'],
        'imp11': ['door', 'window', 'modular'], 'imp12': ['architecture'], 'imp13': ['street_furniture'], 'imp14': ['tavern', 'interior'],
        'imp15': ['domestic', 'interior'], 'imp16': ['guard', 'checkpoint'], 'imp17': ['mage_guild', 'imperial_magick', 'not_beyond'],
        'imp18': ['damage', 'war_damaged'], 'imp19': ['damage', 'war_damaged'], 'imp20': ['domestic', 'village'], 'imp21': ['vehicle', 'cargo']}
# violet paint the shared magenta key would wash out to blue (builder option keep_violet, per piece)
VIOLET = {'cottage_woodshed', 'flower_trellis', 'kitchen_garden', 'herb_group', 'textile_group', 'produce_group', 'apothecary', 'apothecary_sign', 'alchemy_station',
          'crystal_street_lamp', 'enchantment_desk', 'guild_marker', 'short_fence_return'}
# source defects: backing tinted with painted streaks that the key cannot tell from art (board px)
ERASE = {'scholarly_lectern': [[1319, 302, 25, 48]]}
HERALDRY = {'inn': 'lion', 'textile_group': 'lion and fleur-de-lis', 'ruined_entrance': 'eagle', 'broken_hanging_sign': 'eagle'}
HERALDRY.update({n: 'fleur-de-lis' for n in ('ornate_door', 'stone_bench', 'mounting_block', 'civic_lectern', 'serving_counter', 'bench_chair_group', 'bed', 'wardrobe',
                                             'washstand', 'weapon_rack', 'sentry_shelter', 'checkpoint_desk', 'freestanding_standard', 'boom_gate_closed',
                                             'alchemy_station', 'enchantment_desk', 'scholarly_lectern', 'bookcase', 'ritual_table', 'covered_wagon', 'travel_luggage')})


def targets(man):
    crops = json.loads((REC / 'crops_reviewed.json').read_text())['boards']
    boards = {b['board'][:6].lower().replace('_', ''): b for b in man['boards']}
    kits = []
    for kid, (im, keys, note) in KITS.items():
        pieces, px_m = [], {}
        for key in keys:
            names = [n.replace('imperial_', '', 1) for n in boards[key]['items_reading_order']]
            rects = {n: c for n, c in zip(names, crops[key])}
            for n in names:                                   # metres per source px, explicit sizes first
                s, r = P[n][0], rects[n]['rect']
                if not isinstance(s, tuple):
                    px_m[n] = s / r[3]
                elif s[0] == W:
                    px_m[n] = s[1] / r[2]
            for n in names:
                spec, c = P[n], rects[n]
                size, depth, layer = spec[0], spec[1], (spec[2] if len(spec) > 2 else None)
                k = px_m[size[1]] if isinstance(size, tuple) and size[0] == OF else px_m[n]
                w, h = c['rect'][2] * k * KM, c['rect'][3] * k * KM
                q = {'id': 'imp_set_' + n, 'source': key, 'rect': c['rect']}
                if isinstance(size, tuple) and size[0] == OF:
                    q['scale_of'] = 'imp_set_' + size[1]
                elif isinstance(size, tuple):
                    q['width'] = round(w, 2)
                else:
                    q['height'] = round(h, 2)
                if c['erase'] or n in ERASE:
                    q['erase'] = c['erase'] + ERASE.get(n, [])
                if n in VIOLET:
                    q['matte_opts'] = {'keep_violet': 18}
                if n in PAIRS:
                    q['pair'] = PAIRS[n]
                q.update(family='settlement', asset='imperial_' + n, tags=TAGS[key] + (['heraldry'] if n in HERALDRY else []))
                hang = layer == 'wall' and n not in GROUND_WALL
                q['collision'] = {'solid': bool(depth), 'pivot': 'wall_mount' if hang else 'ground_contact_center'}
                if depth:
                    q['collision']['footprint'] = [round(w * .86, 1), round(depth * KM, 1)]
                if n in BLOCKS:
                    q['collision']['blocks'] = BLOCKS[n]
                if layer:
                    q['layer'] = layer
                if hang:                                       # elevation anchor: top centre of the mounting face
                    q['anchors'] = {'mount': [round(w / 2, 1), 0]}
                if n in HERALDRY:
                    q['notes'] = f'{HERALDRY[n]} emblem: canon (author, 2026-12-19); which faction or house it marks is not recorded'
                pieces.append(q)
        kits.append({'id': kid, 'atlas': f'art/atlases/prototype/{kid}_atlas.webp', 'json': f'art/atlases/prototype/{kid}.json', 'im': im,
                     'density': 1, 'native_max': 6.0, 'notes': f'Imperial Settlement Kit v1: {note}. Native source density per piece, capped at 6, never upscaled.',
                     'pieces': pieces})
    return kits


def package(src, out):
    src, out = Path(src), Path(out)
    man = json.loads((src / 'manifest.json').read_text())
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    files = []
    import hashlib
    for b in man['boards']:
        if b['status'] != 'approved' and b['board'] not in APPROVED_LATER:
            print('not imported (no explicit approval):', b['board'])
            continue
        p = src / b['image']
        if hashlib.sha256(p.read_bytes()).hexdigest() != b['sha256']:
            raise SystemExit(f'{p}: hash differs from the handoff manifest')
        shutil.copy2(p, out / p.name)
        files.append({'path': p.name, 'kind': 'prop_board', 'key': b['board'][:6].lower().replace('_', ''), 'matte': 'magenta',
                      'notes': f"{b['source_filename']}; {APPROVED_LATER.get(b['board'], 'handoff status approved')}. {b['notes']}"})
    M = {'format': 'shadows2d.art_package/1', 'id': PKG_ID, 'title': 'Imperial Settlement Environment Kit v1', 'received': '2026-12-14', 'author': 'ChatGPT',
         'approval': {'status': 'approved', 'by': 'author', 'date': '2026-12-12',
                      'notes': 'Handoff README and manifest: twenty boards explicitly approved; IMP_01_rural_homes approved by the author on 2026-12-19. Hashes verified.'},
         'files': files, 'targets': {'kits': targets(man)}}
    (out / 'art_package.json').write_text(json.dumps(M, indent=1) + '\n')
    print(f"{out}: {len(files)} boards, {sum(len(k['pieces']) for k in M['targets']['kits'])} pieces")


def write_map():
    man = json.loads((ROOT / f'art/requests/{PKG_ID}.board_atlas.json').read_text())
    rows = []
    for K in man['kits']:
        F = json.loads((ROOT / K['json']).read_text())['frames']
        for q in K['pieces']:
            f = F[q['id']]
            c = f['collision']
            rows.append({'asset_id': q['asset'], 'runtime_id': q['id'], 'kit': K['id'], 'im': K['im'], 'source': q['source'], 'rect': ' '.join(map(str, q['rect'])),
                         'logical_w': f['w'], 'logical_h': f['h'], 'height_m': round(f['h'] / KM, 2), 'res': f['res'], 'solid': c['solid'],
                         'footprint': ' '.join(map(str, c.get('footprint', []))), 'layer': f.get('layer', ''), 'notes': f.get('notes', '')})
    with open(REC / 'asset_map.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows), 'rows')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['package']:
        package(a[1], a[a.index('--out') + 1] if '--out' in a else ROOT / 'build/settlement_package')
    elif a[:1] == ['map']:
        write_map()
    else:
        print(__doc__)
