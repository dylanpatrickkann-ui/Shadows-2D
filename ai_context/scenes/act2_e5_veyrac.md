# Fifth Camp, near Veyrac (`act2_e5_veyrac`) — scene context

Region: unassigned · order: 7.25 · engine key: `act2_e5_veyrac` · master: `content/levels/act2_e5_veyrac/act2_e5_veyrac.level.json`

Party: evan · start: e5_camp · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E5, 9 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/; Case and his drones staged 2026-12-30, review pending

**Summary:** Mays names the Gate, a knight refuses to turn around, and a boy decides who Evan is.

**Goal:** Work out what you want.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e5_veyrac.webp` (all rooms); per room `ai_context/previews/rooms/act2_e5_veyrac__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e5_camp` | Fifth Camp: clearing | 1300×360 | rainoc, case, mays | e5_veyrac, e5_living, e5_tent, e5_field, e5_woods | 25/3 |  |  |
| `e5_living` | Living quarters | 1100×360 | emera, veraken | e5_camp | 12/6 |  |  |
| `e5_tent` | Mays's tent | 760×360 | mays | e5_camp | 0/1 |  |  |
| `e5_veyrac` | Veyrac | 1600×360 |  | e5_camp, e5_school, e5_empty | 6/0 |  |  |
| `e5_school` | Village school | 760×360 | civ_ostet_06, civ_ostet_08 | e5_veyrac | 11/1 |  |  |
| `e5_empty` | Abandoned building | 1000×360 |  | e5_veyrac | 4/4 |  |  |
| `e5_field` | Battlefield wreckage | 1300×360 |  | e5_camp | 8/5 |  |  |
| `e5_woods` | Woodland road | 1300×360 |  | e5_camp, e5_road | 12/2 |  |  |
| `e5_road` | The road | 1400×360 |  | e5_woods | 11/3 |  |  |


## Runtime art loaded for this level (65.28 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/case_cast_atlas.webp` | 3780×3040 | 3.55 | not_recorded |
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 4057×255 | 0.61 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/mays_cast_atlas.webp` | 4060×2520 | 1.86 | not_recorded |
| `art/atlases/prototype/rainoc_cast_atlas.webp` | 3744×1280 | 1.27 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 32 | `ai_context/previews/environments/case_drone_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_e5_arrival` | 1 | 1 | narrator |  |
| `a2d_e5_case` | 4 | 4 | narrator |  |
| `a2d_e5_child` | 1 | 1 | narrator |  |
| `a2d_e5_emera` | 2 | 2 | narrator |  |
| `a2d_e5_mays` | 1 | 1 | narrator |  |
| `a2d_e5_mays2` | 1 | 1 | narrator |  |
| `a2d_e5_q1_pitch` | 2 | 5 | narrator |  |
| `a2d_e5_q2_before` | 3 | 9 | narrator |  |
| `a2d_e5_q2_mercy` | 3 | 9 | narrator |  |
| `a2d_e5_q5_decide` | 1 | 2 | narrator |  |
| `a2d_e5_q5_gift` | 1 | 2 | narrator |  |
| `a2d_e5_q5_guard` | 1 | 1 | narrator |  |
| `a2d_e5_q5_ready` | 2 | 4 | narrator |  |
| `a2d_e5_q5_skatepark` | 1 | 2 | narrator |  |
| `a2d_e5_rainoc` | 6 | 14 | narrator |  |
| `a2d_e5_teacher` | 4 | 4 | narrator |  |
| `a2d_e5_travel` | 1 | 1 | narrator |  |
| `a2d_e5_veraken` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`case`, `emera`, `evan`, `mays`, `rainoc`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e5_veyrac <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
