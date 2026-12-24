# Current art objectives

**Last reviewed:** 2026-12-24 (Haven slice audit against `main`).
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

## P1 — Fang's Point finale (next recommended package)

- [ ] **DRAW/CHECK — FP-01 Xeras.** Dock arrival and confrontation, casting and overhead destructive sweep; shadow tide separate. Reuse existing idle/talk/orders; redraw walk both directions only as needed (asymmetric uniform and eyepatch, existing right-facing loop changes angle).
- [ ] **DRAW/CHECK — FP-02 Split.** Evan pushing Alex away; Alex reaching back; Rose ushering Alex out; Sophetia's light/ring attack and floor cut; party reactions and Evan/Sophetia descent; top view of cut floor. No precognition flash (approved scene timing).
- [ ] **DRAW — FP-03 Descent.** Evan grabbing doorknob and recoiling, Sophetia aiming ring (`evan_knob_grab`, `evan_knob_recoil`, `sophetia_ring_aim`). Door states already exist.
- [ ] **DRAW/CHECK — FP-04 Window confrontation.** Alex at window, involuntary shadow strike, pulling shadows back and collapse; Rose drawing/firing pistol and being hit; Sadem and mechanical soldiers intercepting. Preserve the approved outfits and recognizable characters.
- [ ] **DRAW/CHECK — FP-05 Open sky.** Open-sky departure/fall set, foreground crane layer for hangar occlusion, distant military gunship at the right scale (roughly 100 ft). Reuse filed dawn/coast plates and existing gunship design.
- [ ] **PROCESS/STAGE — FP-06 Fall.** Approved release, drive cast, plunge, Evan railing, Emera climb and repair, deceleration/wet recovery art is filed but not cut; assess matte on railing frame. Shared transform for ship and occupants needed; choreography, dialogue and overlapping perspectives still need integration. The Blue Rose design, gangplank, drive states, wrench and hostage actions already exist.

Sources: [Fang's Point integration](design/levels/fangs_point/INTEGRATION.md), [scene brief](design/gdd/briefs/fangs_point.md). The current five-room level is a draft test, not a shipped campaign finale.

## P1 — Maintenance room (first-magick / telekinesis tutorial)

**Active art pass (2026-12-24):** Author selected maintenance room next. Recovered the December 1 [moonlit room layout](https://chatgpt.com/library?file_id=libfile_56424b68a09c81919adf768b49bf1475&account_id=personal), [two-cabinet layout](https://chatgpt.com/library?file_id=libfile_59cf9a645ad881918cb2bef975bbf486&account_id=personal), [dual-light staging preview](https://chatgpt.com/library?file_id=libfile_c9eef6eaea448191977176e1000d5c27&account_id=personal) and [maintenance prop sheet](https://chatgpt.com/library?file_id=libfile_be2912f975448191b041eb5ccf7537c3&account_id=personal). Earlier approval is not verified. Prior room places door on right, phone/cabinet baked in; dual-light preview also includes actors and lit fixtures. Adapt the established visual identity to current left-door level geometry, a clear floor lane, pale moonlight only, central window and right desk; leave phone, clock, cabinet and movable parts as overlays. Existing prop designs include upright cabinet, low horizontal cabinet, on/off-hook telephone and handset; evaluate scale, true fallen orientation and matte before reusing. Reuse engineering kit for loose parts. Clean environment plate (2048×768, left door, centered moonlit window, fixed shelving and desk, clear floor) **author-approved** 2026-12-24; original SHA-256 `f5adcacc085c89d9019ca0a4561bb299d482eb153843ae6bb6a629c404bbf490`. Pending handoff packaging and runtime integration. Window reveal still needs separate layers; avoid baking reveal timing into the static plate. Interactive prop sheet (1536×1024, upright/toppled four-drawer cabinet, 4:12 clock, on/off-hook telephone, detached handset and coiled cord) **author-approved** 2026-12-24; SHA-256 `d9ed1e91bc649f3285371e256b85e54de768be0f51b03f57d7c7a8facaa7d6d3`. PROCESS: trim alpha fringes, normalize matching telephone pivots, separately slice all seven objects/states. Matched two-state window panorama (cloud/ocean only → narrow green coast revealed through cloud break) **author-approved** 2026-12-24; SHA-256 `11a71973f3f9fc78ca644e95f9ca36a077520a4ea5b4ffe9873e9a54a400f2b3`. PROCESS: slice horizontally, align moon/horizon, composite behind mullions and reveal at Alex dialogue cue. Progressive ordinary hospital sketch (blank office paper, line layout, detail, finished blue-black pen hatching; no Sketch magick) **author-approved** 2026-12-24; SHA-256 `c0b0ee9250ec0090a25bdcd3b597595e63d9690c003082b2e2335ae6ea31be6a`. PROCESS: slice four paper states and align outlines, reveal over the existing three drawing interactions. Six-frame HD Evan seated drawing/interrupt sheet **author-approved** 2026-12-24; SHA-256 `a5058c5006b55c174c10801264bc0ff5d8594035d1e0948e66e76343694c8`. Matched the integrated gray hospital/escape outfit reference; keep chair, paper and desk separate and align seated feet/hip/tabletop contact. Six-frame HD Evan telephone/voicemail sheet **author-approved** 2026-12-24; SHA-256 `5f9151c23f52d6184049e5a2b4788ead335ea997157633d20d411d8337c59be6`. Composite on/off-hook phone base and cord separately; receiver is held in actor poses 2–6. Six-frame HD Alex anxiety/first-magick reaction and demonstration sheet **author-approved** 2026-12-24; SHA-256 `4b436ada938f3dc69e974d25f1863fef90789ebfcdce62d12f7f1206551d95f5`. Body-only, right-facing; stage toward shelf or adapt direction while retaining approved tattoo continuity, FX separate. Reuse Alex's integrated hospital idle and eight-pose walk for pacing rather than redraw. Six-frame HD Alex ear-cover/privacy sequence **author-approved** 2026-12-24; SHA-256 `995ca8d08b799b7ec64746f7fc0695363b0ac2d7b9398a5d12ac13cc9c081b7b`. Hold ears-covered poses during voicemail, shoulder shrug for his line, release after call. Six-frame HD Evan hesitant first-magick reach/reaction **author-approved** 2026-12-24; SHA-256 `ec57ab5075dc986a9fadef4dc0c59b702517630c8c6da55e55cce11809c06f25`. Stage initial failed reach, inward attention to red star, successful fingertip lash, shock and head pain; reuse successful reach during practice; keep body/Evan effects separate. Six-frame HD Rose replacement-clothes arrival/carry/handoff/beckon **author-approved** 2026-12-24; SHA-256 `611f2eba5b524d4c8432c7806b0d464c52a8f01d35ab4b6c69b7f7331823c935`. Retain white hospital disguise; bundle included in carrying/contact poses, cut to empty hands after transfer. Next: separate tutorial FX, then package approved sources and staging notes.

- [ ] **DRAW/CHECK — MR-01 Environment.** Painted moonlit maintenance-room plate, file cabinet upright/fallen, brass-key wall telephone with detachable handset, clock (4:12 AM), desk/shelf dressing, layered window/cloud/ocean/coast reveal. Reuse registered engineering kit for loose parts.
- [ ] **DRAW — MR-02 Story actions.** Progressive ordinary hospital sketch, Evan drawing and phoning, Alex demonstrating telekinesis/covering his ears, Rose carrying the replacement clothes bundle. Match their current hospital/escape outfits and avoid prematurely revealing Sketch powers.
- [ ] **DRAW/CHECK — MR-03 FX.** Readable shadow grasp/tether and target feedback; shelf/cabinet movement; retain separate props and effects.
- [ ] **STAGE — MR-04** Replace provisional vectors/particles and confirm the tutorial and transitions in play.

Source: [first playable pass](design/levels/maintenance_room_first_pass.md). The room and dialogue are already implemented.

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

**Active art pass (2026-12-24):** the author chose Emera's lift and restaurant next. Recovered the [December 1 approved lift handoff](https://chatgpt.com/library?file_id=libfile_992b28c62ab48191ad13fcf76adaa45f&account_id=personal) (`city_of_shadows_emera_lift_codex_handoff.zip`); all 11 image SHA-256 hashes match its manifest. Source package is in Library, not yet integrated into current main. Older handoff moved voicemail onto lift and skipped breakfast; the current restaurant request restores the manuscript sequence as the proposed staging: phone buzz/check in ascent, street arrival, soup, then voicemail and concern. Confirm exact blocking with author.

- [ ] **PROCESS — EM-01 Lift and infrastructure.** Approved carriage and hardware, shaft structure, industrial processing midground and far panorama, farm background, artificial sun states and three staging previews recovered. Reuse originals: fixed carriage and character, background scrolls down, structural divider behind actor, controlled light blend. Drone repair and scrap test already built.
- [ ] **PROCESS — EM-01b Lift character.** Existing eight approved phone key poses (reach, retrieve, read, tap, listen, concern, look ahead, lower). New six-frame HD standing phone-check board **author-approved**. Match current HD Emera before activation; she checks but does not play the message until after eating. A candidate street-level preview exists in Library, confirm before reuse.
- [ ] **PROCESS/STAGE — EM-02 Restaurant.** Revised Uncle Pai's background (subtle Albian/Japanese influence: noren, paper lantern, lattice and ceramics) **author-approved** 2026-12-24. Matching furniture/meal board (two booth seats, pedestal table, chair, three bowl fill states, utensils, napkin, cup, teapot, tray) also **author-approved**; clean alpha fringes and align bowl state pivots when slicing. Six HD seated soup-eating poses also **author-approved**. Six HD seated voicemail/concern poses **author-approved**. Six-frame HD hurried departure board (rise, retrieve backpack, shoulder it, walk) **author-approved**. Standalone backpack/phone prop board **author-approved**. All seven new sources and six recovered lift sources packaged, with references and SHA-256 provenance, in [Emera_Lift_and_Uncle_Pai_Approved_Art_Handoff.zip](https://chatgpt.com/library?file_id=libfile_0706c95dcc0c8191a24fcbcf9ecd0c46&account_id=personal). **PROCESS/STAGE next:** slice, register, integrate and review in-game; no new boards required for the core sequence. Reuse existing residents/vendors for a few patrons/staff unless author requests new cast. Approved art is not yet integrated.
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
