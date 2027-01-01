# Emera (`emera`) — character context

Kind: hero · master: `content/characters/emera.char.json` · bio: `design/characters/emera.md` · speaker: `emera`

Levels: act2_blue_rose_fall, act2_couronne_mist, act2_couronne_streets, act2_e1_first_camp, act2_e2_ostet, act2_e3_hopes_crossing, act2_e4_fourth_camp, act2_e5_veyrac, act2_tulio_ship_escape, emera_drone_bay, emera_lift_restaurant, fangs_point, level5_the_study, test_utilities · spoken lines: 118 · tracker: type=character, written=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/emera.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/emera_illustrated_2026-12-03/2026-12-03_emera_core_candidate_v1.png` sha256 `33e43abf21f1724f…` approved 2026-12-03

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `act2p_party_cast` | `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 480×390 @x5 (logical 78.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `act2p_party_cast` → `emera_cou` | `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 480×390 @x5 (logical 78.0) | 1 | idle:1 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `emera` | `art/atlases/prototype/emera_atlas.png` | 1792×336 | 112×112 @x1 (logical 112.0) | 43 | crouch_work:5, hurt:2, idle:7, interact:1, jump:4, land:2, run:8, talk:6, walk:8 | approval **integrated** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `emera_illustrated` | `art/sheets/haven_illustrated/emera/atlas.png` | 3584×3584 | 448×448 @x4 (logical 112.0) | 62 | crouch_hold:1, crouch_work:5, deploy:6, hurt:2, idle:7, interact:1, jump:4, land:2, repair:6, rifle_aim:2, rifle_fire:2, rifle_recoil:1, rifle_recover:1, run:8, talk:6, walk:8 | approval **frame_approved** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `emera_lift_cast` | `art/atlases/prototype/emera_lift_cast_atlas.webp` | 3360×1428 | 420×476 @x7 (logical 68.0) | 0 |  | approval **integrated** · resolution hd (x7) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `emera_lift_cast` → `emera_lift` | `art/atlases/prototype/emera_lift_cast_atlas.webp` | 3360×1428 | 420×476 @x7 (logical 68.0) | 5 | eat:4, idle:1 | approval **integrated** · resolution hd (x7) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `emera_throw_cast` | `art/atlases/prototype/emera_throw_cast_atlas.webp` | 2016×960 | 672×480 @x6 (logical 80.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `emera_throw_cast` → `emera_throw` | `art/atlases/prototype/emera_throw_cast_atlas.webp` | 2016×960 | 672×480 @x6 (logical 80.0) | 7 | idle:1, throw:6 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_fall_cast` | `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 480×450 @x5 (logical 90.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_fall_cast` → `emera_fpr` | `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 480×450 @x5 (logical 90.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_hostage_pairs` → `emera_fph` | `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 480×400 @x5 (logical 80.0) | 1 | idle:1 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `tow_rope_cast` | `art/atlases/prototype/tow_rope_cast_atlas.webp` | 3680×1500 | 460×500 @x5 (logical 100.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `tow_rope_cast` → `emera_rope` | `art/atlases/prototype/tow_rope_cast_atlas.webp` | 3680×1500 | 460×500 @x5 (logical 100.0) | 12 | cross:4, land:4, mount:4 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| emera_base | base work outfit (teal utility jacket, goggles, tool belt, backpack) / 43 hero frames: idle 7, walk 8, run 8, jump 4, la | integrated | Extraction and runtime checked headless (tests/regression/hospital_escape.js, review shots). Author frame review pending. / Playable hero of emera_drone_bay (Emera roster). | 0 |
| emera_couronne |  / deck wood, the levitator chain | integrated | — / — | 0 |
| emera_fall_hd | teal jacket, backpack / release 3, plunge 3, rail climb 6, repair 6, recovery 2 | integrated | — / — | 0 |
| emera_illustrated_haven_v1 | base work outfit: teal utility jacket, goggles, tool belt and backpack / illustrated movement, conversation, repair, dep | frame_approved | — / — | 5 |
| emera_lift_restaurant_hd | canonical teal jacket, cream shirt, goggles, tool belt; backpack on (lift), beside her (seated), collected (departure) / | integrated | — / — | 1 |
| emera_tow_rope | canonical / mount 4, cross 4, land 4 | integrated | — / — | 0 |
| emera_wrench_throw_hd | canonical teal jacket, cream shirt, brown backpack, goggles / wrench throw: ready, aim, raise, release, follow, recover | integrated | — / — | 1 |


Open visual debt (active records, first items):

- emera_illustrated_haven_v1: Review motion cadence, mirrored facing and jump/land transitions in the regular game.
- emera_illustrated_haven_v1: Check repair/deploy hand contact, prop placement, collision alignment and scene occlusion in the mining-drone bay.
- emera_illustrated_haven_v1: Four prop sizes are proposed; no scene placements or collision values changed.
- emera_illustrated_haven_v1: Review portrait and scene-override consistency before activation.
- emera_wrench_throw_hd: The drawn wrench (first three poses) is plain steel; the registered emera_wrench prop has a wrapped handle.
- emera_lift_restaurant_hd: The walk before and after these poses is emera_illustrated (density 4): slightly softer than the density 7 poses in close shots.


## Portraits (12) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `talk`, `concerned`, `determined`, `surprised`, `confused`, `happy`, `amused`, `frustrated`, `hurt`*, `angry`, `in_thought`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_br_arrival`, `a2d_br_coast`, `a2d_br_vow`, `a2d_br_word`, `a2d_cm_mist_call`, `a2d_cm_mist_come`, `a2d_cm_mist_deal`, `a2d_cm_mist_forest`, `a2d_cm_mist_kindred`, `a2d_cs_exp_back_local`, `a2d_cs_exp_culture`, `a2d_cs_exp_docker_b`, `a2d_cs_exp_drug_study`, `a2d_cs_exp_drunk`, `a2d_cs_exp_gate_chain`, `a2d_cs_exp_gretta`, `a2d_cs_exp_nausea`, `a2d_cs_exp_pastor`, `a2d_cs_exp_pedlar`, `a2d_cs_exp_pilgrim_clothes`, `a2d_cs_exp_resident`, `a2d_cs_exp_robber`, `a2d_cs_exp_slums`, `a2d_cs_exp_warehouse_entry`, `a2d_cs_exp_weaver`, `a2d_cs_exp_worshipper`, `a2d_cs_exp_yard_worker`, `a2d_cs_thief_docks`, `a2d_cs_thief_missing`, `a2d_cs_thief_passage`, `a2d_cs_thief_run`, `a2d_e1_arrival`, `a2d_e1_emera`, `a2d_e1_q0_camp`, `a2d_e1_q0_rainoc`, `a2d_ts_escape_bluff`, `bay_call`, `fp_sea_talk`, `l5_train_opening`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
