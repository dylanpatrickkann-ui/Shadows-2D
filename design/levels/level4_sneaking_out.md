# Level 4 — Sneaking Out

Status: approved narrative and art direction; traversal layout and parameters remain draft for playtesting. This revision supersedes the earlier kitchen stealth route and afternoon setting. See design/rules/camera-and-interior-scale.md, design/rules/room-lighting.md and the Level 4 Art & Design Handoff archive for the approved source art and detailed integration notes. Claude owns engine integration and locked numeric content.

## Scope and narrative

Alex's first dedicated playable level after Evan's Arkham Park visit. Nighttime in Haven. No combat, supernatural abilities, repair/crafting mechanics, trick scoring, combo meters or advanced tricks in this level. The latter features remain potential future additions.

- Alex examines a discarded Bayze stereo at his desk, identifies the broken variable capacitor, opens his window and accidentally sprays Darcy with Sword Bodyspray when she enters. Darcy tells him Crystal needs help behind the bar.
- Evan's phone message about the study (5,000 compensation and medical ichor) gives Alex an excuse to avoid his obligations. Collect/equip hoodie and board; preserve existing inventory ownership.
- Cross the compact upstairs hallway. Optional father's photo interaction, exact Alex line: "A photo of Dad. I... I wish I could remember him."
- Darcy, about 23, slightly taller than Alex, dark-haired, wearing a spring dress, compares dresses at her mirror. Alex asks her to cover for him. Preserve the manuscript's sibling banter ("You didn't see me"; "Yo, you owe me for last week"; "Okay, then you owe me for the last twenty years"; "Deal. Like I said, you didn't see me.").
- Return to Alex's bedroom and exit through the open window. Descend fire escape ladder and drop onto dumpster. Its lid collapses in a scripted comedic event. "Of course. Trash goes in the trash can." Alex climbs out, shakes off refuse, silences his phone and boards.
- Skate through alley, experience relief and freedom. In a quiet unobstructed stretch near the end, slow to a stop and look back: "Not like last time." Then "Yeah, this'll be different." Resume ride toward Evan.
- Meet Evan to discuss the study and transition toward New Innsmouth Hospital. Exact meeting location/dialogue remain open.

No mandatory stealth patrol, direct confrontation with Crystal, detection minigame or failure timer. The avoidance is narrative; optional staircase bark can discourage going downstairs. Exact scene timing, dialogue adaptations and flags to be authored against existing scene/level format.

## Environment direction

Alex's compact bedroom (already reported assembled in screenshots): messy bed, secondhand furniture, disassembled Bayze stereo, warm desk lamp as initial only active light, cool ambient shadows, closed-to-open window, hoodie on chair. Stereo inspection only, not a repair minigame. Keep already-integrated bedroom intact unless a specific issue is found.

Darcy's room: similar architectural scale and family economic background; bright artificial warm light, nighttime city outside, made bed, mirror, wardrobe, dresses, books slightly uneven, restrained lived-in clutter. Hallway: warm sconces, runner, console, photos, stairs down to bar. Reuse residential architecture, furniture and décor under generic reusable IDs. Father's photo is a specific story prop; use approved initial hallway portrait as candidate, avoid inventing lore from optional generated photo variants.

Fire escape: modular facade, metal landing, ladder, railings, night lighting. Scripted window transition and ladder/drop sequence acceptable for Alpha if general climbing isn't implemented. Keep separate props and collisions. Dumpster closed -> impact/collapse -> persistent collapsed state; scene lock released after recovery, no damage or repeat collapse on re-entry. Keep debris cosmetic unless intentionally authored otherwise.

Use canonical Alex reference supplied by author (blue-grey beanie, charcoal hoodie, distressed blue jeans, black/white sneakers, wolf board). T-shirt before equipping hoodie; special animation source frames need manual assessment, cleanup, and normalization; avoid baking duplicate furniture into world sprites. Existing core atlas is authoritative. No replacement by general animation concept sheets. Defer individual sprite assessment tool to backlog.

## Nighttime ride — provisional geometry

Goal: feel of freedom, readable forward motion and a character beat, not a trick course. Three short sequential alley segments may be individual rooms or one continuous scrolling map. Approximate test widths: residential 960 logical px, service 1280, opening street 960; tune after measuring actual board speed and camera span. Use established logical floor coordinates, normalized depth bands here rather than fixed y values: rear = 0.2, middle = 0.5, front = 0.8 of walkable depth. These are design targets, not schema fields. Give clear space at each spawn and exit. Position x values are provisional room-local feet/ground anchors, not final collision boxes.

### A — Residential alley (learn)
- x 0–200: clear launch and board mount after dumpster recovery.
- x 280, middle: one low trash bag; teach ollie with room to bypass.
- x 480, rear: low pallet; alternate depth route.
- x 660, middle: small cardboard box; teach jump or steer.
- x 820, rear: full dumpster; steer rather than require a jump.
- Clear run-out to exit. Side facade, lit windows, pipework, occasional foreground framing; no obstacle hidden by an occluder.

### B — Service alley (flow)
- x 0–180: entry run-up.
- x 240, middle: low crate.
- x 430, front: tipped trash can.
- x 610, rear: tall dumpster.
- x 800, middle: low pallet/box cluster, only if measured jump width permits; otherwise separate or lower.
- x 1000, front: short barrier, bypass on rear/middle.
- x 1150 onward: clear exit. Optional small ramp only if current physics support a reliable launch; no required grind or trick.
- Service doors, vents, fences, loading areas; warm wall lamps and cyan magitek accents. Distinguish decorative clutter from collidable objects.

### C — Opening street (release and reflection)
- x 0–160: clear entry.
- x 240, rear: small bin; optional low curb jump at x 400, middle, provided tested clearance.
- x 520–960: clear unobstructed narrative stretch. Trigger deceleration/stop in a safe zone only after grounded, avoid interrupting an ollie. Alex looks back, delivers guilt/resolve lines, then player resumes control.
- Open a view toward Haven skyline, fewer wall obstructions, music/ambience can soften for the pause. No forced camera close-up if it compromises framing. Transition to meeting area once player continues. Meeting staging pending.

### Obstacle and movement rules
- Reuse existing skateboard input bindings and movement state machine; verify available mount/push/coast/brake/dismount/ollie support. No competing controls.
- Momentum matters: accelerate with pushes, coast with gradual drag, brake on demand, retain forward motion during ollie, steer across ground depth. Keep world y depth and z height distinct.
- Low obstacles should be comfortably clearable at ordinary riding speed. Medium objects are optional or bypassable; tall dumpsters and barriers primarily steer-around. Actual collision height/width and lane occupancy must be tested against jump trajectory; no relying on art sheet labels for physics.
- At every cross-section preserve a traversable depth path wider than Alex's collision footprint plus margin, or a tested attainable jump. Never demand a trick. Low-speed novice route and fast clean route both valid.
- Collision can slow or dismount Alex with short recovery; no punitive reset, HP loss, or lost board for ordinary mistakes in this tutorial. If dismounted, allow remount in safe space. No timers, points, mandatory collectibles or score UI.
- Maintain a consistent camera scale outdoors, forward visibility sufficient to react, contact shadows and visible obstacle silhouettes. Optional later lookahead; do not require it for Alpha. Decorative puddles and reflections have no traction effect for now.
- Layer skyline, walls, infrastructure, ground, depth-sorted obstacles/actors, foreground, effects. Use dynamic lighting; avoid duplicating baked light when extracting reference boards. Foreground occlusion must not conceal upcoming gameplay geometry.
- Optional barks while riding may use manuscript lines, including "And money and drugs." Do not constantly interrupt movement. Main guilt beat is the only required stop.

## Implementation sequence and tests
1. Integrate Darcy and hallway; verify photo exact line, warm interior with night exterior, dialogue/exit progression.
2. Connect bedroom window -> fire escape -> dumpster. Test scripted sequence once, state persistence, safe recovery, no input lock after scene.
3. Prototype one residential alley with existing board controls and placeholder collisions. Verify geometry and frame pacing before dressing remaining segments.
4. Expand service alley and opening street; playtest slow and fast routes, jumps, steering, collision recovery, remounts, room transitions and final narrative stop. Test at supported camera zooms without changing physics.
5. Author meeting scene after author review; validate and run regressions. Existing art, registry and generated builds follow repository conventions.

Open values: actual room widths/depths, collision dimensions, acceleration/braking/jump values, precise asset placements, meeting scene, optional cinematic/audio effects. All numbers above are provisional design proposals, not locked mechanics. No engine or content changes in this document.
