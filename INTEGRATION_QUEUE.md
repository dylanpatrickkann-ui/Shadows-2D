# Processing and integration queue

Add assets, fixes, dialogue or design changes here for a later pass. Plain language is fine; copy the template below or just append a heading and notes.

This is a backlog, not an instruction to interrupt active work. Process entries when the user assigns a queue pass or includes them in a handoff. Preserve existing work. This file tracks requests, not duplicate master definitions: link canonical files and update TRACKER.csv / art registries during actual integration.

Statuses: queued, waiting_for_source, ready, in_progress, integrated, deferred.
Record the implementing commit and checks before marking integrated. Move completed entries to the bottom; do not erase history. Raw inputs belong in inbox/ or art/source/ according to repository conventions; a queue entry does not mean source bytes are archived.

## Pending

### Rose hospital disguise — approved source sheets

- Status: waiting_for_source
- Priority: after the current Level 6 implementation pass; do not interrupt it.
- Requested work: archive the approved outfit reference and three animation source sheets, then extract/clean/normalize and integrate a hospital-specific Rose animation package.
- Approval: user approved outfit and all three sheets in the design conversation. Source approval does not establish extraction quality or final animation timing.
- Source location: generated images in the conversation; not yet committed to git. Retrieve original PNGs from the conversation or supplied asset package, not screenshots.
- Reference image: exec-ecfa08af-28ba-482a-852d-711833965ed2.png.
- Movement sheet: exec-867ddcc9-276b-41a3-bc76-73713ae4ff86.png (idle, walk, run, jump/landing).
- Stealth sheet: exec-27370b30-fce2-4975-843a-09d599f2a586.png (crouch, crouch-walk, Lockpick, recovery/listen).
- Interaction sheet: exec-235a86fe-bd7b-4414-973c-ff6164125462.png (staff pass, documents, camera, vial pickup).
- Constraints: use approved Rose identity and lab-coat costume; preserve captain atlas separately. Verify actual poses/counts and alpha rather than trusting generated grids or transparency requests. Remove backgrounds and baked artifacts as needed. Normalize to current runtime cell/baseline/scale. Avoid attached table/door composites. Check camera continuity and hand/prop readability.
- References: design/levels/level6_codex_implementation_handoff.md; design/levels/level6_hospital_route_map.md; design/rules/character-art-lifecycle.md.
- Done when: originals/provenance archived; extracted frames reviewed; outfit-specific atlas and metadata integrated; relevant poses tested in level; registry/tracker updated; commit and remaining visual debt recorded.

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

None recorded yet.
