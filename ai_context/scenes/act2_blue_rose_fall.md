# Below (`act2_blue_rose_fall`) — scene context

Region: unassigned · order: 7.01 · engine key: `act2_blue_rose_fall` · master: `content/levels/act2_blue_rose_fall/act2_blue_rose_fall.level.json`

Party: evan · start: br_adrift · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.01, 3 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Adrift within sight of the coast, Evan and Emera face Sophetia. Captain Lisandro comes for Rose and finds two prisoners instead, and Evan learns that Emera can think back at him.

**Goal:** Look at the shore.

Design docs: —

Preview: `ai_context/previews/scenes/act2_blue_rose_fall.webp` (all rooms); per room `ai_context/previews/rooms/act2_blue_rose_fall__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `br_adrift` | The Blue Rose, adrift | 1113×371 | emera, sophetia, tulio, crew_warren, crew_grey, crew_dark, crew_red |  | 70/4 |  | `art/source/fangs_point_recovered_2026_12_19/dawn_over_the_rugged_coast.png` |
| `br_passage` | Off Couronne | 1113×371 | crew_old, crew_lad, crew_ginger |  | 43/1 | cinematic | `art/rooms/tulio_ship/couronne_harbor.webp` |
| `br_tow` | Tulio's deck | 900×371 | emera, crew_shaved, crew_bosun, crew_cap, tulio, sophetia |  | 18/4 |  |  |


## Runtime art loaded for this level (33.17 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 1.2 | not_recorded |
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 3862×1147 | 2.85 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_ship_atlas.webp` | 4066×1353 | 2.91 | not_recorded |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 4081×1919 | 5.3 | not_recorded |
| `art/rooms/tulio_ship/couronne_harbor.webp` | 2172×724 | 2.33 | not_recorded |
| `art/source/fangs_point_recovered_2026_12_19/dawn_over_the_rugged_coast.png` | 2172×724 | 2.57 | candidate |


Cinematic rooms (extra, decoded only while shown): `br_passage` +0.0 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 14 | `ai_context/previews/environments/blue_rose_hd_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/tulio_ship_atlas.webp` | 31 | `ai_context/previews/environments/tulio_ship_atlas.webp` |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 42 | `ai_context/previews/environments/tulio_ship_rooms_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_br_arrival` | 11 | 15 | emera, evan, sophetia |  |
| `a2d_br_city` | 1 | 2 | narrator |  |
| `a2d_br_coast` | 5 | 5 | emera, narrator, sophetia |  |
| `a2d_br_crew` | 1 | 1 | narrator |  |
| `a2d_br_emera` | 1 | 1 | narrator |  |
| `a2d_br_emera2` | 1 | 1 | narrator |  |
| `a2d_br_mindvoice` | 6 | 8 | emera_mind, evan_mind |  |
| `a2d_br_sophetia` | 1 | 1 | narrator |  |
| `a2d_br_tulio` | 15 | 22 | crew, emera_mind, evan_mind, sophetia, tulio |  |
| `a2d_br_vow` | 17 | 21 | emera, evan, evan_mind, sophetia, tulio |  |
| `a2d_br_word` | 4 | 5 | emera, evan, narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_blue_rose_fall <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
