# Test: Skyrail day / night (`test_skyrail`) — scene context

Region: haven · order: test · engine key: `skyrailtest` · master: `content/levels/test_skyrail/test_skyrail.level.json` · TEST LEVEL

Party: evan · start: skyrail_day · tracker: type=level, written=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** The reusable Skyrail carriage (2026-12-04 pack): day panorama, and night with the night panorama and runtime-tinted day parallax.

**Goal:** Look at the carriage.

Design docs: —

Preview: `ai_context/previews/scenes/test_skyrail.webp` (all rooms); per room `ai_context/previews/rooms/test_skyrail__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `skyrail_day` | Skyrail (day) | 285.0×360 | passenger_newspaper, passenger_phone, pair_evan_alex_train, passenger_book, passenger_window, passenger_headphones, passenger_worker, transit_conductor | skyrail_night | 1/0 | cinematic |  |
| `skyrail_night` | Skyrail (night) | 285.0×360 | passenger_newspaper, passenger_phone, pair_evan_alex_train, passenger_book, passenger_window, passenger_headphones, passenger_worker, transit_conductor | skyrail_day | 1/0 | cinematic |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


Cinematic rooms (extra, decoded only while shown): `skyrail_day` +10.6 MB, `skyrail_night` +10.6 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/skyrail_kit_atlas.webp` | 64 | `ai_context/previews/environments/skyrail_kit_atlas.webp` |
| `art/atlases/prototype/skyrail_plates_atlas.webp` | 3 | `ai_context/previews/environments/skyrail_plates_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_skyrail <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
