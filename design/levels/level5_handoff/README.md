# Level 5 — The Study | Claude implementation handoff
2026-11-29 • Shadows-2D • Alpha

This archive contains original artwork and implementation briefs, not normalized atlases or executable level JSON. Level 4 remains the vertical-slice polish benchmark; do not reopen it as part of this task. The author has already requested its fire-escape correction separately.

## Read first
1. Pull latest main in dylanpatrickkann-ui/Shadows-2D. Inspect actual engine and current schemas/registry; the older GPT pack is not necessarily current. Read `design/levels/level5_the_study.md`, `design/rules/animated-backgrounds-and-perception.md`, `design/rules/room-lighting.md`, `design/rules/character-art-lifecycle.md`, `design/general_design_notes.md`, `design/characters/sadem.md`, `design/characters/xeras.md`, `art/requests/haven_medical_staff.md` and repository instructions.
2. Read `ASSET_EXTRACTION.md` and `source_manifest.json`; preserve original image bytes and record their hashes. Archive originals under art/source, normalize in art/sheets and art/atlases per current repo conventions. Do not overwrite originals, current hero atlases or generated build outputs by hand. Do not silently import reference-only, superseded or unapproved subregions.
3. Read `LEVEL5_SCENE_PLAN.md`, `ENGINE_AND_INTEGRATION.md` and `ACCEPTANCE_TESTS.md`. Use `CLAUDE_PROMPT.md` as the implementation task.

## Locked decisions
- Nighttime throughout the exterior journey; use existing dynamic lighting rather than duplicate daytime architecture. Exact novel/game chronology may be reconciled later.
- Evan playable, Alex accompanying except during interviews. No combat, supernatural player powers, damage, Sanity loss, ichor item use, or monetary reward during this scene. Ichor can be swallowed or inhaled; always red.
- Thirteen subjects total: Evan, Alex, nine other subjects who collapse to the floor and two elderly subjects who lose consciousness seated. Stagger reactions.
- Sadem and Xeras have approved canonical character Bibles; keep both identities hidden in the player-facing UI until narrative reveal. Original Evan Bible remains in repository as listed but unavailable for this packaging session; do not use the included combat sheet as a replacement Bible. Evan study frames are provisional visual debt. Alex seated/collapse poses accepted for Alpha only.
- Three Beyond hallucination pools: shared; Evan's graphite/ink and impossible geometry; Alex's black/red predatory forms. Scene exposure is scripted, not a Sanity drain, and is cosmetic before Awakening. No strobe.
- Reusable transport, hospital, seated civilian, mural, drone, architecture and effects libraries should benefit future Haven scenes, including Book Two. Avoid duplicates of current assets.

## Implementation order
A. Inspect repo and establish source manifest, extraction subset and active reference mapping. Implement/verify the two opt-in renderer systems with placeholders if not already present. B. Assemble train and station. C. Campus and reception. D. Interviews, lounge, tests. E. Group room and scripted exposure. F. Validate, regression-test and capture review screenshots. Report actual implementation and remaining visual debt. Do not block Alpha on the future sprite-inspector program.

Design documents already committed: level outline 367a8cc; parallax/perception b318636; lighting 469f389; red ichor 4d7e497; Sadem 7bd9377; Xeras 8495690; medical staff eb3a2c8 and participant correction 9365a6e; lifecycle 188f5c2 / 841a22e / d5a59cb; hallucination libraries 92902ad; civic murals 86affac. These are historical provenance, not a request to reset main to any old commit. Latest repo contents take precedence except explicit author decisions here.
