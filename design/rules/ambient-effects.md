# Ambient effects (room emitters)

Status: DRAFT (Wilderness EDK, 2026-12-12). Presentation only: emitters never collide, never change gameplay, are never
saved and reset whenever a room is entered.

## Where things live

| What | Where |
|---|---|
| Runtime | `engine/shared/ambientfx.js` (`AmbientFX`; inlined by `tools/build_prototype.py` at its `/*@include*/` marker) |
| Engine glue | `engine/prototype/index.code.html`: `ambReset`, `updAmbient` (in `step()` and the cinematic step), `drawAmbient` (after the front fog), `ambSprite` |
| Presets (numbers) | `engine/shared/ambient_presets.json` (injected as `AMBP` through `tools/proto_map.py`) |
| Sprites | `wld_particles_kit` (leaves, seeds, dandelion fluff, firefly bodies; `tools/derive_wilderness.py`) |
| Fog | not an emitter: use room fog (`design/rules/room-fog.md`, `tools/fog_presets/`) |

## Room data

```json
"ambient": {
  "wind": {"x": 10, "gust_every": [9, 15], "gust_mul": 2.5},
  "emitters": [
    {"preset": "leaves"},
    {"preset": "pollen", "rate": 4, "cap": 22},
    {"preset": "fireflies", "area": {"x": 0, "y": 335, "w": 1000, "h": 120}, "if": {"flag": "night"}}
  ],
  "seed": 7
}
```

- `preset` names an entry of `ambient_presets.json`; any preset key can be overridden per emitter.
- `area` (JSON px, `y` = bottom edge, `h` upward, like background masks) limits spawning; without it the emitter covers
  the visible view. An emitter whose area is off screen does not spawn.
- `if` is an ordinary condition (spawning stops while false; live particles finish their life).
- `wind.x` is a constant drift in logical px/s; gusts multiply it by `gust_mul` for ~1.6 s and trigger each emitter's
  `gust_burst`.
- `seed` (optional) fixes the variation; default = hash of the room id.

Preset keys: `kind` fall|drift|wander, `rate` (per active screen per s), `cap` (live particles per room at quality high),
`life` [min, max] s, `fall` px/s, `drift`, `sway`, `bob`, `spin` rad/s, `wind_k`, `speed` (wander), `pulse` (glow
frequency), `alpha`, `fade_out` s, `size` [min, max] (sprite scale or dot px), `sprites` (kit frame ids), `dot` (CSS colour
of a procedural dot), `glow` (CSS colour of a procedural radial glow, additive) and `glow_r` px, `burst_every` [s, s] +
`burst`, `gust_burst`.

## Budgets and quality

- Delta-time motion, a fixed pool per emitter (objects are reused, never reallocated per frame), hard caps, spawn
  culling (nothing spawns for off-screen areas) and removal of particles that leave the view.
- Glows are procedural (one cached radial-gradient canvas per colour and radius); there are no large animated sprite
  sheets. WLD_12's baked glows, pollen and fog wisps are not used: their alpha cannot be recovered from an RGB board.
- Quality: `?ambient=off|low|high` or `localStorage s2d_ambient`; default `high`. `low` halves rates and caps; `off`
  creates no emitters.
- Measured (headless Chrome, render scale 2, software canvas; compare, do not quote as target-hardware numbers): the
  clearing's three emitters with 41 live particles cost 0.17 ms per frame, fireflies + seeds in the mist room 0.20 ms
  (`python tools/perf_wilderness.py`).

## Boundaries

- Ordinary weather only. Beyond effects (BYD) are a separate future system and must not reuse these presets as
  "incursions".
- Emitters are not a gameplay signal: no damage, status or detection is inferred from them.
- Interaction effects for water (splashes, ripples) belong to WREP (`design/levels/wilderness_edk/WREP_PLAN.md`) and
  will be event-driven and pooled the same way.

## Plumes (Imperial EDK, 2026-12-12)
Kind `plume`: a point emitter (room emitter `area` a few px wide on a fixture's `fx_smoke`/`fx_steam`/`fx_embers` anchor)
whose particles each play a frame sequence `seq` once over their life (ENC-18C growth frames), rising (`rise`, logical
px/s) and drifting with the wind as they age, fading in over 0.6 s and out over `fade_out`. Lifetimes overlap, so the
column is continuous and never visibly resets. Optional `blend` (`lighter` for embers). Drawn bottom-anchored on the
frame's pivot. Presets: `imp_smoke`, `imp_steam`, `imp_embers` (numbers in `ambient_presets.json`; tune on target
hardware). Presentation only, like every ambient emitter.
