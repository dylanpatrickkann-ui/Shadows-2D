# Level 6 — Infiltration (working title)

Status: preliminary design; no implementation authorized. Author confirmed 2026-11-29 that the Blue Rose interlude transitions into Rose's first playable level, infiltrating the hospital and introducing stealth mechanics. Author initially described the infiltration as implied/off-page, then supplied an on-page hospital excerpt on 2026-11-29 covering admission, the first repository and Rose's decision to pursue a second repository. Navigation, obstacles and most gameplay are open for original adaptation; preserve the excerpt's explicit narrative anchors. Exact level ID, route, encounter order, second repository outcome and ending remain open for author review.

## Confirmed narrative basis

See design/dialogues/interlude_01_blue_rose.md for the author's supplied dialogue. Durran has obtained one staff pass, to be left at the usual drop. Rose intends to go alone, has hospital blueprints, intends to get into the record rooms and gather evidence about the ichor study and the Project, and plans to leave evidence at her usual drop. These are intentions, not confirmation of the mission's actual outcome. Preserve the completed Level 5 fade before the cutscene; switch to Rose as playable character after the interlude, preserving Evan/Alex state.

## Proposed gameplay identity

Rose's initial mission emphasizes observation, preparation and precision. Author-confirmed: Rose's attacks are disabled throughout this section. No player supernatural abilities proposed for this segment. Avoid equating stealth with continuous crouching: the staff pass creates an opportunity for access-based social stealth in ordinary areas before more restricted areas.

## Proposed reusable stealth systems (design only)

- Visibility: facing-dependent detection and line of sight, appropriate opaque geometry blocks sight, consistent logical x/y depth rather than sprite screen overlap.
- Noise: actions may generate abstract noise events; walking/running distinction if supported by current movement system. No numeric ranges yet.
- Suspicion: unaware, suspicious, investigating, alerted. A brief sighting or minor mistake is recoverable; communicate state clearly with accessible icon/animation/audio cues.
- Permissions: distinguish authorized and restricted game zones. Possessing the staff pass is not automatically universal clearance. No new inventory or security rules established as canon.
- Observation: readable patrols, obvious camera direction and safe opportunities to understand mechanics before challenging the player.
- Use level data for patrols, zones and detection parameters when implemented. Keep visibility geometry separate from visual rendering order and camera zoom. No effect on other levels unless explicitly opted in.

## Proposed teaching sequence

1. Start with Rose at New Innsmouth Station, reuse the Level 5 station and plaza geometry, and retrieve Durran's staff pass from the existing plaza garbage can.
2. Demonstrate legitimate access through an ordinary staffed area.
3. Introduce Lockpick in a safe tutorial area using a compatible locked door or container.
4. Reach the unguarded first records room and photograph the patient manifest; restore papers to their places. Teach applicable game mechanics on the approach, not by placing a permanent guard inside the room.
5. Rose learns the casualty rate and greater-than-estimated subject throughput; she decides to investigate the second repository on the second floor.
6. Final stealth objective: reach the stairs. Fade out and switch to Evan awakening in the hospital room. The second repository is not reached or searched during Rose's playable section.

The numbered sequence is a tutorial sketch, not a canonical route. The author has invited original gameplay design between the excerpt's established narrative beats. Propose details freely for review, but do not lock new discoveries, combat, rescue, escape or mission consequences without checking downstream continuity.

## Implementation and art dependencies

Read existing engine capabilities before proposing schema changes. Reuse the Level 5 hospital kit, clinical staff, room camera, dialogue, triggers and scripted-action systems; no assumption that an existing room map represents the whole hospital. Add new service/security/records assets only if needed by the approved route. Rose's base, portraits, stealth, Lockpick, cinematic and investigation source sheets, Blue Rose exterior/deck, dock environment, dockworkers and atmosphere art have been approved and handed to Claude. Runtime extraction/integration status must be checked. A lab-coat outfit matching Rose's approved Bible and camera/photography animation are newly identified requirements; do not silently use her red captain's coat inside the hospital. Define checkpoints and alarm recovery with the author; do not invent combat statistics or permanent consequences. Preserve all other levels. Validate and regression-test after implementation.

Next step: collaboratively design the original playable mission, establish the required evidence and ending against downstream novel continuity, then map rooms, tutorial mechanics and required art. No runtime files changed.

## Original gameplay expansion — preliminary proposals

A compact interconnected stealth sandbox, not a fixed corridor. Candidate progression: New Innsmouth Station; medical plaza staff-pass drop; hospital entrance; staff wing, service wing and administration as interconnected gameplay spaces; records department as the principal objective; mission conclusion. These are abstract game rooms, not a finalized hospital plan. Offer a small number of meaningful alternative paths rather than sprawling corridors.

Rose's character-specific reconnaissance may highlight authored points of interest and relevant gameplay information; frame it as professional observation, not magick. Her movement is controlled and agile; player attacks are disabled for this section. Stealth, movement, Lockpick and ordinary interactions provide the solutions. No new combat numbers or ability bindings approved.

Optional environmental storytelling candidates: internal correspondence, patient-record discrepancies, research budgets, restricted department references, staff conversations showing that ordinary employees are unaware of the Project. Required evidence advances the narrative; optional discoveries add texture. No specific revelation is canon until reviewed. Depict a legitimate functioning hospital that conceals the Project, rather than a universally sinister institution. Keep mechanics fictional, readable, forgiving and useful in later levels.

## Lockpick tutorial — author-confirmed requirement (2026-11-29)

Rose's existing utility power `lockpick` must be introduced in her first playable level. Source of truth: content/utilities/lockpick.utility.json (owner rose, locked intent: Opens locks, handler_status open; existing useUtility dispatch has no handler according to the definition), content/characters/rose.char.json (engineer, resource none, utilities lockpick, Firearms/Stealth/Blades trees). Do not introduce a duplicate utility, replace Lockpick with reconnaissance, or set combat stats. Reconnaissance remains an optional design proposal, not an existing ability.

Proposed tutorial progression:
1. Safe introduction: one compatible locked game door/container, no nearby detection challenge. Rose: "Well, that's hardly going to stop me." Show existing utility control/prompt after confirming binding.
2. Stealth application: a compatible locked passage in a fictional guard-patrol encounter; teach interaction between the utility action and suspicion.
3. Exploration: optional compatible locks on alternative paths or containers offering authored evidence or items. Required progression has a reliable route and cannot be softlocked by optional content.

Proposed Alpha interaction: contextual utility prompt, short interruptible progress action, success unlocks the target, interruption leaves it locked. Keep interaction abstract; no physical lock mechanism simulation required. Explicitly distinguish compatible utility targets from key/pass/story-gated locks. Preserve the staff pass's role in authorized access. No specific timings, consumption costs, skill checks or equipment requirements approved. Rose has no character resource; do not introduce Sanity or a new resource. Utility unlock persists consistently with existing save/flag conventions. Test success, cancellation, incompatible target, wrong character, repeat interaction, reload, and transition. Exact conditions/effects/handler and UI implementation remain open for Claude after author review; no engine or utility definition edits here.

## New Innsmouth return — author-confirmed opening (2026-11-29)

After the Blue Rose interlude, Rose begins at the same New Innsmouth train station as the boys. Reuse the Level 5 `new_innsmouth_station` and `medical_plaza` room geometry, background, props and camera framing (current plaza 2x follow). Existing `pz_bin` prop (`ra_bin`, x=225, y=221.36 in current plaza) is the dead drop. Use the same prop/location in both levels; reconcile with any subsequent map polish. Prefer shared layout construction or a reusable layout source rather than two independent geometry masters; level-specific triggers, exits, party and dialogue stay separate. Do not copy the boys' study objectives, companion or admission triggers. Hospital entry must use a staff ID scanner and guard, who accepts the pass and waves Rose through. Subsequent navigation remains open.

Level 5: Evan can optionally inspect the can, notices a medical pass, dismisses it as none of his business and leaves it. See design/dialogues/level5_the_study_new_innsmouth.md. Rose's pass must be available independently of whether Evan inspected the bin.

Level 6 proposed opening dialogue and objectives:
*Rose arrives at the station.*
ROSE (thought): Alright, Durran. Let's see what you've got for me.
Objective: Retrieve the staff pass.
*Rose interacts with the same plaza bin.*
ROSE: Perfect.
Acquire Staff Pass (key item; reconcile ID and inventory policy with registry). Objective: Enter the hospital. No real-world access or lock details; abstract game permissions only. One-time acquisition, no duplicate reward after reload. Preserve pass for intended admission, with a separate progression flag if needed. Do not grant universal clearance. Rose's dialogue and item presentation are proposals, not manuscript text. No new art needed for the reused outdoor layout.

Implementation pending: coordinate with Claude's Level 5 build, update layout generator and executable data together for Evan's observation; later build Rose's level with shared spatial layout and distinct story state. No executable files changed by this design update.

## Attack restriction — author-confirmed (2026-11-29)

Disable Rose's attacks for the infiltration section, including basic attacks and any offensive abilities that could bypass the restriction. Use the existing per-level player `disabled` mechanism (`attack`) and verify its actual coverage before integration; do not alter Rose's permanent character stats, skill trees or equipment. Lockpick remains available. No required combat, takedown or attack-based puzzles. Detection consequences and noncombat recovery remain open design decisions. Test that attack input cannot damage targets or circumvent stealth, while movement, utility and interaction remain functional. Scope the restriction to this section and restore normal capabilities when a subsequent level explicitly permits them. No runtime changes yet.

## Hospital manuscript anchors — supplied 2026-11-29

Source: author-provided passage beginning "Rose tensed as the ID passed beneath the scanner" and ending "And saving countless lives." This is the current authority for the hospital sequence; earlier design suggestions yield to it.

- Rose wears a lab coat and carries a camera within its folds. The ID passes beneath a scanner; the guard merely nods, exchanges an anemic greeting, and waves her through. Do not require a bypass puzzle at admission.
- The primary office and record-keeping center is on floors above and has security she cannot bypass. Do not present this as an achievable alternate route or Lockpick target.
- First target: less heavily defended admittance and discharge records. Small dark records room, filing cabinets lining both walls, explicitly unguarded. Rose enters as if doing her duties. Finds new arrivals/patient manifest and photographs records. The work takes ten minutes in the novel; gameplay duration/compression is provisional. No actual casualty figures supplied. She is horrified by the casualty rate, and realizes they are processing more test subjects than Durran estimated, suggesting greater desperation and less time than hoped. She replaces every scrap of paper before leaving.
- "First target down. One more to go." Second repository on the second floor; to her knowledge, contains more detailed reports of initial intake, plus maintenance and material information critical to deciphering Project Seven. Only the first repository was in the original plan. Rose chooses to go further, motivated by saving countless lives. The excerpt ends before she reaches the second repository. No successful collection, capture, rescue, escape or outcome is established here.

Adaptation proposals: make the first repository a quiet investigation beat, with cabinet/manifest selection and abstract camera interaction; compress the ten-minute duration through presentation rather than imposing a ten-minute real-time wait. Use the discovered evidence to update the objective to the second repository. Preserve Rose's growing urgency and moral decision. Place Lockpick tutorial and abstract stealth gameplay at suitable game obstacles without contradicting accepted admission, unguarded first room or inaccessible upper floors. No real-world procedural detail needed. Exact dialogue, evidence presentation, challenge locations, timing and alarm rules remain provisional.

Additional art: lab-coat Rose outfit reference then selected locomotion, stealth, utility, ID and investigation animations; portable camera prop, photographing pose, filing cabinets and paperwork, dim records-room environment. Reuse existing hospital kit and generic staff where appropriate. Character appearance remains governed by approved Rose reference; costume change is scene-specific. No new executable changes in this update.

## Implementation status (2026-11-29)

Built as a bounded opening slice, level `level6_infiltration` (`tools/layout_level6.py`), reachable after the interlude and from
the title menu as a test entry. Station and plaza geometry are imported from `tools/layout_level5.py` (one source; the
regression probe fails if they drift). Rose's own roster: Evan/Alex inventory and marks are stashed untouched; their character
state carries through. `disabled: ["attack", "offense", "board", "powers"]` (offense = attack, Arts, toggles, assists; movement,
jump, dash, interact and utilities stay). Proposed opening lines used as written above (still proposals). Staff pass item id
`staff_pass` (proposed, `content/items/staff_pass.item.json`), granted once at `pz_bin`, flag `l6_staff_pass_found`. The hospital
doors end the slice at a clearly marked development boundary. Lockpick handler and stealth are NOT implemented; engineering
proposal: `design/levels/level6_lockpick_stealth_proposal.md`. Record: `design/levels/rose_blue_rose_handoff/INTEGRATION.md`.

## Confirmed playable endpoint — author clarification

This section overrides earlier uncertain route and ending notes. Rose enters with the staff pass, reaches the first records room, photographs the manifest, learns the casualty rate and Project throughput, and restores the papers. She decides to investigate the second repository on the second floor. Her final playable objective is **Reach the stairs**; use this approach as the final stealth challenge. On reaching the stairs, fade out and switch to Evan's hospital awakening.

Do not build or search a second repository in this section. Rose later encounters the escaped boys while on her way toward that repository; her intervening movement happens offscreen, and the encounter is presented from Evan's viewpoint during his escape. Do not add a separate playable discovery or rescue ending for Rose. Hospital navigation and specific obstacles remain to be designed. This clarification establishes narrative scope, not completed runtime implementation.


## Implemented hospital slice

The generated Level 6 route extends from the existing station and plaza through shared reception, staff corridor, records patrol, manifest investigation, stair approach and safe landing. The staff break room and supply room are optional. The landing cuts to a short playable Evan awakening scene in the hospital subject room. The escape sequence begins after the development boundary.

The adaptation uses existing clinic art and a grayscale hospital outfit placeholder for Rose and Evan. Rose uses existing retrieval and Lockpick poses, and the manifest photo uses a white flash. Cabinet, scanner and Alex reclining presentations are provisional. The existing ichor vial item still carries its open restoration value and usability status. The two visible pickups reuse the interior red-vial sprite. The one-time transfer hook remains available for the later authored dialogue.

Guard ranges, timing, suspicion and Lockpick duration are provisional gameplay tuning. The generated content owns the timing. No combat stats changed.
