# Test: innate utilities (`test_utilities`) — scene context

Region: haven · order: test · engine key: `utiltest` · master: `content/levels/test_utilities/test_utilities.level.json` · TEST LEVEL

Party: evan, alex, gretta, tulio, emera, sophetia, veraken, rose · start: utility_yard · tracker: type=level, written=yes, art_requested=no, art_in=no, integrated=partial, tested=partial

**Summary:** Non-canon utility practice room. Reuses approved assets. The target is a practice drone, not the future Haven mech boss.

**Goal:** U: utility. E: examine/talk/check. C: switch. Repair the terminal, interpret the glyphs, or steal the necklace. Optional drone combat locks switching.

Design docs: —

Preview: `ai_context/previews/scenes/test_utilities.webp` (all rooms); per room `ai_context/previews/rooms/test_utilities__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `utility_yard` | Utility practice yard | 655×360 | white_jacket_guy |  | 7/1 |  |  |


## Runtime art loaded for this level (3.65 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |


## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `utility_practice` | 1 | 1 | white_jacket_guy |  |
| `utility_thoughts` | 1 | 1 | white_jacket_guy |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `emera`, `evan`, `gretta`, `rose`, `sophetia`, `tulio`, `veraken`, `white_jacket_guy`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_utilities <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
