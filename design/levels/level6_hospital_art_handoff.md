# Hospital art handoff — Rose disguise and records props

Status: author-approved source art, ready for processing. This handoff supplies art for the existing Level 6 implementation; it is not a request to rebuild the level or extend its story.

## Task for Codex

Reconcile latest main with the completed/in-progress Level 6 implementation branch without discarding either. Read applicable AGENTS.md, CLAUDE.md and the character art lifecycle. Process these sources into a separate Rose hospital outfit package and reusable records-room props, replace the appropriate Level 6 placeholders, rebuild and test. Make routine extraction decisions autonomously; record genuine missing frames rather than fabricating approval. Open a PR; do not merge without user instruction.

## Source files

All paths below are repository-relative and original PNG bytes are unchanged:
- art/source/level6_hospital/rose_hospital_reference.png — approved outfit/identity reference.
- art/source/level6_hospital/rose_hospital_movement.png — movement source.
- art/source/level6_hospital/rose_hospital_stealth.png — stealth and Lockpick source.
- art/source/level6_hospital/rose_hospital_interactions.png — ID, paperwork, camera and pickup source.
- art/source/level6_hospital/hospital_records_props.png — prop state source.
- art/source/level6_hospital/staff_corridor_mockup.png — approved composition reference ONLY; never cut the room image into an entire baked gameplay background.
- art/source/level6_hospital/source_manifest.json — hashes, dimensions, source names, alpha observations.

Identity references used in generation: actual art/atlases/prototype/rose_atlas.png and original approved art/source/2026-11-28_rose_base_hatless_v1.png; the hospital outfit reference was then used for all three animation sheets. Preserve long loose wavy black hair, tan skin, adult proportions, gold earrings, white lab coat, light blouse, dark trousers and shoes. No hat, ponytail or red captain coat in this outfit.

Source approval covers all six images. It does not establish correct frame extraction, final runtime quality, animation timings or claimed printed frame counts.

## Critical cleanup findings

PIL inspection of originals:
- Movement sheet is RGBA but alpha ranges 39–254: NO fully transparent pixels. Its pale background must be removed.
- Stealth, interactions and props are RGBA, alpha 0–254, but visible brown/gray background shading remains; alpha presence is not proof of a clean cutout.
- Reference and corridor mockup are opaque RGB by design.
- Check cleanup against both dark and pale hospital backgrounds. Protect white coat highlights, dark hair and small held objects; do not destroy them with broad white/black keying.
- Remove source ground shadows/halos. Preserve source bytes; process copies only.
- No visual extraction or runtime animation test has yet been performed for this package.

## Animation extraction targets

Names below express intended semantics, not mandates to duplicate existing engine animation APIs. Match current runtime conventions and actual source poses. Use separate metadata for hospital outfit; preserve captain atlas and existing interlude appearance.

Movement source: four rows, nominal eight positions per row:
1. Idle breathing (near-duplicate poses may be deduplicated).
2. Walk.
3. Run.
4. Jump/takeoff/apex/descent/landing/recovery. Inspect actual feet/poses; do not assume every cell is a unique useful frame.

Stealth source: four rows, nominal six positions:
1. Crouch idle.
2. Crouch walk.
3. Kneeling Lockpick preparation and fine hand/multitool loop.
4. Lockpick recovery/rise, followed by standing listen/alert.
No door/lock should be baked into the animation. Align hand height to actual game target; if impossible without floating/drifting, use a suitable subset and document debt. No new crouch mechanic is required merely because art exists.

Interaction source: four rows, nominal six positions:
1. Present staff pass, withdraw/pocket.
2. Reach, read/handle papers, replace.
3. Retrieve camera, photograph downward, lower/pocket.
4. Crouch/reach for vial, stand/gesture.
Important visual debt: camera row changes apparent device shape across poses (camera-like body versus phone-like silhouette). Prefer a consistent usable subset or compatible separate prop. Do not silently call this a perfect camera cycle.
The last row contains handheld ichor. Do not bake this into generic idle/talk or show an endless vial after inventory changes. Crop/review as separate pickup/held-item variants.

Normalize using current atlas metadata (historically 112x112 cell; feet x56/y108 and Rose ~67 engine pixels). Verify current values; preserve crouch/jump motion relative to a common baseline rather than separately scaling every bounding box. Do not mirror asymmetric costume marks without checking intended presentation.
Produce contact sheets and a locomotion preview if tooling supports it. Inspect loops and start/end transitions in gameplay scale.

## Prop extraction targets

From hospital_records_props.png:
- Filing cabinet closed.
- Matching cabinet open with folders.
- Matching cabinet open with one folder absent.
- Empty inspection table.
- Compact camera (one actual camera object appears; prompt's second angle was not produced).
- Desk lamp off and on.
- Folder closed and open.
- Paper stack, spread manifest pages, restored banded stack.

Keep each prop separate; no scenery matte. Open/closed states need common alignment/pivot and stable cabinet body dimensions; generated perspective differs slightly, so reconcile without making the whole cabinet jump. Table footprint must leave movement clearance. Use existing state/lighting systems: lamp art should not double its baked glow with an uncontrolled halo. Papers show no invented casualty figures or personal data.
Current inventory/room art may already satisfy a prop: reuse the better matching existing asset rather than duplicate masters or force every generated piece into the room.

## Scene integration boundaries

Follow design/levels/level6_hospital_route_map.md and actual latest implementation:
- Reuse reception and shared station/plaza source geometry.
- Approved staff corridor: L shape; break room left near entrance; safe Lockpick alcove far right.
- First records room unlocked/unguarded; manifest photograph then restoration before stairs objective.
- Exactly two optional rooms. Locked supply room contains two existing ichor_vial pickups.
- Supply room MUST use existing pre-generated assets; do not add this new records-prop kit there. Rose's hospital costume applies throughout, but no new supply-room dressing or unique items.
- Persist optional pickup quantities and pending later transfer to Evan. Do not change item restoration values or trigger transfer at an invented moment.
- Stairs ends Rose's section and cuts to Evan; no second repository room.
- Do not require new animation mechanics, camera flash system or other framework where current sequence/prop states suffice.
- No enemy stats, progression, loot additions or Level 6 stealth redesign in this art pass.

## Work order and ownership

1. Inspect current state and tests, especially any newer Level 6 work. Never overwrite newer maps/schema/flags with this document.
2. Verify originals against manifest.
3. Add extraction manifests using existing multi-board character and library cutters. Preserve originals.
4. Extract/clean/normalize, generate review sheets and outfit-specific metadata/atlas.
5. Bind hospital costume only to the hospital segment. Do not replace Rose captain appearance in Blue Rose interlude or elsewhere.
6. Bind records props and interaction poses to implemented actions; keep pickup/world/handheld vial distinctions correct.
7. Update art/character_art_registry.json, TRACKER.csv and integration queue with actual statuses/paths/debt.
8. Run applicable validators, atlas rebuilds, prototype build and regression tests. Record baseline failures separately; no silent expected_changes edits.
9. Commit and open PR with exact asset/pose coverage, unresolved debt and test results.

Use engine/prototype/index.code.html and source generators if code/data edits are needed; rebuild embedded playable file. Keep extraction and runtime changes reviewable and avoid committing unrelated level work.

## Acceptance

- Original source hashes unchanged.
- Clean cutouts with no rectangular haze, pale matte or dark fringe on white coat/hair.
- Same Rose scale, baseline and recognizable identity across movement and interaction sheets.
- No captain outfit replacement outside hospital.
- Loops, kneeling recovery and camera/document actions tested at game scale.
- Cabinet states share anchor; documents disappear/reappear consistently with investigation.
- Optional supply room retains existing assets and exactly two optional vial pickups.
- Inventory and story-party state unaffected by art replacement.
- No claim of runtime integration before rebuild and tests.

## Codex launch prompt

Read design/levels/level6_hospital_art_handoff.md and process its approved sources. Reconcile the latest Level 6 branch/main before editing. Implement the hospital outfit and records-prop art integration with existing tools, preserve original files and captain outfit, run checks, and open a PR. Proceed through routine reversible extraction decisions; record missing poses and visual debt honestly. Do not merge automatically.
