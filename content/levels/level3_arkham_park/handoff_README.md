# Level 3: Arkham Park — Claude handoff

This is a content prototype for the existing 2.5D Shadows engine. Read before importing. It follows Level 2 Breakfast and leads toward the proposed Level 4 New Innsmouth Hospital. The original manuscript was not directly available; story beats follow the recovered outline and all dialogue is newly drafted/provisional. Verify Tim's exact dialogue, the flyer wording and chronology with the author.

## Import
- Copy the four JSON files in `content/` into the live project's corresponding level/dialogue folders. Use the live registry and current loaders; don't overwrite the existing game or atlas.
- Replace Level 2's temporary departure effect with `{"end_level":"level3_arkham_park"}`. Carry Evan's inventory, Marks, stats and progression forward; no initial balance or item reset is authored. Board, powers and attack disabled here; restore normal capability at the next level as appropriate.
- Register `level3_arkham_park`, the four level flags and all three dialogue IDs. Tim already exists in supplied registry but lacks finished art.
- The final exit references the proposed ID `level4_new_innsmouth`. Until that level exists, substitute the engine's completion screen or equivalent safe fallback; do not attempt to load a nonexistent file. Keep `l3_departed` for transition bookkeeping.
- Resolve `todo_` sprite IDs from the Haven construction kit or use temporary placeholders. No new image files are included in this package.

## Room sequence and visual composition
Use the same facade and terrain modules from Haven Construction Kit, but weathered, less saturated and less brightly lit. Keep streets quiet rather than devastated. Sparse ambient sound (wind, distant transit, occasional electrical hum). Cold daylight. Fog and skyline should recede behind the street; no opaque skyline layered over another opaque skyline. Use static tint/fog as an interim effect, not a Sanity hazard. Ground is still a 32 px tile system; art must match ~68 px Evan height, not the illustrative 112 px tile labels in source boards. All room dimensions in game pixels, floor band y=190–340. Preserve clear route through front half of floor. Non-solid wall props should be placed at back edge, not in the aisle.

| Room | Width | Construction guidance |
|---|---:|---|
| outskirts | 1280 | Reuse worn paving, tall repeating residential shells, sparse kiosks, empty planters and utility boxes. Far skyline subdued. |
| boulevard | 1440 | Crownlike towers in the distance, closed commercial bays, bench, tower entrance at x=1140; rear-floor sketch viewpoint at x=515–665. East exit locked until Tim conversation. |
| tower_lobby | 640 | Grey walls, old mailboxes, unlit lift display, stair door on right. |
| tim_apartment | 640 | Dimly lit apartment, worn sofa, cluttered table, window, Tim at x=480 y=270. No gratuitous horror or invented characterization. |
| flyer_lane | 800 | Sparse wall, layered black hooded figure graffiti and medical-study notice at x=460. Flyer should visibly cover the hand. |

## Art and asset work
Priority A: Tim idle/talk sprite (right-facing source; ~62–64 game px; author to confirm appearance); composite graffiti and readable flyer with close-up if needed; grey tower facade with single lit window; foggy distant skyline and non-colliding fog overlay. Priority B: worn pavement variations and dim lobby/apartment pieces, all reusable. Use existing kit for benches, planters, mailboxes/utility modules, storefronts, doors, walls, sofa and table where available; recolor/desaturate only as needed. `todo_` IDs in JSON are art requests, not assertions of actual frame IDs. For art import, segment individual components, trim backgrounds, normalize and register IDs; do not assume source sheet seams or grid sizes are correct. Use environment scale 0.5 as initial estimate, then calibrate visually.

## Mechanics and QA
- No encounter, health damage, forced Sanity loss, withdrawal mechanic or power unlock. Tim conversation is required, purchase optional; use registered ichor_vial and ichor_half IDs. Prices 20/12 Marks are provisional, borrowed from the supplied prologue dealer example. One purchase maximum in this scene to prevent accidental repeat charges. At 0 Marks, the decline option still allows completion. No reward for reading flyer; advertised compensation is narrative only, not a Marks conversion.
- Enter from diner; reach viewpoint optionally; enter tower via back edge door; find Tim; return outside; proceed east; read notice automatically; leave to hospital. Backtracking allowed. Test all exit spawns for immediate re-triggering, and test completing/closing dialogue (including cancel if supported). If the flyer dialogue can be interrupted, allow reopening until `l3_flyer_read` is set; current schema uses a once-only proximity trigger, so this is an engine integration requirement. Likewise make Tim's first conversation re-enterable until spoken flag is set. Test with balances 0, 12, 20 and >=32, verifying only a selected purchase deducts currency. Confirm scene completion when no purchase and when sketch was skipped.
- Provided validation report uses the original supplied pack; no live-engine playtest or actual current-project registry inspection. Validator warning is Tim's missing sprite. All other art placeholders and the future level transition still require implementation.
