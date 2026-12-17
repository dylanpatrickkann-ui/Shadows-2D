# Rose HD art — integration record (2026-12-17)

Handoff: `START_HERE.md` + `manifest.json` + 21 approved boards, uploaded to the repository on 2026-12-03 (commit
`b2264b4`). Task: `design/handoffs/rose_hd_integration.handoff.json`. Character-art upgrade only: no mechanic, scenery,
combat, collision or timing change.

## Files

| What | Path |
|---|---|
| Approved masters (byte-identical, SHA-256 verified) + handoff brief/manifest + `PROVENANCE.json` | `art/source/rose_hd_2026-12-03/` (moved from `art/` and the repository root) |
| Extraction manifest: boards, scales, every frame's board cell, anchor mode and airborne ground pose | `art/requests/rose_hd.json` (`shadows2d.rose_hd/1`) |
| Builder (`--check` rebuilds in memory and compares with the committed atlases and meta) | `tools/build_rose_hd.py` |
| Pilot sheet (74 frames) + actions (32) + interlude (52), merged at run time into one sheet | `art/atlases/prototype/rose_atlas.webp`, `rose_actions_atlas.webp`, `rose_interlude_atlas.webp`; `atlas_meta.json#rose`, `#rose_actions`, `#rose_interlude` |
| Hospital disguise (78 frames) | `art/atlases/prototype/rose_hospital_atlas.webp`, `atlas_meta.json#rose_hospital` |
| Escape encounter (8 frames) over the shared cast | `art/atlases/prototype/hospital_escape_cast_rose_hd.webp`, `atlas_meta.json#hospital_escape_cast_rose_hd` (`overlay_of: hospital_escape_cast`) |
| Portraits (18) | `art/requests/rose_portraits.json` → `art/sheets/rose/portraits/` → `art/atlases/prototype/portraits_atlas.png` |
| Frame report, contact sheets (light/dark), scale checks | `art/sheets/rose_hd/` |
| Frozen legacy 1x cells (hurt0/hurt1 source) | `art/sheets/rose_hd/legacy_1x/` |
| In-game review media (render scale 2): GIF loops, stills, dialogue stills, `rose_hd_review.mp4` | `art/sheets/rose_hd/review/` (`python tools/preview_rose_hd.py`; not committed, like the other review captures) |
| Regression probe (29 checks) | `tests/regression/rose_hd.js` (in `tests/regression/harness.py`) |

## Extraction and cleanup

- No fixed crop rectangles: each board is keyed once with the repository's soft magenta matte, then the backing tint left
  in edge pixels is removed inside a 3 px band (min(R,B)−G excess only, so the maroon coat and brown hair keep their
  colour; checked on light, dark and green backgrounds at 4x). Every connected part is assigned whole to the grid cell
  holding its mass centre, so hair strands, the phone, the lockpick and the multitool's cyan tip stay with their pose
  and nothing of a neighbour is taken. Faint vignette specks at the board corners are dropped.
- Standing boards: one scale per board from its standing poses → 67 logical px (pilot) / 67 (disguise, escape).
  Crouched boards have no standing pose: their scale is a factor of the same outfit's idle board, matched by eye on face,
  hand and boot size at native density (`art/sheets/rose_hd/scale_check_pilot.png`, `scale_check_hospital.png`):
  pilot stealth boards 0.9 × idle (crouch 41–45 logical), hospital crouch board 0.68 × idle (it is drawn ~1.5x larger).
- Anchors: stationary poses stand on the centre of the boots (drift ≤ 1 atlas px = 0.25 logical across every stationary
  animation); walk, run, crouch walk, jump and land register the hips over the anchor. Soles on logical y108 for every
  grounded frame. Airborne frames keep the board's own offset from the grounded take-off pose of the same row (pilot
  jump2 +13 logical, hospital jump2 +16), so the tucked pose keeps the head level instead of dropping the body.
- Density 4 (Evan / illustrated cast), 112 logical cells, feet (56,108); escape cells 160 logical, feet (80,150).
  Atlases ≤ 4032 px a side (board-atlas limit 4096), lossless WebP.

## Pose → key mapping

Holds spread n approved poses over k existing keys as key j → pose ⌊j·n/k⌋ (4 over 7 = 1,1,2,2,3,3,4).

| Animation | Source (board · cells, reading order from 0) | Notes |
|---|---|---|
| idle 7 | pilot_idle_walk 0,0,1,1,2,2,3 | brief's spread |
| walk 8 / run 8 / jump 4 / land 2 | pilot_idle_walk 4–11 / pilot_run_jump_land 0–7, 8–11, 12–13 | |
| talk 6 | pilot_dialogue_command 0–5 | command0–3 (cells 8–11) kept as a separate `command` animation |
| hurt 2 | **legacy 1x cells** | no approved HD hurt pose (mixed-source, see below) |
| interact | pilot_investigation 9 | kneeling reach; same pose as retrieve1 |
| crouch_idle 6 / crouch_walk 8 / stealth_interact 2 | pilot_stealth_motion 0–5 / 8–15 / 6–7 | |
| stealth_stop / listen / alert / low_cover (4 each) | pilot_stealth_actions rows 1–4 | |
| lockpick ready 4 / loop 8 / recover 4; read 8 / retrieve 6 / examine 2 | pilot_lockpick, pilot_investigation (manifest order) | |
| wind 8 | deck_wind 0–7 | |
| phone_answer 4 | deck_phone 0,2,3,4 | pocket → phone out → look → ear |
| phone_talk 7 / phone_listen 5 / exhale 4 / reaction 4 | deck_phone_reactions_final rows 1–4 (0,0,1,1,2,2,3 / 0,0,1,2,3) | approved corrections win |
| phone_end 4 | deck_phone 16–19 | ear → look → pocket → hand on hip |
| gesture 6 | deck_gestures_exit 0,1,2,5,2,1 | one open-hand gesture out and back |
| phone_throw 5 | deck_gestures_exit 7–11 | toss forward, facing right like the scene; hold_last |
| turn 5 | deck_gestures_exit 12,12,13,14,15 | turn to leave |
| hospital (78 keys, 16 animations) | the six hospital boards in the manifest's key order | unchanged keys and fps |
| escape g0–g7 | hospital_escape_encounter_final 0–7 | facing matches the legacy cells (silhouette overlap 0.69–0.80 unmirrored) |

Timing: every fps value of the legacy contract is unchanged (`META.rose.fps` still holds every Rose animation, because
the engine reads pose timing from the hero sheet's entry).

## Runtime

- `engine/prototype/index.code.html`: Rose's sheets are `LAZY_SHEETS` (`hero: 'rose'`, `gate: true`; the disguise also
  `outfit_room: 'rose_hospital'`): requested when Rose is in a level's party, and the loading screen waits for them
  (`AM.gate`), so no frame of another outfit or a placeholder can appear. Other levels decode nothing of Rose.
  `ensureSheet` merges `rose_actions` / `rose_interlude` into `SPR.rose`. `heroSpriteKey` requests the disguise in any
  `hero_outfit: rose_hospital` room. `loadSharedAtlas` takes per-actor overlays (`overlay_of`), which replace only Rose's
  eight cells of `hospital_escape_cast`; every other actor and lookup is unchanged.
- Costumes: `rose_field` (sheet merge + `lazy_sheet`), `rose_hospital` (`lazy_sheet`), `rose_escape_encounter` (status).
- Portraits: `tools/build_portrait_atlas.py` packs every library at 2 atlas px per logical px (`portraits.json` `res: 2`,
  `cell` = atlas px), plus an optional per-cell `frame` (Rose's two profiles); the dialogue box size is unchanged and draws
  with smoothing when `res` > 1. All characters' portraits benefit; Emera's source crops (174x224) are slightly upscaled.
- `tools/cut_character_sheet.py` refuses the superseded `rose_sheet.json` / `rose_hospital_sheet.json`.

## Checks

- `python tools/build_rose_hd.py --check` OK; `python tools/validate.py` OK; `python tools/build_registry.py`;
  `python tools/build_prototype.py`.
- Regression harness: 0 unexpected baseline differences; `rose_hd.js` 29/29 (every legacy key, density, anchors, soles,
  jump lift, idle spread, interlude sequence frames, 78 disguise frames, disguise persistence in every Level 6 room and
  no pilot frame drawn inside the hospital for idle/walk/jump/land/hurt/talk, escape overlay and other actors, 18
  portraits and assignment rules); Interlude I + Level 6 80/80, Hospital escape 40/40, Cinematics + portraits 71/71.
  Same two failures as `main` (Level 3 recipe grade, `tim_apartment` lighting).
- `./shadows test --full`: 13/24 suites pass; the 11 failing suites fail the same way on untouched `main` (03f2d6f).
- `./shadows art review`: 0 errors; warnings are intentional holds (idle, phone_talk, phone_listen, turn) and the empty
  atlas area of the fixed 112-logical hero cell (same as Evan).

## Memory and download

| | Download (lossless WebP) | Decoded frames | Loaded |
|---|---|---|---|
| Pilot + actions + interlude | 6.1 MB | 127 MB | levels with Rose in the party (Interlude I, Level 6, test levels) |
| Hospital disguise | 3.1 MB | 63 MB | Level 6 only |
| Escape overlay | 0.3 MB | 13 MB | with the shared escape cast (boot) |
| Portrait atlas (all characters) | 9.4 MB PNG (was 2.6) | 20 MB (was 5) | boot |

Boot no longer decodes Rose's legacy sheets (12 MB); net boot change about +16 MB (escape overlay, portraits). Level 6
holds about 190 MB of Rose frames (left-facing copies are cut on first use). Rooms show Rose at camera zoom 2–3, i.e.
4–6 device px per logical px at render scale 2: the density-4 frames are minified, never upscaled.

## Missing, unmatched and mixed-source (for the author)

- **hurt0 / hurt1: no HD pose in the approved boards.** The legacy 1x pixel cells (old coat design) are kept, scaled
  4x nearest, for the 0.32 s hurt flash. An HD recoil pose is needed to remove this mixed-source animation.
- Reused poses: `interact` = `retrieve1`; holds as listed above (idle, phone_talk, phone_listen, turn, gesture there and
  back).
- Approved poses not mapped to any key: deck_wind rows 3–4 (close views, cropped at the knees), deck_phone cells 1 and
  5–15 (talk/listen superseded by the corrections; 15 a neutral variant), deck_gestures_exit cells 3, 4, 6 (chin, arms
  crossed, hands on hips), pilot_dialogue_command cells 6–7 (neutral variants).
- Unchanged debt: Rose has no crouch/stealth gameplay yet (the stealth frames play only as poses); the escape step is
  a single frame. The escape NPC faces as before (legacy facing preserved; worth a look in the corridor).
- Needs the author's frame review: all frames, and in particular the crouch scales (judged by eye) and the 4→7 idle
  spread in motion (`review/pilot_idle.gif`).
