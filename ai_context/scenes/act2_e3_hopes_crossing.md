# Third Camp, near Hope's Crossing (`act2_e3_hopes_crossing`) — scene context

Region: unassigned · order: 7.23 · engine key: `None` · master: `content/levels/act2_e3_hopes_crossing/act2_e3_hopes_crossing.level.json`

Party: evan · start: e3_camp · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of E3, 11 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Refugees crowd the road, Emera is homesick, and the pass Evan is asked to take is the way out.

**Goal:** Do the job. Look after your own.

Design docs: —

Preview: `ai_context/previews/scenes/act2_e3_hopes_crossing.webp` (all rooms); per room `ai_context/previews/rooms/act2_e3_hopes_crossing__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `e3_camp` | Third Camp: clearing | 1300×360 | haven_warlock_coat, haven_officer, haven_red_eyed_guard | e3_town, e3_living, e3_valley, e3_approach | 18/3 |  |  |
| `e3_living` | Living quarters | 1000×360 | emera, veraken | e3_camp | 12/2 |  |  |
| `e3_town` | Hope's Crossing | 1700×360 | civ_ostet_06, civ_ostet_02 | e3_camp, e3_roadside | 9/0 |  |  |
| `e3_roadside` | Refugee road | 1400×360 | civ_ardenne_04, civ_ardenne_08 | e3_town, e3_wagon | 10/1 |  |  |
| `e3_wagon` | Abandoned wagon | 1200×360 |  | e3_roadside | 8/4 |  |  |
| `e3_valley` | Woodland valley | 1400×360 | inspection_drone | e3_camp, e3_vantage, e3_shelter, e3_glen | 13/1 |  |  |
| `e3_vantage` | Valley vantage | 1200×360 | inspection_drone | e3_valley | 11/3 |  |  |
| `e3_shelter` | Roadside shelter | 900×360 |  | e3_valley | 4/5 |  |  |
| `e3_glen` | Peaceful glen | 1100×360 |  | e3_valley | 9/1 |  |  |
| `e3_approach` | Mountain approach | 1400×360 |  | e3_pass | 11/2 |  |  |
| `e3_pass` | The pass | 1300×360 |  |  | 11/2 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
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
| `a2d_e3_arrival` | 1 | 1 | narrator |  |
| `a2d_e3_case` | 3 | 3 | narrator |  |
| `a2d_e3_drone` | 1 | 1 | narrator |  |
| `a2d_e3_drone2` | 1 | 1 | narrator |  |
| `a2d_e3_emera` | 2 | 2 | narrator |  |
| `a2d_e3_family` | 3 | 3 | narrator |  |
| `a2d_e3_mays` | 3 | 3 | narrator |  |
| `a2d_e3_q1_ready` | 2 | 4 | narrator |  |
| `a2d_e3_q1_wagons` | 2 | 5 | narrator |  |
| `a2d_e3_q4_night` | 1 | 3 | narrator |  |
| `a2d_e3_rainoc` | 2 | 2 | narrator |  |
| `a2d_e3_refugee` | 1 | 1 | narrator |  |
| `a2d_e3_rumour` | 2 | 2 | narrator |  |
| `a2d_e3_shopkeeper` | 2 | 2 | narrator |  |
| `a2d_e3_travel` | 1 | 1 | narrator |  |
| `a2d_e3_veraken` | 3 | 5 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `haven_officer`, `haven_red_eyed_guard`, `haven_warlock_coat`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_e3_hopes_crossing <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
