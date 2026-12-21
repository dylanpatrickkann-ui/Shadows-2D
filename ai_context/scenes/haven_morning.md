# Haven, early morning (`haven_morning`) — scene context

Region: unassigned · order: 0.5 · engine key: `morning` · master: `content/levels/haven_morning/haven_morning.level.json`

Party: evan · start: hm_wake · tracker: type=level, written=yes, art_requested=partial, art_in=partial, integrated=yes, tested=yes

**Summary:** The playable part of the opening. Evan wakes, gets Chuck's reminder about tomorrow's breakfast, messages Alex and walks through the district. He defends a man from two street toughs (combat tutorial), then has time to kill before Alex is up.

**Goal:** Head to Alex's place.

Design docs: `design/levels/haven_morning/INTEGRATION.md`

Preview: `ai_context/previews/scenes/haven_morning.webp` (all rooms); per room `ai_context/previews/rooms/haven_morning__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `hm_wake` | Evan's room: waking | 659.04×360 |  |  | 0/1 | cinematic | `art/source/haven_opening_2026_12_19/opening_evan_wakes.png` |
| `hm_phone` | Evan's room: the phone | 659.04×360 |  |  | 0/0 | cinematic | `art/source/haven_opening_2026_12_19/opening_evan_checks_phone.png` |
| `evan_bedroom` | Evan's room | 296.788×360 |  | brewer_living | 0/4 |  | `art/source/haven_opening_2026_12_19/evan_bedroom.png` |
| `brewer_living` | Brewer apartment | 296.788×360 |  | evan_bedroom, brewer_hallway | 0/3 |  | `art/source/haven_opening_2026_12_19/brewer_living_kitchen.png` |
| `brewer_hallway` | Apartment hallway | 297.094×360 |  | brewer_living, haven_promenade | 0/2 |  | `art/source/haven_opening_2026_12_19/brewer_apartment_hallway.png` |
| `haven_promenade` | Residential promenade | 593.577×360 | resident_umbrella, resident_cane | brewer_hallway, haven_row | 1/2 |  | `art/source/haven_opening_2026_12_19/haven_residential_promenade.png` |
| `haven_row` | Residential row | 594.188×360 | resident_groceries_woman, resident_headphones | haven_promenade, haven_commercial | 1/2 |  | `art/source/haven_opening_2026_12_19/haven_residential_row.png` |
| `haven_commercial` | Commercial block | 593.577×360 | tutorial_civilian, tutorial_civilian, tutorial_civilian, resident_groceries_man, resident_teal_scarf | haven_row | 2/5 |  | `art/source/haven_opening_2026_12_19/haven_commercial_block.png` |
| `haven_park` | Civic park | 593.577×360 | street_musician, ambient_newspaper, resident_plum_coat | haven_commercial | 0/4 |  | `art/source/haven_opening_2026_12_19/haven_civic_park.png` |
| `haven_service` | Service street | 594.188×360 | municipal_maintenance_worker, maintenance_construct | haven_commercial | 0/2 |  | `art/source/haven_opening_2026_12_19/haven_service_street.png` |


## Runtime art loaded for this level (36.1 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/haven_constructs_atlas.webp` | 3840×2240 | 1.6 | not_recorded |
| `art/atlases/prototype/haven_opening_civilian_atlas.webp` | 2688×896 | 0.33 | not_recorded |
| `art/atlases/prototype/haven_residents_a_atlas.webp` | 3840×2688 | 2.02 | not_recorded |
| `art/atlases/prototype/haven_residents_b_atlas.webp` | 4032×2688 | 2.17 | not_recorded |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 4059×1006 | 3.61 | not_recorded |
| `art/atlases/prototype/haven_street_tough_cast_atlas.webp` | 4032×3584 | 2.33 | not_recorded |
| `art/atlases/prototype/haven_vendors_atlas.webp` | 3840×2688 | 2.59 | not_recorded |
| `art/source/haven_opening_2026_12_19/brewer_apartment_hallway.png` | 1944×809 | 2.43 | approved |
| `art/source/haven_opening_2026_12_19/brewer_living_kitchen.png` | 1942×809 | 2.34 | approved |
| `art/source/haven_opening_2026_12_19/evan_bedroom.png` | 1942×809 | 2.43 | approved |
| `art/source/haven_opening_2026_12_19/haven_civic_park.png` | 1942×809 | 2.9 | approved |
| `art/source/haven_opening_2026_12_19/haven_commercial_block.png` | 1942×809 | 2.83 | approved |
| `art/source/haven_opening_2026_12_19/haven_residential_promenade.png` | 1942×809 | 2.89 | approved |
| `art/source/haven_opening_2026_12_19/haven_residential_row.png` | 1944×809 | 2.82 | approved |
| `art/source/haven_opening_2026_12_19/haven_service_street.png` | 1944×809 | 2.81 | approved |


Cinematic rooms (extra, decoded only while shown): `hm_phone` +4.61 MB, `hm_wake` +2.62 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_phone_ui_atlas.webp` | 28 | `ai_context/previews/environments/haven_phone_ui_atlas.webp` |
| `art/atlases/prototype/haven_street_kit_atlas.webp` | 163 | `ai_context/previews/environments/haven_street_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `hm_aftermath` | 5 | 5 | civilian, evan |  |
| `hm_corner` | 1 | 1 | narrator |  |
| `hm_corner_park` | 1 | 1 | narrator |  |
| `hm_intervene` | 5 | 5 | civilian, evan, tough |  |


## Characters (packs in `ai_context/characters/`)

`evan`, `tutorial_civilian`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py haven_morning <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
