# The crossroads (`act2_crossroads`) — scene context

Region: unassigned · order: 7.90 · engine key: `None` · master: `content/levels/act2_crossroads/act2_crossroads.level.json`

Party:  · start: xr_roads · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox; where finished routes wait; opens Act III only when all three are done

**Summary:** Where each finished region ends. The next one opens when all three leads have finished theirs. Act III opens only when Evan, Alex and Sophetia have each finished their five regions.

**Goal:** Choose whose road to follow.

Design docs: —

Preview: `ai_context/previews/scenes/act2_crossroads.webp` (all rooms); per room `ai_context/previews/rooms/act2_crossroads__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `xr_roads` | The crossroads | 1000×360 |  |  | 9/3 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_cliffs_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `act2_xr_roads` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

—

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_crossroads <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
