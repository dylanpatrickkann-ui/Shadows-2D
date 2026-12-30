# Ardenne (`act2_s2_ardenne`) — scene context

Region: unassigned · order: 7.42 · engine key: `act2_s2_ardenne` · master: `content/levels/act2_s2_ardenne/act2_s2_ardenne.level.json`

Party: sophetia · start: s2_market · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of S2, 9 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A town that works, a small guild nobody thanks, and a place where something was tried.

**Goal:** Find his trail.

Design docs: —

Preview: `ai_context/previews/scenes/act2_s2_ardenne.webp` (all rooms); per room `ai_context/previews/rooms/act2_s2_ardenne__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `s2_market` | Ardenne market | 1800×360 | tulio, gretta, civ_ardenne_10 | s2_guild, s2_quarter, s2_outskirts, s2_trail | 13/1 |  |  |
| `s2_guild` | Mage guild | 1000×360 | civ_ardenne_01, civ_ardenne_03, civ_ardenne_02 | s2_market | 11/6 |  |  |
| `s2_quarter` | Refugee quarter | 1300×360 | civ_ardenne_07, civ_ardenne_05 | s2_market | 10/1 |  |  |
| `s2_outskirts` | Outskirts | 1500×360 | civ_ardenne_06, civ_ardenne_09 | s2_market, s2_water, s2_catacombs | 7/1 |  |  |
| `s2_water` | Watercourse | 1300×360 |  | s2_outskirts | 14/4 |  |  |
| `s2_catacombs` | Catacombs | 1300×360 |  | s2_outskirts, s2_deep | 1/2 |  |  |
| `s2_deep` | Catacombs: central ward | 1100×360 |  | s2_catacombs, s2_outskirts | 3/1 |  |  |
| `s2_trail` | Investigation trail | 1300×360 |  | s2_market, s2_site | 15/4 |  |  |
| `s2_site` | Experiment site | 1000×360 |  | s2_trail | 7/2 |  |  |


## Runtime art loaded for this level (67.79 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 4057×725 | 2.28 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 4051×822 | 3.21 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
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
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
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
| `a2d_s2_accused` | 2 | 2 | narrator |  |
| `a2d_s2_arrival` | 1 | 1 | narrator |  |
| `a2d_s2_family` | 5 | 5 | narrator |  |
| `a2d_s2_gretta` | 1 | 1 | narrator |  |
| `a2d_s2_medic` | 3 | 3 | narrator |  |
| `a2d_s2_official` | 3 | 3 | narrator |  |
| `a2d_s2_q1_ready` | 2 | 4 | narrator |  |
| `a2d_s2_rival` | 2 | 2 | narrator |  |
| `a2d_s2_scholar` | 7 | 9 | narrator |  |
| `a2d_s2_supplier` | 2 | 2 | narrator |  |
| `a2d_s2_townsman` | 2 | 2 | narrator |  |
| `a2d_s2_travel` | 1 | 1 | narrator |  |
| `a2d_s2_tulio` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_s2_ardenne <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
