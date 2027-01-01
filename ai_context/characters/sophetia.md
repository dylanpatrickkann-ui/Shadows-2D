# Sophetia (`sophetia`) — character context

Kind: hero · master: `content/characters/sophetia.char.json` · speaker: `sophetia`

Levels: act2_blue_rose_fall, act2_blue_rose_wreck, act2_couronne_outskirts, act2_couronne_streets, act2_s1_refugee_camp, act2_s2_ardenne, act2_s3_fort_grossir, act2_s4_valcroix, act2_s5_monte, act2_tulio_ship_escape, fangs_point, skyway_bar, test_utilities · spoken lines: 77 · tracker: type=character, written=yes, art_requested=partial

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/sophetia.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/2026-12-19_sophetia_hd_design_master_v1.png` sha256 `7b22f6a026d91be5…` approved 2026-12-19

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `fp_fall_cast` | `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 480×450 @x5 (logical 90.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_fall_cast` → `sophetia_fpr` | `art/atlases/prototype/fp_fall_cast_atlas.webp` | 3360×2700 | 480×450 @x5 (logical 90.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_hostage_pairs` → `sophetia_fph` | `art/atlases/prototype/fp_hostage_pairs_atlas.webp` | 3840×1600 | 480×400 @x5 (logical 80.0) | 1 | idle:1 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_split_cast` | `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 552×552 @x6 (logical 92.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_split_cast` → `sophetia_fps` | `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 552×552 @x6 (logical 92.0) | 1 | idle:1 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_window_cast` | `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 528×492 @x6 (logical 82.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_window_cast` → `sophetia_fpk` | `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 528×492 @x6 (logical 82.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_wrench_pairs` → `sophetia_fpw` | `art/atlases/prototype/fp_wrench_pairs_atlas.webp` | 4032×1920 | 576×480 @x6 (logical 80.0) | 1 | idle:1 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `sophetia_cast` | `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 400×400 @x5 (logical 80.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `sophetia_cast` → `sophetia` | `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 400×400 @x5 (logical 80.0) | 30 | hurt:2, idle:7, reach:1, run:6, talk:6, walk:8 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| sophetia_fall_hd | approved master design / release and drive cast 3, plunge 3, recovery 2 | integrated | — / — | 0 |
| sophetia_hd_actor_2026_12_20 | approved 2026-12-19 design (slate-charcoal cloak, ivory linen, sun ring and onyx ring) / NPC and stand-in lead: idle 4,  | integrated | — / — | 2 |
| sophetia_knob_aim_hd | approved master design / turn, ring aim, warning 6 | integrated | — / — | 0 |
| sophetia_ring_cast_hd | approved master design / ring cast to the floor 6 | integrated | — / — | 0 |


Open visual debt (active records, first items):

- sophetia_hd_actor_2026_12_20: Not a full hero sheet: no jump, dash or attacks are cut for the controlled lead.
- sophetia_hd_actor_2026_12_20: Walk frames are drawn about 5% shorter than idle on the sheet; scaled 1.03.


## Dialogue

`a2d_br_arrival`, `a2d_br_coast`, `a2d_br_tulio`, `a2d_br_vow`, `a2d_bw_tulio`, `a2d_bw_wreck_tear`, `a2d_co_gate_meet`, `a2d_cs_thief_ritual`, `a2d_s1_acolyte`, `a2d_s1_arrival`, `a2d_s1_gretta`, `a2d_s1_organiser`, `a2d_s1_patient`, `a2d_s1_q1_distribute`, `a2d_s1_tulio`, `a2d_s1_volunteer`, `a2d_s1_widow`, `fp_fall_talk`, `fp_guardian_intro_talk`, `fp_gunship_talk`, `fp_hostage_talk`, `fp_knob_talk`, `fp_sea_talk`, `fp_split_talk`, `skyway_bar_talk`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
