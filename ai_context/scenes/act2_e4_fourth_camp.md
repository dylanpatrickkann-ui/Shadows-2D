# Fourth Camp (`act2_e4_fourth_camp`) — scene context

Region: unassigned · order: 7.24 · engine key: `None` · master: `content/levels/act2_e4_fourth_camp/act2_e4_fourth_camp.level.json`

Party: evan · start: e4_trail · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E4, 11 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A deer, a hunt that is really a hunt, a portrait, a television, and a night watch.

**Goal:** Be useful.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e4_fourth_camp.webp` (all rooms); per room `ai_context/previews/rooms/act2_e4_fourth_camp__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e4_trail` | On the march | 1200×360 |  | e4_camp | 9/2 |  |  |
| `e4_camp` | Fourth Camp: clearing | 1300×360 | haven_warlock_coat, haven_officer, haven_red_eyed_guard | e4_town, e4_living, e4_hunt, e4_abbeyroad, e4_watch | 19/2 |  |  |
| `e4_living` | Living quarters | 1000×360 | emera, veraken | e4_camp | 12/2 |  |  |
| `e4_town` | Settlement (name open) | 1600×360 | civ_ostet_04, civ_ostet_01 | e4_camp, e4_guild | 7/1 |  |  |
| `e4_guild` | Artisans' guild | 900×360 | civ_ardenne_02, civ_ardenne_06 | e4_town | 7/1 |  |  |
| `e4_hunt` | Hunting ground | 1300×360 |  | e4_camp, e4_den | 12/1 |  |  |
| `e4_den` | The clearing | 1300×360 |  | e4_hunt | 12/2 |  |  |
| `e4_abbeyroad` | Abbey road | 1000×360 |  | e4_camp, e4_abbey | 6/1 |  |  |
| `e4_abbey` | Ruined abbey | 1300×360 |  | e4_abbeyroad, e4_pinnacle | 1/2 |  |  |
| `e4_pinnacle` | Abbey pinnacle | 1100×360 |  | e4_abbey, e4_abbeyroad | 2/2 |  |  |
| `e4_watch` | Watch position | 1000×360 |  |  | 1/3 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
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

`emera`, `evan`, `haven_officer`, `haven_red_eyed_guard`, `haven_warlock_coat`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e4_fourth_camp <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
