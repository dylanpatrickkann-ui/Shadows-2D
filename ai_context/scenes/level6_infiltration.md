# Level 6: Infiltration (`level6_infiltration`) — scene context

Region: new_innsmouth · order: 6 · engine key: `infil` · master: `content/levels/level6_infiltration/level6_infiltration.level.json`

Party: rose · start: new_innsmouth_station · tracker: type=level, written=partial, art_requested=yes, art_in=yes, integrated=partial, tested=yes

**Summary:** Rose uses the staff pass to enter the hospital, photographs the admittance manifest, and reaches the stairs.

**Goal:** Retrieve the staff pass.

Design docs: `design/levels/level6_infiltration.md`

Preview: `ai_context/previews/scenes/level6_infiltration.webp` (all rooms); per room `ai_context/previews/rooms/level6_infiltration__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `new_innsmouth_station` | New Innsmouth Station | 381.82×360 | phone_girl, white_cap_guy | medical_plaza | 16/1 |  |  |
| `medical_plaza` | New Innsmouth Medical School plaza | 436.36×360 |  | new_innsmouth_station | 22/5 |  |  |
| `research_lobby` | Research annex: reception | 272.73×360 | receptionist, receptionist_legacy | staff_corridor, medical_plaza | 14/1 |  |  |
| `staff_corridor` | Hospital staff corridor | 248.86×360 |  | research_lobby, staff_break_room, records_corridor | 6/1 |  |  |
| `staff_break_room` | Staff break room | 160.91×360 | receptionist_legacy | staff_corridor | 6/0 |  |  |
| `records_corridor` | Admittance Records corridor | 343.64×360 | receptionist_legacy | staff_corridor, hospital_supply, admittance_records, hospital_cross_corridor | 5/0 |  |  |
| `hospital_supply` | Hospital supply room | 152.73×360 |  | records_corridor | 5/2 |  |  |
| `admittance_records` | Admittance Records | 182.73×360 |  | records_corridor | 8/3 |  |  |
| `hospital_cross_corridor` | Stair approach | 243.41×360 | receptionist_legacy | records_corridor, hospital_stairwell | 5/0 |  |  |
| `hospital_stairwell` | Hospital stairwell · Ground floor | 118.64×360 |  | hospital_cross_corridor | 1/2 |  |  |


## Runtime art loaded for this level (1.97 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 1.97 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |
| `art/atlases/prototype/level6_records_atlas.png` | 12 | `ai_context/previews/environments/level6_records_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `l6_admission` | 1 | 1 | guard |  |
| `l6_dead_drop` | 1 | 1 | rose |  |
| `l6_manifest_reaction` | 1 | 2 | rose_thought |  |
| `l6_station_arrival` | 1 | 1 | rose_thought |  |


## Characters (packs in `ai_context/characters/`)

`phone_girl`, `receptionist`, `receptionist_legacy`, `rose`, `white_cap_guy`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py level6_infiltration <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
