# Fourth Camp (`act2_e4_fourth_camp`) — scene context

Region: unassigned · order: 7.24 · engine key: `act2_e4_fourth_camp` · master: `content/levels/act2_e4_fourth_camp/act2_e4_fourth_camp.level.json`

Party: evan · start: e4_trail · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E4, 11 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/; Case and his drones staged 2026-12-30, review pending

**Summary:** A deer, a hunt that is really a hunt, a portrait, a television, and a night watch.

**Goal:** Be useful.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e4_fourth_camp.webp` (all rooms); per room `ai_context/previews/rooms/act2_e4_fourth_camp__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e4_trail` | On the march | 1200×360 |  | e4_camp | 9/2 |  |  |
| `e4_camp` | Fourth Camp: clearing | 1300×360 | rainoc, case, mays | e4_town, e4_living, e4_hunt, e4_abbeyroad, e4_watch | 23/2 |  |  |
| `e4_living` | Living quarters | 1000×360 | emera, veraken | e4_camp | 12/2 |  |  |
| `e4_town` | Settlement (name open) | 1600×360 | civ_ostet_04, civ_ostet_01 | e4_camp, e4_guild | 7/1 |  |  |
| `e4_guild` | Artisans' guild | 900×360 | civ_ardenne_02, civ_ardenne_06 | e4_town | 7/1 |  |  |
| `e4_hunt` | Hunting ground | 1300×360 |  | e4_camp, e4_den | 12/1 |  |  |
| `e4_den` | The clearing | 1300×360 |  | e4_hunt | 12/2 |  |  |
| `e4_abbeyroad` | Abbey road | 1000×360 |  | e4_camp, e4_abbey | 6/1 |  |  |
| `e4_abbey` | Ruined abbey | 1300×360 |  | e4_abbeyroad, e4_pinnacle | 1/2 |  |  |
| `e4_pinnacle` | Abbey pinnacle | 1100×360 |  | e4_abbey, e4_abbeyroad | 3/2 |  |  |
| `e4_watch` | Watch position | 1000×360 |  |  | 1/3 |  |  |


## Runtime art loaded for this level (64.17 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/case_cast_atlas.webp` | 3780×3040 | 3.55 | not_recorded |
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 4057×255 | 0.61 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/mays_cast_atlas.webp` | 4060×2520 | 1.86 | not_recorded |
| `art/atlases/prototype/rainoc_cast_atlas.webp` | 3744×1280 | 1.27 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 3837×388 | 1.57 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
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
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_cliffs_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_e4_arrival` | 1 | 1 | narrator |  |
| `a2d_e4_artisan` | 2 | 2 | narrator |  |
| `a2d_e4_case` | 4 | 4 | narrator |  |
| `a2d_e4_emera` | 1 | 1 | narrator |  |
| `a2d_e4_mays` | 3 | 3 | narrator | disc_017_found |
| `a2d_e4_mother` | 3 | 3 | narrator | act2_e4_portrait_paid |
| `a2d_e4_porter` | 1 | 1 | narrator |  |
| `a2d_e4_q0_deer` | 1 | 3 | narrator |  |
| `a2d_e4_q1_ready` | 2 | 4 | narrator |  |
| `a2d_e4_q1_rebuke` | 1 | 2 | narrator |  |
| `a2d_e4_q1_scout` | 2 | 4 | narrator |  |
| `a2d_e4_rainoc` | 3 | 3 | narrator |  |
| `a2d_e4_recruit` | 2 | 2 | narrator |  |
| `a2d_e4_travel` | 1 | 1 | narrator |  |
| `a2d_e4_veraken` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`case`, `emera`, `evan`, `mays`, `rainoc`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e4_fourth_camp <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
