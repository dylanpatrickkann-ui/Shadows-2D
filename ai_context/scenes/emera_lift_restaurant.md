# Haven: the lift and Uncle Pai's (`emera_lift_restaurant`) — scene context

Region: unassigned · order: 6.35 · engine key: `elift` · master: `content/levels/emera_lift_restaurant/emera_lift_restaurant.level.json`

Party: emera · start: lift_shaft · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** After her shift Emera rides the lift up past the docking and processing decks to the farms, sees that Evan left a voicemail and saves it for later; over soup at Uncle Pai's she finally plays it, and leaves in a hurry.

**Goal:** Ride up and get breakfast.

Design docs: `design/levels/emera_lift_restaurant/INTEGRATION.md`, `design/levels/emera_lift_restaurant/handoff/README_CLAUDE.md`, `design/levels/emera_lift_restaurant/handoff/legacy_lift_README.md`

Preview: `ai_context/previews/scenes/emera_lift_restaurant.webp` (all rooms); per room `ai_context/previews/rooms/emera_lift_restaurant__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `lift_shaft` | Service lift | 256.044×360 |  |  | 90/1 |  | `art/rooms/emera_lift_restaurant/lift_backdrop.png` |
| `uncle_pai` | Uncle Pai's | 241.909×360 | food_cart_cook, passenger_newspaper, passenger_phone |  | 11/2 |  | `art/source/emera_lift_restaurant_hd_2026_12_24/uncle_pai_restaurant_plate.png` |


## Runtime art loaded for this level (18.04 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/emera_lift_cast_atlas.webp` | 3360×1428 | 2.07 | not_recorded |
| `art/atlases/prototype/emera_lift_kit_atlas.webp` | 4049×908 | 1.3 | not_recorded |
| `art/atlases/prototype/haven_phone_ui_atlas.webp` | 3813×893 | 2.17 | not_recorded |
| `art/atlases/prototype/haven_vendors_atlas.webp` | 3840×2688 | 2.59 | not_recorded |
| `art/atlases/prototype/skyrail_cast_atlas.webp` | 3840×2240 | 1.68 | not_recorded |
| `art/atlases/prototype/uncle_pai_kit_atlas.webp` | 1297×459 | 0.27 | not_recorded |
| `art/rooms/emera_lift_restaurant/booth_table_foreground.png` | 184×138 | 0.04 | not_recorded |
| `art/rooms/emera_lift_restaurant/front_table_foreground.png` | 236×170 | 0.07 | not_recorded |
| `art/rooms/emera_lift_restaurant/lift_backdrop.png` | 376×212 | 0.0 | not_recorded |
| `art/source/emera_lift_restaurant_hd_2026_12_24/farm_clean_background.png` | 1672×941 | 2.66 | approved |
| `art/source/emera_lift_restaurant_hd_2026_12_24/industrial_far_panorama.png` | 2172×523 | 1.6 | approved |
| `art/source/emera_lift_restaurant_hd_2026_12_24/industrial_processing_midground.png` | 1672×941 | 1.19 | approved |
| `art/source/emera_lift_restaurant_hd_2026_12_24/uncle_pai_restaurant_plate.png` | 1774×887 | 2.39 | approved |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/emera_lift_kit_atlas.webp` | 23 | `ai_context/previews/environments/emera_lift_kit_atlas.webp` |
| `art/atlases/prototype/haven_phone_ui_atlas.webp` | 28 | `ai_context/previews/environments/haven_phone_ui_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/uncle_pai_kit_atlas.webp` | 11 | `ai_context/previews/environments/uncle_pai_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`emera`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py emera_lift_restaurant <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
