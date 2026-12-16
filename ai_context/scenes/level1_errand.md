# Level 1: The Errand (`level1_errand`) — scene context

Region: haven · order: 1 · engine key: `errand` · master: `content/levels/level1_errand/level1_errand.level.json`

Party: evan · start: residential_street · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=yes

**Summary:** Evan crosses Haven the morning after the party to meet his father. A malfunctioning construct interrupts the trip.

**Goal:** Get to the diner to meet Dad.

Design docs: `content/levels/level1_errand/brief.md`

Preview: `ai_context/previews/scenes/level1_errand.webp` (all rooms); per room `ai_context/previews/rooms/level1_errand__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `residential_street` | Residential street | 1280×360 | resident_headphones, ambient_phone, resident_groceries_woman, resident_umbrella, resident_student, resident_cane, resident_teal_scarf, ambient_newspaper, reside | market_row | 34/2 |  |  |
| `market_row` | Market Row | 1600×360 | resident_teal_jacket, resident_denim_woman, resident_hoodie_bun, resident_groceries_woman, resident_plum_coat, resident_locs, resident_headphones, resident_bomb | residential_street, market_crossing | 53/1 |  |  |
| `market_crossing` | Market crossing | 640×389 |  | market_row, diner_district, service_yard | 4/2 |  | `art/source/level1_errand/market_crossing.png` |
| `service_yard` | Service yard | 640×389 | municipal_maintenance_worker, maintenance_construct, cargo_porter_construct | market_crossing | 10/2 |  | `art/source/level1_errand/service_yard.png` |
| `diner_district` | Diner district | 640×389 | resident_denim_woman, resident_bomber_glasses, resident_rust_headphones, resident_locs, street_sweeper, flying_courier | market_crossing, diner | 6/1 |  | `art/source/level1_errand/diner_district.png` |
| `diner` | The diner | 800×360 | chuck, resident_navy_hoodie, diner_server, resident_rust_headphones, resident_teal_jacket, commuter_a, commuter_b, commuter_c, commuter_b, commuter_d, commuter_ | diner_district | 54/1 |  |  |
| `steamworks_train` | Skyrail to the Steamworks | 285×360 | passenger_newspaper, passenger_phone, pair_evan_chuck_train, passenger_book, passenger_window, passenger_headphones, passenger_worker, transit_conductor |  | 1/1 | cinematic |  |
| `steamworks_station` | Steamworks station | 640×389 | pair_stw_walk, resident_headphones, resident_umbrella, resident_student, stw_overseer_a |  | 1/1 | cinematic | `art/source/haven_steamworks_2026-12-04/backgrounds/01_station.png` |
| `steamworks_entrance` | Steamworks entrance | 640×389 | pair_stw_walk, stw_overseer_b, stw_technician_a |  | 2/1 | cinematic | `art/source/haven_steamworks_2026-12-04/backgrounds/02_entrance.png` |
| `steamworks_hallway` | Observation hallway | 900×329 | pair_stw_walk, stw_technician_b, stw_overseer_a |  | 10/1 | cinematic | `art/source/haven_steamworks_2026-12-04/backgrounds/03_observation_hallway.png` |
| `steamworks_balcony` | Observation balcony | 680×369 | pair_stw_talk_a, pair_stw_rear |  | 10/1 | cinematic | `art/source/haven_steamworks_2026-12-04/backgrounds/04_balcony.png` |


## Runtime art loaded for this level (21.42 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/diner_breakfast.webp` | 1800×1040 | 0.72 | not_recorded |
| `art/atlases/prototype/haven_constructs_atlas.webp` | 3840×2240 | 1.6 | not_recorded |
| `art/atlases/prototype/haven_residents_a_atlas.webp` | 3840×2688 | 2.02 | not_recorded |
| `art/atlases/prototype/haven_residents_b_atlas.webp` | 4032×2688 | 2.17 | not_recorded |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 4059×1006 | 3.61 | not_recorded |
| `art/atlases/prototype/haven_vendors_atlas.webp` | 3840×2688 | 2.59 | not_recorded |
| `art/source/level1_errand/diner_district.png` | 1672×941 | 2.88 | not_recorded |
| `art/source/level1_errand/market_crossing.png` | 1672×941 | 3.0 | not_recorded |
| `art/source/level1_errand/service_yard.png` | 1672×941 | 2.82 | not_recorded |


Cinematic rooms (extra, decoded only while shown): `steamworks_balcony` +10.41 MB, `steamworks_entrance` +5.62 MB, `steamworks_hallway` +11.09 MB, `steamworks_station` +6.02 MB, `steamworks_train` +10.6 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/diner_breakfast.webp` | 0 | `ai_context/previews/environments/diner_breakfast.webp` |
| `art/atlases/prototype/haven_dock_kit_atlas.png` | 82 | `ai_context/previews/environments/haven_dock_kit_atlas.webp` |
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_kit_atlas.png` | 142 | `ai_context/previews/environments/haven_kit_atlas.webp` |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 163 | `ai_context/previews/environments/haven_street_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level4_kit_atlas.png` | 264 | `ai_context/previews/environments/level4_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |
| `art/atlases/prototype/machine_room_kit_atlas.png` | 5 | `ai_context/previews/environments/machine_room_kit_atlas.webp` |
| `art/atlases/prototype/skyrail_kit_atlas.webp` | 64 | `ai_context/previews/environments/skyrail_kit_atlas.webp` |
| `art/atlases/prototype/skyrail_plates_atlas.webp` | 3 | `ai_context/previews/environments/skyrail_plates_atlas.webp` |
| `art/atlases/prototype/steamworks_fx_atlas.webp` | 24 | `ai_context/previews/environments/steamworks_fx_atlas.webp` |
| `art/atlases/prototype/steamworks_kit_atlas.webp` | 156 | `ai_context/previews/environments/steamworks_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `market_directions` | 4 | 5 | marlowe |  |
| `steamworks_balcony_talk` | 24 | 30 | chuck, evan, narrator |  |
| `steamworks_entrance_talk` | 3 | 3 | chuck, evan |  |
| `steamworks_hallway_talk` | 1 | 1 | chuck |  |
| `steamworks_skyrail_talk` | 22 | 26 | chuck, evan, narrator |  |
| `steamworks_station_talk` | 2 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`chuck`, `commuter_a`, `commuter_b`, `commuter_c`, `commuter_d`, `diner_patron_outside`, `diner_server`, `district_jon`, `district_mira`, `district_sana`, `evan`, `marlowe`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py level1_errand <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
