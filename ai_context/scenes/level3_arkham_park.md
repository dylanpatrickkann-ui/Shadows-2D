# Level 3: Arkham Park (`level3_arkham_park`) — scene context

Region: haven · order: 3 · engine key: `arkham` · master: `content/levels/level3_arkham_park/level3_arkham_park.level.json`

Party: evan · start: outskirts · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** Evan visits Tim and discovers a medical study advertisement.

**Goal:** Find Tim, then investigate the notice wall.

Design docs: `content/levels/level3_arkham_park/brief.md`

Preview: `ai_context/previews/scenes/level3_arkham_park.webp` (all rooms); per room `ai_context/previews/rooms/level3_arkham_park__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `outskirts` | Arkham Park outskirts | 1280×360 | arkham_merrit | boulevard | 17/1 |  | `art/rooms/arkham_park/outskirts.webp` |
| `boulevard` | Empty boulevard | 1440×360 | arkham_nessa, arkham_venn, arkham_kit | outskirts, tower_lobby, flyer_lane | 3/3 |  | `art/rooms/arkham_park/crown_tower.webp` |
| `tower_lobby` | Grey apartment tower | 640×360 |  | boulevard, tim_apartment | 12/0 |  | `art/rooms/arkham_park/tower_lobby.webp` |
| `tim_apartment` | Tim’s apartment | 240×135 | tim | tower_lobby | 7/0 |  | `art/rooms/arkham_park/tim_apartment.webp` |
| `flyer_lane` | Notice wall | 800×360 |  | boulevard | 8/3 |  | `art/rooms/arkham_park/flyer_lane.webp` |


## Runtime art loaded for this level (6.63 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/arkham_tim_atlas.webp` | 4032×1344 | 0.73 | not_recorded |
| `art/atlases/prototype/haven_weathered_kit_atlas.webp` | 3693×1219 | 3.46 | not_recorded |
| `art/rooms/arkham_park/crown_tower.webp` | 2112×3105 | 1.07 | not_recorded |
| `art/rooms/arkham_park/flyer_lane.webp` | 1846×856 | 0.51 | not_recorded |
| `art/rooms/arkham_park/outskirts.webp` | 1877×544 | 0.26 | not_recorded |
| `art/rooms/arkham_park/tim_apartment.webp` | 1672×941 | 0.46 | not_recorded |
| `art/rooms/arkham_park/tower_lobby.webp` | 960×544 | 0.15 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/arkham_story_kit_atlas.webp` | 3 | `ai_context/previews/environments/arkham_story_kit_atlas.webp` |
| `art/atlases/prototype/haven_env_atlas.png` | 60 | `ai_context/previews/environments/haven_env_atlas.webp` |
| `art/atlases/prototype/haven_kit_atlas.png` | 142 | `ai_context/previews/environments/haven_kit_atlas.webp` |
| `art/atlases/prototype/haven_weathered_kit_atlas.webp` | 15 | `ai_context/previews/environments/haven_weathered_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `arkham_diagnostic_terminal` | 2 | 4 | evan, narrator | arkham_diagnostic_read |
| `arkham_kit_dialogue` | 17 | 22 | arkham_kit, evan | arkham_delivery_complete, arkham_delivery_started |
| `arkham_merrit_dialogue` | 11 | 14 | arkham_merrit, evan |  |
| `arkham_nessa_dialogue` | 13 | 18 | arkham_nessa, evan | arkham_diagnostic_complete, arkham_diagnostic_started |
| `arkham_venn_dialogue` | 18 | 21 | arkham_venn, evan | arkham_delivery_delivered, arkham_sketch_shared |
| `l3_medical_flyer` | 3 | 6 | evan, narrator | l3_flyer_read |
| `l3_sketch_view` | 1 | 2 | evan | arkham_skyline_sketched |
| `l3_tim` | 8 | 9 | evan, tim | l3_ichor_bought, l3_tim_spoken |


## Characters (packs in `ai_context/characters/`)

`arkham_kit`, `arkham_merrit`, `arkham_nessa`, `arkham_venn`, `evan`, `tim`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py level3_arkham_park <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
