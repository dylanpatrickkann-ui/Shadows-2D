# Alainne: the inn (`act2_alainne_inn`) — scene context

Region: unassigned · order: 7.08 · engine key: `act2_alainne_inn` · master: `content/levels/act2_alainne_inn/act2_alainne_inn.level.json`

Party: alex · start: ai_room · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-30: 2.14 with the painted room, Rose asleep and waking, Alex in bed with the board; staging of the new art waits for the author; design/levels/act2/PRELUDE_ART_INTEGRATION.md

**Summary:** A red moon, a feverish pilot, and the truth about Project Seven.

**Goal:** Sit with her.

Design docs: —

Preview: `ai_context/previews/scenes/act2_alainne_inn.webp` (all rooms); per room `ai_context/previews/rooms/act2_alainne_inn__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ai_room` | Alainne: inn room, night | 420×360 | rose_ai, yarth |  | 7/4 |  | `art/source/act2_prelude_2026_12_30/originals/inn/inn-01.png` |


## Runtime art loaded for this level (14.36 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/act2p_inn_cast_atlas.webp` | 2760×560 | 0.63 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/yarth_cast_atlas.webp` | 3456×1632 | 0.77 | not_recorded |
| `art/source/act2_prelude_2026_12_30/originals/inn/inn-01.png` | 1748×899 | 2.27 | approved_source |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_ai_arrival` | 1 | 1 | narrator |  |
| `a2d_ai_night_seven` | 33 | 39 | alex, narrator, rose, yarth_mind |  |
| `a2d_ai_night_torch` | 4 | 4 | alex_mind, narrator |  |
| `a2d_ai_night_window` | 4 | 5 | alex, narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`, `yarth`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alainne_inn <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
