# Out of Couronne (`act2_couronne_outskirts`) — scene context

Region: unassigned · order: 7.10 · engine key: `act2_couronne_outskirts` · master: `content/levels/act2_couronne_outskirts/act2_couronne_outskirts.level.json`

Party: sophetia · start: co_streets · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-30: 2.17 with the corrupted street, the gate and the spider; missing: Mist crawler and skitterer; staging of the new art waits for the author; design/levels/act2/PRELUDE_ART_INTEGRATION.md

**Summary:** Sophetia falls back through the outskirts as the Mist comes in, holds the gate with strangers, and meets Gretta.

**Goal:** Reach the gate.

Design docs: —

Preview: `ai_context/previews/scenes/act2_couronne_outskirts.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_outskirts__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `co_streets` | Falling back | 1060×360 |  | co_gate | 8/2 |  | `art/source/act2_prelude_2026_12_30/originals/couronne/cou-08.png` |
| `co_gate` | The outer gate | 1020×360 | tulio, gretta, crew_warren, imperial_guard_b, pilgrim_d, pilgrim_f, spider_horror, spider_horror |  | 10/5 |  | `art/rooms/couronne/gate_mirrored.webp` |


## Runtime art loaded for this level (37.29 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/couronne_overlays_atlas.webp` | 3134×432 | 1.25 | not_recorded |
| `art/atlases/prototype/couronne_props_atlas.webp` | 3142×270 | 0.8 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/gretta_axe_cast_atlas.webp` | 3808×2208 | 2.04 | not_recorded |
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imperial_guard_cast_atlas.webp` | 3520×3096 | 1.84 | not_recorded |
| `art/atlases/prototype/imperial_pilgrim_cast_atlas.webp` | 2304×984 | 0.77 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/spider_horror_cast_atlas.webp` | 3760×2800 | 3.45 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/tulio_duel_cast_atlas.webp` | 3328×2208 | 1.47 | not_recorded |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 3958×511 | 1.77 | not_recorded |
| `art/rooms/couronne/gate_mirrored.webp` | 2172×724 | 2.08 | not_recorded |
| `art/source/act2_prelude_2026_12_30/originals/couronne/cou-08.png` | 2172×724 | 3.06 | approved_source |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/couronne_overlays_atlas.webp` | 8 | `ai_context/previews/environments/couronne_overlays_atlas.webp` |
| `art/atlases/prototype/couronne_props_atlas.webp` | 8 | `ai_context/previews/environments/couronne_props_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_magick_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_co_arrival` | 2 | 2 | narrator |  |
| `a2d_co_gate_line` | 7 | 8 | gretta, narrator, tulio |  |
| `a2d_co_gate_meet` | 23 | 25 | gretta, narrator, sophetia, tulio |  |
| `a2d_co_gate_spider` | 19 | 21 | gretta, narrator, tulio, w |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `sophetia`, `spider_horror`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_outskirts <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
