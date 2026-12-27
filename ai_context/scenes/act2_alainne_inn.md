# Alainne: the inn (`act2_alainne_inn`) — scene context

Region: unassigned · order: 7.08 · engine key: `act2_alainne_inn` · master: `content/levels/act2_alainne_inn/act2_alainne_inn.level.json`

Party: alex · start: ai_room · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.14, 1 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** A red moon, a feverish pilot, and the truth about Project Seven.

**Goal:** Sit with her.

Design docs: `design/levels/act2/2_14_alainne_inn.md`

Preview: `ai_context/previews/scenes/act2_alainne_inn.webp` (all rooms); per room `ai_context/previews/rooms/act2_alainne_inn__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ai_room` | Alainne: inn room, night | 700×360 | rose |  | 12/3 |  |  |


## Runtime art loaded for this level (12.75 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_ai_arrival` | 1 | 1 | narrator |  |
| `a2d_ai_rose` | 2 | 3 | narrator |  |
| `a2d_ai_yarth` | 2 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_alainne_inn <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
