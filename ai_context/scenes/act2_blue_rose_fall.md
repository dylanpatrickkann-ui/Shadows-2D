# The Blue Rose falls (`act2_blue_rose_fall`) — scene context

Region: unassigned · order: 7.01 · engine key: `act2_blue_rose_fall` · master: `content/levels/act2_blue_rose_fall/act2_blue_rose_fall.level.json`

Party: evan · start: br_deck · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.01, 3 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Evan rides the Blue Rose down into the sea, stands off Sophetia on the wet deck, sees the coast, and learns two-way telepathy under Tulio's eyes.

**Goal:** Hold on.

Design docs: `design/levels/act2/2_01_blue_rose_fall.md`

Preview: `ai_context/previews/scenes/act2_blue_rose_fall.webp` (all rooms); per room `ai_context/previews/rooms/act2_blue_rose_fall__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `br_deck` | The Blue Rose, falling | 1500×360 |  | br_adrift | 1/3 |  |  |
| `br_adrift` | Waterlogged deck | 1000×360 | emera, sophetia | br_tow | 1/3 |  |  |
| `br_tow` | Under tow: Tulio's ship | 1000×360 | civ_calais_02, emera |  | 0/1 |  |  |


## Runtime art loaded for this level (2.24 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |


## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_br_arrival` | 1 | 1 | narrator |  |
| `a2d_br_emera` | 1 | 1 | narrator |  |
| `a2d_br_emera2` | 2 | 3 | narrator |  |
| `a2d_br_fall_repair` | 1 | 2 | narrator |  |
| `a2d_br_fall_standoff` | 1 | 1 | narrator |  |
| `a2d_br_fall_tulio` | 1 | 2 | narrator |  |
| `a2d_br_fall_vow` | 1 | 1 | narrator |  |
| `a2d_br_sophetia` | 1 | 1 | narrator |  |
| `a2d_br_tulio` | 1 | 1 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `sophetia`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_blue_rose_fall <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
