# Test: Subterranean kit (`test_subterranean`) — scene context

Region: unassigned · order: test · engine key: `test_subterranean` · master: `content/levels/test_subterranean/test_subterranean.level.json` · TEST LEVEL

Party: evan · start: cave_scale · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** Subterranean EDK v1: scale and state pairs, natural cave, ore cavern, abandoned mine, creature den, water chamber, deep cavern.

**Goal:** Walk the seven cave rooms.

Design docs: —

Preview: `ai_context/previews/scenes/test_subterranean.webp` (all rooms); per room `ai_context/previews/rooms/test_subterranean__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `cave_scale` | Subterranean test: scale and state pairs | 1760×360 |  | cave_natural | 22/2 |  |  |
| `cave_natural` | Subterranean test: natural cave | 1500×360 |  | cave_scale, cave_ore, cave_mine | 18/0 |  |  |
| `cave_ore` | Subterranean test: ore, crystal, fungi | 1400×360 |  | cave_natural, cave_den | 19/2 |  |  |
| `cave_mine` | Subterranean test: abandoned mine | 1700×360 |  | cave_natural, cave_deep | 29/2 |  |  |
| `cave_den` | Subterranean test: creature den | 1200×360 |  | cave_ore, cave_water | 14/0 |  |  |
| `cave_water` | Subterranean test: water chamber | 1500×360 |  | cave_den, cave_deep | 12/0 |  |  |
| `cave_deep` | Subterranean test: deep cavern | 2000×360 |  | cave_water, cave_mine | 15/0 |  |  |


## Runtime art loaded for this level (10.01 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/sub_depth_kit_atlas.webp` | 2624×504 | 0.62 | not_recorded |
| `art/atlases/prototype/sub_ecology_kit_atlas.webp` | 2187×397 | 0.6 | not_recorded |
| `art/atlases/prototype/sub_equipment_kit_atlas.webp` | 1791×200 | 0.28 | not_recorded |
| `art/atlases/prototype/sub_formations_kit_atlas.webp` | 3884×1136 | 3.02 | not_recorded |
| `art/atlases/prototype/sub_ground_kit_atlas.webp` | 1344×141 | 0.16 | not_recorded |
| `art/atlases/prototype/sub_rail_kit_atlas.webp` | 1958×214 | 0.42 | not_recorded |
| `art/atlases/prototype/sub_resources_kit_atlas.webp` | 3328×240 | 0.73 | not_recorded |
| `art/atlases/prototype/sub_structures_kit_atlas.webp` | 3846×664 | 1.37 | not_recorded |
| `art/atlases/prototype/sub_surfaces_kit_atlas.webp` | 3839×840 | 2.41 | not_recorded |
| `art/atlases/prototype/sub_water_kit_atlas.webp` | 2757×264 | 0.39 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/sub_depth_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_depth_kit_atlas.webp` |
| `art/atlases/prototype/sub_ecology_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_ecology_kit_atlas.webp` |
| `art/atlases/prototype/sub_equipment_kit_atlas.webp` | 9 | `ai_context/previews/environments/sub_equipment_kit_atlas.webp` |
| `art/atlases/prototype/sub_formations_kit_atlas.webp` | 21 | `ai_context/previews/environments/sub_formations_kit_atlas.webp` |
| `art/atlases/prototype/sub_ground_kit_atlas.webp` | 3 | `ai_context/previews/environments/sub_ground_kit_atlas.webp` |
| `art/atlases/prototype/sub_rail_kit_atlas.webp` | 6 | `ai_context/previews/environments/sub_rail_kit_atlas.webp` |
| `art/atlases/prototype/sub_resources_kit_atlas.webp` | 16 | `ai_context/previews/environments/sub_resources_kit_atlas.webp` |
| `art/atlases/prototype/sub_structures_kit_atlas.webp` | 13 | `ai_context/previews/environments/sub_structures_kit_atlas.webp` |
| `art/atlases/prototype/sub_surfaces_kit_atlas.webp` | 12 | `ai_context/previews/environments/sub_surfaces_kit_atlas.webp` |
| `art/atlases/prototype/sub_water_kit_atlas.webp` | 9 | `ai_context/previews/environments/sub_water_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_subterranean <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
