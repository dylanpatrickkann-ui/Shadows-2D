# Second Camp, near Ostet (`act2_e2_ostet`) — scene context

Region: unassigned · order: 7.22 · engine key: `None` · master: `content/levels/act2_e2_ostet/act2_e2_ostet.level.json`

Party: evan · start: e2_camp · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E2, 12 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A working village, a boy who will not ask for anything, and an order that sounds like protection.

**Goal:** Keep them fed, dressed and safe.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e2_ostet.webp` (all rooms); per room `ai_context/previews/rooms/act2_e2_ostet__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e2_camp` | Second Camp: clearing | 1300×360 | haven_warlock_coat, haven_officer, haven_red_eyed_guard | e2_ostet, e2_living, e2_crest, e2_fork, e2_relay | 19/3 |  |  |
| `e2_living` | Living quarters | 1000×360 | emera, veraken | e2_camp | 12/2 |  |  |
| `e2_ostet` | Ostet: village street | 1700×360 | civ_ostet_03, civ_ostet_06, civ_ostet_08 | e2_camp | 9/0 |  |  |
| `e2_crest` | Quiet crest | 900×360 |  | e2_camp | 6/1 |  |  |
| `e2_fork` | Woodland fork | 1100×360 |  | e2_camp, e2_tower, e2_grove, e2_cave | 11/0 |  |  |
| `e2_grove` | Altered grove | 1300×360 |  | e2_fork | 16/7 |  |  |
| `e2_tower` | Wizard tower: lower rooms | 1200×360 |  | e2_fork, e2_stair | 0/1 |  |  |
| `e2_stair` | Tower stair | 1100×360 |  | e2_tower, e2_top | 1/1 |  |  |
| `e2_top` | Tower: upper chamber and roof | 1100×360 |  | e2_stair, e2_tower | 3/3 |  |  |
| `e2_cave` | Ostet cave | 1300×360 |  | e2_fork | 2/3 |  |  |
| `e2_relay` | Relay approach | 1400×360 | civ_ostet_01, civ_ostet_04 | e2_mast | 11/0 |  |  |
| `e2_mast` | Imperial relay | 1200×360 |  |  | 12/3 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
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
| `a2d_e2_rainoc` | 2 | 3 | narrator |  |
| `a2d_e2_sentry_a` | 1 | 1 | narrator |  |
| `a2d_e2_sentry_b` | 1 | 1 | narrator |  |
| `a2d_e2_tailor` | 2 | 2 | narrator |  |
| `a2d_e2_travel` | 1 | 1 | narrator |  |
| `a2d_e2_veraken` | 3 | 3 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `haven_officer`, `haven_red_eyed_guard`, `haven_warlock_coat`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e2_ostet <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
