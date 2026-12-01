# Hospital escape + mining-drone bay — integration record (2026-12-01)

Handoff: `README.md`, `ASSET_INDEX.md`, `CLAUDE_PROMPT.md`, `manifest.json` in this folder (copied unchanged). Branch
`hospital-escape-machine-room`. Scene plan: `design/levels/haven_escape_scene_and_asset_plan.md` §1 and §3.

## Sources
- 39 PNGs archived byte-identical (sha256 re-checked after copy), renamed to snake_case ids only:
  `art/source/hospital_escape/{source_sheet,composite_reference}/`, `art/source/machine_room/composite_reference/`,
  earlier variants (reference only, never cut) in `art/reference/hospital_escape_earlier_variants/`. Provenance with
  original names and roles: `art/source/hospital_escape/PROVENANCE.json`.
- The handoff's `pipeline_reference/` (27 Nov gpt-pack schemas) and `content-pipeline.md` were not imported: the repo's own
  validator and `design/rules/content-format.md` are newer.

## Which image does what
| Role | Used as | Images |
|---|---|---|
| Clean plates (runtime backdrops) | `escape_scenes_extraction.json` plates | dim_empty_hospital_room, second_door_opens_in_pixel_hospital_corridor, dim_hospital_stairwell_with_green_exit, industrial_mining_drone_repair_bay |
| Staging composite, used once as a still | `he_exit_still` (hero hidden) | quiet_hospital_exit_into_new_innsmouth |
| Staging composite → aligned overlay | difference against its clean twin | emera_repairs_the_mining_drone → `mr_panel_work` (open panel + Emera, shown only while the hero is hidden); drone_repair_bay_with_new_foreground_props → `mr_workbench_fg`, `mr_crate_fg` |
| Prop sheet | props | pixel_hospital_props_cabinets_and_iv_stands (cabinet closed/open/looted, IV with bag/empty), hospital_bed_sprite_layer_sheet (bed) |
| Small crop | prop | repaired_mining_drone_scrap_test → `mr_scrap` |
| Character sheets | cast / hero atlases | all 10 hospital `source_sheet` boards except the eight-frame contact sheet |
| Staging reference only | placement, poses, design | blond_evan_at_the_hospital_door, hospital_room_open_cabinet_and_door_check, dark_..._two_beds, alex_asleep_in_a_hospital_bed, both corridor composites, rose_bypasses_the_hospital_exit_alarm, eight_frame contact sheet, repaired_mining_drone_scrap_test (the scrap-test beat), foreground_cabinet_occludes_walking_alex (maintenance room: out of scope) |
| Earlier variants | nothing | 12 files in art/reference/ |

Plate scales were measured on a hero in the matching composite (subject room 0.255, corridor 0.249, stairwell 0.193, bay 0.261)
so plates sit at the 66–68 px hero scale. Overlay residual (median difference outside the mask): workbench/crate 3, panel 5.

## Runtime
- `hospital_awakening` (Level 6 still hands over to it): subject room → corridor → stairwell → outside still → end screen.
  Wake on black (dream, sit up), IV label (verbatim), mirror, fluorescents on near the switch, dome camera, waking Alex (reach,
  fall, floor pair poses, standing), cabinet (closed → open → looted, Evan + Alex loot frames), door check; corridor: paired
  hero sprite, Alex senses occupants, plaques C-49 / B-52 (verbatim), Rose meets them and says she found clothes (narration);
  stairwell: Rose opens the alarmed exit with a multitool; outside: strange moon, shadows (narration). Checkpoints after waking,
  after Alex, after Rose.
- `emera_drone_bay` (title menu "Test: Mining-drone bay (Emera)"): Emera playable on her own roster. One scripted diagnostic
  pass round the drone with contact sparks (disconnect drive, conduits/regulators/oscillators, Aether-drive), Evan's call
  ignored with the exact line, open-panel staging → fried lensing array; replacement from the parts drawers; scripted install +
  power (intake glow); scrap test (scrap rises into the underside intake, drops into the rear bins); the lift ends the level.
  No repair minigame; the Repair utility still has no handler. No voicemail here.
- Engine (opt-in): atlases im 8/9, cast `hospital_escape_cast`, hero atlases `emera`, `evan_alex_hospital`, room
  `hero_sprite`/`hero_scene`/`hide_hero`, script step `hide_hero`, effect `sparks`, level `emera_drone_bay` (engine `bay`),
  title-menu test entries. Format: `design/rules/content-format.md`.

## Checks
`python tools/validate.py` OK; `python tests/regression/harness.py run` OK (94 baseline values, 0 unexpected; all suites pass,
new "Hospital escape + drone bay" 40/40); Level 6 → awakening hand-over checks still pass. `tests/validator/test_v4_rules.py`:
"untouched content validates" fails identically on pristine main (pre-existing). Review shots via tools/screenshot_level.py.

## Not done / open (for the author)
- Narration is provisional: only the IV label, C-49/B-52 and Emera's call line are approved text.
- Looted ichor grants no item (which item, how many?). Level 6's pending vial transfer to Evan is still unplaced.
- Missing art: Evan/Alex solo hospital-outfit walk/idle cycles (Evan uses the temporary palette in the subject room); IV
  removed/tubing states; mirror reflection/red-eye effect; dream layers; shadow-outline aura outside; open exit door in the
  stairwell; Rose walk cycle; Emera scrap hold/toss frames (composite panels not pixel-aligned); drone powered/repaired
  layers (glow is a light) and bins-with-scrap state; audio.
- Choices: grey (art) vs white (manuscript) hospital clothes; whether Rose is already named on first meeting; paired-sprite
  mirroring when walking left; Emera's 64 px height; the eight-frame bed contact sheet vs the bedless pair sheet.
- Not built (scope): maintenance room / telekinesis tutorial and Evan's call (6.2), lift, farms, artificial suns, voicemail,
  street/breakfast, title screen, prologue intake.
