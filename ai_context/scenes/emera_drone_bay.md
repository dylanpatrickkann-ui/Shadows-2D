# Haven: mining-drone bay (`emera_drone_bay`) — scene context

Region: new_innsmouth · order: 6.3 · engine key: `bay` · master: `content/levels/emera_drone_bay/emera_drone_bay.level.json`

Party: emera · start: drone_bay · tracker: type=level, written=partial, art_requested=yes, art_in=yes, integrated=partial, tested=yes

**Summary:** Emera diagnoses the sixth mining drone of her shift, ignores Evan's call, replaces the fried lensing array, runs the scrap test and heads for the lift.

**Goal:** Repair the mining drone.

Design docs: —

Preview: `ai_context/previews/scenes/emera_drone_bay.webp` (all rooms); per room `ai_context/previews/rooms/emera_drone_bay__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `drone_bay` | Mining-drone repair bay | 297.27×360 |  |  | 5/5 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/machine_room_kit_atlas.png` | 5 | `ai_context/previews/environments/machine_room_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `bay_aether` | 1 | 1 | narrator |  |
| `bay_call` | 3 | 3 | emera, narrator |  |
| `bay_conduits` | 1 | 1 | narrator |  |
| `bay_disconnect` | 1 | 1 | narrator |  |
| `bay_install` | 1 | 1 | narrator |  |
| `bay_lens` | 1 | 1 | narrator |  |
| `bay_part` | 1 | 1 | narrator |  |
| `bay_power` | 1 | 1 | narrator |  |
| `bay_scrap` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py emera_drone_bay <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
