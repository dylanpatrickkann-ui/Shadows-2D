# First Camp (`act2_e1_first_camp`) — scene context

Region: unassigned · order: 7.21 · engine key: `None` · master: `content/levels/act2_e1_first_camp/act2_e1_first_camp.level.json`

Party: evan · start: e1_road · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E1, 10 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Rainoc, Case and Mays take in Evan, Emera and Veraken near the ruins of Couronne.

**Goal:** Find your feet among the warlocks.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e1_first_camp.webp` (all rooms); per room `ai_context/previews/rooms/act2_e1_first_camp__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e1_road` | Forest road | 1300×360 |  | e1_camp | 11/3 |  |  |
| `e1_camp` | First Camp: clearing | 1300×360 | haven_warlock_coat, haven_officer, haven_red_eyed_guard, haven_enlisted_guard | e1_ground, e1_living, e1_fork | 16/1 |  |  |
| `e1_ground` | Training ground | 1200×360 |  | e1_camp | 12/5 |  |  |
| `e1_living` | Living quarters | 1000×360 | emera, veraken | e1_camp | 13/3 |  |  |
| `e1_fork` | Woodland fork | 1100×360 |  | e1_camp, e1_wreck, e1_grove, e1_outskirts | 11/0 |  |  |
| `e1_wreck` | Downed drone | 1300×360 |  | e1_fork | 14/4 |  |  |
| `e1_grove` | Elemental grove | 1300×360 |  | e1_fork | 13/4 |  |  |
| `e1_outskirts` | Couronne outskirts | 1200×360 |  | e1_fork, e1_streets | 7/4 |  |  |
| `e1_streets` | Ruined streets | 1400×360 |  | e1_outskirts, e1_temple | 12/3 |  |  |
| `e1_temple` | Abandoned temple | 1000×360 |  | e1_streets | 3/5 |  |  |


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
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_e1_arrival` | 1 | 1 | narrator |  |
| `a2d_e1_case` | 3 | 3 | narrator |  |
| `a2d_e1_emera` | 1 | 1 | narrator |  |
| `a2d_e1_mays` | 3 | 3 | narrator |  |
| `a2d_e1_q0_rainoc` | 1 | 2 | narrator |  |
| `a2d_e1_q1_praise` | 1 | 1 | narrator |  |
| `a2d_e1_q1_ready` | 2 | 4 | narrator |  |
| `a2d_e1_quartermaster` | 2 | 2 | narrator |  |
| `a2d_e1_rainoc` | 3 | 3 | narrator |  |
| `a2d_e1_travel` | 1 | 1 | narrator |  |
| `a2d_e1_veraken` | 3 | 5 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `haven_enlisted_guard`, `haven_officer`, `haven_red_eyed_guard`, `haven_warlock_coat`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e1_first_camp <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
