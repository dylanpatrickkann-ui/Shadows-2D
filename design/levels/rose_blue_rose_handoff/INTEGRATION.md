# Rose / Blue Rose interlude handoff: integration record (2026-11-29)

Handoff docs archived beside this file (README, CLAUDE_PROMPT, ART_EXTRACTION, ACCEPTANCE_TESTS, INTERLUDE_SCRIPT,
LEVEL6_OPENING, source_manifest.json, CONTACT_SHEET.jpg). Live authorities stay in `design/dialogues/interlude_01_blue_rose.md`,
`design/levels/level6_infiltration.md`, `design/dialogues/level5_the_study_new_innsmouth.md`, `design/rules/character-art-lifecycle.md`.
Repo reconciled at `main` 32ebd48 (no local work-in-progress existed; the Git design docs were newer than the handoff and
were followed where they differ).

## Sources
- 10/10 PNG hashes match `source_manifest.json`. The 8 new boards are archived byte-identical in
  `art/source/rose_blue_rose/{rose,vessel,haven}/2026-11-29_<id>_v1.png` + `PROVENANCE.json`.
- The two Rose reference copies differ from the Git originals in bytes and size (base: 1536×1152 recompressed copy of the
  1448×1086 original; mean RGB difference 4.4 / 2.7 after resampling) but show the same design. Git originals verified
  against the README blob SHAs and left unchanged; copies kept for traceability in `art/reference/rose_blue_rose_reference_copies/`.
  All extraction uses the Git originals.

## Art outputs (generated; re-run the tools, never edit)
| Library | Tool + manifest | Output | Count |
|---|---|---|---|
| Rose hero atlas | `tools/cut_character_sheet.py art/requests/rose_sheet.json` | `art/atlases/prototype/rose_atlas.png`, meta `rose`, review `art/sheets/rose/` | 154 frames, 31 animations, 5 boards |
| Rose portraits | `tools/crop_portraits.py art/requests/rose_portraits.json` | `art/sheets/rose/portraits/` (library only) | 18 (12 expressions, 2 profiles, 4 alternates kept separate) |
| Dock kit, Blue Rose, atmosphere, phone | `tools/cut_library_pieces.py art/requests/haven_dock_extraction.json` | `haven_dock_kit_atlas` (engine `HDK`, im 6), `art/sheets/haven_dock/` | 85 pieces (82 world sprites): 33 atmosphere (soft alpha), 42 generic dock kit, 3 Blue Rose markings, 7 vessel (4 world), 1 phone |
| Dockworkers | `tools/cut_cast_sheet.py art/requests/haven_dockworkers.json` | `haven_dock_cast_atlas` (meta `haven_dock_cast`), `art/sheets/haven_dock_cast/` | 10 actors, 103 frames |

Rose animation map (observed counts): idle 7, walk 8, run 8, jump 4, land 2, talk 6, hurt 2, interact 1 (base);
crouch_idle 6, crouch_walk 8, stealth_stop 4, listen 4, alert 4, low_cover 4, stealth_interact 2 (stealth);
lockpick_ready 4, lockpick_loop 8, lockpick_recover 4 (Lockpick); wind 8, phone_answer 4, phone_talk 7, phone_listen 5,
phone_end 4, gesture 6, phone_throw 5, exhale 4, turn 5, reaction 4 (interlude); read 8, retrieve 6, examine 2 (investigation).
Scale: 67 engine px (between Alex 66 and Evan 68), per-board scale from each board's standing frame; the stealth board
has none, so 0.48 was matched by head/boot size (`art/sheets/rose/scale_check.png`).

Deferred / rejected (listed in `rose_sheet.json` → `deferred`, nothing silently dropped): combat rows (command, pistol,
saber); the unlabeled base row (not a confirmed dodge); Lockpick start/success/interrupt (door + lock composites);
railing approach/lean/look-out (board rail composites); investigation terminal/search/keycard/evidence/generic rows
(hands on drawn props); duplicate interlude idle. Library skips: hero paintings, modular examples, sunset panorama,
scene variations, ship deck close-ups, spec/dimension text, window-light clusters.

Tool additions (all backward compatible; Darcy and Level 5 cast atlases rebuild byte-identical):
`cut_character_sheet.py` multi-board sources, border matte, `clip`, `keep: main`, `deshadow`, `deferred`;
`cut_cast_sheet.py` explicit `scale`, per-frame `keep: main`; `cut_library_pieces.py` `alpha_soft` matte, `erase`,
`keep: largest`, `dark_key`; new `tools/detect_board_frames.py` (rect proposals, review aid) and `tools/crop_portraits.py`.

## Runtime
- **Engine (opt-in; Levels 1–5 unchanged, regression baseline identical):** Rose hero atlas (`SPR.rose`) with generic
  talk/pose handling (`heroName()`, per-anim fps, `once`/`live` poses); second cast atlas loader (`haven_dock_cast`);
  dock kit atlas im 6; NPC `walk_anim`; prop `hidden` + script step `prop_move` (thrown phone); level `player.roster`
  (separate inventory/marks per story party, stashed and restored, HERO handed to the level's party); `disabled: "offense"`;
  `player.hud: false` for cinematic levels; a level that ends on black opens the next one from black.
- **Level 5:** Evan's optional bin look `obs_staff_pass` → `l5_obs_staff_pass` (two thoughts, one-shot, no item/flag);
  the ending now hands over to the interlude (`end_level: "interlude_01_blue_rose"`; the old end text stays as fallback).
- **Interlude I** `interlude_01_blue_rose` (`tools/layout_level6.py`): establishing bay (fixed 2x) → alcove (fixed 3x).
  13 turns verbatim; narrator only for ring, crackle, melody tap. Dockworkers ambient; Blue Rose exterior only; drifting
  clouds/mist/distant airships; phone thrown as one separate prop that falls and fades behind a cloud. Checkpoint on black at
  its start; never saves a running script.
- **Level 6 opening** `level6_infiltration`: station + plaza geometry imported from `tools/layout_level5.py` (no second master;
  probe fails on drift). Arrival thought + objective, dead drop at `pz_bin` (retrieve pose, "Perfect.", `staff_pass` once,
  objective "Enter the hospital."), hospital doors = clearly marked development boundary (end screen). Title menu: "Test:
  Interlude, The Blue Rose" and "Test: Level 6 opening (Rose, in development)". Not added to the campaign list.

## Tests (2026-11-29)
`python tools/validate.py` OK · `python tools/build_registry.py` OK · `python tools/build_prototype.py` OK ·
`python tests/validator/test_v4_rules.py` OK · `python tests/regression/harness.py run`: new `level6.js` 39/39, Level 5 67/67
(probe adjusted to stop at the new handover), every other suite unchanged. Still FAILED overall on the three PRE-EXISTING
items on `main` (diner 2x camera: 2 camera checks + `soak.party:alex.room` baseline), exactly as before this work.

## Visual debt / open
- Rose frames are engineering-reviewed only; author frame approval pending (end-of-Alpha review applies).
- No dodge frames; no rail-lean/finger-tap frames (gesture + narrator); no door-free lockpick success/interrupt.
- Dock lamps keep a baked amber halo (keying harder eats dark metal); the alcove lamp is a light source only.
- Retrieve is a floor-pickup pose used at a standing can.
- Dockworker loops are 3 frames; push/pull/controls/rest/repair are background composites with baked equipment.
- Establishing shot is busy and the ship is partly hidden by the gantry/banner; no ship bob; no audio (ring/crackle as text).
- Lockpick handler and stealth not implemented: see `design/levels/level6_lockpick_stealth_proposal.md`.
