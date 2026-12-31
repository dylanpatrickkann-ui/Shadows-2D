# Act II / A11 Imperial irregulars — approved artwork handoff

Author approved all 38 boards and two standalone replacement sprites on 2026-12-31. Source approval only: not yet extracted, registered, staged, tested or approved in the engine. The archive contains the exact original PNG bytes, renamed by sheet ID. The rejected BRIGAND-08-F10 attempt and opaque HIGHWAYMAN-03 first draft are deliberately excluded. All image cells are counted as source poses, not unique animation states.

## Contents
- BANDIT-01–06: club bandit A (66 pose cells)
- BANDIT-07–12: short-sword bandit B (66)
- BRIGAND-01–08: axe/mail brigand (84), plus BRIGAND-08-F10 corrected standalone sprite
- HIGHWAYMAN-01–07: dagger skirmisher (72)
- POACHER-01–08, including 03A/B/C: woodland bow/knife user (84), plus POACHER-08-F11 corrected standalone sprite
- A11-PROPS-01: 12 isolated objects

Totals: 38 multi-cell boards + 2 standalone corrections = 40 PNG files. 372 character pose cells on sheets plus 2 replacement source images (374 raw character images); the originals they replace are not usable duplicates. 12 prop cells.

## Author-approved constraints
- Preserve approved Evan illustration benchmark, original character identities, full-body sprites and right-facing 2.5D conventions. Do not regenerate approved art. Original sources must remain byte-identical.
- Use existing repo enemy IDs: bandit (two visual variants), brigand, highwayman, poacher. No new enemy types, stats, powers, encounter beats, dialogue, quest changes or new loot rules from this package.
- A11 must cover the seven bandits at Alainne A1/Chapter Eleven Devour gate, E1 drone recovery, and other existing Act II irregular encounters (A2, A5, S1 etc.). Preserve the scripted encounter and story-gated Devour outcome. Brigand scripted punch is cinematic-only; the ordinary combat AI stays unchanged. Surrender poses are available for other encounter contexts but do not alter the scripted A1 resolution.
- Reuse common human animation interfaces; map the two bandit appearances to the same moves and behavior under their respective weapon drawings. Reuse appropriate sprites for existing mercenaries, looters, hunters where authorized; no new quests.
- The archery sheets connect in order: POACHER-03C (retrieve and nock), 03B (draw/aim/release/recovery). Use variable timing for aimed/hasty shot, with projectile as separate A11-PROPS-01 arrow. 03A is context idle/equipment handling. Trap placement body poses are in 06; actual optional trap representation is not supplied (use approved procedural/shared representation or leave deferred; do not invent mechanics).
- Props are separate cutouts, not automatically new inventory or drops. Scale relative to player and weapons; obtain author approval for uncertain sizes. Optional reuses for Total War: Shadows must use the original art independent of engine runtime.

## Extraction and quality notes
1. SHAs in SHA256SUMS.txt validate originals; manifest.csv records grid, ordering and exceptions. Some grids are irregular in framing: locate silhouettes rather than slicing rigidly if a weapon crosses the nominal grid. Use the existing board-atlas pipeline and repo conventions. Preserve PNG alpha, remove stray alpha fringe in processed atlases only, not original files. Some previews display colorful RGB in nearly transparent pixels; validate composited output, do not automatically confuse it with art. Fine bowstrings may require conservative masking.
2. BRIGAND-08 frame 10 (row 3 col 2): use the standalone replacement BRIGAND-08-F10 exclusively. The original F10 swaps weapon hands. Size/anchor the replacement to the others. The replacement is larger and needs downscaling.
3. POACHER-08 frame 11 (row 3 col 3): use standalone replacement POACHER-08-F11 exclusively; original has an extra hand. Scale and anchor replacement before staging.
4. HIGHWAYMAN-03: the included corrected transparent version is the approved source; discard the earlier opaque preview.
5. POACHER-04 bottom row middle frames (F9–F11) change bow hands. Do not sequence them as one consistent motion. Prefer F7, F8 and F12, or report gaps for review if additional consistent hurt/stagger poses are mandatory. POACHER-01 mixed-hand turnaround gestures are design references, not a continuous animation.
6. Check top-edge axe windup BRIGAND-04 and final prone BANDIT-05 for clipping; use unaffected alternatives if needed and report exclusions. Verify walking/running alternating feet, grounded pivot, held weapon continuity and no jitter; choose only useful frames from redundant source poses. Preserve scale, establish consistent foot/root anchors, camera orientation, held-item anchors where needed, and no unexpected changes to character costume. Do not silently approve corrected processing before author review.
7. Grounded weapons in surrendered/defeated poses may be separate components; use only one visible prop per actor. In A11-PROPS-01 the projectile and loot item sizes are not normalized yet.
8. The sheet manifest describes intended content and approximate frame counts, not a guarantee each frame passes engine review.

## Claude integration handoff
1. Pull the current main branch and read AGENTS.md, CURRENT_ART_OBJECTIVES.md, INTEGRATION_QUEUE.md, existing A11 entry in design/bestiary/art_packages.csv, ATTACK_ANIMATION_REVIEW_2026-12-26.md and current Act II plans/registries. Follow repo conventions and reuse the prior CASE_DRONES_ART_INTEGRATION.md process.
2. Import unchanged originals under a dated source folder, along with manifest and checksums. Produce runtime atlases with source provenance, per-frame approved selections and correct scales/pivots.
3. Replace existing code-drawn A11 placeholders in existing Act II encounters. Respect existing IDs and visual variants. Preserve all current combat logic, story/quest state and source text. Use engine effects for swings, arrow flight and magick; no extra generated effects. The author must still review in-engine.
4. Capture previews of A1 seven-bandit scene, E1 drone recovery and at least one additional region, plus movement and damage states; check that actor scale, draw order, weapon anchors and animations read cleanly. Run repository-appropriate validations, layout/registry checks, Godot tests and regression/performance checks. Check existing memory budget (do not load all atlases unnecessarily). Record test outcomes and limitations.
5. Update CURRENT_ART_OBJECTIVES.md, design/bestiary/art_packages.csv, integration record and art registry with actual state: approved source → processed → integrated → tested → pending author in-engine review. Do not claim DONE until author reviews. Report any uncovered animation or prop gap instead of regenerating or inventing.
6. Stop and show the user review frames and unresolved questions; follow the project's normal branch/PR review workflow.
