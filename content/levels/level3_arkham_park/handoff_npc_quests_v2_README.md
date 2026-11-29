# Arkham Park — optional NPC quests (v2)

This supersedes any earlier NPC-only expansion. Merge into the live Arkham Park level, **do not overwrite Claude’s improved geometry, art or mechanics**. `content/` contains a complete updated snapshot of the last supplied Level 3 handoff (not the live engine), four NPC dialogue graphs, an additional diagnostic dialogue, and the three original story dialogues (sketch updated, Tim and flyer unchanged). `merge_reference.json` is a merge guide, not an engine schema.

## Integration
- Merrit in outskirts; Nessa, Mrs. Venn and Kit on boulevard (Kit near the tower). Coordinates are provisional and must be checked against live layout. NPCs can be stationary with idle and talk animations; optional walk cycles later.
- Technical Difficulties: Nessa accepts request, player approaches terminal in rear of boulevard, reports 31°C/synchronization failure for 8 Marks once. Wrong answers end dialogue and permit retry. Prefer explicit interact at terminal if available; supplied v1 uses proximity trigger.
- Last Mile: Kit gives sealed parcel once, Mrs. Venn accepts it, Kit pays 6 Marks once. Parcel must be protected from selling/discarding/consumption or provide recovery. Mrs. Venn prioritizes parcel over sketch if both available. Flyer dialogue can still lead to quest offer; accepted delivery remains accessible afterward.
- The Forgotten Towers: existing sketch interaction sets flag even if Venn has not been met; show sketch later for collectible, once. Journal UI is optional; use collectible item in base implementation. If sketch already consumed in existing saves, migrate the flag or make sketch point repeatable until flag set. No paid reward for this activity.
- Register 4 character IDs, 2 items and 8 quest flags. Use existing inventory and currency effects. Optional quest UI/notifications may be added, but no new engine effects are necessary for basic flows. If item effects are not supported for new item IDs, register these as normal quest collectibles first. Verify currency persistence and rewards across backtracking/reloads; use a single atomic reward transaction if engine supports it.
- Preserve main route, Tim commerce, medical flyer, no combat/powers, no forced sanity depletion. None of the side quests should block departure.

## Art
Four original sprite sheets included and labeled by character; see source_art_registry.json. Rows are idle/talk/walk/gestures. Do not directly import as fixed-size production frames: cut sprites individually, remove dark matte without destroying dark clothes, align feet and normalize to atlas. Use standing NPC height ~62–64 px, slightly shorter Venn. Keep 112×112 engine cells and baseline (56,108); mirror when facing left. Diagnostic terminal can be extracted from weathered Arkham or existing magitek kit; no new artwork for it supplied.

## QA
Test fresh and repeat NPC conversations, accepted/declined/retried diagnostic, wrong and correct answer, delivery before/after graffiti, delivery and sketch available simultaneously, early and late sketch, reward nonduplication, and main progression with zero side quests. Original dialogue drafts are adapted slightly for UI length and finite graph structure. Names/side quests and item IDs are provisional game content. No live engine playtest performed. See VALIDATION.txt for actual schema/registry results.
