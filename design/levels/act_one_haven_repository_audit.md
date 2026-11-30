# Act One Haven — repository audit and production backlog

Audit date: 2026-11-29 (user timezone). Inspected main at commit 5775396dc9a1d3af1698d6aa0d2448d9c57d3e90. Read-only repository inspection followed by this documentation commit. No gameplay code, master data, raw artwork or generated outputs changed.

Companion: [scene and asset plan](haven_escape_scene_and_asset_plan.md).

## Correction — handoff located on another branch

Recheck found the complete handoff on branch `rose-blue-rose-interlude`, inspected at commit `6277b406445347b409debf738bdbc774886e3f6e`. The original audit below describes main only; its delivery-uncertainty conclusions must not be read as repository-wide absence.

- Handoff: [README](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/rose-blue-rose-interlude/design/levels/rose_blue_rose_handoff/README.md) and [integration record](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/rose-blue-rose-interlude/design/levels/rose_blue_rose_handoff/INTEGRATION.md).
- Raw Rose stealth/Lockpick/interlude/investigation boards, Blue Rose exterior/deck board, dockworkers, dock environment and atmospheric layers are archived under art/source/rose_blue_rose/.
- Extracted Rose atlas: integration record reports 154 frames / 31 animations; portraits: 18.
- Dock/ship/atmosphere kit: 85 pieces / 82 world sprites; dockworker atlas: 10 actors / 103 frames.
- Executable interlude and Level 6 station/plaza opening exist on that branch, with engine/build changes and test files. Level 6 ends at a development boundary; full hospital infiltration is not complete.
- Lockpick handler and stealth remain unimplemented per branch integration record.
- Rose pistol/saber/combat rows and ship deck close-ups were deferred/skipped; available ship art does not establish a finished playable deck or fall sequence.
- Record reports new Level 6 tests 39/39, Level 5 67/67, but overall suite still failing on three reported pre-existing checks. Not independently rerun.
- Assets are extracted/integrated on the branch, not yet frame-approved by the author. Main remains unchanged except design documents.
- Next step is reconcile this existing branch with current main, preserving concurrent work, then audit remaining scene-specific gaps. Do not regenerate delivered assets by default. No branch merge performed by this audit.

## What this audit verifies

Inspected the complete, nontruncated repository tree; approved art manifest; character art registry; prototype atlas metadata; interior, Level 5 environment and FX metadata; engine source; level build mapping; campaign master; TRACKER.csv; utility/enemy definitions; roadmap/boss tracker; and Blue Rose interlude design.

This is a file/data/code audit, not a visual review or playtest. Image pixels were not inspected, and no extraction, build, validator or regression suite was run because the execution environment was unavailable. Existing test results below are repository reports, not tests rerun in this audit.

Status vocabulary:
- Runtime-mapped: atlas metadata/build wiring or executable level source exists; not a claim of current visual quality.
- Source available: source art exists, but required extracted frames/runtime mapping are not established.
- Not found: no matching dedicated source/master identified in this repository snapshot; not proof it was never created elsewhere.
- Verify: evidence conflicts, is incomplete, or needs visual/play review.

## Principal findings

1. Hospital environments and Beyond effects already have substantial reusable extracted art.
2. Hospital outfits, Emera, Rose and Sophetia have approved source sheets; they are absent as dedicated packages from the current runtime character atlas metadata.
3. Sadem and Xeras already have canonical references and extracted frames. Do not commission replacement base designs by default.
4. Telekinesis, Repair and Lockpick have definitions but no runtime handlers. The engine declares an empty UTIL_HANDLERS object and useUtility returns no_handler for unimplemented utilities.
5. The only non-template enemy master is construct_drone, an earlier ordinary enemy. The first-boss security construct is not registered.
6. Playable level masters/build wiring stop at Level 5. Rose infiltration is still a design document. Awakening through the fall has no executable scene package.
7. Roadmap/boss tracker already confirm exactly one Haven boss and immediate transition from its defeat to Xeras and the party split.
8. Blue Rose/dock/expanded Rose art is described in the infiltration document as handed off, but matching dedicated sources/atlases are not identifiable in this snapshot. Resolve delivery provenance before generating replacements.

## Existing Act One foundation

- Prologue: engine-coded party content; TRACKER reports integrated/tested. Not yet a normal extracted level master.
- Levels 1–3: executable masters and build mappings exist. TRACKER records remaining presentation/transition debt.
- Level 4: master, dialogue, extraction/handoff documents and atlas exist; TRACKER calls integration partial and some animations provisional.
- Level 5: executable master, 45 dialogue files, cast/environment/FX atlases and tests exist. TRACKER reports integration partial and no author playtest. Its final script fades after Sleep, sets l5_study_done and ends.
- Rose interlude and infiltration: design exists, not in tools/proto_map.py or engine LEVEL_BY_ID. No executable Level 6 directory.
- Later Haven scenes: scene design only, no executable level/dialogue masters.

The campaign JSON lists Levels 1–3, whereas build mapping and engine also contain Levels 4–5. This is a campaign metadata synchronization gap to resolve during integration; do not infer that Levels 4–5 are absent from the prototype.

## Scene-by-scene readiness

### Hospital awakening and rescue

Reusable runtime-mapped art:
- level5_kit: clinic_exam_bed, clinic_iv_stand, clinic_sink_counter, clinic_cabinet, clinic_cabinet_glass, clinic_shelf, clinic doors, lighting and wall/floor modules.
- level5_fx: sketched imagery, eyes, shadow figures, tendrils and maw imagery can support dream/perception effects. They are not automatically finished attack animations.
- Existing clinical staff and generic civilians.

Source available:
- art/source/2026-11-28_evan_hospital_v1.png.
- art/source/2026-11-28_alex_hospital_v1.png.
Both are approved visual references, not runtime-ready packages.

Verify before extraction:
- Manifest describes grey tees/sweats; supplied manuscript says white.
- Alex hospital sheet includes beanie and skateboard frames. The awakening requires uncovered hair, bare feet and no skateboard.
- Need visual verification of sleeping, waking and appropriate locomotion rows; generated labels are not reliable frame inventories.

Not found as verified dedicated coverage:
- Rose lab-coat disguise; attached/removed IV states, readable concentration close-up, correct mirror/reflection and dome camera.
- Paired wake/fall/holding/support poses and alarm-exit work.
- Actual subject-room/corridor/stair layouts, dialogue scripts and transitions.

Priority: first post-infiltration vertical slice after resolving infiltration's ending.

### Maintenance room / telekinesis

Reusable: interior_kit has desk_secondhand, desk_lamp_on/off, shelf_wall, cabinet_low, crates_storage and phone. Phone's visual suitability for brass-key wall handset is unverified.

Missing implementation: telekinesis targeting, grab/move/release, movable object persistence/collision and tutorial prompts. Existing utility intent is locked; its handler is open. No finished throwing mechanic should be assumed for the boss.

Needs audit/extraction or new art: exact mechanical parts, file cabinet states, clock, moonlit window/coast reveal, wall phone, hospital sketch and paired/specific dialogue poses.

Do not use street-outfit scene frames as proof hospital-clothes poses are ready. Keep drawing mundane here. Use existing Sanity behavior; no withdrawal timer.

### Emera repair, lift and breakfast

Source available: approved Emera base and portrait sheets. Manifest describes teal utility jacket, goggles, ponytail and repair/gadget poses. Actual coverage of replacement, scrap toss, phone/eating remains visually unverified.

Reusable: industrial distant scenery, generic aircraft, clinic/utility dressing, existing civilian and food-stall assets as candidates.

Not found: dedicated mining-drone/lensing assembly, intake/sorting animation, farm/harvester/lift panorama package or Uncle Pai-specific scene.

Repair utility is declared for Emera but unimplemented. Could initially use authored interactions; avoid creating a duplicate Repair power.

### Skyway Bar

Reusable: general interior/party furniture candidates; four commuter actors already supply separate seated civilian animation packages. NPC atlas also has civilian idle/walk/talk frames.

Source available: Rose and Sophetia base/portrait sheets, but no dedicated runtime packages in atlas_meta.

Needs: compact bar composition, appropriate counter/booth/menu/signage, bartender/waitress assignments, drinks/tray and glance reactions. Existing bottle or generic seats are candidates, not proof of complete bar coverage.

Population budget: only a few patrons; prior proposal three patrons, one bartender, one waitress. Do not commission a crowd.
Needs bespoke paired calming touch and light psychic-attention presentation.

### Emera search cutscene

Reuse city/interior kits, Emera base/portrait and phone pose if extractable; Chuck runtime image exists.
No new skatepark, museum or Alex-family location required merely to illustrate mentioned failed searches.
Needs compact hallway/Fang's Point framing and adapted dialogue/cutscene data.

### Security construct boss

Confirmed placement: party together after bar, before Xeras. Exactly one Haven boss. Its defeat immediately triggers Xeras confrontation/split; no second boss in hangar approach.

Not found: dedicated boss enemy master, approved boss design/source sheet, encounter/arena data or persistent clear/retry state.

Existing construct_drone is an ordinary early-game charge/stall enemy, not the boss. Existing drone_security_orb is scenery, not a boss animation package. Reuse code patterns if useful, not identity or balance by assumption.

Behavior proposals in scene plan (sweep/rush/projectile/throwable stagger/core opening) remain unapproved specifics. Settle legal baseline attacks, tells, punish windows, stagger immunity and anti-stunlock before numerical integration. Do not require an optional Art. One active character plus assists; switch outside combat only per roadmap.

### Xeras / split / utility escape

Runtime-mapped:
- Xeras authority idle, six frames; canonical Bible archived.
- Sadem idle/talk/examine/sleep frames already exist for the study doctor.
- Xeras is marked no_mirror due to asymmetric eye patch/scar. Preserve this.

Needs extraction: Xeras walk/turn/talk rows and Sadem walk rows are described as present in source but unextracted; visually verify.
Needs new/special coverage: ceiling-cut effects and debris barrier, floor cut/drop, pushing/holding/fall poses, Sophetia ring/lance/counter magic, severed handle and pulling.
Utility-room geometry can reuse environment kit components; no authored room exists yet.

### Lower dock hostage / upper doctor encounter

Not found as dedicated current masters: shared Fang's Point upper/lower dock layout, bronze skeletal military soldier package, hostage poses, Alex attacking/retracting/collapsing and Rose hit/prone/weapon-drop sequence.

Doctor reuse candidate: Sadem, already canonically referenced and integrated. Confirm identity against character/manuscript records before assigning the later role; no need to invent another model.

One soldier design can supply eight upstairs soldiers and twelve military-deck figures. Only front interception/damaged-arm subset needs extra animation for the upper encounter.
Two lower dock workers suffice. Use shared window/ship positions across both perspectives.

### Blue Rose fall

Not found as identifiable dedicated source/runtime packages: Blue Rose deck/exterior with six independently controlled drives, damaged drive variant, military ship/turret assembly, gangplank/mooring release or fall sequence.

Generic airships exist in level5_kit (civic, freight, passenger, utility, distant silhouettes). These provide background traffic, not an approved Blue Rose replacement.

Infiltration doc claims Blue Rose exterior/deck, dock environment, dockworkers and expanded Rose sheets were handed off. Current tree lacks identifiable matching packages. Mark these delivery verification required, not definitely uncreated.
Fall requires four of six drives failing and consistent support-release geometry.

## Cross-cutting constraints and discrepancies

- Character-art registry has no dedicated records for hospital variants, Emera/Rose/Sophetia despite approved source manifest entries. Add records during processing, not by assuming unreviewed frames are approved.
- Generic study hero poses have recorded hair/outfit/chair/resolution debt. They cannot silently satisfy costume-specific new scenes.
- Approved Sophetia effects are white; do not revert to superseded purple.
- Base outfit corrections already exist in art handoff: Evan brown hoodie; Alex tank-top primary. Borrowed hoodies after rescue are a separate narrative costume.
- No standalone audio files identified, and engine source search found no AudioContext or new Audio construction. Treat sound work as a separate unverified dependency, not an established pipeline.
- Existing cinematic fade, waits, dialogue, NPC animation and perception hooks can be reused. Continuous NPC walking, paired holds, moving ships and destruction persistence require implementation verification; do not assume a full cinematic system.
- The scene plan's proposed recovery break after boss conflicts with immediate Xeras transition in roadmap; use the latter.
- Earlier dialogue/design notes and TRACKER contain stale state. Check actual master/code evidence rather than taking a single status label as authoritative.

## Ordered production backlog

1. Delivery reconciliation: locate claimed Rose/dock/Blue Rose handoff and compare its manifest to repository. Record missing delivery separately from genuinely new art.
2. Finish immediate bridge: interlude plus Rose infiltration design/ending, Lockpick handler and stealth support. Preserve Level 5 ending/state.
3. Hospital vertical slice: inspect/extract approved outfits; resolve white/grey and Alex hair; assemble room/corridor/stairs; add only missing rescue poses/props; author executable dialogue.
4. Telekinesis vertical slice: small room and one movable component, then tutorial/save/retry/Sanity verification before expanding to throwing.
5. Emera introduction: process approved base; choose scripted repair versus reusable handler; build compact drone/lift/breakfast.
6. Skyway and search: reuse civilians; extract Rose/Sophetia; minimal bar population; dialogue and search cutscene.
7. Boss: finish behavior brief, legal available kit and arena, then source art/enemy/encounter registration and balancing.
8. Shared finale layout: upper corridor, lower dock, Blue Rose, obstruction and split routes. Build once for all viewpoints.
9. Finale animations/effects: Xeras destruction, hostage, soldiers, involuntary strike/restraint and four-drive failure/fall.
10. Act One pass: synchronize campaign progression, persistent parties/unlocks, scene skip/reload/checkpoints and regressions. Author playtest remains required.

No numerical stats or shipping commitments added. This is an evidence-based backlog, not authorization to implement all proposed mechanics.
