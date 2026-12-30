# The Crow (`act2_alex_cell`) — scene context

Region: unassigned · order: 7.03 · engine key: `act2_alex_cell` · master: `content/levels/act2_alex_cell/act2_alex_cell.level.json`

Party: alex · start: ac_church · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-30: 2.04 to 2.06 with approved chamber, skatepark, Yarth, Gretta, Rose and guard; missing: the church and its pastor; staging of the new art approved by the author 2026-12-30; design/levels/act2/APPROVED_ART_INTEGRATION.md

**Summary:** In Couronne a pastor sends a report on. In a locked chamber Alex, coming apart, makes a deal with a voice, steps through the dark into the skatepark, and goes to Huxley for the only pilot he knows.

**Goal:** Lie down.

Design docs: —

Preview: `ai_context/previews/scenes/act2_alex_cell.webp` (all rooms); per room `ai_context/previews/rooms/act2_alex_cell__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ac_church` | A church in Couronne | 620×360 | gretta, civ_ardenne_05, civ_ardenne_06, civ_ardenne_02 |  | 6/1 | cinematic |  |
| `ac_cell` | A private chamber | 290.45×360 | yarth, haven_enlisted_guard, haven_enlisted_guard, haven_enlisted_guard |  | 22/6 |  |  |
| `ac_skatepark` | The skatepark | 740.4×360 | yarth, resident_hoodie_bun, resident_bomber_glasses |  | 9/2 |  |  |
| `ac_ward` | Huxley Medical Center | 368.86×360 | haven_enlisted_guard | ac_roserm | 0/1 |  |  |
| `ac_roserm` | Rose's room | 290.45×360 | guard_hx, rose_hx, yarth |  | 6/1 |  |  |


## Runtime art loaded for this level (22.09 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/ac_cast_atlas.webp` | 3780×780 | 1.01 | not_recorded |
| `art/atlases/prototype/ac_kit_atlas.webp` | 3882×1513 | 4.42 | not_recorded |
| `art/atlases/prototype/haven_items_kit_atlas.webp` | 4040×1951 | 8.43 | not_recorded |
| `art/atlases/prototype/haven_military_cast_atlas.webp` | 4032×2688 | 1.53 | not_recorded |
| `art/atlases/prototype/haven_residents_b_atlas.webp` | 4032×2688 | 2.17 | not_recorded |
| `art/atlases/prototype/hx_cast_atlas.webp` | 3680×1950 | 2.0 | not_recorded |
| `art/atlases/prototype/hx_kit_atlas.webp` | 3809×506 | 0.94 | not_recorded |
| `art/atlases/prototype/yarth_cast_atlas.webp` | 3456×1632 | 0.77 | not_recorded |
| `art/atlases/prototype/yarth_fx_atlas.webp` | 4034×664 | 0.82 | not_recorded |


Cinematic rooms (extra, decoded only while shown): `ac_church` +10.84 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/ac_kit_atlas.webp` | 28 | `ai_context/previews/environments/ac_kit_atlas.webp` |
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/haven_items_kit_atlas.webp` | 50 | `ai_context/previews/environments/haven_items_kit_atlas.webp` |
| `art/atlases/prototype/hospital_escape_kit_atlas.png` | 10 | `ai_context/previews/environments/hospital_escape_kit_atlas.webp` |
| `art/atlases/prototype/hx_kit_atlas.webp` | 16 | `ai_context/previews/environments/hx_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/yarth_fx_atlas.webp` | 21 | `ai_context/previews/environments/yarth_fx_atlas.webp` |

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

`alex`, `gretta`, `haven_enlisted_guard`, `rose`, `yarth`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alex_cell <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
