# City of Shadows — Opening extension and Haven phone UI

Approved art, December 5, 2026. Companion to `Opening_Cinematic_Art_Handoff.zip`. This is a source-art handoff, not a processed atlas or engine patch. Preserve the supplied PNGs unchanged as masters. The opening extension has three new approved paintings; UI-001 has three approved boards.

## Opening extension

Insert the three new plates after the morning walk/recruitment advertisement beat and before the existing playable `prologue_party`. The approved historical narration remains unchanged. Do not move the study or reveal the Project to the boys. No added narrator lines during these shots. Use slow camera moves, crossfades, restrained ambient motion and sound. The characters and scenery are already composited; do not overlay duplicate live character sprites. Keep Evan youthful, clean-shaven and 19, with blond hair; Alex has black hair, beanie and hoodie. Preserve the aspect ratio when fitting to 1920 × 1088; modest crop or fit, no stretching. The generated plates are 1671 × 941, so do not claim native 1920 × 1088 detail.

### Proposed dialogue and staging (author review pending for exact wording)

**Afternoon — skatepark** (`opening_skatepark.png`)
Alex lands his trick and looks over at Evan. The painting shows the airborne moment; imply landing through sound or an optional cut, not a baked-in character animation.
- Alex: Yo! Tell me you saw that.
- Evan: I saw the other six attempts, too.
- Alex: Those don't count.
- Evan: Of course not.
Alex laughs and rolls away (implied through sound/cut unless using a separately approved animation).

**Sunset — overlook** (`opening_sunset_sketch.png`)
Evan sketches the skyline; Alex is nearby. Let the shot breathe.
- Alex: Dude, that's sick.
- Evan: It's not finished.
- Alex: Never is, according to you.
[Quiet beat.]
- Alex: You still coming to Walt's tonight?
- Evan: Yeah. Might as well.
- Alex: Sweet.

**Evening — approach to party** (`opening_evening_party.png`)
- Evan: You're not making me carry you home again.
- Alex: That happened like, once.
- Evan: Three times.
- Alex: Damn. You're keeping track?
- Evan: Someone has to.
Music becomes audible as they approach. Dissolve or fade into the party already underway; time has elapsed. The exterior is a cinematic impression, not an authoritative playable room layout.

### Gameplay handoff
Retain `content/levels/prologue_party/dialogue/prologue_living_room_intro.dialogue.json` and its existing starting conditions (Alex only, drunk, no combat). Existing lines:
- Alex: ...Where'd Evan go? He was right here.
- Alex: Yo. The floor's moving. That's fine. That's normal.
- Narrator: Alex is drunk. Find Evan. Talk to people with E, and press I for your pockets.
Return control to Alex through the existing prologue flow. Do not trigger the intro twice. Preserve existing rooms, flags, inventory and rooftop dialogue. Allow the opening to be skipped without breaking the prologue. Test new game, skip and direct prologue start. Avoid inventing unsupported cinematic schema or runtime IDs: consult current repository conventions.

## UI-001 — Haven phone UI

The approved visual direction is deep teal glass, brass Art Deco trim, restrained cyan illumination and legible cream lettering. Use it for text threads, timestamps, incoming calls and voicemail. The three source boards are complementary, not three alternative UI skins.

- `ui001_example_states.png` (3 columns × 2 rows): lock notification; incoming message; outgoing reply; typing indicator; incoming call; voicemail. Reference only. The example midnight timestamps, date, call history and caller names are not canon. The composer placeholder incorrectly names Alex in an Evan thread; use a neutral dynamic placeholder instead.
- `ui001_screen_templates.png` (3 × 2, reading order): lock, thread, contacts, incoming call, active call, voicemail. Crop individual templates; preserve aspect ratios and register their inner content regions. Some control outlines are baked in; avoid duplicating them with overlay icons. 
- `ui001_components.png` (irregular board, manual extraction): top two rows = short/long incoming gold-trimmed bubbles and outgoing cyan-trimmed bubbles. Third band = typing indicator, notification banner, avatar. Fourth band = accept, decline, play, pause, waveform. Next band = progress bar. Bottom = signal, battery, lock, back, send, add, more, missed-call. Extract by bounding boxes, not a uniform grid; note avatar spans multiple bands. Use nine-slice or equivalent for variable-length bubbles. Rebuild progress fill/knob as independent runtime elements as needed. 

### Production processing
The two blank/component boards are RGB with a visible checkerboard background, not real alpha. Carefully mask outside edges and holes while preserving metallic highlights and fine outlines; inspect on both light and dark backgrounds. The example board is RGBA; check stray pixels if used as reference. Do not use a blanket white-to-alpha conversion that removes cyan or gold highlights. Keep editable text, timers, message state, notifications, contact names, waveform playback progress and typing animation in the runtime. Use actual game data and dialogue; do not create new calls or story flags from the reference artwork. Keep static decorative borders separate from interactive hit areas. Test readable scaling, long messages, wrapping, overflow/scrolling and keyboard/controller input where supported.

### Opening phone integration
Use the previously approved blank held-phone close-up from the original opening package. Composite the phone UI inside its inner glass area with perspective fitting/clipping, not over the physical handset frame. Start around the approved 07:00 alarm time; the exact message timestamp is an integration choice. Show Evan: “You awake?” then Alex: “unfortunately” (lowercase). Animate the message arrival and reply, optionally typing dots. Do not use the reference sheet's 12:47 AM time or extra call events. Continue into the apartment entrance vignette. Make any audio effects and transitions consistent with existing engine support.

## Status
Art approved for all six sources. UI-001 extraction, runtime implementation and testing are pending. Exact added dialogue remains a proposal; preserve it for author review. The institutional emblem in the original opening remains unresolved and is outside this supplement. No repository changes made by this handoff.
