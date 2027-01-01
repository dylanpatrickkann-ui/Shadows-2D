# Alainne: arrival (`act2_alainne_arrival`) — scene context

Region: unassigned · order: 7.05 · engine key: `act2_alainne_arrival` · master: `content/levels/act2_alainne_arrival/act2_alainne_arrival.level.json`

Party: alex · start: av_edge · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=partial, tested=2026-12-30: 2.08 approved staging; 2027-01-01 optional forest greybox and first canid-affinity scene; limited AI runtime checks pass; full level playtest pending

**Summary:** Alex lands in the Empire with a hostage who can barely walk, finds a village, a tavern and a direction, and lets Rose talk him out of a fight.

**Goal:** Look for a way out of the plains.

Design docs: —

Preview: `ai_context/previews/scenes/act2_alainne_arrival.webp` (all rooms); per room `ai_context/previews/rooms/act2_alainne_arrival__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `av_edge` | Edge of the forest | 925.6×360 | rose_av, yarth | av_forest_trail | 1/3 |  |  |
| `av_forest_trail` | Forest trail | 900×360 |  | av_village, av_edge, av_forest_glade | 0/2 |  |  |
| `av_forest_glade` | Woodland glade | 950×360 |  | av_forest_trail, av_forest_den | 0/4 |  |  |
| `av_forest_den` | Rocky den | 720×360 |  | av_forest_glade | 0/1 |  |  |
| `av_village` | Alainne: village street | 925.6×360 | civ_ostet_02, civ_ostet_05 | av_forest_trail, av_tavern | 3/1 |  |  |
| `av_tavern` | Alainne: tavern | 422.7×360 | civ_ostet_07, civ_ostet_03, civ_ostet_01, civ_ostet_06 | av_village | 6/4 |  |  |


## Runtime art loaded for this level (22.8 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/av_cast_atlas.webp` | 3780×1680 | 1.73 | not_recorded |
| `art/atlases/prototype/av_kit_atlas.webp` | 4048×1586 | 5.36 | not_recorded |
| `art/atlases/prototype/hx_kit_atlas.webp` | 3809×506 | 0.94 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/xd_cast_atlas.webp` | 4000×780 | 0.94 | not_recorded |
| `art/atlases/prototype/yarth_cast_atlas.webp` | 3456×1632 | 0.77 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/av_kit_atlas.webp` | 3 | `ai_context/previews/environments/av_kit_atlas.webp` |
| `art/atlases/prototype/hx_kit_atlas.webp` | 16 | `ai_context/previews/environments/hx_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_av_arrival` | 26 | 27 | alex, narrator, rose |  |
| `a2d_av_arrival_carry` | 4 | 4 | alex, narrator, rose |  |
| `a2d_av_arrival_inside` | 6 | 6 | alex, narrator, rose, yarth_mind |  |
| `a2d_av_arrival_lantern` | 18 | 23 | alex, keeper, narrator, rose |  |
| `a2d_av_arrival_scout` | 10 | 11 | alex, narrator, rose, yarth |  |
| `a2d_av_arrival_stairs` | 6 | 6 | alex, narrator, rose |  |
| `a2d_av_arrival_table` | 23 | 27 | alex, narrator, rose |  |
| `a2d_av_arrival_village` | 6 | 8 | alex, narrator, rose |  |
| `a2d_av_forest_hunt` | 4 | 4 | alex, rose |  |
| `a2d_av_forest_wolf` | 8 | 8 | alex, rose |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`, `yarth`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alainne_arrival <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
