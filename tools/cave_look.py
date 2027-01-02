#!/usr/bin/env python3
"""How a cave is put together from the Subterranean EDK, once, for the demonstration level and for the campaign's caves.

    shell()      back to front: rock further back (or far caverns), the wall, the ceiling, the floor tile
    dress()      the look of one campaign cave: background, scenery, lighting; decoration only, nothing in it is solid, so nothing that should be
                 (rocks, track, water) may stand below the walk line (y 242)
    python tools/cave_look.py apply            # the two hand-owned Alainne rooms; act2_e2_ostet/e2_cave is written by tools/layout_act2_campaign.py
    python tools/cave_look.py check            # what would change

Coordinates are JSON px (1 = 1.4667 logical px); pos.y of a background piece is its bottom edge. Record: design/levels/subterranean_edk/INTEGRATION.md.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = 1.4667
KIT = {}
for _p in sorted((ROOT / 'art/atlases/prototype').glob('sub_*_kit.json')):
    KIT.update(json.loads(_p.read_text())['frames'])
NOTE = 'Subterranean EDK'


def r2(v):
    return round(v, 2)


def size(f):
    return KIT[f]['w'] / K, KIT[f]['h'] / K


def layer(f, x, y, parallax=None, alpha=None, **k):
    """A background entry; parallax: share of the camera's movement it makes (1 = fixed to the room)."""
    b = {'sprite': f, 'pos': {'x': r2(x), 'y': r2(y)}, **k}
    if parallax is not None and parallax != 1:
        b['motion'] = {'id': f"px_{f.removeprefix('sub_backdrop_')}_{int(y)}", 'travel_factor': 0, 'camera_factor': r2(1 - parallax), 'repeat_x': True}
        if alpha is not None:
            b['motion']['alpha'] = alpha          # over the dark panel: further back, less light
        b.pop('repeat_x', None)
    return b


def shell(w, tile='sub_tile_dust', wall=True, ends=(False, False), ceiling=.9, start=0):
    """wall: the cave wall along the whole back; above its ledge the same rock goes on, further back and darker, up behind the ceiling, so no bare
    backdrop shows between the two (author, 2027-01-01). False: an open cavern, far layers up to the ceiling. ends: the painted wall ends left / right."""
    bg = [{'placeholder': {'kind': 'panel', 'color': '#1b1a20' if wall else '#20232d'}, 'pos': {'x': 0, 'y': 196}, 'size': {'w': w, 'h': 196}, 'notes': 'behind everything; covered by rock'}]
    if wall:
        bg.append(layer('sub_wall_strip', start - 150, 128, .94, alpha=.55))
        if any(ends):
            bg.append(layer('sub_wall_strip', start - 260, 197, .97, alpha=.7))
    else:
        far = [layer('sub_wall_strip', -150, 128, .15, alpha=.4), layer('sub_wall_strip', -420, 197, .2, alpha=.5)]
        for q in far:
            q['motion']['tint'] = {'amount': .45}         # the colour of distance, as on the painted far strip
        bg += [*far, layer('sub_backdrop_far', 0, 196, .3), layer('sub_backdrop_mid', 0, 197, .6)]
    if wall:
        L, R = (size('sub_wall_left_join')[0] if ends[0] else 0), (size('sub_wall_right_join')[0] if ends[1] else 0)
        bg.append(layer('sub_wall_strip', start + (L - 60 if L else 0), 197, repeat_x=True, **({'to_x': r2(w - R + 60)} if R else {})))
        if L:
            bg.append(layer('sub_wall_left_join', 0, 197))
        if R:
            bg.append(layer('sub_wall_right_join', w - R, 197))
    bg.append(layer('sub_backdrop_ceiling', 0, size('sub_backdrop_ceiling')[1], ceiling))
    bg.append({'sprite': tile, 'floor': True})
    return bg


def decal(f, x, y):
    return layer(f, x, y)


def hang(pid, f, x, top=0, **k):
    """A piece that hangs from the ceiling: drawn with the wall, never solid."""
    return {'id': pid, 'sprite': f, 'layer': 'wall', 'pos': {'x': r2(x), 'y': r2(top + size(f)[1])}, 'solid': False, **k}


def scenery(pid, f, x, y, **k):
    return {'id': pid, 'sprite': f, 'pos': {'x': r2(x), 'y': r2(y)}, 'solid': False, **k}


def glow(pid, prop, h, radius, color, intensity=.5, g=.3, **k):
    return {'id': pid, 'prop': prop, 'at': {'x': 0, 'y': 0, 'h': h}, 'radius': radius, 'color': color, 'intensity': intensity, 'falloff': 'smooth', 'glow': g, **k}


BLUE, TURQ, AMBER = '#7fd4ff', '#7fe6d6', '#ffc27a'


# --------------------------------------------------------------------------------------------- the campaign's caves (decoration only)
def e2_cave():
    """Ostet cave (Haunter of the Dark): the lair of something that spins. The fight's floor, x 286 to 936, stays open."""
    w, n = 1300, 'e2_cave_bg_'
    bg = shell(w, 'sub_tile_damp', start=-40)
    bg += [decal('sub_decal_wall_rubble', 120, 214), decal('sub_decal_scree', 560, 212), decal('sub_decal_bedrock', 700, 300), decal('sub_decal_wall_rubble', 960, 216),
           decal('sub_decal_bedrock', 1130, 328)]
    p = [scenery(n + 'mouth', 'sub_entrance_tunnel', 40, 200), hang(n + 'teeth', 'sub_ceiling_teeth', 250), hang(n + 'curtain', 'sub_ceiling_curtain', 640), hang(n + 'deep', 'sub_ceiling_deep', 905),
         hang(n + 'triple', 'sub_ceiling_triple', 1210),
         scenery(n + 'mites_a', 'sub_stalagmite_low', 170, 210), scenery(n + 'column', 'sub_column_narrow', 420, 206), scenery(n + 'boulders', 'sub_boulder_cluster', 560, 208),
         scenery(n + 'fungi_a', 'sub_fungi_turquoise', 486, 212), scenery(n + 'bones_a', 'sub_animal_bones', 720, 218), scenery(n + 'mites_b', 'sub_stalagmite_triple', 810, 207),
         scenery(n + 'web_wall', 'sub_web_barrier', 930, 200, elev=14), scenery(n + 'eggs_a', 'sub_egg_sacs', 1010, 212), scenery(n + 'burrow', 'sub_burrow', 1120, 205),
         scenery(n + 'eggs_b', 'sub_egg_sacs', 1210, 222), scenery(n + 'bones_b', 'sub_animal_bones', 1075, 234), scenery(n + 'fungi_b', 'sub_fungi_turquoise', 1265, 212),
         hang(n + 'web_top', 'sub_web_corner', 420 + 12 + size('sub_web_corner')[0] / 2, 48),
         scenery(n + 'fg_ridge', 'sub_fg_ridge', 620, 372, notes='foreground, no collision'), scenery(n + 'fg_right', 'sub_fg_right', 1262, 372, notes='foreground, no collision')]
    light = {'ambient': '#8d8799', 'sources': [
        {'id': 'daylight', 'at': {'x': 20, 'y': 260, 'h': 50}, 'radius': 190, 'color': '#c9d6e6', 'intensity': .6, 'falloff': 'smooth', 'glow': 0},
        glow('fungi_a', n + 'fungi_a', 8, 75, TURQ, .5, .22), glow('fungi_b', n + 'fungi_b', 8, 80, TURQ, .5, .22),
        {'id': 'lair', 'at': {'x': 860, 'y': 280, 'h': 40}, 'radius': 230, 'color': '#b9a9c4', 'intensity': .28, 'falloff': 'smooth', 'glow': 0}],
        'notes': 'DRAFT: day from the mouth, the glow of ordinary fungi, a faint pool so the fight stays readable'}
    return {'style': {'d': 'kit', 'grid': [0, 0]}, 'background': bg, 'background_motion': {'speed': 0, 'in_dialogue': 'move', 'notes': 'parallax only (camera_factor)'}, 'lighting': light}, p


def a1_cave():
    """Alainne's cave (the thing that is not what they think): dry, old, quiet; a nest at the far end, no web and no teeth in the way."""
    w, n = 1100, 'a1_cave_bg_'
    bg = shell(w, 'sub_tile_dust', start=-170)
    bg += [decal('sub_decal_scree', 110, 212), decal('sub_decal_bedrock', 400, 334), decal('sub_decal_wall_rubble', 590, 214), decal('sub_decal_bedrock', 800, 300)]
    p = [scenery(n + 'mouth', 'sub_entrance_tunnel', 40, 200), hang(n + 'shallow', 'sub_ceiling_shallow', 300), hang(n + 'stal', 'sub_ceiling_stalactite', 560), hang(n + 'curtain', 'sub_ceiling_curtain', 760),
         scenery(n + 'mites', 'sub_stalagmite_triple', 180, 208), scenery(n + 'quartz', 'sub_crystal_quartz', 352, 209), scenery(n + 'column', 'sub_column_double', 520, 205),
         scenery(n + 'calcite', 'sub_crystal_calcite', 620, 210), scenery(n + 'fungi_a', 'sub_fungi_gold', 455, 213), scenery(n + 'geode', 'sub_crystal_amethyst_geode', 850, 211),
         scenery(n + 'nest', 'sub_nest', 985, 226), scenery(n + 'bones', 'sub_animal_bones', 925, 216), scenery(n + 'boulder', 'sub_boulder_single', 1050, 208),
         scenery(n + 'fungi_b', 'sub_fungi_gold', 1010, 207), scenery(n + 'blue', 'sub_crystal_blue_luminous', 742, 207),
         scenery(n + 'fg_boulder', 'sub_fg_boulder', 880, 378, notes='foreground, no collision'), scenery(n + 'fg_right', 'sub_fg_right', 1066, 372, notes='foreground, no collision')]
    light = {'ambient': '#99918f', 'sources': [
        {'id': 'daylight', 'at': {'x': 20, 'y': 260, 'h': 50}, 'radius': 210, 'color': '#dfe3e0', 'intensity': .6, 'falloff': 'smooth', 'glow': 0},
        glow('blue', n + 'blue', 18, 105, BLUE, .5, .3), glow('fungi_a', n + 'fungi_a', 9, 60, AMBER, .4, .2), glow('fungi_b', n + 'fungi_b', 9, 75, AMBER, .4, .2)],
        'notes': 'DRAFT: day from the mouth; crystal and fungi glow by themselves (ordinary, not the Beyond)'}
    return {'style': {'d': 'kit', 'grid': [3, 1]}, 'background': bg, 'background_motion': {'speed': 0, 'in_dialogue': 'move', 'notes': 'parallax only (camera_factor)'}, 'lighting': light}, p


def a1_orepath(room):
    """The ore road keeps its forest; what is added says where the ore comes from: the mine's mouth, track, tools, a little ore."""
    n = 'a1_orepath_bg_'
    bg = [b for b in room['background'] if not str(b.get('notes', '')).startswith(NOTE)]
    bg += [layer('sub_decal_scree', 1030, 226, notes=NOTE + ': scree before the mine'), layer('sub_rail_strip', 1075, 243, repeat_x=True, notes=NOTE + ': track out of the mine')]
    p = [scenery(n + 'mine_mouth', 'sub_entrance_chamber', 1190, 214), scenery(n + 'mine_timber', 'sub_support_square', 1192, 219), scenery(n + 'mine_ore_a', 'sub_ore_iron_full', 1085, 216),
         scenery(n + 'mine_boulders', 'sub_boulder_cluster', 1282, 224), scenery(n + 'mine_cart', 'sub_cart_loaded', 1130, 239.5), scenery(n + 'mine_barrow', 'sub_wheelbarrow', 1020, 236),
         scenery(n + 'mine_pick', 'sub_tool_pickaxe', 1062, 232)]
    return bg, p


OREBOX = {'a1_q4_ore': 'sub_ore_sort_box'}         # the quest's "ore crates" had no picture


def dress(level, room):
    """Look and scenery of one of the three rooms, in place. People, triggers, fights, exits, spawns and story props are left as they are."""
    rid = room['id']
    if rid == 'a1_orepath':
        bg, p = a1_orepath(room)
        room['background'] = bg
        drop = {'wld_water_pond_edge', 'wld_water_lily_pads'}          # the pond lay where the mine opens now; it was a picture without water or collision
        room['background'] = [b for b in room['background'] if b.get('sprite') not in drop]
        gone = {'a1_orepath_bg_tree_fir_back', 'a1_orepath_bg_grass_b'}
        names = {q['id'] for q in p}
        room['props'] = [q for q in room['props'] if q['id'] not in gone | names]
        at = next((i for i, q in enumerate(room['props']) if '_bg_' not in q['id']), len(room['props']))
        room['props'][at:at] = p
        for q in room['props']:
            if q['id'] in OREBOX:
                q['sprite'] = OREBOX[q['id']]
                q.pop('placeholder_box', None), q.pop('label', None)
        room['notes'] = 'Alainne ore road. Scenery: test_wilderness:wild_clearing, with the mine from the Subterranean EDK (tools/cave_look.py).'
        return room
    look, p = {'e2_cave': e2_cave, 'a1_cave': a1_cave}[rid]()
    keep = [q for q in room['props'] if '_bg_' not in q['id']]
    for k, v in look.items():
        room[k] = v
    room['props'] = p + keep
    if rid == 'a1_cave':
        room['notes'] = 'Alainne cave. Scenery: Subterranean EDK (tools/cave_look.py), decoration only.'
    return room


def apply(write):
    p = ROOT / 'content/levels/act2_a1_alainne/act2_a1_alainne.level.json'
    raw = p.read_text(encoding='utf-8')
    J = json.loads(raw)
    for i, r in enumerate(J['rooms']):
        if r['id'] in ('a1_cave', 'a1_orepath'):
            J['rooms'][i] = dress('act2_a1_alainne', r)
    old = json.loads(raw)
    print('changed rooms:', [a['id'] for a, b in zip(J['rooms'], old['rooms']) if a != b])
    if write and J != old:
        ind = next((n for n in (None, 1, 2) if json.dumps(old, indent=n, ensure_ascii=False) + '\n' == raw), 1)
        p.write_text(json.dumps(J, indent=ind, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    if sys.argv[1:] in (['apply'], ['check']):
        apply(sys.argv[1] == 'apply')
    else:
        print(__doc__)
