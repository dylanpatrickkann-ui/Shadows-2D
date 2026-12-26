# Mireval (`act2_a5_mireval`) — scene context

Region: unassigned · order: 7.35 · engine key: `None` · master: `content/levels/act2_a5_mireval/act2_a5_mireval.level.json`

Party: alex · start: a5_inn · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of A5, 7 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Alex has never felt better. Rose has noticed.

**Goal:** North-west.

Design docs: —

Preview: `ai_context/previews/scenes/act2_a5_mireval.webp` (all rooms); per room `ai_context/previews/rooms/act2_a5_mireval__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `a5_inn` | Mireval inn | 820×360 | rose | a5_market | 13/5 |  |  |
| `a5_market` | Mireval market | 1800×360 | civ_calais_09, civ_calais_08 | a5_inn, a5_trails, a5_road | 8/3 |  |  |
| `a5_trails` | Countryside trails | 1500×360 | civ_ostet_08 | a5_market, a5_race, a5_temple | 7/2 |  |  |
| `a5_race` | Race course | 2000×360 |  | a5_trails | 7/2 |  |  |
| `a5_temple` | Ruined temple | 1300×360 |  | a5_trails | 4/4 |  |  |
| `a5_road` | North-west road | 1400×360 |  | a5_market, a5_gate | 13/3 |  |  |
| `a5_gate` | Imperial checkpoint | 1700×360 | rose |  | 16/5 |  |  |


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
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_a5_arrival` | 1 | 1 | narrator |  |
| `a2d_a5_entertainer` | 2 | 2 | narrator |  |
| `a2d_a5_merchant` | 2 | 2 | narrator |  |
| `a2d_a5_q1_partner` | 2 | 4 | narrator |  |
| `a2d_a5_q2_choice` | 1 | 1 | narrator | act2_a5_warden_devoured, act2_a5_warden_spared |
| `a2d_a5_q2_ready` | 2 | 4 | narrator |  |
| `a2d_a5_q2_stop` | 1 | 2 | narrator |  |
| `a2d_a5_q2_wolf` | 1 | 3 | narrator |  |
| `a2d_a5_racer` | 3 | 3 | narrator |  |
| `a2d_a5_rose` | 2 | 2 | narrator |  |
| `a2d_a5_rose2` | 1 | 1 | narrator |  |
| `a2d_a5_travel` | 1 | 1 | narrator |  |
| `a2d_a5_yarth` | 2 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_a5_mireval <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
