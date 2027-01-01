# Rose (`rose`) — character context

Kind: hero · master: `content/characters/rose.char.json` · bio: `design/characters/rose.md` · speaker: `rose`

Levels: act2_a1_alainne, act2_a2_calais, act2_a3_geralt_manor, act2_a4_bellereve, act2_a5_mireval, act2_alainne_arrival, act2_alainne_inn, act2_alex_cell, fangs_point, hospital_awakening, interlude_01_blue_rose, level6_infiltration, maintenance_room, skyway_bar, test_act2_systems, test_utilities · spoken lines: 118 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/rose.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/2026-11-28_rose_base_hatless_v1.png` sha256 `af3357cab1774a85…`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `act2p_inn_cast` | `art/atlases/prototype/act2p_inn_cast_atlas.webp` | 2760×560 | 460×280 @x5 (logical 56.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `act2p_inn_cast` → `rose_ai` | `art/atlases/prototype/act2p_inn_cast_atlas.webp` | 2760×560 | 460×280 @x5 (logical 56.0) | 1 | idle:1 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `av_cast` | `art/atlases/prototype/av_cast_atlas.webp` | 3780×1680 | 540×420 @x5 (logical 84.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `av_cast` → `rose_av` | `art/atlases/prototype/av_cast_atlas.webp` | 3780×1680 | 540×420 @x5 (logical 84.0) | 14 | idle:1, run:6, sit:1, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_window_cast` | `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 528×492 @x6 (logical 82.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_window_cast` → `rose_fpw` | `art/atlases/prototype/fp_window_cast_atlas.webp` | 3696×3936 | 528×492 @x6 (logical 82.0) | 2 | idle:1, rest:1 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `hospital_escape_cast` → `rose_escape` | `art/atlases/prototype/hospital_escape_cast_atlas.png` | 2560×640 | 160×160 @x1 (logical 160.0) | 10 | beckon:1, gesture:1, hip:1, idle:1, look:1, talk:2, tool:2, walk:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `hx_cast` | `art/atlases/prototype/hx_cast_atlas.webp` | 3680×1950 | 460×390 @x5 (logical 78.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `hx_cast` → `rose_hx` | `art/atlases/prototype/hx_cast_atlas.webp` | 3680×1950 | 460×390 @x5 (logical 78.0) | 13 | idle:1, run:6, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `maintenance_cast` | `art/atlases/prototype/maintenance_cast_atlas.webp` | 4032×2590 | 448×518 @x7 (logical 74.0) | 0 |  | approval **integrated** · resolution hd (x7) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `maintenance_cast` → `rose_maint` | `art/atlases/prototype/maintenance_cast_atlas.webp` | 4032×2590 | 448×518 @x7 (logical 74.0) | 3 | carry:2, idle:1 | approval **integrated** · resolution hd (x7) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `rose` | `art/atlases/prototype/rose_atlas.png` | 1792×1120 | 112×112 @x1 (logical 112.0) | 154 | alert:4, crouch_idle:6, crouch_walk:8, examine:2, exhale:4, gesture:6, hurt:2, idle:7, interact:1, jump:4, land:2, listen:4, lockpick_loop:8, lockpick_ready:4, lockpick_recover:4, low_cover:4, phone_answer:4, phone_end:4, phone_listen:5, phone_talk:7, phone_throw:5, reaction:4, read:8, retrieve:6, r | approval **design_approved** · resolution legacy_1x (x1, upgrade handoff_pending) · slicing sliced · packing packed · engine loaded (shared) |
| `rose_hospital` | `art/atlases/prototype/rose_hospital_atlas.png` | 1792×560 | 112×112 @x1 (logical 112.0) | 78 | crouch_idle:3, crouch_walk:6, idle:7, jump:7, listen:2, lockpick_loop:4, lockpick_ready:3, lockpick_recover:4, photograph:7, read_manifest:3, restore_manifest:3, retrieve:3, run:8, staff_pass:6, take_vial:4, walk:8 | approval **integrated** · resolution legacy_1x (x1, upgrade handoff_pending) · slicing sliced · packing packed · engine loaded (shared) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| rose_base_hatless | hatless base (red coat, gold trim) / hero core: idle 7, walk 8, run 8, jump 4, land 2, talk 6, hurt 2, interact 1 | design_approved | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / integrated as candidate in Interlude I + Level 6 opening (test entries); no other level uses it | 4 |
| rose_captain_hurt | captain's coat / limping walk 6, seated 3, pair with Alex 8 | integrated | — / — | 0 |
| rose_clothes_handoff_hd | lab-coat disguise / 6 key poses: carrying, presenting and handing over the clothes | integrated | — / — | 0 |
| rose_escape | hospital staff disguise (lab coat) - escape gestures / 8 gesture frames: idle, look, hip, beckon, multitool (2), gesture | integrated | Extraction and runtime checked headless (tests/regression/hospital_escape.js, review shots). Author frame review pending. / hospital_awakening corridor and stairwell NPC. The Level 6 rose_hospital hero atlas is unchanged. | 0 |
| rose_hospital | hospital staff disguise / 78 atlas cells across locomotion, stealth and interactions; camera withdrawal reuses earlier p | integrated | Extraction and runtime reviewed for Alpha. Author frame review pending. / Rose only, from Level 6 hospital reception through the stair landing. | 4 |
| rose_hospital_gown | hospital gown / cuffed, sitting, standing, walk 6 | integrated | — / — | 0 |
| rose_inn | captain's coat / asleep, waking, talking | integrated | — / — | 0 |
| rose_interlude | hatless base (red coat, gold trim) / wind 8, phone_answer 4, phone_talk 7, phone_listen 5, phone_end 4, gesture 6, phone | design_approved | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / integrated as candidate in Interlude I + Level 6 opening (test entries); no other level uses it | 2 |
| rose_investigation | hatless base (red coat, gold trim) / read 8, retrieve 6, examine 2 | design_approved | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / integrated as candidate in Interlude I + Level 6 opening (test entries); no other level uses it | 1 |
| rose_lockpick | hatless base (red coat, gold trim) / lockpick_ready 4 (approach), lockpick_loop 8, lockpick_recover 4 (cancel/stand) | design_approved | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / integrated as candidate in Interlude I + Level 6 opening (test entries); no other level uses it | 2 |
| rose_portraits | hatless base / dialogue portraits (12 expressions + 2 profiles; 4 alternate looks kept separate) | design_approved | cropped 2026-11-29; author review pending / library only (the prototype has no portrait UI) | 0 |
| rose_stealth | hatless base (red coat, gold trim) / crouch_idle 6, crouch_walk 8, stealth_stop 4, listen 4, alert 4, low_cover 4, steal | design_approved | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / integrated as candidate in Interlude I + Level 6 opening (test entries); no other level uses it | 2 |
| rose_window_hd | street coat / window reactions 6, pistol 6, weapon change 6, struck down 6; pistol and dagger props | integrated | — / — | 1 |


Open visual debt (active records, first items):

- rose_base_hatless: Talk label says 8; 6 frames exist (used as is)
- rose_base_hatless: No confirmed dodge/dash frames: dash uses run frames
- rose_base_hatless: Combat art not integrated (Rose attacks are disabled in Level 6)
- rose_base_hatless: Board caption mentions a cap; the art and the canon are hatless
- rose_stealth: Scale is a visual match (+-5%), not measured
- rose_stealth: Coat reads slightly larger than in the base frames when crouched
- rose_lockpick: No dedicated success/interrupted frames until door-free frames or a synchronized door prop exist
- rose_lockpick: Lock state art (locked/picking/unlocked) and the tool pouch are reference only, not extracted
- rose_interlude: No rail-lean/finger-tap-on-rail frames: the melody tap uses a gesture frame + narrator line
- rose_interlude: Exhale breath puffs clipped; faint edge may remain
- rose_investigation: Retrieve is a floor pickup pose; the plaza bin is a standing can (reads acceptably at 2x; a reach-into-bin pose would be better)
- rose_hospital: Camera art changes toward a phone silhouette in the source. Runtime uses the consistent first four poses and reverses the draw sequence.
- rose_hospital: Kneeling Lockpick fits the alcove at gameplay scale. The hands are approximate relative to the door handle and are not registered to a lock socket.
- rose_hospital: Crouch, listen, standalone paper-reading and remaining landing poses are review assets. Held vial poses are confined to the pickup action.
- rose_hospital: Hospital conversation uses standing art when no specific gesture is scripted.
- rose_window_hd: Key poses only: no HD idle, walk or run cycle in the street coat.


## Portraits (18) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `smirk`, `amused`, `flirtatious`, `serious`, `angry`, `concerned`, `sad`, `tired`, `injured`*, `surprised`, `resolute`, `with_cap`*, `field_gear`*, `wet_rain`*, `bloodied`*, `profile_left`, `profile_right`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_a1_arrival`, `a2d_a1_q1_after`, `a2d_a1_q1_seven`, `a2d_a1_rose`, `a2d_a1_rose2`, `a2d_ac_rescue`, `a2d_ai_night_seven`, `a2d_av_arrival`, `a2d_av_arrival_carry`, `a2d_av_arrival_inside`, `a2d_av_arrival_lantern`, `a2d_av_arrival_scout`, `a2d_av_arrival_stairs`, `a2d_av_arrival_table`, `a2d_av_arrival_village`, `a2d_av_forest_hunt`, `a2d_av_forest_wolf`, `fp_guardian_intro_talk`, `fp_strike_talk`, `fp_window_talk`, `int_blue_rose_call`, `l6_dead_drop`, `mr_rose`, `skyway_bar_talk`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
