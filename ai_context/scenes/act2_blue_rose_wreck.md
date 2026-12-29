# The wreck (`act2_blue_rose_wreck`) — scene context

Region: unassigned · order: 7.06 · engine key: `act2_blue_rose_wreck` · master: `content/levels/act2_blue_rose_wreck/act2_blue_rose_wreck.level.json`

Party: sophetia · start: bw_overlook · tracker: type=level, written=yes, art_requested=yes, art_in=partial, integrated=yes, tested=2026-12-29: beach, both ships, blast and wreck staged in Godot; overlook still greybox; placeholder text; author review pending

**Summary:** An unnamed officer draws above Couronne. On the beach Sophetia reads the wreck, survives the trap, feels the Aether tear, and parts from Tulio.

**Goal:** Look at what they left.

Design docs: `design/levels/act2/2_10_blue_rose_wreck.md`

Preview: `ai_context/previews/scenes/act2_blue_rose_wreck.webp` (all rooms); per room `ai_context/previews/rooms/act2_blue_rose_wreck__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `bw_overlook` | Above Couronne | 900×360 |  |  | 0/1 | cinematic |  |
| `bw_beach` | The beach | 1400×360 | tulio, crew_red, crew_shaved, crew_francois |  | 87/6 |  | `art/source/tulio_ship_2026_12_28/original_pngs/08_wreck/24_ts09a_moonlit_beach.png` |


## Runtime art loaded for this level (18.49 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 3862×1147 | 2.85 | not_recorded |
| `art/atlases/prototype/blue_rose_wreck_atlas.webp` | 3972×527 | 1.21 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/haven_vfx_atlas.webp` | 4052×720 | 1.08 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/steamworks_fx_atlas.webp` | 2961×238 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_ship_atlas.webp` | 4066×1353 | 2.91 | not_recorded |
| `art/source/tulio_ship_2026_12_28/original_pngs/08_wreck/24_ts09a_moonlit_beach.png` | 2172×724 | 2.42 | approved |


Cinematic rooms (extra, decoded only while shown): `bw_overlook` +0.0 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 14 | `ai_context/previews/environments/blue_rose_hd_atlas.webp` |
| `art/atlases/prototype/blue_rose_wreck_atlas.webp` | 14 | `ai_context/previews/environments/blue_rose_wreck_atlas.webp` |
| `art/atlases/prototype/haven_vfx_atlas.webp` | 36 | `ai_context/previews/environments/haven_vfx_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/steamworks_fx_atlas.webp` | 24 | `ai_context/previews/environments/steamworks_fx_atlas.webp` |
| `art/atlases/prototype/tulio_ship_atlas.webp` | 31 | `ai_context/previews/environments/tulio_ship_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_bw_arrival` | 1 | 1 | narrator |  |
| `a2d_bw_tulio` | 1 | 1 | narrator |  |
| `a2d_bw_wreck_blast` | 1 | 2 | narrator |  |
| `a2d_bw_wreck_tear` | 1 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_blue_rose_wreck <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
