# Haven art handoff — Tim and military cast
December 5, 2026 | City of Shadows / Shadows-2D

## Scope and approval
10 approved production source boards (66 source poses: 12 Tim world sprites, 6 Tim portraits, 24 mechanical soldier poses, 24 human military poses), plus one alternate coat reference. These are raw boards, not runtime atlases. The latest revisions supersede all earlier officer and enlisted uniform drafts. The second long-coat board is selected as primary for its consistent uniform; the first is preserved as reference only because the author approved the look collectively without specifying a preferred board.

| Request | Coverage | Remaining |
| --- | --- | --- |
| CH-045 | Tim idle, talk, hand-off | Extract and integrate; preserve tim_atlas keys and story interaction. |
| PT-005 | Tim portraits | Chuck portrait check remains separate. |
| NPC-001 | Mechanical walk, rifle raise/aim, intercept/block, mauled-arm | Extract and integrate; verify timing and damage state transitions. No firing or destruction animation was requested in this row. |
| NPC-002 | Officer, enlisted guard, red-eyed guard, black-coated warlock uniform | Xeras's aide is not individually designed or approved. Human walk/combat/other specialized sequences not included in this batch. |

## Canonical art direction (author approved)
- Civilian constructs reassure; military constructs intimidate. The latter are deliberately frightening for psychological effect: skeletal/anatomical chassis, skull-like heads, exposed mechanical joints, bronze and gunmetal, unblinking cyan optics and unnervingly precise movement. Carry this distinction into future combat drones, walkers and heavy military mechs; retain the underlying Haven Art Deco industrial language.
- Human military uniform: WWII-inspired tailoring with a dieselpunk touch, charcoal/olive cloth, leather harnesses and pouches, utilitarian boots, restrained brass trim. Avoid generic futuristic power armor. Standard enlisted troops wear steel helmets; formal officers can be bareheaded.
- Aethertech equipment: compact chest communicator and bronze utility bracer on the anatomical LEFT arm. Haven soldiers have advanced command-and-control interfaces; bracer also provides aim assistance in the fiction. These assets do not authorize new gameplay systems or combat balance changes.
- Most military warlocks, including Mays, Rainoc and Case, wear a black military long coat and no helmet. Subtle crimson eyes indicate ichor use. The helmeted red-eyed guard is a valid approved variant, not the default warlock corps uniform. Long-coat board is a generic uniform reference, not the identity of any named character.
- Preserve the approved Evan illustrated detail benchmark already in the repository. Tim is greasy-bearded, glassy crimson-eyed, dazed and often cheerfully detached, not threatening by default.
- Decorative motifs on these boards are not approval of a new national emblem or rank system. Do not extrapolate symbols into canon without author review.

## Extraction and integration
1. Archive these PNGs byte-identically under art/source/ with manifest.json; no need to commit a duplicate ZIP. Verify checksums. Check current main AND the active Haven integration branch before editing; do not overwrite parallel work.
2. Use manifest.json for approximate grid and reading order. Manually inspect bounds; the generated sheets are not guaranteed to have exact equal cells. Some sprites approach cell edges. Do not clip hair, rifles, boots or gesture hands.
3. Important: several RGB boards have baked checkerboard backgrounds; RGBA boards may have semi-transparent residual matte, stray pixels or shadows. Remove these carefully, inspect against light/dark/colored plates, preserve actual cyan lights and fine cables. Do not treat a visible checker as proof of transparency. Normalize to the project hard-alpha policy after cleanup. If clean extraction fails, request a new source rather than shipping contaminated frames.
4. Normalize world sprites to 448 px cells (112 logical pixels, density 4), feet at (56,108) logical / (224,432) source. Preserve existing logical heights or derive proposed sizes from Evan and approved reference; don't automatically scale to fit. Use consistent body scale across all frames and maintain registration through stance changes. Portraits use the current portrait atlas contract, not world foot anchors.
5. Preserve existing keys/aliases and NPC mappings; reuse old Tim interaction triggers. Tim hand-off is an ichor baggie, not a new item system. Verify held prop continuity and keep the standalone item where necessary.
6. Mechanical soldier aim raise ends in held aim; no muzzle flash or firing frame supplied. Intercept/block is its own family. Damaged-arm state is not a full independent damaged walk cycle. Don't fabricate missing animation coverage or gameplay behavior. Frame counts describe source drawings, not guaranteed loop quality; review walk phases before binding.
7. Officers and guards have pose sets, not full locomotion loops. Keep distinct actor identities; preserve left-arm bracer orientation when mirroring (flag any asymmetric rendering issues). Do not bind the generic warlock model to Mays/Rainoc/Case or Xeras's aide without approval.
8. Build atlas metadata, update character art registry, request tracker and integration queue with art-approved versus extracted versus integrated/tested statuses. Only mark the Tim portion of PT-005 and supplied NPC-002 variants complete; leave remaining work visible. Rebuild via the current repository pipeline and run appropriate tests. Avoid enlarging the single-file build beyond GitHub's limit; follow the current build strategy. Verify representative in-game screenshots and animation loops before activating. Report any missing poses or alpha cleanup failures.

## Package contents
See manifest.json for exact filenames, approximate grids, pose order and source hashes. Reference-only art is not intended for extraction by default.
