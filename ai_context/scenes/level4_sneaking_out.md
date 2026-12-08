# Level 4: Sneaking Out (`level4_sneaking_out`) — scene context

Region: haven · order: 4 · engine key: `sneak` · master: `content/levels/level4_sneaking_out/level4_sneaking_out.level.json`

Party: alex · start: alex_bedroom · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

**Summary:** Night. Alex diagnoses the salvaged Bayze stereo, gets caught by Darcy, reads Evan's message about a paid study, asks Darcy to cover for him, escapes down the fire escape (and into a dumpster) and skates off to meet Evan.

**Goal:** Look at the stereo on your desk.

Design docs: `design/levels/level4_sneaking_out.md`

Preview: `ai_context/previews/scenes/level4_sneaking_out.webp` (all rooms); per room `ai_context/previews/rooms/level4_sneaking_out__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `alex_bedroom` | Alex's room | 130.91×360 | darcy | upstairs_hallway | 19/18 |  |  |
| `upstairs_hallway` | Upstairs hallway | 218.18×360 |  | alex_bedroom, darcy_bedroom | 8/2 |  |  |
| `darcy_bedroom` | Darcy's room | 130.91×360 | darcy | upstairs_hallway | 9/3 |  |  |
| `fire_escape` | Fire escape | 218.18×360 |  | alley_residential | 15/2 |  |  |
| `alley_residential` | Residential alley | 960.0×360 |  | fire_escape, alley_service | 7/3 |  |  |
| `alley_service` | Service alley | 1280.0×360 |  | alley_residential, opening_street | 9/1 |  |  |
| `opening_street` | Street corner | 960.0×360 |  | alley_service | 4/2 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level4_kit_atlas.png` | 264 | `ai_context/previews/environments/level4_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `l4_darcy_doorway` | 31 | 31 | alex, darcy, narrator | l4_darcy_cover_discussed |
| `l4_darcy_interrupt` | 35 | 36 | alex, darcy, narrator | l4_darcy_interrupt_complete |
| `l4_evan_message` | 7 | 8 | alex, evan_text, narrator | l4_evan_message_read |
| `l4_father_photo` | 1 | 1 | alex |  |
| `l4_stereo_diagnosis` | 6 | 7 | alex, narrator | l4_stereo_inspected |


## Characters (packs in `ai_context/characters/`)

`alex`, `darcy`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py level4_sneaking_out <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
