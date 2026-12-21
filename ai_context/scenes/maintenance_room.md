# Haven: Maintenance room (`maintenance_room`) — scene context

Region: unassigned · order: 6.2 · engine key: `maintenance` · master: `content/levels/maintenance_room/maintenance_room.level.json`

Party: evan · start: maintenance · tracker: type=level, written=yes, art_requested=partial, art_in=partial, integrated=partial, tested=partial

**Summary:** Evan and Alex hide after escaping the hospital. Drawing, their first use of magick, and a voicemail to Emera.

**Goal:** Talk to Alex.

Design docs: `design/gdd/briefs/maintenance_room.md`, `design/levels/maintenance_room_first_pass.md`

Preview: `ai_context/previews/scenes/maintenance_room.webp` (all rooms); per room `ai_context/previews/rooms/maintenance_room__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `maintenance` | Maintenance room — 4:12 a.m. | 300×360 | alex_hospital, rose_escape |  | 14/12 |  |  |


## Runtime art loaded for this level (7.05 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/haven_engineering_kit_atlas.webp` | 4046×2034 | 7.05 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_engineering_kit_atlas.webp` | 54 | `ai_context/previews/environments/haven_engineering_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `mr_cabinet_inspect` | 1 | 1 | narrator |  |
| `mr_draw_1` | 1 | 1 | narrator |  |
| `mr_draw_2` | 1 | 1 | narrator |  |
| `mr_draw_3` | 1 | 1 | narrator |  |
| `mr_first_reach` | 6 | 7 | alex, evan, narrator |  |
| `mr_help_argument` | 15 | 16 | alex, evan, narrator |  |
| `mr_land` | 4 | 4 | alex, evan, narrator | mr_coast_revealed |
| `mr_magick_demo` | 8 | 10 | alex, evan, narrator |  |
| `mr_nothing_free` | 11 | 13 | alex, evan, narrator | mr_cabinet_down |
| `mr_phone_choice` | 7 | 7 | alex, evan, narrator |  |
| `mr_rose` | 5 | 5 | alex, evan, narrator, rose |  |
| `mr_voicemail` | 3 | 5 | evan, narrator |  |
| `mr_window` | 14 | 16 | alex, evan |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `alex_hospital`, `evan`, `rose`, `rose_escape`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py maintenance_room <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
