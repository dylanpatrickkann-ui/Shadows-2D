# Couronne (`act2_couronne_streets`) — scene context

Region: unassigned · order: 7.07 · engine key: `act2_couronne_streets` · master: `content/levels/act2_couronne_streets/act2_couronne_streets.level.json`

Party: evan · start: cs_gate · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=partial, tested=2026-12-30 core story tested; 2027-01-01 branching greybox added (nine new rooms); new routes, shop, fights and dialogue await Godot playtest; design/levels/act2/DEMO_EXPLORATION_PASS.md

**Summary:** Evan and Emera slip in with the pilgrims, lose their only way out to a pickpocket, catch him, and make enemies of the city guard. Above the city Sophetia is too late.

**Goal:** Find a way out of the city.

Design docs: —

Preview: `ai_context/previews/scenes/act2_couronne_streets.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_streets__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `cs_gate` | Pilgrim gate | 1060×360 | emera, pilgrim_a, pilgrim_b, pilgrim_c, pilgrim_e, pilgrim_f | cs_docks, cs_square | 3/2 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-01.png` |
| `cs_square` | Pilgrim square | 970×360 | civ_ostet_06, pilgrim_b | cs_gate, cs_market, cs_temple, cs_residential | 6/0 |  |  |
| `cs_market` | Market lane | 1000×360 | civ_ostet_07, civ_ostet_02 | cs_square, cs_residential, cs_docks | 6/0 |  |  |
| `cs_temple` | Church of the Chain | 620×360 | couronne_pastor, gretta, civ_ardenne_06 | cs_square | 2/1 |  | `art/source/act2_prelude_2026_12_30/originals/church/chu-02.png` |
| `cs_residential` | Residential street | 1010×360 | civ_ostet_05, civ_ostet_01 | cs_square, cs_market, cs_warehouse_yard, cs_slums | 6/2 |  |  |
| `cs_docks` | Couronne docks | 1060×360 | crew_old, veraken, crew_cap, civ_calais_03 | cs_gate, cs_alley, cs_market, cs_warehouse_yard, cs_backstreets | 14/3 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-03.png` |
| `cs_warehouse_yard` | Warehouse exterior | 1020×360 | civ_calais_03 | cs_residential, cs_docks, cs_backstreets, cs_warehouse_loading | 6/1 |  |  |
| `cs_warehouse_loading` | Warehouse — loading room | 720×360 |  | cs_warehouse_yard, cs_warehouse_store | 4/2 |  |  |
| `cs_warehouse_store` | Warehouse — stockroom | 740×360 |  | cs_warehouse_loading | 3/2 |  |  |
| `cs_backstreets` | Backstreets | 990×360 | civ_ostet_04 | cs_warehouse_yard, cs_docks, cs_slums | 4/2 |  |  |
| `cs_slums` | Poor quarter | 1000×360 | civ_ostet_02, civ_calais_05, civ_ostet_07 | cs_residential, cs_backstreets, cs_alley | 6/1 |  |  |
| `cs_alley` | Slum alleys | 984×360 | veraken, imperial_guard, imperial_guard_b | cs_docks | 6/4 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-02.png` |
| `cs_ruin` | The burned temple above the city | 1280×360 | sophetia, sophetia, sophetia, sophetia, rainoc, mays, haven_warlock_coat |  | 3/2 | cinematic | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-07.png` |


## Runtime art loaded for this level (61.61 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 1.2 | not_recorded |
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 4096×676 | 1.07 | not_recorded |
| `art/atlases/prototype/couronne_pastor_cast_atlas.webp` | 1800×380 | 0.3 | not_recorded |
| `art/atlases/prototype/emera_lift_cast_atlas.webp` | 3360×1428 | 2.07 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 1.62 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_market_kit_atlas.webp` | 4038×808 | 3.37 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/imperial_guard_cast_atlas.webp` | 3520×3096 | 1.84 | not_recorded |
| `art/atlases/prototype/imperial_pilgrim_cast_atlas.webp` | 2304×984 | 0.77 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 4081×1919 | 5.3 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/source/act2_prelude_2026_12_30/originals/church/chu-02.png` | 1647×955 | 2.8 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-01.png` | 2172×724 | 3.01 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-02.png` | 2172×724 | 2.96 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-03.png` | 2172×724 | 2.83 | approved_source |


Cinematic rooms (extra, decoded only while shown): `cs_ruin` +17.37 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 32 | `ai_context/previews/environments/alex_combat_fx_atlas.webp` |
| `art/atlases/prototype/fp_finale_fx_atlas.webp` | 37 | `ai_context/previews/environments/fp_finale_fx_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_market_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_market_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 42 | `ai_context/previews/environments/tulio_ship_rooms_atlas.webp` |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_magick_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_cs_arrival` | 3 | 3 | narrator |  |
| `a2d_cs_exp_back_local` | 2 | 2 | emera, local |  |
| `a2d_cs_exp_culture` | 6 | 6 | emera, evan |  |
| `a2d_cs_exp_docker_a` | 3 | 3 | docker, evan |  |
| `a2d_cs_exp_docker_b` | 3 | 3 | docker, emera |  |
| `a2d_cs_exp_drug_study` | 20 | 20 | emera, evan |  |
| `a2d_cs_exp_drunk` | 3 | 3 | drunk, emera |  |
| `a2d_cs_exp_farmer` | 3 | 3 | evan, woman |  |
| `a2d_cs_exp_gate_chain` | 8 | 8 | emera, evan, pilgrim |  |
| `a2d_cs_exp_gretta` | 9 | 9 | emera, evan, gretta, narrator | act2_cs_exp_gretta_met |
| `a2d_cs_exp_nausea` | 6 | 6 | emera, evan, narrator |  |
| `a2d_cs_exp_old_man` | 3 | 3 | evan, man |  |
| `a2d_cs_exp_pastor` | 5 | 5 | emera, evan, pastor |  |
| `a2d_cs_exp_pedlar` | 3 | 3 | citizen, emera |  |
| `a2d_cs_exp_pilgrim_clothes` | 3 | 3 | emera, pilgrim |  |
| `a2d_cs_exp_pilgrim_road` | 3 | 3 | evan, pilgrim |  |
| `a2d_cs_exp_pilgrim_season` | 3 | 3 | evan, pilgrim |  |
| `a2d_cs_exp_poor` | 3 | 3 | evan, woman |  |
| `a2d_cs_exp_resident` | 3 | 3 | citizen, emera |  |
| `a2d_cs_exp_robber` | 7 | 7 | emera, evan, narrator, robber |  |
| `a2d_cs_exp_shop` | 4 | 5 | merchant |  |
| `a2d_cs_exp_slums` | 6 | 6 | emera, evan |  |
| `a2d_cs_exp_square_pilgrim` | 3 | 3 | evan, pilgrim |  |
| `a2d_cs_exp_warehouse_entry` | 3 | 3 | emera, evan |  |
| `a2d_cs_exp_weaver` | 4 | 4 | emera, weaver |  |
| `a2d_cs_exp_worshipper` | 2 | 2 | emera, worshipper |  |
| `a2d_cs_exp_yard_worker` | 3 | 3 | emera, worker |  |
| `a2d_cs_thief_docks` | 14 | 15 | emera, evan, narrator |  |
| `a2d_cs_thief_kid` | 4 | 4 | evan, narrator |  |
| `a2d_cs_thief_mind` | 18 | 19 | boy, evan, evan_mind, ga, gb, narrator |  |
| `a2d_cs_thief_missing` | 27 | 37 | emera, evan, narrator |  |
| `a2d_cs_thief_passage` | 11 | 13 | boy, emera, evan, narrator, sailor |  |
| `a2d_cs_thief_ritual` | 16 | 16 | narrator, rainoc, sophetia |  |
| `a2d_cs_thief_run` | 7 | 7 | boy, emera, evan, narrator |  |
| `a2d_cs_thief_summoning` | 9 | 9 | mays_mind, narrator |  |


## Characters (packs in `ai_context/characters/`)

`couronne_pastor`, `emera`, `evan`, `gretta`, `haven_warlock_coat`, `imperial_guard`, `mays`, `rainoc`, `sophetia`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_streets <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
