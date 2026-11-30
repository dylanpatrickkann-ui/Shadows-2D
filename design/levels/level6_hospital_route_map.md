# Level 6 — Hospital route map

Status: proposed spatial design; author requested a complete map with exactly two optional rooms, including one locked room for extra Lockpick practice. Narrative endpoint confirmed: first records room → decide to investigate upstairs → stairs → cut to Evan. No runtime changes or numeric stealth parameters.

Companion authority: [Level 6 infiltration](level6_infiltration.md). This is an abstract game map, not a real hospital security plan.

## Topology

Solid arrows show required progression; dotted connections show optional detours. All interior passages are traversable in both directions unless the final transition has fired.

```mermaid
flowchart TD
    A["Hospital admission: pass and guard"] --> B["Staff corridor: orientation"]
    B -.-> O1["Optional 1: staff break room"]
    B --> C["Service vestibule: Lockpick lesson"]
    C --> D["Records corridor: first patrol"]
    D -.-> O2["Optional 2: locked supply room"]
    D --> E["First records room: photograph manifest"]
    E --> D
    D --> F["Cross corridor: final stealth"]
    F --> G["Stairwell: cut to Evan"]
```

The existing station and medical plaza precede admission and retain their shared Level 5 geometry. Do not rebuild them.

## Physical arrangement and sightlines

Admission feeds into the southern end of a staff corridor. Break room opens west from it; the service vestibule lies at the northern end. Past the vestibule, the records corridor runs east–west: optional supply room opens south near the entrance; first records room sits at its west end; cross corridor is at its east end. Stairs are reached from the far end of the cross corridor.

Make the corridors bend between patrol spaces. Doors and actual wall corners provide occlusion; decorative screens do not block sight unless explicitly given matching collision/visibility geometry. Each doorway should have a safe place to observe before stepping out. No surveillance or guard inside the first records room.

## Required rooms and beats

### Hospital admission

Guard accepts Rose's staff pass at the scanner, nods and lets her through. No admission bypass puzzle and no Lockpick target on this door. Use Rose's lab-coat disguise. Objective: Find the admittance records.

### Staff corridor

Safe introduction to normal staff movement. Wayfinding points toward Admittance Records and stairs. Ordinary employees are doing legitimate hospital work; do not make every worker a hostile guard.

Break-room doorway is visible early. Main route remains obvious at the corridor's far end.

### Service vestibule — mandatory Lockpick tutorial

Quiet alcove between the staff and records corridors. A locked internal service door blocks the game route, with no patrol looking into the tutorial space. This is a proposed adaptation obstacle; staff pass grants admission, not every service lock.

Teach Rose's existing Lockpick utility with a contextual prompt and abstract progress action. Cancellation leaves the door locked; success opens it persistently. No consumable lockpicks, resource cost or permanent failure proposed. Clearly distinguish the compatible door from pass/story gates.

Rose can inspect the locked door before committing. No new utility or exact input binding invented.

### Records corridor — first stealth application

One patrolling security NPC walks between the service junction and the cross-corridor end. The patrol's turn and pauses are visible from the vestibule. Recesses and solid corners provide readable cover. Travel toward the first records room during the opening.

Supply-room entrance is in a recessed pocket near the vestibule, off the patrol's direct sightline. Players can step back into safety before trying its lock. It exercises timing their approach and returning to cover without making the lock action a surprise detection trap.

### First records room — required investigation

Small, dark, unguarded room with filing cabinets along both walls. Door is unlocked. Rose enters as if doing her work.

Interactions:
1. Locate the new-arrivals/patient manifest.
2. Photograph it with the camera.
3. Learn the casualty rate and larger-than-expected subject throughput, without inventing exact figures.
4. Restore every document before leaving.
5. Decide to inspect the second repository upstairs. Objective changes to Reach the stairs.

Compress the novel's ten minutes through a short transition. No ten-minute real-time wait. No patrol enters and interrupts the canonical unguarded room.

### Cross corridor — final stealth challenge

A second guard watches the approach to the stairs, alternating between observing the corridor and attending a workstation. A solid corner and a supply trolley provide authored waiting positions; only the corner is guaranteed occlusion unless trolley geometry explicitly supports cover.

Player observes the turn, moves to the next safe position and passes while the guard is occupied. This combines observation, timing and movement learned earlier. No combat, takedown, power or optional-room reward required.

Stair access is visibly signed from the junction. It can be inspected earlier, but the scene transition requires completion of the records investigation and document restoration. If reached early, Rose notes that she still needs the admittance records; do not claim the stairs are physically locked or require an invented key.

### Stairwell — level endpoint

Safe landing beyond the final sightline. With records complete, arrival triggers one-time fade and transition to Evan awakening in the hospital room. No second-floor exploration or second repository map. Rose's later journey and encounter with the boys occur offscreen until Evan's escape scene.

## Exactly two optional rooms

### Optional 1 — staff break room, unlocked

Off the initial staff corridor. Small counter, kettle/coffee machine, table, chairs, noticeboard and a resting employee.

Purpose: exploration and a calm contrast to restricted areas. Optional observations about mundane shift work make clear that ordinary staff do not necessarily know about the Project. A noticeboard can provide ordinary records-department directions, duplicating required wayfinding rather than withholding it.

No required clue, key, objective flag or exclusive resource. No extra exit or secret room.

### Optional 2 — supply room, locked

Off the records corridor, after the required Lockpick lesson. Same compatible lock presentation and cancellation rules, now approached in a patrol-controlled space. Once inside it is safe, with no surprise occupant.

Contents: shelves, linen, sealed medical cartons, spare routine equipment and a maintenance checklist. Optional inspection can reveal ordinary machinery upkeep, not a new Project revelation.

Reward: practice, environmental detail and a safe place to pause. No required key, pass, upgrade or inventory reward. If a tangible reward is added later, use an approved existing item and balance it separately; none is established here. Door remains open after successful unlock and across reload according to normal persistent state.

## Objectives and progression

1. Retrieve the staff pass (existing outdoor opening).
2. Enter the hospital (accepted ID scan).
3. Find the admittance records (Lockpick lesson and first patrol).
4. Photograph the manifest and restore the records.
5. Reach the stairs (return along records corridor and pass final guard).
6. Fade to Evan awakening.

The optional rooms never advance or gate these objectives. No second repository investigation is implied.

## Checkpoints and failure proposal

Save at safe admission interior, after the required service door is unlocked, and after records are restored. Save only at settled control states, not during photographs, document restoration, detection or fade.

Detection resets to the latest safe checkpoint with the same authored patrol initial state. Avoid permanently locking a route, consuming unique resources, duplicating optional rewards or saving a captured state. Exact suspicion/recovery rules remain for engineering review; no new pursuit/combat system required by this map.

Both optional rooms are safe when entered. Final route must remain possible if both are skipped. Before records completion, stairs do not trigger an ending; afterward the transition fires once and preserves Evan/Alex story state.

## Asset reuse and additions

Reuse existing clinic walls/floors/doors, desks, shelves, cabinets, staff, lights and signs where visually suitable. Reuse approved Rose art for extraction candidates, but hospital movement needs her lab-coat outfit rather than crimson captain coat. Break-room furniture can use general interiors. Supply room uses existing cabinet/shelf props and simple cartons/linen.

Needed scene-specific assets or checks:
- Rose lab-coat locomotion, photographing and appropriate Lockpick poses.
- Camera prop; manifest/papers; open/closed filing cabinet states.
- ID scanner, contextual compatible-lock marker, records/stair signage.
- Break-room kitchenette pieces and supply-room dressing, audited before commissioning.
- Patrol actor locomotion and clear facing/attention states.
- Stairwell entrance/landing and final transition framing.

Do not create additional optional rooms or a second-floor map in this package.

## Integration acceptance

- Staff pass produces accepted admission; no bypass challenge.
- Required Lockpick lesson is safe; optional supply lock repeats it.
- Exactly two optional rooms; both skippable.
- First records room stays unguarded and unlocked.
- Photograph and restoration both required for final transition.
- Stairs can be found early without allowing the records objective to be bypassed.
- No mandatory combat, optional Art, consumable or optional-room reward.
- Test lock cancel/retry, unlock persistence, patrol sightlines, checkpoint reload, records interaction repetition, early stairs visit and one-time Evan transition.
