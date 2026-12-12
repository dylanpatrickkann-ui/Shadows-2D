# Test: Imperial kit (`test_imperial`) — scene context

Region: empire · order: test · engine key: `imptest` · master: `content/levels/test_imperial/test_imperial.level.json` · TEST LEVEL

Party: evan · start: imp_scale · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** Imperial EDK v1 (EDK-02) validation: scale against Evan, modular tents and palisade, gate states, furniture anchors, fixture flames with random phases, smoke/steam/ember plumes, far camp clusters, a tavern interior and an abandoned camp.

**Goal:** Walk the six Imperial validation rooms.

Design docs: —

Preview: `ai_context/previews/scenes/test_imperial.webp` (all rooms); per room `ai_context/previews/rooms/test_imperial__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `imp_scale` | Imperial test: scale validation | 1500×360 |  | imp_ostet_camp | 30/0 |  |  |
| `imp_ostet_camp` | Imperial test: Evan's second camp near Ostet | 1700×360 |  | imp_scale, imp_refugee_road | 47/0 |  |  |
| `imp_refugee_road` | Imperial test: Sophetia's refugee road | 1600×360 |  | imp_ostet_camp, imp_garrison | 25/0 |  |  |
| `imp_garrison` | Imperial test: military encampment | 1900×360 |  | imp_refugee_road, imp_tavern | 35/2 |  |  |
| `imp_tavern` | Imperial test: town tavern (shared props outside a camp) | 820×360 |  | imp_garrison, imp_abandoned | 34/0 |  |  |
| `imp_abandoned` | Imperial test: abandoned roadside camp | 1300×360 |  | imp_tavern | 16/0 |  |  |


## Runtime art loaded for this level (58.43 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/imp_domestic_kit_atlas.webp` | 4067×594 | 2.03 | not_recorded |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 3977×1440 | 5.68 | not_recorded |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 3840×839 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 3974×627 | 1.76 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 2540×381 | 0.69 | not_recorded |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 4057×725 | 2.28 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 4051×822 | 3.21 | not_recorded |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 3547×276 | 0.82 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/wld_debris_kit_atlas.webp` | 4075×279 | 1.0 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 3839×533 | 2.09 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 4092×536 | 2.39 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_domestic_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_domestic_kit_atlas.webp` |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_furniture_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_furniture_kit_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_heraldry_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_heraldry_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_lighting_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_lighting_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
| `art/atlases/prototype/imp_storage_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_storage_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_debris_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_debris_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_rocks_kit_atlas.webp` | 36 | `ai_context/previews/environments/wld_rocks_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |
| `art/atlases/prototype/wld_undergrowth_kit_atlas.webp` | 100 | `ai_context/previews/environments/wld_undergrowth_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_imperial <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
