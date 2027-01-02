# Alainne (`act2_a1_alainne`) — scene context

Region: unassigned · order: 7.31 · engine key: `act2_a1_alainne` · master: `content/levels/act2_a1_alainne/act2_a1_alainne.level.json`

Party: alex · start: a1_room · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of A1, 11 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A city kid, an injured hostage who explains everything, and a village that works for a living.

**Goal:** Get enough together to leave.

Design docs: —

Preview: `ai_context/previews/scenes/act2_a1_alainne.webp` (all rooms); per room `ai_context/previews/rooms/act2_a1_alainne__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `a1_room` | Alainne inn: Rose's room | 760×360 | rose_av | a1_inn | 13/5 |  |  |
| `a1_inn` | Alainne inn: common room | 800×360 | civ_ostet_07, civ_calais_05 | a1_room, a1_square | 12/1 |  |  |
| `a1_square` | Village square | 1700×360 | civ_ostet_02, civ_ostet_06 | a1_inn, a1_farm, a1_smithy, a1_outskirts | 8/1 |  |  |
| `a1_farm` | Farm | 1400×360 | civ_ostet_05, civ_ostet_01, civ_ostet_04 | a1_square | 8/3 |  |  |
| `a1_smithy` | Smithy | 800×360 | civ_calais_07 | a1_square | 8/0 |  |  |
| `a1_outskirts` | Outskirts | 1200×360 |  | a1_square, a1_fork, a1_road | 10/1 |  |  |
| `a1_fork` | Woodland fork | 1100×360 | yarth | a1_outskirts, a1_hunt, a1_orepath, a1_cave | 11/1 |  |  |
| `a1_hunt` | Hunting grounds | 1300×360 |  | a1_fork | 12/2 |  |  |
| `a1_orepath` | Ore road | 1300×360 |  | a1_fork | 19/5 |  |  |
| `a1_cave` | Cave | 1100×360 |  | a1_fork | 21/4 |  |  |
| `a1_road` | The road northeast | 1500×360 | rose_av, irr_brigand, irr_bandit, irr_bandit_b, irr_bandit, irr_highwayman, irr_highwayman, irr_poacher |  | 12/4 |  |  |


## Runtime art loaded for this level (99.61 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/av_cast_atlas.webp` | 3780×1680 | 1.73 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 3974×627 | 1.76 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 4057×725 | 2.28 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 4051×822 | 3.21 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 2.25 | not_recorded |
| `art/atlases/prototype/irr_bandit_b_scene_cast_atlas.webp` | 4080×1820 | 1.25 | not_recorded |
| `art/atlases/prototype/irr_bandit_cast_atlas.webp` | 4080×3640 | 2.38 | not_recorded |
| `art/atlases/prototype/irr_bandit_scene_cast_atlas.webp` | 4080×1820 | 1.31 | not_recorded |
| `art/atlases/prototype/irr_brigand_cast_atlas.webp` | 4080×4095 | 3.69 | not_recorded |
| `art/atlases/prototype/irr_brigand_scene_cast_atlas.webp` | 4080×2730 | 2.52 | not_recorded |
| `art/atlases/prototype/irr_highwayman_cast_atlas.webp` | 4080×3600 | 2.42 | not_recorded |
| `art/atlases/prototype/irr_poacher_cast_atlas.webp` | 4080×3680 | 2.45 | not_recorded |
| `art/atlases/prototype/sub_depth_kit_atlas.webp` | 2624×504 | 0.62 | not_recorded |
| `art/atlases/prototype/sub_ecology_kit_atlas.webp` | 2187×397 | 0.6 | not_recorded |
| `art/atlases/prototype/sub_equipment_kit_atlas.webp` | 1791×200 | 0.28 | not_recorded |
| `art/atlases/prototype/sub_formations_kit_atlas.webp` | 3884×1136 | 3.02 | not_recorded |
| `art/atlases/prototype/sub_ground_kit_atlas.webp` | 1344×141 | 0.16 | not_recorded |
| `art/atlases/prototype/sub_rail_kit_atlas.webp` | 1958×214 | 0.42 | not_recorded |
| `art/atlases/prototype/sub_resources_kit_atlas.webp` | 3328×240 | 0.73 | not_recorded |
| `art/atlases/prototype/sub_structures_kit_atlas.webp` | 3846×664 | 1.37 | not_recorded |
| `art/atlases/prototype/sub_surfaces_kit_atlas.webp` | 3839×840 | 2.41 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |
| `art/atlases/prototype/yarth_cast_atlas.webp` | 3456×1632 | 0.77 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_heraldry_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/sub_depth_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_depth_kit_atlas.webp` |
| `art/atlases/prototype/sub_ecology_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_ecology_kit_atlas.webp` |
| `art/atlases/prototype/sub_equipment_kit_atlas.webp` | 9 | `ai_context/previews/environments/sub_equipment_kit_atlas.webp` |
| `art/atlases/prototype/sub_formations_kit_atlas.webp` | 21 | `ai_context/previews/environments/sub_formations_kit_atlas.webp` |
| `art/atlases/prototype/sub_ground_kit_atlas.webp` | 3 | `ai_context/previews/environments/sub_ground_kit_atlas.webp` |
| `art/atlases/prototype/sub_rail_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_rail_kit_atlas.webp` |
| `art/atlases/prototype/sub_resources_kit_atlas.webp` | 16 | `ai_context/previews/environments/sub_resources_kit_atlas.webp` |
| `art/atlases/prototype/sub_structures_kit_atlas.webp` | 13 | `ai_context/previews/environments/sub_structures_kit_atlas.webp` |
| `art/atlases/prototype/sub_surfaces_kit_atlas.webp` | 12 | `ai_context/previews/environments/sub_surfaces_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_a1_arrival` | 13 | 14 | alex, keeper, narrator, rose |  |
| `a2d_a1_farmer` | 10 | 11 | alex, farmer, narrator |  |
| `a2d_a1_hand_a` | 1 | 1 | farmhand |  |
| `a2d_a1_hand_b` | 1 | 1 | narrator |  |
| `a2d_a1_keeper` | 5 | 6 | alex, keeper |  |
| `a2d_a1_merchant` | 4 | 5 | alex, merchant |  |
| `a2d_a1_q1_after` | 15 | 17 | alex, m1_mind, m2_mind, m3_mind, narrator, rose |  |
| `a2d_a1_q1_ready` | 2 | 4 | narrator |  |
| `a2d_a1_q1_seven` | 39 | 42 | alex, alex_mind, ba, bb, bow, lead, narrator, rose, yarth_mind |  |
| `a2d_a1_rose` | 14 | 16 | alex, rose |  |
| `a2d_a1_rose2` | 4 | 4 | alex, narrator, rose |  |
| `a2d_a1_smith` | 10 | 12 | alex, narrator, smith |  |
| `a2d_a1_travel` | 1 | 1 | narrator |  |
| `a2d_a1_traveller` | 7 | 8 | alex, narrator, traveller |  |
| `a2d_a1_woman` | 8 | 10 | alex, narrator, woman |  |
| `a2d_a1_yarth` | 9 | 10 | alex, yarth |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `irr_bandit`, `irr_bandit_b`, `irr_brigand`, `irr_highwayman`, `irr_poacher`, `rose`, `yarth`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_a1_alainne <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
