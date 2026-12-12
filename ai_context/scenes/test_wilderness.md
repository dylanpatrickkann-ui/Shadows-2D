# Test: Wilderness kit (`test_wilderness`) — scene context

Region: empire · order: test · engine key: `wildtest` · master: `content/levels/test_wilderness/test_wilderness.level.json` · TEST LEVEL

Party: evan · start: wild_clearing · tracker: —

**Summary:** Wilderness EDK v1 verification: layering, trunk collision and canopy pass-behind, ground transitions, parallax sets A and C, water bank with an explicit collider, foreground, ground fog and ambient emitters.

**Goal:** Walk the clearing and the misty ridge.

Design docs: —

Preview: `ai_context/previews/scenes/test_wilderness.webp` (all rooms); per room `ai_context/previews/rooms/test_wilderness__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `wild_clearing` | Wilderness test: forest clearing (set A, day) | 1400×360 |  | wild_mist | 37/0 |  |  |
| `wild_mist` | Wilderness test: misty ridge (set C, dusk) | 1000×360 |  | wild_clearing | 11/0 |  |  |


## Runtime art loaded for this level (26.79 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 3837×388 | 1.57 | not_recorded |
| `art/atlases/prototype/wld_debris_kit_atlas.webp` | 4075×279 | 1.0 | not_recorded |
| `art/atlases/prototype/wld_foreground_kit_atlas.webp` | 4082×551 | 1.74 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 3958×511 | 1.77 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 3839×533 | 2.09 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/fog_atlas.png` | 11 | `ai_context/previews/environments/fog_atlas.webp` |
| `art/atlases/prototype/wld_cliffs_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_cliffs_kit_atlas.webp` |
| `art/atlases/prototype/wld_debris_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_debris_kit_atlas.webp` |
| `art/atlases/prototype/wld_foreground_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_foreground_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_magick_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_wilderness <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
