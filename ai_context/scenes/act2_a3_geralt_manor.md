# Abandoned Geralt Manor (`act2_a3_geralt_manor`) — scene context

Region: unassigned · order: 7.33 · engine key: `act2_a3_geralt_manor` · master: `content/levels/act2_a3_geralt_manor/act2_a3_geralt_manor.level.json`

Party: alex · start: a3_hall · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of A3, 9 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Four walls, mostly. People in the woods who taught themselves. The Church, close behind.

**Goal:** Get Rose somewhere with walls.

Design docs: —

Preview: `ai_context/previews/scenes/act2_a3_geralt_manor.webp` (all rooms); per room `ai_context/previews/rooms/act2_a3_geralt_manor__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `a3_hall` | Manor: entrance hall | 1200×360 | yarth | a3_living, a3_wing, a3_grounds | 1/1 |  |  |
| `a3_living` | Manor: living quarters | 900×360 | rose | a3_hall, a3_storage | 15/5 |  |  |
| `a3_storage` | Manor: storage | 800×360 |  | a3_living | 1/1 |  |  |
| `a3_wing` | Manor: sealed wing | 1200×360 |  | a3_hall | 5/5 |  |  |
| `a3_grounds` | Manor grounds | 1300×360 |  | a3_hall, a3_junction | 6/2 |  |  |
| `a3_junction` | Woodland junction | 1100×360 |  | a3_grounds, a3_anomaly, a3_trail, a3_village | 11/0 |  |  |
| `a3_anomaly` | A matter of seconds | 1300×360 |  | a3_junction | 14/4 |  |  |
| `a3_trail` | Apprentice's trail | 1300×360 |  | a3_junction | 13/4 |  |  |
| `a3_village` | Hidden community | 1400×360 | civ_ardenne_01, civ_ardenne_03, civ_ardenne_06, civ_ardenne_08 | a3_junction | 11/5 |  |  |


## Runtime art loaded for this level (49.31 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_domestic_kit_atlas.webp` | 4067×594 | 2.03 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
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
| `art/atlases/prototype/imp_domestic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_domestic_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_a3_apprentice` | 1 | 1 | narrator |  |
| `a2d_a3_arrival` | 2 | 5 | narrator |  |
| `a2d_a3_healer` | 3 | 3 | narrator |  |
| `a2d_a3_mage_a` | 2 | 2 | narrator |  |
| `a2d_a3_mage_b` | 2 | 2 | narrator |  |
| `a2d_a3_q1_found` | 1 | 2 | narrator |  |
| `a2d_a3_q1_heal` | 1 | 1 | narrator |  |
| `a2d_a3_q1_ready` | 2 | 4 | narrator |  |
| `a2d_a3_q1_spare` | 1 | 2 | narrator |  |
| `a2d_a3_rose` | 4 | 4 | narrator |  |
| `a2d_a3_travel` | 1 | 1 | narrator |  |
| `a2d_a3_yarth` | 4 | 4 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`, `yarth`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_a3_geralt_manor <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
