# Room lighting and atmosphere (LightFX)

Status: **implemented 2026-12-16** (Phases 1–3 of the dynamic-lighting brief). Runtime `engine/shared/lightfx.js`
(inlined by the build) on top of the original room-lighting core in `engine/prototype/index.code.html` (`roomLight`,
`lightOn`, `lightFlicker`, `applyLighting`). Schema `shadows2d.room_lighting/1` (`tools/schemas.py`, checked by
`tools/validate.py`), effect / step `lighting` (`shadows2d.lighting_change/1`, `engine/shared/cine_vocabulary.json`).
Probes: `tests/regression/lighting.js` (original rules), `tests/regression/lightfx.js` (22 checks). Test level: title
menu **Lighting** (`content/levels/test_lighting/`). All values in shipped rooms are **DRAFT** for author review.

Goal: Octopath-style environmental lighting (characters, props, effects and backdrop in one physical space) without
touching the artwork: no art is regenerated, darkened on import or baked; everything is a runtime pass over it.

## 1. Architecture

Audit (2026-12-16) of what already existed and was kept: a 1/4-resolution light map (ambient colour + additive radial
pools) multiplied over the world pass; prop-bound lights with flicker, glow and `on_if`; temporary cinematic
overrides (`light`, `ambient`, `fog` steps); a brightness filter for actors in painted rooms; AmbientFX particles; room
fog; contact shadows as flat ellipses; the camera debug overlay. LightFX extends these instead of adding a second
renderer, and keeps the recent resample cache (`HRS`) and per-level cache release (`roomCachesFor`) untouched.

Two application models, chosen per room by the data:

| Model | When | How it lights |
|---|---|---|
| **screen** | `lighting` without `influence` (every room authored before 2026-12-16) | The light map is multiplied over the whole world pass after it is drawn (unchanged look). Gains gradients, shapes, pulses, attached and negative lights, caching and the faster compose (§8). |
| **layered** | `influence` present | The map is multiplied over the **background only**, at `influence.background` (0 = painted plate with baked light left exactly as painted: no double lighting). Characters and props are lit **one by one**: each is sampled at its position (ambient, gradient, lights, same falloff and shapes) and drawn through a tinted copy of its frame (multiply; a capped screen lift where light exceeds full brightness, so a character visibly steps *into* a lamp). Foreground art takes the ambient at `influence.foreground`. |

Frame order (both models): backdrop → **background stage** (layered multiply, depth haze, prop shadows) → contact shadows →
depth-sorted entities (tinted in layered rooms) → front fog / ambient particles / foreground → screen-model multiply →
**post stage** (zones, emissive glow, light shafts, dust/embers, atmospheric gradient) → perception → HUD. UI, dialogue
and the outside fill are never lit.

Rooms without `lighting` (or with a description string) run none of this: the only cost is one null check per
`drawImage` (measured: no change in `errand:residential_street`, §8).

## 2. Format (`rooms[].lighting`)

Coordinates are JSON units like every room position: `x`, `y` (floor depth) and `h` (height above the floor).
Positions are `at`, or `prop` (+ `at` as an offset from the prop anchor), or `attach` (+ `at.x` / `at.h` offsets from
the entity's feet): `hero`, `npc:<id>`, `enemy:<id>`, `prop:<id>`.

| Field | Default | Meaning |
|---|---|---|
| `ambient` | required | Ambient colour `#rrggbb` (white = neutral). |
| `ambient_intensity` | 1 | 0–1 multiplier on the ambient. |
| `gradient` | none | `{top, bottom, from, to}`: ambient multiplied by a vertical gradient (fractions of the room height). |
| `influence` | none (screen model) | `{background, characters, props, foreground}` 0–1; presence selects the layered model. |
| `soft_edges` | false | Layered rooms only: removes the pale fringe that tinting leaves on soft edges and smoke. Each tint costs about twice as much to build, so use it where soft-edged art needs it. |
| `sources[]` | [] | Lights (below). |
| `shadows` | none | Soft contact shadows (§4). |
| `emissive[]` | [] | Luminous surfaces / selective bloom (§5). |
| `zones[]` | [] | Screen-space colour zones (§6). |
| `atmosphere` | none | Haze, dust, embers/sparks, light shafts, bloom amount, gradient (§5). |
| `presets` | {} | Named lighting states for scripted transitions (§7). |
| `during_dialogue` | none | `{"<dialogue id>": {"preset", "t"}, "release_t": s}`: a preset while that conversation is open. |

**Light** (`sources[]`): `id`, `radius` (required); `at` / `prop` / `attach`; `color`; `intensity` (0–4); `falloff`
`smooth|linear`; `aspect` (ellipse y/x); `shape` `radial|cone` with `direction` (degrees, 0 right, 90 down) and `angle`;
`glow` (0–1 small emitter glow); `flicker` `{amount, speed, seed}` (irregular, deterministic); `pulse` `{period,
amount, phase, wave sine|square}`; `negative` (suppresses light); `enabled: false` (off until an effect turns it on);
`affects` `{background, characters, props}` (0–2 per light); `on_if` (an engine condition; flag-driven state persists
with the flags). Every light is culled when its pool is off screen.

## 3. Examples

Ambient only, neutral backdrop, characters lit (a painted plate):

```json
"lighting": {"ambient": "#d9dfe8", "influence": {"background": 0.25, "characters": 1, "props": 1}}
```

Static and animated lights (diner sconce, a failing lamp, a music-paced pool, an alarm):

```json
"sources": [
  {"id": "sconce_0", "at": {"x": 70, "y": 190, "h": 60}, "radius": 70, "color": "#ffd39a", "intensity": 0.32, "glow": 0.45},
  {"id": "rail_lantern_b", "at": {"x": 659.3, "y": 262, "h": 50.2}, "radius": 80, "color": "#ffd29a", "intensity": 0.42,
   "flicker": {"amount": 0.3, "speed": 8, "seed": 3}},
  {"id": "speaker_neon", "at": {"x": 596.6, "y": 230}, "radius": 90, "color": "#ff6ad8", "intensity": 0.22, "aspect": 0.75,
   "pulse": {"period": 0.95, "amount": 0.35}},
  {"id": "alarm_a", "at": {"x": 150, "y": 300, "h": 250}, "radius": 260, "color": "#ff2a20", "intensity": 0.9, "enabled": false,
   "pulse": {"period": 1.1, "amount": 0.85, "wave": "square"}}
]
```

Entity-attached lights (a torch carried by the hero; a spotlight cone that follows a character):

```json
{"id": "hand_lamp", "attach": "hero", "at": {"x": 6, "h": 30}, "radius": 38, "color": "#ffe2b0", "intensity": 0.7},
{"id": "spot", "attach": "npc:hall_overseer", "at": {"h": 90}, "shape": "cone", "direction": 90, "angle": 40, "radius": 120,
 "color": "#fff3dc", "intensity": 0.5}
```

Contact shadows (characters automatically; props listed):

```json
"shadows": {"opacity": 0.5, "softness": 0.6, "direction": "lights", "length": 0.35,
            "props": [{"prop": "crate_rose", "w": 34, "d": 9}]}
```

Atmosphere:

```json
"atmosphere": {
  "haze": {"color": "#6f7fa8", "top": 0.32, "far": 0.26, "near": 0},
  "dust": {"count": 34, "color": "#dfe8ff", "size": 1.1, "speed": 9, "alpha": 0.45, "lit": true,
           "area": {"x": 150, "w": 560, "y": 200, "h0": 10, "h1": 120}},
  "embers": [{"at": {"x": 494.3, "y": 262, "h": 89.7}, "kind": "spark", "rate": 6, "color": "#ffd27a", "rise": 70, "life": 0.7}],
  "shafts": [{"at": {"x": 388.6, "y": 262, "h": 227.5}, "width": 60, "length": 240, "angle": 12, "color": "#fff4dc", "alpha": 0.11}],
  "bloom": {"amount": 1},
  "gradient": {"top": "#0a0c1a", "top_alpha": 0.22, "bottom": "#000000", "bottom_alpha": 0.12}
}
```

Scripted transitions (any effect list: dialogue node, trigger, script, event, encounter / AI action, cinematic step):

```json
{"lighting": {"preset": "emergency", "t": 0.4, "ease": "in"}}
{"lighting": {"ambient": "#202838", "ambient_intensity": 0.8, "t": 2}}
{"lighting": {"light": "lamp_0", "intensity": 0.1, "color": "#ff4030", "t": 1.5}}
{"lighting": {"lights": {"lantern_a": {"on": false}, "lantern_b": {"on": false}}, "t": 0.3}}
{"lighting": {"zone": "corruption", "on": true, "t": 6}}
{"lighting": {"influence": {"background": 0.85}, "t": 1}}
{"lighting": {"reset": true, "t": 2.5}}
```

Negative / suppressive lighting (Alex): a negative light, a hue zone and red emissive eyes, all following entities:

```json
{"id": "alex_dark", "attach": "hero", "at": {"h": 28}, "radius": 95, "intensity": 0.9, "negative": true, "pulse": {"period": 2.4, "amount": 0.35}}
"zones": [{"id": "alex_hue", "attach": "hero", "radius": 130, "aspect": 0.6, "tint": "#4a1030", "tint_amount": 0.4, "mode": "hue"}],
"emissive": [{"id": "shade_eye_l", "attach": "npc:shade", "at": {"x": -2, "h": 56}, "color": "#ff2418", "radius": 2.2, "core": 0.5}]
```

## 4. Contact shadows

With `shadows` set, the hero, NPCs and enemies draw a soft shadow (a cached radial sprite) instead of the flat ellipse:
anchored at the feet on whatever is under them, flattened by `depth` (floor perspective), fainter and smaller with
height (jumps, falls, elevation), in the existing depth order (before the sorted entities; NPC shadows inside their
own turn). `direction: "lights"` leans the shadow away from the strongest light at the feet and stretches it by
`length`. Props get shadows only when listed in `shadows.props`. Rooms without `shadows` keep the old ellipses.

## 5. Emissive glow and atmosphere

- **Emissive** entries (and per-light `glow`) are drawn additively after lighting, so lamps, signs, screens, machinery,
  fires and magick stay luminous in the dark: a core sprite plus, on high quality, a wide soft halo. This is the
  *selective* bloom: only emissives glow; nothing else is blurred. `atmosphere.bloom.amount` scales every glow (0 off).
- **Haze**: depth-dependent wash strongest at the back plane and above it, fading toward the front of the floor;
  drawn with the background, so the backdrop recedes and nearby characters stay crisp (atmospheric perspective).
- **Dust**: drifting motes; with `lit` each mote's brightness follows the light at its position (dust shows in lamp
  pools and window light, disappears in shadow).
- **Embers / sparks**: point emitters (rising embers; sparks fall under gravity); capped at 160 live particles.
- **Shafts**: soft additive beams (cached gradient), slowly breathing.
- **Gradient**: a subtle screen-space colour gradient over the world (cool tops, darker floors).
- Blur (foreground/background depth of field) is **not** implemented: Canvas filters on full-screen layers are too
  costly and would soften the illustrated art (§10).

## 6. Zones (magick, the Mist)

Zones are screen-space colour operations inside a soft ellipse (`at` / `prop` / `attach`, `radius`, `aspect`) or the
whole view (`global: true`), after the world pass: `desaturate` (0–1), `darken` (0–1), `tint` + `tint_amount` with
`mode` `color|hue`, `wash` + `wash_color` (a diffuse veil: less contrast and visibility), `pulse`, `on_if`,
`enabled`. Combined with negative lights, attached lights, emissives and presets they express the brief's magick
without character-specific code (`magick_lab` in the test level shows each):

| Effect | Data |
|---|---|
| Evan: graphite, monochrome magick, localised desaturation, contrast shift | zone `desaturate 0.9`, `darken 0.08` attached to him; a weak negative light around him; an optional cone spotlight |
| Alex: suppression of light, deepening shadow, red eyes in shadow, pulsing darkness, unnatural colour | negative light attached (pulse), zone `tint` `mode: hue`, emissive eyes attached to the manifestation, preset raising `influence.background` so the darkness reaches the backdrop |
| The Mist: diffuse light, low contrast and visibility, desaturation, depth obscuration, ordinary light suppressed | global zone (`desaturate`, `darken`, `wash`), haze, lamp intensities lowered by preset, room fog layers for depth |

Pencil-sketch manifestations need art (an overlay sprite or prop); the lighting side is the graphite zone.

## 7. Scripting and transitions

- `lighting` effect / script step / cinematic step (vocabulary `lighting`). Values tween over `t` seconds (default
  0.8; `t: 0` is instant) with `ease` `smooth|linear|in|out`. Tweenable: `ambient`, `ambient_intensity`,
  `gradient.top|bottom`, `influence.*`, per light `on` (a fade weight), `intensity`, `color`, `radius`; per zone `on`,
  `desaturate`, `darken`, `tint_amount`, `wash`; per emissive `on`, `intensity`, `color`.
- `preset`: applies a named state from `presets` (same keys; maps `lights`, `zones`, `emissives`). Presets list every
  light/zone they care about, so switching presets is just another transition.
- `reset`: back to the authored values (all scopes, or `"room"|"dialogue"|"cinematic"`), as a transition.
- **Scopes.** From effects: room scope (cleared on leaving the room). From a cinematic: faded back (0.4 s) when the
  cinematic ends, skips included. From `during_dialogue`: applied while that conversation is open, released after
  (`release_t`). Lighting is presentation: never saved; persistent state (a lamp broken for good) uses a flag and
  `on_if`, exactly as before.
- Cinematic camera transitions: a cinematic can run `lighting` steps in `parallel` lanes with its camera moves.

## 8. Performance

Measured 2026-12-16 with `tests/perf/lighting_perf.js` (`S2D_PERF_PROBE=lighting_perf.js python tests/perf/run_perf.py
--breakdown [--html <build>]`): headless Chrome, **software GL**, render scale 2, 90 frames after 30 warm-up frames;
before = `main` 7a3f8b0, after = this change. Draw JS is the main-thread cost of `draw()`; frame includes raster.

| Room | Model | Draw JS ms (mean) before → after | p95 | Frame ms incl. raster before → after |
|---|---|---|---|---|
| interlude:haven_airship_bay | screen | 1.02 → 0.48 | 2.00 → 0.9 | 33.8 → 31.4 |
| errand:residential_street | unlit | 0.86 → 0.89 | 3.70 → 3.8 | 6.7 → 7.5 |
| errand:diner | layered | 0.71 → 1.82 | 1.10 → 3.4 | 9.8 → 24.7 |
| breakfast:diner | layered | 0.56 → 2.03 | 1.00 → 2.5 | 8.1 → 24.8 |
| party:0,0 | screen | 19.69 → 17.52 | 26.00 → 20.0 | 20.3 → 18.0 |
| party:2,-1 | screen | 15.43 → 11.67 | 19.40 → 14.8 | 16.0 → 12.1 |
| errand:steamworks_station | layered | 0.24 → 0.97 | 1.20 → 3.0 | 12.1 → 28.1 |
| errand:steamworks_train | screen | 0.61 → 0.75 | 0.90 → 1.3 | 20.8 → 15.8 |
| opening:op_project | layered | 0.10 → 0.99 | 0.20 → 1.4 | 14.7 → 45.9 |
| opening:op_alarm | unlit | 0.04 → 0.04 | 0.10 → 0.2 | 13.3 → 14.1 |
| littest:fp_dock | layered | – → 26.63 | – → 4.4 | – → 51.2 |
| littest:magick_lab | layered | – → 16.96 | – → 3.3 | – → 44.4 |

Reading the numbers:
- Unlit rooms: unchanged. Screen-model rooms got **faster** (party 16 → 12 ms, Skyrail carriage 21 → 16 ms): the light
  map is cached between frames when nothing in it moves, and is composited as one flat ambient fill plus the light
  rectangles instead of upscaling the whole map (the filtered upscale was 14 of the 17 ms; `lfxCompose`).
- Layered rooms add about 1 ms of JavaScript. In software raster they add 12–30 ms, mostly the full-screen background
  multiply when lights cover most of the view or an ambient gradient is used. On a GPU canvas these composites are
  sub-millisecond; on **low** quality (below) the painted-plate rooms return to their old cost (Steamworks station 13 ms,
  `op_project` 16 ms).
- The dock and lab test rooms are worst cases on purpose (every feature at once, zoom 2 kit rooms).

Cost controls: lights, zones, emissives and particles are culled to the view; the light map is cached unless the
camera, a flag, an override, a tween or an animated light changes it; tinted frames are cached (LRU, 48 MB high / 24 MB
low, 40 quantised steps per channel) with a 4 ms build budget per frame (over budget the entity keeps its previous tint
for a frame); glow, beam and shadow sprites are generated once; no per-pixel CPU work; no new dependencies.

**Quality** (`?lighting=high|low|off`, `window.S2D_LIGHT_QUALITY`, the title-menu **Lighting** button, stored in
`localStorage s2d_light_quality`): high (map at 1/4, full particles, halos); low (map at 1/8, half the particles, no
halos, background multiply only where `influence.background` ≥ 0.5); off (light map and ambient only: no tints, zones,
particles, haze or soft shadows).

## 9. Debugging

The camera debug overlay (existing key) now draws light radii (dashed: attached / cones; blue: negative), zones
(violet), emissives (pink crosses), shafts and the lines to attached entities, plus a stats line: model, quality,
lights drawn / culled, zones, particles, tinted draws and builds, tint cache size, LightFX ms, overrides and tweens. In
the test level, walking the lab's floor zones switches presets; the dock's open edge triggers a blackout.

## 10. Known limitations

- Characters and props are tinted as a whole (one sample at the body centre): a light edge does not cross a sprite.
- Zones are screen-space: they affect everything in their ellipse, including the HUD-free world above characters.
- No blur / depth of field; no real cast shadows from walls; no normal maps (the illustrated sprites have none).
- `influence.background` is one value per room; per-layer influence (e.g. sky vs. floor) is not split.
- Light positions in the dressed rooms were placed from screenshots (`at` heights) and need the author's eye; all
  values are DRAFT. Fang's Point has no art yet: its lighting is demonstrated on the interlude airship-bay layout.
- Safari has no `ctx.filter`; LightFX does not use it (the older painted-room actor brightness still does).

## 11. Dressed rooms (DRAFT)

| Room | Model | What it shows |
|---|---|---|
| Diner (Levels 1 and 2) | layered (bg 0.75) | warm sconces with bulbs, cool window light with shafts and lit dust, soft shadows, a jukebox pulse; Level 2: `during_dialogue` dims the room into the booth pendant while Evan and Chuck talk |
| Prologue party (all rooms) | screen | soft shadows leaning from the coloured pools, lit haze motes, a music-paced neon pool |
| Steamworks station, hallway | layered (bg 0.25, painted plates) | cool ambient for people, warm lantern pools, a failing lamp, furnace pulse, sparks from the cranes, lit steam dust, roof light shafts, emissive lamps and tubes |
| Steamworks carriage | screen | soft shadows, one tired lamp, lit dust |
| The Project (`op_project`) | layered (bg 0.4) | sterile cold light, cone surgical lamp, cyan tubes and monitor glow, preset `emergency` (red square-pulse alarms) |
| Test: `fp_dock` | layered | Fang's Point lower dock: haze, cold edge light rimming silhouettes, flickering dock lamps, pulsing beacon, preset `blackout` with a hand lamp attached to the hero |
| Test: `magick_lab` | layered | presets graphite / suppression / mist / emergency / ordinary |

## Level 5 asset integration — emissive fixtures and dynamic illumination (approved direction)

Clinical interior kit approved by author, with explicit requirement that lights and screens receive appropriate dynamic lighting. Apply this general rule to Haven environments, not just hospitals.

- Separate base fixture/device art from luminous surfaces where feasible (lamp tubes, display pixels, indicator LEDs, illuminated signs, window interiors, magitek conduits). Preserve source art unchanged; derive masks or on/off variants during extraction. Avoid baking large halos or pools into sprites.
- A luminous surface and illumination cast into the environment are distinct. Use the existing prop-bound light source for nearby illumination, with radius, color, intensity, falloff and on_if appropriate to the device's size and output. Screens produce modest cyan/local spill; ceiling fixtures illuminate larger areas; tiny indicators need no individual light pool. Do not light every pixel or every prop indiscriminately.
- Proposed optional emissive mask/sprite pass after world lighting and before perception: keep the luminous portion visible under dim ambient, preserve depth/occlusion (an emitter hidden by nearer furniture or actors must not draw through them), and clip to the world/room. Use the same transform and animation/state as the base prop. This is an extension proposal, not an existing confirmed API. If unnecessary for the first pass, use current fixture/light support and assess screenshots before extending the renderer.
- Switchable devices: luminous surface and bound source share the same condition. Off state extinguishes both, leaving ambient-lit housing. No mandatory interaction on every fixture. Group ceiling lighting or nearby emitters where appropriate to control cost; no flashing required.
- New Innsmouth exterior: cool night ambient, existing separate night sky/parallax, warm window and entrance illumination. Clinic interior: bright neutral/cool ambient and broad white fixture lights, restrained cyan screens. Preserve sterile white tile and avoid an excessively dark or saturated cyberpunk look.
- Test on/off and moving actor near a screen in dim and bright ambient, occlusion, camera zoom, room transitions, perception overlays and HUD isolation; verify performance and unchanged older rooms. Tune actual numeric parameters from screenshots; no global illumination, reflections or new physics required.
