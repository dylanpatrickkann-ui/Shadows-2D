# The debrief (`act2_xeras_debrief`) — scene context

Region: unassigned · order: 7.02 · engine key: `act2_xeras_debrief` · master: `content/levels/act2_xeras_debrief/act2_xeras_debrief.level.json`

Party: alex · start: xd_chamber · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.03, 1 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Alex waits in an opulent room over the clouds, reaches out for Evan among minds like his own, and hears from Xeras why the two of them were chosen.

**Goal:** Wait for General Xeras.

Design docs: —

Preview: `ai_context/previews/scenes/act2_xeras_debrief.webp` (all rooms); per room `ai_context/previews/rooms/act2_xeras_debrief__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `xd_chamber` | A chamber over the clouds | 760×360 | receptionist, xeras |  | 13/4 |  |  |


## Runtime art loaded for this level (10.83 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 4096×676 | 1.07 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 1.97 | not_recorded |
| `art/source/fangs_point_recovered_2026_12_19/dawn_above_the_cloud_ocean.png` | 2172×724 | 2.19 | candidate |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 32 | `ai_context/previews/environments/alex_combat_fx_atlas.webp` |
| `art/atlases/prototype/haven_kit_atlas.png` | 142 | `ai_context/previews/environments/haven_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_xd_aide` | 1 | 1 | narrator |  |
| `a2d_xd_arrival` | 9 | 10 | aide, alex |  |
| `a2d_xd_door` | 1 | 1 | narrator |  |
| `a2d_xd_truth` | 32 | 46 | alex, xeras |  |
| `a2d_xd_window` | 1 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `receptionist`, `xeras`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_xeras_debrief <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
