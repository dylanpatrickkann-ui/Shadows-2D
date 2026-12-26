# Bellereve (`act2_a4_bellereve`) — scene context

Region: unassigned · order: 7.34 · engine key: `None` · master: `content/levels/act2_a4_bellereve/act2_a4_bellereve.level.json`

Party: alex · start: a4_inn · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of A4, 14 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Stolen horses, a mill, a game of dice, and a dream that knows him.

**Goal:** Get Rose a ride.

Design docs: —

Preview: `ai_context/previews/scenes/act2_a4_bellereve.webp` (all rooms); per room `ai_context/previews/rooms/act2_a4_bellereve__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `a4_inn` | Bellereve inn | 820×360 | rose, civ_calais_06 | a4_market | 14/6 |  |  |
| `a4_market` | Bellereve market | 1700×360 | civ_calais_08 | a4_inn, a4_mill, a4_yard, a4_ruin_a | 6/1 |  |  |
| `a4_mill` | Mill and workshop | 900×360 | civ_calais_07 | a4_market | 10/2 |  |  |
| `a4_yard` | Carriage yard | 1300×360 | civ_calais_04 | a4_market, a4_trail | 5/1 |  |  |
| `a4_trail` | Mercenary trail | 1300×360 |  | a4_yard, a4_hideout | 11/0 |  |  |
| `a4_hideout` | Mercenary hideout | 1500×360 |  | a4_trail | 7/3 |  |  |
| `a4_ruin_a` | Folded ruin: hall | 900×360 |  | a4_market, a4_ruin_b | 1/2 |  |  |
| `a4_ruin_b` | Folded ruin: the same hall | 900×360 |  | a4_ruin_a, a4_ruin_c | 2/2 |  |  |
| `a4_ruin_c` | Folded ruin: end chamber | 900×360 |  | a4_ruin_b, a4_ruin_a | 3/2 |  |  |
| `a4_d1` | Alex's bedroom | 700×360 |  |  | 12/2 |  |  |
| `a4_d2` | Crystal's bar | 800×360 |  |  | 27/3 |  |  |
| `a4_d3` | School | 1100×360 |  |  | 3/3 |  |  |
| `a4_d4` | Skatepark | 1280×360 |  |  | 26/2 |  |  |
| `a4_d5` | Crimson Sun | 1200×360 |  |  | 0/1 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_kit_atlas.png` | 142 | `ai_context/previews/environments/haven_kit_atlas.webp` |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 163 | `ai_context/previews/environments/haven_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_heraldry_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level4_kit_atlas.png` | 264 | `ai_context/previews/environments/level4_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |
| `art/atlases/prototype/wld_water_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_water_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_a4_arrival` | 1 | 1 | narrator |  |
| `a2d_a4_carter` | 3 | 3 | narrator |  |
| `a2d_a4_merchant` | 2 | 2 | narrator |  |
| `a2d_a4_millwright` | 3 | 3 | narrator |  |
| `a2d_a4_q2_ready` | 2 | 4 | narrator |  |
| `a2d_a4_q2_sleep` | 1 | 1 | narrator |  |
| `a2d_a4_q2_sun` | 2 | 4 | narrator |  |
| `a2d_a4_regular` | 4 | 4 | narrator | act2_a4_dice_cheat, act2_a4_dice_honest |
| `a2d_a4_rose` | 4 | 4 | narrator | disc_039_found |
| `a2d_a4_travel` | 1 | 1 | narrator |  |
| `a2d_a4_yarth` | 3 | 5 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_a4_bellereve <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
