# Opening (`opening`) — scene context

Region: elysium_opening · order: 0 · engine key: `opening` · master: `content/levels/opening/opening.level.json`

Party: alex · start: op_elysium · tracker: type=level, written=yes, art_requested=yes, art_in=partial, integrated=yes, tested=yes

**Summary:** New-game opening reel: Elysium's fall, the Empire, Haven, the Project; then Alex's alarm, Evan's text, the morning walk past the recruitment poster, and the day up to Walt's party.

Design docs: —

Preview: `ai_context/previews/scenes/opening.webp` (all rooms); per room `ai_context/previews/rooms/opening__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `op_elysium` | Elysium before the fall | 659.04×360 |  |  | 2/1 | cinematic | `art/source/opening_cinematic_2026-12-05/elysium_before_fall.webp` |
| `op_fall` | The fall of Elysium | 659.04×360 |  |  | 4/0 | cinematic | `art/source/opening_cinematic_2026-12-05/elysium_fall.webp` |
| `op_hall` | Imperial victory hall | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_cinematic_2026-12-05/imperial_victory_hall.webp` |
| `op_haven` | Haven in hiding | 659.04×360 |  |  | 4/0 | cinematic | `art/source/opening_cinematic_2026-12-05/dusk_sky.webp` |
| `op_project` | The Project | 659.04×360 |  |  | 2/0 | cinematic | `art/source/opening_cinematic_2026-12-05/project_corridor.webp` |
| `op_alarm` | Alex's alarm | 659.04×360 |  |  | 1/0 | cinematic | `art/source/opening_cinematic_2026-12-05/alex_alarm_bedroom.webp` |
| `op_phone` | Alex's phone | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_cinematic_2026-12-05/alex_phone_closeup.webp` |
| `op_waiting` | Evan waits | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_cinematic_2026-12-05/evan_waiting.webp` |
| `op_emerges` | Alex emerges | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_cinematic_2026-12-05/alex_emerges.webp` |
| `op_walk` | Morning walk | 659.04×360 |  |  | 1/0 | cinematic | `art/source/opening_cinematic_2026-12-05/evan_alex_morning_walk_final.webp` |
| `op_skatepark` | Afternoon: skatepark | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_extension_2026-12-05/opening_skatepark.webp` |
| `op_sunset` | Sunset: overlook | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_extension_2026-12-05/opening_sunset_sketch.webp` |
| `op_evening` | Evening: approach to the party | 659.04×360 |  |  | 0/0 | cinematic | `art/source/opening_extension_2026-12-05/opening_evening_party.webp` |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


Cinematic rooms (extra, decoded only while shown): `op_alarm` +5.77 MB, `op_elysium` +6.34 MB, `op_emerges` +2.27 MB, `op_evening` +2.35 MB, `op_fall` +6.1 MB, `op_hall` +2.34 MB, `op_haven` +3.94 MB, `op_phone` +1.61 MB, `op_project` +5.85 MB, `op_skatepark` +2.46 MB, `op_sunset` +2.29 MB, `op_waiting` +2.11 MB, `op_walk` +5.04 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/opening_backdrops_atlas.webp` | 5 | `ai_context/previews/environments/opening_backdrops_atlas.webp` |
| `art/atlases/prototype/opening_fx_atlas.webp` | 39 | `ai_context/previews/environments/opening_fx_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `op_emerges` | 1 | 1 | alex |  |
| `op_evening` | 5 | 5 | alex, evan |  |
| `op_narr_elysium` | 1 | 1 | narrator |  |
| `op_narr_fall` | 1 | 1 | narrator |  |
| `op_narr_hall` | 1 | 1 | narrator |  |
| `op_narr_haven` | 1 | 1 | narrator |  |
| `op_narr_project` | 2 | 2 | narrator |  |
| `op_skatepark` | 4 | 4 | alex, evan |  |
| `op_sunset` | 6 | 6 | alex, evan |  |
| `op_waiting` | 1 | 1 | evan |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py opening <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
