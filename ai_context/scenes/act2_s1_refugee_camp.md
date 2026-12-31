# Refugee Camp (`act2_s1_refugee_camp`) — scene context

Region: unassigned · order: 7.41 · engine key: `act2_s1_refugee_camp` · master: `content/levels/act2_s1_refugee_camp/act2_s1_refugee_camp.level.json`

Party: sophetia · start: s1_camp · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of S1, 10 rooms, 5 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** The people who got out of Couronne, what they need, and what is still in there.

**Goal:** See them safe.

Design docs: —

Preview: `ai_context/previews/scenes/act2_s1_refugee_camp.webp` (all rooms); per room `ai_context/previews/rooms/act2_s1_refugee_camp__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `s1_camp` | Refugee camp | 1500×360 | tulio, gretta, civ_ardenne_04 | s1_medical, s1_shelters, s1_cityroad | 13/5 |  |  |
| `s1_medical` | Medical tents and chapel | 1100×360 | civ_ardenne_11, civ_ardenne_07 | s1_camp | 8/0 |  |  |
| `s1_shelters` | Shelters | 1200×360 | civ_ardenne_02, civ_ardenne_08 | s1_camp | 8/0 |  |  |
| `s1_cityroad` | Road to Couronne | 1100×360 |  | s1_camp, s1_streets | 4/0 |  |  |
| `s1_streets` | Ruined streets | 1500×360 |  | s1_cityroad, s1_annex, s1_barracks, s1_cathedral, s1_depot | 19/7 |  |  |
| `s1_annex` | Witch Hunter annex | 1200×360 |  | s1_streets | 2/3 |  |  |
| `s1_barracks` | Ruined barracks | 1200×360 |  | s1_streets, s1_cityroad | 14/3 |  |  |
| `s1_cathedral` | Cathedral | 1200×360 |  | s1_streets, s1_crypt | 1/2 |  |  |
| `s1_crypt` | Cathedral crypt | 1100×360 |  | s1_cathedral | 1/3 |  |  |
| `s1_depot` | Supply depot | 1300×360 |  | s1_streets | 1/2 |  |  |


## Runtime art loaded for this level (62.43 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 2.07 | not_recorded |
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 3977×1440 | 5.68 | not_recorded |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 4060×770 | 2.13 | not_recorded |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 4034×694 | 2.42 | not_recorded |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 4057×725 | 2.28 | not_recorded |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 4072×888 | 2.66 | not_recorded |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 4073×611 | 2.22 | not_recorded |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 3800×741 | 2.38 | not_recorded |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 4092×872 | 2.92 | not_recorded |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 3909×1144 | 4.11 | not_recorded |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 4051×822 | 3.21 | not_recorded |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 4045×1927 | 6.52 | not_recorded |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 3908×751 | 2.36 | not_recorded |
| `art/atlases/prototype/imperial_civilians_atlas.webp` | 2240×864 | 0.66 | not_recorded |
| `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 2.25 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 2.21 | not_recorded |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 3986×596 | 3.14 | not_recorded |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 3027×1440 | 5.61 | not_recorded |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 3997×473 | 1.66 | not_recorded |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 4072×1043 | 4.36 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_fort_kit_atlas.webp` | 27 | `ai_context/previews/environments/imp_fort_kit_atlas.webp` |
| `art/atlases/prototype/imp_fx_kit_atlas.webp` | 66 | `ai_context/previews/environments/imp_fx_kit_atlas.webp` |
| `art/atlases/prototype/imp_kitchen_kit_atlas.webp` | 30 | `ai_context/previews/environments/imp_kitchen_kit_atlas.webp` |
| `art/atlases/prototype/imp_medical_kit_atlas.webp` | 21 | `ai_context/previews/environments/imp_medical_kit_atlas.webp` |
| `art/atlases/prototype/imp_military_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_military_kit_atlas.webp` |
| `art/atlases/prototype/imp_parallax_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_parallax_kit_atlas.webp` |
| `art/atlases/prototype/imp_ruins_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_ruins_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/imp_shelters_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_shelters_kit_atlas.webp` |
| `art/atlases/prototype/imp_tents_kit_atlas.webp` | 37 | `ai_context/previews/environments/imp_tents_kit_atlas.webp` |
| `art/atlases/prototype/imp_vehicles_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_vehicles_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |
| `art/atlases/prototype/wld_trail_kit_atlas.webp` | 18 | `ai_context/previews/environments/wld_trail_kit_atlas.webp` |
| `art/atlases/prototype/wld_trees_kit_atlas.webp` | 56 | `ai_context/previews/environments/wld_trees_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_s1_acolyte` | 9 | 11 | acolyte, narrator, sophetia | act2_s1_chain_returned |
| `a2d_s1_arrival` | 8 | 8 | gretta, narrator, org, sophetia, tulio |  |
| `a2d_s1_gretta` | 6 | 7 | gretta, narrator, sophetia |  |
| `a2d_s1_organiser` | 6 | 6 | organiser, sophetia |  |
| `a2d_s1_patient` | 4 | 4 | refugee, sophetia |  |
| `a2d_s1_q1_distribute` | 8 | 9 | gretta, narrator, org, sophetia, tulio |  |
| `a2d_s1_q1_ready` | 3 | 5 | narrator |  |
| `a2d_s1_travel` | 1 | 1 | narrator |  |
| `a2d_s1_tulio` | 10 | 10 | gretta, narrator, sophetia, tulio | act2_leyline_map |
| `a2d_s1_volunteer` | 8 | 10 | gretta, sophetia, volunteer | act2_s1_volunteers_armed |
| `a2d_s1_widow` | 7 | 9 | narrator, refugee, sophetia |  |


## Characters (packs in `ai_context/characters/`)

`gretta`, `sophetia`, `tulio`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_s1_refugee_camp <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
