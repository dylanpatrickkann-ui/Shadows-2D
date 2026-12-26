# Alainne (`act2_a1_alainne`) — scene context

Region: unassigned · order: 7.31 · engine key: `None` · master: `content/levels/act2_a1_alainne/act2_a1_alainne.level.json`

Party: alex · start: a1_room · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of A1, 11 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A city kid, an injured hostage who explains everything, and a village that works for a living.

**Goal:** Get enough together to leave.

Design docs: —

Preview: `ai_context/previews/scenes/act2_a1_alainne.webp` (all rooms); per room `ai_context/previews/rooms/act2_a1_alainne__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `a1_room` | Alainne inn: Rose's room | 760×360 | rose | a1_inn | 13/5 |  |  |
| `a1_inn` | Alainne inn: common room | 800×360 | civ_ostet_07, civ_calais_05 | a1_room, a1_square | 12/1 |  |  |
| `a1_square` | Village square | 1700×360 | civ_ostet_02, civ_ostet_06 | a1_inn, a1_farm, a1_smithy, a1_outskirts | 8/1 |  |  |
| `a1_farm` | Farm | 1400×360 | civ_ostet_05, civ_ostet_01, civ_ostet_04 | a1_square | 8/3 |  |  |
| `a1_smithy` | Smithy | 800×360 | civ_calais_07 | a1_square | 8/0 |  |  |
| `a1_outskirts` | Outskirts | 1200×360 |  | a1_square, a1_fork, a1_road | 10/1 |  |  |
| `a1_fork` | Woodland fork | 1100×360 |  | a1_outskirts, a1_hunt, a1_orepath, a1_cave | 12/1 |  |  |
| `a1_hunt` | Hunting grounds | 1300×360 |  | a1_fork | 12/2 |  |  |
| `a1_orepath` | Ore road | 1300×360 |  | a1_fork | 14/5 |  |  |
| `a1_cave` | Cave | 1100×360 |  | a1_fork | 4/4 |  |  |
| `a1_road` | The road south | 1500×360 | rose |  | 12/4 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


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
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_a1_arrival` | 2 | 4 | narrator |  |
| `a2d_a1_farmer` | 3 | 3 | narrator |  |
| `a2d_a1_hand_a` | 1 | 1 | narrator |  |
| `a2d_a1_hand_b` | 1 | 1 | narrator |  |
| `a2d_a1_keeper` | 2 | 2 | narrator |  |
| `a2d_a1_merchant` | 2 | 2 | narrator |  |
| `a2d_a1_q1_after` | 1 | 2 | narrator |  |
| `a2d_a1_q1_ready` | 2 | 4 | narrator |  |
| `a2d_a1_q1_seven` | 1 | 3 | narrator |  |
| `a2d_a1_rose` | 2 | 3 | narrator |  |
| `a2d_a1_rose2` | 1 | 1 | narrator |  |
| `a2d_a1_smith` | 3 | 3 | narrator |  |
| `a2d_a1_travel` | 1 | 1 | narrator |  |
| `a2d_a1_traveller` | 2 | 2 | narrator |  |
| `a2d_a1_woman` | 3 | 3 | narrator |  |
| `a2d_a1_yarth` | 4 | 4 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_a1_alainne <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
