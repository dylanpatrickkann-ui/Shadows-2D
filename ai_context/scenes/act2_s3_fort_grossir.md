# Fort Grossir (`act2_s3_fort_grossir`) — scene context

Region: unassigned · order: 7.43 · engine key: `act2_s3_fort_grossir` · master: `content/levels/act2_s3_fort_grossir/act2_s3_fort_grossir.level.json`

Party: sophetia · start: s3_yard · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of S3, 11 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Haven isn't trying to take the fort. It is trying to make everyone in it tired.

**Goal:** Hold the fort.

Design docs: —

Preview: `ai_context/previews/scenes/act2_s3_fort_grossir.webp` (all rooms); per room `ai_context/previews/rooms/act2_s3_fort_grossir__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `s3_yard` | Central courtyard | 1700×360 | tulio, gretta, civ_ardenne_02 | s3_command, s3_barracks, s3_towers, s3_gate, s3_siege | 16/1 |  |  |
| `s3_command` | Command quarters | 900×360 | civ_ardenne_09 | s3_yard | 6/7 |  |  |
| `s3_barracks` | Barracks and infirmary | 1200×360 | civ_ardenne_10, civ_ardenne_05 | s3_yard, s3_tunnels | 9/0 |  |  |
| `s3_tunnels` | Maintenance tunnels | 1300×360 |  | s3_barracks, s3_stores | 1/3 |  |  |
| `s3_stores` | Storerooms | 1000×360 |  | s3_tunnels | 1/2 |  |  |
| `s3_towers` | Defensive towers | 1100×360 | civ_ardenne_01 | s3_yard, s3_wards | 1/0 |  |  |
| `s3_wards` | Ward chamber | 1000×360 |  | s3_towers, s3_yard | 3/1 |  |  |
| `s3_gate` | Outer gate | 1300×360 |  | s3_yard, s3_watch | 12/1 |  |  |
| `s3_watch` | Damaged watchpost | 1300×360 | civ_ostet_01, civ_ardenne_10 | s3_gate | 6/3 |  |  |
| `s3_siege` | The wall, under attack | 1500×360 |  | s3_arena | 13/2 |  |  |
| `s3_arena` | Siege platform | 1500×360 |  |  | 12/2 |  |  |


## Runtime art loaded for this level (47.28 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 3977×1440 | 5.68 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_s3_arrival` | 1 | 1 | narrator |  |
| `a2d_s3_gretta` | 1 | 1 | narrator |  |
| `a2d_s3_officer` | 4 | 5 | narrator |  |
| `a2d_s3_q1_after` | 1 | 2 | narrator |  |
| `a2d_s3_q1_ready` | 2 | 4 | narrator |  |
| `a2d_s3_quartermaster` | 2 | 2 | narrator |  |
| `a2d_s3_recruit` | 1 | 1 | narrator |  |
| `a2d_s3_scout` | 1 | 1 | narrator |  |
| `a2d_s3_surgeon` | 3 | 3 | narrator |  |
| `a2d_s3_travel` | 1 | 1 | narrator |  |
| `a2d_s3_tulio` | 1 | 1 | narrator |  |
| `a2d_s3_veteran` | 3 | 3 | narrator |  |
| `a2d_s3_wardmage` | 3 | 3 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_s3_fort_grossir <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
