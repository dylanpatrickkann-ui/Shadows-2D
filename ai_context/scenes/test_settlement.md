# Test: Settlement kit and Veraken (`test_settlement`) — scene context

Region: empire · order: test · engine key: `settest` · master: `content/levels/test_settlement/test_settlement.level.json` · TEST LEVEL

Party: evan · start: set_scale · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** Imperial Settlement Kit v1, Veraken approved art and pilot civilians: scale, state pairs, three settlement block-outs, interiors and all Veraken animation families.

**Goal:** Walk the seven settlement validation rooms.

Design docs: —

Preview: `ai_context/previews/scenes/test_settlement.webp` (all rooms); per room `ai_context/previews/rooms/test_settlement__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `set_scale` | Settlement test: scale and state pairs | 1500×360 | veraken, veraken_hood, civ_ostet_01, civ_ostet_05, civ_ostet_07, civ_ostet_08 | set_ostet | 32/2 |  |  |
| `set_ostet` | Settlement test: Ostet village | 2100×360 | civ_ostet_01, civ_ostet_02, civ_ostet_03, civ_ostet_04, civ_ostet_05, civ_ostet_06, civ_ostet_07, civ_ostet_08 | set_scale, set_rural | 24/0 |  |  |
| `set_rural` | Settlement test: Ostet outskirts, rural homes | 2000×360 |  | set_ostet, set_calais | 12/0 |  |  |
| `set_calais` | Settlement test: Calais market | 2200×360 | civ_calais_01, civ_calais_02, civ_calais_03, civ_calais_04, civ_calais_05, civ_calais_06, civ_calais_07, civ_calais_08, civ_calais_09 | set_rural, set_ardenne | 28/0 |  |  |
| `set_ardenne` | Settlement test: Ardenne checkpoint and ruins | 2200×360 | civ_ardenne_01, civ_ardenne_02, civ_ardenne_03, civ_ardenne_04, civ_ardenne_05, civ_ardenne_06, civ_ardenne_07, civ_ardenne_08, civ_ardenne_09, civ_ardenne_10,  | set_calais, set_interiors | 27/0 |  |  |
| `set_interiors` | Settlement test: tavern, home, smithy, mage guild | 1500×360 |  | set_ardenne, set_veraken | 27/0 |  |  |
| `set_veraken` | Settlement test: Veraken animation families | 1900×360 | veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken, veraken | set_interiors | 6/0 |  |  |


## Runtime art loaded for this level (41.23 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 4059×900 | 3.54 | not_recorded |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 3887×984 | 4.0 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 3793×809 | 2.55 | not_recorded |
| `art/atlases/prototype/imp_set_market_kit_atlas.webp` | 4038×808 | 3.37 | not_recorded |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 3952×1224 | 4.27 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 3838×803 | 2.1 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 2.73 | not_recorded |
| `art/atlases/prototype/veraken_chain_fx_atlas.webp` | 1640×357 | 0.33 | not_recorded |
| `art/atlases/prototype/veraken_hood_cast_atlas.webp` | 3200×816 | 0.85 | not_recorded |
| `art/atlases/prototype/veraken_pairs_atlas.webp` | 2688×960 | 1.06 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_civic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_civic_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_interior_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_interior_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_market_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_market_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_street_kit_atlas.webp` | 24 | `ai_context/previews/environments/imp_set_street_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_trades_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_trades_kit_atlas.webp` |
| `art/atlases/prototype/veraken_chain_fx_atlas.webp` | 6 | `ai_context/previews/environments/veraken_chain_fx_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`, `pair_alex_veraken`, `pair_evan_veraken`, `pair_evan_veraken_drawing`, `veraken`, `veraken_hood`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_settlement <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
