# Alainne: arrival (`act2_alainne_arrival`) — scene context

Region: unassigned · order: 7.05 · engine key: `act2_alainne_arrival` · master: `content/levels/act2_alainne_arrival/act2_alainne_arrival.level.json`

Party: alex · start: av_edge · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.08, 3 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Alex half carries Rose out of the forest and into Alainne, plays the hostage taker badly, and keeps to the lantern light because his eyes glow.

**Goal:** Find her somewhere to lie down.

Design docs: `design/levels/act2/2_08_alainne_arrival.md`

Preview: `ai_context/previews/scenes/act2_alainne_arrival.webp` (all rooms); per room `ai_context/previews/rooms/act2_alainne_arrival__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `av_edge` | Edge of the forest | 1300×360 | rose | av_village | 12/2 |  |  |
| `av_village` | Alainne: village street | 1500×360 | civ_ostet_02, civ_ostet_05 | av_edge, av_tavern | 7/2 |  |  |
| `av_tavern` | Alainne: tavern | 800×360 | civ_ostet_07 | av_village | 11/2 |  |  |


## Runtime art loaded for this level (35.44 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 3974×627 | 1.76 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_heraldry_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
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
| `a2d_av_arrival` | 1 | 2 | narrator |  |
| `a2d_av_arrival_eyes` | 1 | 2 | narrator |  |
| `a2d_av_arrival_stairs` | 1 | 2 | narrator |  |
| `a2d_av_arrival_table` | 1 | 3 | narrator |  |
| `a2d_av_keeper` | 1 | 1 | narrator |  |
| `a2d_av_rose` | 2 | 2 | narrator |  |
| `a2d_av_villager_a` | 1 | 1 | narrator |  |
| `a2d_av_villager_b` | 1 | 1 | narrator |  |
| `a2d_av_yarth` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alainne_arrival <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
