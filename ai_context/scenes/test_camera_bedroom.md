# Test: camera and bedroom scale (`test_camera_bedroom`) — scene context

Region: haven · order: test · engine key: `camtest` · master: `content/levels/test_camera_bedroom/test_camera_bedroom.level.json` · TEST LEVEL

Party: alex · start: alex_bedroom_test · tracker: —

**Summary:** Engine test environment for the Alpha camera system (design/rules/camera-and-interior-scale.md). Not campaign content: a stand-in for Alex's bedroom (Level 4), a hallway and a legacy street, to check zoom, fixed/follow framing, small-room centring and transitions.

**Goal:** Walk around, jump, press E on things, and go out through the hallway.

Design docs: —

Preview: `ai_context/previews/scenes/test_camera_bedroom.webp` (all rooms); per room `ai_context/previews/rooms/test_camera_bedroom__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `alex_bedroom_test` | Alex's room (scale test) | 144×360 |  | test_hallway | 4/6 |  |  |
| `test_hallway` | Hallway (follow test) | 520×360 |  | alex_bedroom_test, test_alley | 0/0 |  |  |
| `test_alley` | Street (legacy camera) | 1280×360 |  | test_hallway | 0/0 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`alex`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_camera_bedroom <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
