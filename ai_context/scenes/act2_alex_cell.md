# The crow (`act2_alex_cell`) — scene context

Region: unassigned · order: 7.03 · engine key: `act2_alex_cell` · master: `content/levels/act2_alex_cell/act2_alex_cell.level.json`

Party: alex · start: ac_church · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.05, 6 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A church in Couronne hears that the Heralds are found. In a bare cell Alex draws a sigil, meets Yarth, steps through the dark to the skatepark, and breaks Rose out of Huxley.

**Goal:** Get out.

Design docs: `design/levels/act2/2_05_alex_cell.md`

Preview: `ai_context/previews/scenes/act2_alex_cell.webp` (all rooms); per room `ai_context/previews/rooms/act2_alex_cell__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ac_church` | A small church in Couronne | 900×360 |  |  | 0/1 | cinematic |  |
| `ac_cell` | The cell | 760×360 |  |  | 5/7 |  |  |
| `ac_skatepark` | Skatepark, night | 1200×360 |  | ac_ward | 25/1 |  |  |
| `ac_ward` | Huxley: ward corridor | 1300×360 | haven_enlisted_guard | ac_roserm | 0/0 |  |  |
| `ac_roserm` | Huxley: Rose's room | 800×360 | haven_enlisted_guard, rose | ac_ward, ac_roof | 2/3 |  |  |
| `ac_roof` | Huxley: skiff dock | 900×360 |  |  | 1/1 |  |  |


## Runtime art loaded for this level (5.15 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/haven_military_cast_atlas.webp` | 4032×2688 | 1.53 | not_recorded |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 4059×1006 | 3.61 | not_recorded |


Cinematic rooms (extra, decoded only while shown): `ac_church` +0.0 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 163 | `ai_context/previews/environments/haven_street_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_ac_arrival` | 1 | 2 | narrator |  |
| `a2d_ac_crow_rose` | 1 | 3 | narrator |  |
| `a2d_ac_crow_voice` | 1 | 2 | narrator |  |
| `a2d_ac_crow_yarth` | 1 | 2 | narrator |  |
| `a2d_ac_guard` | 1 | 1 | narrator |  |
| `a2d_ac_guard_hall` | 1 | 1 | narrator |  |
| `a2d_ac_rose` | 1 | 1 | narrator |  |
| `a2d_ac_yarth` | 2 | 3 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `haven_enlisted_guard`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alex_cell <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
