# The debrief (`act2_xeras_debrief`) — scene context

Region: unassigned · order: 7.02 · engine key: `act2_xeras_debrief` · master: `content/levels/act2_xeras_debrief/act2_xeras_debrief.level.json`

Party: alex · start: xd_chamber · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=2026-12-30: 2.03 with the approved chamber, attendant and Alex; staging of the new art approved by the author 2026-12-30; design/levels/act2/APPROVED_ART_INTEGRATION.md

**Summary:** Alex waits in an opulent room over the clouds, reaches out for Evan among minds like his own, and hears from Xeras why the two of them were chosen.

**Goal:** Wait for General Xeras.

Design docs: —

Preview: `ai_context/previews/scenes/act2_xeras_debrief.webp` (all rooms); per room `ai_context/previews/rooms/act2_xeras_debrief__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `xd_chamber` | A chamber over the clouds | 427.2×360 | attendant, xeras |  | 19/4 |  |  |


## Runtime art loaded for this level (4.84 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/ac_cast_atlas.webp` | 3780×780 | 1.01 | not_recorded |
| `art/atlases/prototype/hx_kit_atlas.webp` | 3809×506 | 0.94 | not_recorded |
| `art/atlases/prototype/xd_cast_atlas.webp` | 4000×780 | 0.94 | not_recorded |
| `art/atlases/prototype/xd_kit_atlas.webp` | 4042×931 | 1.95 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/hx_kit_atlas.webp` | 16 | `ai_context/previews/environments/hx_kit_atlas.webp` |
| `art/atlases/prototype/xd_kit_atlas.webp` | 19 | `ai_context/previews/environments/xd_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_xd_aide` | 1 | 1 | narrator |  |
| `a2d_xd_arrival` | 9 | 10 | aide, alex |  |
| `a2d_xd_door` | 1 | 1 | narrator |  |
| `a2d_xd_truth` | 32 | 46 | alex, xeras |  |
| `a2d_xd_window` | 1 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `attendant`, `xeras`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_xeras_debrief <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
