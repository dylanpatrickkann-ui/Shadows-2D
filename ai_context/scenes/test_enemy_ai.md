# Test: enemy AI and boss (`test_enemy_ai`) — scene context

Region: new_innsmouth · order: test · engine key: `aitest` · master: `content/levels/test_enemy_ai/test_enemy_ai.level.json` · TEST LEVEL

Party: evan · start: ai_yard · tracker: type=level, written=yes, art_requested=no, art_in=no, integrated=yes, tested=yes

**Summary:** Engine test environment for design/rules/enemy-ai.md. Not campaign content. Room 1: a mixed squad (melee, ranged, flying) with a second wave that waits for the first to thin out and a per-spawn AI patch. Room 2: a three-phase placeholder boss that reacts to dashing, climbing, cover and a breaker switch.

**Goal:** Clear the yard, then beat the Foreman. Try the crates and the breaker switch (E).

Design docs: —

Preview: `ai_context/previews/scenes/test_enemy_ai.webp` (all rooms); per room `ai_context/previews/rooms/test_enemy_ai__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ai_yard` | Test yard (squad) | 1280×360 |  | ai_foundry | 2/2 |  |  |
| `ai_foundry` | Test foundry (boss) | 1600×360 |  | ai_yard | 4/3 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_kit_atlas.png` | 142 | `ai_context/previews/environments/haven_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_enemy_ai <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
