# The Crow (`act2_alex_cell`) — scene context

Region: unassigned · order: 7.03 · engine key: `act2_alex_cell` · master: `content/levels/act2_alex_cell/act2_alex_cell.level.json`

Party: alex · start: ac_church · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.05, 6 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** In Couronne a pastor sends a report on. In a locked chamber Alex, coming apart, makes a deal with a voice, steps through the dark into the skatepark, and goes to Huxley for the only pilot he knows.

**Goal:** Lie down.

Design docs: —

Preview: `ai_context/previews/scenes/act2_alex_cell.webp` (all rooms); per room `ai_context/previews/rooms/act2_alex_cell__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ac_church` | A church in Couronne | 620×360 | civ_ardenne_08, civ_ardenne_05, civ_ardenne_06, civ_ardenne_02 |  | 6/1 | cinematic |  |
| `ac_cell` | A private chamber | 290.45×360 | haven_enlisted_guard, haven_enlisted_guard, haven_enlisted_guard |  | 7/6 |  |  |
| `ac_skatepark` | The skatepark | 1200×360 | resident_hoodie_bun, resident_bomber_glasses |  | 26/2 |  |  |
| `ac_ward` | Huxley Medical Center | 368.86×360 | haven_enlisted_guard | ac_roserm | 0/1 |  |  |
| `ac_roserm` | Rose's room | 290.45×360 | haven_enlisted_guard, rose_fpw |  | 5/1 |  |  |


## Runtime art loaded for this level (24.73 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 4096×676 | 1.07 | not_recorded |
| `art/atlases/prototype/fp_finale_fx_atlas.webp` | 4054×1339 | 3.13 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/haven_items_kit_atlas.webp` | 4040×1951 | 8.43 | not_recorded |
| `art/atlases/prototype/haven_military_cast_atlas.webp` | 4032×2688 | 1.53 | not_recorded |
| `art/atlases/prototype/haven_residents_b_atlas.webp` | 4032×2688 | 2.17 | not_recorded |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 4059×1006 | 3.61 | not_recorded |


Cinematic rooms (extra, decoded only while shown): `ac_church` +8.77 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 32 | `ai_context/previews/environments/alex_combat_fx_atlas.webp` |
| `art/atlases/prototype/fp_finale_fx_atlas.webp` | 37 | `ai_context/previews/environments/fp_finale_fx_atlas.webp` |
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_items_kit_atlas.webp` | 50 | `ai_context/previews/environments/haven_items_kit_atlas.webp` |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 163 | `ai_context/previews/environments/haven_street_kit_atlas.webp` |
| `art/atlases/prototype/hospital_escape_kit_atlas.png` | 10 | `ai_context/previews/environments/hospital_escape_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_ac_church` | 9 | 10 | gretta, narrator, pastor |  |
| `a2d_ac_lesson` | 3 | 3 | alex, yarth |  |
| `a2d_ac_mirror` | 6 | 8 | alex, narrator, voice |  |
| `a2d_ac_pact` | 33 | 44 | alex, voice |  |
| `a2d_ac_pilot` | 8 | 11 | alex, narrator, yarth |  |
| `a2d_ac_rescue` | 11 | 12 | alex, guard, rose, yarth |  |
| `a2d_ac_step` | 2 | 4 | guard, yarth |  |
| `a2d_ac_summon` | 7 | 11 | alex, narrator, voice, yarth |  |
| `a2d_ac_wall` | 3 | 5 | alex, narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `gretta`, `haven_enlisted_guard`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alex_cell <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
