# City of Shadows 2.5D — Alex bedroom asset correction

**Handoff:** Claude / engine integration · 17 December 2026

## Goal
Fix the clothing discontinuity in Alex's bedroom sequence while preserving the high-resolution tank-top atlas and existing working animations. These five approved source sheets also support Alex's tank-top outfit in Book Two. Do not regenerate the entire atlas, change painted backgrounds, or address the ladder descent in this task.

## Package contents
All five new source sheets are 1536 × 1024, nominal 3 columns × 2 rows (512 × 512 source cells), read left to right, top to bottom. The reference atlas is 3584 × 5376 RGBA, 8 columns × 12 rows, 448 × 448 cells. The reference is not a replacement file; compare against the current repository version before changing anything.

| File | Approved content | Source format |
|---|---|---|
| `sheets/A_seated_dialogue.png` | Seated reflection and dialogue, feet down | RGB, black background |
| `sheets/B_drink_and_gesture.png` | Beer interaction with corrected third frame | RGB, baked checkerboard |
| `sheets/C_put_on_hoodie.png` | Tank top to charcoal hoodie, hood down at end | RGBA; inspect alpha |
| `sheets/D_sword_bodyspray.png` | Applying body spray; can stays in foreground hand | RGB, baked checkerboard |
| `sheets/E_generic_seated_interaction.png` | Cross-legged object interaction, no embedded prop | RGBA; inspect alpha |
| `reference/alex_tank_top_atlas.png` | Original atlas showing clothing mismatch | RGBA |

The rejected low-resolution full-atlas redraw, earlier drinking attempts, and the radio-in-lap sheet are intentionally excluded. These are approved source illustrations, not pre-sliced or tested runtime assets.

## Frame intent (1–6, reading order)

| Sheet | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| A | Seated neutral | Looks down | Open-hand dialogue | Thoughtful chin gesture | Face in hands | Seated neutral recovery |
| B | Bottle at chest | Raises bottle | Drinks with tattooed foreground hand | Bottle back at chest | Free-hand dialogue | Bottle lowered |
| C | Holds hoodie | Inserts arms | Pulls over head | Pulls garment down | Adjusts hem | Fully dressed, hood down |
| D | Can near hip | Raises can | Upper torso spray | Lower torso spray | Stops spray | Lowers can |
| E | Cross-legged idle | Reaches forward | Fine manipulation | Leans in to inspect | Adjusts again | Cross-legged idle |

These are semantic pose labels, not asserted existing engine animation IDs. A and E are different sitting styles, not interchangeable frame by frame. B includes a dialogue pose; do not blindly loop all six frames as one drinking animation.

## Implementation order
1. Locate bedroom level, dialogue/event triggers, animation registry and current atlas metadata using targeted searches. Inspect actual frame IDs, animation durations, prop placements, outfit state and anchors. Record baseline. The original image visibly changes to a dark short-sleeved shirt around row 9, column 2 (one-based); do not assume all later cells are wrong because the final hoodie is intentional. Confirm all affected mappings against the registry. Five sheets contain 30 poses; this is not a one-to-one replacement for the original atlas's lower cells.
2. Process source art nondestructively. For RGB sheets, create true alpha masks (black or checkerboard as appropriate); never use a blanket color key that removes black linework, pale clothing or spray. C and E already have alpha channels, but inspect for residual background, faint halos or partial opacity. Preserve spray mist via clean alpha or a separate effect if needed. Review edges on light and dark backgrounds. Keep original source PNGs unchanged.
3. Slice using the 3×2 grid as a starting guide, checking each silhouette for clipping. Determine a consistent character scale from the original atlas's visible standing body height, not from the cell dimensions alone. Match foot anchors and seated hip/seat anchors; preserve natural motion and avoid per-frame autoscaling. A/E require separate seated baselines. C needs overhead clearance without shrinking the character. Match orientation, lighting and proportions at gameplay scale; B/C/D are somewhat cleaner illustration style than A/E and the original atlas. Do not aggressively filter the linework. The 448 × 448 runtime cell is a layout constraint, not a guarantee of 448 pixels of visible character detail.
4. Replace only confirmed wrong-outfit frames by semantic purpose. Preserve unaffected atlas pixels, existing identifiers, atlas coordinates and metadata where possible. If new actions need additional cells, use a separate compatible atlas or explicitly update the relevant mappings, rather than overwrite unrelated frames. Preserve all existing walk/run/jump/skate/cast/combat frames and existing default hoodie assets. Report any old black-shirt frames with no matching approved replacement rather than silently substituting incompatible poses.
5. Bind bedroom interactions. Start Alex in his tank top; keep outfit consistent through seated, radio, beer and bodyspray interactions until the hoodie sequence completes. At completion, switch once to the existing hoodie outfit/state and use the proper idle/movement set. Do not reset wardrobe on dialogue completion, animation interruption or room reload. Use the existing scene order and triggers unless a change is necessary; don't invent new story beats. Ensure bottle/can do not duplicate any independently rendered props, and restore empty-handed idle appropriately after the action. Use E with the existing room radio sprite: adjust interaction anchor and layering so his hands meet its controls; don't add a second radio. If cross-legged posture does not fit the radio's current location, report it and propose a placement/pose fix rather than force an incompatible animation. Reuse the contextual animation for other suitable props.
6. Retain tank-top animations as an outfit-specific reusable set for Book Two; do not make the bedroom itself a dependency. Follow existing project naming and content pipeline conventions. If registry/schema changes are needed, update corresponding generated metadata/validation as applicable.

## Acceptance checklist
- [ ] Original atlas dimensions and unaffected cells remain unchanged (pixel comparison for unchanged regions where feasible).
- [ ] No visible black short-sleeved shirt before dressing; hoodie appears only at the intended transition.
- [ ] Beer remains in the tattooed foreground hand, particularly the corrected drinking pose (B3); spray can stays in the same hand.
- [ ] No baked background, fringe, checkerboard, clipped sprites, or prop duplication; spray remains readable.
- [ ] No unwanted scale/anchor jitter; existing room perspective, depth sorting and radio hand alignment look correct.
- [ ] All interactions can finish and recover to appropriate idle; outfit survives normal dialogue/event transitions and supported reload/checkpoint flows.
- [ ] Existing movement, combat, casting and skating animations still work, and default hoodie art is unchanged.
- [ ] Run applicable project validators and smoke-test the bedroom in-engine. Report untested behavior explicitly.
- [ ] Ladder descent/alley transition remains out of scope; do not alter it in this commit.

## Delivery
Make one focused commit for the bedroom clothing and interaction correction (or tightly scoped processing/integration commits if needed). Report changed files, frame/animation mapping, any added IDs, validation results, remaining artwork gaps, and any unresolved visual mismatch. Keep the report concise and avoid dumping large logs or image payloads. Do not commit duplicate raw sheets unless the repository's source-art policy requires it. No unrelated cleanup or source deletion.
