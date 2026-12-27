# The debrief (`act2_xeras_debrief`) — scene context

Region: unassigned · order: 7.02 · engine key: `act2_xeras_debrief` · master: `content/levels/act2_xeras_debrief/act2_xeras_debrief.level.json`

Party: alex · start: xd_chamber · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.03, 1 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Alex wakes to a drink and a view, sweeps the building for minds, finds Xeras, and hears what he was for.

**Goal:** Find out what they want.

Design docs: `design/levels/act2/2_03_xeras_debrief.md`

Preview: `ai_context/previews/scenes/act2_xeras_debrief.webp` (all rooms); per room `ai_context/previews/rooms/act2_xeras_debrief__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `xd_chamber` | A chamber over the clouds | 1000×360 | xeras |  | 3/5 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_xd_arrival` | 1 | 1 | narrator |  |
| `a2d_xd_debrief_truth` | 2 | 4 | narrator |  |
| `a2d_xd_xeras` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `xeras`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_xeras_debrief <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
