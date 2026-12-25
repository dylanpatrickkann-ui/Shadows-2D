# Haven: Maintenance room (`maintenance_room`) — scene context

Region: unassigned · order: 6.2 · engine key: `maintenance` · master: `content/levels/maintenance_room/maintenance_room.level.json`

Party: evan · start: maintenance · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=partial, tested=yes

**Summary:** Evan and Alex hide after escaping the hospital. Drawing, their first use of magick, and a voicemail to Emera.

**Goal:** Talk to Alex.

Design docs: `design/gdd/briefs/maintenance_room.md`, `design/levels/maintenance_room/INTEGRATION.md`, `design/levels/maintenance_room/handoff/CLAUDE_TASK.md`, `design/levels/maintenance_room/handoff/README.md`, `design/levels/maintenance_room/handoff_supplement/CLAUDE_TASK.md`, `design/levels/maintenance_room/handoff_supplement/README.md`, `design/levels/maintenance_room_first_pass.md`

Preview: `ai_context/previews/scenes/maintenance_room.webp` (all rooms); per room `ai_context/previews/rooms/maintenance_room__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `maintenance` | Maintenance room — 4:12 a.m. | 279.273×360 | alex_hospital, alex_companion, rose_escape |  | 41/12 |  | `art/source/maintenance_room_2026_12_24/01_maintenance_room_background.png` |


## Runtime art loaded for this level (15.42 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/evan_hospital_walk_atlas.webp` | 3024×456 | 0.55 | not_recorded |
| `art/atlases/prototype/haven_engineering_kit_atlas.webp` | 4046×2034 | 7.05 | not_recorded |
| `art/atlases/prototype/maintenance_cast_atlas.webp` | 4032×2590 | 3.24 | not_recorded |
| `art/atlases/prototype/maintenance_kit_atlas.webp` | 4073×590 | 1.85 | not_recorded |
| `art/rooms/maintenance_room/cord_ear.png` | 480×560 | 0.03 | not_recorded |
| `art/rooms/maintenance_room/cord_low.png` | 480×560 | 0.01 | not_recorded |
| `art/rooms/maintenance_room/paper_0.png` | 312×60 | 0.03 | not_recorded |
| `art/rooms/maintenance_room/paper_1.png` | 312×60 | 0.03 | not_recorded |
| `art/rooms/maintenance_room/paper_2.png` | 312×60 | 0.04 | not_recorded |
| `art/rooms/maintenance_room/paper_3.png` | 312×60 | 0.04 | not_recorded |
| `art/rooms/maintenance_room/shelf_cut.png` | 322×436 | 0.23 | not_recorded |
| `art/rooms/maintenance_room/window_clouds.png` | 777×227 | 0.24 | not_recorded |
| `art/rooms/maintenance_room/window_coast.png` | 777×227 | 0.24 | not_recorded |
| `art/source/maintenance_room_2026_12_24/01_maintenance_room_background.png` | 2048×768 | 1.85 | approved |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/haven_engineering_kit_atlas.webp` | 54 | `ai_context/previews/environments/haven_engineering_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/maintenance_kit_atlas.webp` | 18 | `ai_context/previews/environments/maintenance_kit_atlas.webp` |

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

`alex`, `alex_companion`, `alex_hospital`, `evan`, `rose`, `rose_escape`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py maintenance_room <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
