# Codex implementation handoff — Level 6 hospital infiltration

## Task

Implement the hospital portion of Rose's Level 6 from the current opening at New Innsmouth through the stairwell endpoint. This is an implementation brief, not a request for more planning. Work in the existing Shadows-2D repository; preserve concurrent work, use a task branch, and deliver code/data changes with meaningful tests and a reviewable commit/PR. Do not merge to main unless separately instructed.

Read any applicable AGENTS.md and CLAUDE.md, then inspect actual code before choosing schema changes. You are authorized to make routine engineering choices, introduce the minimal reusable Lockpick/stealth support and choose clearly marked provisional tuning. Do not stop for approval on reversible implementation details. Preserve narrative constraints below. No combat-stat changes.

## Read first

- design/levels/level6_hospital_route_map.md — current consolidated room layout and optional-vial rules.
- design/levels/level6_infiltration.md — manuscript anchors and stair endpoint.
- design/levels/level6_lockpick_stealth_proposal.md — engineering starting point, not proof of implemented systems.
- design/levels/rose_blue_rose_handoff/INTEGRATION.md — actual prior integration and visual debt.
- design/dialogues/interlude_01_blue_rose.md; design/dialogues/level5_the_study_new_innsmouth.md.
- design/rules/content-format.md; design/rules/camera-and-interior-scale.md; design/rules/room-lighting.md; design/rules/character-art-lifecycle.md.
- tools/layout_level6.py; tools/layout_level5.py; tools/proto_map.py; tools/schemas.py; tools/validate.py.
- engine/prototype/index.code.html — edit this, never embedded playable index directly.
- content/levels/level6_infiltration/; content/utilities/lockpick.utility.json; content/characters/rose.char.json.
- content/items/ichor_vial.item.json (verify actual name/path); inventory, item stacking, roster and checkpoint code.
- art/atlases/prototype/atlas_meta.json; level5_kit.json; haven_dock_kit.json; interior_kit.json.
- tests/regression/level6.js and harness.py.

Later author clarifications in the route map override earlier suggestions of second-repository exploration, same-floor repository, rewardless supply room or continued development boundary at the hospital doors.

## Existing foundation to preserve

Rose interlude branch has been merged to main. Rose atlas, dock/Blue Rose/cast outputs and interlude are available; do not recreate them. Current Level 6 station/plaza opening imports shared Level 5 geometry and awards staff_pass once at pz_bin. Rose has separate story-party inventory; Evan/Alex state is stashed and restored. Offense disabled; her utilities must remain usable.

Keep station/plaza shared, preserve exact interlude spoken dialogue and Level 5 Sleep transition. Extend existing generator, not independent handwritten copies of generated level data. Inspect generator ownership comments: tools/layout_level6.py owns its levels/dialogue and related flags/items. Edit generator and regenerate outputs together.

## Playable scope and room connections

Retain outdoor opening. Replace hospital-door development boundary with accepted ID admission and hospital traversal.

1. Reception: reuse Level 5 intake reception geometry and props through shared layout construction. Identify actual reception builder; refactor lightly if necessary without visual drift in Level 5. Guard/scanner accepts the staff pass; no bypass puzzle. Distinct Rose dialogue, exits and NPC setup.
2. Staff corridor: L-shaped; entry at bottom, optional break room left near entrance, turn right at top, service door at far right in safe recessed alcove. No detection pressure during lesson. Visual concept approved in conversation; generated mockup is not currently a guaranteed git asset. Use this written layout without blocking on image retrieval.
3. Service vestibule: part of staff corridor; mandatory compatible locked service door teaches Lockpick. Staff pass is not universal access.
4. Records corridor: east–west hall; entry lower right behind solid return wall. Optional locked supply door recessed nearby on lower wall. Required records room at far left. Open stairward branch on upper wall near middle. Deep solid-sided alcove provides intermediate safe cover. One guard patrols west/east, pausing and turning at ends.
5. First records room: unlocked and unguarded. Small rectangle, entrance bottom, filing cabinets both side walls, table center with clearance both sides, clerk desk rear. Older files left; recent-arrivals drawer right rear.
6. Final corridor: dogleg from south entry north, turn east, then north to stairs. Entry corner and middle solid-sided recess are safe waiting places. One guard at upper-wall workstation alternates looking down corridor and checking terminal. Two staged crossings are possible with normal walking.
7. Stairwell: small safe landing, stairs upward, no challenge or optional door. With records restored, stepping inside ends Rose segment and cuts to Evan.

Exactly two optional rooms:
- Unlocked staff break room: calm, kitchenette/table/chairs/resting employee; no required clue.
- Locked supply room: existing pre-generated assets ONLY, including existing vial art. No bespoke assets, special animation or unique item. Two independently collectible ichor vials on reachable visible surfaces.

Supply rewards are optional and never required to pass the level. No additional side rooms, second-floor map or second repository.

## Required investigation and story

First records room:
- Inspect relevant drawer and lay manifest on table.
- Photograph papers.
- Convey high casualty rate and larger-than-expected subject throughput without inventing numbers or extra Project revelations.
- Restore every page and close drawer.
- Rose decides to investigate second repository upstairs. Objective: Reach the stairs.

Ordinary staff are not universally hostile/conspiratorial. First records room stays unguarded; no surprise search or forced combat.
Compress ten-minute manuscript work into a short authored sequence; do not require ten real minutes.
Early stair visit must not bypass records. Give reminder, return control; stairs aren't secretly key-locked.

After stair arrival fade to Evan awakening. Rose does not search second repository. She meets escaped boys on her way there, later from Evan's viewpoint.

Use existing supplied lines when available. New connective/tutorial text should be concise, marked as adaptation/provisional in design notes; never claim it is verbatim manuscript.

## Minimal Lockpick implementation

Reuse existing utility id lockpick and ownership. Contextual interact prompt; no new key required. Prefer tap to start, movement/cancel to interrupt; make tuning data-driven and marked provisional, not author-locked.

Only data-declared compatible locks work. Never bypass pass/key/story gates.
Show clear progress and ready/loop/recovery poses from existing Rose atlas where usable.
Cancel leaves lock closed with no cost; retry allowed. Success sets persistent unlock state once; re-interacting opens/traverses normally.
No consumable lockpick item, resource or minigame.
Works with offense disabled. Do not blanket-enable powers to enable utilities.

Mandatory service lock is safe. Optional supply lock repeats the lesson after navigating patrol space; recess itself occludes observation. Implement consistent reach and eligibility checks. No label-only security.

## Minimal stealth implementation

Opt-in per level/room so earlier levels remain unchanged.
Two observer archetypes suffice: corridor patrol; stationary guard with alternating workstation/watch facing.
Use logical floor-space positions and facing-dependent line of sight against real solid/occlusion geometry. Keep draw order, camera zoom and sight geometry independent.
No crouch, noise simulation, new stealth skill tree or investigation AI required for this slice. Do not build every feature from the earlier proposal.
Provide a short visible suspicion buildup that can recover when sight breaks; distinct non-color-only alerted cue. Choose provisional data tuning so ordinary walking crosses during reliable openings.
Final detection returns Rose nonviolently to latest safe checkpoint. No combat or takedown.
Checkpoints only at settled safe states: admission, mandatory unlock completed, records restored. Do not save running scripts, lock progress or transient suspicion.
No observer in records room or optional rooms. Decorative trolley is not cover unless geometry intentionally supports it; use solid recesses for guaranteed cover.

## Optional ichor persistence and future handoff

Use existing ichor_vial item and restoration values. Two separate pickup identities with one-time flags; support zero, one or two collected.
Existing addItem/inventory semantics must be inspected: if they deduplicate item ids, do NOT simply call addItem twice. Implement compatible quantity handling or the smallest existing-model-compatible inventory solution that preserves all other items, use/display/save behavior. Do not create duplicate vial item types just to hold two units.

Keep these vials in Rose's inventory across the stair cut. Do not give them to Evan immediately: author said she gives them later, but the exact dialogue beat is not yet assigned.
Record collected/pending/transferred state with repository-convention flags/data. Prepare and test a one-time transfer hook suitable for that later event: remove only remaining designated reward quantities from Rose and add matching quantities to Evan once. No unrelated inventory transfer, no free replacements. Account for any legal use/drop if supported; do not mint consumed vials.
Detection recovery, checkpoint/reload and roster transitions must keep pickups and inventory coherent. A snapshot restore may roll both back together; never preserve one side while resetting the other.
Keep pending state through story-party changes; don't register a gameplay transfer trigger at an invented scene.

## Evan awakening boundary — complete what is concrete

Inspect whether Evan awakening already exists in current main before adding anything.
If present, wire to it preserving his prior character/inventory state.
If absent, add a minimal, clearly identified awakening entry scene: dark hospital subject room, Evan hospital-clothes visual if available, Alex resting in second bed, basic fade/waking beat consistent with the supplied scene plan. End at an explicit development boundary before exploration/rescue rather than inventing the full escape. It must visibly switch to Evan and preserve Rose's pending reward state.
Do not end at the stairs with only an unconnected TODO if a small destination scene can make the cut reviewable. Do not claim full hospital escape is implemented.

## Art policy

Reuse clinic and interior kits, approved Rose atlas and generic staff. Do not generate images in this implementation task.
Supply room: strictly existing art.
Rose lab-coat art is a known gap; inspect latest assets first. If unavailable, use a clearly documented temporary lab-coat stand-in derived from available suitable frames, or an unmistakably provisional placeholder. Never silently portray the red captain coat as the final hospital disguise. Don't block functional implementation on new art; isolate outfit selection for later replacement.
Similarly document provisional cabinet/photograph/paired poses; no false frame approval.
Preserve no_mirror Xeras constraints if touching shared render code, though he is not required in this slice.

## Work order

1. Inspect current branch/status and establish baseline checks; preserve existing work.
2. Extend generator/shared reception; assemble all rooms, doors, cover and interact areas.
3. Add opt-in Lockpick with tests.
4. Add minimal observers/suspicion/checkpoint recovery with tests.
5. Add investigation, optional pickups and persistent pending transfer state.
6. Add final stairs/Evan cut and explicit destination boundary if needed.
7. Validate, rebuild, regression-test and visually check traversal if browser/runtime available.
8. Update TRACKER.csv, relevant design implementation record, content-format/schema docs for actual additions and art debt. Don't turn provisional tuning into locked canon.
9. Commit, open reviewable PR with summary, checks and limitations; no automatic merge.

## Acceptance tests

- Existing interlude, outdoor opening and shared station/plaza geometry preserved.
- Reception copied via shared source; staff pass accepted; no admission puzzle.
- Required service lock: start/cancel/retry/success/repeat/reload, incompatible lock and wrong-owner checks; no resource changes.
- Optional supply lock uses same mechanism; exactly two pickups with correct quantity.
- Safe pockets genuinely block line of sight at all supported camera zooms.
- Guard facing/turn cycle readable; early glance recoverable; full detection resets without stuck input or combat.
- Records room unlocked/unguarded. Photograph alone does not finish; restoration does.
- Early stairs cannot finish; restored records + safe landing finishes exactly once.
- Skip both side rooms and complete using normal movement, no optional Art.
- Zero/one/two vials remain coherent across detection, save/reload, roster changes and stair cut.
- Future handoff hook transfers once, removes source quantities, preserves unrelated inventory, and never fabricates consumed/missing rewards.
- Evan cut selects correct hero and existing state; Rose inventory remains stashed.
- Restart/checkpoint never duplicates pass, vials, evidence effects or completion.
- Earlier level regressions unaffected.

## Validation and delivery

Run current generator(s), then python tools/validate.py, python tools/build_registry.py, python tools/build_prototype.py and python tests/regression/harness.py run. Run relevant validator/system tests. Follow any updated repository commands.
Do not alter regression baselines to hide failures. Prior Rose integration reported three pre-existing failures (two diner camera checks and soak.party:alex.room); measure current baseline and distinguish existing failures from new ones with evidence. Fix regressions caused by this work.
Report which tests ran, what passed, remaining baseline failures, provisional art/tuning and exact implemented boundary. If execution/browser access is unavailable, say so plainly and never claim playtest success.
