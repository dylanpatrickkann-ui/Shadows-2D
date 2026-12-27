# Out of Couronne (`act2_couronne_outskirts`) — scene context

Region: unassigned · order: 7.10 · engine key: `act2_couronne_outskirts` · master: `content/levels/act2_couronne_outskirts/act2_couronne_outskirts.level.json`

Party: sophetia · start: co_streets · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.17, 2 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Sophetia falls back through the outskirts as the Mist comes in, holds the gate with strangers, and meets Gretta.

**Goal:** Reach the gate.

Design docs: `design/levels/act2/2_17_couronne_outskirts.md`

Preview: `ai_context/previews/scenes/act2_couronne_outskirts.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_outskirts__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `co_streets` | Falling back | 1400×360 |  | co_gate | 10/2 |  |  |
| `co_gate` | The outer gate | 1300×360 | civ_calais_02, civ_ardenne_05, civ_ardenne_07, civ_ardenne_08 |  | 9/2 |  |  |


## Runtime art loaded for this level (28.64 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 4057×725 | 2.28 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 4051×822 | 3.21 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_co_arrival` | 1 | 1 | narrator |  |
| `a2d_co_gate_spider` | 1 | 2 | narrator |  |
| `a2d_co_gretta` | 2 | 2 | narrator |  |
| `a2d_co_survivor_a` | 1 | 1 | narrator |  |
| `a2d_co_survivor_b` | 1 | 1 | narrator |  |
| `a2d_co_tulio` | 2 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`sophetia`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_outskirts <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
