# Hospital study intake: approved art handoff

Implement these five approved hospital interiors in **Level 5: The Study**. This is an art and scene-composition handoff, not a replacement level or a completed engine implementation. No engine changes have been made by this package.

Repository: dylanpatrickkann-ui/Shadows-2D. Source snapshot: `8971099e98d86289366783abe25650e64e90aa91`. Reconcile with current main before editing; preserve newer work.

## Files and authority

| Room id | Production background | Placement reference |
| --- | --- | --- |
| research_lobby | backgrounds/research_lobby.png | approved_mockups/research_lobby.png |
| interview_room | backgrounds/interview_room.png | approved_mockups/interview_room.png |
| research_lounge | backgrounds/research_lounge.png | approved_mockups/research_lounge.png |
| testing_wing | backgrounds/testing_wing.png | approved_mockups/testing_wing.png |
| group_testing | backgrounds/group_testing.png | approved_mockups/group_testing.png |

Use clean backgrounds for implementation. Populated images are generated composition references based on the existing atlas frames, **not pixel-exact sprite composites and not production backgrounds**. Use the actual repository sprites and complete existing animations. `reference/sprites/` contains exact extracted still frames to identify the assets; do not replace animation sets with these stills.

`reference/current_rooms/` contains read-only Level 5 room snapshots for comparison, not files to overwrite newer masters with. `guides/` contains approximate normalized visual bounds and suggested thin collision footprints. These are planning data, not valid `shadows2d.level/1` additions; calibrate in the renderer and author supported engine fields. `manifest.json` records image sizes and source hashes.

## Architectural protocol

Use the approved painted image for permanent scenery; add invisible gameplay geometry and separate sprites, pickups, moving objects, interactive state variants, and necessary foreground occlusion layers. Preserve lightly reduced visual detail and nearest-neighbor sprite rendering. Keep the original PNG masters untouched. Derive runtime images separately; avoid repeated resampling.

Preserve the current story, dialogue, flags, inventory, ability restrictions, checkpoint behavior, room ids and progression. No new consumables, combat, withdrawal mechanic, rewards or minigames. Do not alter Level 6 merely because it shares reception geometry; inspect any shared renderer/data dependencies and keep its existing flow working.

## Integration order

1. Inspect current repository instructions and current engine. Author in master content and `engine/prototype/index.code.html`; never patch generated `index.html` alone.
2. Register background image assets in the real build pipeline. Existing schema/build may require a supported image-layer extension. Make the smallest coherent change, including schema and bundling support if needed. Do not silently leave runtime dependent on paths missing from the single-file build.
3. Implement one painted room background with correct draw order, then apply the same mechanism to the other rooms. Disable redundant legacy wall/floor/decor rendering only for converted rooms.
4. Preserve scene geometry where possible. The art has different aspect ratios and floor proportions from old camera bounds. Define one authoritative image-to-world transform per room, render without stretching, and calibrate camera/room dimensions. Do not stretch images to old bounds or leave interactions at old unaligned positions. If geometry changes, consistently remap spawns, props, NPC feet, exits, triggers, movement limits and scripted placements.
5. Avoid double furniture: remove or hide old visible desk/chair/plant sprites where their art is already in the painting. Retain invisible collision and interaction records. Background scenery is not automatically traversable.
6. Extract occlusion overlays from the approved art where needed, preserving exact alignment. Any foreground overlay must use the same transform as its background. For fixed desk staff, a sprite mask at the desk silhouette also works. Do not cut the source atlas or permanently truncate the sprite.
7. For state-changing equipment, produce a clean backing plate and separate object/state layers rather than drawing a duplicate machine over the painted one. Preserve current flags and animations.
8. Build the actual artifact the user launches. Verify that it embeds the new backgrounds and starts the updated Level 5 rooms. Include run/navigation instructions in the implementation handoff.

## Coordinates and collision

Guides use [0,1] image coordinates, top-left origin. A visual rectangle is `[left,top,width,height]`; it is NOT the whole object's solid volume. Suggested bottom strips are starting points for feet collision only. Depth-sorted actors must pass in front of rear furniture correctly; keep approach zones reachable. Doors need reachable feet-level triggers, not full-height collision boxes. Wall screens and signs are scenery; make relevant interaction hotspots distinct. Preserve clear paths between all required stations.

Use `guides/placement.md` for approximate actor anchors. Validate against the approved mockups rather than assuming these estimates are final.

## Lighting

Lighting is already painted into the images. Retain room lighting support but avoid double-darkening or washing out the background. Apply restrained local lighting to characters so they fit the scenery. Reception/interview/testing/group room: neutral clinical overhead light with subtle cyan screens. Lounge: warmer seating pools and cyan terminal spill. Scanner state changes can add local crimson illumination without recoloring the whole room.

## Required review

- Rebuild through `tools/build_prototype.py`; run applicable repository validation and existing Level 5 progression/system, camera and lighting checks. Add only targeted tests needed for any new renderer/build behavior.
- Capture each actual in-game room with the existing sprites, not a generated mockup. Confirm full-room art mapping, sprite scale and grounded feet, collision boundaries and all interaction approach zones.
- Complete check-in, interview/waiver, wait for Alex, staff summons, four preliminary stations, and group session through collapse/end transition. Save/reload at relevant existing checkpoints.
- Verify desk staff occlusion, individual group participant animations and chair visibility when Evan stands/Alex falls, correct scanner state, and no duplicated actors or furnishings.
- Verify shared Level 6 reception still behaves correctly if renderer/shared assets were changed.
- Report changes, validation, screenshots, and any remaining visual debt honestly. This ZIP itself is not proof of a working build.
