# First Camp (`act2_e1_first_camp`) — scene context

Region: unassigned · order: 7.21 · engine key: `act2_e1_first_camp` · master: `content/levels/act2_e1_first_camp/act2_e1_first_camp.level.json`

Party: evan · start: e1_road · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E1, 10 rooms, 6 quests; placeholder text and stand-ins; needs in design/levels/act2/; Case and his drones staged 2026-12-30, review pending

**Summary:** Rainoc, Case and Mays take in Evan, Emera and Veraken near the ruins of Couronne.

**Goal:** Find your feet among the warlocks.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e1_first_camp.webp` (all rooms); per room `ai_context/previews/rooms/act2_e1_first_camp__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e1_road` | Forest road | 1300×360 | emera, veraken, civ_calais_04, imperial_guard, imperial_guard_b, rainoc | e1_camp | 12/3 |  |  |
| `e1_camp` | First Camp: clearing | 1300×360 | rainoc, case, mays, haven_enlisted_guard, emera, veraken | e1_ground, e1_living, e1_fork | 21/3 |  |  |
| `e1_ground` | Training ground | 1200×360 | rainoc | e1_camp | 12/5 |  |  |
| `e1_living` | Living quarters | 1000×360 | emera, veraken | e1_camp | 13/3 |  |  |
| `e1_fork` | Woodland fork | 1100×360 |  | e1_camp, e1_wreck, e1_grove, e1_outskirts | 11/0 |  |  |
| `e1_wreck` | Downed drone | 1300×360 |  | e1_fork | 18/4 |  |  |
| `e1_grove` | Elemental grove | 1300×360 |  | e1_fork | 13/4 |  |  |
| `e1_outskirts` | Couronne outskirts | 1200×360 |  | e1_fork, e1_streets | 7/4 |  |  |
| `e1_streets` | Ruined streets | 1400×360 |  | e1_outskirts, e1_temple | 12/3 |  |  |
| `e1_temple` | Abandoned temple | 1000×360 |  | e1_streets | 3/5 |  |  |


## Runtime art loaded for this level (85.95 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/case_cast_atlas.webp` | 3780×3040 | 3.55 | not_recorded |
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 4057×255 | 0.61 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 1.62 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/haven_military_cast_atlas.webp` | 4032×2688 | 1.53 | not_recorded |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 3977×1440 | 5.68 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/imperial_guard_cast_atlas.webp` | 3520×3096 | 1.84 | not_recorded |
| `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 2.25 | not_recorded |
| `art/atlases/prototype/mays_cast_atlas.webp` | 4060×2520 | 1.86 | not_recorded |
| `art/atlases/prototype/rainoc_blades_cast_atlas.webp` | 3920×1760 | 1.28 | not_recorded |
| `art/atlases/prototype/rainoc_cast_atlas.webp` | 3744×1280 | 1.27 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-10.png` | 2172×724 | 2.86 | approved_source |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/case_drone_kit_atlas.webp` | 32 | `ai_context/previews/environments/case_drone_kit_atlas.webp` |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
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
| `a2d_e1_arrival` | 43 | 48 | emera, evan, father, narrator, sa, sky_mind, veraken |  |
| `a2d_e1_case` | 13 | 15 | case, evan, narrator |  |
| `a2d_e1_emera` | 7 | 10 | emera, evan |  |
| `a2d_e1_mays` | 13 | 14 | evan, mays, narrator |  |
| `a2d_e1_q0_camp` | 24 | 29 | case, emera, evan, mays, narrator, rainoc, veraken |  |
| `a2d_e1_q0_rainoc` | 20 | 22 | cap, emera, evan, evan_mind, narrator, rainoc |  |
| `a2d_e1_q0_talk` | 23 | 26 | evan, narrator, rainoc |  |
| `a2d_e1_q1_praise` | 8 | 8 | evan, evan_mind, narrator, rainoc |  |
| `a2d_e1_q1_ready` | 2 | 4 | narrator |  |
| `a2d_e1_quartermaster` | 2 | 3 | quartermaster |  |
| `a2d_e1_rainoc` | 18 | 20 | evan, narrator, rainoc |  |
| `a2d_e1_travel` | 1 | 1 | narrator |  |
| `a2d_e1_veraken` | 7 | 10 | evan, narrator, veraken |  |


## Characters (packs in `ai_context/characters/`)

`case`, `emera`, `evan`, `haven_enlisted_guard`, `imperial_guard`, `mays`, `rainoc`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e1_first_camp <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
