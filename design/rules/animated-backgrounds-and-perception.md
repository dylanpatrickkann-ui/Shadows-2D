# Animated backgrounds and perception — Alpha technical outline

Status: proposal; first prototype of A and B implemented 2026-11-29 (opt-in, placeholder art; see "Implementation status" at the end). Level 5 is the first demonstration; Level 4 remains the vertical slice awaiting author playtest. No changes to existing Sanity balance or earlier levels.

## Verified integration baseline
design/rules/content-format.md documents cached kit backgrounds, night exterior/skyline, optional camera and lighting, scripts (input lock released on finish, not saved), flags, sanity effects and awakening gates. Engine px = JSON px * 1.4667; Alex 66 engine px = 45 JSON px. Lighting affects world only. content/rules/mechanics.rules.json has draft Sanity bands lucid >=70, strained >=40, fraying >=15, breaking >0, breakdown 0; max 100, draft recovery rates 1/s out of combat and 0.3/s in combat; draft breakdown 6s and recover_to 15, lockout 6s. Persistent resource, natural regeneration, ichor restoration and no withdrawal are locked principles. Read actual runtime modules before implementation; this document does not assert the runtime implements every draft value. Keep mechanics data authoritative.

## A. Animated background layers

Goal: train cabin/player stationary in room coordinates; moving scenery behind multiple window openings with one shared continuous phase. Also support camera-dependent landscape parallax, clouds, moving Mist, airship windows and other scenery. No moving collision geometry. No requirement to add train vibration.

Reuse the existing cached static backdrop for static art. Split cache into below-motion and above-motion passes as appropriate; do not paint motion into the cached backdrop. Draw dynamic layers into a shared window mask/clip between static sky/interior frame layers; use one phase across windows, not independently repeated views. Apply common camera transform once. Use existing atlas sprite resolution and logical units; define travel speeds in authored JSON px/s and convert once. All dynamic fields optional; old rooms stay pixel-identical.

Illustrative data (not an accepted schema): background_motion with speed, layers (id, sprite, atlas if needed, travel_factor, camera_factor, velocity_x/y, repeat_x/y, clip or mask reference, initial_phase), room-level speed tween via a script step. Existing background order and room camera are authoritative. Prefer an extension to background entries if simpler; avoid two conflicting sources of layer order. Proposed travel factors sky 0, far .09, mid .30, near .65, trackside 1.0. Tune scenery speeds visually; do not couple to walking speed.

Pseudocode (JS-like):
```
advance(dt):
    travel += currentSpeed * dt
    for layer: drift[layer.id] += layer.velocity * dt
offset(layer, camera):
    return layer.initialPhase + travel * layer.travelFactor
           + drift[layer.id] + cameraDisplacement * layer.cameraFactor
paintRepeating(layer, clip):
    tilePeriod = projectedLogicalTileWidth
    phase = positiveModulo(projectOffset(offset(layer)), tilePeriod)
    for each visible tile from clip.left - phase:
        draw at shared integer-snapped origin, clipped to mask
```
Positive phase denotes scenery moving left; reverse sign for opposite direction. Anchor camera displacement to a room reference; account for actual camera transform rather than double-subtracting camera position. Normalize repeated phases (bounded) or use safe cumulative precision; no per-frame image creation. Pixel-perfect final positioning; fractional accumulators retained. Mask must be stationary with train room and account for window apertures. Stop advance on pause; decide explicitly whether dialogue allows motion (recommend yes, ordinary dialogue is not a pause). Speed ramp to zero at arrival without phase reset. Reset local motion on room transition/load unless continuity is authored; motion is cosmetic, do not save each offset. Test 30/60/144 fps, seam continuity, negative/zero speeds, camera zoom/resize, multiple windows, pause and transition, no sprite or collision shift.

## B. Perception controller (presentation only initially)

Architecture: Sanity gameplay resource -> read current character and band from mechanics runtime -> ambient effect targets. Scripted events -> independent named cue timelines. Accessibility -> limit presentation. Mixer -> smoothed visual/audio parameters. Render after world lighting and before HUD/dialogue; final cinematic fade is separately intentional. No duplicate Sanity meter, no new damage/cast cost/regen model, no withdrawal, no mandatory hallucination combat or input scrambling.

Level 5 pre-Awakening: scripted study exposure uses independent transient cue strength, not actual Sanity loss or Breakdown. No power unlock, no permanent resource change; can preview with a debug slider. After awakening, use existing story flag and runtime state to enable passive Sanity effects for controlled warlock only. Switching active character recomputes passive source without interrupting scene cues. The Beyond is thinning/exposure/freeing, not generic corruption; visual cues should suggest hidden reality becoming perceptible. Red irises of the two men are actor visuals (local overlays or sprite states) and not a global red filter. Intrusions can initially be purely cosmetic: no false colliders, damaged controls, fake system messages or misleading objective/health display.

Illustrative passive levels (draft; use existing state ids, not duplicated cutoffs):
- lucid 0: neutral
- strained .2: subtle edge haze, occasional ambiguous peripheral shape
- fraying .5: whispers, slow vignette/soft color shift, transient silhouette
- breaking .8: stronger intrusions; preserve readability, no flash
- breakdown 1: presentation of actual existing Breakdown event, not a second trigger; effects fade with recovery.

Read existing state (or use existing resolver from mechanics data), not a duplicated table of thresholds. Prefer gradual blend and cooldown/hysteresis for one-shot events to avoid flicker near thresholds; passive smoothing dt-independent. Candidate event types: peripheral apparition, transient impossible vista, spatial whisper, edge tendril, temporary audio muffling. Named effects have duration, envelope, scope, priority, allowed room/condition, cooldown and deterministic seeded selection when needed. No random major intrusion during critical dialogue unless authored; reserve strong cues for scripted scenes. Separate optional sound assets; graceful silent fallback. Reduce motion/distortion/whispers settings; no strobe. Overlay strength clamped and screen readability prioritized.

Pseudocode:
```
update(dt, actor, room, script):
    ambient = actor.awakened ? profileFor(actor.sanityState) : neutral
    cues = evaluateActiveCueEnvelopes(dt)
    target = mixChannels(ambient, cues) // max or bounded union; explicit overrides
    target = accessibilityClamp(target)
    current = lerp(current, target, 1 - exp(-dt / smoothingTime))
render():
    drawWorldAndLighting()
    drawWorldPerception(current) // clipped to room; no HUD distortion
    drawHUDDialogue()
    drawIntentionalCinematicFadeIfActive()
```
Use actual awakening flag, not illustrative actor.awakened property. Channels: vignette, color_shift/desaturation, haze, distortion, whispers_gain, muffle, intrusion_alpha. Use low-cost overlay/offscreen composition and existing audio bus; no mandatory shaders or expensive per-pixel loops. Start with vignette/tint/overlay; add distortion and audio only after profiling. Fade and input lock are separate from perception intensity. Layer spatial apparitions in world coordinates or explicit screen-space edge positions; neither affects physics. Audio gain/filter reset on transition and pause according to engine policy.

Proposed script effects (not supported yet): perception {cue, duration or preset, scope, blocking:false}; perception_clear {cue or scope}; optional background_speed {target, duration}; fade {to,duration}. Use existing wait, bark, pose, npc_anim, move_to and end_level. Define cancellation/cleanup with script termination, room exit, load and scene completion. Scene-scoped effects never linger on next level. Script steps should not silently block, and cues may run while other beats advance. Existing checkpoint rules: no in-progress scripts saved, use stable checkpoint before sequence; one-shot flags commit only at safe completion, reload restarts cleanly.

## Level 5 study cue sequence (story order, not dosage model)
1. Administration: ordinary clinic, scripted prop/npc animations, no gameplay ichor item consumption.
2. Thinning: slow haze, pleasant distant feeling, brief impossible vista overlay, attenuated audio.
3. Weakness: increase muffle and vignette, existing script locks input and Evan misses chair/falls; other participants collapse via named NPC animations (placeholder poses acceptable). No actual Sanity mutation.
4. Intrusion: darkness/whispers/tendrils, white-haired man leans toward woman then Evan; eye glow is actor-local. Keep key dialogue and silhouettes readable.
5. "Sleep": explicit final fade, clean up effects and end/transition; no implied new power, no Breakdown event.

Provisional timing 2–4s onset, 3–5s thinning, 2–4s collapse, 2–4s approach plus dialogue; tune for scene pacing, not fixed. Keep the final fade until transition owns it. Use existing script runner for control locks, never lock input simply because a channel reaches 1.

## Tests and handoff
Implement A and B as independent opt-in increments, test placeholders before art. Validator: finite speeds/factors, positive tile dimensions, valid IDs/masks, allowed cue channels, duration >=0, bounded intensities, valid conditions and cue refs; update source schemas and docs, regenerate build. Regression: no metadata => identical older renders; train speed 0, slow/fast/reverse, multi-window phase alignment, 30/60/144 fps, zoom/resize, pause/load; Sanity band transitions including zero and recovery, actor switch, pre-Awakening neutral and forced study cue, simultaneous cue saturation, accessibility settings, cleanup across room/level/load and interrupted scripts, unchanged combat/resource values and no unintended input lock. Verify study ends once at Sleep, no reward, no new abilities, no resource mutation. Run validator and existing harness. Measure render overhead, report screenshots at train speed and each study stage. Existing mechanics state and actual runtime module interfaces to be inspected by Claude; no engine code or locked parameters changed here.

## Implementation status (2026-11-29, prototype)
Both systems are in `engine/prototype/index.code.html` as independent, opt-in sections ("animated background layers",
"perception"); data format in `design/rules/content-format.md`; probes in `tests/regression/level5_systems.js`;
placeholder test level `content/levels/test_level5_systems/` (train cabin, New Innsmouth study; title menu "Test: Level 5").
No Level 5 campaign content, no locked or draft mechanics value changed. Every room of every earlier level renders
pixel-identically to the pre-change build (32 renders compared, incl. the legacy Sanity overlay).

Decisions taken (open to change):
- Layer order: an extension to background entries (`"motion"`), not a second layer list. The cached backdrop is split
  into cached segments at each moving entry. Room-level `background_motion` holds speed and masks only.
- Phases: one travel distance per room feeds every layer; each layer stores its own phase wrapped to its tile period
  (bounded). Tweens integrate the speed curve exactly (same distance at 30/60/144 fps). Arrival ramps to 0 without reset.
- Camera displacement is measured from the room anchor (default room centre) using the drawn transform (V), so zoom,
  resize and the legacy camera all agree. `camera_factor` 0 = room-fixed, 1 = screen-fixed.
- Ordinary dialogue is not a pause (`in_dialogue` can opt out); the inventory and hitstop are. Motion resets on room entry.
- Perception reads Sanity only through `sanState`/`ch.bd` and Awakening through `artOpen` (the warlock's
  `art_requires_flag`); profiles are keyed by the state ids in `mechanics.rules.json`. Levels without `perception` keep
  `drawSanityFx` exactly; with it, the controller replaces that overlay (no double vignette).
- Mixer: max per channel (override cues blend toward their value), cap 0.85 on visual channels, exp smoothing.
  Ambient one-shot intrusions need the band held `min_hold_s` (hysteresis), use a seeded RNG, and never fire during
  dialogue or scripts. Scripted study cues come from the `perception` effect and ignore Sanity and Awakening entirely.
- Rendering: inside the room clip after lighting; name tags/prompts are queued after it; HUD and dialogue are drawn after;
  the cinematic fade is drawn last. Overlays use canvas composite modes (saturation, soft-light), no shaders, no per-pixel loops.
- Audio: `whispers_gain` and `muffle` are mixed and exposed (`PC.cur`) but silent: the prototype has no audio bus yet.
- Placeholders: code-drawn scenery and intrusions; NPC "collapsed" is a rotated sprite; Evan's collapse is his land frame
  laid down. All replaceable by art without format changes (`sprite` instead of `placeholder`; intrusion sprites TBD).

Measured (headless Chrome, software canvas): the animated train cabin (7 placeholder layers, 4 windows) adds about
0.7 ms per frame over the same room drawn static (last run 0.49 -> 1.17 ms); median in `info.train_draw_ms` of
`build/regression_latest.json`. Not yet optimised (e.g. one clip per layer per frame; tiles could be pre-joined).

Still open: art for scenery and intrusions; sound assets and an audio bus; whether actual Level 5 rooms keep motion across
room changes (currently reset); reduce-motion option for scenery; final cue timings and channel values (all draft).

## Level 5 integration (2026-11-29)
Both systems are verified with real art in `level5_the_study`: the air-train uses 8 sprite layers (sky, distant/mid/near
city strips, an occasional industrial strip, two airship drifts, trackside) behind three masked windows; the study uses
level cues `l5_onset`, `l5_vista`, `l5_weakness`, `l5_intrusion` with sprite intrusions from the Beyond pools
(`viewpoint` = shared + Evan for Evan's POV; Alex's pool never shown in his absence of POV). Measured (headless Chrome,
software canvas, `tests/regression/level5.js` info): train room draw 0.5 ms median, group room (16 actors + perception
layer) 0.6 ms. Still open: seam test of the painted strips at their wrap point by eye, audio bus, reduce-motion for scenery.
