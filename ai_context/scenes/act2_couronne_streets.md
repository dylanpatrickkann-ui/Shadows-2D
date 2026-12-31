# Couronne (`act2_couronne_streets`) — scene context

Region: unassigned · order: 7.07 · engine key: `act2_couronne_streets` · master: `content/levels/act2_couronne_streets/act2_couronne_streets.level.json`

Party: evan · start: cs_gate · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-30: 2.11 to 2.13 with the painted streets, docks, slums and ruin, pilgrims, city guards, the chain, Mays; staging of the new art waits for the author; design/levels/act2/PRELUDE_ART_INTEGRATION.md

**Summary:** Evan and Emera slip in with the pilgrims, lose their only way out to a pickpocket, catch him, and make enemies of the city guard. Above the city Sophetia is too late.

**Goal:** Find a way out of the city.

Design docs: —

Preview: `ai_context/previews/scenes/act2_couronne_streets.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_streets__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `cs_gate` | Pilgrim gate | 1060×360 | emera, pilgrim_a, pilgrim_b, pilgrim_c, pilgrim_e, pilgrim_f | cs_docks | 3/1 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-01.png` |
| `cs_docks` | Couronne docks | 1060×360 | crew_old, veraken, crew_cap, civ_calais_03 | cs_gate, cs_alley | 14/3 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-03.png` |
| `cs_alley` | Slum alleys | 984×360 | veraken, imperial_guard, imperial_guard_b | cs_docks | 6/4 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-02.png` |
| `cs_ruin` | The burned temple above the city | 1280×360 | sophetia, sophetia, sophetia, sophetia, rainoc, mays, haven_warlock_coat |  | 3/2 | cinematic | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-07.png` |


## Runtime art loaded for this level (48.33 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 1.2 | not_recorded |
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 4096×676 | 1.07 | not_recorded |
| `art/atlases/prototype/emera_lift_cast_atlas.webp` | 3360×1428 | 2.07 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 1.62 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_market_kit_atlas.webp` | 4038×808 | 3.37 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/imperial_guard_cast_atlas.webp` | 3520×3096 | 1.84 | not_recorded |
| `art/atlases/prototype/imperial_pilgrim_cast_atlas.webp` | 2304×984 | 0.77 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 4081×1919 | 5.3 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-01.png` | 2172×724 | 3.01 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-02.png` | 2172×724 | 2.96 | approved_source |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-03.png` | 2172×724 | 2.83 | approved_source |


Cinematic rooms (extra, decoded only while shown): `cs_ruin` +17.37 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 32 | `ai_context/previews/environments/alex_combat_fx_atlas.webp` |
| `art/atlases/prototype/fp_finale_fx_atlas.webp` | 37 | `ai_context/previews/environments/fp_finale_fx_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_market_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_market_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/tulio_ship_rooms_atlas.webp` | 42 | `ai_context/previews/environments/tulio_ship_rooms_atlas.webp` |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_magick_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_cs_arrival` | 3 | 3 | narrator |  |
| `a2d_cs_thief_docks` | 14 | 15 | emera, evan, narrator |  |
| `a2d_cs_thief_kid` | 4 | 4 | evan, narrator |  |
| `a2d_cs_thief_mind` | 18 | 19 | boy, evan, evan_mind, ga, gb, narrator |  |
| `a2d_cs_thief_missing` | 27 | 37 | emera, evan, narrator |  |
| `a2d_cs_thief_passage` | 11 | 13 | boy, emera, evan, narrator, sailor |  |
| `a2d_cs_thief_ritual` | 16 | 16 | narrator, rainoc, sophetia |  |
| `a2d_cs_thief_run` | 7 | 7 | boy, emera, evan, narrator |  |
| `a2d_cs_thief_summoning` | 9 | 9 | mays_mind, narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `haven_warlock_coat`, `imperial_guard`, `mays`, `rainoc`, `sophetia`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_streets <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
