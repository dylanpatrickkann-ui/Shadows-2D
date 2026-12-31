# Off Tulio's ship (`act2_tulio_ship_escape`) — scene context

Region: unassigned · order: 7.04 · engine key: `act2_tulio_ship_escape` · master: `content/levels/act2_tulio_ship_escape/act2_tulio_ship_escape.level.json`

Party: evan · start: ts_cell · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-29: finished scenes of 2.07, 5 rooms: approved ship art, manuscript dialogue; author review pending; design/levels/act2/FINISHED.md

**Summary:** Evan paints with smoke, talks a plan over with Emera mind to mind, sneaks past boards that have not broken yet, bluffs a bomb and cuts the tow rope.

**Goal:** Get to Emera.

Design docs: —

Preview: `ai_context/previews/scenes/act2_tulio_ship_escape.webp` (all rooms); per room `ai_context/previews/rooms/act2_tulio_ship_escape__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `ts_cell` | Below decks: the cell | 760×360 |  | ts_hold | 25/3 |  |  |
| `ts_hold` | Below decks: the hold | 1300×360 | crew_drunk | ts_cell, ts_emcell, ts_deck | 49/1 |  |  |
| `ts_emcell` | The nicer cell | 760×360 | emera | ts_hold | 19/1 |  |  |
| `ts_deck` | On deck | 1300×360 | tulio, crew_bosun, crew_ginger, crew_grey, crew_shaved, crew_dark, emera, emera |  | 42/4 |  |  |
| `ts_shore` | The shore | 1113×371 | tulio, sophetia, crew_old |  | 42/1 | cinematic | `art/source/tulio_ship_2026_12_28/original_pngs/08_wreck/24_ts09a_moonlit_beach.png` |


## Runtime art loaded for this level (37.17 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 1.2 | not_recorded |
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 3862×1147 | 2.85 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 1.62 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/tow_rope_cast_atlas.webp` | 3680×1500 | 1.53 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 4081×1919 | 5.3 | not_recorded |
| `art/rooms/tulio_ship/couronne_harbor.webp` | 2172×724 | 2.33 | not_recorded |
| `art/source/tulio_ship_2026_12_28/original_pngs/08_wreck/24_ts09a_moonlit_beach.png` | 2172×724 | 2.42 | approved |


Cinematic rooms (extra, decoded only while shown): `ts_shore` +4.48 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 14 | `ai_context/previews/environments/blue_rose_hd_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/tulio_ship_atlas.webp` | 31 | `ai_context/previews/environments/tulio_ship_atlas.webp` |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 42 | `ai_context/previews/environments/tulio_ship_rooms_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_ts_arrival` | 2 | 2 | narrator |  |
| `a2d_ts_drunk` | 1 | 1 | narrator |  |
| `a2d_ts_escape_aground` | 3 | 3 | hero, narrator |  |
| `a2d_ts_escape_bluff` | 9 | 12 | emera, hand, hero |  |
| `a2d_ts_escape_mind` | 21 | 24 | emera_mind, evan_mind, narrator |  |
| `a2d_ts_escape_plan` | 3 | 3 | emera_mind, evan_mind |  |
| `a2d_ts_escape_sight` | 4 | 4 | narrator |  |
| `a2d_ts_escape_smoke` | 4 | 4 | guard, narrator |  |
| `a2d_ts_escape_wheel` | 2 | 3 | narrator, tulio |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_tulio_ship_escape <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
