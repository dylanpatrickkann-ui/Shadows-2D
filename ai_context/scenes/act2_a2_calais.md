# Calais (`act2_a2_calais`) — scene context

Region: unassigned · order: 7.32 · engine key: `act2_a2_calais` · master: `content/levels/act2_a2_calais/act2_a2_calais.level.json`

Party: alex · start: a2_room · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of A2, 10 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A better inn, a worse conscience, a hedge mage, and the man who comes for her.

**Goal:** Find someone who can help Rose.

Design docs: —

Preview: `ai_context/previews/scenes/act2_a2_calais.webp` (all rooms); per room `ai_context/previews/rooms/act2_a2_calais__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `a2_room` | Calais inn: room | 760×360 | rose | a2_inn | 12/4 |  |  |
| `a2_inn` | Calais inn: common room | 800×360 | civ_calais_01 | a2_room, a2_market | 11/0 |  |  |
| `a2_market` | Calais market | 1800×360 | civ_calais_07, civ_calais_08 | a2_inn, a2_fields, a2_junction, a2_cottage | 6/0 |  |  |
| `a2_fields` | Shepherd's fields | 1500×360 | civ_calais_04 | a2_market | 11/6 |  |  |
| `a2_junction` | Woodland junction | 1100×360 | yarth | a2_market, a2_cache, a2_predator, a2_smugglers | 12/3 |  |  |
| `a2_cache` | Bandit camp | 1300×360 |  | a2_junction | 6/2 |  |  |
| `a2_predator` | Predator woods | 1400×360 |  | a2_junction | 13/4 |  |  |
| `a2_smugglers` | Smugglers' hideout | 1400×360 |  | a2_junction, a2_market | 3/4 |  |  |
| `a2_cottage` | Hedge mage's cottage | 1200×360 | civ_ardenne_01 | a2_market, a2_ground | 4/3 |  |  |
| `a2_ground` | Elemental grounds | 1300×360 |  | a2_cottage | 13/3 |  |  |


## Runtime art loaded for this level (58.48 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 3974×627 | 1.76 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 2.25 | not_recorded |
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
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_heraldry_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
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
| `a2d_a2_arrival` | 2 | 4 | narrator |  |
| `a2d_a2_keeper` | 1 | 1 | narrator |  |
| `a2d_a2_mage` | 2 | 2 | narrator |  |
| `a2d_a2_merchant` | 2 | 2 | narrator |  |
| `a2d_a2_q1_caught` | 1 | 1 | narrator |  |
| `a2d_a2_q1_ready` | 2 | 4 | narrator |  |
| `a2d_a2_q1_treat` | 1 | 3 | narrator |  |
| `a2d_a2_rose` | 2 | 2 | narrator |  |
| `a2d_a2_shepherd` | 3 | 3 | narrator |  |
| `a2d_a2_trader` | 3 | 3 | narrator |  |
| `a2d_a2_travel` | 1 | 1 | narrator |  |
| `a2d_a2_yarth` | 4 | 4 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`, `yarth`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_a2_calais <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
