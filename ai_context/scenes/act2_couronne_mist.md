# The Mist (`act2_couronne_mist`) — scene context

Region: unassigned · order: 7.09 · engine key: `act2_couronne_mist` · master: `content/levels/act2_couronne_mist/act2_couronne_mist.level.json`

Party: evan · start: cm_shack · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.15, 3 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Evan reads a life he was not offered, makes a deal with Veraken, runs from the Mist, and has to outlast Tulio.

**Goal:** Earn the boy's help.

Design docs: `design/levels/act2/2_15_couronne_mist.md`

Preview: `ai_context/previews/scenes/act2_couronne_mist.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_mist__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `cm_shack` | Veraken's shack | 760×360 | veraken, emera | cm_slums | 0/3 |  |  |
| `cm_slums` | The slums, running | 1300×360 |  | cm_court | 5/1 |  |  |
| `cm_court` | Ruined courtyard | 1200×360 | veraken |  | 0/2 |  |  |


## Runtime art loaded for this level (18.29 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_cm_arrival` | 1 | 1 | narrator |  |
| `a2d_cm_emera` | 1 | 1 | narrator |  |
| `a2d_cm_mist_call` | 1 | 1 | narrator |  |
| `a2d_cm_mist_kindred` | 2 | 4 | narrator |  |
| `a2d_cm_veraken` | 2 | 3 | narrator |  |
| `a2d_cm_veraken2` | 2 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_mist <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
