# Processing and integration queue

Add assets, fixes, dialogue or design changes here for a later pass. Plain language is fine; copy the template below or just append a heading and notes.

This is a backlog, not an instruction to interrupt active work. Process entries when the user assigns a queue pass or includes them in a handoff. Preserve existing work. This file tracks requests, not duplicate master definitions: link canonical files and update TRACKER.csv / art registries during actual integration.

Statuses: queued, waiting_for_source, ready, in_progress, integrated, deferred.
Record the implementing commit and checks before marking integrated. Move completed entries to the bottom; do not erase history. Raw inputs belong in inbox/ or art/source/ according to repository conventions; a queue entry does not mean source bytes are archived.

## Pending

### Subterranean EDK v1, 16 approved boards, 99 pieces (2027-01-01)

- Status: in_progress (processed, staged in Godot and tested; author review of cuts, sizes, light and rooms pending).
- Source: `Subterranean_EDK_v1_Approved_Art.zip`, filed in `art/source/subterranean_edk_2027_01_01/` (16 originals); its instructions in `design/levels/subterranean_edk/handoff/`.
- Record: `design/levels/subterranean_edk/INTEGRATION.md`; per piece `design/levels/subterranean_edk/asset_map.csv`.
- Staged: level `test_subterranean`; `e2_cave` (Ostet), `a1_cave` and `a1_orepath` (Alainne), look only.
- Done when: the author has looked at the rooms and answered the three questions in the record.

### Hairlines between ground tiles (2027-01-01)

- Status: queued (found during the Subterranean integration, not fixed there).
- What: the older ground tiles (`wld_ground_*`) show a dark line at every repeat in Godot, for example in `wild_clearing` and `set_calais`. Cause and remedy (builder option `wrap`) are in `design/levels/subterranean_edk/INTEGRATION.md`.
- Done when: the tiles and repeating decals of the wilderness kit carry the option and the rooms are compared before and after.

### Act II, Imperial irregulars, package A11, 38 approved boards and two replacements (2026-12-31)

- Status: in_progress (processed, staged in Godot and tested; author review of the staging pending).
- Source: `Act_II_Imperial_Irregulars_Approved_Art.zip`, filed in `art/source/act2_irregulars_2026_12_31/` (40 originals, its own manifest and instructions in `handoff/`).
- Record: `design/levels/act2/IRREGULARS_ART_INTEGRATION.md`; per board `art/sheets/act2_irregulars/INVENTORY.csv`.
- Done when: the author has looked at the staging and answered the questions in the record.

### Act II, Case and the mechanical drones, 14 approved boards (2026-12-30)

- Status: in_progress (processed, staged in Godot and tested; author review of the staging pending).
- Source: `Act_II_Case_and_Drones.zip`, filed in `art/source/act2_case_drones_2026_12_30/` (14 originals, its own manifest and instructions in `handoff/`).
- Record: `design/levels/act2/CASE_DRONES_ART_INTEGRATION.md`; per board `art/sheets/act2_case_drones/INVENTORY.csv`.
- Done when: the author has looked at the staging and answered the questions in the record.

### Act II prelude, 54 approved boards: Mays, Tulio's combat sheet, soldiers, Kindred, spider, pilgrims, Couronne, the inn, the church (2026-12-30)

- Status: in_progress (processed, staged in Godot and tested; author review of the staging pending).
- Source: `prelude.zip`, filed in `art/source/act2_prelude_2026_12_30/` (54 originals, checksums in `SHA256SUMS.txt`). It came without a manifest or assembly kit.
- Record: `design/levels/act2/PRELUDE_ART_INTEGRATION.md`; per board `art/sheets/act2_prelude/INVENTORY.csv`.
- Done when: the author has looked at the staging and answered the questions in the record.

### Act II, seven approved batches: Yarth, Gretta, debrief, chamber, rescue, Alainne, Rainoc (2026-12-30)

- Status: integrated (PR #55; staging approved by the author 2026-12-30).
- Source: `Act_II_Approved_Art_Claude_Handoff.zip`, filed in `art/source/act2_approved_2026_12_30/` (72 boards, checksums in `SHA256SUMS.txt`).
- Record: `design/levels/act2/APPROVED_ART_INTEGRATION.md`; per board `art/sheets/act2_approved/INVENTORY.csv`.
- Decided 2026-12-30: Alex's differing clothes stay until the author's consistency pass after the pre-alpha; room sizes and Rainoc's height are right.
- Open: scenes for the pickpocket, the strength drawings and Rainoc's ritual.

### Act II prelude, finished scenes 2.07 to 2.17 (2026-12-29)

- Status: in_progress (seven levels playable to the end with the manuscript's words, tested; author review pending; no art approved here).
- Record: `design/levels/act2/FINISHED.md`: what is played, choices the author can object to, missing art with request numbers, questions.
- Done when: the author has played from Act I's card to the refugee camp, and the stand-ins in the record are replaced.

### Tulio's ship, the escape and the wreck (2026-12-29)

- Status: in_progress (processed, staged in Godot and tested; author review pending).
- Source: `Tulio_Ship_Approved_Art_Handoff.zip`, filed in `art/source/tulio_ship_2026_12_28/` (25 originals, checksums in `SHA256SUMS.txt`).
- Record: `design/levels/act2/TULIO_SHIP_INTEGRATION.md`. Units 2.01, 2.02, 2.07, 2.10.
- Open: archaic pistols; the author's look at the staging.
- Done when: the author has played the three levels and confirmed the staging choices in the record.

### Act I vertical slice, New game to the fall of the Blue Rose (2026-12-25)

- Status: in_progress (integrated; the whole act plays in one run; author review pending).
- Tests: `python tests/e2e/campaign.py` (`tests/e2e/README.md`).
- For review: `design/levels/act_one_polish_backlog.md`, frames in `design/levels/act_one_review/`.
- Not built: the search montage (unit 1.15); the Guardian's weak point and cargo (1.16); hazard bands and the required ward (1.18).
- Done when: the author has played the act once and answered section 1 of the backlog.

### Fang's Point, split to the sea (2026-12-24)

- Status: in_progress (both packages processed; part of the campaign as `fangs_point` since 2026-12-25; author review pending).
- Sources: `Fangs_Point_Approved_Continuation_Art.zip`, filed in `art/source/fangs_point_continuation_2026_12_24/`; `Fangs_Point_Finale_Approved_Art_Supplement.zip`, filed in `art/source/fangs_point_finale_2026_12_24/`.
- Record: `design/levels/fangs_point/INTEGRATION.md` (first section).
- Art still missing: none (production closed by the author).
- Decided 2026-12-24: which drives die, and the act card's place (for now).
- Done when: the author has played it from the Guardian and confirmed the remaining staged choices listed in the record.

### Maintenance room (2026-12-24)

- Status: in_progress (integrated and merged to `main`, PR #39; author review pending).
- Source: `Maintenance_Room_Approved_Art_Handoff.zip`, filed in `art/source/maintenance_room_2026_12_24/`; `Maintenance_Room_Supplement_Approved_Art.zip` (MR-05 to MR-08), filed in `art/source/maintenance_room_supplement_2026_12_24/`.
- Record: `design/levels/maintenance_room/INTEGRATION.md`.
- Checks: regression passes; room probe 32/32, hospital escape 55/55.
- Art still missing: Rose's portrait in the lab coat (MR-10).
- Done when: the author has played the room.

### Emera's lift and Uncle Pai's (2026-12-24)

- Status: in_progress (integrated and merged to `main`, PR #38; author review pending).
- Source: `Emera_Lift_and_Uncle_Pai_Approved_Art_Handoff.zip`, filed in `art/source/emera_lift_restaurant_hd_2026_12_24/`.
- Record: `design/levels/emera_lift_restaurant/INTEGRATION.md`.
- Done when: the author has played bay → lift → restaurant → bar, and confirmed the provisional details listed in the record.

### Fang's Point level blocking, wrench beat and airship drop (2026-12-20)

- Status: integrated (now the campaign level `fangs_point`; 46 recovered originals filed 2026-12-19; units 1.16-1.21 blocked as five connected rooms on 2026-12-20; plates and 41 pieces approved 2026-12-20; HD cinematic art and the Blue Rose integrated 2026-12-20; the finale staged 2026-12-24).
- Record: `design/levels/fangs_point/INTEGRATION.md` (edit points, inventory, exact missing poses).
- Done when: the author has approved the sheets and answered the decisions in the record, and the replacement sheets (Emera's teal throw, Sophetia, Evan, the Blue Rose master) are integrated.

### Imperial Settlement Kit v1, Veraken art, pilot civilians (2026-12-19)

- Status: in_progress (integrated; author review pending).
- Records: `design/levels/imperial_settlement/INTEGRATION.md`, `design/characters/veraken_art/INTEGRATION.md`.
- Decided 2026-12-19: rural homes approved and integrated, emblems are canon, all 28 pilot civilians kept for now.
- Art still missing: Veraken portraits, open boom gate / gates, fence end caps, civilian walk and talk frames.
- Done when: the author has walked "Settlement kit and Veraken" in the test menu.

### Haven morning, the playable opening section (2026-12-19)

- Status: in_progress (integrated; author review pending).
- Record: `design/levels/haven_morning/INTEGRATION.md`.
- Street tough art integrated 2026-12-21 (package `haven_ruffians_2026_12_21`, looks A and B); author review of the fight pending.
- Author decisions: proposed dialogue and texts, skip behaviour of the history shots, "Dad's already gone".
- Done when: lines are confirmed and the author has played New game → party.

### Imperial Encampment EDK v1 / EDK-02 (2026-12-12)

- Branch `edk02-imperial-encampment` (on top of `wilderness-edk-integration`, PR #27). Record:
  `design/levels/imperial_edk/INTEGRATION.md`. 43 boards → 16 kits (372 frames), test level `test_imperial`.
- Open: author decisions on item mapping (alcohol incl. mead, food, medical, keepsakes), red-cross emblems, sit/lie
  interaction and light flicker follow-ups; missing modular connectors listed in the record.

### Wilderness EDK v1 and WREP (2026-12-12)

- Status: in_progress (integrated on branch `wilderness-edk-integration`; author review pending).
- Source: `City_of_Shadows_Wilderness_EDK_v1.zip` (25 approved boards); record `design/levels/wilderness_edk/INTEGRATION.md`.
- Done: art package promoted, 12 runtime kits (364 frames), demonstration level `test_wilderness`, ambient emitters, measurements.
- Author decisions: regeneration list (trees, cliffs, foreground, near-woodland strips, water textures); renderer optimisation for per-frame resampled layers; WREP Phase 1 go-ahead (`design/handoffs/wrep_water_phase1.handoff.json`).
- Done when: author reviews the test level, regenerated art is re-imported, WREP Phase 1 is scheduled or deferred.

### Series bestiary (2026-12-06)

- Status: in_progress (2026-12-21: Book One AI pass on branch `feature/bestiary-enemy-ai`, draft; `design/bestiary/AI_PASS_2026-12-21.md`).
- Source: `City_of_Shadows_Bestiary_Claude.zip`, author-approved roster; filed unchanged in `design/bestiary/`.
- Record: `design/bestiary/README.md` (audit against main 26e6d92, Book One requirements, engine gaps S01–S19, art packages A01–A17, ordered work items B-001…).
- Next: author review of the pen (Test: enemy AI & boss), decisions D01–D09 (`design/bestiary/open_decisions.csv`), S01 sprite renderer for new enemy art, S07 allies and S08 player statuses.
- Done when: P1 (Haven slice) entries are implemented or explicitly deferred; later phases tracked from the same files.

### Opening reel and Study cinematics: author review and remaining art (2026-12-05)

- Status: in_progress (integrated on main; author review pending)
- Record: `design/levels/art_2026-12-05/INTEGRATION.md` (integrated assets, unresolved items, superseded files).
- Author decisions: ichor look (liquid vial vs flakes); extension dialogue wording (skatepark, sunset, evening);
  reassigning the student line to participant_02; removing the superseded files listed in the record.
- Art still needed: see "Needed visual assets" in `design/non_background_art_status.md` (needed now / before planned
  use / optional).
- Done when: the author has played new game → opening → prologue and the Study, and the items above are closed.


### Rebuild and visually verify Alpha utilities

- Status: ready
- Requested work: rebuild the standalone prototype from the committed utility handlers and run the browser harness from a complete checkout.
- Source: November 30 utility instructions; canonical behavior and checks in `design/rules/utilities-alpha.md`.
- Used in: `Test: utilities`; future Haven mech arena can bind crates/barrels to its encounter spawn ID.
- Done when: `python tools/build_prototype.py` succeeds, `python tests/regression/harness.py run` is reviewed, the timing bar, particles, circuit puzzle, glyph puzzle, theft and touch controls are playtested, and the generated `engine/prototype/index.html` is committed.
- Checks already passed: content validator, 74 utility logic checks, 92 v4 acceptance logic checks, 39 validator negative cases. Full browser validation remains pending.
- Blocker in hosted environment: GitHub Contents returns no content for three existing >1 MB atlases; Chromium launcher points to a missing binary. Preserve the current playable HTML until rebuilding succeeds.

### Hospital escape and mining-drone bay

- Status: in_progress (implemented on branch `hospital-escape-machine-room`; author review pending)
- Requested work: integrate the 2026-12-01 hospital escape / machine room art handoff into playable scenes, stopping at the lift.
- Source: `design/levels/hospital_escape_handoff/`; record `design/levels/hospital_escape_handoff/INTEGRATION.md`.
- Used in: `hospital_awakening`, `emera_drone_bay`.
- Done when: author approves narration, frames and the open choices listed in the record; merge to main.

### Illustrated Haven character upgrade

- Status: ready (source/frame family approved and uploaded; production activation pending full animation coverage).
- Author direction: December 3, 2026 approval of richer Evan artwork and the matching Alex/street-cast sheets; explicit request to upload.
- Sources and hashes: `art/source/haven_illustrated_2026-12-03/`; `art/character_art_registry.json`.
- Extraction manifest: `art/requests/haven_illustrated_cast.json`; regenerate with `python tools/build_haven_illustrated.py`. Six characters, 52 compatible atlas slots: Evan 15, Alex 21, four street civilians 4 each.
- Outputs: `art/sheets/haven_illustrated/`; independent atlases use density4 with a112 logical cell and feet at56,108. Existing render resolution stays1920×1088; authored character heights stay68/66 logical pixels for Evan/Alex.
- Review: `python tools/preview_haven_illustrated.py` produces the matched diner-street video, PNG, and a self-contained HTML reviewer; archived room still in `design/levels/haven_illustrated_review/`. This is staged animation review with frozen scenery.
- Next work: complete Evan's missing talk, run, jump/land, cast, sketch and actions; review other named Haven characters. Alex: done by the December 3 Alex handoff below (the recoloured Early Haven board supersedes this package's Alex sheet). New street NPCs currently cover idle and talk; locomotion is deferred until needed.
- Activate atlas + metadata together only after required coverage is present. Keep legacy sheets as rollback sources; do not fill missing poses by stretching unrelated frames.
- Checks: content validator passes; source byte/hash preservation, frame bounds, transparent alpha and logical-size checks pass. No production engine source or active atlas metadata changed.

### Illustrated Emera and independent equipment

- Status: ready (author-approved source/frame package; normalized and uploaded; production scene checks pending).
- Approval: December 3, 2026, “Approved.” for all four illustrated boards. Preserve Emera’s identity and use the new Evan as detail reference.
- Handoff: `design/levels/emera_illustrated_review/INTEGRATION.md`.
- Source manifest: `art/requests/emera_illustrated_candidate.json`; reproducible builder: `python tools/build_emera_illustrated.py`.
- Outputs: `art/sheets/haven_illustrated/emera/`; 52 source actor poses mapped to 62 slots, retaining all 43 existing keys, plus four independent toolbox/turret states. Density 4; standing height 64 logical pixels. Kneeling scale correction and aliases are documented.
- Done when: atlas, metadata and mappings are activated together after regular-renderer parity, mirrored movement, jump/land and mining-bay hand/prop checks; rebuild and run affected regression checks.
- Checks: source hashes, key coverage, alpha, frame bounds and scale pass; motion GIF and Evan comparisons available. Active prototype metadata remains unchanged. Additional rifle/deployment art does not authorize new gameplay behavior.

### Illustrated Chuck

All four approved sheets are integrated. The game loads 46 standing and action frames and six seated poses. Both diner encounters use the illustrated figures, the shared booth, and the original idle and talking loops. All 95 Chuck checks passed. [Playable breakfast capture](art/sheets/level2_diner/breakfast.png).

Rebuild with `python tools/build_chuck_illustrated.py` and `python tools/build_prototype.py`. The approved board hashes and extraction information are in `art/requests/chuck_illustrated_candidate.json`.

### Book One reviewed combat (nine talent trees)

- Status: in_progress (implemented in this change; author playtest and decisions pending).
- Source: Book_One_Reviewed_Combat_Claude_Handoff.zip, revision 2 (2026-12-05), all nine trees author-approved; supersedes Part_One_Combat_Claude_Handoff.zip (its preliminary roster was not imported).
- Implemented: 64 new ability masters + 5 updated (`content/abilities/`), nine trees, story grants (proposed schedule), rules (`units`, `spell_attack` OPEN, `arts`, `control`, `teleport`, `time_freeze`), shared combat primitives and Time Stop in `engine/prototype/index.code.html`, Sophetia's Light Bolt basic, Mana HUD, save migration for nodes that became grants, validator roster rules, `tests/regression/book_one_combat.js` (188 checks), `tools/combat_art_inventory.py`.
- Open: grant beats for `power_sketch_evan`, `power_chronokinesis_alex`, `power_time_stop_alex`; missing tiers; Spell Attack; unspecified timings/hitboxes; construct-kill Devour eligibility; all behaviour choices listed in `design/rules/open-questions.md` ("Book One reviewed combat").
- Art: 102 of 104 combat animation/VFX keys missing (`art/requests/book_one_combat_art_inventory.md`); effects are provisional procedural drawings; Sophetia has no production atlas.
- Checks: validator OK; v4 acceptance 92/92; Book One combat 188/188; regression baseline 0 unexpected differences; validator negative cases pass (the pre-existing strict-mode failure remains). Same three pre-existing browser failures as main (Level 3 recipe, room lighting, fog drift).

## Add an item

Copy this block under Pending:

### Short title

- Status: queued
- Requested work:
- Source file / link / conversation:
- Used in:
- Constraints / approval:
- Done when:
- Integration commit / checks:

## Completed

### Xeras and Dr. Sadem illustrated handoff (SademXeras.zip)

- Status: integrated (this change). Record: `design/levels/xeras_sadem_handoff/README.md`.
- 17 approved boards → master sheets, runtime atlases `xeras_illustrated` / `sadem_illustrated`, console prop, 8 portraits; `python tools/build_illustrated_npc.py art/requests/<id>_illustrated.json`.
- Open: Xeras walk rows differ in body angle (redraw); terminal/orders/glasses/clipboard/walk have no scene yet.


### Alex illustrated handoff (AlexImages.zip)

- Status: integrated (this change; commit recorded at merge). Record: `design/levels/alex_illustrated_handoff/INTEGRATION.md`.
- 35 approved boards → hoodie hero atlas, Level 4 scene actions, tank-top outfit, hospital NPC, Level 5 vial beat, paired hospital walk and 24 portraits; `python tools/build_alex_illustrated.py`.
- Checks: validator OK; regression harness shows only the three failures an untouched checkout already has; in-game review captures in `art/sheets/alex_illustrated/review/`.
- Open: board not visible in the window/ladder/dumpster boards; tee vs tank top in the bedroom action boards; no illustrated looting or attack frames.


### Rose hospital disguise and records props

- Status is integrated in commit `41fd0ae`.
- Source approvals and verified hashes are recorded in `art/source/level6_hospital/source_manifest.json`.
- Rose’s hospital outfit package has 78 atlas cells. The records kit has 12 reusable props. Extraction manifests are `art/requests/rose_hospital_sheet.json` and `art/requests/level6_records_extraction.json`.
- The records scene uses the closed and missing-folder cabinet states, inspection table, lit lamp and manifest spread. The full open cabinet and other prop variants are library assets.
- The original camera row changes device shape. The runtime cycle uses a consistent subset. Kneeling hand placement is approximate. Author frame review remains pending.
- Source hashes, asset rebuilds, content validation, registry, prototype build and Level 6 headless checks passed. Pristine main reproduces the full suite’s Alex soak room mismatch and two legacy diner camera failures.


### Chuck Brewer diner seating (earlier revision)

- Status: integrated (this change); author animation review pending.
- Six seated frames extracted from the immutable approved source with `tools/cut_chuck_diner.py`; manifest `art/requests/chuck_diner_sheet.json`.
- Both diner scenes use the full seated figure with the standard booth; table-only foreground occlusion preserves the knees and boots.
- Verified at gameplay scale beside Evan in Edge; all 54 targeted booth and approach checks passed.
- Standalone bundle and full regression checks run in repository CI; this local snapshot lacks seven unrelated painted backgrounds.
- Remaining source rows (standing movement, sidearm, portraits and gear) are deferred.
