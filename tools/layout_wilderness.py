#!/usr/bin/env python3
"""Wilderness EDK demonstration level (test_wilderness; title menu "Test: Wilderness kit"). Disposable test content: no
story, flags, items or progression. Two rooms verify the kit in the live engine:

  wild_clearing  temperate set A by day: dirt trail through a forest clearing, trees at several depths (trunk-only
                 collision, canopy pass-behind), shrub/rock/log/bramble obstacles, fence, signpost, a pond bank with an
                 explicit water collider, foreground canopy and ferns, six parallax strips, falling leaves, pollen,
                 drifting seeds and wind gusts.
  wild_mist      cool misty set C at dusk: ground fog (existing room fog), fireflies, a rock/cliff edge with explicit
                 colliders, mossy ground transitions and one conventional Imperial magick anomaly (not the Beyond).

Coordinates are JSON px (engine px = JSON x 1.4667); kit frame sizes are logical (engine) px. Writes through
tools/generated_guard.py. Record: design/levels/wilderness_edk/INTEGRATION.md.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'content/levels/test_wilderness'
K = 1.4667
KIT = {}
for k in ('trees', 'undergrowth', 'rocks', 'cliffs', 'debris', 'trail', 'water', 'foreground', 'magick', 'ground', 'parallax', 'particles'):
    KIT.update(json.loads((ROOT / f'art/atlases/prototype/wld_{k}_kit.json').read_text())['frames'])
PX_SETS = ['snow_peaks', 'rocky_mountains', 'rolling_hills', 'deciduous_treeline', 'conifer_treeline', 'near_woodland']
PARALLAX = [.08, .18, .32, .50, .65, .85]
BOTTOMS = [122, 138, 150, 168, 192, 196]          # JSON y of each strip's bottom edge (far strips sit higher; each hides the one behind)


def r2(v):
    return round(v, 2)


def size(f):
    F = KIT[f]
    return F['w'] / K, F['h'] / K          # JSON px


def prop(pid, f, x, y, solid=None, foot=None, **kw):
    """x, y = feet (JSON). foot = (width, depth) JSON px centred on x (trunk/base footprint); solid defaults from kit."""
    F = KIT[f]
    col = F.get('collision') or {}
    P = {'id': pid, 'sprite': f, 'pos': {'x': r2(x), 'y': r2(y)}}
    s = col.get('solid', False) if solid is None else solid
    P['solid'] = bool(s)
    if s:
        if foot is None:
            fw = col.get('footprint', [None, 10])
            w = (fw[0] / K) if fw and fw[0] else size(f)[0] * .7
            d = (fw[1] / K) if fw and len(fw) > 1 and fw[1] else 8
            foot = (w, d)
        P['footprint'] = {'x': r2(x - foot[0] / 2), 'y': r2(y - foot[1]), 'w': r2(foot[0]), 'h': r2(foot[1])}
        P['height'] = r2(min(size(f)[1], 60))
    P.update(kw)
    return P


def parallax_layers(v, use=range(6)):
    out = []
    for i in use:
        out.append({'sprite': f'wld_px_{v}_{PX_SETS[i]}', 'pos': {'x': 0, 'y': BOTTOMS[i]},
                    'motion': {'id': f'px_{v}_{i}', 'travel_factor': 0, 'camera_factor': r2(1 - PARALLAX[i]), 'repeat_x': True},
                    'notes': f'parallax {PARALLAX[i]} (handoff C); camera_factor = 1 - parallax'})
    return out


def clearing():
    W = 1400
    bg = [{'sprite': 'wld_sky_a', 'pos': {'x': 0, 'y': 190}, 'repeat_x': True, 'notes': 'separate sky layer (derived gradient, set A)'}]
    bg += parallax_layers('a', use=[0, 1, 2, 3, 4])   # near_woodland strips have a flat-cropped top (see INTEGRATION.md)
    bg += [
        {'sprite': 'wld_ground_grass', 'floor': True},
        {'sprite': 'wld_decal_patch_grass', 'pos': {'x': 40, 'y': 236}},
        {'sprite': 'wld_decal_patch_litter', 'pos': {'x': 150, 'y': 222}},
        {'sprite': 'wld_decal_patch_dirt', 'pos': {'x': 560, 'y': 318}, 'notes': 'clearing floor'},
        {'sprite': 'wld_decal_trail_dirt', 'pos': {'x': 0, 'y': 296}, 'repeat_x': True, 'notes': 'trail band through the clearing'},
        {'sprite': 'wld_path_straight_path', 'pos': {'x': 820, 'y': 272}, 'notes': 'side path toward the back (decal; perspective art)'},
        {'sprite': 'wld_decal_patch_moss', 'pos': {'x': 980, 'y': 238}},
        {'sprite': 'wld_decal_patch_mud', 'pos': {'x': 1120, 'y': 246}},
        {'sprite': 'wld_decal_patch_gravel', 'pos': {'x': 360, 'y': 340}},
        {'sprite': 'wld_water_pond_edge', 'pos': {'x': 1150, 'y': 232}, 'notes': 'static bank art; water collision is the collider "pond_water"'},
        {'sprite': 'wld_water_lily_pads', 'pos': {'x': 1240, 'y': 226}},
    ]
    props = [
        # back row: tall trees on the room's back edge (canopies above the frame are intended)
        prop('tree_oak_back', 'wld_tree_decid_old_oak', 120, 200),
        prop('tree_pine_back', 'wld_tree_mixed_scots_pine', 300, 196),
        prop('tree_birch_back', 'wld_tree_decid_birch_cluster', 470, 202),
        prop('tree_spruce_back', 'wld_tree_mixed_dark_spruce', 700, 197),
        prop('tree_maple_back', 'wld_tree_mixed_red_maple', 960, 199),
        prop('tree_fir_back', 'wld_tree_mixed_golden_fir', 1080, 196),
        prop('tree_broad_back', 'wld_tree_decid_broadleaf_tree', 1360, 201),
        # mid depth
        prop('tree_oak_mid', 'wld_tree_mixed_spreading_oak', 230, 246),
        prop('sapling_mid', 'wld_sapling_mixed_sapling_b', 640, 238),
        prop('tree_autumn_mid', 'wld_tree_decid_sparse_autumn_tree', 1010, 252),
        # front tree: the hero passes behind its canopy (depth sort) and collides only with the trunk
        prop('tree_front', 'wld_tree_decid_young_broadleaf', 520, 334),
        prop('snag_front', 'wld_tree_weathered_broken_snag', 1300, 328),
        # obstacles
        prop('boulder', 'wld_rock_a_rounded_boulder', 760, 316),
        prop('rocks_small', 'wld_rock_b_small_rock_cluster', 820, 330, solid=False),
        prop('log_fallen', 'wld_debris_fallen_mossy_log', 380, 262, foot=(56, 10)),
        prop('stump', 'wld_debris_cut_stump', 900, 250),
        prop('brambles', 'wld_bramble_thorn_pile', 1180, 300, solid=True, foot=(36, 10), notes='dense bramble: opt-in barrier'),
        prop('fence_a', 'wld_trail_fence', 1110, 268, foot=(52, 4)),
        prop('fence_end', 'wld_trail_fence_end', 1166, 270, foot=(20, 4)),
        prop('signpost', 'wld_trail_signpost', 860, 280, foot=(6, 4)),
        # low greenery: decorative, no collision
        prop('shrub_a', 'wld_shrub_rounded_shrub', 60, 262, solid=False),
        prop('shrub_b', 'wld_shrub_red_berries', 600, 214, solid=False),
        prop('shrub_c', 'wld_shrub_white_flowering_shrub', 1250, 252, solid=False),
        prop('fern_a', 'wld_under_fern_clump', 330, 300, solid=False),
        prop('fern_b', 'wld_grass_lady_fern', 940, 214, solid=False),
        prop('grass_a', 'wld_grass_tussock_grass', 180, 318, solid=False),
        prop('grass_b', 'wld_grass_cattails', 1300, 236, solid=False),
        prop('flowers_a', 'wld_flower_oxeye_daisy', 690, 300, solid=False),
        prop('flowers_b', 'wld_flower_bluebell', 720, 306, solid=False),
        prop('flowers_c', 'wld_flower_foxglove', 1040, 300, solid=False),
        prop('flowers_d', 'wld_flower_poppy', 440, 310, solid=False),
        prop('mushrooms', 'wld_fungi_fly_agaric', 910, 262, solid=False),
        prop('leaf_pile', 'wld_debris_leaf_pile', 280, 292, solid=False),
        prop('twigs', 'wld_debris_twigs', 610, 324, solid=False),
        # foreground: camera-near decoration, never collides
        prop('fg_ferns', 'wld_fg_foreground_fern', 40, 356, solid=False, notes='foreground (no collision)'),
        prop('fg_grass', 'wld_fg_tall_grasses', 1020, 358, solid=False, notes='foreground (no collision)'),
        prop('fg_branch', 'wld_fg_left_branch', 70, 352, solid=False, elev=262, notes='foreground canopy hanging into the top of the frame (no collision)'),
    ]
    return {
        'id': 'wild_clearing', 'name': 'Wilderness test: forest clearing (set A, day)',
        'style': {'d': 'kit', 'grid': [0, 0]}, 'size': {'w': W, 'h': 360}, 'floor': {'top': 190, 'bottom': 345},
        'camera': {'mode': 'follow', 'zoom': 1, 'outside_fill': '#0d0c10',
                   'notes': 'zoom 1: the trees read at full height; density needed = render scale 2 x zoom 1 = 2 atlas px per logical px'},
        'spawns': {'start': {'x': 80, 'y': 290}, 'from_mist': {'x': W - 40, 'y': 290}},
        'background_motion': {'speed': 0, 'in_dialogue': 'move', 'notes': 'parallax only (camera_factor); no scenery travel'},
        'background': bg,
        'props': props,
        'colliders': [
            {'id': 'pond_water', 'x': 1150, 'y': 196, 'w': 120, 'd': 34, 'h': 4, 'art': 'water_bank',
             'notes': 'explicit water region (blocked); the bank art never defines water collision. WREP replaces this later.'},
        ],
        'exits': [{'id': 'to_mist', 'kind': 'edge', 'area': {'x': W - 10, 'y': 250, 'w': 10, 'h': 70}, 'to_room': 'wild_mist', 'to_spawn': 'from_clearing'}],
        'ambient': {'wind': {'x': 10, 'gust_every': [9, 15], 'gust_mul': 2.5},
                    'emitters': [{'preset': 'leaves'}, {'preset': 'pollen', 'rate': 4, 'cap': 22}, {'preset': 'seeds'}],
                    'notes': 'mild wind (handoff D). Quality ?ambient=off|low|high'},
        'notes': 'Disposable Wilderness EDK test room (tools/layout_wilderness.py). Arena floor between the trail band and the front row is '
                 'over 320 px wide; interactables keep 48 px clear.',
    }


def mist():
    W = 1000
    bg = [{'sprite': 'wld_sky_c', 'pos': {'x': 0, 'y': 190}, 'repeat_x': True}]
    bg += parallax_layers('c', use=[0, 1, 2, 4])
    bg += [
        {'sprite': 'wld_ground_moss', 'floor': True},
        {'sprite': 'wld_decal_patch_rocky', 'pos': {'x': 520, 'y': 250}},
        {'sprite': 'wld_decal_patch_dirt_small', 'pos': {'x': 140, 'y': 320}},
        {'sprite': 'wld_decal_trail_litter', 'pos': {'x': 0, 'y': 300}, 'repeat_x': True},
    ]
    props = [
        prop('cliff_left', 'wld_cliff_a_left_cliff_edge', 640, 206, foot=(120, 16),
             notes='cliff: explicit collider below (the painted top is not walkable)'),
        prop('cliff_straight', 'wld_cliff_a_straight_cliff', 790, 204, foot=(110, 16)),
        prop('rock_crag', 'wld_rock_c_crag', 940, 214),
        prop('spruce_a', 'wld_tree_conifer_spruce', 90, 200),
        prop('spruce_b', 'wld_tree_mixed_drooping_spruce', 250, 206),
        prop('snag', 'wld_tree_weathered_hollow_snag', 420, 238),
        prop('magick_fungi', 'wld_magick_luminous_fungi', 520, 300, notes='conventional Imperial magick (WLD_13): not Beyond, no sanity effect'),
        prop('stump_moss', 'wld_debris_mossy_stump', 340, 286),
        prop('ferns', 'wld_under_mixed_ferns', 180, 270, solid=False),
        prop('moss_rocks', 'wld_under_moss_rocks', 700, 300, solid=False),
        prop('fg_moss', 'wld_fg_hanging_moss', 900, 352, solid=False, elev=255, notes='foreground (no collision)'),
    ]
    return {
        'id': 'wild_mist', 'name': 'Wilderness test: misty ridge (set C, dusk)',
        'style': {'d': 'kit', 'grid': [1, 0]}, 'size': {'w': W, 'h': 360}, 'floor': {'top': 190, 'bottom': 345},
        'camera': {'mode': 'follow', 'zoom': 1, 'outside_fill': '#0b0c12'},
        'spawns': {'from_clearing': {'x': 40, 'y': 290}},
        'background_motion': {'speed': 0, 'in_dialogue': 'move'},
        'background': bg, 'props': props,
        'colliders': [{'id': 'cliff_wall', 'x': 580, 'y': 190, 'w': 420, 'd': 20, 'h': 80,
                       'notes': 'cliff face: an authored boundary, not the painted slope'}],
        'lighting': {'ambient': '#9aa4bf', 'sources': [{'id': 'fungi_glow', 'prop': 'magick_fungi', 'at': {'x': 0, 'y': 0, 'h': 20},
                                                       'radius': 60, 'color': '#b49cff', 'intensity': .5, 'falloff': 'smooth', 'glow': .4}],
                     'notes': 'ordinary dusk; the fungus glow is conventional magick'},
        'fog': {'layers': [
            {'id': 'back_bank', 'sprite': 'fog_bank_mid_02', 'depth': 'back', 'y': 262, 'speed': 4, 'parallax': .85, 'alpha': .55, 'bob': 1.5, 'bob_period': 9},
            {'id': 'near_bank', 'sprite': 'fog_bank_near_02', 'depth': 'front', 'y': 372, 'speed': -6, 'parallax': 1.2, 'alpha': .45, 'bob': 2, 'bob_period': 7}],
            'notes': 'ordinary ground fog (tools/fog_presets/ground_fog.json, lowered alpha so combat stays readable); never a Beyond incursion'},
        'exits': [{'id': 'to_clearing', 'kind': 'edge', 'area': {'x': 0, 'y': 250, 'w': 10, 'h': 70}, 'to_room': 'wild_clearing', 'to_spawn': 'from_mist'}],
        'ambient': {'wind': {'x': 4}, 'emitters': [{'preset': 'fireflies', 'area': {'x': 0, 'y': 335, 'w': W, 'h': 120}}, {'preset': 'seeds', 'rate': .4}]},
        'notes': 'Disposable Wilderness EDK test room (tools/layout_wilderness.py).',
    }


level = {'format': 'shadows2d.level/1', 'id': 'test_wilderness', 'title': 'Test: Wilderness kit', 'order': 'test',
         'summary': 'Wilderness EDK v1 verification: layering, trunk collision and canopy pass-behind, ground transitions, parallax sets A and C, '
                    'water bank with an explicit collider, foreground, ground fog and ambient emitters.',
         'goal': 'Walk the clearing and the misty ridge.',
         'player': {'party': ['evan'], 'start_room': 'wild_clearing', 'start_spawn': 'start', 'disabled': ['attack', 'board', 'powers']},
         'rooms': [clearing(), mist()],
         'notes': 'Generated by tools/layout_wilderness.py. Test content only: no flags, items, story or progression.'}

if __name__ == '__main__':
    missing = [p['sprite'] for r in level['rooms'] for p in r['props'] if p['sprite'] not in KIT] + \
              [b['sprite'] for r in level['rooms'] for b in r['background'] if 'sprite' in b and b['sprite'] not in KIT]
    if missing:
        raise SystemExit(f'unknown kit frames: {missing}')
    OUT.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / 'tools'))
    from generated_guard import Guard
    G = Guard(__file__)
    G.write(OUT / 'test_wilderness.level.json', level, indent=1)
    G.finish()
    print(f"test_wilderness: {len(level['rooms'])} rooms, {sum(len(r['props']) for r in level['rooms'])} props")
