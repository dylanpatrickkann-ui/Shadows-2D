# Level 5: The Study (`level5_the_study`) — scene context

Region: new_innsmouth · order: 5 · engine key: `study` · master: `content/levels/level5_the_study/level5_the_study.level.json`

Party: evan · start: air_train · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

**Summary:** Night. Evan and Alex ride the air-train to New Innsmouth, cross the medical campus to the research annex, check in, are interviewed separately, wait, go through the preliminary tests and join the group session, where the ichor dose ends in a scripted Beyond exposure and the white-haired doctor's "Sleep."

**Goal:** Ride to New Innsmouth.

Design docs: `design/levels/level5_the_study.md`

Preview: `ai_context/previews/scenes/level5_the_study.webp` (all rooms); per room `ai_context/previews/rooms/level5_the_study__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `air_train` | Air-train, rear car | 334.09×360 | commuter_c, commuter_a, commuter_d, alex_companion | new_innsmouth_station | 18/5 |  |  |
| `new_innsmouth_station` | New Innsmouth Station | 381.82×360 | phone_girl, white_cap_guy, alex_companion | medical_plaza, air_train | 16/1 |  |  |
| `medical_plaza` | New Innsmouth Medical School plaza | 436.36×360 | alex_companion | research_lobby, new_innsmouth_station | 22/8 |  |  |
| `research_lobby` | Research annex: reception | 308.0579×360 | receptionist, alex_companion | interview_room, medical_plaza | 2/1 |  | `art/rooms/study/research_lobby.webp` |
| `interview_room` | Interview room | 239.3182×360 | interview_doctor |  | 1/1 |  | `art/rooms/study/interview_room.webp` |
| `research_lounge` | Waiting lounge | 299.6622×360 | alex_companion, orderly | testing_wing | 3/8 |  | `art/rooms/study/research_lounge.webp` |
| `testing_wing` | Testing wing | 480.6818×360 | nurse, orderly, lab_tech, alex_companion, alex_scene_b | group_testing, research_lounge | 3/4 |  | `art/rooms/study/testing_wing.webp` |
| `group_testing` | Group testing room | 463.1143×360 | participant_01, participant_02, participant_06, participant_10, alex_study, attending_doctor, sadem, sadem, xeras |  | 8/2 |  | `art/rooms/study/group_testing.webp` |


## Runtime art loaded for this level (7.74 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 1.97 | not_recorded |
| `art/atlases/prototype/study_group_cast_atlas.webp` | 4032×2688 | 1.33 | not_recorded |
| `art/atlases/prototype/study_hero_scene_cast_atlas.webp` | 4032×2688 | 1.61 | not_recorded |
| `art/atlases/prototype/study_physician_cast_atlas.webp` | 4032×2016 | 0.92 | not_recorded |
| `art/rooms/study/case_open.webp` | 60×45 | 0.0 | not_recorded |
| `art/rooms/study/group_testing.webp` | 887×444 | 0.35 | not_recorded |
| `art/rooms/study/interview_room.webp` | 768×512 | 0.37 | not_recorded |
| `art/rooms/study/research_lobby.webp` | 994×396 | 0.38 | not_recorded |
| `art/rooms/study/research_lounge.webp` | 887×444 | 0.38 | not_recorded |
| `art/rooms/study/scanner_active.webp` | 133×143 | 0.03 | not_recorded |
| `art/rooms/study/scanner_idle.webp` | 133×143 | 0.02 | not_recorded |
| `art/rooms/study/testing_wing.webp` | 1086×362 | 0.37 | not_recorded |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/alex_bedroom_hd_atlas.webp` | 22 | `ai_context/previews/environments/alex_bedroom_hd_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level5_fx_atlas.png` | 39 | `ai_context/previews/environments/level5_fx_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `l5_group_admin` | 6 | 7 | attending_doctor, narrator, participant_06 |  |
| `l5_group_approach_a` | 2 | 2 | evan_thought, narrator |  |
| `l5_group_approach_b` | 1 | 1 | narrator |  |
| `l5_group_collapse` | 1 | 1 | narrator |  |
| `l5_group_elderly_man` | 1 | 1 | participant_10 |  |
| `l5_group_elderly_woman` | 1 | 1 | participant_11 |  |
| `l5_group_enter` | 4 | 4 | alex, evan, narrator |  |
| `l5_group_nervous` | 1 | 1 | participant_01 |  |
| `l5_group_onset_a` | 2 | 2 | evan_thought, narrator |  |
| `l5_group_onset_b` | 2 | 2 | evan_thought, narrator |  |
| `l5_group_onset_c` | 1 | 1 | narrator |  |
| `l5_group_scarred_man` | 3 | 3 | evan_thought, narrator |  |
| `l5_group_student` | 1 | 1 | participant_05 |  |
| `l5_group_woman` | 1 | 1 | participant_06 |  |
| `l5_interview` | 30 | 32 | evan, evan_thought, interview_doctor, narrator | l5_waiver_signed |
| `l5_lounge` | 6 | 6 | alex, evan, narrator |  |
| `l5_lounge_alex` | 2 | 3 | evan_thought, narrator | l5_lounge_reflection_seen |
| `l5_lounge_doctor` | 4 | 4 | evan, interview_doctor, narrator |  |
| `l5_lounge_phone` | 3 | 3 | evan, evan_thought |  |
| `l5_lounge_sit` | 1 | 1 | narrator |  |
| `l5_lounge_staff` | 6 | 6 | alex, evan, narrator, orderly |  |
| `l5_obs_airship` | 1 | 1 | alex |  |
| `l5_obs_directory` | 1 | 1 | evan |  |
| `l5_obs_dome` | 1 | 1 | evan |  |
| `l5_obs_drone` | 1 | 1 | alex |  |
| `l5_obs_mural` | 1 | 1 | evan |  |
| `l5_obs_painting` | 1 | 1 | evan |  |
| `l5_obs_staff_pass` | 2 | 2 | evan_thought |  |
| `l5_obs_terminal` | 1 | 1 | evan |  |
| `l5_obs_vending` | 1 | 1 | evan |  |
| `l5_plaza_alex` | 6 | 7 | alex, evan, narrator | l5_plaza_reassurance_seen |
| `l5_plaza_entrance` | 4 | 5 | alex, evan, narrator |  |
| `l5_reception` | 10 | 10 | alex, evan, narrator, receptionist | l5_checked_in |
| `l5_sleep` | 1 | 1 | sadem |  |
| `l5_station_aetheric` | 3 | 3 | lab_tech, narrator | l5_aetheric_done |
| `l5_station_alex` | 3 | 3 | alex, evan |  |
| `l5_station_questionnaire` | 2 | 2 | lab_tech, narrator | l5_questionnaire_done |
| `l5_station_samples` | 3 | 3 | narrator, orderly | l5_samples_done |
| `l5_station_vitals` | 17 | 17 | alex, evan, narrator, nurse | l5_vitals_alex_on_table, l5_vitals_done |
| `l5_tests_alex` | 2 | 2 | alex, narrator |  |
| `l5_tests_summons` | 2 | 2 | narrator, orderly |  |
| `l5_train_arrival` | 2 | 2 | announcement, narrator |  |
| `l5_train_opening` | 24 | 24 | alex, emera, evan, narrator |  |
| `l5_train_passenger` | 1 | 1 | commuter_c |  |
| `l5_train_phone` | 2 | 2 | evan_thought | l5_train_phone_reflection_seen |
| `l5_train_window` | 1 | 1 | evan_thought |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `alex_companion`, `alex_scene_b`, `alex_study`, `attending_doctor`, `commuter_a`, `commuter_c`, `commuter_d`, `emera`, `evan`, `interview_doctor`, `lab_tech`, `nurse`, `orderly`, `participant_01`, `participant_02`, `participant_05`, `participant_06`, `participant_10`, `participant_11`, `phone_girl`, `receptionist`, `sadem`, `white_cap_guy`, `xeras`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py level5_the_study <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
