#!/usr/bin/env python3
"""Imperial EDK (EDK-02) validation level (test_imperial; title menu "Test: Imperial kit"). Disposable development rooms:
no story, flags, items, NPC dialogue or progression. Rooms, chained by edge exits:

  imp_scale        scale validation: Evan beside small / medium / large props on one ground line, tabletop items placed
                   with on_top, a lit campfire (flame + smoke + embers as separate components), seat and bed props.
  imp_ostet_camp   Evan's second camp near Ostet: patched tents of different sizes, communal cooking, laundry, belongings,
                   a small chain shrine, an improvised treatment corner; wilderness backdrop + far refugee clusters (ENC-17A).
  imp_refugee_road Sophetia's refugee journey: covered wagons, emergency shelters, treatment station, roadside cooking,
                   salvaged shelters; midground family camp clusters.
  imp_garrison     Imperial military encampment: modular palisade chain with a corner and a gate (open/closed collision
                   states), watchtower, uniform tents, command table, racks and training, banners, ward fixtures (ordinary
                   Imperial magick), far military clusters (ENC-17B).
  imp_tavern       Imperial town/tavern interior (zoom 2): shared furniture, food, beverages, storage and lighting outside
                   an encampment.
  imp_abandoned    abandoned roadside camp: ruined tents, overturned cart, extinguished hearth, scattered belongings, no
                   active flame.

Coordinates are JSON px (engine px = JSON x 1.4667); kit frame sizes and anchors are logical (engine) px. Writes through
tools/generated_guard.py. Record: design/levels/imperial_edk/INTEGRATION.md.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'content/levels/test_imperial'
K = 1.4667
KIT = {}
for p in sorted((ROOT / 'art/atlases/prototype').glob('imp_*_kit.json')):
    KIT.update(json.loads(p.read_text())['frames'])
for k in ('ground', 'parallax', 'trees', 'undergrowth', 'rocks', 'debris', 'trail'):
    KIT.update(json.loads((ROOT / f'art/atlases/prototype/wld_{k}_kit.json').read_text())['frames'])
ANIMS = json.loads((ROOT / 'art/atlases/prototype/imp_fx_kit.json').read_text())['anims']
GATE_FLAG = 'test_imperial_gate_open'


def r2(v):
    return round(v, 2)


def size(f):
    F = KIT[f]
    return F['w'] / K, F['h'] / K          # JSON px


def prop(pid, f, x, y, solid=None, foot=None, **kw):
    """x, y = feet (JSON). Collision comes from the kit guidance unless given: footprint (w, d) JSON px centred on x."""
    F = KIT[f]
    col = F.get('collision') or {}
    P = {'id': pid, 'sprite': f, 'pos': {'x': r2(x), 'y': r2(y)}}
    s = col.get('solid', False) if solid is None else solid
    P['solid'] = bool(s)
    if s:
        if foot is None:
            fw = col.get('footprint') or [F['w'] * .7, 10]
            foot = (fw[0] / K, max(4, fw[1] / K))
        P['footprint'] = {'x': r2(x - foot[0] / 2), 'y': r2(y - foot[1]), 'w': r2(foot[0]), 'h': r2(foot[1])}
        P['height'] = r2(min(size(f)[1], 60))
    P.update(kw)
    return P


def anchor_world(base, pid_base, x, y, name):
    """World (JSON) position of a kit anchor on a placed prop: x right from centre, elevation above the feet."""
    F = KIT[base]
    a = F['anchors'][name]
    return x + (a[0] - F['w'] / 2) / K, (F['h'] - a[1]) / K


def fixture(pid, base, x, y, kind, phase='random', front=.6):
    """A separate flame/flag component on a fixture's anchor (kit anim, random phase); returns the prop."""
    F = KIT[base]
    key = 'fx_' + kind
    note = F['notes'].split('fixtures: ')[-1]
    use = dict(s.split(' -> ') for s in note.split(', '))[key]
    ax, elev = anchor_world(base, pid, x, y, key)
    fr = ANIMS[use]['frames'][0]
    return {'id': pid, 'sprite': fr, 'anim': use, 'anim_phase': phase, 'pos': {'x': r2(ax), 'y': r2(y + front)},
            'elev': r2(elev), 'solid': False, 'notes': f'{use} on {base} anchor {key} (separate component; light is a room source)'}


def plume(base, x, y, kind, **kw):
    F = KIT[base]
    note = F['notes'].split('fixtures: ')[-1]
    preset = dict(s.split(' -> ') for s in note.split(', '))['fx_' + kind]
    ax, elev = anchor_world(base, None, x, y, 'fx_' + kind)
    # area in room JSON coords (y = floor depth of the area's bottom edge, h upward in px): a small point emitter lifted by elev
    e = {'preset': preset, 'area': {'x': r2(ax - 2), 'y': r2(y - elev), 'w': 4, 'h': 2}}
    e.update(kw)
    return e


def light(pid, at_prop, h, radius, color='#ffb15c', intensity=.75, glow=.35, sprite=None):
    """Room light bound to a prop. With the prop's sprite given, the height is its fx_fire anchor (flame height), so the
    pool and glow sit on the flame instead of a guessed offset."""
    if sprite and 'fx_fire' in (KIT[sprite].get('anchors') or {}):
        h = r2(anchor_world(sprite, None, 0, 0, 'fx_fire')[1])
    return {'id': pid, 'prop': at_prop, 'at': {'x': 0, 'y': 0, 'h': h}, 'radius': radius, 'color': color, 'intensity': intensity,
            'falloff': 'smooth', 'glow': glow}


def sky_and_parallax(v='a', use=(1, 2, 3, 4)):
    sets = ['snow_peaks', 'rocky_mountains', 'rolling_hills', 'deciduous_treeline', 'conifer_treeline', 'near_woodland']
    par = [.08, .18, .32, .50, .65, .85]
    bottoms = [122, 138, 150, 168, 192, 196]
    bg = [{'sprite': f'wld_sky_{v}', 'pos': {'x': 0, 'y': 190}, 'repeat_x': True}]
    for i in use:
        bg.append({'sprite': f'wld_px_{v}_{sets[i]}', 'pos': {'x': 0, 'y': bottoms[i]},
                   'motion': {'id': f'px_{v}_{i}', 'travel_factor': 0, 'camera_factor': r2(1 - par[i]), 'repeat_x': True}})
    return bg


def clusters(names, xs, y=192, scale=.62, haze=.32, color='#c3c9cf'):
    """ENC-17 clusters: non-interactive midground decor at the back edge, scaled down and hazed; never solid."""
    return [prop(f'cluster_{i}', n, x, y, solid=False, scale=scale, haze={'color': color, 'amount': haze},
                 notes='ENC-17 cluster: distant decor (scale + haze), no collision, not tiled') for i, (n, x) in enumerate(zip(names, xs))]


def exits(W, left=None, right=None):
    out = []
    if left:
        out.append({'id': 'to_' + left[0], 'kind': 'edge', 'area': {'x': 0, 'y': 250, 'w': 10, 'h': 70}, 'to_room': left[0], 'to_spawn': left[1]})
    if right:
        out.append({'id': 'to_' + right[0], 'kind': 'edge', 'area': {'x': W - 10, 'y': 250, 'w': 10, 'h': 70}, 'to_room': right[0], 'to_spawn': right[1]})
    return out


def room(rid, name, W, grid, bg, props, spawns, ex, **kw):
    R = {'id': rid, 'name': name, 'style': {'d': 'kit', 'grid': grid}, 'size': {'w': W, 'h': 360}, 'floor': {'top': 190, 'bottom': 345},
         'camera': {'mode': 'follow', 'zoom': 1, 'outside_fill': '#0d0c10'}, 'spawns': spawns,
         'background': bg, 'props': props, 'exits': ex,
         'notes': 'Disposable Imperial EDK validation room (tools/layout_imperial.py): no flags beyond the gate test, no items, no story.'}
    if any('motion' in b for b in bg):
        R['background_motion'] = {'speed': 0, 'in_dialogue': 'move', 'notes': 'parallax only (camera_factor)'}
    R.update(kw)
    # prop ids are unique per level: prefix with the room's short name and follow every reference
    pre = rid.replace('imp_', '') + '_'
    ren = {q['id']: pre + q['id'] for q in props}
    for q in props:
        q['id'] = ren[q['id']]
        if 'on_top' in q:
            q['on_top']['of'] = ren[q['on_top']['of']]
    for L in (R.get('lighting') or {}).get('sources', []):
        L['prop'] = ren[L['prop']]
    for c in R.get('colliders', []):
        if c.get('art') in ren:
            c['art'] = ren[c['art']]
    return R


# ------------------------------------------------------------------------------------------------------------- rooms
def scale_room():
    W = 1500
    y = 262
    row = [('drink_ceramic_cup', None), ('drink_wine_bottle', None), ('store_barrel_closed', None), ('store_crate_closed', None),
           ('furn_round_stool', None), ('furn_wooden_chair', None), ('furn_rustic_table', None), ('light_torch_post', None),
           ('tent_small_wedge', None), ('tent_family_wall', None), ('tent_round_pavilion', None),
           ('vehicle_covered_refugee_wagon', None), ('fort_palisade_straight', None), ('fort_watchtower', None)]
    props, x = [], 70
    for n, _ in row:
        f = 'imp_' + n
        w = size(f)[0]
        x += w / 2
        props.append(prop('s_' + n, f, x, y))
        x += w / 2 + 18
    # tabletop placement: items on the rustic table's top via on_top (sits on the sprite top, sorts after the table)
    tx = next(p['pos']['x'] for p in props if p['id'] == 's_furn_rustic_table')
    props.remove(next(p for p in props if p['id'] == 's_drink_ceramic_cup'))
    props.remove(next(p for p in props if p['id'] == 's_drink_wine_bottle'))
    for i, (n, dx) in enumerate((('drink_ceramic_cup', -12), ('drink_wine_bottle', -4), ('food_bread_loaf', 6), ('light_chamberstick', 16))):
        props.append({'id': 'top_' + n, 'sprite': 'imp_' + n, 'pos': {'x': r2(tx + dx), 'y': y}, 'solid': False,
                      'on_top': {'of': 's_furn_rustic_table', 'x': dx, 'inset': 6}, 'notes': 'tabletop socket test (on_top)'})
    # torch flame on the post
    tp = next(p for p in props if p['id'] == 's_light_torch_post')
    props.append(fixture('torch_flame', 'imp_light_torch_post', tp['pos']['x'], y, 'fire'))
    # front row: seats and beds (anchors in the kit; offline sheet design/levels/imperial_edk/scale_check.jpg)
    fr = 318
    for i, (n, x) in enumerate((('furn_long_bench', 120), ('furn_slatted_bench', 230), ('bed_folding_cot', 360), ('med_imperial_cot', 480),
                                ('med_treatment_table', 600), ('med_stretcher', 720), ('bed_sleeping_mat', 830))):
        props.append(prop('f_' + n, 'imp_' + n, x, fr))
    # campfire: ring + flame + smoke + embers as independent components
    props.append(prop('fire_ring', 'imp_hearth_military_fire_ring', 1000, 314))
    props.append(fixture('fire_flame', 'imp_hearth_military_fire_ring', 1000, 314, 'fire'))
    emit = [plume('imp_hearth_military_fire_ring', 1000, 314, 'smoke'), plume('imp_hearth_military_fire_ring', 1000, 314, 'embers')]
    props.append(prop('brazier', 'imp_light_standing_brazier', 1120, 312))
    props.append(fixture('brazier_flame', 'imp_light_standing_brazier', 1120, 312, 'fire'))
    props.append(prop('cauldron', 'imp_hearth_cauldron_hearth', 1260, 318))
    props.append(fixture('cauldron_fire', 'imp_hearth_cauldron_hearth', 1260, 318, 'fire'))
    emit += [plume('imp_hearth_cauldron_hearth', 1260, 318, 'steam')]
    bg = sky_and_parallax('a') + [{'sprite': 'wld_ground_grass', 'floor': True}]
    return room('imp_scale', 'Imperial test: scale validation', W, [0, 0], bg, props,
                {'start': {'x': 60, 'y': 290}, 'from_camp': {'x': W - 40, 'y': 290}}, exits(W, right=('imp_ostet_camp', 'from_scale')),
                ambient={'wind': {'x': 6}, 'emitters': emit},
                lighting={'ambient': '#d9d3c8', 'sources': [light('l_fire', 'fire_ring', 14, 70, sprite='imp_hearth_military_fire_ring'), light('l_brazier', 'brazier', 50, 50, sprite='imp_light_standing_brazier'),
                                                            light('l_torch', 's_light_torch_post', 70, 40, sprite='imp_light_torch_post'), light('l_cauldron', 'cauldron', 8, 40, sprite='imp_hearth_cauldron_hearth')]},
                notes='Scale validation: Evan (68 px) against cup 0.12 m ... watchtower 5 m; 1 m = 38.86 logical px. Seat/bed anchors are '
                      'checked with the real seated/prone frames in design/levels/imperial_edk/scale_check.jpg.')


def ostet_camp():
    W = 1700
    rnd = random.Random(2)
    p = [
        prop('tent_a', 'imp_tent_patched_ridge', 170, 222), prop('tent_b', 'imp_tent_emergency_wedge', 330, 214),
        prop('tent_c', 'imp_tent_salvaged_family', 520, 226), prop('tent_d', 'imp_tent_refugee_bell', 780, 220),
        prop('tent_e', 'imp_tent_patched_dome', 1040, 230), prop('tent_f', 'imp_tent_small_wedge_open', 1230, 216),
        prop('pavilion', 'imp_tent_asymmetric_communal', 1480, 226),
        # communal cooking
        prop('cook_rig', 'imp_kitchen_communal_cauldron_rig', 640, 282), prop('stump', 'imp_dom_chopping_stump', 560, 296),
        prop('firewood', 'imp_dom_covered_firewood_rack', 450, 260), prop('bench_a', 'imp_furn_long_bench', 700, 320),
        prop('pots', 'imp_cook_iron_cauldron', 600, 312), prop('bowls', 'imp_cook_wooden_bowls_spoons', 720, 300, solid=False),
        prop('sack', 'imp_food_grain_sack_open', 760, 286), prop('veg', 'imp_food_root_vegetable_basket', 790, 300),
        # laundry and chores
        prop('laundry', 'imp_dom_clothesline_garments', 920, 262), prop('linens', 'imp_dom_clothesline_linens', 1060, 270),
        prop('tub', 'imp_dom_wash_tub', 980, 302), prop('basket', 'imp_dom_laundry_basket', 1010, 312), prop('bucket', 'imp_dom_water_bucket', 950, 316),
        # belongings, keepsakes
        prop('bundle', 'imp_belong_cloth_bundle', 210, 262), prop('rucksack', 'imp_belong_travel_rucksack', 250, 268),
        prop('blankets', 'imp_belong_folded_blankets', 360, 250), prop('doll', 'imp_belong_rag_doll', 388, 256),
        prop('chest', 'imp_belong_personal_chest', 560, 248), prop('bedroll', 'imp_bed_military_bedroll', 300, 246),
        # small shrine
        prop('shrine', 'imp_shrine_roadside_chain_shrine', 1150, 256), prop('offering', 'imp_shrine_offering_bowl', 1182, 266),
        prop('kneeler', 'imp_shrine_prayer_kneeler', 1120, 276),
        # improvised treatment corner
        prop('cot_1', 'imp_med_refugee_pallet', 1360, 290), prop('cot_2', 'imp_med_plain_cot', 1460, 304),
        prop('satchel', 'imp_med_medical_satchel', 1405, 312, solid=False), prop('stool', 'imp_furn_folding_stool', 1530, 314),
        prop('screen', 'imp_canvas_privacy_screen', 1580, 280),
        # hearth
        prop('hearth', 'imp_hearth_twig_fire_ring', 860, 318),
    ]
    p.append(fixture('hearth_flame', 'imp_hearth_twig_fire_ring', 860, 318, 'fire'))
    p.append(fixture('rig_fire', 'imp_kitchen_communal_cauldron_rig', 640, 282, 'fire'))
    p.append(prop('pole', 'imp_canvas_ridge_support_pole', 1290, 300, solid=False))
    p.append(fixture('pole_flag', 'imp_canvas_ridge_support_pole', 1290, 300, 'flag'))
    # undergrowth from EDK-01: the camp sits in the wilderness
    for i, (n, x, y) in enumerate((('wld_shrub_rounded_shrub', 60, 246), ('wld_grass_tussock_grass', 420, 330), ('wld_under_fern_clump', 1600, 330),
                                    ('wld_tree_decid_young_broadleaf', 40, 205), ('wld_tree_mixed_scots_pine', 1660, 200))):
        p.append(prop(f'wild_{i}', n, x, y, solid=n.startswith('wld_tree')))
    p += clusters(['imp_cluster_refugee_tent', 'imp_cluster_domestic_workyard', 'imp_cluster_communal_kitchen'], [380, 900, 1400])
    emit = [plume('imp_hearth_twig_fire_ring', 860, 318, 'smoke'), plume('imp_kitchen_communal_cauldron_rig', 640, 282, 'steam')]
    bg = sky_and_parallax('a') + [{'sprite': 'wld_ground_grass', 'floor': True},
                                                {'sprite': 'wld_decal_patch_dirt', 'pos': {'x': 560, 'y': 330}},
                                                {'sprite': 'wld_decal_trail_dirt', 'pos': {'x': 0, 'y': 300}, 'repeat_x': True}]
    return room('imp_ostet_camp', "Imperial test: Evan's second camp near Ostet", W, [1, 0], bg, p,
                {'from_scale': {'x': 40, 'y': 300}, 'from_road': {'x': W - 40, 'y': 300}},
                exits(W, ('imp_scale', 'from_camp'), ('imp_refugee_road', 'from_camp')),
                ambient={'wind': {'x': 8, 'gust_every': [10, 16]}, 'emitters': emit + [{'preset': 'leaves', 'rate': .6, 'cap': 6}]},
                lighting={'ambient': '#e6dccd', 'sources': [light('l_hearth', 'hearth', 10, 60, sprite='imp_hearth_twig_fire_ring'), light('l_rig', 'cook_rig', 10, 50, intensity=.5)]},
                notes='Displaced civilians building a temporary community: patched tents of varied size, scarcity, communal cooking, '
                      'laundry, keepsakes, a small chain shrine and an improvised treatment corner.')


def refugee_road():
    W = 1600
    p = [
        prop('wagon_a', 'imp_vehicle_covered_refugee_wagon', 230, 236), prop('wagon_b', 'imp_vehicle_loaded_handcart', 390, 250),
        prop('lean_to', 'imp_shelter_furnished_lean_to', 610, 226), prop('wagon_home', 'imp_shelter_salvaged_wagon_home', 880, 224),
        prop('treat_tent', 'imp_med_refugee_treatment_tent', 1150, 230), prop('cot_a', 'imp_med_treatment_cot', 1100, 300),
        prop('cot_b', 'imp_med_stretcher', 1230, 316), prop('workbench', 'imp_med_healer_workbench', 1290, 262),
        prop('kitchen', 'imp_kitchen_tarp_field_kitchen', 1440, 238), prop('crates', 'imp_store_crate_open', 1500, 300),
        prop('hearth', 'imp_hearth_charred_refugee_hearth', 520, 312), prop('bedding', 'imp_bed_straw_pallet', 700, 318),
        prop('bundle', 'imp_belong_boots_and_satchel', 760, 300), prop('barrel', 'imp_store_barrel_open', 320, 300),
        prop('sacks', 'imp_store_sack_tied', 360, 312), prop('wheel', 'imp_vehicle_spare_wheel', 180, 300),
        prop('panel', 'imp_shelter_salvaged_plank_panel', 990, 300),
    ]
    p.append(prop('aframe', 'imp_shelter_timber_a_frame', 1000, 216, solid=False))
    p.append(fixture('aframe_cloth', 'imp_shelter_timber_a_frame', 1000, 216, 'flag'))
    p += clusters(['imp_cluster_wagon_family', 'imp_cluster_settlement_shack', 'imp_cluster_market_tent'], [300, 820, 1350], haze=.38)
    for i, (n, x, y) in enumerate((('wld_rock_b_small_rock_cluster', 80, 330), ('wld_debris_fallen_mossy_log', 640, 336), ('wld_grass_tussock_grass', 1560, 326))):
        p.append(prop(f'wild_{i}', n, x, y, solid=False))
    bg = sky_and_parallax('a') + [{'sprite': 'wld_ground_dirt', 'floor': True} if 'wld_ground_dirt' in KIT else {'sprite': 'wld_ground_grass', 'floor': True},
                                             {'sprite': 'wld_decal_trail_dirt', 'pos': {'x': 0, 'y': 300}, 'repeat_x': True}]
    return room('imp_refugee_road', "Imperial test: Sophetia's refugee road", W, [2, 0], bg, p,
                {'from_camp': {'x': 40, 'y': 300}, 'from_garrison': {'x': W - 40, 'y': 300}},
                exits(W, ('imp_ostet_camp', 'from_road'), ('imp_garrison', 'from_road')),
                ambient={'wind': {'x': 12, 'gust_every': [8, 14]}, 'emitters': [{'preset': 'seeds', 'rate': .4}]},
                lighting={'ambient': '#d8d2cc'},
                notes='Covered wagons, emergency shelters, treatment station, roadside cooking (cold charred hearth), communal '
                      'infrastructure; exhaustion and scarcity. No Beyond effects.')


def chain(pieces, x0, y, prefix):
    """Modular wall chain on the ground line: socket_right of each piece meets socket_left of the next."""
    out, x = [], x0
    prev = None
    for i, (f, kw) in enumerate(pieces):
        F = KIT[f]
        sl, sr = F['anchors']['socket_left'], F['anchors']['socket_right']
        if prev is not None:
            PF, px = prev
            # world x of prev right socket
            wx = px + (PF['anchors']['socket_right'][0] - PF['w'] / 2) / K
            x = wx - (sl[0] - F['w'] / 2) / K
        out.append(prop(f'{prefix}_{i}', f, x, y, **kw))
        prev = (F, x)
    return out


def garrison():
    W = 1900
    gate = 'imp_fort_palisade_gate_closed'
    wall = chain([('imp_fort_palisade_corner', {}), ('imp_fort_palisade_straight', {}), ('imp_fort_palisade_reinforced_banner', {}),
                  ('imp_fort_palisade_straight', {})], 80, 214, 'pal')
    gx_left = wall[-1]
    GF = KIT[gate]
    PF = KIT['imp_fort_palisade_straight']
    gx = gx_left['pos']['x'] + (PF['anchors']['socket_right'][0] - PF['w'] / 2) / K - (GF['anchors']['socket_left'][0] - GF['w'] / 2) / K
    gw = GF['w'] / K
    gate_p = {'id': 'gate', 'sprite': gate, 'pos': {'x': r2(gx), 'y': 214}, 'solid': False,
              'states': [{'if': {'flag': GATE_FLAG}, 'sprite': 'imp_fort_palisade_gate_open'}],
              'notes': f'state pair (shared canvas); collision is two tower colliders + a door collider present while the gate is closed'}
    wall2 = chain([('imp_fort_palisade_straight', {}), ('imp_fort_palisade_straight', {}), ('imp_fort_palisade_corner', {})], 0, 214, 'pal2')
    # shift second chain to start at the gate's right socket
    off = gx + (GF['anchors']['socket_right'][0] - GF['w'] / 2) / K - (wall2[0]['pos']['x'] + (KIT[wall2[0]['sprite']]['anchors']['socket_left'][0] - KIT[wall2[0]['sprite']]['w'] / 2) / K)
    for q in wall2:
        q['pos']['x'] = r2(q['pos']['x'] + off)
        if 'footprint' in q:
            q['footprint']['x'] = r2(q['footprint']['x'] + off)
    p = wall + [gate_p] + wall2
    lever = {'id': 'gate_lever', 'sprite': 'imp_vehicle_hitching_rail', 'pos': {'x': r2(gx + gw / 2 + 30), 'y': 236}, 'solid': False,
             'notes': 'gate winch stand-in (test): the two interact triggers beside it open and close the gate'}
    p.append(lever)
    p += [
        prop('tower', 'imp_fort_watchtower', 1700, 226), prop('ward_a', 'imp_fort_ward_obelisk', 1560, 250),
        prop('t1', 'imp_tent_infantry_wedge', 260, 270), prop('t2', 'imp_tent_infantry_wedge', 400, 270), prop('t3', 'imp_tent_infantry_wedge', 540, 270),
        prop('t4', 'imp_tent_military_wall', 1000, 268), prop('t5', 'imp_tent_officer_round', 1250, 272),
        prop('command', 'imp_mil_campaign_map_table', 1140, 318), prop('desk', 'imp_mil_field_writing_desk', 1030, 324),
        prop('racks', 'imp_mil_melee_weapon_rack', 700, 300), prop('bows', 'imp_mil_bow_rack', 790, 304),
        prop('dummy', 'imp_mil_straw_training_dummy', 1420, 320), prop('target', 'imp_mil_archery_target', 1520, 326),
        prop('beacon', 'imp_mil_magickal_signal_beacon', 1620, 318), prop('standard', 'imp_banner_command_standard', 900, 300),
        prop('std2', 'imp_banner_infantry_standard', 620, 300), prop('brazier', 'imp_light_standing_brazier', 860, 330),
        prop('fire', 'imp_hearth_military_fire_ring', 320, 334), prop('barrels', 'imp_store_barrel_on_cradle', 160, 320),
        prop('crate', 'imp_store_crate_closed', 120, 334), prop('pylons', 'imp_fort_paired_ward_pylons', 1800, 330),
    ]
    p.append(fixture('brazier_flame', 'imp_light_standing_brazier', 860, 330, 'fire'))
    p.append(fixture('fire_flame', 'imp_hearth_military_fire_ring', 320, 334, 'fire'))
    p += clusters(['imp_cluster_infantry_row', 'imp_cluster_logistics', 'imp_cluster_palisade_watchtower'], [400, 1000, 1550], y=190, scale=.5, haze=.4)
    colliders = [{'id': 'gate_tower_l', 'x': r2(gx - gw / 2), 'y': 204, 'w': r2(gw * .2), 'd': 10, 'h': 80, 'art': 'gate'},
                 {'id': 'gate_tower_r', 'x': r2(gx + gw / 2 - gw * .2), 'y': 204, 'w': r2(gw * .2), 'd': 10, 'h': 80, 'art': 'gate'},
                 {'id': 'gate_doors', 'x': r2(gx - gw * .3), 'y': 204, 'w': r2(gw * .6), 'd': 10, 'h': 80, 'art': 'gate',
                  'if': {'not_flag': GATE_FLAG}, 'notes': 'present only while the gate is closed'}]
    lx = gx + gw / 2 + 30
    triggers = [{'id': 'gate_open', 'area': {'x': r2(lx - 20), 'y': 226, 'w': 40, 'h': 20}, 'on': 'interact', 'if': {'not_flag': GATE_FLAG},
                 'label': 'Open the gate', 'effects': [{'set_flag': GATE_FLAG}]},
                {'id': 'gate_close', 'area': {'x': r2(lx - 20), 'y': 226, 'w': 40, 'h': 20}, 'on': 'interact', 'if': {'flag': GATE_FLAG},
                 'label': 'Close the gate', 'effects': [{'clear_flag': GATE_FLAG}]}]
    emit = [plume('imp_hearth_military_fire_ring', 320, 334, 'smoke'), plume('imp_light_standing_brazier', 860, 330, 'embers')]
    bg = sky_and_parallax('b') + [{'sprite': 'wld_ground_grass', 'floor': True},
                                             {'sprite': 'wld_decal_trail_dirt', 'pos': {'x': 0, 'y': 300}, 'repeat_x': True}]
    return room('imp_garrison', 'Imperial test: military encampment', W, [3, 0], bg, p,
                {'from_road': {'x': 40, 'y': 300}, 'from_tavern': {'x': W - 40, 'y': 300}},
                exits(W, ('imp_refugee_road', 'from_garrison'), ('imp_tavern', 'from_garrison')),
                colliders=colliders, triggers=triggers, ambient={'wind': {'x': 10}, 'emitters': emit},
                lighting={'ambient': '#dcd6cc', 'sources': [light('l_fire', 'fire', 14, 70, sprite='imp_hearth_military_fire_ring'), light('l_brazier', 'brazier', 50, 50, sprite='imp_light_standing_brazier'),
                                                            light('l_ward', 'ward_a', 70, 40, color='#9fd8ff', intensity=.45, glow=.4)]},
                notes='Organised tents, a modular palisade chained by sockets (corner, straights, banner segment, gate), gate open/'
                      'closed collision via a flag-conditioned collider (lever toggles it), watchtower, command and training, '
                      'conventional ward fixtures (Imperial magick, not Beyond).')


def tavern():
    W = 820
    p = [
        prop('shelf_a', 'imp_furn_stocked_shelf', 120, 214), prop('shelf_b', 'imp_furn_empty_shelf', 220, 214),
        prop('cabinet', 'imp_furn_imperial_cabinet', 340, 216), prop('barrels', 'imp_store_barrel_on_cradle', 450, 220),
        prop('casks', 'imp_store_barrel_closed', 500, 222), prop('counter', 'imp_furn_food_prep_table', 610, 232),
        prop('t1', 'imp_furn_round_tavern_table', 180, 290), prop('t2', 'imp_furn_trestle_table', 420, 300),
        prop('t3', 'imp_furn_tavern_table_dressed', 660, 312),
        prop('b1', 'imp_furn_long_bench', 420, 330), prop('b2', 'imp_furn_short_bench', 420, 270),
        prop('c1', 'imp_furn_wooden_chair', 140, 300), prop('s1', 'imp_furn_round_stool', 220, 304), prop('s2', 'imp_furn_round_stool', 610, 330),
        prop('lamp', 'imp_light_pedestal_lantern', 760, 240), prop('brazier', 'imp_light_standing_brazier', 300, 340),
        prop('crate', 'imp_food_apple_crate', 540, 236),
    ]
    tops = [('t1', 'drink_wooden_tankard', -4), ('t1', 'drink_stoneware_ale_jug', 6), ('t2', 'drink_wine_bottle', -20), ('t2', 'drink_gilded_chalice', -12),
            ('t2', 'food_bread_loaf', 4), ('t2', 'food_cured_meat_board', 20), ('counter', 'cook_jug_and_cup', -20), ('counter', 'drink_mead_flask', -6),
            ('counter', 'food_porridge_bowl', 8), ('counter', 'light_chamberstick', 22), ('t3', 'drink_fine_spirits_decanter', -16)]
    for i, (of, n, dx) in enumerate(tops):
        base = next(q for q in p if q['id'] == of)
        p.append({'id': f'top_{i}', 'sprite': 'imp_' + n, 'pos': {'x': r2(base['pos']['x'] + dx), 'y': base['pos']['y']}, 'solid': False,
                  'on_top': {'of': of, 'x': dx, 'inset': 5}})
    cs = next(q for q in p if q['id'] == 'top_9')
    p.append({'id': 'candle_flame', 'sprite': ANIMS['imp_fx_candle_flame']['frames'][0], 'anim': 'imp_fx_candle_flame', 'anim_phase': 'random',
              'pos': dict(cs['pos']), 'on_top': {'of': 'counter', 'x': 22 - 1.5, 'inset': 5 + 9}, 'solid': False,
              'notes': 'candle flame component above the chamberstick (fixture anchor fx_fire)'})
    p.append(fixture('brazier_flame', 'imp_light_standing_brazier', 300, 340, 'fire'))
    # hanging and wall lights
    p += [{'id': 'wall_lantern', 'sprite': 'imp_light_wall_lantern', 'layer': 'wall', 'pos': {'x': 290, 'y': 150}, 'solid': False},
          {'id': 'banner', 'sprite': 'imp_banner_wall_banner', 'layer': 'wall', 'pos': {'x': 560, 'y': 170}, 'solid': False},
          {'id': 'shield', 'sprite': 'imp_banner_heraldic_shield_plaque', 'layer': 'wall', 'pos': {'x': 700, 'y': 150}, 'solid': False},
          {'id': 'chandelier', 'sprite': 'imp_light_imperial_chandelier', 'pos': {'x': 420, 'y': 300}, 'elev': 70, 'solid': False,
           'notes': 'overhead (elev); hanging lights draw above the room'}]
    bg = [{'placeholder': {'kind': 'panel', 'color': '#4a3a2c', 'stripe': '#3a2d22'}, 'pos': {'x': 0, 'y': 196}, 'size': {'w': W, 'h': 196},
           'notes': 'placeholder plank wall (EDK-03 brings Imperial architecture)'},
          {'placeholder': {'kind': 'floor', 'color': '#6b5136'}, 'notes': 'placeholder floorboards'}]
    return room('imp_tavern', 'Imperial test: town tavern (shared props outside a camp)', W, [4, 0], bg, p,
                {'from_garrison': {'x': 40, 'y': 300}, 'from_abandoned': {'x': W - 40, 'y': 300}},
                exits(W, ('imp_garrison', 'from_tavern'), ('imp_abandoned', 'from_tavern')),
                camera={'mode': 'follow', 'zoom': 2, 'outside_fill': '#0d0c10',
                        'notes': 'interior zoom 2: needs density 4 (kits keep up to 6)'},
                lighting={'ambient': '#8a7f78', 'sources': [light('l_lamp', 'lamp', 60, 60), light('l_brazier', 'brazier', 50, 70, sprite='imp_light_standing_brazier'),
                                                            light('l_chand', 'chandelier', 90, 110, intensity=.6)]},
                notes='Furniture, food, beverages, storage and lighting from the shared Imperial library in a town interior: '
                      'tabletop items via on_top, wall layer, overhead chandelier. Walls/floor are placeholders until EDK-03.')


def abandoned():
    W = 1300
    p = [
        prop('ruin_tent', 'imp_ruin_ruined_imperial_tent', 260, 226), prop('ruin_civ', 'imp_ruin_ruined_civilian_tent', 560, 222),
        prop('cart', 'imp_ruin_overturned_handcart', 780, 286), prop('shelter', 'imp_ruin_collapsed_shelter', 1000, 228),
        prop('hearth', 'imp_ruin_extinguished_tripod_hearth', 640, 318), prop('bedding', 'imp_ruin_abandoned_bedding_cluster', 400, 312, solid=False),
        prop('cache', 'imp_ruin_spilled_supply_cache', 900, 324), prop('palisade', 'imp_ruin_broken_palisade', 1180, 240),
        prop('canvas', 'imp_ruin_collapsed_striped_canvas', 120, 300), prop('table', 'imp_ruin_broken_table_stool', 480, 286),
        prop('armor', 'imp_ruin_discarded_armor_cluster', 1100, 320), prop('pottery', 'imp_ruin_broken_crate_pottery_cluster', 300, 330, solid=False),
        prop('cold_pit', 'imp_hearth_ruined_fire_pit', 820, 340, solid=False), prop('toy', 'imp_belong_toy_horse', 430, 330, solid=False),
        prop('journal', 'imp_belong_journal_and_pendant', 700, 336, solid=False),
    ]
    p += clusters(['imp_cluster_refugee_tent'], [700], haze=.5, color='#a9aeb4')
    bg = sky_and_parallax('c') + [{'sprite': 'wld_ground_grass', 'floor': True},
                                             {'sprite': 'wld_decal_patch_mud', 'pos': {'x': 600, 'y': 330}}]
    return room('imp_abandoned', 'Imperial test: abandoned roadside camp', W, [5, 0], bg, p,
                {'from_tavern': {'x': 40, 'y': 300}}, exits(W, ('imp_tavern', 'from_abandoned')),
                ambient={'wind': {'x': 14, 'gust_every': [7, 12]}, 'emitters': [{'preset': 'leaves', 'rate': .8, 'cap': 8}]},
                lighting={'ambient': '#a9a7b2'},
                notes='Ordinary war damage and abandonment: no active flame, no Beyond or Mist effects.')


level = {'format': 'shadows2d.level/1', 'id': 'test_imperial', 'title': 'Test: Imperial kit', 'order': 'test',
         'summary': 'Imperial EDK v1 (EDK-02) validation: scale against Evan, modular tents and palisade, gate states, furniture anchors, '
                    'fixture flames with random phases, smoke/steam/ember plumes, far camp clusters, a tavern interior and an abandoned camp.',
         'goal': 'Walk the six Imperial validation rooms.',
         'player': {'party': ['evan'], 'start_room': 'imp_scale', 'start_spawn': 'start', 'disabled': ['attack', 'board', 'powers']},
         'rooms': [scale_room(), ostet_camp(), refugee_road(), garrison(), tavern(), abandoned()],
         'notes': 'Generated by tools/layout_imperial.py. Test content only: no story, items or progression (one local test flag for the gate).'}

if __name__ == '__main__':
    used = [q['sprite'] for r in level['rooms'] for q in r['props']] + [b['sprite'] for r in level['rooms'] for b in r['background'] if 'sprite' in b]
    missing = sorted({s for s in used if s not in KIT})
    if missing:
        raise SystemExit(f'unknown kit frames: {missing}')
    OUT.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / 'tools'))
    from generated_guard import Guard
    G = Guard(__file__)
    G.write(OUT / 'test_imperial.level.json', level, indent=1)
    G.finish()
    print(f"test_imperial: {len(level['rooms'])} rooms, {sum(len(r['props']) for r in level['rooms'])} props")
