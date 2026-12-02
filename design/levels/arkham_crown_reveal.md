# Crown tower reveal

Approved tower source: `art/source/2026-12-02_arkham_crown_tower_v1.png`. Original preserved unchanged. `python tools/compose_crown_tower.py` fits the tall image into the boulevard plate while preserving street-level quest positions; the entrance and return spawn align with the painted doorway.

The apartment-approach trigger runs the data-driven `camera_reveal` script step, using the existing camera and scripted control lock. It rises, holds on the only illuminated interior window beneath the crown, and returns to Evan. He then mutters about the empty apartments and crown shape. Completion is saved as `l3_crown_seen`; camera motion itself is transient. The walkable floor remains at its existing depth band.

Coverage: `crown_reveal.js` tests approach, movement/menu lock, crown hold, return, comment, restored movement, save flags, reentry, and interrupted room-change cleanup. `level3.js` pre-completes this cinematic to isolate its existing dialogue and quest tests. Painted-bounds geometry has four dedicated validator tests.

Verification limits: this environment has a Chromium wrapper without its executable, so browser regression cannot launch. Rendering-sensitive Node probes have identical failures on the unchanged baseline (camera pixels/UI sampling, Darcy frame dimensions, and fog pixels). The old validator negative-test runner also omits art metadata from its temporary copy and fails before those checks; the main strict content validator and dedicated geometry tests pass.
