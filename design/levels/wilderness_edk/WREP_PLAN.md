# WREP (Water Rendering and Effects Protocol): incremental engine plan

Source: `handoff/WREP.md` (approved concept, 2026-12-12, no implementation). This plan maps it onto the live engine as it
is on branch `wilderness-edk-integration`. **Nothing in this document is implemented yet**, apart from the Phase 0 items
that the Wilderness EDK integration needed anyway. Task handoff: `design/handoffs/wrep_water_phase1.handoff.json`.

## What exists today (Phase 0, done with the Wilderness EDK)

| WREP need | Live engine today |
|---|---|
| Gameplay water region separate from art | Room `colliders` (`{id, x, y, w, d, h, art}`, JSON px): the demo pond is the blocked collider `pond_water`. Rectangles only. |
| Static shoreline / landmark art | `wld_water_kit` (18 static pieces from WLD_09, tagged `baked_water`); placed as background entries or props. |
| Pooled, capped, culled cosmetic particles | `engine/shared/ambientfx.js` (room `ambient`): splash/ripple emitters can reuse the pool, caps and quality levels. |
| Moving layers clipped to masks | Animated background layers (`background_motion.masks`, `motion`): rectangles, cached static segments. |
| Lighting / fog | Room lighting pass (costly: ~18 ms/frame headless at render scale 2), room fog. |

Gaps: no polygon regions, no per-frame texture scroll inside an arbitrary mask, no foot/submersion clipping, no water
schema, no audio bus (audio commands are logged only).

## Phase 1: masked regions, scrolling surface, traversal (first shippable step)

1. **Schema + loader + validator together** (`shadows2d.room_water/1`; never a silent extension of level v1). Room key
   `water: [{id, preset, polygon: [[x, y], ...] (JSON px, floor coordinates), flow_direction, flow_speed, wave_intensity,
   depth, foam_density, reflection_intensity, traversal: blocked|wadeable|open, movement_multiplier, splash_profile,
   audio_profile, if}]`. Presets from WREP's table go in `engine/shared/water_presets.json` (numbers in data). Validator
   rules in `tools/validate.py`; schema in `tools/schemas.py`; format summary in `design/rules/content-format.md`.
2. **Rendering** (kit rooms; drawn after floor decals and floor-plane props, before depth-sorted props):
   volume = polygon clip + preset colour + depth gradient toward the shore (cached per region at room entry);
   surface = one repeatable texture drawn as a world-anchored `CanvasPattern` whose offset advances with
   `flow_speed × flow_direction × dt` (converted centrally to px/s; no camera-relative sliding); restrained highlights.
   Static shoreline art and the region keep separate z: banks are ordinary props above the water.
3. **Traversal**: `blocked` generates collision from the polygon (rasterised into the existing `R.blocks` as thin
   boxes along the edge, or a polygon test in the movement step: decide with a probe); `wadeable` applies
   `movement_multiplier` while the feet are inside; no swimming, damage or current force (default off).
4. **Audio hook**: log `water_enter`/`water_exit` with `audio_profile` like other audio commands (no bus yet).
5. **Test content**: a third `test_wilderness` room with a long river (wadeable ford + blocked deep channel) and a lake;
   regression probe `tests/regression/water.js` (opt-in: no existing room has water; region collision; texture is
   world-anchored across camera pans; no seam at the pattern wrap; frame cost recorded).
6. **Assets needed before Phase 1 looks right**: WREP-01 seamless surface textures (calm, river) as real tileable
   squares on transparent or flat backing. WLD_09's "calm water" and "rapids" swatches are not seamless and carry a
   baked magenta fringe (see INTEGRATION.md); usable only as placeholders.

Acceptance: validate OK; harness OK; probe passes; measured frame time for one large and several small regions with
water on/off (`tools/perf_wilderness.py` extended), reported, not claimed.

## Phase 2: shoreline foam, flow, interaction, waterfalls

- Edge foam band from the polygon's distance field (cached mask, scrolled along flow), density from `foam_density`.
- Pooled ripples and splashes on hero/NPC foot events inside water (an `ambientfx` emitter fed by events; per-screen
  caps). Footstep splash art WREP-04, ripple overlays WREP-02.
- Waterfall/cascade animation (WREP-05) as short loops or scrolling strips over the static WLD_09 waterfall shapes;
  never animate a whole shoreline sprite when only the water moves.
- Character submersion mask if wading depth needs it: clip the actor's drawn rows below the waterline (cast and hero
  draw paths both), off by default.

## Phase 3: optional (only if measured performance allows)

- Reflections: mirrored low-resolution proxy of props/actors inside the region, clipped, quality-gated; no per-water-body
  full-resolution targets. Caustics (WREP-07), current forces (gameplay, separate data, default off), quality settings
  (low: static/tiled; medium: scrolling + foam + pooled splashes; high: reflections).
- Beyond-affected water is reserved for the BYD kit and must not be approximated with ordinary presets.

## Risks and notes

- Software-canvas cost: per-frame resampled layers are expensive headless (Skyrail baseline 23 ms/frame). Keep the
  volume cached, use one pattern fill per region, and measure on target hardware before adding reflections.
- Do not change existing rooms: water is opt-in per room; existing water-looking art (Haven canals, docks) stays as is
  until a room adopts a region.
