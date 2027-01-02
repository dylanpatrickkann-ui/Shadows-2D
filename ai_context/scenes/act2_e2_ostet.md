# Second Camp, near Ostet (`act2_e2_ostet`) — scene context

Region: unassigned · order: 7.22 · engine key: `act2_e2_ostet` · master: `content/levels/act2_e2_ostet/act2_e2_ostet.level.json`

Party: evan · start: e2_camp · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E2, 12 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/; Case and his drones staged 2026-12-30, review pending

**Summary:** A working village, a boy who will not ask for anything, and an order that sounds like protection.

**Goal:** Keep them fed, dressed and safe.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e2_ostet.webp` (all rooms); per room `ai_context/previews/rooms/act2_e2_ostet__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e2_camp` | Second Camp: clearing | 1300×360 | rainoc, case, mays | e2_ostet, e2_living, e2_crest, e2_fork, e2_relay | 24/3 |  |  |
| `e2_living` | Living quarters | 1000×360 | emera, veraken | e2_camp | 12/2 |  |  |
| `e2_ostet` | Ostet: village street | 1700×360 | civ_ostet_03, civ_ostet_06, civ_ostet_08 | e2_camp | 9/0 |  |  |
| `e2_crest` | Quiet crest | 900×360 |  | e2_camp | 6/1 |  |  |
| `e2_fork` | Woodland fork | 1100×360 |  | e2_camp, e2_tower, e2_grove, e2_cave | 11/0 |  |  |
| `e2_grove` | Altered grove | 1300×360 |  | e2_fork | 16/7 |  |  |
| `e2_tower` | Wizard tower: lower rooms | 1200×360 |  | e2_fork, e2_stair | 0/1 |  |  |
| `e2_stair` | Tower stair | 1100×360 |  | e2_tower, e2_top | 1/1 |  |  |
| `e2_top` | Tower: upper chamber and roof | 1100×360 |  | e2_stair, e2_tower | 4/3 |  |  |
| `e2_cave` | Ostet cave | 1300×360 |  | e2_fork | 22/3 |  |  |
| `e2_relay` | Relay approach | 1400×360 | imperial_guard_c, imperial_guard_d | e2_mast | 11/0 |  |  |
| `e2_mast` | Imperial relay | 1200×360 |  |  | 12/3 |  |  |


## Runtime art loaded for this level (84.46 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/case_cast_atlas.webp` | 3780×3040 | 3.55 | not_recorded |
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 4057×255 | 0.61 | not_recorded |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 3977×1440 | 5.68 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/imperial_guard_march_cast_atlas.webp` | 2048×688 | 0.44 | not_recorded |
| `art/atlases/prototype/mays_cast_atlas.webp` | 4060×2520 | 1.86 | not_recorded |
| `art/atlases/prototype/rainoc_cast_atlas.webp` | 3744×1280 | 1.27 | not_recorded |
| `art/atlases/prototype/sub_depth_kit_atlas.webp` | 2624×504 | 0.62 | not_recorded |
| `art/atlases/prototype/sub_ecology_kit_atlas.webp` | 2187×397 | 0.6 | not_recorded |
| `art/atlases/prototype/sub_formations_kit_atlas.webp` | 3884×1136 | 3.02 | not_recorded |
| `art/atlases/prototype/sub_ground_kit_atlas.webp` | 1344×141 | 0.16 | not_recorded |
| `art/atlases/prototype/sub_resources_kit_atlas.webp` | 3328×240 | 0.73 | not_recorded |
| `art/atlases/prototype/sub_surfaces_kit_atlas.webp` | 3839×840 | 2.41 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 3837×388 | 1.57 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 3958×511 | 1.77 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 3839×533 | 2.09 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 32 | `ai_context/previews/environments/case_drone_kit_atlas.webp` |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/sub_depth_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_depth_kit_atlas.webp` |
| `art/atlases/prototype/sub_ecology_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_ecology_kit_atlas.webp` |
| `art/atlases/prototype/sub_formations_kit_atlas.webp` | 21 | `ai_context/previews/environments/sub_formations_kit_atlas.webp` |
| `art/atlases/prototype/sub_ground_kit_atlas.webp` | 3 | `ai_context/previews/environments/sub_ground_kit_atlas.webp` |
| `art/atlases/prototype/sub_resources_kit_atlas.webp` | 16 | `ai_context/previews/environments/sub_resources_kit_atlas.webp` |
| `art/atlases/prototype/sub_surfaces_kit_atlas.webp` | 12 | `ai_context/previews/environments/sub_surfaces_kit_atlas.webp` |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_cliffs_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_magick_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_e2_arrival` | 1 | 1 | narrator |  |
| `a2d_e2_baker` | 2 | 2 | narrator |  |
| `a2d_e2_case` | 3 | 3 | narrator |  |
| `a2d_e2_emera` | 1 | 1 | narrator |  |
| `a2d_e2_gossip` | 3 | 3 | narrator |  |
| `a2d_e2_mays` | 3 | 3 | narrator |  |
| `a2d_e2_q1_ready` | 2 | 4 | narrator |  |
| `a2d_e2_q1_report` | 1 | 1 | narrator |  |
| `a2d_e2_q4_chain` | 2 | 4 | narrator |  |
| `a2d_e2_rainoc` | 23 | 28 | evan, narrator, rainoc |  |
| `a2d_e2_sentry_a` | 1 | 1 | narrator |  |
| `a2d_e2_sentry_b` | 1 | 1 | narrator |  |
| `a2d_e2_tailor` | 2 | 2 | narrator |  |
| `a2d_e2_travel` | 1 | 1 | narrator |  |
| `a2d_e2_veraken` | 3 | 3 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`case`, `emera`, `evan`, `mays`, `rainoc`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e2_ostet <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
