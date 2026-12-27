# The wreck (`act2_blue_rose_wreck`) — scene context

Region: unassigned · order: 7.06 · engine key: `act2_blue_rose_wreck` · master: `content/levels/act2_blue_rose_wreck/act2_blue_rose_wreck.level.json`

Party: sophetia · start: bw_overlook · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.10, 2 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** An unnamed officer draws above Couronne. On the beach Sophetia reads the wreck, survives the trap, feels the Aether tear, and parts from Tulio.

**Goal:** Look at what they left.

Design docs: `design/levels/act2/2_10_blue_rose_wreck.md`

Preview: `ai_context/previews/scenes/act2_blue_rose_wreck.webp` (all rooms); per room `ai_context/previews/rooms/act2_blue_rose_wreck__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `bw_overlook` | Above Couronne | 900×360 |  |  | 0/1 | cinematic |  |
| `bw_beach` | The beach | 1400×360 | civ_calais_02 |  | 4/5 |  |  |


## Runtime art loaded for this level (0.66 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |


Cinematic rooms (extra, decoded only while shown): `bw_overlook` +0.0 MB


## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_bw_arrival` | 1 | 1 | narrator |  |
| `a2d_bw_tulio` | 1 | 1 | narrator |  |
| `a2d_bw_wreck_blast` | 1 | 2 | narrator |  |
| `a2d_bw_wreck_tear` | 1 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`sophetia`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_blue_rose_wreck <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
