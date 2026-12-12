#!/usr/bin/env python3
"""Imperial Encampment EDK (EDK-02) art package generator: reviewed crops + scale calibration -> art_package.json.

    python tools/imperial_edk.py package <handoff artwork dir> [--out build/edk02_package]   # then ./shadows art import
    python tools/imperial_edk.py map                                                          # asset_map.csv + discovery index

Inputs (all in the repo): design/levels/imperial_edk/handoff/ (inventories, animations.json, unchanged kit documents) and
design/levels/imperial_edk/crops_reviewed.json (crop rects + neighbour erase boxes, reviewed on overlays). The original
boards are promoted unchanged to art/source/imperial_edk_v1/ by `./shadows art approve`; this tool only writes the
manifest. Record: design/levels/imperial_edk/INTEGRATION.md.

Scale (PROCESSING.md "Scale calibration"): the live Evan atlas measures 68 logical px standing (evan_atlas, density 4),
so 1 m = 68 / 1.75 = 38.86 logical px at zoom 1 (sprites have no depth scaling in this engine). Upright props are sized
by their bounding box = height + 0.25 x depth (the boards' 3/4 view shows about a quarter of the ground depth); low/flat
props by width; furniture by the measured height of its working surface (tabletop, seat, mattress) so contents and
backrests never inflate it; beds and cots by length so a lying character fits. Source density is kept per piece up to
the kit cap (never upscaled).
"""
import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HO = ROOT / 'design/levels/imperial_edk/handoff'
CROPS = ROOT / 'design/levels/imperial_edk/crops_reviewed.json'
PKG_ID = 'imperial_edk_v1'
EVAN = 68.0
KM = EVAN / 1.75          # logical px per metre
F_DEPTH = 0.25            # visible share of ground depth in the 3/4 boards

# kit id -> (im slot, native_max cap, notes)
KITS = {
    'imp_tents_kit': (37, 6, 'tents (closed, open, cutaway), canvas panels, awnings'),
    'imp_shelters_kit': (38, 6, 'huts, cabins, lean-tos and modular shelter parts'),
    'imp_fort_kit': (39, 6, 'palisades, gates, towers, stone/earth walls, barricades, ward fixtures'),
    'imp_military_kit': (40, 6, 'racks, training equipment, command furniture, signal beacon'),
    'imp_vehicles_kit': (41, 6, 'carts, wagons and wagon parts'),
    'imp_furniture_kit': (42, 6, 'bedding, cots, tables, benches, chairs, shelves, cabinets'),
    'imp_medical_kit': (43, 6, 'treatment stations, horizontal beds, medical supplies'),
    'imp_kitchen_kit': (44, 6, 'hearths, field kitchens, cookware, food'),
    'imp_storage_kit': (45, 6, 'crates, barrels, sacks, beverages, personal belongings'),
    'imp_domestic_kit': (46, 6, 'laundry, washing, crafts, chores'),
    'imp_lighting_kit': (47, 6, 'candles, lanterns, torches, braziers, magelights'),
    'imp_heraldry_kit': (48, 6, 'standards, banners, heraldry, chain shrines'),
    'imp_ruins_kit': (49, 6, 'ruined and abandoned camp pieces'),
    'imp_parallax_kit': (50, 4, 'preassembled camp clusters for midground/far decor (no collision)'),
    'imp_fx_kit': (51, 6, 'six-frame flame loops, flag loops and plume particle frames'),
    'imp_icons_kit': (52, 8, 'inventory icon candidates (separate scale from world sprites)'),
}

# sheet -> kit, family, defaults. solid: default collision; f: depth share for height sizing; layer: placement hint
SHEETS = {
    'enc01a': dict(kit='imp_tents_kit', fam='tent', solid=True, tags=['tent', 'closed']),
    'enc01b': dict(kit='imp_tents_kit', fam='tent', solid=True, tags=['tent', 'closed', 'military']),
    'enc01c': dict(kit='imp_tents_kit', fam='tent', solid=True, tags=['tent', 'closed', 'refugee']),
    'enc02a': dict(kit='imp_tents_kit', fam='tent', solid=True, tags=['tent', 'open']),
    'enc02b': dict(kit='imp_tents_kit', fam='tent', solid=False, tags=['tent', 'cutaway', 'interior']),
    'enc02c': dict(kit='imp_tents_kit', fam='canvas', solid=True, tags=['tent', 'modular', 'canvas']),
    'enc03a': dict(kit='imp_furniture_kit', fam='bed', solid=False, tags=['bedding']),
    'enc03b': dict(kit='imp_storage_kit', fam='belonging', solid=False, tags=['belongings', 'personal']),
    'enc04a': dict(kit='imp_kitchen_kit', fam='hearth', solid=True, tags=['hearth', 'fire_fixture']),
    'enc04b': dict(kit='imp_kitchen_kit', fam='kitchen', solid=True, tags=['kitchen', 'cooking']),
    'enc05a': dict(kit='imp_kitchen_kit', fam='cookware', solid=False, tags=['cookware', 'tabletop']),
    'enc05b': dict(kit='imp_kitchen_kit', fam='food', solid=False, tags=['food', 'provisions']),
    'enc06a': dict(kit='imp_storage_kit', fam='storage', solid=True, tags=['storage']),
    'enc06b': dict(kit='imp_storage_kit', fam='drink', solid=False, tags=['beverage', 'tabletop']),
    'enc07a': dict(kit='imp_vehicles_kit', fam='vehicle', solid=True, tags=['vehicle']),
    'enc07b': dict(kit='imp_vehicles_kit', fam='vehicle_part', solid=True, tags=['vehicle', 'stable']),
    'enc08a': dict(kit='imp_medical_kit', fam='medical', solid=True, tags=['medical']),
    'enc08b': dict(kit='imp_medical_kit', fam='medbed', solid=True, tags=['medical', 'bed', 'horizontal']),
    'enc08c': dict(kit='imp_medical_kit', fam='medsupply', solid=False, tags=['medical', 'supplies', 'tabletop']),
    'enc09a': dict(kit='imp_fort_kit', fam='fort', solid=True, tags=['fortification', 'palisade']),
    'enc09b': dict(kit='imp_fort_kit', fam='fort', solid=True, tags=['fortification']),
    'enc09c': dict(kit='imp_fort_kit', fam='fort', solid=True, tags=['fortification']),
    'enc09d': dict(kit='imp_fort_kit', fam='fort', solid=True, tags=['fortification', 'modular']),
    'enc10a': dict(kit='imp_military_kit', fam='military', solid=True, tags=['military', 'training']),
    'enc10b': dict(kit='imp_military_kit', fam='military', solid=True, tags=['military', 'command']),
    'enc11a': dict(kit='imp_shelters_kit', fam='shelter', solid=True, tags=['shelter', 'dwelling']),
    'enc11b': dict(kit='imp_shelters_kit', fam='shelter', solid=True, tags=['shelter', 'modular']),
    'enc12a': dict(kit='imp_furniture_kit', fam='furniture', solid=True, tags=['furniture']),
    'enc12b': dict(kit='imp_furniture_kit', fam='furniture', solid=True, tags=['furniture']),
    'enc13a': dict(kit='imp_domestic_kit', fam='domestic', solid=False, tags=['domestic', 'laundry']),
    'enc13b': dict(kit='imp_domestic_kit', fam='domestic', solid=False, tags=['domestic', 'chores']),
    'enc14a': dict(kit='imp_lighting_kit', fam='light', solid=False, tags=['lighting', 'fire_fixture']),
    'enc14b': dict(kit='imp_lighting_kit', fam='light', solid=False, tags=['lighting', 'imperial_magick', 'not_beyond']),
    'enc15a': dict(kit='imp_heraldry_kit', fam='banner', solid=False, tags=['heraldry', 'banner']),
    'enc15b': dict(kit='imp_heraldry_kit', fam='shrine', solid=False, tags=['religious', 'chain_faith']),
    'enc16a': dict(kit='imp_ruins_kit', fam='ruin', solid=True, tags=['ruin', 'abandoned', 'war_damage']),
    'enc16b': dict(kit='imp_ruins_kit', fam='ruin', solid=True, tags=['ruin', 'abandoned', 'war_damage']),
    'enc17a': dict(kit='imp_parallax_kit', fam='cluster', solid=False, tags=['parallax', 'cluster', 'refugee']),
    'enc17b': dict(kit='imp_parallax_kit', fam='cluster', solid=False, tags=['parallax', 'cluster', 'military']),
}

# Reuse labels for the shared Imperial library (task brief section 4); the inventory's own tags are kept as well.
REUSE = {
    'tent': ['refugee_camp', 'military_camp', 'roadside', 'market'], 'canvas': ['refugee_camp', 'military_camp', 'market', 'medical'],
    'bed': ['refugee_camp', 'military_camp', 'inn', 'medical', 'village'], 'belonging': ['refugee_camp', 'village', 'abandoned', 'roadside'],
    'hearth': ['refugee_camp', 'military_camp', 'roadside', 'abandoned'], 'kitchen': ['military_camp', 'refugee_camp', 'tavern', 'village'],
    'cookware': ['tavern', 'village', 'market', 'refugee_camp', 'military_camp'], 'food': ['tavern', 'market', 'village', 'refugee_camp'],
    'storage': ['market', 'workshop', 'tavern', 'military_camp', 'village', 'stable'], 'drink': ['tavern', 'inn', 'market', 'village'],
    'vehicle': ['roadside', 'market', 'stable', 'refugee_camp', 'military_camp'], 'vehicle_part': ['stable', 'workshop', 'roadside'],
    'medical': ['medical', 'church', 'military_camp', 'refugee_camp'], 'medbed': ['medical', 'church', 'inn'],
    'medsupply': ['medical', 'market', 'church'], 'fort': ['military_camp', 'garrison', 'village', 'abandoned'],
    'military': ['military_camp', 'garrison'], 'shelter': ['refugee_camp', 'village', 'market', 'stable', 'roadside'],
    'furniture': ['tavern', 'inn', 'village', 'workshop', 'military_camp', 'refugee_camp', 'medical'],
    'domestic': ['village', 'refugee_camp', 'inn', 'workshop'], 'light': ['tavern', 'inn', 'village', 'town', 'church', 'military_camp'],
    'banner': ['military_camp', 'garrison', 'town'], 'shrine': ['church', 'shrine', 'refugee_camp', 'roadside', 'village'],
    'ruin': ['abandoned', 'war_damaged', 'roadside'], 'cluster': ['parallax'],
}

# working-surface measurements: name -> (kind, surface height m, surface y fraction of the crop from its top, extra)
# fractions measured on gridded crops of the boards (review aid in the integration record)
SURF = {
    # beds/cots: sized by length (width axis), head on the right (pillow side), lying anchors on the mattress line
    'folding_cot': ('bed', 2.0, .30), 'lashed_cot': ('bed', 2.0, .30), 'officer_cot': ('bed', 2.0, .30),
    'horizontal_plain_cot': ('bed', 2.0, .45), 'horizontal_stretcher': ('stretcher', 2.1, .50),
    'horizontal_refugee_pallet': ('bed', 1.9, .40), 'horizontal_imperial_cot': ('bed', 2.0, .22),
    'horizontal_treatment_cot': ('bed', 2.0, .35), 'horizontal_treatment_table': ('table_bed', 2.0, .30),
    'field_stretcher_diagonal': ('stretcher_diag', 0.65, .35),
    # seats: sized by seat height
    'long_bench': ('seat', .45, .15, [.2, .4, .6, .8]), 'short_bench': ('seat', .45, .15, [.3, .7]),
    'round_stool': ('seat', .48, .10, [.5]), 'wooden_chair': ('seat', .45, .55, [.5]), 'folding_stool': ('seat', .46, .20, [.5]),
    'slatted_bench': ('seat', .45, .60, [.25, .5, .75]),
    # tables / surfaces: sized by tabletop height
    'rustic_table': ('table', .78, .15), 'trestle_table': ('table', .78, .12), 'round_tavern_table': ('table', .75, .20),
    'nightstand': ('table', .60, .10), 'food_prep_table': ('table', .85, .30), 'military_mess_table': ('table', .78, .25),
    'tavern_table_dressed': ('table', .78, .30),
}
BED_PROFILE = {'head': .82, 'hip': .50, 'foot': .15}

# fixture attachment points for the separate flame/smoke/steam/flag components (fractions of the frame from its top-left,
# measured on the cut pieces): anchor name -> (fx, fy, recommended kit anim or ambient preset)
FIXTURES = {
    'twig_fire_ring': {'fire': (.50, .58, 'imp_fx_campfire_small'), 'smoke': (.50, .30, 'imp_smoke'), 'embers': (.50, .40, 'imp_embers')},
    'military_fire_ring': {'fire': (.50, .52, 'imp_fx_campfire_large'), 'smoke': (.50, .20, 'imp_smoke'), 'embers': (.50, .30, 'imp_embers')},
    'cauldron_hearth': {'fire': (.50, .82, 'imp_fx_campfire_small'), 'steam': (.50, .42, 'imp_steam'), 'smoke': (.50, .30, 'imp_smoke')},
    'iron_brazier': {'fire': (.50, .30, 'imp_fx_brazier_flame'), 'embers': (.50, .10, 'imp_embers')},
    'spit_hearth': {'fire': (.50, .78, 'imp_fx_campfire_small'), 'smoke': (.50, .45, 'imp_smoke')},
    'communal_cauldron_rig': {'steam': (.50, .45, 'imp_steam'), 'fire': (.50, .80, 'imp_fx_campfire_small')},
    'portable_field_stove': {'smoke': (.88, .02, 'imp_smoke'), 'steam': (.30, .25, 'imp_steam')},
    'bread_oven': {'smoke': (.50, .05, 'imp_smoke')},
    'torch_post': {'fire': (.50, .12, 'imp_fx_torch_flame')}, 'wall_torch': {'fire': (.62, .12, 'imp_fx_torch_flame')},
    'standing_brazier': {'fire': (.50, .14, 'imp_fx_brazier_flame'), 'embers': (.50, .0, 'imp_embers')},
    'chamberstick': {'fire': (.38, .08, 'imp_fx_candle_flame')}, 'candelabrum': {'fire': (.50, .05, 'imp_fx_candle_flame')},
    'ridge_support_pole': {'flag': (.50, .06, 'imp_fx_pennant')}, 'hitching_rail': {'flag': (.50, .10, 'imp_fx_banner')},
    'timber_a_frame': {'flag': (.50, .12, 'imp_fx_refugee_fabric')},
}

# per-item overrides (name without sheet prefix): size, collision, layer, role, notes
OVR = {
    # tents: open variants share their closed tent's measured size (structural landmarks matched in review)
    'small_wedge_open': dict(pair='small_wedge_tent'), 'patched_ridge_open': dict(pair='patched_ridge_tent'),
    'family_wall_open': dict(pair='family_wall_tent'), 'reinforced_ridge_open': dict(pair='reinforced_ridge_tent'),
    'round_pavilion_open': dict(pair='round_pavilion'), 'command_marquee_open': dict(pair='command_marquee'),
    'ridge_support_pole': dict(foot=(.08, .08)), 'plain_awning': dict(solid=False, layer='overhead'), 'patched_awning': dict(solid=False, layer='overhead'),
    # small fixed things that should block
    'personal_chest': dict(solid=True), 'iron_cauldron': dict(solid=True), 'apple_crate': dict(solid=True),
    'grain_sack_open': dict(solid=True), 'provision_basket': dict(solid=False), 'root_vegetable_basket': dict(solid=False),
    'sack_empty': dict(solid=False), 'wash_tub': dict(solid=True), 'spinning_wheel': dict(solid=True), 'drying_rack': dict(solid=True),
    'clothesline_garments': dict(solid=True, foot=(.06, .1), notes='posts only collide'), 'clothesline_linens': dict(solid=True, foot=(.06, .1), notes='posts only collide'),
    'water_dispenser': dict(solid=True), 'covered_firewood_rack': dict(solid=True), 'weaving_loom': dict(solid=True),
    'maintenance_tool_rack': dict(solid=True), 'chopping_stump': dict(solid=True), 'cleaning_tools_cluster': dict(solid=False),
    'torch_post': dict(solid=True, foot=(.08, .08)), 'standing_brazier': dict(solid=True), 'pedestal_lantern': dict(solid=True, foot=(.3, .3)),
    'magelight_floor_lamp': dict(solid=True, foot=(.3, .3)), 'roadside_magelight_post': dict(solid=True, foot=(.12, .12)),
    'imperial_streetlamp': dict(solid=True, foot=(.12, .12)),
    'wall_lantern': dict(layer='wall'), 'wall_torch': dict(layer='wall'), 'magelight_wall_sconce': dict(layer='wall'),
    'hanging_oil_lamp': dict(layer='overhead'), 'crystal_pendant': dict(layer='overhead'), 'imperial_chandelier': dict(layer='overhead'),
    'wall_banner': dict(layer='wall'), 'bracket_pennant': dict(layer='wall'), 'heraldic_shield_plaque': dict(layer='wall'),
    'chain_wall_banner': dict(layer='wall'),
    'infantry_standard': dict(solid=True, foot=(.1, .1)), 'command_standard': dict(solid=True, foot=(.3, .3)),
    'weathered_standard': dict(solid=True, foot=(.1, .1)), 'double_banner_post': dict(solid=True, foot=(.3, .3)),
    'cavalry_pennant': dict(solid=False), 'patched_banner_frame': dict(solid=True, foot=(.08, .1), notes='posts only collide'),
    'roadside_chain_shrine': dict(solid=True), 'portable_chain_altar': dict(solid=True), 'wooden_devotional_shrine': dict(solid=True),
    'chapel_monument': dict(solid=True), 'prayer_kneeler': dict(solid=True),
    'abandoned_bedding_cluster': dict(solid=False), 'broken_crate_pottery_cluster': dict(solid=False),
    'loading_ramp': dict(solid=False, notes='no walkable deck in the engine; decorative ramp'),
    'horse_harness': dict(solid=False, layer='wall', notes='hangs on a hitching rail or wall'),
    'spare_wheel': dict(solid=False, notes='leans on a wagon or wall'),
    'magickal_signal_beacon': dict(tags=['imperial_magick', 'not_beyond', 'communication']),
    'magickal_healing_alcove': dict(tags=['imperial_magick', 'not_beyond', 'healing']),
    'ward_obelisk': dict(tags=['imperial_magick', 'not_beyond', 'ward']), 'paired_ward_pylons': dict(tags=['imperial_magick', 'not_beyond', 'ward']),
    'ward_wall_segment': dict(tags=['imperial_magick', 'not_beyond', 'ward']), 'healing_scepter': dict(tags=['imperial_magick', 'not_beyond']),
    'medical_satchel': dict(notes='carries a real-world red-cross emblem: replace with a fictional medical motif before release'),
    'infirmary_cluster': dict(notes='carries a real-world red-cross emblem on the tent: replace with a fictional medical motif before release'),
    'palisade_gate_open': dict(pair='palisade_gate_closed', blocks=[[0, .2], [.8, .2]], notes='open: only the two gate towers block; the passage stays clear'),
    'palisade_gate_closed': dict(blocks=[[0, 1]]),
    'checkpoint_barrier': dict(blocks=[[0, .22], [.88, .12]], notes='barrier arm is overhead/swing art: collide posts; add a collider for the closed arm'),
    'watchtower': dict(foot=(.75, .6)), 'observation_platform': dict(foot=(.8, .6)), 'gatehouse': dict(blocks=[[0, .3], [.7, .3]], notes='arch passage between the two side blocks'),
    'portable_spike_barricade': dict(foot=(.9, .3)),
    # modular families drawn on one board at one scale: corners/variants take the straight piece's scale (structural match:
    # same stake/course height), not their own bounding box
    'palisade_corner': dict(scale_of='palisade_straight'), 'palisade_reinforced_banner': dict(scale_of='palisade_straight'),
    'stone_wall_low': dict(scale_of='stone_wall_high'), 'stone_wall_outer_corner': dict(scale_of='stone_wall_high'),
    'stone_wall_inner_corner': dict(scale_of='stone_wall_high'), 'earthwork_corner': dict(scale_of='earthwork_straight'),
    'shield_barricade_double': dict(scale_of='shield_barricade_single'), 'ward_wall_segment': dict(scale_of='stone_wall_high'),
    'patched_canvas_wall': dict(scale_of='plain_canvas_wall'), 'military_canvas_wall': dict(scale_of='plain_canvas_wall'),
    'tied_open_curtain': dict(solid=False, scale_of='plain_canvas_wall'), 'rolled_door_flap': dict(solid=False, scale_of='plain_canvas_wall'),
}
# heights (m) the inventory gives for wall-mounted/hanging/tabletop pieces are object heights; depth share 0 for these
NO_DEPTH_LAYERS = {'wall', 'overhead'}

# animation sequences (handoff animations.json) -> runtime ids, anchor model, logical height override (readability)
FX = {
    'edk02_enc18a_small_campfire': dict(id='imp_fx_campfire_small', anchor='base', blend=None),
    'edk02_enc18a_large_campfire': dict(id='imp_fx_campfire_large', anchor='base'),
    'edk02_enc18b_candle_flame': dict(id='imp_fx_candle_flame', anchor='base', h=.07, notes='0.045 m reads as 1.7 px; tuned to 0.07 m (2.7 px) for readability'),
    'edk02_enc18b_torch_flame': dict(id='imp_fx_torch_flame', anchor='base'),
    'edk02_enc18b_brazier_flame': dict(id='imp_fx_brazier_flame', anchor='base'),
    'edk02_enc18c_campfire_smoke': dict(id='imp_fx_smoke', anchor='base', plume=True),
    'edk02_enc18c_cooking_steam': dict(id='imp_fx_steam', anchor='base', plume=True),
    'edk02_enc18c_drifting_embers': dict(id='imp_fx_embers', anchor='cell', plume=True),
    'edk02_enc18d_imperial_pennant_wind': dict(id='imp_fx_pennant', anchor='mount_left'),
    'edk02_enc18d_imperial_banner_wind': dict(id='imp_fx_banner', anchor='mount_top'),
    'edk02_enc18d_refugee_cloth_wind': dict(id='imp_fx_refugee_fabric', anchor='mount_top'),
}

# inventory icon candidates (art only: no item definitions, stats or prices; see INTEGRATION.md decisions)
ICONS = ['bread_loaf', 'porridge_bowl', 'hardtack_ration', 'smoked_fish_bundle', 'cheap_ale_bottle', 'mead_flask', 'wine_bottle',
         'clear_spirits_flask', 'stoneware_ale_jug', 'fine_spirits_decanter', 'linen_bandages', 'herbal_mortar', 'open_physician_kit',
         'amber_healing_potion', 'green_herbal_vial', 'ointment_jar', 'splints_and_bandage', 'healing_scepter', 'medical_satchel',
         'journal_and_pendant', 'rag_doll', 'toy_horse', 'travel_rucksack']

FAM_PREFIX = {'tent': 'tent', 'canvas': 'canvas', 'bed': 'bed', 'belonging': 'belong', 'hearth': 'hearth', 'kitchen': 'kitchen',
              'cookware': 'cook', 'food': 'food', 'storage': 'store', 'drink': 'drink', 'vehicle': 'vehicle', 'vehicle_part': 'vehicle',
              'medical': 'med', 'medbed': 'med', 'medsupply': 'med', 'fort': 'fort', 'military': 'mil', 'shelter': 'shelter',
              'furniture': 'furn', 'domestic': 'dom', 'light': 'light', 'banner': 'banner', 'shrine': 'shrine', 'ruin': 'ruin', 'cluster': 'cluster'}


def inventory():
    rows = list(csv.DictReader(open(HO / 'asset_inventory.csv', newline='')))
    by = {}
    for r in rows:
        by.setdefault(r['sheet_id'], []).append(r)
    return by


def short(r):
    return r['name']


def runtime_id(fam, name):
    p = FAM_PREFIX[fam]
    n = name
    for strip in ('horizontal_',):
        n = n.replace(strip, '') if fam == 'medbed' else n
    if n.startswith(p + '_'):
        n = n[len(p) + 1:]
    if n.endswith('_' + p) and fam in ('tent', 'cluster'):
        n = n[:-len(p) - 1]
    return f'imp_{p}_{n}'


def r2(v):
    return round(float(v), 2)


def piece_for(sheet, r, crop, cfg):
    name = short(r)
    o = OVR.get(name, {})
    fam = cfg['fam']
    pid = runtime_id(fam, name)
    W, H, D = float(r['width_m_est'] or 0), float(r['height_m_est'] or 0), float(r['depth_m_est'] or 0)
    layer = o.get('layer')
    solid = o.get('solid', cfg['solid'])
    tags = sorted(set(['imperial', fam] + cfg['tags'] + [t for t in r['tags'].split(',') if t] + REUSE.get(fam, []) + o.get('tags', [])))
    P = {'id': pid, 'source': sheet, 'rect': crop['rect'], 'keep': 'all', 'role': 'prop', 'family': fam,
         'asset': r['asset_id'], 'tags': tags}
    if crop['erase']:
        P['erase'] = crop['erase']
    rx, ry, rw, rh = crop['rect']
    s = SURF.get(name)
    anchors = {}
    size_note = ''
    if s and s[0] in ('bed', 'stretcher', 'table_bed'):
        L = s[1]
        P['width'] = r2(L * KM)
        lw, lh = P['width'], P['width'] * rh / rw
        y = s[2] * lh
        anchors = {k: [r2(f * lw), r2(y)] for k, f in BED_PROFILE.items()}
        anchors['surface'] = [r2(.5 * lw), r2(y)]
        if s[0] == 'stretcher':
            anchors.update(carry_left=[0.0, r2(y)], carry_right=[r2(lw), r2(y)])
        size_note = f'sized by length {L} m; mattress line {s[2]:.2f} of the frame; head on the right (pillow side)'
    elif s and s[0] == 'stretcher_diag':
        P['height'] = r2((s[1] + F_DEPTH * D) * KM)
        lh = P['height']; lw = lh * rw / rh
        anchors = {'surface': [r2(.5 * lw), r2(s[2] * lh)], 'carry_left': [r2(.03 * lw), r2(.45 * lh)], 'carry_right': [r2(.97 * lw), r2(.12 * lh)]}
        size_note = 'diagonal stretcher on folding legs: carry sockets at both handle pairs'
    elif s and s[0] in ('seat', 'table'):
        hs, fy = s[1], s[2]
        P['height'] = r2(hs * KM / (1 - fy))
        lh = P['height']; lw = lh * rw / rh
        if s[0] == 'seat':
            for i, fx in enumerate(s[3]):
                anchors[f'seat_{i}'] = [r2(fx * lw), r2(fy * lh)]
            anchors['feet'] = [r2(.5 * lw), r2(lh)]
            size_note = f'sized by seat height {hs} m (seat line {fy:.2f} of the frame)'
        else:
            for i, fx in enumerate((.25, .5, .75)):
                anchors[f'top_{i}'] = [r2(fx * lw), r2(fy * lh)]
            size_note = f'sized by tabletop height {hs} m (tabletop line {fy:.2f}); contents do not count'
    elif r['scale_reference_axis'] == 'width':
        P['width'] = r2(W * KM)
        size_note = f'sized by width {W} m'
    else:
        f = 0 if layer in NO_DEPTH_LAYERS else F_DEPTH
        P['height'] = r2((H + f * D) * KM)
        size_note = f'sized by height {H} m' + (f' + {f} x depth {D} m (3/4 view)' if f and D else '')
    if name in FIXTURES:
        fxa = {}
        for k, (fx, fy, use) in FIXTURES[name].items():
            fxa[k] = {'frac': [fx, fy], 'use': use}
        P['_fixtures'] = fxa
    if o.get('scale_of'):
        P.pop('height', None); P.pop('width', None)
        P['scale_of'] = runtime_id(fam, o['scale_of'])
        size_note = f"same board scale as {P['scale_of']} (structural match)"
    if anchors:
        P['anchors'] = anchors
    if layer:
        P['layer'] = layer
    col = {'solid': bool(solid), 'pivot': 'ground_contact_center' if layer not in NO_DEPTH_LAYERS else ('wall_mount' if layer == 'wall' else 'top_mount')}
    if solid:
        fw, fd = o.get('foot', (.8, .7))
        col['footprint'] = [r2(max(4, W * fw * KM)), r2(max(4, D * fd * F_DEPTH * KM * 2))]
        if o.get('blocks'):
            col['blocks'] = o['blocks']
    col['guidance'] = r['collision_guidance']
    P['collision'] = col
    notes = [size_note] + ([o['notes']] if o.get('notes') else [])
    P['notes'] = '; '.join(n for n in notes if n)
    if o.get('pair'):
        P['_pair'] = o['pair']
    return P


SHEET_DIMS = {r['sheet_id'].replace('edk02_', ''): (int(r['width_px']), int(r['height_px']))
              for r in csv.DictReader(open(HO / 'sheet_inventory.csv', newline=''))}


def fx_pieces(sheet_key, crops):
    """Six-frame sequences on one fixed logical canvas per sequence, aligned on the emitter/mount (never per-frame fit)."""
    anims = json.loads((HO / 'animations.json').read_text())
    out, kit_anims, plumes = [], {}, {}
    boards = {}
    for A in anims:
        sh = A['sheet_id'].replace('edk02_', '')
        if sh != sheet_key:
            continue
        cfg = FX[A['animation_id']]
        row = A['row'] - 1
        bbs = [c['bb'] for c in crops[sh[-1]][row]]
        pts = []
        for (x, y, w, h) in bbs:
            if cfg['anchor'] == 'mount_left':
                pts.append((x, y))
            elif cfg['anchor'] == 'mount_top':
                pts.append((x + w / 2, y))
            elif cfg['anchor'] == 'cell':
                pts.append((None, y + h))
            else:
                pts.append((x + w / 2, y + h))
        if cfg['anchor'] == 'cell':          # embers: one emitter line per column, no horizontal registration on a cloud
            pts = [(x + w / 2, max(p[1] for p in pts)) for (x, y, w, h), p in zip(bbs, pts)]
        pts = [(int(round(a)), int(round(b))) for a, b in pts]
        # union of every frame's bounds relative to its anchor + 6 px margin
        L = min(b[0] - p[0] for b, p in zip(bbs, pts)) - 6
        T = min(b[1] - p[1] for b, p in zip(bbs, pts)) - 6
        R = max(b[0] + b[2] - p[0] for b, p in zip(bbs, pts)) + 6
        B = max(b[1] + b[3] - p[1] for b, p in zip(bbs, pts)) + 6
        SW, SH = SHEET_DIMS[sh]             # keep every frame's canvas on the board (margin shrinks at a board edge)
        L = max(L, max(-p[0] for p in pts)); T = max(T, max(-p[1] for p in pts))
        R = min(R, min(SW - p[0] for p in pts)); B = min(B, min(SH - p[1] for p in pts))
        cw, ch = int(R - L), int(B - T)
        hm = cfg.get('h', A['height_m_est'])
        med_h = sorted(b[3] for b in bbs)[len(bbs) // 2]
        scale = hm * KM / med_h            # logical px per source px, shared by the six frames
        names = []
        for i, ((x, y, w, h), p) in enumerate(zip(bbs, pts)):
            n = f"{cfg['id']}_{i:02d}"
            rect = [int(round(p[0] + L)), int(round(p[1] + T)), cw, ch]
            P = {'id': n, 'source': sheet_key, 'rect': rect, 'keep': 'canvas', 'role': 'fx', 'family': 'fx',
                 'asset': A['frames'][i], 'tags': ['imperial', 'fx', 'animation_frame'] + (['plume'] if cfg.get('plume') else ['loop'])}
            if i == 0:
                P['scale'] = round(scale, 6)
            else:
                P['scale_of'] = names[0]
            P['pivot'] = [r2(-L * scale), r2(-T * scale)]   # emitter / mount point inside the fixed canvas (logical px)
            P['notes'] = cfg.get('notes', '') or f"{A['animation_id']} frame {i + 1}; anchor {cfg['anchor']}"
            out.append(P)
            names.append(n)
        if cfg.get('plume'):
            plumes[cfg['id']] = names
        kit_anims[cfg['id']] = {'frames': names, 'fps': A['fps_suggested'], 'mode': 'loop' if A['loop_suggested'] else 'once',
                                'pivot': out[-1]['pivot'], 'notes': A['notes']}
    return out, kit_anims, plumes


SOCKET_FAMS = {'fort', 'canvas'}
SOCKET_NAMES = {'salvaged_plank_panel', 'wattle_panel', 'low_rail_fence'}


def add_sockets(idx):
    """Connection sockets for modular walls (fortifications, canvas walls, shelter panels): the lowest opaque point near
    each side of the cut (ground contact of the end post), in logical px from the frame top-left. 'dy' > 0 on a corner arm
    means that end sits further back (higher on screen): convert with depth = dy / 1.4667 JSON px when chaining."""
    sys.path.insert(0, str(ROOT / 'tools'))
    import numpy as np
    from build_board_atlas import Board
    srcs = {r['sheet_id'].replace('edk02_', ''): r for r in csv.DictReader(open(HO / 'sheet_inventory.csv', newline=''))}
    for P in idx.values():
        if P['family'] not in SOCKET_FAMS and P['asset'].split('_', 2)[2] not in SOCKET_NAMES:
            continue
        if 'awning' in P['id'] or 'pole' in P['id'] or 'curtain' in P['id'] or 'flap' in P['id']:
            continue
        S = {'path': str(ART_DIR / f"edk02_{P['source']}.png"), 'matte': 'magenta'}
        im, box = Board(P['source'], S).cut(P['rect'], 'all', P.get('erase', ()))
        a = np.asarray(im)[..., 3] > 128
        H, W = a.shape
        if 'scale_of' in P:
            Q = idx[P['scale_of']]
            qi, _ = Board(Q['source'], {'path': str(ART_DIR / f"edk02_{Q['source']}.png"), 'matte': 'magenta'}).cut(Q['rect'], 'all', Q.get('erase', ()))
            k = (Q['height'] / qi.height) if 'height' in Q else (Q['width'] / qi.width)
            lw = W * k
        else:
            lw = P['height'] * W / H if 'height' in P else P['width']
            k = lw / W
        out = {}
        for side, cols in (('left', range(0, max(1, W // 8))), ('right', range(W - max(1, W // 8), W))):
            best = None
            for x in cols:
                ys = np.nonzero(a[:, x])[0]
                if len(ys) and (best is None or ys.max() > best[1]):
                    best = (x, ys.max())
            if best:
                out[side] = [r2(best[0] * k), r2((best[1] + 1) * k)]
        if 'left' in out and 'right' in out:
            P.setdefault('anchors', {})['socket_left'] = out['left']
            P['anchors']['socket_right'] = out['right']
            P['sockets'] = {'left': out['left'], 'right': out['right'], 'height_px': r2(lw * H / W),
                            'note': 'ground contact of each end; chain by matching socket_right of one piece to socket_left of the next'}


ART_DIR = Path('.')


def build_targets():
    inv = inventory()
    C = json.loads(CROPS.read_text())
    kits = {k: [] for k in KITS}
    idx = {}
    for sid, rows in inv.items():
        sk = sid.replace('edk02_', '')
        cfg = SHEETS[sk]
        crops = C['static'][sid]
        assert len(crops) == len(rows), sid
        for r, crop in zip(rows, crops):
            P = piece_for(sk, r, crop, cfg)
            assert P['id'] not in idx, P['id']
            idx[P['id']] = P
            kits[cfg['kit']].append(P)
    # open tents / open gate: same logical size as the closed piece (matched structure), shared state canvas
    by_name = {p['asset'].split('_', 2)[2]: p for p in idx.values()}
    for P in list(idx.values()):
        pr = P.pop('_pair', None)
        if pr:
            Q = by_name[pr]
            for k in ('height', 'width'):
                P.pop(k, None)
            P[('height' if 'height' in Q else 'width')] = Q.get('height', Q.get('width'))
            grp = Q['id'] + '_states'
            P['pair'] = Q['pair'] = grp
            P['notes'] += f"; state pair of {Q['id']} (same logical size; shared bottom-centre canvas, group {grp})"
            Q['notes'] += f"; state pair of {P['id']}"
    add_sockets(idx)
    for P in idx.values():                       # fixture fractions -> logical px (needs the piece's logical size)
        fxa = P.pop('_fixtures', None)
        if not fxa:
            continue
        rx, ry, rw, rh = P['rect']
        lh = P.get('height') or (P['width'] * rh / rw)
        lw = lh * rw / rh
        for k, v in fxa.items():
            P.setdefault('anchors', {})['fx_' + k] = [r2(v['frac'][0] * lw), r2(v['frac'][1] * lh)]
        P['notes'] += '; fixtures: ' + ', '.join(f"fx_{k} -> {v['use']}" for k, v in fxa.items())
    # FX
    fx = []
    anims, plumes = {}, {}
    for sk in ('enc18a', 'enc18b', 'enc18c', 'enc18d'):
        ps, an, pl = fx_pieces(sk, C['fx'])
        fx += ps
        anims.update(an)
        plumes.update(pl)
    kits['imp_fx_kit'] = fx
    # icons: same crop, icon scale (48 logical px tall, wide pieces 64 wide), density 8
    for name in ICONS:
        P = next(p for p in idx.values() if p['asset'].endswith('_' + name))
        rx, ry, rw, rh = P['rect']
        I = {'id': 'imp_icon_' + name, 'source': P['source'], 'rect': P['rect'], 'keep': 'all', 'role': 'item', 'family': 'icon',
             'asset': P['asset'], 'icon_of': P['id'], 'tags': ['imperial', 'icon', 'inventory_candidate']}
        if 'erase' in P:
            I['erase'] = P['erase']
        if rw / rh > 1.35:
            I['width'] = 64
        else:
            I['height'] = 48
        kits['imp_icons_kit'].append(I)
    targets = []
    for k, ps in kits.items():
        im, cap, notes = KITS[k]
        K = {'id': k, 'atlas': f'art/atlases/prototype/{k}_atlas.webp', 'json': f'art/atlases/prototype/{k}.json', 'im': im,
             'density': 1, 'native_max': float(cap),
             'notes': f'Imperial EDK v1 ({notes}). Native source density per piece, capped at {cap}; never upscaled. Sizes vs Evan 68 '
                      f'logical px (1 m = {KM:.2f} px). "collision" is placement guidance; rooms author solid/footprint/colliders. '
                      f'"anchors" are logical px from the frame top-left. Record: design/levels/imperial_edk/INTEGRATION.md.',
             'pieces': ps}
        if k == 'imp_fx_kit':
            K['anims'] = anims
            K['plumes'] = plumes
        targets.append(K)
    return targets


def package(src_dir, out):
    global ART_DIR
    ART_DIR = Path(src_dir)
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    sheets = list(csv.DictReader(open(HO / 'sheet_inventory.csv', newline='')))
    files = []
    for s in sheets:
        sk = s['sheet_id'].replace('edk02_', '')
        shutil.copy2(Path(src_dir) / f"{s['sheet_id']}.png", out / f"{s['sheet_id']}.png")
        F = {'path': f"{s['sheet_id']}.png", 'kind': 'effects' if s['type'] == 'animation_frames' else 'prop_board', 'key': sk,
             'matte': 'alpha' if sk == 'enc18c' else 'magenta',
             'notes': f"{s['source_file']} ({s['width_px']}x{s['height_px']}); handoff status {s['status']}"}
        if sk == 'enc18c':
            F['ramp'] = [10, 200]
            F['despeckle'] = [30, 90]
        if s['status'] == 'accepted_for_reuse':
            F['approval'] = 'approved'
            F['notes'] += ('; handoff marks ENC-17A/B accepted_for_reuse, and the author\'s EDK-02 brief (2026-12-12, section 8) '
                           'directs their use as non-interactive midground/far compositions')
        files.append(F)
    M = {'format': 'shadows2d.art_package/1', 'id': PKG_ID,
         'title': 'Imperial Encampment EDK v1 (EDK-02): shared Imperial environment library, effects and icon candidates',
         'received': '2026-12-12', 'author': 'ChatGPT',
         'approval': {'status': 'approved', 'by': 'author', 'date': '2026-12-12',
                      'notes': 'Handoff README: ENC-01-16 and ENC-18 approved sheet by sheet; author brief 2026-12-12: "We have completed the artwork production phase ... process, optimize, register, integrate". Hashes verified against sheet_inventory.csv.'},
         'files': files, 'targets': {'kits': build_targets()}}
    for K in M['targets']['kits']:
        K.pop('plumes', None)
    (out / 'art_package.json').write_text(json.dumps(M, indent=1) + '\n')
    n = sum(len(K['pieces']) for K in M['targets']['kits'])
    print(f'{out}: {len(files)} boards, {n} pieces in {len(M["targets"]["kits"])} kits')


def write_map():
    """asset_map.csv (every handoff asset -> runtime id, kit, crop, logical size, density, collision, anchors) and the
    lightweight discovery index asset_index.json (no image reads needed to find and place a piece)."""
    inv = {r['asset_id']: r for r in csv.DictReader(open(HO / 'asset_inventory.csv', newline=''))}
    man = json.loads((ROOT / 'art/requests/imperial_edk_v1.board_atlas.json').read_text())
    pieces = {P['id']: P for K in man['kits'] for P in K['pieces']}
    rows, index = [], {}
    for K in man['kits']:
        J = json.loads((ROOT / K['json']).read_text())
        for n, f in J['frames'].items():
            P = pieces[n]
            r = inv.get(P.get('asset'), {})
            col = f.get('collision') or {}
            m = round(f['h'] / KM, 2)
            rows.append({'asset_id': P.get('asset', ''), 'runtime_id': n, 'kit': K['id'], 'family': f.get('family', ''),
                         'source': P['source'], 'rect': ' '.join(map(str, P['rect'])), 'logical_w': f['w'], 'logical_h': f['h'],
                         'height_m_drawn': m, 'res': f['res'], 'solid': col.get('solid', ''), 'footprint': ' '.join(map(str, col.get('footprint', []))),
                         'layer': f.get('layer', ''), 'anchors': ' '.join(sorted((f.get('anchors') or {}).keys())),
                         'erase_boxes': len(P.get('erase', [])), 'notes': f.get('notes', '')})
            if K['id'] in ('imp_fx_kit',) and not n.endswith('_00'):
                continue
            index[n] = {k: v for k, v in {
                'kit': K['id'], 'family': f.get('family'), 'size': [f['w'], f['h']], 'solid': col.get('solid'),
                'footprint': col.get('footprint'), 'layer': f.get('layer'), 'anchors': f.get('anchors'), 'sockets': f.get('sockets'),
                'reuse': [t for t in f.get('tags', []) if t in {x for v in REUSE.values() for x in v}],
                'tags': [t for t in f.get('tags', []) if t not in {x for v in REUSE.values() for x in v}],
                'icon': f.get('icon_of'), 'asset': P.get('asset'), 'name_en': (r.get('name') or '').replace('_', ' ')}.items() if v not in (None, [], {})}
    with open(ROOT / 'design/levels/imperial_edk/asset_map.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    fx = json.loads((ROOT / 'art/atlases/prototype/imp_fx_kit.json').read_text()).get('anims', {})
    out = {'format': 'shadows2d.asset_index/1', 'id': 'imperial_edk_v1',
           '_notes': 'GENERATED by tools/imperial_edk.py map. Shared Imperial environment library (EDK-02): find pieces by family, '
                     'reuse label or tag without opening images. size = logical px (Evan 68 = 1.75 m; 1 m = 38.86 px); anchors '
                     '= logical px from the frame top-left (seat_*, top_*, head/hip/foot/surface, carry_*, socket_*, fx_*); '
                     'footprint = [w, d] logical px placement guidance. Animations: "anims" (props: {"sprite": first frame, '
                     '"anim": id, "anim_phase": "random"}); plumes: ambient presets imp_smoke / imp_steam / imp_embers. '
                     'Record: design/levels/imperial_edk/INTEGRATION.md.',
           'families': sorted({v.get('family') for v in index.values() if v.get('family')}),
           'anims': {k: {'frames': len(v['frames']), 'fps': v['fps'], 'mode': v['mode']} for k, v in fx.items()},
           'pieces': index}
    (ROOT / 'design/levels/imperial_edk/asset_index.json').write_text(json.dumps(out, indent=0, separators=(',', ':')) + '\n')
    print(f'asset_map.csv: {len(rows)} rows; asset_index.json: {len(index)} pieces')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['package']:
        package(a[1], a[a.index('--out') + 1] if '--out' in a else ROOT / 'build/edk02_package')
    elif a[:1] == ['map']:
        write_map()
    else:
        print(__doc__)
