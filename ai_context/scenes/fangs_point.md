# Fang's Point (`fangs_point`) — scene context

Region: haven · order: 6.5 · engine key: `fangs` · master: `content/levels/fangs_point/fangs_point.level.json`

Party: evan · start: fp_skyport · tracker: type=level, written=yes, art_requested=partial, art_in=partial, integrated=yes, tested=yes

**Summary:** The Act I finale, units 1.16 to 1.21 (design/gdd/briefs/fangs_point.md) as connected rooms: Evan and the Guardian, Xeras and the split, Sophetia's descent with Evan in tow, Emera and the wrench, Alex at the window, and the fall of the Blue Rose.

**Goal:** Cross the concourse.

Design docs: `design/gdd/briefs/fangs_point.md`, `design/levels/fangs_point/INTEGRATION.md`, `design/levels/fangs_point/handoff_continuation/CLAUDE_TASK.md`, `design/levels/fangs_point/handoff_continuation/README.md`, `design/levels/fangs_point/handoff_finale/CLAUDE_TASK.md`, `design/levels/fangs_point/handoff_finale/README.md`, `design/levels/fangs_point/recovered_handoff/HANDOFF_README.md`

Preview: `ai_context/previews/scenes/fangs_point.webp` (all rooms); per room `ai_context/previews/rooms/fangs_point__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `fp_skyport` | Skyport concourse | 569.58×360 | alex_companion, sophetia, rose | fp_checkpoint | 1/1 |  | `art/source/fangs_point_recovered_2026_12_19/steampunk_art_deco_skyport_concourse.png` |
| `fp_checkpoint` | Checkpoint | 569.58×360 | xeras, sophetia, alex_companion, alex_companion, sophetia, rose | fp_skyport | 15/3 |  | `art/source/fangs_point_recovered_2026_12_19/steampunk_art_deco_checkpoint_concourse.png` |
| `fp_floor_overhead` | Checkpoint floor, from above | 659.04×360 |  |  | 4/0 | cinematic | `art/source/fangs_point_continuation_2026_12_24/fp_floor_cut_overhead.png` |
| `fp_service_corridor` | Service corridor | 477.71×360 | evan_companion |  | 6/2 |  | `art/source/fangs_point_recovered_2026_12_19/fangs_point_industrial_corridor.png` |
| `fp_lower_dock` | Lower dock | 643.87×360 | sophetia, evan_companion, sophetia, evan_companion, sophetia_fph, emera_fph, evan_fph, xeras, haven_mech_soldier, haven_mech_soldier, haven_mech_soldier, haven_ |  | 31/3 |  | `art/source/fangs_point_recovered_2026_12_19/steampunk_hangar_over_a_cloudlit_dawn.png` |
| `fp_observation` | Observation corridor | 493.64×360 | rose, rose_fpw, sadem, haven_mech_soldier, haven_mech_soldier, haven_mech_soldier, haven_mech_soldier, haven_mech_soldier, haven_mech_soldier, haven_mech_soldie |  | 7/2 |  | `art/source/fangs_point_recovered_2026_12_19/steampunk_observation_corridor_at_dawn.png` |
| `fp_exterior` | Fang's Point, from outside | 1113×371 | sophetia_fph, emera_fph, evan_fph |  | 15/0 | cinematic | `art/source/fangs_point_finale_2026_12_24/fp_exterior_departure_plate.png` |
| `fp_open_sky` | Open sky | 654.5×371 | sophetia_fph, emera_fph, evan_fph |  | 22/0 | cinematic | `art/source/fangs_point_recovered_2026_12_19/dawn_above_the_cloud_ocean.png` |
| `fp_open_sea` | The sea | 1113×371 | sophetia_fph, emera_fph, evan_fph |  | 21/0 | cinematic | `art/source/fangs_point_recovered_2026_12_19/dawn_over_the_rugged_coast.png` |


## Runtime art loaded for this level (67.16 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 4096×676 | 1.07 | not_recorded |
| `art/atlases/prototype/blue_rose_gangplank_hd_atlas.webp` | 1494×428 | 0.23 | not_recorded |
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 3862×1147 | 2.85 | not_recorded |
| `art/atlases/prototype/emera_throw_cast_atlas.webp` | 2016×960 | 0.49 | not_recorded |
| `art/atlases/prototype/fangs_point_blocking_atlas.webp` | 4076×1504 | 4.76 | not_recorded |
| `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 3.02 | not_recorded |
| `art/atlases/prototype/fp_finale_fx_atlas.webp` | 4054×1339 | 3.13 | not_recorded |
| `art/atlases/prototype/fp_hangar_foreground.webp` | 1352×724 | 1.3 | not_recorded |
| `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 1.62 | not_recorded |
| `art/atlases/prototype/fp_shadow_tide_atlas.webp` | 3504×460 | 0.39 | not_recorded |
| `art/atlases/prototype/fp_shoulder_cast_atlas.webp` | 3240×516 | 0.8 | not_recorded |
| `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 3.28 | not_recorded |
| `art/atlases/prototype/fp_split_pairs_atlas.webp` | 4032×1512 | 2.19 | not_recorded |
| `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 4.78 | not_recorded |
| `art/atlases/prototype/fp_wrench_pairs_atlas.webp` | 4032×1920 | 2.11 | not_recorded |
| `art/atlases/prototype/guardian_hd.png` | 3792×4096 | 11.66 | not_recorded |
| `art/atlases/prototype/haven_engineering_kit_atlas.webp` | 4046×2034 | 7.05 | not_recorded |
| `art/atlases/prototype/haven_mech_soldier_cast_atlas.webp` | 4032×2688 | 2.1 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/source/fangs_point_recovered_2026_12_19/fangs_point_industrial_corridor.png` | 2172×724 | 2.29 | candidate |
| `art/source/fangs_point_recovered_2026_12_19/steampunk_art_deco_checkpoint_concourse.png` | 2172×724 | 2.71 | candidate |
| `art/source/fangs_point_recovered_2026_12_19/steampunk_art_deco_skyport_concourse.png` | 2172×724 | 2.78 | candidate |
| `art/source/fangs_point_recovered_2026_12_19/steampunk_hangar_over_a_cloudlit_dawn.png` | 2172×724 | 2.51 | candidate |
| `art/source/fangs_point_recovered_2026_12_19/steampunk_observation_corridor_at_dawn.png` | 2172×724 | 2.47 | candidate |


Cinematic rooms (extra, decoded only while shown): `fp_exterior` +2.2 MB, `fp_floor_overhead` +2.84 MB, `fp_open_sea` +3.78 MB, `fp_open_sky` +4.76 MB


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_combat_fx_atlas.webp` | 32 | `ai_context/previews/environments/alex_combat_fx_atlas.webp` |
| `art/atlases/prototype/blue_rose_gangplank_hd_atlas.webp` | 3 | `ai_context/previews/environments/blue_rose_gangplank_hd_atlas.webp` |
| `art/atlases/prototype/blue_rose_hd_atlas.webp` | 14 | `ai_context/previews/environments/blue_rose_hd_atlas.webp` |
| `art/atlases/prototype/blue_rose_wreck_atlas.webp` | 14 | `ai_context/previews/environments/blue_rose_wreck_atlas.webp` |
| `art/atlases/prototype/fangs_point_blocking_atlas.webp` | 42 | `ai_context/previews/environments/fangs_point_blocking_atlas.webp` |
| `art/atlases/prototype/fp_finale_fx_atlas.webp` | 37 | `ai_context/previews/environments/fp_finale_fx_atlas.webp` |
| `art/atlases/prototype/fp_shadow_tide_atlas.webp` | 6 | `ai_context/previews/environments/fp_shadow_tide_atlas.webp` |
| `art/atlases/prototype/haven_engineering_kit_atlas.webp` | 54 | `ai_context/previews/environments/haven_engineering_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `fp_dock_talk` | 2 | 3 | evan, xeras |  |
| `fp_fall_talk` | 2 | 2 | evan, sophetia |  |
| `fp_guardian_intro_talk` | 10 | 10 | alex, evan, guardian, rose, sophetia |  |
| `fp_gunship_talk` | 3 | 4 | sophetia, xeras |  |
| `fp_hostage_talk` | 5 | 6 | evan, sophetia |  |
| `fp_knob_talk` | 1 | 1 | sophetia |  |
| `fp_sea_talk` | 3 | 4 | emera, evan, sophetia |  |
| `fp_split_talk` | 15 | 19 | alex, alex_mind, evan, scarred_man, sophetia, xeras |  |
| `fp_strike_talk` | 10 | 14 | alex, doctor, rose, voices |  |
| `fp_window_talk` | 14 | 24 | alex, doctor, evan, man, rose |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `alex_companion`, `emera`, `evan`, `evan_companion`, `guardian`, `haven_mech_soldier`, `rose`, `sadem`, `sophetia`, `xeras`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py fangs_point <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
