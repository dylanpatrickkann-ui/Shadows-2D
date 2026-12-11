# Sophetia — modular sun-ring beam

Purpose: replace the fixed-width, truncated sustained beam from the earlier six-frame effect board with an arbitrary-length beam. Keep Sophetia's approved body casting sprites separate.

## Contents
- `beam_source.png`: new source board, 4 columns × 3 rows. Top: emitters; middle: beam bodies; bottom: taper, impact, sustained impact, dissipate. New art awaits author approval.
- `sprites/`: seven extracted RGBA assets; `body.png` contains a mirrored pair of a single body strip to ensure matching edges. Other body variants remain in the source board for optional future animation. Cap starts have a short alpha blend.
- `beam_sprites.json`: crop dimensions and local anchors, source pixels. This is a local renderer manifest, **not** an existing Shadows engine registry schema.
- `sun_ring_beam.mjs`: standalone Canvas 2D rendering module, with asynchronous load and synchronous draw functions. No per-frame asset loading or canvas allocation. No damage or gameplay logic.
- `extract_beam.py`: reproducible extraction (Pillow). `test_beam.mjs`: Node mock-context tests.

## Claude integration instructions
1. Inspect current engine render ordering, atlas loader, scale convention, facing and combat/cinematic event system. Adapt the seven sprites and anchors to the current atlas metadata, keeping logical sizes independent of source resolution. Do not duplicate production textures if the atlas loader can supply equivalent frame handles; adapt the draw helper to use source rectangles in that case.
2. Attach the emitter to Sophetia's sun-ring casting hand per animation frame. Resolve origin and collision-clamped endpoint in world space, then project both into the same rendering coordinate system. The beam angle is derived from them; leftward beams automatically rotate.
3. Drive charge, extension, sustain and release with existing authored events. `progress` describes extension only; `opacity` can be used for release. A hit cap should only appear at a real contact, after the beam reaches it. The visual length is independent of damage/range balance. No stats, new ability grants or bindings are introduced.
4. Keep the body texture tiled rather than stretched; only the final cap is compressed horizontally for very short ranges. Render the cap after the body, and emitter last. Supply actual elapsed time in seconds for scrolling. Use the reduced-motion flag and/or lower opacity for accessibility. Keep bloom bounded and avoid additive overbright overlaps.
5. Test at near-zero, short, room-width, and multi-screen ranges; both facings and angled beams; contact against terrain and enemies; camera movement; charging/release; and hand anchor alignment. Check seams and glow on dark and light backdrops. A real playtest and image approval are still required.
6. Suggested visual ID: `fx_sun_ring_beam` (verify existing registry naming rather than creating a conflicting key). Preserve existing ring and bolt effects and previous actor sheets. No changes to main are made by this package.

## Standalone usage
```js
import {loadSunRingBeam, drawSunRingBeam} from './sun_ring_beam.mjs';
const beamSprites = await loadSunRingBeam(); // once, during asset loading
// inside the render loop, after world-to-screen projection:
drawSunRingBeam(ctx, beamSprites, {
  origin: handScreen, target: contactScreen,
  state: 'sustain', progress: 1, hit: true,
  time: elapsedSeconds, scale: 0.22, opacity: 1
});
```
The default scale is a visual starting point, not an approved game size. Module expects an HTTP-served asset base and a Canvas 2D context. Integrate with the game's existing loader rather than loading a second copy. Run `node test_beam.mjs` to check the rendering contract (mock canvas, not visual regression).
