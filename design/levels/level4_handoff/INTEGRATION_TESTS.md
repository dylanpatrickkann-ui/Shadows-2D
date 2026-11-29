# Claude integration order and acceptance tests

1. Inspect current repo and tracker. Pull existing bedroom implementation; use current camera/lighting and scene capabilities rather than stale pack. Save raw art, compare source hashes and register only extracted approved assets. Keep original Alex atlas untouched. Reference-only files should not enter generated engine build.
2. Assemble Darcy/hallway; screenshot comparison with Alex, night windows, same home, appropriate character/furniture scale, dark outside fill, independent lighting. Darcy is taller than Alex, wearing spring dress. Check movement and dialogue staging at doorway. Add optional father portrait interaction exact line; it must not gate progression or reveal later lore.
3. Connect rooms to existing bedroom. Implement dialogue/script using current engine, default canonical exchanges. Verify sequence order, hoodie/board states, optional exploration and no duplicate items. No forced Crystal encounter, no repair/crafting. A mock cutscene using standard poses is acceptable until normalized sprites reviewed.
4. Build short fire escape. Test window exit, ladder/drop with safe landing, then deterministic scripted dumpster sequence. If generalized ladders unavailable, stage descent with simple scripted motion/transition and document limitation. Align prop states and actor occlusion. Script recovery never leaves actor trapped; reenter/reload without repeating impact or locking input.
5. Integrate nighttime alley kit. Prototype board momentum/steering/ollie and height-based obstacle collision if current engine lacks these; verify controls first. Preserve floor-depth y vs z. Design low obstacles with visible lead-in and landing, bypass tall hazards. No score, combo or required grind. Collision recoverable; no arbitrary HP penalty. Save actual geometry and challenge layout for author review.
6. Implement quiet stop/look-back/resume, temporary meeting point until dialogue approved. Ensure all story paths advance. Run repository validator/regression suite with current schema generator and report changes/tests. No hand-edit of generated builds. Update tracker and provide screenshots/short capture of the room, exterior and traversal.

## Regression checklist
- Existing bedroom and earlier levels render/play unchanged except intentional night consistency. HUD independent of camera/light; interaction prompts aligned on resize.
- Night windows in Darcy room; bright interior remains physically separate from exterior light. No baked scene lighting or doubled furniture.
- Room transitions in both directions, collision depth, door/window state persistence, prompt placement, actor feet anchors.
- Story sequence: diagnosis → window/spray → Darcy → message → gear → hallway/second exchange → window exit → dumpster → skate → guilt → resume. No superpowers enabled, scoring, repair or unintended combat.
- Optional photo and barks don't softlock. Board already owned path works; hoodie already owned path works.
- Dumpster impact exactly once, state sync, recovery, re-entry and checkpoint reload (or safe checkpoint before/after); no input lock left behind. No duplicate actor/prop from composite frames.
- Low obstacles clearable with actual ollie; tall obstacles avoidable; adequate run-up/landing. No camera-dependent physics or invisible collision.
- After cutscene input restored; no repeat flags if player doubles back. Existing campaign state preserved.

Open decisions: final alley room geometry, exact obstacle heights and positions, camera lookahead, canonical meeting dialogue, final special sprite review and extraction, actual supported engine scene/ladder/state APIs. Do not claim art ready or regression passed until tested. Future sprite assessment tool should support frame selection, baseline alignment, palette/overlay comparison, alpha cleanup, animation playback and atlas export.
