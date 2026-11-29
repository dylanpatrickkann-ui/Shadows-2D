# Level 4 — Sneaking Out

Status: draft design; not an implementation brief with locked numbers.

## Agreed story and scope

Alex's first dedicated playable level follows Evan's Arkham Park visit. Alex receives Evan's call about the medical study, sneaks past his mother Crystal, and skateboards down a Haven alley toward Evan. Dumpsters, trash cans and other ordinary alley objects provide traversal obstacles. The boys meet at the end; the subsequent hospital sequence is outside this level's scope. No supernatural abilities are introduced here.

Skateboard point scoring, trick scores and combo multipliers are explicitly **deferred**. Keep them in the future-feature backlog, not in the Alpha acceptance criteria.

Design intent: Evan's levels favor curiosity and observation; Alex's favor movement, improvisation and momentum. The tone is domestic and playful before the Project storyline darkens.

## Proposed flow (to refine with author)

1. Alex's bedroom: receive the call, collect the board, optional personal-object interactions.
2. Conant residence: cross hallway/living room/kitchen and try to avoid Crystal.
3. Residential alley: introduce mounting, pushing, coasting, braking, steering in floor depth and ollies.
4. Service alley: longer traversal with bins, bags, packages, pallets and optional side routes.
5. Commercial backstreet: combine depth steering and jumping, with civilian machines as optional moving obstacles.
6. Meeting point: reunite with Evan and discuss the study.

The three alley segments may be one or several rooms; their length and spacing are playtest decisions. No countdown, mandatory combat or scoring gate. Avoid introducing unconfirmed mechanics as existing engine functionality.

## Bedroom

Respectable Haven apartment, messy teenager's room. Suggested props: rumpled bed, posters, clothes, shoes, empty bottles, tablet, schoolwork, board equipment, deodorant and a childhood photo of Evan and Alex. Optional interaction barks (draft):

- Clothes: "Pretty sure those are clean."
- Tablet: "Nope. Not happening."
- Bottles: "Should probably get rid of those."
- Board: "There you are."
- Deodorant: "Good enough."
- Homework: "Future Alex's problem."
- Photo: "Man, we were fucking tiny."

Suggested call (not manuscript transcription): Alex answers casually; Evan mentions the study, compensation and medical ichor; Alex becomes interested and asks where to meet. Confirm the exact script and offer details with the author before locking. Collecting the board before leaving is a proposed tutorial gate; preserve ownership if Alex already has it.

## Domestic stealth

Crystal is Alex's mother, not a hostile guard. Proposed behavior: moves between kitchen counter, refrigerator and living room; turns away while doing chores. Give the player readable windows of opportunity, a clear way to the exit, and safe cover behind appropriate furniture. Walking is quieter than running/jumping; no need to build a full sound simulation for Alpha. Detection indicators should be clear but unobtrusive.

Being spotted opens a short conversation rather than causing damage, a game over, or a permanent lock. Draft branches:
- "I'm meeting Evan." Crystal asks how Evan is doing; Alex can leave.
- "Getting some exercise." Gentle teasing; Crystal permits departure.
- "Just going out for a bit." Crystal asks for a clearer answer; Alex admits he's meeting Evan and can leave.

Unseen departure and caught departure both advance. An achievement for the unseen route is an optional future feature, not required. Patrols and detection must be confirmed against current engine support; prefer simple reusable state/trigger behavior if needed.

## Skateboarding and obstacles

Retain existing board control conventions and animation atlas (push, ride, ollie); verify actual capabilities before adding systems. Riding should feel distinct from running: acceleration, coasting/friction, braking, lateral floor-depth steering and jump momentum. Dismount where supported. Jump physics must distinguish ground depth (y) from height (z). Keep collision volumes grounded to the feet/wheels coordinate system. Use visible silhouettes and contact shadows so the player can judge depth.

Difficulty progression:
- Residential: clear easy low objects and learn controls.
- Service: maintain momentum, choose between low obstacles and open lanes.
- Commercial: combine steering, jumps and potentially slow service machines.
- Meeting: space to stop and transition back to dialogue.

Obstacle catalog: trash bags, small bins, trash cans, crates, delivery packages, pallets, barricades, cones, small dumpsters, full-size dumpsters, loading ramps, drains, manholes, puddles, cleaning constructs. Low objects can be jumped; full-size dumpsters should be routed around initially. Every required obstacle sequence has a viable bypass or attainable jump. Ramps, traction effects and moving constructs are optional until basic traversal is reliable. Collisions should be recoverable; exact penalties and physics are open. Optional Marks or items can reward exploration but are not required for completion. No trick scoring in this pass.

## Art requirements

Reuse Haven construction kit assets whenever compatible. Haven is 2070s-equivalent magitek with an Art Deco design language, not a retro-technology setting.

New source sheets / extraction needs:
- Residential interiors: walls, doors, cabinets, appliances, furniture, domestic clutter.
- Alex's bedroom: teenage-specific props, skateboard accessories, personal objects.
- Crystal: idle, talk, walk, chores, turn, folded arms; no fixed furniture baked into character cells.
- Alley structures: rear facades, service doors, stairs/fire escapes, pipes, conduits, vents, fences and loading bays.
- Traversal props: separate low, medium and tall obstacles, consistent perspective and anchors; alternate variants for repetition.

Use room-local x/y/z conventions and existing atlas/meta conventions. Keep foreground occluders and actual obstacles separate from background art; don't put gameplay-critical geometry into a baked backdrop. Use layers for skyline, facades, utility overlays, terrain, depth-sorted entities and atmospheric effects.

## Alpha visual experiment

Proposed vertical slice: polish the Conant interior and one representative alley section enough to establish a reusable visual standard, while keeping the rest of the level functional but provisional. First lock camera, character/prop scale, ground perspective, collision readability, floor-depth sorting and parallax behavior. Then add coherent palette, architectural variation, modular dressing, lighting/contact shadows, restrained animation and foreground occlusion. Reuse this composition workflow in earlier and later levels rather than custom-painting every room.

Do not spend Alpha time on final art for every room, exhaustive sprite variants, complex reflection shaders, elaborate trick UI or bespoke scenery that may be discarded when layouts change.

## Acceptance criteria for initial playable pass

- Alex receives the call and can leave with the board.
- Both stealth success and discovery lead to valid departure paths.
- Alex can mount/ride and traverse the alley via clearable obstacles or bypasses.
- Collision recovery and transitions cannot softlock the player.
- Alex meets Evan and the scene completes.
- Existing inventory/story state is preserved according to engine rules.
- No skateboard scoring or supernatural abilities are required.
- Visual slice demonstrates readable obstacle depth and a coherent Haven street environment.

## Open for next design discussions

Bedroom layout and exact call; Crystal's appearance and dialogue; stealth implementation supported by the engine; board control feel and obstacle dimensions; alley layout, traversal length and set dressing; meeting dialogue; which subsection receives the detailed aesthetic treatment first.

Repository discipline: this Markdown is design intent. Claude integrates engine data, registers IDs, validates and playtests; locked numeric parameters live in content data, not here. No engine or generated build files changed by this document.
