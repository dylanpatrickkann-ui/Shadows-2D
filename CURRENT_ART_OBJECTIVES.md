# Current art objectives

**Last reviewed:** 2027-01-01 (Subterranean EDK v1 integrated; author review pending. 2026-12-31: package A11, Imperial irregulars, integrated; author review pending. 2026-12-25: Act I plays end to end; visible gaps in play order: [polish backlog](design/levels/act_one_polish_backlog.md), section 2. 2026-12-24: Fang's Point finale staged to the sea, its art production closed; maintenance room with its supplement and Emera's lift and Uncle Pai's merged to `main`, PR #38 and #39; Haven slice audit).
**Current focus:** Act II / the Empire; the author accepted the end-to-end Act I pre-alpha vertical slice and deferred broader sprite-style normalization until pose coverage is known. Retain outstanding Act I polish and existing art approvals below.
**Purpose:** Read this first when asked what art we need, what to generate next, or where art production left off. This is a short, living priority list, not a duplicate asset registry or a claim that every listed proposal is author-approved.

**Enemy production planning (2026-12-26):** [139 approved enemy attack and animation designs](design/bestiary/ATTACK_ANIMATION_REVIEW_2026-12-26.md) now provide the body animation estimates, reusable foundations and procedural rendering requirements for Act II and future books. [Central whisper library](design/bestiary/whisper_library.json) is design-only. Prioritize actual Act II encounter dependencies; audit runtime art before drawing, and reuse elemental, mechanical and combined Beyond FX rather than duplicating effects. The second checkpoint covers all corporeal/spectral undead, necromancers, demons and witches. Ghosts use existing NPC bodies and effects; Life Drain reuses the procedural beam system (Sophetia's beam infrastructure, distinct visuals and inward flow). Favor shared procedural seals, attachments, illusions and spell FX. The author also wants reusable engine-independent visual assets for Total War: Shadows; game-specific combat integration remains separate. The third checkpoint covers ordinary wildlife/livestock, lesser/greater magickal beasts, aquatic/ancient creatures, six Imperial mage types and Chainer Acolyte. Prioritize shared animal rigs, procedural articulated serpentine/arthropod/wing anatomy, independent riders, partial submersion, reusable elemental FX and existing humanoid casting; reuse ordinary crow sprites for Yarth with authored manifestations and gates. No new art was produced or integrated by the review.

## Status and workflow

- **DRAW** — new art or a definite missing pose/state. Check the specific character/scene pack and approved sources before generating.
- **CHECK** — verify an existing source or runtime family; redraw only the uncovered portion.
- **PROCESS** — source art exists; review, slice, pack, register and/or stage it without regenerating.
- **STAGE** — chiefly implementation, composition or engine work; not a new art request by itself.
- **DONE** — delivered/registered coverage; retain for future reference rather than commissioning duplicates.

Update this file whenever the author changes priorities, approves a sheet, packages a handoff, or an integration lands. Mark approved originals **PROCESS** until the relevant runtime/approval tracks are verified; record the package, PR/commit and remaining gaps. Move genuinely completed work into the DONE section. Do not infer approval from a file's existence. For specific tasks use the normal task router and relevant context pack; do not re-audit the entire repository at the start of every new art conversation.

All character art must match the approved illustrated Evan benchmark (`art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png`) in the project sources, plus the character's own approved identity, clothing, scale and palette. Full bodies, clear separation, clean transparent backgrounds, consistent anchors, separate effect layers where appropriate. Generate one requested animation sheet at a time for author approval; package approved sheets with manifests/instructions. Keep original bytes intact. No new combat stats or unapproved story beats.

## Caves and mines: Subterranean EDK v1 (2027-01-01)

- [x] **INTEGRATED, REVIEW PENDING: SUB-01 to SUB-16.** 99 pieces, walls to parallax, plus repeating surfaces; the Ostet cave, the Alainne cave and the mine mouth on the ore road; demonstration level `test_subterranean` ([record](design/levels/subterranean_edk/INTEGRATION.md)). Do not generate again.
- [ ] **AUTHOR REVIEW:** light, wall and column size, and the three questions in the record.
- [ ] **STAGE, later:** the smugglers' hideout (A2 Calais), the predator den in the Alainne forest, natural passages in Ardenne's catacombs and Fort Grossir's tunnels. No new art needed.
- [ ] **DRAW, later, if wanted:** crypt and catacomb masonry, fort masonry, Mist-changed caves. Separate packages; not approved here.
- [ ] **STILL A BOX in these rooms:** the cave treasure (E2), the abandoned gear and the creature (A1). The creature waits for the author's choice.

## Act II: Tulio's ship and the wreck (2026-12-29)

Source approved and staged in Godot; **author review in the engine is pending**, so nothing here is DONE. Record: [integration](design/levels/act2/TULIO_SHIP_INTEGRATION.md); plan: [art plan](design/levels/act2/TULIO_SHIP_ART_PLAN.md) (from draft PR #50).

| Package | Source | Processed | Integrated | Tested | Author review in engine |
|---|---|---|---|---|---|
| TS-01 ship, masts, sails, helm (MV-006) | approved | yes | yes | yes | pending |
| TS-02 deck (BG-036), TS-03 below decks (BG-037) | approved | yes | yes | yes | pending |
| TS-05 Tulio (CH-035, PT-002) | approved, frame 9 replaced by TS-05D-F09 | yes | narrative poses and six portraits | yes | pending |
| TS-06 modular crew (NPC-005) | approved | yes | 3 bodies, 12 men, 14 motions | yes | pending |
| TS-07B Couronne harbour (BG-031) | approved | yes, crosses and banners replaced by approved heraldry | yes | yes | pending |
| TS-08 Evan and Emera on the rope | approved | yes | yes | yes | pending |
| TS-09 beach and Blue Rose wreck (BG-039) | approved | yes | yes | yes | pending |

- [ ] **DRAW, later:** archaic pistols (a code-drawn stand-in is in the crew's hands); Tulio's fencing and wind magic for B02 stay a separate package.
- [ ] **CHECK:** Evan drawing with smoke in street clothes; Evan lifting the sword out of the wheel (nearest approved poses are used).

## Act II approved art, seven batches (2026-12-30)

**DONE: source and staging approved by the author, 2026-12-30.** [record](design/levels/act2/APPROVED_ART_INTEGRATION.md); per board: [inventory](art/sheets/act2_approved/INVENTORY.csv).
**Do not generate again:** YARTH-01 to 11, GRETTA-01 to 16, XD-01 to 07, AC-01 to 09, HX-01 to 08, AV-01 to 07, RN-01 to 13 with RN-09-F03.

- [ ] **LATER (author, 2026-12-30):** art consistency, Alex's Act II clothes among it, is a pass the author makes after the whole pre-alpha is done. Do not repaint or commission for it now.
- [ ] **STAGE, later:** the pickpocket Gretta lifts by the collar; her strength drawings; Rainoc's ritual and fainting. Cut and registered, no scene yet.
- [ ] **DRAW, later:** the craft's cockpit (deferred by the author).

## Act II prelude: what replaces the stand-ins (2026-12-29)

All of the prelude (2.01 to 2.17) plays with final words; these are the pictures it plays without. Ordered by how much of the act they carry. Every item names
the scene that waits for it; the scene's `poses` and `actors` are where the finished sheet is plugged in. Side view, facing right unless said, transparent, the
character's own approved palette; heights as in the [scale rules](design/rules/render-scale.md). Units and stand-ins: [FINISHED.md](design/levels/act2/FINISHED.md).

1. - [x] **DONE: Yarth (CH-037).** 62 crow drawings, smoke, feathers, the seal in three states; in the chamber, the park, Alainne, the inn and A1; staging approved 2026-12-30 ([record](design/levels/act2/APPROVED_ART_INTEGRATION.md)). Do not generate again.
2. - [x] **DONE: Gretta (CH-036, PT-002, PR-002).** 43 drawings, 38 with the axe, six portraits; staging approved 2026-12-30 ([record](design/levels/act2/APPROVED_ART_INTEGRATION.md)). Later: a fuller walk (4 now).
3. - [x] **DONE: Rainoc (CH-039, PT-003, PR-009).** 64 drawings, six portraits, sabres and knives; 2.12, E1 to E5 and the lessons; staging approved 2026-12-30 ([record](design/levels/act2/APPROVED_ART_INTEGRATION.md)). Later: a walk with drawn sabres, a salute.
4. - [x] **INTEGRATED, REVIEW PENDING: Mays (CH-040, PT-003).** 41 drawings, six portraits; 2.09, 2.12, 2.13, E1 to E5 ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)). Do not generate again. Her lash and fall wait for a scene.
5. - [x] **INTEGRATED, REVIEW PENDING: Tulio's combat sheet (CH-035).** 22 drawings, all used in the duel and in 2.16, 2.17 ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)). Later: steps between the blows.
6. - [x] **INTEGRATED, REVIEW PENDING: the Kindred creature.** 21 drawings, tongue and mouths as loose pieces; 2.16 ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)). Damage and defeat are kept for a recurring enemy.
7. - [x] **INTEGRATED, REVIEW PENDING: the spider horror (B11).** 21 drawings; 2.17 ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)).
8. - [x] **INTEGRATED, REVIEW PENDING: Imperial soldiers and Couronne guards (NPC-006, part of A12).** Four looks; 2.11, 2.17, E1, E2, S5 and the spearman ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)).
9. - [x] **DONE: Alex and Rose as a pair** (2.06, 2.08), seated, on the stairs, walking; staging approved 2026-12-30 ([record](design/levels/act2/APPROVED_ART_INTEGRATION.md)).
10. - [x] **INTEGRATED, REVIEW PENDING: at the inn (2.14).** Rose asleep, waking, talking; Alex in bed with the board ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)).
11. - [x] **INTEGRATED, REVIEW PENDING: rooms.** The church, the inn, the shack, Couronne streets, docks, slums, gate, wall with the furrow, corrupted street, ritual ruin ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)). **STILL DRAW:** the city whole, from the hill above, by night (2.09).
12. - [x] **INTEGRATED, REVIEW PENDING: small things.** The chain, deck wood, pilgrims, the boot knife, Evan crawling and with tendrils ([record](design/levels/act2/PRELUDE_ART_INTEGRATION.md)). **STILL DRAW:** airships far over the hills (2.12).
13. - [x] **INTEGRATED, REVIEW PENDING: Case (CH-041, PT-003).** 78 drawings, eight portraits; the camps E1 to E5 and the two scenes of Chapter Eleven ([record](design/levels/act2/CASE_DRONES_ART_INTEGRATION.md)). Do not generate again. The run, the views from the front and back and the ritual wait for a scene. Later, if wanted: a second half of the walk with the other arm forward.
14. - [x] **INTEGRATED, REVIEW PENDING: Case's reconnaissance drone and field gear.** 42 drawings of the bird and its wrecks, 20 parts and tools ([record](design/levels/act2/CASE_DRONES_ART_INTEGRATION.md)). Do not generate again. **RESERVED:** the expendable construct (12 drawings), for scenes of Acts IV and V only.
15. - [x] **INTEGRATED, REVIEW PENDING: Imperial irregulars (A11, 2026-12-31).** Two bandits, brigand, highwayman, poacher, 12 props: 372 drawings, 228 in use, in Chapter Eleven's scene and all twelve fights of E1, A1, A2, A5, S1, S4 that have them ([record](design/levels/act2/IRREGULARS_ART_INTEGRATION.md)). Do not generate again: BANDIT-01 to 12, BRIGAND-01 to 08 with F10, HIGHWAYMAN-01 to 07, POACHER-01 to 08 with F11, A11-PROPS-01. **STILL DRAW, if wanted:** the leader's kick (Chapter Eleven, "A kick sent him rolling").
16. - [ ] **CHECK:** Mist crawler and skitterer (A13) against the approved bestiary designs before drawing; they are drawn by code now.

Smoke pictures, tendrils, glyphs and webs of light are drawn by the game (`strokes`, `design/rules/cinematics.md`): **do not commission them.**

## Fang's Point finale: art complete (author, 2026-12-24)

**No new Fang's Point art is requested.** Every beat from Xeras's entrance to the sea plays in the campaign level `fangs_point` with approved art; in-engine review found no gap that needs a drawing. **Author review of the staging is pending**, so nothing here is DONE. Record: [Fang's Point integration](design/levels/fangs_point/INTEGRATION.md); in-engine frames: [finale](design/levels/fangs_point/finale_2026_12_24_review.webp), [split and descent](design/levels/fangs_point/continuation_2026_12_24_review.webp).

**Status words here:** *source* = approved original filed; *processed* = cut and registered; *integrated* = plays in the engine; *review* = the author has accepted the staging.

### Do not generate again

| Art | Source | Processed | Integrated | Review | Note |
|---|---|---|---|---|---|
| **FP-01** Xeras: walks, command gestures | yes | yes | yes | pending | his left walk and `command_extend` are registered, unused |
| **FP-01** Xeras: overhead sweeps (12) | yes | yes | no | – | the ceiling falls without a gesture (author's direction); no level loads it |
| **FP-01** Shadow tide, coil, limbs | yes | yes | yes | pending | coil and limbs come from the recovered shadow kit, released by the author 2026-12-24 |
| **FP-02** Shove, retreat, ring cast, floor cut, fall and landing | yes | yes | yes | pending | `ring_recover` unused |
| **FP-03** Evan at the doorknob (6), Sophetia turning, aiming, warning (6) | yes | yes | yes | pending | 5 of 6 each; the plain stand and walk are unused |
| **FP-04** Alex and Rose at the window (6 each) | yes | yes | yes | pending | Rose's `reach_holster` unused |
| **FP-04** Rose: pistol, knife, struck down (18) | yes | yes | yes | pending | `knife_last` unused |
| **FP-04** Alex: eruption and restraint (12) | yes | yes | yes | pending | claws and maw are his approved combat effects |
| **FP-04** Sadem's hand on Alex's shoulder (6) | yes | yes | yes | pending | |
| **FP-04** Rose's pistol and dagger as props (6 views) | yes | yes | 4 of 6 | pending | the right-facing views are free for later use |
| **FP-04** Mechanical soldiers | yes | yes | yes | pending | existing 28-frame cast: eight in the corridor, six visible on the gunship |
| **FP-05** Departure plate, gunship reveal | yes | yes | yes | pending | plate used uncut |
| **FP-05** Crane, hook, arch, floor edge | yes | yes | yes | pending | cut from the hangar plate's own pixels, nothing redrawn |
| **FP-05** Gunship side view, twin turret | yes | yes | yes | pending | 100 ft against 36 ft, 2.78 to 1 |
| **FP-06** Release and drive cast, plunge, Evan's railing, rail climb, repair, recovery (36) | yes | yes | yes | pending | Emera's `reach` and `brace_rail` unused |
| **FP-06** Blue Rose, six drives, gangplank, damaged hull | yes | yes | yes | pending | |
| Sophetia: 18 more sheets (portraits, dash, jump, wards, beam, aid, ritual and others) | yes | no | no | – | filed 2026-12-20; check these before asking for any Sophetia pose |

Sophetia's light is drawn in code (`beam`, `motes`): never commission light sprites for her.

### Open, no art needed

- [ ] **AUTHOR REVIEW.** Play the act from New game, or the test menu's "Fang's Point: …" entries.
- [x] **DECIDED (author, 2026-12-24).** Both forward drive pairs die. The "End of Act I" card stays where it cuts into the fall, for now.
- [x] **ENGINE (2026-12-25).** Followers: Evan behind Sophetia, the party on the concourse, Rose beside Alex. Still open: sound.

### Optional, only if the author sees it in review

- [ ] **CHECK — Rose, HD single sheet.** Idle, walk and run in the street coat. Now visible in play: as a follower she walks the concourse and runs to the window at density 1 beside density 4 and 6 figures. See Rose under P2/P3 and the [polish backlog](design/levels/act_one_polish_backlog.md).

Sources: [Fang's Point integration](design/levels/fangs_point/INTEGRATION.md), [scene brief](design/gdd/briefs/fangs_point.md). Since 2026-12-25 it is the campaign's Act I finale; author review of the staging is pending.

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
- [ ] **DRAW/CHECK — EN-04 Mechanical Soldier.** Registered 28-frame set already covers idle/walk/rifle raise/aim/block/mauled/damaged. Add actual firing/attack, hurt and shutdown/death where combat requires them. The corridor poses are staged at Fang's Point (2026-12-24).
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
- [ ] **PROCESS — Sophetia.** Base HD cast active (idle, walk, run, talk, reach, hurt). Eighteen approved additional sheets filed and not cut, including jump, dash, attacks, portraits, KO and abilities; process those needed rather than regenerating the set.
- [ ] **CHECK — Study.** Review Alex group poses/vitals alignment, medical staff locomotion and Xeras walk; prioritize any defect visible in the current build.
- [ ] **CHECK — Tim.** Sale-board beard continuity and distinct half-vial handoff; confirm ichor visual consistency before redraw.
- [ ] **CHECK — Hospital escape.** Verify paired hospital actions, HD versions of legacy scene overrides and outfit consistency; only supplement confirmed holes.
- [ ] **CHECK — Opening.** District lights going out, red fluid flow in Project tubes, Haven cyan light reveal and institutional emblem; review only currently unresolved gaps.
- [ ] **STAGE — Entire Haven route.** Connected and played end to end 2026-12-25; what still looks unfinished is listed in the [polish backlog](design/levels/act_one_polish_backlog.md); author frame approval, runtime staging and audio are separate from artwork production.

Source: [non-background art status](design/non_background_art_status.md) (older audit; use current packs and integration records instead of treating its old gaps as definitive).

## DONE / do not regenerate by default

- Fang's Point, whole sequence (2026-12-24): see "Do not generate again" under Fang's Point.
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
