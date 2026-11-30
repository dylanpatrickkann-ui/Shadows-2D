# Processing and integration queue

Add assets, fixes, dialogue or design changes here for a later pass. Plain language is fine; copy the template below or just append a heading and notes.

This is a backlog, not an instruction to interrupt active work. Process entries when the user assigns a queue pass or includes them in a handoff. Preserve existing work. This file tracks requests, not duplicate master definitions: link canonical files and update TRACKER.csv / art registries during actual integration.

Statuses: queued, waiting_for_source, ready, in_progress, integrated, deferred.
Record the implementing commit and checks before marking integrated. Move completed entries to the bottom; do not erase history. Raw inputs belong in inbox/ or art/source/ according to repository conventions; a queue entry does not mean source bytes are archived.

## Pending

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
