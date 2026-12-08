# Level 2: Breakfast with Dad (`level2_breakfast`) — scene context

Region: haven · order: 2 · engine key: `breakfast` · master: `content/levels/level2_breakfast/level2_breakfast.level.json`

Party: evan · start: diner · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=partial

**Summary:** Sunday, 11:53 a.m. Evan arrives late and hungover to breakfast with Chuck, who commits him to spending the afternoon together.

**Goal:** Talk to Dad, then leave the diner.

Design docs: `content/levels/level2_breakfast/brief.md`

Preview: `ai_context/previews/scenes/level2_breakfast.webp` (all rooms); per room `ai_context/previews/rooms/level2_breakfast__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `diner` | The diner | 800×360 | chuck, diner_server, resident_navy_hoodie, resident_rust_headphones, resident_teal_jacket, commuter_a, commuter_b, commuter_c, commuter_b, commuter_d, commuter_ |  | 54/3 |  |  |


## Runtime art loaded for this level (2.17 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/haven_residents_b_atlas.webp` | 4032×2688 | 2.17 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_kit_atlas.png` | 142 | `ai_context/previews/environments/haven_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level4_kit_atlas.png` | 264 | `ai_context/previews/environments/level4_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `diner_sunday_breakfast` | 75 | 84 | chuck, evan, narrator, waitress | afternoon_with_chuck_committed, diner_afternoon_bargained, diner_afternoon_challenged, diner_afternoon_opened_up, diner_breakfast_completed, diner_drinking_admi |
| `l2_server` | 3 | 3 | server |  |


## Characters (packs in `ai_context/characters/`)

`chuck`, `commuter_a`, `commuter_b`, `commuter_c`, `commuter_d`, `diner_server`, `evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py level2_breakfast <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
