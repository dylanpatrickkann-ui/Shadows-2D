# Current art objectives

**Last reviewed:** 2026-12-24 (Fang's Point continuation processed and staged; maintenance room with its supplement and Emera's lift and Uncle Pai's merged to `main`, PR #38 and #39; Haven slice audit).
**Current focus:** Complete and polish Act I / Haven through the fall of the Blue Rose.
**Purpose:** Read this first when asked what art we need, what to generate next, or where art production left off. This is a short, living priority list, not a duplicate asset registry or a claim that every listed proposal is author-approved.

## Status and workflow

- **DRAW** — new art or a definite missing pose/state. Check the specific character/scene pack and approved sources before generating.
- **CHECK** — verify an existing source or runtime family; redraw only the uncovered portion.
- **PROCESS** — source art exists; review, slice, pack, register and/or stage it without regenerating.
- **STAGE** — chiefly implementation, composition or engine work; not a new art request by itself.
- **DONE** — delivered/registered coverage; retain for future reference rather than commissioning duplicates.

Update this file whenever the author changes priorities, approves a sheet, packages a handoff, or an integration lands. Mark approved originals **PROCESS** until the relevant runtime/approval tracks are verified; record the package, PR/commit and remaining gaps. Move genuinely completed work into the DONE section. Do not infer approval from a file's existence. For specific tasks use the normal task router and relevant context pack; do not re-audit the entire repository at the start of every new art conversation.

All character art must match the approved illustrated Evan benchmark (`art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png`) in the project sources, plus the character's own approved identity, clothing, scale and palette. Full bodies, clear separation, clean transparent backgrounds, consistent anchors, separate effect layers where appropriate. Generate one requested animation sheet at a time for author approval; package approved sheets with manifests/instructions. Keep original bytes intact. No new combat stats or unapproved story beats.

## P1 — Fang's Point finale (current)

Continuation package integrated 2026-12-24 (11 approved boards; the draft test level `test_fangs_point`). **Author in-engine review pending.** Record: [Fang's Point integration](design/levels/fangs_point/INTEGRATION.md); in-engine frames: [review image](design/levels/fangs_point/continuation_2026_12_24_review.webp).

**Status words here:** *source* = approved original filed; *processed* = cut and registered; *integrated* = plays in the engine; *missing* = nothing approved exists.

### Do not generate again

| Art | Source | Processed | Integrated | Note |
|---|---|---|---|---|
| Xeras walk right (8) | yes | yes | yes | his entrance |
| Xeras walk left (8) | yes | yes | no | registered, waits for a scene that needs it (his dock arrival) |
| Xeras command gestures (6) | yes | yes | 5 of 6 | `command_extend` unused |
| Xeras overhead sweep, far and near arm (12) | yes | yes | no | the ceiling falls without a gesture (author's direction); no level loads it |
| Shadow tide (6 states) | yes | yes | yes | separate effect layer |
| Evan shoving Alex (6) | yes | yes | yes | two joined frames, then single poses |
| Alex and Rose retreat (6) | yes | yes | yes | joined frames; the only HD Rose in this scene |
| Sophetia ring cast, floor (6) | yes | yes | 5 of 6 | `ring_recover` unused |
| Floor cut from above (4 states) | yes | yes | yes | |
| Evan and Sophetia fall, landing, helped up (6) | yes | yes | yes | |
| **Sophetia aiming her ring (`sophetia_ring_aim`)** | yes | yes | yes | **covered** by frame 4 of the approved light-bolt sheet of 2026-12-20. Do not draw it. |
| Blue Rose release, drive cast, plunge, Evan's railing, Emera's climb and repair, slowing down, wet recovery | yes | **no** | no | FP-06, filed 2026-12-20 |
| Sophetia: 20 more sheets (portraits, dash, jump, KO, beam, aid, ritual and others) | yes | one frame | one frame | filed 2026-12-20; check these before asking for any Sophetia pose |
| Service door states, dock, collapse, Blue Rose, gangplank, wrench and hostage actions | yes | yes | yes | earlier packages |

### Still to draw

- [ ] **DRAW — FP-03 Evan at the doorknob.** `evan_knob_grab` (hand on the knob) and `evan_knob_recoil` (snatching it back), his approved street outfit, facing right. The beat plays with stand-in poses. **Two poses; nothing else is missing from FP-03.**
- [ ] **DRAW/CHECK — FP-04 Window confrontation.** Alex at the glass and back to it, the involuntary shadow strike, pulling the shadows back, kneeling collapse; Rose drawing and firing the pistol, being hit, down; Sadem's action poses; soldiers intercepting. Reuse Sadem's base cast, the 28-frame mechanical soldier and Alex's combat sheets first. Only the framing is staged.
- [ ] **DRAW/CHECK — FP-05 Open sky.** Open-sky departure and fall plate or layers; a foreground crane layer for the hangar; the gunship at distant scale (about 100 ft). Reuse the filed dawn and coast plates and the gunship design.
- [ ] **DRAW/CHECK — Rose, HD single sheet.** Idle, walk and run in the street coat. She exists in HD here only joined to Alex, so she leaves the scene in those frames and cannot stand alone beside the HD cast. See the Rose entry under P2/P3 before drawing.

### Decide before drawing

- [ ] **CHECK — FP-01b Shadow against light.** Sophetia's lance stopped by a coil of shadow, and the dark limbs behind Xeras, are left out. The recovered kits `shadow_eruption_fx` and `sophetia_light_fx` are cut and staged but **not approved**. The author approves pieces from them, or asks for new ones. Do not generate before that.
- [ ] **CHECK — FP-01c Xeras on the lower dock.** His walk both ways and his gestures cover walking in. Only a hatch-burst entrance would need a new pose. Not staged.

### No art needed

- [ ] **AUTHOR REVIEW — FP-01 / FP-02 / FP-03.** Play "Fang's Point blocking" from the Guardian: Xeras, the split, the floor cut, the descent, the doorknob.
- [ ] **PROCESS/STAGE — FP-06 Fall.** Cut the filed sheets (check the matte on the railing frame), then one shared transform for ship and occupants. Waits for the FP-05 sky.
- [ ] **STAGE — Evan following Sophetia below.** The engine has no follower, so he walks ahead to the door. Sound: no sound backend yet.

Sources: [Fang's Point integration](design/levels/fangs_point/INTEGRATION.md), [scene brief](design/gdd/briefs/fangs_point.md). The level is a draft test, not a shipped campaign finale.

## P1 — Maintenance room (first-magick / telekinesis tutorial)

**Art source pass complete (2026-12-24):** All eleven new sources are **author-approved**, packaged unchanged with six reference images, SHA-256 manifest/checksums, scene-direction README and Claude task in [Maintenance_Room_Approved_Art_Handoff.zip](https://chatgpt.com/library?file_id=libfile_9b07b1316d6c8191ac416f41e2f3bb4b&account_id=personal). Includes the moonlit plate, interactive prop sheet, matched window panoramas, four ordinary sketch states, Evan drawing/voicemail/first-magick boards, Alex first-magick/privacy boards, Rose clothes handoff and six modular FX. No additional core art generation required before staging. Prior December 1 [room layout](https://chatgpt.com/library?file_id=libfile_56424b68a09c81919adf768b49bf1475&account_id=personal) and [prop sheet](https://chatgpt.com/library?file_id=libfile_be2912f975448191b041eb5ccf7537c3&account_id=personal) are reference-only in package; earlier approval unverified, do not replace the new originals. Other historical [two-cabinet layout](https://chatgpt.com/library?file_id=libfile_59cf9a645ad881918cb2bef975bbf486&account_id=personal) and [dual-light staging](https://chatgpt.com/library?file_id=libfile_c9eef6eaea448191977176e1000d5c27&account_id=personal) remain recoverable but are not needed. **Integrated 2026-12-24, on `main` since PR #39; author in-engine review pending.** Record and defects: [integration record](design/levels/maintenance_room/INTEGRATION.md). **Supplement, same day:** `Maintenance_Room_Supplement_Approved_Art.zip`, six author-approved boards (40 usable assets), filed byte-identical in `art/source/maintenance_room_supplement_2026_12_24/`, cut, packed, staged and tested.

- [x] **INTEGRATED, REVIEW PENDING — MR-01 Environment.** Approved moonlit room, upright/toppled cabinet, brass-key on/off-hook telephone with detached receiver/cord, 4:12 clock, and two window panorama states. Keep doorway left; mask the pre-reveal coast behind mullions; match wide plate to fixed camera without distortion. Reuse registered engineering kit for loose parts and a compatible existing chair.
- [x] **INTEGRATED, REVIEW PENDING — MR-02 Story actions.** Approved four ordinary hospital sketch states, six HD character sheets (36 poses: Evan drawing/phone/first-magick, Alex first-magick/privacy, Rose clothes). Use existing Alex hospital pacing walk and prior street clothes. Match alpha, pivots, telephone cord, seated desk and tattoo/direction continuity. No early Sketch power.
- [x] **INTEGRATED, REVIEW PENDING — MR-03 FX.** Approved six-effect sheet (Alex smoky palm, barbed whip, crude grasp; Evan finer tendril; scarlet star; red/soot particles). Preserve intentional partial alpha; attach effects independently and stage target feedback, shelf/cabinet movement.
- [ ] **AUTHOR REVIEW — MR-04** Staged and tested 2026-12-24; open until the author has reviewed it in the engine. Scope: slice/register all approved sources and replace temporary presentation using handoff scene direction. Verify three drawing interactions, first failed/successful reach, two-of-three parts, flags/reload, cabinet, phone/privacy, mandatory future dialogue, land reveal, Rose and Emera transition in-engine. Review render before declaring DONE.

- [x] **INTEGRATED, REVIEW PENDING — MR-05 Evan in hospital clothes.** Neutral stand and 8-frame walk, both directions, here and in the hospital subject room. No street sprite before the clothes change.
- [x] **INTEGRATED, REVIEW PENDING — MR-06 Parts tray.** The approved HD tray replaces the 11 x 8 px bin; the three existing parts rest inside it behind its front wall and stay there after a reload.
- [x] **INTEGRATED, REVIEW PENDING — MR-07 Alex left-facing.** His own drawings replace the flipped poses. Frame selection: original board 02 frames 1-5, revised board 03 **frame 6 only**. Five are staged; `reach_left` is registered and has no left-facing beat.
- [x] **INTEGRATED, REVIEW PENDING — MR-08 Hospital dialogue portraits.** All 12 expressions each for Evan and Alex, shown while they wear hospital clothes. No line in this scene names an expression yet, so only the neutral faces appear.
- [ ] **AUTHOR REVIEW — MR-09 Follow-up review.** Short fade for the wardrobe change confirmed by the author, 2026-12-24. Sound is a separate engine capability, not an art blocker. Merged 2026-12-24 (PR #38, #39).
- [ ] **DRAW — MR-10 Rose portrait in the lab coat.** Her portrait still shows the red street coat while her sprite wears the lab coat. This scene needs the neutral face only; add others when lines name them.
- [ ] **CHECK — MR-11 Alex hospital walk (optional).** The older density-4 sheet is slightly softer than his new poses and is mirrored to the left. Redraw only if the author sees it in review.

Source: [first playable pass](design/levels/maintenance_room_first_pass.md).

## P1 — Haven enemies and reusable combat art

- [ ] **DRAW — EN-01 Sentinel.** Civilian security melee construct; patrol, baton attacks, block, hurt and shutdown. Distinct from the skeletal bronze military soldier.
- [ ] **DRAW — EN-02 Security Watcher.** Survey/orb drone; hover, scan, pulse telegraph/attack, evade, hurt, defeat; separate pulse FX.
- [ ] **DRAW/CHECK — EN-03 Construct Gunner.** Confirm domestic security design first, then aim/fire/recoil, locomotion, hurt and defeat.
- [ ] **DRAW/CHECK — EN-04 Mechanical Soldier.** Registered 28-frame set already covers idle/walk/rifle raise/aim/block/mauled/damaged. Add actual firing/attack, hurt and shutdown/death where combat requires them. Existing corridor poses can be staged now.
- [ ] **CHECK — EN-05 Rogue civilian constructs.** Existing maintenance, loader and welder visuals; add only hostile-action states actually used.
- [ ] **CHECK — EN-06 Street criminals.** Ruffian looks A and B already cover 34 frames each. Optional later supplements: enforcer, blade fighter, gunman, tech runner, street mage.
- [ ] **DRAW/CHECK — EN-07 Evan combat.** Dedicated Shadow Blade/lash bodies and separate graphite/shadow FX; prioritize only abilities granted in Haven. Later precognition, Sketch and optional Arts belong to the relevant future scope.

Sources: [bestiary art packages](design/bestiary/art_packages.csv), [Guardian context](ai_context/characters/guardian.md), [mechanical soldier context](ai_context/characters/haven_mech_soldier.md), [combat inventory](art/requests/book_one_combat_art_inventory.md). Older combat inventory entries predate some recent art; verify live coverage before drawing.

## P2 — Emera's transition and search

**Integrated 2026-12-24, author review pending** (on `main` since PR #38): level `emera_lift_restaurant` between the drone bay and the Skyway Bar. All 13 approved sources of the handoff are filed byte-identical in `art/source/emera_lift_restaurant_hd_2026_12_24/`. Record, measurements and edit points: [integration record](design/levels/emera_lift_restaurant/INTEGRATION.md).

- [x] **DONE — EM-01 Lift and infrastructure.** Carriage, shaft, processing decks (three levels), far panorama, floor divider, farm and lit suns staged as separate layers; carriage and Emera stay still, scenery travels down, light goes from cool to warm. Not staged: the unlit sun and unlit lamp states (registered).
- [x] **DONE — EM-01b Lift phone check.** The new six-pose HD board is used. She sees the notification and does not play it. The older eight-pose sheet is superseded; do not integrate it.
- [x] **DONE — EM-02 Restaurant.** Revised plate, bowl states, tableware, standalone backpack and phone, seated eating, voicemail and departure poses staged. One cook and two patrons are existing cast. Not placed because the plate already paints them: modular booths, table, chair, tray.
- [ ] **CHECK — EM-02b Review findings (no redraw unless the author wants it).** The four boards draw Emera at different sizes (corrected with one measured scale each). The plates are shown at 1.2x to 2x their own pixels in the closest shots. The street arrival between lift and restaurant is a fade; the older street preview stays reference only.
- [ ] **DRAW/CHECK — EM-03 Search montage.** A compact set of reusable exterior/still shots for Emera searching, ending at Fang's Point; use existing locations instead of building every mentioned stop.

Sources: [escape scene plan](design/levels/haven_escape_scene_and_asset_plan.md), [drone bay context](ai_context/scenes/emera_drone_bay.md).

## P2 — Skyway Bar supplementary gestures

- [ ] **CHECK/DRAW — BAR-01** Alex seated finger-drumming, drinking, table slam, temple touch; Evan calming him; Rose signaling/drinking; seated Sophetia.
- [ ] **CHECK/DRAW — BAR-02** Waitress/tray and full/empty beer props; patron glance/reaction to Alex's outburst. Only a few patrons, not a crowd.
- [ ] **PROCESS — BAR-03** Recovered bar kit is staged; inspect/promote needed pieces rather than redrawing the entire bar.

The bar conversation and background population are implemented. Source: [Skyway Bar context](ai_context/scenes/skyway_bar.md), [recovered kits](design/levels/fangs_point/INTEGRATION.md).

## P2/P3 — Other polish and integration

- [ ] **PROCESS/CHECK — Rose.** HD master handoff(s) vs current legacy x1 street/hospital/escape atlases; use exact approved source before drawing. Verify required interaction/paired actions.
- [ ] **PROCESS — Sophetia.** Base HD cast active (idle, walk, run, talk, reach, hurt). Twenty approved additional sheets filed, including jump, dash, attacks, portraits, KO and abilities; process those needed rather than regenerating the set.
- [ ] **CHECK — Study.** Review Alex group poses/vitals alignment, medical staff locomotion and Xeras walk; prioritize any defect visible in the current build.
- [ ] **CHECK — Tim.** Sale-board beard continuity and distinct half-vial handoff; confirm ichor visual consistency before redraw.
- [ ] **CHECK — Hospital escape.** Verify paired hospital actions, HD versions of legacy scene overrides and outfit consistency; only supplement confirmed holes.
- [ ] **CHECK — Opening.** District lights going out, red fluid flow in Project tubes, Haven cyan light reveal and institutional emblem; review only currently unresolved gaps.
- [ ] **STAGE — Entire Haven route.** Play through and replace visible placeholders; author frame approval, runtime staging and audio are separate from artwork production.

Source: [non-background art status](design/non_background_art_status.md) (older audit; use current packs and integration records instead of treating its old gaps as definitive).

## DONE / do not regenerate by default

- Fang's Point continuation (2026-12-24): see "Do not generate again" under Fang's Point. Processed in full, staged except Xeras's left walk and sweep.
- Maintenance room (2026-12-24): plate, windows, props, FX, 36 key poses, Evan's hospital stand and walk, six left-facing Alex drawings, 24 hospital portraits, parts tray.
- Emera's lift ride and Uncle Pai's (2026-12-24): lift kit, farm, suns, restaurant, meal props, 24 HD Emera poses.
- Opening/Haven morning environment and cast package; two integrated street toughs (eight source boards, 68 frames).
- Upgraded Evan base, physical attacks, core movement and dialogue; Alex hoodie/tank top, bedroom, skateboard, hospital and Study variants; Alex combat package (32 sheets, 168 body frames plus FX).
- Darcy HD, Chuck HD and diner pairing; illustrated Sadem and Xeras base designs.
- Prologue party guest packs and street/resident/vendor atlases.
- Skyrail and Steamworks train/station/entrance/hallway/balcony art in `level1_errand`.
- Guardian HD (51 frames), inspection drone HD, mechanical soldier cinematic base.
- Sophetia approved HD master and base cast, Fang's Point wrench/hostage pair packs, Blue Rose HD master/parts and gangplank (six drive locations and their states).
- Existing Fang's Point plates and staged prop/FX kits: service door states, checkpoint/industrial corridor/hangar, bar, dock, collapse, light, shadow, drives, dawn clouds. Verify/promote before replacing.

## Retrieval references

- [AI context index](ai_context/INDEX.md) — current character and scene packs.
- [Assistant protocol](ai_context/ASSISTANT_PROTOCOL.md) — targeted retrieval, art lifecycle and handoffs.
- [Integration queue](INTEGRATION_QUEUE.md) — outstanding processing, approvals and implementation.
- [Art status registry](ai_context/registry/art_status.json) and [character coverage](ai_context/registry/character_coverage.json) — actual runtime/lifecycle evidence.
- [Act I plan](design/adaptation/chapters/act1_haven.md) — story and scope (older status paragraphs may be superseded).
