# Out of Couronne (`act2_couronne_outskirts`) — scene context

Region: unassigned · order: 7.10 · engine key: `act2_couronne_outskirts` · master: `content/levels/act2_couronne_outskirts/act2_couronne_outskirts.level.json`

Party: sophetia · start: co_streets · tracker: type=level, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=2026-12-29: finished scenes of 2.17, 2 rooms; missing: the spider horror, Mist creatures; author review pending; design/levels/act2/FINISHED.md

**Summary:** Sophetia falls back through the outskirts as the Mist comes in, holds the gate with strangers, and meets Gretta.

**Goal:** Reach the gate.

Design docs: —

Preview: `ai_context/previews/scenes/act2_couronne_outskirts.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_outskirts__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `co_streets` | Falling back | 1400×360 |  | co_gate | 14/2 |  |  |
| `co_gate` | The outer gate | 1300×360 | tulio, gretta, crew_warren, civ_ardenne_09, civ_ardenne_07, civ_ardenne_01 |  | 16/5 |  |  |


## Runtime art loaded for this level (44.97 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 4096×676 | 1.07 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/gretta_axe_cast_atlas.webp` | 3808×2208 | 2.04 | not_recorded |
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 0.33 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 3958×511 | 1.77 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 32 | `ai_context/previews/environments/alex_combat_fx_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_magick_kit_atlas.webp` | 12 | `ai_context/previews/environments/wld_magick_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_co_arrival` | 2 | 2 | narrator |  |
| `a2d_co_gate_line` | 7 | 8 | gretta, narrator, tulio |  |
| `a2d_co_gate_meet` | 23 | 25 | gretta, narrator, sophetia, tulio |  |
| `a2d_co_gate_spider` | 19 | 21 | gretta, narrator, tulio, w |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_outskirts <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
