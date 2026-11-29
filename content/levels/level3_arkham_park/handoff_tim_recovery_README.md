# Tim — recovered Arkham Park files

The dialogue is an exact copy of `content/l3_tim.dialogue.json` from the original Level 3 and the NPC Quests v2 archives; both copies are byte-identical. The full level snapshot comes from v2 and is provided as reference only; do not overwrite live level improvements. `tim_placement.reference.json` extracts the relevant apartment, lobby and progression exit for targeted merging; it is not an engine content schema.

- NPC instance: `tim_dealer`, character: `tim`, room: `tim_apartment`, x=480 y=270, faces left, idle animation, dialogue `l3_tim`. Adjust against live geometry if needed.
- First dialogue sets `l3_tim_spoken`, unlocking the boulevard east exit. Buying ichor is optional; 20 Marks for `ichor_vial`, 12 for `ichor_half`, with one purchase guarded by `l3_ichor_bought`. Prices and dialogue are provisional.
- Included art: source sheets for worn apartment furnishings, walls, windows, doors and tower exterior. Crop and normalize as needed.
- No dedicated Tim sprite exists in the two recovered archives or as a named source sheet in the accessible files. The original handoff explicitly flags this missing asset. Use an existing live Tim sprite if available, or register a temporary sprite under `tim` while requesting new art. Do not use one of the four unrelated quest NPCs as canonical Tim.

If Tim is invisible, check the live character registry and atlas mapping for `tim`, confirm `idle` exists and that the NPC instance is in the active room. Ensure dialogue interaction still functions. No live engine inspection or test was performed.
