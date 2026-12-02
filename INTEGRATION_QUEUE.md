# Processing and integration queue

Add assets, fixes, dialogue or design changes here for a later pass. Plain language is fine; copy the template below or just append a heading and notes.

This is a backlog, not an instruction to interrupt active work. Process entries when the user assigns a queue pass or includes them in a handoff. Preserve existing work. This file tracks requests, not duplicate master definitions: link canonical files and update TRACKER.csv / art registries during actual integration.

Statuses: queued, waiting_for_source, ready, in_progress, integrated, deferred.
Record the implementing commit and checks before marking integrated. Move completed entries to the bottom; do not erase history. Raw inputs belong in inbox/ or art/source/ according to repository conventions; a queue entry does not mean source bytes are archived.

## Pending

### Chuck Brewer approved source and diner frames

- Status: ready
- Requested work: extract and normalize Chuck's approved replacement art, prioritizing the seated / coffee row for the breakfast diner booth.
- Source: `art/source/chuck_brewer/2026-12-01_chuck_brewer_approved_v1.png`; source hashes and scope in `art/source/chuck_brewer/PROVENANCE.json`; lifecycle record `chuck_brewer_approved_base`.
- Used in: `level2_breakfast`; existing gameplay atlas `art/atlases/prototype/chuck.png`.
- Constraints / approval: design approved; preserve the source PNG. Match Evan's gameplay detail and scale and use the existing diner booth's seating and occlusion.
- Done when: crop manifest and frames are reviewed, Chuck sits cleanly inside the booth, the prototype is rebuilt, and the diner animation is verified in-game.
- Checks already passed: visual source identification, 1536x1024 PNG decode, local SHA-256 and uploaded Git blob hash comparison. Frame extraction and runtime checks remain pending.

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

### Rose hospital disguise and records props

- Status is integrated in commit `41fd0ae`.
- Source approvals and verified hashes are recorded in `art/source/level6_hospital/source_manifest.json`.
- Rose’s hospital outfit package has 78 atlas cells. The records kit has 12 reusable props. Extraction manifests are `art/requests/rose_hospital_sheet.json` and `art/requests/level6_records_extraction.json`.
- The records scene uses the closed and missing-folder cabinet states, inspection table, lit lamp and manifest spread. The full open cabinet and other prop variants are library assets.
- The original camera row changes device shape. The runtime cycle uses a consistent subset. Kneeling hand placement is approximate. Author frame review remains pending.
- Source hashes, asset rebuilds, content validation, registry, prototype build and Level 6 headless checks passed. Pristine main reproduces the full suite’s Alex soak room mismatch and two legacy diner camera failures.

