# Off Tulio's ship (`act2_tulio_ship_escape`) — scene context

Region: unassigned · order: 7.04 · engine key: `act2_tulio_ship_escape` · master: `content/levels/act2_tulio_ship_escape/act2_tulio_ship_escape.level.json`

Party: evan · start: ts_cell · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.07, 4 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Evan paints with smoke, sees trouble before it happens, finds Emera, bluffs a bomb and cuts the rope.

**Goal:** Get to Emera.

Design docs: `design/levels/act2/2_07_tulio_ship_escape.md`

Preview: `ai_context/previews/scenes/act2_tulio_ship_escape.webp` (all rooms); per room `ai_context/previews/rooms/act2_tulio_ship_escape__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ts_cell` | Below decks: the cell | 760×360 |  | ts_hold | 2/3 |  |  |
| `ts_hold` | Below decks: the hold | 1300×360 | civ_calais_04 | ts_cell, ts_emcell, ts_deck | 1/0 |  |  |
| `ts_emcell` | The nicer cell | 760×360 | emera | ts_hold | 0/0 |  |  |
| `ts_deck` | On deck | 1300×360 | civ_calais_02 |  | 2/4 |  |  |


## Runtime art loaded for this level (2.32 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_ts_arrival` | 1 | 1 | narrator |  |
| `a2d_ts_drunk` | 1 | 1 | narrator |  |
| `a2d_ts_emera` | 2 | 3 | narrator |  |
| `a2d_ts_escape_aground` | 1 | 2 | narrator |  |
| `a2d_ts_escape_bluff` | 1 | 2 | narrator |  |
| `a2d_ts_escape_sight` | 1 | 1 | narrator |  |
| `a2d_ts_tulio` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_tulio_ship_escape <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
