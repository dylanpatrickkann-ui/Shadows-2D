# Approved illustrated Emera

The author approved all four source boards on December 3, 2026 with “Approved.” The new Evan supplies the shared detail standard; Emera’s earlier approved sheet supplies her identity and outfit. Raw candidate filenames are retained as immutable source archives.

Status: frame artwork approved, extraction complete, uploaded for integration. The active prototype atlas, metadata and actor mappings are unchanged.

## Files and coverage

| Deliverable | Canonical path |
| --- | --- |
| Four original boards | `art/source/emera_illustrated_2026-12-03/` |
| Source hashes, crops, approval and normalization | `art/requests/emera_illustrated_candidate.json` |
| Original generation prompts | `art/requests/emera_illustrated_prompts.json` |
| Actor package and metadata | `art/sheets/haven_illustrated/emera/package.json`, `atlas.png`, `atlas.json` |
| Per-frame source and registration | `art/sheets/haven_illustrated/emera/frames.json` |
| Independent props | `art/sheets/haven_illustrated/emera/props.json`, `props/` |
| Scale comparisons | `art/sheets/haven_illustrated/emera/detail_comparison.png`, `repair_comparison.png` |
| Motion proof and structural checks | `art/sheets/haven_illustrated/emera/motion.gif`, `checks.json` |
| Reproducible builder | `tools/build_emera_illustrated.py` |

There are 52 unique source actor poses mapped to 62 atlas slots and four independent prop states. All 43 existing Emera keys are retained in their original order: idle 7, walk 8, run 8, jump 4, land 2, talk 6, crouch_work 5, hurt 2 and interact 1. Additional keys are repair 6, crouch_hold 1, deploy 6 and rifle aim/fire/recoil/recover 6.

The seven idle keys reuse four source poses as `[0, 0, 1, 2, 2, 3, 3]`; six talk keys use `[0, 0, 1, 2, 2, 3]`. Existing `crouch_work0..4` aliases use `repair0..4`. Aliases are recorded per frame; they are not additional drawings.

## Scale and separation

Atlas cells are 448 pixels with density 4, equivalent to the existing logical 112-pixel cell. Feet are at native (224, 432), or logical (56, 108). Standing Emera remains 64 logical pixels tall beside the illustrated Evan at 68. Each source board uses a standing reference; crouched and tucked poses retain their shorter silhouette.

The first two work-board rows enlarged her anatomy. A shared 0.8 multiplier corrects repair0..5, crouch_hold and interact. Grounded work uses contact registration; standing and locomotion use hip registration. `frames.json` records the exact crop, scale, correction, anchor and atlas box for each slot. Raw PNGs remain unchanged; normalized outputs are resampled with soft alpha.

The toolbox pair shares a scale; the closed box is 44 logical pixels wide. Folded turret width is 30 and deployed turret height is 42. These are proposed display sizes, with no collision or placement changes. World props remain separate from the actor; rifle muzzle effects must also remain separate. New drawings do not add gameplay behavior or assign combat statistics.

## Integration work

1. Activate the new actor atlas, metadata and actor mappings together. Preserve the previous active atlas and source records for rollback.
2. Check density 4 and character mappings in the regular room renderer, matching the dedicated preview’s logical scale.
3. Review mirrored facing, movement cadence, jump/land transitions, tool hands, repair contact and deployment continuity in the mining-drone bay. Check the separately placed toolbox and turret for hand contact, foreground occlusion and collision alignment.
4. Decide which additional actions the existing gameplay actually uses; do not infer behavior from art availability. Check portraits and scene overrides for appearance consistency.
5. Rebuild the prototype and run the affected regression checks before marking this package integrated.

## Verification

Source hashes, all 43 required keys, 62 distinct metadata names, animation references, atlas bounds, transparent alpha and logical standing scale pass extraction checks. The scale comparison and normalized pose sheet were visually reviewed beside Evan. A separate GIF provides motion review. Content validation passes with existing warnings. Browser gameplay, mirrored-facing playback, scene hand/prop alignment and production activation remain pending.
