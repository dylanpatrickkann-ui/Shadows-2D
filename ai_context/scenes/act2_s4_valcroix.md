# Valcroix (`act2_s4_valcroix`) — scene context

Region: unassigned · order: 7.44 · engine key: `act2_s4_valcroix` · master: `content/levels/act2_s4_valcroix/act2_s4_valcroix.level.json`

Party: sophetia · start: s4_market · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of S4, 12 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A town with a monument to something Sophetia did.

**Goal:** Follow the reports.

Design docs: —

Preview: `ai_context/previews/scenes/act2_s4_valcroix.webp` (all rooms); per room `ai_context/previews/rooms/act2_s4_valcroix__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `s4_market` | Valcroix market | 1800×360 | tulio, gretta, civ_calais_08 | s4_memorial, s4_records, s4_hospital, s4_streets, s4_country | 7/1 |  |  |
| `s4_memorial` | Victory memorial | 1100×360 | civ_ardenne_10 | s4_market | 10/2 |  |  |
| `s4_records` | Command and records | 900×360 | civ_ardenne_03 | s4_market | 10/5 |  |  |
| `s4_hospital` | Medical centre | 1200×360 | civ_ardenne_01, haven_enlisted_guard | s4_market | 11/2 |  |  |
| `s4_streets` | Residential streets | 1400×360 | civ_calais_04 | s4_market | 9/1 |  |  |
| `s4_country` | Countryside | 1500×360 |  | s4_market, s4_waystation, s4_outpost | 8/2 |  |  |
| `s4_waystation` | Courier road | 1300×360 |  | s4_country | 14/5 |  |  |
| `s4_outpost` | Imperial outpost | 1500×360 |  | s4_country | 6/4 |  |  |
| `s4_h_march` | Fifteen years ago: the march | 1300×360 |  |  | 11/2 |  |  |
| `s4_h_kingsport` | Fifteen years ago: Kingsport | 1280×360 |  |  | 27/3 |  |  |
| `s4_h_bastion` | Fifteen years ago: the last bastion | 1280×360 |  |  | 25/2 |  |  |
| `s4_h_victory` | Fifteen years ago: victory | 1200×360 |  |  | 25/2 |  |  |


## Runtime art loaded for this level (83.26 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/haven_military_cast_atlas.webp` | 4032×2688 | 1.53 | not_recorded |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 4059×1006 | 3.61 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 4057×725 | 2.28 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 4051×822 | 3.21 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 2.25 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 163 | `ai_context/previews/environments/haven_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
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
| `a2d_s4_arrival` | 1 | 2 | narrator |  |
| `a2d_s4_captive` | 2 | 2 | narrator |  |
| `a2d_s4_clerk` | 4 | 4 | narrator | act2_s4_allotment_revised, act2_s4_escalated, act2_s4_relief_arranged |
| `a2d_s4_elder` | 2 | 2 | narrator |  |
| `a2d_s4_gretta` | 1 | 1 | narrator |  |
| `a2d_s4_merchant` | 2 | 2 | narrator |  |
| `a2d_s4_mother` | 4 | 4 | narrator |  |
| `a2d_s4_physician` | 3 | 3 | narrator |  |
| `a2d_s4_q1_cheer` | 1 | 2 | narrator |  |
| `a2d_s4_q1_recall` | 1 | 1 | narrator |  |
| `a2d_s4_q2_after` | 1 | 1 | narrator |  |
| `a2d_s4_q2_gareth` | 1 | 3 | narrator |  |
| `a2d_s4_q2_ready` | 2 | 4 | narrator |  |
| `a2d_s4_travel` | 1 | 1 | narrator |  |
| `a2d_s4_tulio` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `haven_enlisted_guard`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_s4_valcroix <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
