# Level 6 — Infiltration (working title)

Status: preliminary design; no implementation authorized. Author confirmed 2026-11-29 that the Blue Rose interlude transitions into Rose's first playable level, infiltrating the hospital and introducing stealth mechanics. Author clarified 2026-11-29: the infiltration itself occurs off-page in the novel. This level is an authorized opportunity to expand the adaptation with original gameplay. Exact level ID, route, encounter order, evidence and ending remain open design decisions for author review; do not treat invented gameplay as manuscript canon.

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
4. Introduce a readable restricted boundary and a single surveillance/patrol challenge, then combine it with Lockpick.
5. Combine previously introduced mechanics for a record-room objective.
6. Resolve the mission and transition consistently with the next on-page events; not designed yet.

The numbered sequence is a tutorial sketch, not a canonical route. The author has invited original gameplay design for the off-page mission. Propose details freely for review, but do not lock new discoveries, combat, rescue, escape or mission consequences without checking downstream continuity.

## Implementation and art dependencies

Read existing engine capabilities before proposing schema changes. Reuse the Level 5 hospital kit, clinical staff, room camera, dialogue, triggers and scripted-action systems; no assumption that an existing room map represents the whole hospital. Add new service/security/records assets only if needed by the approved route. Rose character Bible and animations pending; follow character art lifecycle. Existing approved Blue Rose interlude art still to be produced. Define checkpoints and alarm recovery with the author; do not invent combat statistics or permanent consequences. Preserve all other levels. Validate and regression-test after implementation.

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

After the Blue Rose interlude, Rose begins at the same New Innsmouth train station as the boys. Reuse the Level 5 `new_innsmouth_station` and `medical_plaza` room geometry, background, props and camera framing (current plaza 2x follow). Existing `pz_bin` prop (`ra_bin`, x=225, y=221.36 in current plaza) is the dead drop. Use the same prop/location in both levels; reconcile with any subsequent map polish. Prefer shared layout construction or a reusable layout source rather than two independent geometry masters; level-specific triggers, exits, party and dialogue stay separate. Do not copy the boys' study objectives, companion or admission triggers. Exact hospital entry and subsequent route remain open.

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

## Implementation status (2026-11-29)

Built as a bounded opening slice, level `level6_infiltration` (`tools/layout_level6.py`), reachable after the interlude and from
the title menu as a test entry. Station and plaza geometry are imported from `tools/layout_level5.py` (one source; the
regression probe fails if they drift). Rose's own roster: Evan/Alex inventory and marks are stashed untouched; their character
state carries through. `disabled: ["attack", "offense", "board", "powers"]` (offense = attack, Arts, toggles, assists; movement,
jump, dash, interact and utilities stay). Proposed opening lines used as written above (still proposals). Staff pass item id
`staff_pass` (proposed, `content/items/staff_pass.item.json`), granted once at `pz_bin`, flag `l6_staff_pass_found`. The hospital
doors end the slice at a clearly marked development boundary. Lockpick handler and stealth are NOT implemented; engineering
proposal: `design/levels/level6_lockpick_stealth_proposal.md`. Record: `design/levels/rose_blue_rose_handoff/INTEGRATION.md`.
