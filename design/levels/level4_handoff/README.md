# Level 4 — Sneaking Out | remaining art & design handoff

**Project:** Shadows-2D / City of Shadows. **Scope:** Darcy, upstairs hallway, fire escape, dumpster, nighttime alleys, skate obstacles and supplemental Alex story animations. Alex's bedroom is already assembled according to the author's screenshot review; do not replace it with a new scene. This package supplements `Alex_Bedroom_Art_Design_Handoff.zip`, not a second copy of it.

## Read first
- `LEVEL4_DESIGN.md` — revised layout and gameplay direction, including the nighttime correction.
- `SCENE_AND_STATE_PLAN.md` — source-based dialogue, story staging and candidate flags; not executable dialogue graphs.
- `ASSET_EXTRACTION.md` — source mapping, priorities, state pairs, animation defects and normalizing guidance.
- `INTEGRATION_TESTS.md` — implementation order, engine capability checks and acceptance tests.
- `source_manifest.json` — original filenames, exact archive paths, dimensions, status and SHA-256 hashes.

Original source art is in `art/source/level4/`; broad earlier animation boards are in `reference_only/`. Preserve originals; normalized sprites go into the repo's existing sheets/atlases pipeline. The uploaded Alex reference is canonical; use existing live atlas for ordinary movement. The 20 source images are not 20 finished sprite atlases. Do not overwrite established IDs or duplicate items/characters; assign generic IDs to reusable objects and keep character-specific placement in level data.

## Priority decisions
- Night outside throughout this scene. Darcy's room is bright from indoor lights, not daylight. Her room is clean, but books are slightly messy.
- Main route: Alex's bedroom → hallway → Darcy's doorway → return to Alex's window → fire escape → scripted dumpster accident → skate toward Evan. No mandatory downstairs bar or hostile Crystal stealth encounter. Earlier generic kitchen stealth concept is superseded by the supplied novel excerpt.
- Father's photograph: optional hallway interaction, exact Alex line **“A photo of Dad. I... I wish I could remember him.”** No reveal of father's later identity; use the original approved hallway prop sheet's standalone portrait as default (other portraits are variants).
- Electronics repair/crafting and skateboard scoring/tricks are deferred. No supernatural abilities or new combat in Level 4. Grinds, destructible scenery, advanced ramp physics and sprite-assessment utility are backlog, not blockers.
- Use the latest repository camera and lighting implementation. Do not assume earlier gpt-pack schema has new fields. See `design/rules/camera-and-interior-scale.md`, `design/rules/room-lighting.md`, and `design/levels/level4_sneaking_out.md` (the last is an older draft; this handoff's novel-based sequence takes precedence).

## First delivery from Claude
Assemble Darcy's room, hallway and fire escape with the existing Alex bedroom and camera. Send screenshots with character scale and lights visible. Then implement scene and traversal in incremental passes. The precise alley arrangement and Evan meeting dialogue remain open for author review. Use placeholder poses and simple scripted transitions when custom sprites cannot be safely extracted. Do not silently replace canonical Alex art.

This handoff contains design documentation and original art, not a runnable level, new engine code, validated content JSON or a playtested build. The current live implementation must be inspected before integrating.
