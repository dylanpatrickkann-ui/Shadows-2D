# Book One — Checkpoints, rest and defeat

Author decisions, December 6, 2026. Design only; engine and art implementation pending.

## Checkpoints and rest
- Checkpoints exist only at major areas and hubs. Do not automatically create a checkpoint at every room, encounter or minor transition.
- Resting is available only at major hubs or on authored changes of day. No unrestricted field resting.
- The precise checkpoint locations, rest resource effects, manual save behavior and day-change triggers will be specified during campaign/level design. Ordinary out-of-combat regeneration and existing consumable recovery are separate from resting.

## Defeat and retry
- Death/knockout penalty is simply reloading the dungeon or area. No additional punitive mechanic, such as currency loss, equipment loss, XP penalty or corpse retrieval.
- Implementation interpretation: retry restores a consistent area-entry checkpoint snapshot, rolling back inventory changes, loot claims, enemy defeats, puzzle state and other local progress together, rather than permitting duplicated rewards or losing spent resources independently. Confirm exact scope at area boundaries and preserve progress from previously completed areas and other isolated campaign routes.
- Scripted narrative defeats (e.g. Rainoc at Kantsville) retain authored outcomes and must not invoke ordinary game-over logic.
- Ordinary enemies stay defeated throughout a visit to a dungeon or area, including movement between its rooms. Leaving the area and subsequently returning respawns ordinary enemies. Area boundaries, not room boundaries, control the reset. Permanent story/boss completion and one-time rewards remain governed by their authored flags.
- No difficulty options for now. Book One uses a single authored balance baseline; difficulty selection and scaling modes are deferred.

## Character-specific game-over/continue presentation
### Evan
Evan falls into a blank canvas. Random objects sketch themselves into existence and erase themselves around him. Continue action label: **Attempt another sketch**.

### Alex
Alex collapses into a void filled with eyes, teeth and broken clocks. Continue action label: **Rewind**.

Both actions invoke the same area retry mechanic; their differences are thematic presentation, not additional powers, costs or narrative consequences. Use established character art and each character's visual vocabulary. Scene animation, layout, music/audio, exact object pool and other menu actions remain to be designed. No new illustration or animation is included in this commit.

### Sophetia
Approved: Sophetia kneels in infinite darkness, surrounded by extinguished candles and suspended golden runes. Continue action: **Rekindle the light**; a single candle reignites when selected. Audio production is deferred until beta.

## Integration
Review existing automatic checkpoint calls and old knockout behavior documented in combat.md. Replace conflicting behavior through the established checkpoint/area system, preserving scripted progression and save compatibility. Test major-area/hub checkpoint placement, no accidental minor checkpoints, resting availability, retry integrity and no reward duplication, correct controlled-character game-over presentation, and scripted loss exceptions. Test intra-area revisits versus exit/re-entry and preserve the visit's defeated-enemy state on save/load. No difficulty selection. Exact hub placement and area boundaries remain open.
