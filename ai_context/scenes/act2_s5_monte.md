# Captain Monte's Encampment (`act2_s5_monte`) — scene context

Region: unassigned · order: 7.45 · engine key: `act2_s5_monte` · master: `content/levels/act2_s5_monte/act2_s5_monte.level.json`

Party: sophetia · start: s5_ride · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of S5, 9 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** An army is gathering at Kantsville, and that is the worst thing it could do.

**Goal:** Find out what he is going to do.

Design docs: —

Preview: `ai_context/previews/scenes/act2_s5_monte.webp` (all rooms); per room `ai_context/previews/rooms/act2_s5_monte__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `s5_ride` | On the road | 1300×360 | civ_ostet_05 | s5_camp | 5/1 |  |  |
| `s5_camp` | Monte's encampment | 1700×360 | imperial_guard_c, civ_ardenne_02, civ_ardenne_09 | s5_quarters, s5_research, s5_command, s5_hills, s5_settlement | 17/0 |  |  |
| `s5_quarters` | Companions' quarters | 1000×360 | tulio, gretta | s5_camp | 10/4 |  |  |
| `s5_research` | Research tent | 1000×360 | civ_ardenne_03 | s5_camp | 10/2 |  |  |
| `s5_command` | Command tent | 900×360 | imperial_guard_d, civ_ardenne_09 | s5_camp | 9/4 |  |  |
| `s5_hills` | Leyline viewpoint, west | 1200×360 |  | s5_camp, s5_ridge, s5_lab | 6/1 |  |  |
| `s5_ridge` | Leyline viewpoint, ridge | 1000×360 |  | s5_hills | 8/1 |  |  |
| `s5_lab` | Scholar's laboratory | 1100×360 |  | s5_hills | 9/2 |  |  |
| `s5_settlement` | Affected settlement | 1500×360 |  | s5_camp | 4/5 |  |  |


## Runtime art loaded for this level (62.91 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 3977×1440 | 5.68 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/imperial_guard_march_cast_atlas.webp` | 2048×688 | 0.44 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 3837×388 | 1.57 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 3839×533 | 2.09 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_cliffs_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_s5_arrival` | 1 | 1 | narrator |  |
| `a2d_s5_assistant` | 3 | 3 | narrator |  |
| `a2d_s5_gretta` | 2 | 2 | narrator |  |
| `a2d_s5_monte` | 1 | 1 | narrator |  |
| `a2d_s5_q1_invite` | 1 | 3 | narrator |  |
| `a2d_s5_q5_map` | 2 | 5 | narrator |  |
| `a2d_s5_q5_ready` | 2 | 4 | narrator |  |
| `a2d_s5_q5_ride` | 1 | 1 | narrator |  |
| `a2d_s5_quartermaster` | 2 | 2 | narrator |  |
| `a2d_s5_rancher` | 2 | 2 | narrator |  |
| `a2d_s5_scoutleader` | 3 | 3 | narrator |  |
| `a2d_s5_sergeant` | 2 | 2 | narrator |  |
| `a2d_s5_soldier` | 1 | 1 | narrator |  |
| `a2d_s5_travel` | 1 | 1 | narrator |  |
| `a2d_s5_tulio` | 3 | 3 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_s5_monte <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
