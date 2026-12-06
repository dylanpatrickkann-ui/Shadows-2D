# City of Shadows — series bestiary handoff

**Status:** User-approved design roster, 6 December 2026. This is a design and production reference for the 2.5D action RPG, not a mandate to implement the entire series immediately. Includes ordinary enemies, elite archetypes, neutral wildlife, companions and environmental manifestations; a few previously discussed boss-capable categories are retained as references only.

## Read order
1. `BESTIARY.md`: authoritative design rules, lore constraints, roster and production notes.
2. `enemy_catalog.json`: same catalog in machine-readable form for planning, searching and deduplicating. This is a handoff format, NOT an existing engine schema. Do not load directly as a runtime registry.

## Instructions for Claude
Audit the current main branch's enemy registry, AI modules, encounter data and art atlases against this catalog. Map existing enemy IDs first; do not rename or replace existing working content without need. Produce a phased implementation/asset backlog, beginning with enemies required in the Haven vertical slice and Book One. Reuse existing behavior modules, sprites, effects and encounter systems. Record missing capabilities and proposed engine changes explicitly. Do not implement all future-book enemies or reveal late-story content in early levels. Combat tuning belongs to the engineer; do not interpret descriptive roles as fixed numerical stats.

The attached project pack is a November 27 snapshot; its confirmed registered enemy is `construct_drone`. Later discussions refer to drone swarm, gunner, street thug, dock security and foreman prototype, but this handoff does not verify the live repository, art assets or the relationship between the dock Guardian and foreman boss. Reconcile those against main. Preserve current high-resolution asset workflow and use the approved upgraded Evan sheet as the style reference, not the older art pack's pixel dimensions as a mandatory target.

No game files, registry or repo have been changed by this handoff. No new art has been generated. Items are not included because the current approval round concerned the bestiary, not final item mechanics.
