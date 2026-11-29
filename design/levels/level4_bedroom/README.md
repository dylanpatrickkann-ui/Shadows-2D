# Shadows 2D — Alex's bedroom | Art & design handoff

Level 4A: Sneaking Out. Four completed art batches; six original PNGs, preserved byte-for-byte under `art/source/alex_bedroom/`. This is a design/source-art delivery, not a playable level or finished atlas.

## Read in this order
1. `BEDROOM_DESIGN.md`: room, logical scale, placement, lighting and composition.
2. `SCENE_AND_STATES.md`: novel-based scene flow, interactions, dialogue and proposed flags.
3. `ASSET_EXTRACTION.md`: source maps, crops/normalization approach, IDs and intended sizes.
4. `MASTER_LIBRARY.md`: reusable assets, inventory icons and Emera crafting candidates.
5. `source_manifest.json`: actual source dimensions, names and SHA-256 checksums.

## Non-negotiable decisions
- Use the **messy bed, top left of Batch 2**, for Alex. Keep the made bed for other rooms, potentially Darcy's.
- Compact residential scale; use the new camera, not an enormous room or oversized furniture. Alex is about 66 logical px tall. World geometry stays independent of zoom.
- Salvaged desk lamp is the sole active light at the start; dim cool ambient for readability. Do not bake sunlight or room-wide illumination into world assets. Use the reusable lighting system.
- Disassembled Bayze stereo, not the intact one. Inspect and diagnose only; repair/crafting gameplay for Alex deferred. Keep original detailed electronics for close-up art and icon reuse.
- Save skateboard scoring for later. No points/combo requirement. No supernatural abilities in this level.
- Novel scene is the basis: Darcy interrupts, Evan messages, Alex asks Darcy to cover, then leaves via his bedroom window/fire escape rather than a mandatory kitchen stealth puzzle.
- All six images are source art. Labels, panels, scene previews, fake scale legends and sample icon borders are not game sprites. Extract actual assets, do not use a whole board as a background. Art library availability does not imply ownership or item mechanics.

## Claude integration request
Read the current repository rules and inspect current camera/lighting implementations before changing data. The design repo already contains `design/levels/level4_sneaking_out.md`, `design/rules/camera-and-interior-scale.md`, `design/rules/room-lighting.md`, and `art/requests/alex_bedroom_batch1.md`. Treat this handoff as the more recent bedroom-specific design (not a blanket replacement for the earlier documents). Preserve existing engine changes. Store raw files unchanged; normalize/crop into the existing art pipeline. Reuse existing IDs for board, hoodie, phone/tablet, cigarettes, ichor and other items if present. Proposed asset IDs/flags are candidates, not registered facts. Update source registry/tracker/schema tooling as appropriate, then regenerate derived build files using repository commands. Do not overwrite generated files manually.

Suggested order: (1) extract shell and build compact empty room; (2) test camera and doorway/window; (3) add furniture, scale against character; (4) dress desk with electronics and neutralize baked lighting; (5) add selective personal props; (6) hook up light/state interactions; (7) integrate scripted bedroom sequence and hallway/escape transition; (8) register reusable art/icon candidates and test. Provide a screenshot with Alex next to the desk/bed at actual zoom, lamp on and off, before proceeding with further polish.

## Acceptance checks
- Bedroom looks like a single modest bedroom and is fully navigable with current collision/interaction rules. Scale remains plausible at different camera zooms.
- Door, window, chair/hoodie and board states update without positional jumps. No magenta fringes, embedded text or board borders. Ground sprites sorted by feet/base; tabletop props follow desk anchors.
- Lamp warms nearby Alex and props, ambient keeps room dim, HUD unaffected. Opening window may admit subtle exterior light only as a later approved enhancement.
- Scene advances without repair minigame or time-critical cleanup. Returning/reloading cannot duplicate equipment or retrigger completed scripted beats.
- Existing levels unaffected; validator and regression suite pass once Claude integrates current schema.

## Known limitations
No actual crop/alpha extraction, atlas packing, engine JSON, or playtesting was performed in this handoff. Boards are irregular and some are labeled/dark-backed; crop manually or semi-automatically, not with a false fixed grid. Generated images contain mismatched perspective, relative scales and baked highlights. Correct using measured logical sizes, preserve originals, and review in-engine. Batch 3/4 scale legends are illustrative, not trustworthy pixel measurements (especially skateboard and tiny components). New Darcy/Crystal character art, Alex special animations, exterior fire escape/dumpster and alley assets are not part of these four batches. Use existing sprites or placeholders pending later art. No actual item recipes, stats or prices are set. Current camera/lighting runtime support has not been independently verified here.
