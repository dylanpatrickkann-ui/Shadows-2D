# Hospital escape (`hospital_awakening`) — scene context

Region: new_innsmouth · order: 6.1 · engine key: `awakening` · master: `content/levels/hospital_awakening/hospital_awakening.level.json`

Party: evan · start: hospital_subject_room · tracker: type=level, written=partial, art_requested=yes, art_in=yes, integrated=partial, tested=yes

**Summary:** Evan wakes in the subject room, wakes Alex, loots the cabinet; Rose meets them in the corridor and lets them out through the alarmed exit.

**Goal:** Get out of the hospital.

Design docs: —

Preview: `ai_context/previews/scenes/hospital_awakening.webp` (all rooms); per room `ai_context/previews/rooms/hospital_awakening__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `hospital_subject_room` | Hospital subject room | 290.45×360 | alex_hospital, alex_hospital, alex_hospital | hospital_corridor | 5/8 |  |  |
| `hospital_corridor` | Hospital corridor | 368.86×360 | rose_escape | hospital_subject_room, hospital_stairwell | 0/3 |  |  |
| `hospital_stairwell` | Service stairwell | 220.23×360 | rose_escape |  | 0/1 |  |  |
| `hospital_exit` | Outside the hospital | 219.55×360 |  |  | 0/1 | cinematic |  |


## Runtime art loaded for this level (0.55 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/evan_hospital_walk_atlas.webp` | 3024×456 | 0.55 | not_recorded |


Cinematic rooms (extra, decoded only while shown): `hospital_exit` +0.0 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/hospital_escape_kit_atlas.png` | 10 | `ai_context/previews/environments/hospital_escape_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `he_alex_falls` | 1 | 1 | narrator |  |
| `he_alex_nestles` | 1 | 1 | narrator |  |
| `he_bypass` | 1 | 1 | narrator |  |
| `he_camera` | 1 | 1 | narrator |  |
| `he_dream` | 1 | 1 | narrator |  |
| `he_iv_label` | 3 | 3 | narrator |  |
| `he_lights` | 1 | 1 | narrator |  |
| `he_loot` | 1 | 1 | narrator |  |
| `he_mirror` | 1 | 1 | narrator |  |
| `he_outside` | 2 | 2 | narrator |  |
| `he_plaques` | 1 | 1 | narrator |  |
| `he_rose_meets` | 2 | 2 | narrator |  |
| `he_sense` | 1 | 1 | narrator |  |
| `he_wake` | 1 | 2 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`alex_hospital`, `evan`, `rose`, `rose_escape`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py hospital_awakening <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
