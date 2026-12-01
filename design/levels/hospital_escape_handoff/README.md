# City of Shadows — Claude hospital escape and machine room handoff

Read CLAUDE_PROMPT.md, then ASSET_INDEX.md and manifest.json. This is a focused art handoff, not a game build or a repository snapshot.

## Scope
Hospital awakening, Evan and Alex recovery/support, cabinet/ichor interaction, hospital corridor conversation, Rose encounter, stairwell alarm bypass, and quiet hospital exit. Also includes Emera's mining-drone repair room, repair staging, foreground depth props and scrap test. No lift, farm, artificial sun, phone-pose, title screen, opening cinematic or prologue intake assets are included.

## Locked decisions
- Preserve approved character identities and environment designs. Evan is blond; Alex is dark-haired. Do not redesign approved sprites to normalize proportions.
- Use reduced-resolution pixel-painted environments, separate characters/props, mild environmental lighting, and foreground occlusion for depth.
- Rose says she found clothes for Evan and Alex. No new clothing sprites are required for this beat. Do not invent additional dialogue as approved script.
- Emera repairs the drone through a scripted sequence with small contact sparks as she moves around and works. No repair minigame integration yet. Keep the scrap test.
- Emera ignores Evan's call midway through repairs. Exact line: "No call for three days. And now he calls at work. Damn it. You know what, Brewer? You can wait."
- She checks Evan's voicemail later ON THE LIFT. That sequence is being developed separately. No street or breakfast scenes. Next narrative location after the lift is the Skyway Bar with Evan, Alex and Rose.

## Status and limits
The user approved the art direction/sequence in the prior Hospital Escape Development thread. This package includes earlier variants because the full per-image approval history is not available here. Asset presence is not individual approval. Preserve all originals; use current repository design notes and the user's approvals to resolve competing variants.

Runtime integration remains pending. Generated sprite/contact sheets are not verified runtime atlases. Composites can contain baked-in actors, props, shadows and lighting. Do not render those twice. Extraction rectangles, transparent edges, feet pivots, timing, collisions, walkable bands, door interactions, flags, saves and scene transitions all require implementation/verification. Do not infer that a bright red fixture implies an alarm event.

## Suggested implementation order
1. Inspect the actual repository and its AGENTS.md; find current hospital level, scene loader, atlas and animation systems. Supplied schema references date from November 27 and may be older than the engine.
2. Reconcile backgrounds, standalone props and final character source sheets. Preserve originals; make derived assets separately. Record unresolved variant choices.
3. Implement hospital awakening and recovery; then cabinet interaction and corridor progression; then Rose/stairwell/exit transitions, following authoritative scripts.
4. Implement the machine room staging and scripted repair/scrap-test beats. End at the existing lift transition without implementing the lift sequence.
5. Verify targeted room entry, interaction persistence, sorting/occlusion, feet placement, dialogue and scene completion. Report missing assets/scripts rather than inventing narrative or claiming readiness.

## Git workflow
Use the actual repository as the source of truth. Provide a concrete patch/commit, changed-file list and checks performed. A ZIP or preview does not update a branch. Report branch and commit SHA. Only claim a push after confirming the remote update; if credentials block it, deliver the patch/branch for Codex to apply using the established GitHub workflow. Do not claim main is updated without evidence.
