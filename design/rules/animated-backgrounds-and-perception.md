# Animated backgrounds and perception — Alpha technical outline

Status: proposal, not engine implementation. Level 5 is the first demonstration; Level 4 remains the vertical slice awaiting author playtest. No changes to existing Sanity balance or earlier levels.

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
