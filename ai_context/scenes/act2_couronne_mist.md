# The Mist (`act2_couronne_mist`) — scene context

Region: unassigned · order: 7.09 · engine key: `act2_couronne_mist` · master: `content/levels/act2_couronne_mist/act2_couronne_mist.level.json`

Party: evan · start: cm_shack · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-30: 2.15 and 2.16 with the shack, the slums, the wall and its furrow, the boot knife, Tulio's combat sheet, the Kindred creature; staging of the new art waits for the author; design/levels/act2/PRELUDE_ART_INTEGRATION.md

**Summary:** Evan reads a life he was not offered, makes a deal with Veraken, runs from the Mist, outlasts Tulio, and is called kindred by something with too many mouths.

**Goal:** Earn the boy's help.

Design docs: —

Preview: `ai_context/previews/scenes/act2_couronne_mist.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_mist__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `cm_shack` | Veraken's shack | 400×360 | veraken, emera |  | 6/3 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-05.png` |
| `cm_slums` | The slums, running | 984×360 | emera, veraken, emera, veraken | cm_court | 4/2 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-02.png` |
| `cm_court` | Ruined courtyard | 1200×360 | emera, veraken, tulio, crew_warren, crew_francois, crew_ginger, crew_dark, crew_shaved, crew_red, kindred_maw |  | 7/3 |  | `art/rooms/couronne/wall_mirrored.webp` |
| `cm_forest` | The forest under the wall | 1300×360 | emera, veraken |  | 13/1 |  |  |


## Runtime art loaded for this level (64.86 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 1.2 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 1.62 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/kindred_cast_atlas.webp` | 3920×2240 | 1.98 | not_recorded |
| `art/atlases/prototype/kindred_parts_atlas.webp` | 3957×406 | 0.82 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_duel_cast_atlas.webp` | 3328×2208 | 1.47 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 3839×533 | 2.09 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 3947×390 | 1.45 | not_recorded |
| `art/rooms/couronne/wall_mirrored.webp` | 2172×724 | 2.09 | not_recorded |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-02.png` | 2172×724 | 2.96 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-05.png` | 1860×846 | 2.34 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-09.png` | 2172×724 | 2.66 | approved_source |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_dock_kit_atlas.png` | 82 | `ai_context/previews/environments/haven_dock_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/kindred_parts_atlas.webp` | 15 | `ai_context/previews/environments/kindred_parts_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_cm_arrival` | 10 | 11 | evan, narrator, veraken |  |
| `a2d_cm_mist_call` | 17 | 18 | emera, evan, narrator, they_mind |  |
| `a2d_cm_mist_come` | 28 | 29 | emera, emera_mind, evan, evan_mind, narrator, tulio, veraken |  |
| `a2d_cm_mist_deal` | 16 | 18 | emera, evan, narrator, veraken |  |
| `a2d_cm_mist_forest` | 5 | 5 | emera, narrator |  |
| `a2d_cm_mist_kindred` | 20 | 20 | emera, evan, it_mind, narrator, tulio |  |
| `a2d_cm_mist_read` | 2 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `kindred_maw`, `tulio`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_mist <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
