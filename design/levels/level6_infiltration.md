# Level 6 — Infiltration (working title)

Status: preliminary design; no implementation authorized. Author confirmed 2026-11-29 that the Blue Rose interlude transitions into Rose's first playable level, infiltrating the hospital and introducing stealth mechanics. Exact level ID, route, encounter order and ending pending the manuscript scene and author review.

## Confirmed narrative basis

See design/dialogues/interlude_01_blue_rose.md for the author's supplied dialogue. Durran has obtained one staff pass, to be left at the usual drop. Rose intends to go alone, has hospital blueprints, intends to get into the record rooms and gather evidence about the ichor study and the Project, and plans to leave evidence at her usual drop. These are intentions, not confirmation of the mission's actual outcome. Preserve the completed Level 5 fade before the cutscene; switch to Rose as playable character after the interlude, preserving Evan/Alex state.

## Proposed gameplay identity

Rose's initial mission emphasizes observation, preparation and precision. No player supernatural abilities proposed for this segment. Avoid equating stealth with continuous crouching: the staff pass creates an opportunity for access-based social stealth in ordinary areas before more restricted areas.

## Proposed reusable stealth systems (design only)

- Visibility: facing-dependent detection and line of sight, appropriate opaque geometry blocks sight, consistent logical x/y depth rather than sprite screen overlap.
- Noise: actions may generate abstract noise events; walking/running distinction if supported by current movement system. No numeric ranges yet.
- Suspicion: unaware, suspicious, investigating, alerted. A brief sighting or minor mistake is recoverable; communicate state clearly with accessible icon/animation/audio cues.
- Permissions: distinguish authorized and restricted game zones. Possessing the staff pass is not automatically universal clearance. No new inventory or security rules established as canon.
- Observation: readable patrols, obvious camera direction and safe opportunities to understand mechanics before challenging the player.
- Use level data for patrols, zones and detection parameters when implemented. Keep visibility geometry separate from visual rendering order and camera zoom. No effect on other levels unless explicitly opted in.

## Proposed teaching sequence

1. Start in a safe context where Rose can orient herself. Introduce her objective and pass/blueprint context in the order supported by the manuscript.
2. Demonstrate legitimate access through an ordinary staffed area.
3. Introduce a readable restricted boundary and a single surveillance/patrol challenge.
4. Combine previously introduced mechanics for a record-room objective.
5. Follow the manuscript's outcome and next transition; not designed yet.

The numbered sequence is a tutorial sketch, not a canonical route. Do not fabricate the location of the records, guard roster, disguises, discoveries, combat, rescue, escape or success/failure of the operation before the author supplies the scene.

## Implementation and art dependencies

Read existing engine capabilities before proposing schema changes. Reuse the Level 5 hospital kit, clinical staff, room camera, dialogue, triggers and scripted-action systems; no assumption that an existing room map represents the whole hospital. Add new service/security/records assets only if needed by the approved route. Rose character Bible and animations pending; follow character art lifecycle. Existing approved Blue Rose interlude art still to be produced. Define checkpoints and alarm recovery with the author; do not invent combat statistics or permanent consequences. Preserve all other levels. Validate and regression-test after implementation.

Next step: obtain the original hospital infiltration passage, then map narrative beats to rooms, tutorial mechanics and required art. No runtime files changed.
