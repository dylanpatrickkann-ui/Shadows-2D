# Book One — Environmental interactions and exploration

Approved December 6, 2026, with explicit Book One roster restriction. Design baseline, not runtime implementation. Companion to utilities-alpha.md, content-format.md, combat.md, book-one-status-effects.md and book-one-items-equipment.md.

## Scope and existing utilities
Book One exploration and puzzles focus exclusively on Evan, Alex and Sophetia. Evan and Alex retain Telekinesis and Telepathy; Sophetia retains Arcane. Preserve the existing approved utility mechanics and story gates in utilities-alpha.md. Telekinesis throws tagged props at authored/nearest targets; Telepathy uses the one-time timing minigame and its existing success/failure persistence; Arcane interprets inscriptions and uses the existing retryable glyph puzzle (Bind, Flow, Ward, Reveal starter vocabulary).

**Book Two onward only:** Emera's Repair, Gretta's Strength, Tulio's Charm, Veraken's Steal and Rose's Lockpick as playable utility mechanics. Retain existing code, data and non-canon practice fixtures for future use; do not require or expose these utilities during Book One gameplay. Narrative supporting-character actions may remain authored scenes, not playable utility puzzles. Audit any existing Book One mandatory routes that assume these utilities (including Rose lockpicking) and report conflicts for author-approved adaptation rather than silently removing story beats or creating softlocks.

## Universal interactions
- Containers (chests, cabinets, lockers, crates, barrels, bags): grant authored consumables, gear, valuables or quest items once; empty state persists.
- Loose pickups: collect eligible objects on tables, shelves or ground once.
- Readable objects: books, letters, newspapers, terminals, inscriptions, research documents; important discoveries may be recorded in journal.
- Switches/mechanisms: levers, buttons, panels, pressure plates, valves, machinery, doors, lifts and hazards; authored states and effects.
- Locked doors/containers: key, access pass, puzzle, available utility or quest condition; indicate obstacle type without necessarily revealing solution.
- Breakable objects: designated crates, barriers and fragile walls may be destroyed by attacks; can contain loot or conceal passages.
- Examination points: optional lore and character-specific comments, no reward required.

## Character-specific extensions
- Telekinesis (both warlocks): remotely pull levers, retrieve inaccessible objects, move obstructions, reposition crates, activate pressure plates. Only designated targets and authored permitted movements; no unrestricted physics simulation. Preserve existing combat throw behavior.
- Evan Sketch: authored temporary platforms and bridges, structural supports and objects (e.g. handles, missing components). Use existing drawing animation and graphite/pencil-sketch visual language. No manual drawing interface. Story-required creation solutions must be available independently of optional Art investment.
- Alex Shadow Step: authored bypasses through gaps, damaged barriers and otherwise inaccessible routes; preserve existing valid landing, collision and locked-door restrictions except explicit safe authored bypasses. Time Stop can halt eligible moving hazards and mechanisms for timing puzzles. Respect current story unlocks and freeze-clock rules; no unrestricted teleport or room rewind.
- Evan Precognition: faint sketch previews of imminent floor collapse, trap activation, falling objects or security patrol movement; may reveal danger without solving puzzle. Preserve combat Precognition.
- Sophetia Arcane: identify magical traps, concealed inscriptions, enchanted objects, active wards and unfamiliar magical machinery; disable/alter eligible mechanisms via existing glyph puzzle. Use authored clues and effects.

## Hazards
Use existing status framework and readable visual/audio warnings. Authored damage, timing, susceptibility and counterplay per hazard.
- Fire/steam vents: damage and Burning.
- Electrical machinery: damage and Electrified.
- Toxic pools/gas: Poisoned.
- Collapsing structures: physical damage and stagger.
- Magical traps: Hexed, Slowed, Rooted or Mana Burn as appropriate.
- Chain wards: Bound and possible direct damage to warlocks.
- Mist concentrations: Dread, Reality Fracture or direct Sanity loss.
Most hazards avoidable by observation, timing or available utility. Respect character resource eligibility and existing resistance rules.

## Secrets, persistence and accessibility
Hidden passages, breakable walls, concealed doors, elevated platforms, treasure rooms, optional puzzle chambers and supernatural perception discoveries. Rewards may be gear, signature upgrades, valuables, consumables, lore or optional encounters. Character-specific secrets permitted.
- Mandatory progression cannot depend on optional Arts, unavailable characters or Book Two utilities. Do not hide essential progression rewards in missable secrets; previous campaign areas become inaccessible after departure.
- Collected items, empty containers, destroyed barriers and solved puzzles persist. Temporary constructs may expire without undoing permanent puzzle completion. Provide reset paths for movable-object puzzles to prevent softlocks.
- Save/checkpoint integration must avoid duplicate grants or inconsistent flags. Keep ordinary route isolation and existing condition/effect contracts.
- Character-specific commentary: brief optional lines triggered by entry, examination or discoveries; avoid repeated chatter. Example dialogue in discussion was illustrative, not approved script. Author actual lines per level.
- Mix combat, traversal, environmental storytelling, optional rewards and quiet rooms. No puzzle or encounter quota.

## Related playtest draft (December 8)
See [Exploration, discovery and navigation](book-one-exploration-rewards.md) for provisional discovery rewards, hub-by-hub placement candidates, map visibility, region lifecycle and QA. Existing approved interaction and story-gate rules above take precedence.

## Handoff
Inspect existing handlers and schemas first. Reuse stable IDs, authored conditions/effects, utility dispatch, existing interaction controls, art, and status definitions. Extend data-driven primitives and validate references rather than create custom scripts for every puzzle. Test owner/story gates, reach/landing, reset and persistence, one-time rewards, hazard warnings and status application, keyboard/controller/touch, and all mandatory paths with only the three Book One leads. Keep Book Two utility code dormant in Book One and maintain practice-room tests. Exact level placement, quest integration, numerical tuning, final interaction controls where ambiguous and any existing-content conflict resolution remain open. No engine changes or artwork generated by this design commit.
