#!/usr/bin/env python3
"""Demonstration level of the Subterranean EDK (test_subterranean). Disposable development rooms: no story, people, items, fights or progression;
one local test flag swaps every state pair. Nothing here climbs, mines, rides or swims: ladders, scaffolds, bridges, carts and water are pictures.

  cave_scale    Evan beside every size class, all seven state pairs on one line, pieces nothing else shows
  cave_natural  dust and bedrock, rock formations, a fissure; two portals are real ways through (only their jambs block)
  cave_ore      the four ores before and after, crystals, fungi with light of their own
  cave_mine     timber supports whole and broken, track, carts, tools, scaffold, ladder, both bridges
  cave_den      webs, eggs, burrow, nest, bones
  cave_water    the painted pond, the stream, loose banks and the four stepping stones on a flat floor
  cave_deep     an open cavern: three parallax layers, foreground on every side

Composition: tools/cave_look.py. Helpers: tools/layout_imperial.py (coordinates JSON px, kit sizes logical px). Writes through generated_guard.
Record: design/levels/subterranean_edk/INTEGRATION.md.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import cave_look as C  # noqa: E402
import layout_imperial as L  # noqa: E402

L.KIT.update(C.KIT)
OUT = ROOT / 'content/levels/test_subterranean'
FLAG = 'test_subterranean_worked'
K, r2 = C.K, C.r2
PAIR = {'ore_iron_full': 'ore_iron_depleted', 'ore_copper_full': 'ore_copper_depleted', 'ore_silver_full': 'ore_silver_depleted', 'ore_gold_full': 'ore_gold_depleted',
        'support_square': 'support_damaged', 'cart_loaded': 'cart_empty', 'bridge_rope_intact': 'bridge_rope_broken'}
AMB = {'ambient': '#a59da8'}


def S(pid, name, x, y, **kw):
    """A piece on the floor with the kit's own base as its collision; a piece that has a second state swaps with the test flag."""
    if name in PAIR and 'states' not in kw:
        kw['states'] = [{'if': {'flag': FLAG}, 'sprite': 'sub_' + PAIR[name]}]
    return L.prop(pid, 'sub_' + name, x, y, **kw)


def D(pid, name, x, y, **kw):
    """The same without collision (foreground, flat things, pictures of what cannot be used)."""
    return S(pid, name, x, y, solid=False, **kw)


def jambs(pid, name, x, y, depth=12, h=70):
    """Colliders for what stands beside an opening; the way through stays free."""
    f = C.KIT['sub_' + name]
    w = f['w'] / K
    return [{'id': f'{pid}_jamb_{i}', 'x': r2(x - w / 2 + a * w), 'y': r2(y - depth), 'w': r2((b - a) * w), 'd': depth, 'h': h, 'art': pid}
            for i, (a, b) in enumerate(f['collision']['blocks'])]


def way(pid, x, y, to, spawn, label):
    return {'id': pid, 'kind': 'door', 'area': {'x': r2(x - 16), 'y': 196, 'w': 32, 'h': r2(y - 196 + 14)}, 'to_room': to, 'to_spawn': spawn, 'label': label}


def worked(x, y=306):
    """The switch for the state pairs: one place, two labels."""
    a = {'x': x - 24, 'y': y - 20, 'w': 48, 'h': 40}
    return [{'id': f'pairs_on_{x}', 'area': a, 'on': 'interact', 'once': False, 'if': {'not_flag': FLAG}, 'label': 'Other state', 'effects': [{'set_flag': FLAG}]},
            {'id': f'pairs_off_{x}', 'area': a, 'on': 'interact', 'once': False, 'if': {'flag': FLAG}, 'label': 'First state', 'effects': [{'clear_flag': FLAG}]}]


def room(rid, name, w, grid, bg, props, spawns, ex, **kw):
    kw.setdefault('lighting', dict(AMB))
    kw['lighting'].setdefault('notes', 'DRAFT')
    return L.room(rid, name, w, grid, bg, props, spawns, ex, **kw)


def scale_room():
    w, y = 1760, 262
    p, x = [], 60
    for n in ('ore_iron_full', 'ore_copper_full', 'ore_silver_full', 'ore_gold_full', 'support_square', 'cart_loaded', 'bridge_rope_intact'):
        d = C.size('sub_' + n)[0]
        p.append(S('pair_' + n, n, x + d / 2, y, **({'solid': False} if 'bridge' in n else {})))
        x += d + 14
    x += 20
    for n in ('support_post', 'ladder', 'lantern_miner', 'tool_pickaxe', 'tool_shovel', 'ore_sort_box', 'rope_hook_coil', 'wheelbarrow', 'stalagmite_single', 'boulder_single', 'cavein_mound',
              'fungi_ochre', 'egg_sacs', 'nest', 'walkway_straight'):
        d = C.size('sub_' + n)[0]
        p.append(S('s_' + n, n, x + d / 2, y))
        x += d + 10
    return room('cave_scale', 'Subterranean test: scale and state pairs', w, [0, 0], C.shell(w, 'sub_tile_bedrock', start=-90), p,
                {'start': {'x': 300, 'y': 306}, 'from_natural': {'x': w - 40, 'y': 306}}, L.exits(w, right=('cave_natural', 'from_scale')), triggers=worked(300), lighting={'ambient': '#cfc9cc'},
                notes='One ground line beside Evan (68 logical px = 1.75 m). The pairs must not move when they swap.')


def natural():
    w = 1500
    bg = C.shell(w, 'sub_tile_dust', ends=(True, True)) + [C.decal('sub_decal_bedrock', 300, 300), C.decal('sub_decal_bedrock', 372, 318), C.decal('sub_decal_scree', 620, 214), C.decal('sub_decal_wall_rubble', 980, 216),
                                                          C.decal('sub_decal_bedrock', 1180, 290), C.decal('sub_decal_scree', 120, 330), C.decal('sub_decal_wall_rubble', 820, 340)]
    p = [S('fissure', 'entrance_fissure', 250, 204), S('tunnel', 'entrance_tunnel', 560, 204), S('chamber', 'entrance_chamber', 1120, 204),
         S('mite_low', 'stalagmite_low', 380, 214), S('mite_one', 'stalagmite_single', 700, 216), S('mite_three', 'stalagmite_triple', 800, 212), S('col', 'column_buttress', 930, 210),
         S('boulder', 'boulder_single', 180, 258), S('cluster', 'boulder_cluster', 1330, 244), S('rubble', 'rubble_small', 470, 262), S('slope', 'cavein_slope', 1290, 212), S('plug', 'cavein_plug', 1410, 214),
         C.hang('h_stal', 'sub_ceiling_stalactite', 330), C.hang('h_shallow', 'sub_ceiling_shallow', 480), C.hang('h_triple', 'sub_ceiling_triple', 740), C.hang('h_curtain', 'sub_ceiling_curtain', 840),
         C.hang('h_deep', 'sub_ceiling_deep', 1260), C.hang('h_teeth', 'sub_ceiling_teeth', 1010)]
    return room('cave_natural', 'Subterranean test: natural cave', w, [1, 0], bg, p,
                {'from_scale': {'x': 40, 'y': 306}, 'from_ore': {'x': 560, 'y': 232}, 'from_mine': {'x': 1120, 'y': 232}},
                [*L.exits(w, left=('cave_scale', 'from_natural')), way('to_ore', 560, 204, 'cave_ore', 'from_natural', 'Tunnel'), way('to_mine', 1120, 204, 'cave_mine', 'from_natural', 'Chamber')],
                colliders=jambs('fissure', 'entrance_fissure', 250, 204) + jambs('tunnel', 'entrance_tunnel', 560, 204) + jambs('chamber', 'entrance_chamber', 1120, 204),
                notes='Portals: the jambs block, the threshold is the way through. The fissure is a picture and leads nowhere.')


def ore():
    w = 1400
    bg = C.shell(w, 'sub_tile_bedrock', start=-200, closed=True) + [C.decal('sub_decal_scree', 240, 218), C.decal('sub_decal_wall_rubble', 560, 216), C.decal('sub_decal_scree', 1060, 330)]
    p = [S('tunnel', 'entrance_tunnel', 110, 204), S('iron', 'ore_iron_full', 250, 222), S('copper', 'ore_copper_full', 340, 226), S('silver', 'ore_silver_full', 430, 222), S('gold', 'ore_gold_full', 520, 226),
         S('calcite', 'crystal_calcite', 640, 222), S('quartz', 'crystal_quartz', 720, 220), S('geode', 'crystal_amethyst_geode', 810, 222), S('blue', 'crystal_blue_luminous', 900, 224),
         S('turq', 'fungi_turquoise', 980, 226), S('gold_f', 'fungi_gold', 1040, 226), S('shelf', 'fungi_shelf', 1100, 218), S('ochre', 'fungi_ochre', 1170, 228), S('col', 'column_double', 1270, 212),
         S('blue_front', 'crystal_blue_luminous', 1220, 322), S('turq_front', 'fungi_turquoise', 880, 330), C.hang('h_curtain', 'sub_ceiling_curtain', 600), C.hang('h_triple', 'sub_ceiling_triple', 900),
         C.hang('h_teeth', 'sub_ceiling_teeth', 1120)]
    pre = 'cave_ore_'
    lights = [C.glow('blue', 'blue', 18, 110, C.BLUE, .6, .35), C.glow('blue_front', 'blue_front', 18, 110, C.BLUE, .6, .35), C.glow('turq', 'turq', 8, 70, C.TURQ, .5, .25),
              C.glow('turq_front', 'turq_front', 8, 70, C.TURQ, .5, .25), C.glow('gold_f', 'gold_f', 9, 70, C.AMBER, .5, .25)]
    return room('cave_ore', 'Subterranean test: ore, crystal, fungi', w, [2, 0], bg, p, {'from_natural': {'x': 110, 'y': 232}, 'from_den': {'x': w - 40, 'y': 306}},
                [way('to_natural', 110, 204, 'cave_natural', 'from_ore', 'Tunnel'), *L.exits(w, right=('cave_den', 'from_ore'))], triggers=worked(385),
                colliders=jambs('tunnel', 'entrance_tunnel', 110, 204), lighting={'ambient': '#9c95a0', 'sources': lights, 'notes': 'DRAFT: crystals and fungi are ordinary, not the Beyond; no bloom is painted in'},
                notes=f'The swap is a picture only: nothing is mined ({pre}*).')


def mine():
    w, track = 1700, 300
    cell = C.size('sub_rail_strip')[0]
    end = 4 + cell * 10
    bg = C.shell(w, 'sub_tile_dust', start=-310, closed=True) + [C.layer('sub_rail_strip', 4 - cell, track, repeat_x=True, to_x=r2(end - 1)), C.decal('sub_rail_broken', end, track + 1),
                                                   C.layer('sub_rail_straight', end + 72.4, track), C.layer('sub_rail_stop', end + 72.4 + 75, track), C.decal('sub_decal_scree', 420, 222), C.decal('sub_decal_wall_rubble', 1250, 220)]
    stop = end + 72.4 + 75
    p = [S('chamber', 'entrance_chamber', 130, 204), S('sup_a', 'support_square', 300, 212), S('sup_log', 'support_log', 470, 212), S('sup_b', 'support_damaged', 640, 212, states=[]),
         S('cart_a', 'cart_loaded', 360, track - 4), S('cart_b', 'cart_empty', 620, track - 4), S('cart_c', 'cart_overturned', end + 50, 334),
         S('debris', 'support_debris', 730, 236), S('windlass', 'hoist_windlass', 800, 228), S('trough', 'ore_sort_trough', 560, 230), S('crusher', 'ore_crusher', 880, 234), S('barrow', 'wheelbarrow', 240, 250),
         S('pick', 'tool_pickaxe', 410, 236), S('shovel', 'tool_shovel', 268, 268), S('box', 'ore_sort_box', 930, 250), S('rope', 'rope_hook_coil', 830, 250), S('lamp', 'lantern_miner', 520, 232),
         S('lamp_b', 'lantern_miner', 950, 236), D('scaffold', 'scaffold', 1040, 214), D('ladder', 'ladder', 1105, 216), D('stairs', 'stairs_landing', 1190, 216), D('walkway', 'walkway_straight', 1300, 214),
         D('bridge', 'bridge_rope_intact', 1420, 226), D('bridge_b', 'bridge_rope_broken', 1540, 226),
         S('post_l', 'support_post', 1606, 216), S('post_r', 'support_post', 1664, 216), D('header', 'support_header', 1635, 216.5, elev=75),
         D('brace', 'support_brace', 1629, 216.6, elev=45), S('ore', 'ore_iron_full', 980, 222)]
    lights = [{'id': 'lamp', 'prop': 'lamp', 'at': {'x': 0, 'y': 0, 'h': 6}, 'radius': 130, 'color': '#ffc27a', 'intensity': .75, 'falloff': 'smooth', 'glow': .35},
              {'id': 'lamp_b', 'prop': 'lamp_b', 'at': {'x': 0, 'y': 0, 'h': 6}, 'radius': 130, 'color': '#ffc27a', 'intensity': .75, 'falloff': 'smooth', 'glow': .35}]
    f = C.KIT['sub_rail_stop']['w'] / K
    cols = jambs('chamber', 'entrance_chamber', 130, 204) + jambs('sup_a', 'support_square', 300, 212, 8) + jambs('sup_log', 'support_log', 470, 212, 8) + jambs('sup_b', 'support_damaged', 640, 212, 8)
    cols.append({'id': 'rail_end', 'x': r2(stop + f - 12), 'y': track - 20, 'w': 12, 'd': 20, 'h': 30, 'notes': 'the buffer post'})
    return room('cave_mine', 'Subterranean test: abandoned mine', w, [1, 1], bg, p, {'from_natural': {'x': 130, 'y': 232}, 'from_deep': {'x': w - 40, 'y': 306}},
                [way('to_natural', 130, 204, 'cave_natural', 'from_mine', 'Chamber'), *L.exits(w, right=('cave_deep', 'from_mine'))], triggers=worked(470, 322), colliders=cols,
                lighting={'ambient': '#8c8484', 'sources': lights},
                notes='Scaffold, ladder, stairs, walkway and bridges are pictures against the wall: the engine has no raised walking there and none is added.')


def den():
    w = 1200
    bg = C.shell(w, 'sub_tile_damp', start=-60, closed=True) + [C.decal('sub_decal_wall_rubble', 200, 214), C.decal('sub_decal_bedrock', 620, 320)]
    p = [S('burrow', 'burrow', 330, 212), S('web', 'web_barrier', 560, 202, elev=10), S('eggs', 'egg_sacs', 560, 236), S('eggs_b', 'egg_sacs', 820, 226), S('nest', 'nest', 700, 240), S('bones', 'animal_bones', 430, 250),
         S('bones_b', 'animal_bones', 960, 236), S('mites', 'stalagmite_triple', 210, 214), S('col', 'column_narrow', 900, 208), S('turq', 'fungi_turquoise', 760, 212), S('mound', 'cavein_mound', 1080, 214),
         C.hang('web_c', 'sub_web_corner', 900 + 12 + C.size('sub_web_corner')[0] / 2, 48), C.hang('h_teeth', 'sub_ceiling_teeth', 420), C.hang('h_deep', 'sub_ceiling_deep', 980)]
    return room('cave_den', 'Subterranean test: creature den', w, [3, 0], bg, p, {'from_ore': {'x': 40, 'y': 306}, 'from_water': {'x': w - 40, 'y': 306}},
                L.exits(w, ('cave_ore', 'from_den'), ('cave_water', 'from_den')), colliders=jambs('burrow', 'burrow', 330, 212, 10, 30),
                lighting={'ambient': '#857e92', 'sources': [C.glow('turq', 'turq', 8, 90, C.TURQ, .55, .25)]}, notes='No creature is placed. The web is a picture; it holds nobody.')


def water():
    w, by = 1500, 322
    cell = C.size('sub_bank_strip')[0]
    bg = C.shell(w, 'sub_tile_damp', start=-140)
    end = C.size('sub_bank_end')[0]
    bg += [C.layer('sub_stream_strip', -20, 246, repeat_x=True), C.decal('sub_water_pond_static', 190, 326), C.decal('sub_decal_bedrock', 420, 300), C.decal('sub_decal_scree', 760, 338),
           C.decal('sub_bank_end', 560, by), C.layer('sub_bank_strip', 560 + end - 1, by - 2, repeat_x=True, to_x=r2(560 + end + 3 * cell - 2))]
    p = [D('bank_curve', 'bank_curved', 1210, 318), D('bank_line', 'bank_straight', 1410, 334),
         D('st_a', 'stepstone_a', 1150, 300), D('st_b', 'stepstone_b', 1176, 296), D('st_c', 'stepstone_c', 1208, 291), D('st_d', 'stepstone_d', 1240, 285),
         S('blue', 'crystal_blue_luminous', 1390, 270), S('boulders', 'boulder_cluster', 460, 268), S('mites', 'stalagmite_low', 980, 268),
         C.hang('h_curtain', 'sub_ceiling_curtain', 250), C.hang('h_triple', 'sub_ceiling_triple', 620), C.hang('h_stal', 'sub_ceiling_stalactite', 1120)]
    cols = [{'id': 'pond_water', 'x': 206, 'y': 266, 'w': 104, 'd': 46, 'h': 200, 'notes': 'authored water region: the picture itself never blocks'},
            {'id': 'stream_water', 'x': 0, 'y': 190, 'w': w, 'd': 50, 'h': 200, 'notes': 'authored water region'}]
    return room('cave_water', 'Subterranean test: water chamber', w, [4, 0], bg, p, {'from_den': {'x': 40, 'y': 320}, 'from_deep': {'x': w - 40, 'y': 306}},
                L.exits(w, ('cave_den', 'from_water'), ('cave_deep', 'from_water')), colliders=cols, lighting={'ambient': '#8f93a0', 'sources': [C.glow('blue', 'blue', 18, 130, C.BLUE, .6, .35)]},
                notes=f'Static pictures; banks and stones are loose pieces for a later water surface ({r2(cell)} px per bank).')


def deep():
    w = 2000
    bg = C.shell(w, 'sub_tile_bedrock', wall=False, mid=True, ceiling=.75) + [C.decal('sub_decal_wall_rubble', 150, 208), C.decal('sub_decal_wall_rubble', 520, 208), C.decal('sub_decal_scree', 900, 208), C.decal('sub_decal_wall_rubble', 1350, 208),
                                                                              C.decal('sub_decal_scree', 1700, 208), C.decal('sub_decal_bedrock', 700, 300)]
    p = [S('col_a', 'column_buttress', 420, 212), S('col_b', 'column_narrow', 980, 210), S('col_c', 'column_double', 1560, 212), S('mite_a', 'stalagmite_triple', 640, 214), S('mite_b', 'stalagmite_single', 1230, 216),
         S('quartz', 'crystal_quartz', 800, 218), S('blue', 'crystal_blue_luminous', 1360, 222), S('fungi', 'fungi_shelf', 1060, 216), S('mound', 'cavein_mound', 1800, 216),
         D('fg_left', 'fg_left', 30, 374), D('fg_right', 'fg_right', w - 30, 374), D('fg_ridge', 'fg_ridge', 560, 376), D('fg_boulder', 'fg_boulder', 1180, 384), D('fg_column', 'fg_column', 220, 203),
         D('fg_ceiling', 'fg_ceiling', 1480, 372, elev=306)]
    return room('cave_deep', 'Subterranean test: deep cavern', w, [4, 1], bg, p, {'from_water': {'x': 60, 'y': 306}, 'from_mine': {'x': w - 60, 'y': 306}},
                L.exits(w, ('cave_water', 'from_deep'), ('cave_mine', 'from_deep')),
                lighting={'ambient': '#8e8c9c', 'sources': [C.glow('blue', 'blue', 18, 150, C.BLUE, .6, .35)]}, notes='No wall: three parallax layers. Foreground pieces never collide. fg_column stands at the back: its flat top has to meet the ceiling.')


def build():
    return {'format': 'shadows2d.level/1', 'id': 'test_subterranean', 'title': 'Test: Subterranean kit', 'order': 'test',
            'summary': 'Subterranean EDK v1: scale and state pairs, natural cave, ore cavern, abandoned mine, creature den, water chamber, deep cavern.',
            'goal': 'Walk the seven cave rooms.',
            'player': {'party': ['evan'], 'start_room': 'cave_scale', 'start_spawn': 'start', 'disabled': ['attack', 'board', 'powers']},
            'rooms': [scale_room(), natural(), ore(), mine(), den(), water(), deep()],
            'notes': 'Generated by tools/layout_subterranean.py. Test content only: no story, items or progression (one local test flag).'}


if __name__ == '__main__':
    level = build()
    for r in level['rooms']:
        for q in r['props']:
            if q.get('states') == []:
                del q['states']
    used = {w for w in json.dumps(level).split('"') if w.startswith('sub_')}
    missing = sorted(s for s in used if s not in C.KIT)
    if missing:
        raise SystemExit(f'unknown kit frames: {missing}')
    OUT.mkdir(parents=True, exist_ok=True)
    from generated_guard import Guard
    G = Guard(__file__)
    G.write(OUT / 'test_subterranean.level.json', level, indent=1)
    G.finish()
    print(f"test_subterranean: {len(level['rooms'])} rooms, {sum(len(r['props']) for r in level['rooms'])} props; kit pieces not placed: {sorted(k for k in C.KIT if k not in used)}")
