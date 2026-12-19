#!/usr/bin/env python3
"""Validation level for the Imperial Settlement Kit v1, Veraken's approved art and the pilot civilians (test_settlement; title
menu "Settlement kit and Veraken"). Disposable development rooms: no story, dialogue, items or progression.

  set_scale     Evan, Veraken and civilians beside doors, furniture and street props on one ground line; door/shutter pairs
                (one test flag) checked for alignment; wall pieces hung by their mount anchor.
  set_ostet     Ostet village: homes, fences, well, garden, laundry, farm tools, eight pilots.
  set_rural     Ostet outskirts: the six rural homes (IMP_01) with farm props.
  set_calais    Calais market: shops, stalls with goods, fountain, signs and lanterns, nine pilots.
  set_ardenne   Ardenne checkpoint: stone wall and gate, boom gate, guard posts, war damage, eleven pilots.
  set_interiors zoom 2: tavern, home, smithy and mage guild furniture.
  set_veraken   every Veraken animation family, hooded look, paired poses with Evan and Alex, and the Chain FX pieces.

Uses the helpers of tools/layout_imperial.py (coordinates are JSON px, sizes logical px). Writes through generated_guard.
Record: design/levels/imperial_settlement/INTEGRATION.md.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import layout_imperial as L  # noqa: E402

KIT, K, r2, prop, light, exits = L.KIT, L.K, L.r2, L.prop, L.light, L.exits
KIT.update(json.loads((ROOT / 'art/atlases/prototype/veraken_chain_fx.json').read_text())['frames'])
OUT = ROOT / 'content/levels/test_settlement'
FLAG = 'test_settlement_open'
CIV = json.loads((ROOT / 'design/levels/imperial_settlement/civilians.json').read_text())['npcs']
META = json.loads((ROOT / 'art/atlases/prototype/atlas_meta.json').read_text())


def S(pid, name, x, y, **kw):
    return prop(pid, 'imp_set_' + name, x, y, **kw)


def wall(pid, name, x, bottom, **kw):
    """Wall piece: pos.y = its bottom edge on the wall (layer wall, never solid)."""
    return {'id': pid, 'sprite': 'imp_set_' + name, 'layer': 'wall', 'pos': {'x': r2(x), 'y': r2(bottom)}, 'solid': False, **kw}


def top(pid, name, of, dx=0, inset=5):
    return {'id': pid, 'sprite': 'imp_set_' + name, 'pos': {'x': 0, 'y': 0}, 'solid': False, 'on_top': {'of': of, 'x': dx, 'inset': inset}}


def npc(nid, ch, x, y, anim='idle', facing='right', name=None):
    return {'id': nid, 'character': ch, 'name': name or 'Villager', 'pos': {'x': r2(x), 'y': r2(y)}, 'facing': facing, 'anim': anim}


def crowd(place, spots):
    ids = [i for i, c in CIV.items() if c['place'] == place]
    assert len(ids) == len(spots), (place, len(ids), len(spots))
    return [npc('npc_' + i, i, x, y, facing=f) for i, (x, y, f) in zip(ids, spots)]


def room(rid, name, W, grid, bg, props, spawns, ex, **kw):
    for q in props:                               # tabletop pieces take their furniture's position
        if 'on_top' in q:
            b = next(p for p in props if p['id'] == q['on_top']['of'])
            q['pos'] = {'x': r2(b['pos']['x'] + q['on_top']['x']), 'y': b['pos']['y']}
    return L.room(rid, name, W, grid, bg, props, spawns, ex, **kw)


def outdoors(v, ground, trail='wld_decal_trail_dirt'):
    return L.sky_and_parallax(v) + [{'sprite': ground, 'floor': True}, {'sprite': trail, 'pos': {'x': 0, 'y': 306}, 'repeat_x': True}]


def indoors(W, wall_c, stripe, floor_c):
    return [{'placeholder': {'kind': 'panel', 'color': wall_c, 'stripe': stripe}, 'pos': {'x': 0, 'y': 196}, 'size': {'w': W, 'h': 196}, 'notes': 'placeholder wall'},
            {'placeholder': {'kind': 'floor', 'color': floor_c}, 'notes': 'placeholder floor'}]


def scale_room():
    W, y = 1500, 250
    p = [wall('door', 'timber_door_closed', 150, 198, states=[{'if': {'flag': FLAG}, 'sprite': 'imp_set_timber_door_open'}]),
         wall('shutters', 'shutters_closed', 220, 176, states=[{'if': {'flag': FLAG}, 'sprite': 'imp_set_shutters_open'}]),
         wall('ornate', 'ornate_door', 300, 198), wall('gothic', 'gothic_window', 370, 180), wall('flower_window', 'flower_window', 430, 176),
         wall('tile_awning', 'tile_awning', 520, 150), wall('cloth_awning', 'cloth_awning', 600, 150), wall('balcony', 'balcony', 690, 130),
         wall('sign_t', 'tavern_sign', 760, 140), wall('sign_s', 'smith_sign', 800, 140), wall('sign_a', 'apothecary_sign', 840, 140),
         wall('lantern', 'wall_lantern', 880, 140), wall('lamp', 'enchanted_wall_lamp', 915, 140), wall('shelf', 'bottle_shelf', 970, 150),
         wall('broken_door', 'broken_door', 1310, 198), wall('broken_window', 'broken_window', 1385, 176), wall('broken_sign', 'broken_hanging_sign', 1445, 170)]
    x = 240
    for n in ('wood_bench', 'stone_bench', 'mounting_block', 'hitching_post', 'trestle_table', 'produce_rack', 'direction_signpost', 'street_lantern', 'noticeboard',
              'open_well', 'stone_stairs', 'timber_stairs', 'entry_porch', 'warded_arch', 'covered_wagon'):
        w = L.size('imp_set_' + n)[0]
        x += w / 2
        p.append(S('s_' + n, n, x, y))
        x += w / 2 + 12
    n = [npc('v_idle', 'veraken', 100, 300, name='Veraken'), npc('v_hood', 'veraken_hood', 130, 300, name='Veraken'),
         npc('c_adult', 'civ_ostet_01', 160, 300), npc('c_woman', 'civ_ostet_05', 190, 300), npc('c_stocky', 'civ_ostet_07', 225, 300), npc('c_child', 'civ_ostet_08', 258, 300)]
    trig = [{'id': 'pair_open', 'area': {'x': 130, 'y': 200, 'w': 40, 'h': 20}, 'on': 'interact', 'if': {'not_flag': FLAG}, 'label': 'Open', 'effects': [{'set_flag': FLAG}]},
            {'id': 'pair_close', 'area': {'x': 130, 'y': 200, 'w': 40, 'h': 20}, 'on': 'interact', 'if': {'flag': FLAG}, 'label': 'Close', 'effects': [{'clear_flag': FLAG}]}]
    return room('set_scale', 'Settlement test: scale and state pairs', W, [0, 0], indoors(W, '#8c8272', '#7f7565', '#6f6656'), p,
                {'start': {'x': 60, 'y': 300}, 'from_ostet': {'x': W - 40, 'y': 300}}, exits(W, right=('set_ostet', 'from_scale')), npcs=n, triggers=trig,
                notes='One ground line: Evan 68 px, Veraken 55 px, adults 61-66 px, child 48 px. The door and shutter pairs must not move when they swap.')


def ostet():
    W, b = 2100, 240
    p = [S('store', 'general_store', 250, b), S('home', 'prosperous_home', 760, b), S('apothecary', 'apothecary', 1060, b)]
    x = 1180
    for i, n in enumerate(('split_rail_fence', 'split_rail_fence', 'wooden_gate', 'split_rail_fence', 'short_fence_return')):
        w = L.size('imp_set_' + n)[0]
        p.append(S(f'fence_{i}', n, x + w / 2, 232))
        x += w - 4
    p += [S('well', 'roofed_well', 560, 262), S('garden', 'kitchen_garden', 1240, 268), S('hives', 'beehives', 1330, 262), S('trellis', 'flower_trellis', 450, 236),
          S('laundry', 'laundry_line', 1420, 262), S('station', 'laundry_station', 1480, 272), S('hay', 'hay_cart', 1640, 262), S('plough', 'plough', 1730, 270),
          S('harrow', 'harrow', 1800, 274), S('mill', 'grain_mill', 1870, 258), S('scythes', 'scythe_rack', 1950, 256), S('trough', 'wooden_trough', 1560, 284),
          S('bench', 'wood_bench', 480, 262), S('clutter', 'doorstep_clutter', 380, 254), S('sign', 'direction_signpost', 60, 262), S('shrine', 'healing_shrine', 2040, 250)]
    n = crowd('ostet', [(330, 285, 'right'), (620, 290, 'left'), (760, 296, 'right'), (930, 284, 'left'), (1280, 296, 'right'), (1450, 300, 'left'), (1690, 300, 'left'), (430, 300, 'right')])
    return room('set_ostet', 'Settlement test: Ostet village', W, [1, 0], outdoors('a', 'wld_ground_grass'), p,
                {'from_scale': {'x': 40, 'y': 320}, 'from_rural': {'x': W - 40, 'y': 320}}, exits(W, ('set_scale', 'from_ostet'), ('set_rural', 'from_ostet')), npcs=n,
                lighting={'ambient': '#f0e8da'}, notes='Pre-alpha block-out of Ostet from modular pieces (handoff direction); not a final village layout.')


def rural():
    W, b = 2000, 240
    p = [S('cottage', 'thatched_cottage', 220, b), S('farmhouse', 'stone_farmhouse', 530, b), S('woodshed', 'cottage_woodshed', 840, b),
         S('weathered', 'weathered_dwelling', 1130, b), S('timber', 'timber_family_home', 1450, b), S('village', 'two_story_village_home', 1780, b),
         S('hay', 'hay_cart', 380, 280), S('well', 'open_well', 690, 268), S('laundry', 'laundry_line', 985, 262), S('garden', 'kitchen_garden', 1290, 270),
         S('hives', 'beehives', 1610, 266), S('trough', 'wooden_trough', 60, 274)]
    return room('set_rural', 'Settlement test: Ostet outskirts, rural homes', W, [6, 0], outdoors('a', 'wld_ground_grass'), p,
                {'from_ostet': {'x': 40, 'y': 320}, 'from_calais': {'x': W - 40, 'y': 320}}, exits(W, ('set_ostet', 'from_rural'), ('set_calais', 'from_rural')),
                lighting={'ambient': '#f0e8da'}, notes='The six IMP_01 homes (approved 2026-12-19) beside farm props; block-out only.')


def calais():
    W, b = 2200, 240
    p = [S('bakery', 'bakery', 230, b), S('tailor', 'tailor', 600, b), S('inn', 'inn', 1000, b), S('home', 'prosperous_home', 1980, b),
         S('stall_a', 'striped_stall', 1240, 250), S('stall_b', 'tan_shop_booth', 1360, 250), S('stall_c', 'textile_stall', 1490, 250), S('rack', 'produce_rack', 1590, 256),
         S('vendor', 'vendor_cart', 1680, 262), S('fountain', 'town_fountain', 800, 292), S('table_a', 'trestle_table', 420, 274), S('table_b', 'trestle_table', 1300, 310),
         top('bread', 'bread_group', 'table_a'), top('pots', 'pottery_group', 'table_b'), S('produce', 'produce_group', 1620, 300), S('fish', 'fish_group', 1440, 306),
         S('cloth', 'textile_group', 1540, 300), S('herbs', 'herb_group', 1390, 300), S('lantern_a', 'street_lantern', 400, 250), S('lantern_b', 'crystal_street_lamp', 1180, 256),
         S('notice', 'noticeboard', 1780, 250), S('wagon', 'freight_wagon', 1840, 300), S('barrels', 'barrel_cart', 120, 300), S('pallet', 'cargo_pallet', 1760, 312),
         S('stone_bench', 'stone_bench', 900, 270), S('fountain_w', 'wall_fountain', 1830, 240), S('fountain_e', 'enchanted_fountain', 60, 256), S('lectern', 'civic_lectern', 2140, 262)]
    n = crowd('calais', [(330, 284, 'left'), (470, 290, 'left'), (680, 300, 'right'), (1270, 280, 'left'), (960, 300, 'left'), (1130, 296, 'right'), (1500, 284, 'left'), (1660, 320, 'left'), (720, 318, 'right')])
    return room('set_calais', 'Settlement test: Calais market', W, [2, 0], outdoors('a', 'wld_ground_packed_dirt', 'wld_decal_trail_mud'), p,
                {'from_rural': {'x': 40, 'y': 320}, 'from_ardenne': {'x': W - 40, 'y': 320}}, exits(W, ('set_rural', 'from_calais'), ('set_ardenne', 'from_calais')), npcs=n,
                lighting={'ambient': '#f2eadb', 'sources': [light('l_a', 'lantern_a', 58, 46, intensity=.5), light('l_b', 'lantern_b', 62, 46, color='#a9d8ff', intensity=.45)]},
                notes='Pre-alpha market block-out: stalls, goods (grouped displays), fountain, street lights.')


def ardenne():
    W = 2200
    p, x = [], 60
    for i, n in enumerate(('stone_corner_pillar', 'low_stone_wall', 'low_stone_wall', 'low_stone_wall', 'double_gate', 'low_stone_wall', 'low_stone_wall', 'collapsed_wall', 'ruined_stone_boundary')):
        w = L.size('imp_set_' + n)[0]
        p.append(S(f'wall_{i}', n, x + w / 2, 226))
        x += w - 3
    p += [S('boom', 'boom_gate_closed', 760, 268), S('sentry', 'sentry_shelter', 690, 252), S('desk', 'checkpoint_desk', 860, 250), S('rack', 'weapon_rack', 960, 250),
          S('barricade', 'barricade', 640, 300), S('standard', 'freestanding_standard', 1030, 252), S('entrance', 'ruined_entrance', 1200, 236), S('r_well', 'ruined_well', 1330, 256),
          S('shelter', 'collapsed_shelter', 1470, 244), S('torn', 'torn_stall', 1620, 250), S('wreck', 'wrecked_cart', 1730, 276), S('burned', 'burned_fence', 1830, 240),
          S('gate_b', 'broken_double_gate', 1930, 240), S('wagon', 'covered_wagon', 2060, 256), S('handcart', 'handcart', 560, 290), S('luggage', 'travel_luggage', 500, 300),
          S('pallet', 'cargo_pallet', 420, 306), S('trough', 'horse_head_trough', 180, 256)]
    n = crowd('ardenne', [(240, 296, 'right'), (380, 280, 'right'), (460, 284, 'right'), (530, 320, 'right'), (600, 270, 'right'), (1120, 290, 'left'), (1270, 300, 'left'), (1400, 296, 'left'),
                          (1560, 300, 'right'), (1290, 318, 'left'), (1425, 318, 'right')])
    return room('set_ardenne', 'Settlement test: Ardenne checkpoint and ruins', W, [3, 0], outdoors('b', 'wld_ground_gravel'), p,
                {'from_calais': {'x': 40, 'y': 320}, 'from_interiors': {'x': W - 40, 'y': 320}}, exits(W, ('set_calais', 'from_ardenne'), ('set_interiors', 'from_ardenne')), npcs=n,
                lighting={'ambient': '#d6d2ce'}, notes='Guard checkpoint and ordinary war damage. Only the closed boom gate exists as art, so it does not open.')


def interiors():
    W = 1500
    p = [S('hearth', 'tavern_hearth', 90, 214), S('counter', 'serving_counter', 190, 232), S('taps', 'tap_barrel_rack', 270, 214), wall('shelf', 'bottle_shelf', 190, 166),
         S('dining', 'dining_table', 130, 300), S('bench', 'bench_chair_group', 220, 310), wall('window_a', 'gothic_window', 335, 178),
         S('bed', 'bed', 430, 250), S('wardrobe', 'wardrobe', 510, 212), S('wash', 'washstand', 570, 214), S('cupboard', 'kitchen_cupboard', 630, 212),
         S('cook', 'cooking_hearth', 710, 214), S('wheel', 'spinning_wheel', 640, 290), wall('window_b', 'shutters_open', 455, 170),
         S('forge', 'forge', 830, 220), S('anvil', 'anvil', 890, 280), S('bellows', 'bellows', 820, 284), S('grind', 'grindstone', 950, 300), S('workbench', 'workbench', 930, 226),
         S('tools', 'tool_rack', 1000, 212), S('alchemy', 'alchemy_station', 1120, 216), S('enchant', 'enchantment_desk', 1210, 224), S('lectern', 'scholarly_lectern', 1160, 300),
         S('books', 'bookcase', 1290, 212), S('ritual', 'ritual_table', 1250, 306), S('sphere', 'armillary_sphere', 1350, 230), S('marker', 'guild_marker', 1420, 226)]
    return room('set_interiors', 'Settlement test: tavern, home, smithy, mage guild', W, [4, 0], indoors(W, '#4a3a2c', '#3a2d22', '#6b5136'), p,
                {'from_ardenne': {'x': 40, 'y': 330}, 'from_veraken': {'x': W - 40, 'y': 330}}, exits(W, ('set_ardenne', 'from_interiors'), ('set_veraken', 'from_interiors')),
                camera={'mode': 'follow', 'zoom': 2, 'outside_fill': '#0d0c10', 'notes': 'interior zoom 2'},
                lighting={'ambient': '#94887f', 'sources': [light('l_hearth', 'hearth', 14, 70), light('l_cook', 'cook', 14, 70), light('l_forge', 'forge', 26, 70),
                                                            light('l_enchant', 'enchant', 34, 50, color='#8fd0ff', intensity=.5)]},
                notes='Furniture of four interiors side by side; placeholder walls and floor.')


def veraken():
    W = 1900
    A = META['veraken_cast']['chars']['veraken']['anims']
    show = ['idle', 'walk', 'run', 'sneak', 'talk', 'pickup', 'reach', 'cast', 'barrier', 'hit', 'jump', 'roll', 'climb_side', 'climb_rear', 'exhaust', 'exhaust_recover',
            'scout_peek', 'scout_alert', 'camp_sit', 'camp_eat', 'camp_laugh', 'camp_sleep']
    assert all(a in A for a in show)
    n = [npc('v_' + a, 'veraken', 70 + 78 * i, 236, a, name='Veraken') for i, a in enumerate(show)]
    H = META['veraken_hood_cast']['chars']['veraken_hood']['anims']
    n += [npc('h_' + a, 'veraken_hood', 70 + 70 * i, 290, a, name='Veraken') for i, a in enumerate(H)]
    x = 760
    for c in ('pair_evan_veraken', 'pair_evan_veraken_drawing', 'pair_alex_veraken'):
        for a in list(META['veraken_pairs']['chars'][c]['anims'])[:6][::2]:
            n.append(npc(f'{c}_{a}', c, x, 296, a, name='Pair'))
            x += 120
    p = [{'id': 'fx_' + k, 'sprite': 'veraken_fx_' + k, 'pos': {'x': 560 + 70 * i, 'y': 338}, 'elev': 6, 'solid': False, 'notes': 'Chain FX piece: presentation only'}
         for i, k in enumerate(('links', 'projectile', 'lash', 'binding_loop', 'shield_ring', 'fragments'))]
    return room('set_veraken', 'Settlement test: Veraken animation families', W, [5, 0], indoors(W, '#575c66', '#4f545e', '#474b54'), p,
                {'from_interiors': {'x': 30, 'y': 325}}, exits(W, ('set_interiors', 'from_veraken')), npcs=n,
                notes='Back row: hood down; middle: hood up, then paired poses with Evan and Alex; front: Chain FX. Not gameplay.')


level = {'format': 'shadows2d.level/1', 'id': 'test_settlement', 'title': 'Test: Settlement kit and Veraken', 'order': 'test',
         'summary': 'Imperial Settlement Kit v1, Veraken approved art and pilot civilians: scale, state pairs, three settlement block-outs, interiors and all Veraken animation families.',
         'goal': 'Walk the seven settlement validation rooms.',
         'player': {'party': ['evan'], 'start_room': 'set_scale', 'start_spawn': 'start', 'disabled': ['attack', 'board', 'powers']},
         'rooms': [scale_room(), ostet(), rural(), calais(), ardenne(), interiors(), veraken()],
         'notes': 'Generated by tools/layout_settlement.py. Test content only: no story, items or progression (one local test flag).'}

if __name__ == '__main__':
    used = {q['sprite'] for r in level['rooms'] for q in r['props']} | {b['sprite'] for r in level['rooms'] for b in r['background'] if 'sprite' in b}
    missing = sorted(s for s in used if s not in KIT)
    if missing:
        raise SystemExit(f'unknown kit frames: {missing}')
    unused = sorted(k for k in KIT if k.startswith('imp_set_') and k not in used and not k.endswith('_open'))
    OUT.mkdir(parents=True, exist_ok=True)
    from generated_guard import Guard
    G = Guard(__file__)
    G.write(OUT / 'test_settlement.level.json', level, indent=1)
    G.finish()
    print(f"test_settlement: {len(level['rooms'])} rooms, {sum(len(r['props']) for r in level['rooms'])} props, {sum(len(r.get('npcs', [])) for r in level['rooms'])} npcs; kit pieces not placed: {unused}")
