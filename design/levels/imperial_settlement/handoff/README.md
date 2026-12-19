# Imperial Settlement Environment Kit — Claude handoff

## Scope
21 source boards / 126 art groups (six per board). Twenty boards explicitly approved; the first rural homes sheet was followed by a request to start and continuation to the next sheet, but has no explicit approval. Included for review. No backgrounds, NPC art, or older wilderness/encampment packs are duplicated here. These are original generated PNGs, not pre-cut sprites. The accompanying art requests are post-generation manifests, not exact generation prompts.

## Integration direction
The user wants **pre-alpha playthroughs before location-specific art**. Use the new kit plus existing wilderness/encampment assets to block out Ostet, Calais, Ardenne and later Kantsville. Use temporary backgrounds and modular assets as needed; prioritize traversal, dialogue, progression and encounters. Bespoke painted backgrounds and custom props are deferred until the user identifies shortcomings in playable versions. Do not force every settlement into a generic modular composition.

## Processing instructions
1. Inspect current repo conventions and existing atlases/registry before making changes. Reuse existing matching assets; do not replace working art indiscriminately. Treat the supplied names as proposed stable IDs, reconcile with live registry and log mappings.
2. Source boards are roughly 3 columns × 2 rows, reading order left to right, top to bottom. **Not strict equal-size cells.** Some large silhouettes cross nominal column boundaries. Do not auto-cut fixed 512×512 cells. Manually confirm individual crop bounds, or use connected-component grouping with manual correction for composite/disconnected objects. Preserve intended clusters (market goods, furniture with clutter, etc.). The second damage sheet has different dimensions.
3. Remove magenta into alpha, including negative spaces (wheel spokes, open archways, gaps between rails). Sample background pixels and use conservative color-key tolerance; inspect edges and remove magenta fringe without destroying purple flowers, fabric, glass, crystals or antialiased detail. Do not globally erase all purple hues. Keep transparent padding and use the current atlas extrusion/padding rules.
4. Establish physical scale against the current high-detail Evan sprite and live game units; source image sizes are not world sizes. The provided older art spec says environment props are drawn at about 2× game scale, but current runtime conventions take precedence. Avoid blindly resizing every crop to one dimension. Match open/closed door and shutter anchors. Set logical ground-contact pivots and collision footprints, not silhouette-sized collision. Wall-mounted signs, windows, shelves and awnings need appropriate elevation anchors; use engine z/depth conventions. Existing floor plane uses feet positions, x horizontal, y depth, z height; verify live scale.
5. Preserve crisp linework; use the current renderer's intended filtering and alpha conventions. Keep full resolution masters external or in the source-art staging location as appropriate. Generate optimized runtime assets and atlas metadata via existing pipeline. Do not commit duplicate raw source boards to runtime bundles. Do not delete old source art or rewrite Git history as part of this handoff.
6. Baked light, water, fire and cloth are static. Do not invent animation frames or gameplay behaviors. Add optional separate FX only later when justified. Some assets with overlapping pieces must remain grouped. Damaged variants are not guaranteed exact replacements. Verify heraldry before assigning canon factions; fleur-de-lis and eagle motifs appear in this art and are not independently confirmed as canon.
7. Run existing image/atlas/registry validators and a representative in-engine test scene. Test feet-scale, occlusion, depth sorting, transparency, door-state alignment, memory and loading. Verify that old wilderness and camp assets still work. Report actual imported IDs, skipped duplicates, any source defects and validation results. Do not claim completion without tests.

## Package layout
- `boards/`: original PNGs, renamed for clarity, no resampling.
- `boards/*.artreq.json`: matching schema-valid post-generation descriptions with six ordered prop groups and sheet-specific notes. Fixed grid intentionally omitted: these are irregular boards.
- `manifest.json`: source filenames, dimensions, checksums, art-request paths and ordered asset IDs.
- `README.md`: this handoff.

## Definition of done for this pass
Assets available to pre-alpha level authors; no requirement to finish bespoke settlement art. Keep unresolved or ambiguous art flagged. Return a concise integration report. The source package has not itself been sliced, atlas-packed, committed or engine-tested.
