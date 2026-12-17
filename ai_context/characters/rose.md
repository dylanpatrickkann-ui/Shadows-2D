# Rose (`rose`) — character context

Kind: hero · master: `content/characters/rose.char.json` · bio: `design/characters/rose.md` · speaker: `rose`

Levels: hospital_awakening, interlude_01_blue_rose, level6_infiltration, test_utilities · spoken lines: 10 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/rose.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/rose_hd_2026-12-03/pilot_idle_walk.png` sha256 `8eb04aca84983c3e…` approved 2026-12-03

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `hospital_escape_cast` → `rose_escape` | `art/atlases/prototype/hospital_escape_cast_atlas.png` | 2560×640 | 160×160 @x1 (logical 160.0) | 10 | beckon:1, gesture:1, hip:1, idle:1, look:1, talk:2, tool:2, walk:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `hospital_escape_cast_rose_hd` | `art/atlases/prototype/hospital_escape_cast_rose_hd.webp` | 2560×1280 | 640×640 @x4 (logical 160.0) | 10 | beckon:1, gesture:1, hip:1, idle:1, look:1, talk:2, tool:2, walk:1 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (shared) |
| `rose` | `art/atlases/prototype/rose_atlas.webp` | 4032×4032 | 448×448 @x4 (logical 112.0) | 74 | alert:4, command:4, crouch_idle:6, crouch_walk:8, hurt:2, idle:7, interact:1, jump:4, land:2, listen:4, low_cover:4, run:8, stealth_interact:2, stealth_stop:4, talk:6, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `rose_actions` | `art/atlases/prototype/rose_actions_atlas.webp` | 3584×1792 | 448×448 @x4 (logical 112.0) | 32 | examine:2, lockpick_loop:8, lockpick_ready:4, lockpick_recover:4, read:8, retrieve:6 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `rose_hospital` | `art/atlases/prototype/rose_hospital_atlas.webp` | 4032×4032 | 448×448 @x4 (logical 112.0) | 78 | crouch_idle:3, crouch_walk:6, idle:7, jump:7, listen:2, lockpick_loop:4, lockpick_ready:3, lockpick_recover:4, photograph:7, read_manifest:3, restore_manifest:3, retrieve:3, run:8, staff_pass:6, take_vial:4, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `rose_interlude` | `art/atlases/prototype/rose_interlude_atlas.webp` | 3584×3136 | 448×448 @x4 (logical 112.0) | 52 | exhale:4, gesture:6, phone_answer:4, phone_end:4, phone_listen:5, phone_talk:7, phone_throw:5, reaction:4, turn:5, wind:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| rose_base_hatless | hatless base (red coat, gold trim) / hero core: idle 7, walk 8, run 8, jump 4, land 2, talk 6, hurt 2, interact 1 | superseded | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / superseded 2026-12-17 by the approved HD art (rose_hd_pilot); its legacy outputs are no longer loaded (hurt0/hurt1 cells kept in rose_hd_pilot) | 4 |
| rose_escape | hospital staff disguise (lab coat) - escape gestures / 8 gesture frames: idle, look, hip, beckon, multitool (2), gesture | superseded | Extraction and runtime checked headless (tests/regression/hospital_escape.js, review shots). Author frame review pending. / superseded 2026-12-17 by the approved HD art (rose_hd_escape); its legacy outputs are no longer loaded | 0 |
| rose_hd_actions | pilot: final casual coat (no shoulder tassels), relaxed hair / lockpick ready/loop/recover, read, retrieve, examine (ros | integrated | Extraction, scale, anchors and runtime engineering-reviewed 2026-12-17; author frame review pending / — | 0 |
| rose_hd_escape | hospital staff disguise - escape gestures / 8 gesture frames g0-g7 (idle, look, hip, beckon, multitool x2, gesture, step | integrated | Extraction, scale, anchors and runtime engineering-reviewed 2026-12-17; author frame review pending / — | 1 |
| rose_hd_hospital | hospital staff disguise (lab coat) / 78 atlas cells, 16 animations (unchanged keys) | integrated | Extraction, scale, anchors and runtime engineering-reviewed 2026-12-17; author frame review pending / — | 0 |
| rose_hd_interlude | pilot (Blue Rose deck) / wind 8, phone_answer 4, phone_talk 7, phone_listen 5, phone_end 4, gesture 6, phone_throw 5, ex | integrated | Extraction, scale, anchors and runtime engineering-reviewed 2026-12-17; author frame review pending / — | 0 |
| rose_hd_pilot | pilot: final casual coat (no shoulder tassels), relaxed hair / locomotion, talk, hurt (legacy), interact, stealth/crouch | integrated | Extraction, scale, anchors and runtime engineering-reviewed 2026-12-17; author frame review pending / — | 1 |
| rose_hd_portraits | hatless default + alternates / 18 portraits (12 expressions, 2 profiles, injured variant, 4 alternates) | integrated | Extraction, scale, anchors and runtime engineering-reviewed 2026-12-17; author frame review pending / — | 0 |
| rose_hospital | hospital staff disguise / 78 atlas cells across locomotion, stealth and interactions; camera withdrawal reuses earlier p | superseded | Extraction and runtime reviewed for Alpha. Author frame review pending. / superseded 2026-12-17 by the approved HD art (rose_hd_hospital); its legacy outputs are no longer loaded | 4 |
| rose_interlude | hatless base (red coat, gold trim) / wind 8, phone_answer 4, phone_talk 7, phone_listen 5, phone_end 4, gesture 6, phone | superseded | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / superseded 2026-12-17 by the approved HD art (rose_hd_interlude); its legacy outputs are no longer loaded | 2 |
| rose_investigation | hatless base (red coat, gold trim) / read 8, retrieve 6, examine 2 | superseded | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / superseded 2026-12-17 by the approved HD art (rose_hd_pilot); its legacy outputs are no longer loaded | 1 |
| rose_lockpick | hatless base (red coat, gold trim) / lockpick_ready 4 (approach), lockpick_loop 8, lockpick_recover 4 (cancel/stand) | superseded | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / superseded 2026-12-17 by the approved HD art (rose_hd_pilot); its legacy outputs are no longer loaded | 2 |
| rose_portraits | hatless base / dialogue portraits (12 expressions + 2 profiles; 4 alternate looks kept separate) | superseded | cropped 2026-11-29; author review pending / superseded 2026-12-17 by the approved HD art (rose_hd_portraits); its legacy outputs are no longer loaded | 0 |
| rose_stealth | hatless base (red coat, gold trim) / crouch_idle 6, crouch_walk 8, stealth_stop 4, listen 4, alert 4, low_cover 4, steal | superseded | engineering-reviewed 2026-11-29 (crop, matte, scale, anchor); author frame approval pending / superseded 2026-12-17 by the approved HD art (rose_hd_pilot); its legacy outputs are no longer loaded | 2 |


Open visual debt (active records, first items):

- rose_hd_pilot: hurt0/hurt1 are the legacy 1x pixel cells (no approved HD hurt pose): mixed-source animation, old coat design visible during the 0.32 s hurt flash
- rose_hd_escape: Single step frame: Rose does not walk; she appears in place (unchanged).


## Portraits (18) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `smirk`, `amused`, `flirtatious`, `serious`, `angry`, `concerned`, `sad`, `tired`, `injured`*, `surprised`, `resolute`, `with_cap`*, `field_gear`*, `wet_rain`*, `bloodied`*, `profile_left`, `profile_right`

(* explicit: used only when a line asks for it)


## Dialogue

`int_blue_rose_call`, `l6_dead_drop`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
