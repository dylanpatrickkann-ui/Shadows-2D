# Room lighting — Alpha implementation brief

Status: requested for implementation. Design direction approved; values and API names are illustrative pending engine inspection. Related: design/rules/camera-and-interior-scale.md, design/levels/level4_sneaking_out.md, art/requests/alex_bedroom_batch1.md.

## Goal
Create a reusable lighting pass, independent of sprite artwork, camera zoom and gameplay simulation. Alex's bedroom is the initial reference: dark room, salvaged desk lamp as sole active light at scene start, warm concentrated pool on disassembled Bayze stereo, cooler surrounding shadows. Preserve readable silhouettes and interactive objects without lighting the entire room. Later rooms can reuse the same system for street lamps, hospitals, magitek devices, taverns, etc.

## MVP
1. Inspect current renderer and camera implementation; reuse any existing lighting or room layer systems. Do not build a competing renderer.
2. Optional per-room ambient RGB illumination (or tint plus brightness), with neutral/full illumination default so existing rooms look unchanged. Ambient must be able to darken artwork rather than merely tint it.
3. Optional local light sources with a world-space position, radius, RGB color, intensity, smooth falloff and enabled state. Start with radial/elliptical pools; a directional lamp cone is desirable only if it is easy to add. Use projected world coordinates with the same transform as the sprite/prop anchor, including height if applicable. Light radius is specified in logical world units/pixels consistently with content conventions, not screen pixels.
4. Render room/world surfaces and depth-sorted entities under a common lighting pass. Simple implementation: composite an ambient-colored light map plus local contributions, clamp light map, multiply with the rendered world, then optionally add modest emitter glow. Preserve alpha, outlines, texture and color; avoid overexposing or globally washing out sprites. Smooth low-resolution gradients are acceptable if they do not blur the pixel-art world. No lighting overlay on HUD/dialogue/inventory/pause UI or dark outside-room fill.
5. Support toggling lights by existing flag/interaction mechanism (or a small reusable state binding if unavailable). Lamp on/off state and corresponding prop visual must agree. Light can be attached to a prop or an authored world position; avoid duplicated hardcoded offsets. No need to implement lamp interaction UI separately from existing interaction system.
6. Optionally support independent emissive sprites/overlays after lighting: lamp bulb or cyan control panel, subtle local glow. Keep emissive presentation restrained. This is not required to demonstrate the bedroom.
7. Reuse existing contact shadows; if none, basic ground-contact shadows are a useful follow-up, not a requirement for this initial lighting pass. Real-time cast shadows, wall occlusion, ray tracing, reflection, volumetric lighting, dynamic combat lights and elaborate weather are deferred.

## Data and integration
Optional room lighting configuration and source list. Illustrative fields only (adapt to actual schema):
- room lighting: ambient color/intensity; sources list
- source: unique local id, position in logical coordinates or prop binding, radius, color, intensity, falloff, optional enabled condition / state
- optional shape: radial or cone, direction, angle, only if supported

Use the repository's existing condition/flag conventions. Defaults must preserve prior visuals. Validate finite coordinates, positive radii, bounded intensity, valid color and referenced props/flags. Keep generated registry/schema files derived from source tooling; add a content example and document actual fields. Do not change gameplay, collision, stealth detection or camera simulation. No visibility or Sanity mechanics attached to lighting in Alpha.

## Bedroom reference
- Cool, dim ambient (illustrative RGB around #455064 or normalized ambient channels around 0.22–0.35; tune against actual sprites rather than locking values).
- One warm desk lamp (#ffd795 starting hue), compact pool around tabletop and workbench. Place source at lamp head projected height; radius should be roughly one character height or less initially, then tune from screenshot. Lamp illuminates nearby Alex, desk, wall, stereo and tools; rest of bedroom remains dark yet navigable.
- Ceiling light is off or absent. Window initially closed/blinds suppress daylight; later open-window cool contribution is optional and must not be baked into architecture. Manuscript specifies desk lamp as initial sole source.
- Neutral source art remains unchanged. The generated architectural concept contains baked sunlight and is mood reference only; prefer isolated modular sheet. Workbench source art is high-resolution and has a bright lamp bulb; preserve a separate lamp state or derive a neutral/off sprite, do not use baked glow as the sole lighting system.
- Use existing compact room/camera test, or placeholder furniture if Batch 2/3 assets not yet integrated. No need to wait for regenerated assets.

## Acceptance tests
- Existing room without lighting metadata looks and plays as before.
- Bedroom renders dim ambient with a distinct warm desk pool; Alex visibly enters and exits the pool while moving, retaining readable sprite silhouette.
- Turn lamp off/on through a test flag or interaction: illumination updates consistently, and state remains correct on re-entry/checkpoint according to existing flag semantics.
- Test 1x and 2x (and current supported presets) plus resize; pool remains attached to desk at same logical location/extent. HUD and outside fill unchanged.
- Depth ordering, jump heights, sprite feet, and collision/interactions unchanged. No light leaks into another room or screen-space UI. No stale lighting on transitions.
- Multiple overlapping lights do not create a blown-out white patch; zero-light and neutral-light cases are valid.
- Record before/after screenshots: existing outdoor room, bedroom ambient only, bedroom lamp on. Run content validator and regression suite; report renderer approach and any deviations.
- Aim for inexpensive compositing at the current target resolution; avoid per-pixel Python loops or unnecessary allocation each frame if applicable.

## Asset scale note
Batch 3 source sheet contains detailed oversized drawings of tools and stereo; these are source illustrations, not intended display dimensions. Before extracting new sheets, establish logical prop scale against Alex (~66 px tall) and desk (~48 px wide proposed). A compact stereo about 20–28 px wide, lamp 15–22 px tall, multimeter 5–8 px tall, phone 5–6 px tall are preliminary targets. Tiny resistors/capacitors are better grouped in a clutter sprite, with the full-resolution original retained for future inspection UI. Do not upscale the room or desk to fit source art. Exact sizes need in-engine verification. Repair/crafting gameplay remains deferred.

This document is a design brief, not a tested lighting implementation. Claude owns renderer changes and validation.


## Level 5 asset integration — emissive fixtures and dynamic illumination (approved direction)

Clinical interior kit approved by author, with explicit requirement that lights and screens receive appropriate dynamic lighting. Apply this general rule to Haven environments, not just hospitals.

- Separate base fixture/device art from luminous surfaces where feasible (lamp tubes, display pixels, indicator LEDs, illuminated signs, window interiors, magitek conduits). Preserve source art unchanged; derive masks or on/off variants during extraction. Avoid baking large halos or pools into sprites.
- A luminous surface and illumination cast into the environment are distinct. Use the existing prop-bound light source for nearby illumination, with radius, color, intensity, falloff and on_if appropriate to the device's size and output. Screens produce modest cyan/local spill; ceiling fixtures illuminate larger areas; tiny indicators need no individual light pool. Do not light every pixel or every prop indiscriminately.
- Proposed optional emissive mask/sprite pass after world lighting and before perception: keep the luminous portion visible under dim ambient, preserve depth/occlusion (an emitter hidden by nearer furniture or actors must not draw through them), and clip to the world/room. Use the same transform and animation/state as the base prop. This is an extension proposal, not an existing confirmed API. If unnecessary for the first pass, use current fixture/light support and assess screenshots before extending the renderer.
- Switchable devices: luminous surface and bound source share the same condition. Off state extinguishes both, leaving ambient-lit housing. No mandatory interaction on every fixture. Group ceiling lighting or nearby emitters where appropriate to control cost; no flashing required.
- New Innsmouth exterior: cool night ambient, existing separate night sky/parallax, warm window and entrance illumination. Clinic interior: bright neutral/cool ambient and broad white fixture lights, restrained cyan screens. Preserve sterile white tile and avoid an excessively dark or saturated cyberpunk look.
- Test on/off and moving actor near a screen in dim and bright ambient, occlusion, camera zoom, room transitions, perception overlays and HUD isolation; verify performance and unchanged older rooms. Tune actual numeric parameters from screenshots; no global illumination, reflections or new physics required.
