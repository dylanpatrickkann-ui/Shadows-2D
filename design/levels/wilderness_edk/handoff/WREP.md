# Water Rendering and Effects Protocol (WREP) — conceptual v1

Approved in concept during the Wilderness EDK session. No implementation or live engine compatibility claim. Goal: render arbitrary large water regions without giant unique animations; reuse across ponds, streams, rivers, lakes, ocean, swamps, Haven canals and industrial liquids. WLD_09 is a static shoreline/landmark source, not a complete water renderer.

## Architecture and layering
1. Submerged floor art where clarity permits.
2. Masked water volume: region color, depth/shore gradients, opacity.
3. Surface texture and moving highlights: repeatable textures or procedural shader, world-anchored scrolling along current, restrained illustrated look.
4. Optional reflections: mirrored proxy/reflection render pass, clipped to water; quality dependent. Respect existing sprite depth sorting.
5. Shoreline banks, foam, reeds and rocks, with independently authored shoreline edge mask where available.
6. Foreground splash, spray, ripples, mist and floating debris. Interaction effects are event-driven and pooled.

Keep visual water independent of gameplay region definitions. Region shape can be polygon, grid mask or existing supported form. Do not extend v1 level JSON silently; implement schema and loader together or use supported extension mechanisms. Keep foreground/behind-water occlusion explicit. Reflections/refraction are optional enhancements, not blockers for first release. If a shader pipeline is unavailable, use repeated scrolling textures and alpha overlays.

## Proposed data contract (illustrative, not loadable until supported)
```json
{
  "id": "water_demo_river",
  "preset": "river",
  "polygon": [[80,220],[420,220],[480,310],[80,310]],
  "flow_direction": [1,0],
  "flow_speed": 0.8,
  "wave_intensity": 0.25,
  "depth": 0.65,
  "foam_density": 0.2,
  "reflection_intensity": 0.45,
  "traversal": "blocked",
  "movement_multiplier": 1.0,
  "splash_profile": "freshwater",
  "audio_profile": "river"
}
```
Coordinates follow room-local units if the live engine agrees. `depth` here is normalized visual depth, not an asserted physical depth or swimming threshold. Separate physical water depth/foot masking from visuals as needed. `flow_speed` is a normalized tuning value, not px/s; convert centrally to engine units. No automatic physics, damage or status effects inferred from appearance. Define damage/current force independently if supported; default off. Do not implement swimming unless required and supported.

## Preset starter values
All values are design suggestions for testing. Speed is dimensionless, wave/depth/foam/reflection are 0–1. Direction and palette are configurable by region.

| Preset | Speed | Wave | Depth | Foam | Reflection | Visual |
|---|---:|---:|---:|---:|---:|---|
| Pond | .05 | .08 | .30 | .02 | .85 | Calm, clear |
| Lake | .15 | .18 | .70 | .05 | .70 | Broad gentle waves |
| Stream | .60 | .20 | .25 | .15 | .50 | Shallow directional flow |
| River | .80 | .25 | .65 | .20 | .45 | Continuous current |
| Rapids | 1.80 | .90 | .40 | .90 | .10 | Whitewater |
| Ocean | .50 | .80 | .95 | .60 | .55 | Long rolling waves |
| Swamp | .03 | .03 | .50 | .01 | .15 | Murky green-brown |
| Canal | .20 | .10 | .55 | .03 | .30 | Gray/polluted |
| Sewage | .08 | .06 | .45 | .04 | .05 | Opaque/discolored |
| Beyond-affected (future) | .45 | .55 | .90 | .15 | .80 | Contradictory reflections and motion; reserved for BYD |

## Assets
WREP-01 seamless surface textures; 02 wave/ripple overlays; 03 shore foam; 04 footstep splashes; 05 waterfalls/cascades; 06 spray/vapor; 07 caustics; 08 floating debris/aquatic plants; 09 future Beyond water effects. These are planned supplemental assets, not supplied as finished animation assets. Some WLD_09 artwork is relevant: calm water/rapids swatches, static waterfall/cascade, banks and bends, stepping stones, pond, marsh, wet log, lily pads. Water is baked into many sprites; use static decoration or carefully split/mask, do not claim full alpha separation. Do not animate entire shoreline sprites when only water needs movement.

## Implementation sequence
- Phase 1: masked water regions, reusable scrolling water texture, depth tint, static banks, explicit blocked/wadeable behavior, basic audio hook; prototype a long river and a lake. Validate no seam or camera-relative texture sliding.
- Phase 2: edge foam, direction-aware flow, pooled interaction ripples/splash, waterfall animation, character submersion mask if supported. Ensure movement and hazards use the actual game collision system, not visual texture bounds.
- Phase 3: optional reflection/refraction, caustics, current forces, advanced depth shading and quality settings. Only if measured performance permits. Future Beyond effects remain separate from ordinary magickal water.

## Performance and validation
Reuse atlas textures/materials, batch where possible, cull offscreen regions and emitters, cap per-screen ripple/splash counts, avoid per-frame CPU texture creation and full-resolution per-water-body reflection targets. Low quality: static/tiled water and minimal interactions; medium: scrolling, foam, pooled splashes; high: optional reflection/refraction. Profile a large water area and several small regions, compare frame time, memory and load behavior with effects enabled/disabled, test camera scroll, overlapping region boundaries, shoreline clipping, foot interaction and scene transitions. Preserve ordinary illustrated aesthetics rather than photorealistic shader noise. Record actual limitations and update the content pack only when engine support exists.
