# Fang's Point: approved continuation art handoff
**Author review date:** 2026-12-24  
**Repository:** dylanpatrickkann-ui/Shadows-2D  
**Scope:** FP-01 Xeras, FP-02 party split / cut floor, partial FP-03 descent and recovery. The later finale is explicitly not complete.

## Contents and provenance
- 11 unmodified approved source PNGs (8 supplied again by the author from the previous approval session, 3 explicitly approved in this continuation).
- 68 source cells: 34 Xeras body poses, 6 shadow-tide states, 12 Evan/Alex and Alex/Rose paired poses, 6 Sophetia casting poses, 4 matched overhead floor states, 6 Evan/Sophetia paired descent poses.
- 3 existing reference-only images (Evan benchmark, definitive Sophetia design, current checkpoint plate); do not import again.
- MANIFEST.json: exact source filenames, SHA-256, dimensions, nominal grid, reading order, alpha diagnostics and advisory frame IDs.
- art_requests/: one schema-validated artreq per source under the older Shadows 2D art request format. These are discovery/processing annotations, not current runtime manifests. Newer repo-native format and existing IDs take precedence.
- SHA256SUMS.txt: hashes of all 14 image files, relative to the root of this handoff.
- CLAUDE_TASK.md: copyable implementation and tracker update task.

No new engine code, no atlas changes, no scene registration and no Git edits were made by ChatGPT. File renaming here is organizational only; image bytes match originals. Approval means source art approved, not that it has been sliced, integrated, or author-reviewed in-engine.

## Source map and use
- FP-01: Xeras left/right walks (8 poses each); command (6); overhead sweep near arm and far arm (6 each, alternatives), separate shadow tide (6).
- FP-02: Evan/Alex protective shove (6); Alex/Rose reluctant retreat (6); Sophetia ring attack/floor cut (6); overhead cut-floor states (4).
- FP-03: Evan/Sophetia fall, landing and getting upright (6).

Explicit approval evidence is retained in MANIFEST.json. Character boards have nominal 3x2 cells of 512x512, Xeras walks 4x2 cells of 384x512. FX board is 2x3 of about 887x296; floor state sheet 2x2 of 768x512. Do not assume equal drawn poses within equal cells or indiscriminately stretch them. In row-spanning sequences the row break is not an animation break.

## Technical direction
- Keep original source PNG bytes intact. Use existing import/atlas tools and repo lifecycle records.
- Character boards have RGBA. Most dark 'backgrounds' displayed in previews are hidden RGB or residual alpha; inspect actual alpha. They are NOT automatically opaque backgrounds. Several max at 254. Use the existing matte ramp as appropriate, preview on dark, light and gray. Alex/Rose retreat is the exception: alpha min 62; it needs actual foreground extraction before use.
- Retain character heights from canonical records, feet and floor depth, and source-HD density, including Xeras distinct left/right artwork. Do not mirror the eyepatch or medals; do not flatten or trim away raised fingers. Inspect walk cycles and use only beats that form good loops.
- Pair artwork should be cut and played as coherent paired poses where necessary. Preserve contact/grips and their actor offsets (Evan pushes Alex to protect him; Rose shepherds a reluctant Alex; Sophetia raises Evan after landing). Record actor marks, anchors and visual review. Do not normalize crouches/falling poses to idle height.
- Shadow tide is standalone alpha FX aligned by the ceiling edge; preserve internal wisps and transparency, animate independently of Xeras. Use either overhead sweep only where choreography calls for it; in the canonical ceiling collapse, Xeras does not need to gesture.
- Floor cut is four matched opaque top-down plates. Keep their registration and crop seams consistently. The panel falls out; it is not a blast. Frame 4 reveals machinery. The storyboard has no top-view actor art; do not claim top-down bodies were included. It is acceptable to stage a short environment-only insert followed by the paired fall.
- Do not add a precognition flash; the first telepathy line is Alex's 'I'll find you, man!' after Evan insists he leave. Keep the shared Fang's Point layout and existing fixed reference positions. Avoid a duplicate or prematurely playable combat sequence.
- Preserve existing approved Sophetia and Evan looks. Sophetia's light effects can use the existing ring/bolt/ward assets when fit permits. The existing door states and escort/wrist grip art should be reused.

## Tracker update checklist
Read CURRENT_ART_OBJECTIVES.md and current scene-specific context in the repo at ingestion time. Reconcile any newer packages or changes before marking anything missing or overwriting runtime IDs.

- **FP-01 PROCESS:** all Xeras boards and standalone shadow tide in this ZIP; audit base idle/talk/orders and stage. Only source-level coverage is asserted.
- **FP-02 PROCESS, CHECK:** protective shove, Alex reaching back and Rose ushering him, Sophetia attack/floor cast, top-down cut, Evan/Sophetia descent now approved. Check independently registered light/ring beam, ceiling collapse debris, remaining character reactions and telepathy presentation before commissioning anything else. No precog flash.
- **FP-03 PARTIAL / DRAW:** fall, land and recovery are approved here. The remaining specific body artwork is Evan knob grab and recoil plus Sophetia ring aim (check if approved cast frames fit). Door intact/knob cut/open/blasted states already exist; don't redraw them. Use existing escort pictures where possible; check follower/ward staging.
- **FP-04 DRAW/CHECK:** Alex at window / back-to-glass, involuntary shadow strike (anger and shock, not deliberate attack), deliberate retraction, kneeling collapse, Rose pistol/knife and impact/prone, Sadem's interaction and the mechanical soldiers' interception. Existing base soldiers and casting FX are preferred. Avoid treating all assets as missing before checking.
- **FP-05 DRAW/CHECK:** open-sky departure/fall plate(s), foreground crane occlusion and correctly scaled distant military gunship. Reuse existing coastline/dawn backgrounds and gunship design. Confirm if any newer package already fills these.
- **FP-06 PROCESS/STAGE:** the established Blue Rose release, drive cast, fall, railing, repair, deceleration and wet recovery art is already filed (previous handoff); no duplication. Its runtime choreography/shared transform and four-of-six Aether-drive failure are still a separate job.
- Keep the existing Fang's Point wrench/hostage/gangplank/ship master assets intact and re-use. Update the living tracker and integration log with source path, processing state, gaps, PR/commit, tests and reviewer status. Never use DONE just because a file exists.

## Verification
Run from the package root: `sha256sum -c SHA256SUMS.txt`.
A source-cell count is not a promised runtime frame count. The importer can choose fewer frames where motion or crops require it. Review all eleven boards and report crop/alpha problems before staging a bad frame.
