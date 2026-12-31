# Series bestiary: integration record and backlog

**Source:** `City_of_Shadows_Bestiary_Claude.zip` (author-approved design roster, 2026-12-06): `BESTIARY.md` and
`enemy_catalog.json` (178 entries), both filed unchanged in this folder.
**Audited against:** `main` 26e6d92 (2026-12-06) and the Book One adaptation plan (branch `book-one-adaptation-plan`, 47c3922).
**Status:** planning only. No enemy, AI module, level, engine code or art was changed by this pass.
**AI pass (2026-12-21):** Book One roster AI (engine S02/S04/S05/S06/S11/S12 partial, 24 modules, 42 enemy files, draft numbers): [AI_PASS_2026-12-21.md](AI_PASS_2026-12-21.md).

**Detailed attack/animation review (2026-12-26):** [ATTACK_ANIMATION_REVIEW_2026-12-26.md](ATTACK_ANIMATION_REVIEW_2026-12-26.md) is the newer author-approved checkpoint for 139 existing archetypes across eighteen complete families and seven of ten Imperial mage/Church entries; supersedes conflicting individual attack/animation proposals, not existing named boss outcomes or lore gates. [Whisper library](whisper_library.json) holds approved exact quote text and event-gating requirements. All changes in this pass are design-only. Earlier integration audit below is historical, not a current implementation inventory; see the new checkpoint and Act II systems/greybox for updated coverage.

## How to read this folder
| File | What it is | Authority |
|---|---|---|
| `BESTIARY.md` | The approved roster, lore rules and production notes | **Canon for enemy design.** Read §1 before touching any enemy. |
| `ATTACK_ANIMATION_REVIEW_2026-12-26.md` | Latest approved attacks, AI, animation estimates, shared rendering/FX and review progress | Newest detailed review for its 139 entries |
| `whisper_library.json` | Approved centralized quote bank, source and gating policy | Planning data; never load as-is |
| `enemy_catalog.json` | The same roster as data | Planning aid only. **Never loaded by the engine or used as a registry.** |
| `catalog_mapping.csv` | Each of the 178 entries → phase, priority, Book One use, runtime id, existing art, reusable parts, engine systems, art package | This pass's recommendation; edit as decisions land. |
| `engine_systems.csv` | Reusable engine capabilities S01–S19 | Proposal |
| `art_packages.csv` | Art production packages A01–A17 | Proposal |
| `work_items.csv` | Ordered, incremental backlog B-001… (milestones M0–M5) | Proposal: work top to bottom |
| `open_decisions.csv` | D01–D09, the author decisions this pass needs | Open |

Phases: **P1** Haven vertical slice (Act I, prologue → Fang's Point) · **P2** Book One (Acts II–V) ·
**P3** expanded library (Books Two–Four) · **P4** late series, boss references, Book Five frontline.
Counts: P1 14 · P2 44 · P3 97 · P4 23.

## Rules that carry into every enemy file
These come from `BESTIARY.md` §1 and the locked allegiance rules in `design/book_one_campaign_roadmap.md`.
- **Hostility is contextual.** Haven civilian machines are normally non-hostile, and security is restraint-oriented. Wildlife follows instinct. Demons, spirits and ghosts aren't automatically hostile. The engine needs a disposition model (S04) before most of this roster can ship.
- **Keep the lore sources distinct.** Beyond manifestations, conventional magick, the Chain, witchcraft (contracts, seals), necromancy and natural magickal beasts stay distinct in look and data (`family`, faction, damage type). Don't conflate the Chain with holy or elemental power.
- **Tick** flies (an intelligent missile). No crawling Tick, no subtypes. The Warhawk releases this exact enemy.
- **Tech runner and rogue constructs** reuse existing construct art plus overlays (S03). No new chassis.
- **Alex canid affinity** is an allegiance override on ordinary canid AI (S06). It isn't a spell, recruitment or command. It doesn't apply to other party members, mechanical Hounds or Alex's Beyond pack.
- **Sanity** is a warlock resource only. Enemy Sanity effects apply to warlock heroes; others get narrative or perception cues (S09).
- **Pacing gates.** No on-screen Mist creatures before Ch10 (hallucinations only). No wolf pack in Book One (author bible decision log; D04). Elite wolves only after LaCoeur. Manufactured warlocks and the frontline military come later.
- **Numbers:** none here. Combat values come from `design/rules/stats.md` and the engineer. The half-health canid retreat is the only approved numeric rule.
- **Runtime ids** stay as they are (`construct_drone`, `construct_drone_swarm`, `construct_gunner`, `street_thug`, `test_boss_foreman`). Catalog `design_id`s are planning labels mapped in `catalog_mapping.csv` (D05).

## Audit: what exists on main

### Enemies and AI
| Runtime id | Catalog entry | AI | Art | Used in |
|---|---|---|---|---|
| `construct_drone` | `inspection_drone` | Legacy hand-coded path (no `ai` block) | `drone_illustrated_atlas` (18 frames, density 4, integrated 2026-12-04) | Level 1 (3 spawns), `test_utilities` |
| `construct_drone_swarm` | `inspection_drone_swarm` (an encounter preset in the catalog) | `drone_charger` | Drone sprite at 75% | `test_enemy_ai` |
| `construct_gunner` | `construct_gunner` | `ranged_shooter` | Code placeholder (`figure`) | `test_enemy_ai` |
| `street_thug` | `street_brawler` | `melee_brawler` | Code placeholder | `test_enemy_ai` |
| `haven_tough` | none (named tutorial toughs; look shared with `street_brawler`) | `street_tough` | `haven_street_tough_cast` A and B (2026-12-21); reuse map `HAVEN_CRIMINAL_CAST.md` | `haven_morning` |
| `test_boss_foreman` | none (an engine test fixture; **not** the Guardian, D01) | `boss_rules` + 3 phases | Code placeholder (`brute`) | `test_enemy_ai` |

The AI system (`design/rules/enemy-ai.md`) is a strong base. It has JSON state machines, tell → active → recover attacks,
reactions, phases, modules, projectiles, zones, bounded summons, cover, per-spawn patches, waves and anchors.
Vocabulary: 9 move types, 34 conditions, 19 actions. Book One combat added control `resist`, dispel of `magical`
attacks, `sees_through_illusion`, `buff`, and player damage types (physical, light, eldritch, spell).

**Gaps that block the roster** (detail in `engine_systems.csv`):
1. **No sprite-sheet renderer for AI enemies** (S01). `drawAI()` draws code placeholders. No new enemy art can be shown until this exists. This is the first job.
2. **Every enemy targets the hero and is hostile once aggroed** (S04). There's no faction, disposition, neutral or afraid state, companion targeting or story override. The locked rules (Mist ignores warlocks; Imperial vs Sophetia; Rainoc's protection) and every neutral creature depend on it.
3. **No ambient, follower or flee behaviour** (S05, S07). Civilian constructs in Level 1 are props or NPCs.
4. **No player status effects or grabs** (S08). Enemies only do damage and `push_player`.
5. **No defeat variety** (S02). Everything rotates and fades, so the deer has no stable dead pose and Beyond can't disperse.
6. **No enemy guard or parry, vanish or submerge, ward fields, ally support or Sanity action** (S11, S12, S15, S13, S09).
7. `weak_to` and `resists` in enemy files are ignored by the engine (S19).

### Art that already serves the catalog
| Asset | Serves | Note |
|---|---|---|
| `drone_illustrated_atlas` (from the approved `malfunctioning_inspection_drone.png`) | inspection drone, swarm | Benchmark-level; production check only (A01) |
| `haven_constructs_atlas` (12 service constructs, ambient rows) | maintenance construct, loader (cargo porter), inspection drone ambient, civilian drones | No combat rows |
| `haven_mech_soldier_cast_atlas` (density 6, 24 frames) | Ch5 mechanical soldiers, **not in the catalog** (D02) | Walk, rifle, block or intercept, mauled |
| `art/source/bosses/security_construct/` (combat, breakdown) | **Guardian** | Design matches (sweep, cannon, exposed core). Figures are about 200 px, so regenerate at native size (D08) |
| Steamworks `04_industrial_constructs`, `07_effects` | loader, welder (ambient), sparks | Below density 4 for gameplay use |
| `level5` `drone_security_orb` (single frame), Level 5 `obs_drone` NPC, Level 6 observer/suspicion system | security Watcher | Needs a board |
| `level5_fx` Beyond pools and tendrils (hallucinations) | watching walls, tendril, hazards | Perception overlays, not enemies |
| `2026-11-28_beyond_creatures_test_v1.png` | Reference for crawler, watcher (eye cluster), hounds | **Pixel-art board, not benchmark quality: reference only.** Its names ("Gate Warden", "Seer Spawn") aren't approved |
| `haven_military_cast` library (officer, enlisted guard, red-eyed guard, warlock coat) | security officer, later Haven military | Library, no placements |

**Benchmark:** the approved illustrated Evan (`art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png`, density-4
atlases, 112 logical cell, feet 56,108). New enemy boards are cut with `tools/build_board_atlas.py` at density ≥ 4 for
their logical size (bosses are larger, so they need more source pixels). Don't upscale older low-detail art. Deliver VFX
(sparks, LEDs, shadow, seals, projectiles) on separate sheets.

## Book One requirements (from the adaptation plan)
| Beat | Catalog entries | Notes |
|---|---|---|
| L1 drone encounters | inspection_drone (swarm) | Done |
| Ch5 Fang's Point boss | **guardian** | Only Haven boss, game-original, author-confirmed. One phase; TK-thrown cargo exposes the core; must be winnable without TK |
| Ch5 Sophetia's escape | sentinel (+ marshal, bulwark optional) | Fights or light pressure? (D06) |
| Ch5 corridor and airship | mechanical soldiers (not in catalog) | D02 |
| Ch8 Couronne docks guards | levy, spearman | Short, "involuntary in tone" |
| Ch10–19 Mist | beyond_crawler, maw, tendril, skitterer, watcher, stalker, many_limbed_horror, hazards | Manuscript creatures mapped in D03 |
| Ch11 road bandits (Devour gate) | bandit, brigand, highwayman, poacher | Seven bandits; the scripted gate stays separate from generic AI |
| Ch11 Imperial patrol | swordsman, archer, chainer_acolyte | First precog arrow dodge; Chain weakens Evan (S15) |
| Ch12–13 Case's drones | shrike (scouts), tick (suicide drones) | |
| Ch13–14 travel | horse, crow, deer (**story-critical kill**), countryside ambience | |
| Ch15–17 Kantsville skies | griffon, lesser_drake, wyvern | Silhouettes only |
| Ch19 Honeyed Ham | many_limbed_horror (proposed = spider baby), beyond_lost | Horror ignores Alex, targets patrons |
| Optional expansions | warhawk (Fort Arres), knight or champion (Sir Goff), hedge_mage (Remereux is bespoke) | Only if confirmed (fidelity D18) |

Out of catalog scope (named encounters): the four-armed serpent (B07), the crab ram, Rainoc, Mays, Case, Yarth, Gate Alex.

## Recommended order
1. **M0** (B-001, B-002): file this folder; get answers to D01–D09.
2. **M1 Foundation** (B-010…B-014): S01 renderer → S02 defeat → schema → S04 allegiance v1 → S05 ambient. Each is one engine change with a probe and an unchanged regression baseline.
3. **M2 Haven slice** (B-020…B-030): Guardian (art, weak point, enemy, test arena) → Sentinel (art, guard) → Watcher → ambient constructs → Ch5 soldiers → drone and gunner checks.
4. **M3 Book One systems** (B-040…B-049), before Act II content.
5. **M4 Act II content**, then **M5 Acts III–V content**.

Drafts included with this pass: `art/requests/guardian.artreq.json` and `art/requests/sentinel.artreq.json`. Prompts and
row lists only; generate and cut after D06 and D08.

## Drawn casts any encounter may reuse (added 2026-12-30)

Looks only: no encounter, number or allegiance comes with a drawing. "Fights now" says who uses it today.

| Cast, character | What is drawn | Fights now | For a new enemy |
|---|---|---|---|
| `imperial_guard_cast`: `imperial_guard`, `imperial_guard_b` | march, thrust, swing, hit, stagger, kneel, hands up, sitting | `couronne_guard`, `spearman` | complete; a spawn picks the face with `"render": {"char": "imperial_guard_b"}` |
| `irr_bandit_cast`: `irr_bandit`; `irr_bandit_b_cast`: `irr_bandit_b` | stand, walk, run, swing, lunge, backstep, hit, stagger, fall | `bandit` | complete; a spawn picks the short sword with `"render": {"cast": "irr_bandit_b_cast", "char": "irr_bandit_b"}` |
| `irr_brigand_cast`, `irr_highwayman_cast`, `irr_poacher_cast` | the same; guard, guard break (brigand); two cuts, thrust, dodge (highwayman); bow, knife, retreat (poacher) | `brigand`, `highwayman`, `poacher` | complete |
| `irr_<name>_scene_cast` of all five | surrender, talking, laughing, turnarounds, heavy blows, the leader's punch | nobody: scenes | `give_up` serves a non-lethal `defeat` |
| `imperial_guard_march_cast`: `imperial_guard_c`, `imperial_guard_d` | standing, marching | nobody | people in rooms only, until their heads are laid over the drill board (`tools/derive_act2_prelude.py`) |
| `kindred_cast`: `kindred_maw`; kit `kindred_parts` | prowl, lope, leap, climb, rear up, attack, stagger, defeat; tongue in eight shapes, four mouths | nobody: a figure of the scene in 2.16 | animations `idle walk run climb attack stagger defeat` are registered; needs a design entry and the author's numbers |
| `spider_horror_cast`: `spider_horror` | walk, descend, grasp, rear, hit, collapse, dead | nobody: a cutscene only (author, 2026-12-30) | animations `idle walk run attack rear stagger defeat` are registered |
| `imperial_pilgrim_cast`: `pilgrim_a` to `pilgrim_f` | standing, a step, fleeing or cowering | nobody | refugees, travellers, people to protect |
| `recon_drone_cast`: `recon_drone`; kit `case_drone_kit` | hover, cruise, bank, brake, take-off, landing, perched, scratched, bent wing, falling; wrecks and open service hatches; 20 loose parts and tools | nobody: Case's scout in E3.q2 is protected, not fought | base for the Shrike: animations `idle walk perch takeoff land damaged fall off` are registered; the Shrike keeps its placeholder until the author decides |
| `attack_construct_cast`: `attack_construct` | flight, poised, dive, glide, standing, wreck; red optic and crystal | nobody: reserved for scenes of Acts IV and V | not wired to the Tick, which by its design entry has no legs (this one has) |
