# Camera and interior scale — Alpha implementation brief

Status: approved direction; implementation details and numeric presets provisional. Implement via Claude. Related: design/levels/level4_sneaking_out.md and design/rules/content-format.md.

## Problem and objectives
Rooms are currently visually oversized relative to characters. A domestic bedroom must be sized by its contents and occupants, not the viewport. Separate logical room dimensions, camera framing, and HUD. Use Alex's bedroom and alley as the initial test environments. Do not require aesthetic overhaul of earlier rooms in this pass.

## Invariants
- Existing room-local x (horizontal), y (floor depth), z (height), feet anchors, and logical unit convention (32 px per unit) stay unchanged. Camera zoom only changes presentation, never movement, physics, collision, trigger ranges, sprite-to-prop proportions or depth sort.
- Existing rooms without new camera config must render and behave as before. Preserve their current camera defaults, not a newly imposed fixed camera.
- HUD, dialogue, inventory and pause UI are screen-space. Camera changes must not scale their text or controls. Reserve a gameplay viewport independently from the bottom HUD; do not require a gameplay room to fill the entire screen.
- Pixel art uses nearest-neighbor sampling and stable pixel alignment. Prefer integer final magnification when feasible; if fractional scales are supported, test for shimmer and inconsistent pixel widths.
- Small rooms can sit inside a larger viewport with a dark neutral outside fill; the camera must not stretch the room, repeat its artwork, or show another room accidentally.

## Proposed per-room configuration
Optional room camera object; verify against current schema and adapt naming to engine conventions. Candidate fields: zoom (positive finite scalar), mode (fixed or follow), center (optional logical world x/y coordinate for fixed), outside_fill (optional color), and optional follow lookahead in world units in a later pass. This is not existing schema or a commitment to specific keys.
- Fixed: default to room center when no explicit center is specified; allow authored framing for bedroom and compact interiors.
- Follow: track controlled character using existing axis behavior, clamped to logical room bounds. Preserve existing outdoor behavior at default magnification.
- Mixed dimensions: center on each axis where room is smaller than visible world span; clamp on axes where it is larger. Never clamp using an inverted interval. Fixed authored centers should respect the same bounds unless an explicit framing feature later allows intentional off-room views.
- Calculate visible world span from actual gameplay viewport dimensions and zoom, accounting for projection and render resolution. A simplified axis-aligned camera model is screen = viewport_origin + zoom * (projected_world - camera_origin); invert the same transformation for picking/debug inputs. Do not substitute y-z for floor depth in sorting or physics.
- Clear outside-fill before drawing. Clip world rendering to viewport and appropriate room bounds; preserve legitimate elevated scenery inside the room. Apply camera consistently to sprites, props, particles, shadows, background layers, triggers/debug overlays, and parallax. Parallax retains its own scroll factors and anchoring, not arbitrary independent zoom.
- On entry, respawn, load and room change, resolve camera settings and spawn position before first rendered frame. Snap changes for Alpha; optional smoothing later. Never briefly display the previous room or leave player outside framing.
- On resize/fullscreen, recompute viewport and bounds without modifying world dimensions or saved player positions.

## Authoring scale
Use established Alex/Evan sprites as measuring references, not a fixed viewport-to-world ratio. Approximate starting proportions relative to a 66px standing Alex: interior door ~78–85 logical px high, bed length ~75–85, desk width ~45–60, kitchen counter height ~34–38, ceiling height ~100–115. Bedroom width ~140–220 logical px is a test range, not a locked content value. Adjust for actual sprite proportions and floor-depth projection. Keep furniture footprints, occlusion and walking paths explicit. Numbers are suggestions for prototype evaluation, not canonical mechanics data.

Illustrative presets: outdoor existing 1x behavior; commercial interior 1.5–2x; small residential room 2–3x with fixed or bounded follow. Actual values belong in content data once tested. Zoom must never be used to conceal an oversized room rather than correcting geometry.

## Implementation order
1. Inspect current engine renderer, viewport/HUD, level schema generator, loader and input transforms. Reuse any existing camera support; do not introduce competing cameras.
2. Centralize world-to-screen and screen-to-world conversion, maintain logical state, and separate world rendering from HUD.
3. Add optional room camera configuration with defaults, validation and backward compatibility; update schema generator and regenerate derived build artifacts using repo tools, never hand-edit generated files.
4. Add fixed/follow camera modes, small-room centering, bounds and outside fill. Test with a small mock bedroom or Level 4 bedroom if available.
5. Test existing Level 1 streets and Level 3 Arkham Park plus transitions between small and large rooms. Do not re-author their layouts as part of this change.
6. Establish Level 4 bedroom as the interior reference; review screenshot and scale with author before extending to the Conant residence, diner and Tim's apartment.

## Acceptance tests
- Existing unconfigured room loads and plays with unchanged camera behavior.
- At 1x and 2x, the same movement/physics/collision/interaction test produces identical logical results; HUD remains unchanged.
- Small fixed room centered with dark outside fill, no tiling/stretching, player can reach all designed floor locations.
- Large follow room correctly clamps at both ends; mixed small/large axes also work.
- Keyboard controls, mouse/pointer picking if present, interaction prompts and debug overlays align after zoom and viewport resize.
- Sprite feet, prop bases, depth sorting and jump height render correctly. Ground/contact shadows stay attached to ground while jumping.
- Room entry/exit, checkpoint reload, party/control switch, dialogue and inventory work at both zoom levels.
- Existing regression suite and content validator pass. Include before/after screenshots and a concise note of changed defaults/config fields.

## Deferred
Smooth transitions, cinematic cameras, skateboard speed-based lookahead, advanced occlusion/lighting and any room-by-room polish beyond the reference bedroom are optional follow-ups. Skateboard scoring remains explicitly deferred.

This brief records intended behavior, not verified current renderer support. Claude should report actual engine capabilities and any deviations before finalizing schema changes.


## Implemented extension: elevation following (fire escape)

A `follow` camera may set `"follow_height": true` to frame the controlled actor's projected height as well as floor position. Default is false, preserving ordinary platforming and all existing room cameras. The fire escape uses this at 3x, with the existing bounded camera and smoothing. Script `move_to` accepts `hold: true` to retain kinematic control at its endpoint through a subsequent pose, wait or bark; a later move without hold or script cleanup releases it. Do not use this as a persistent traversal state.
