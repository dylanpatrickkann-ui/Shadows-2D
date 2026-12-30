# Enemy attack, behavior and animation review — December 26, 2026

**Status: author-approved complete design review; documentation only.** The author approved 55 existing catalog archetypes through Skeleton, 29 more through Coven Elder, 55 more through Chainer Acolyte, and the final 40 detailed reviews through Living Architecture. The Guardian was explicitly retained as implemented rather than redesigned. All 180 catalog entries across 25 families have an approved disposition: 179 detailed reviews and one retained encounter. This is not a new roster, runtime implementation, art completion status, final-cut approval, placement order or numeric combat balance pass. Earlier baseline [BESTIARY.md](BESTIARY.md), [BEHAVIOR_REVIEW_2026-12-08.md](BEHAVIOR_REVIEW_2026-12-08.md) and [Book One approved boss plans](../book_one_boss_planning.md) retain lore/roster/encounter authority. This dated pass supersedes conflicting *ordinary enemy* attack/animation proposals for reviewed entries. Preserve authored boss/story grants and resolutions; reconcile specific boss kits before implementation.

## Progress

| Family | Detailed reviews | Total family entries |
|---|---:|---:|
| Imperial irregular combatants | 5 | 5 |
| Imperial infantry and knights | 11 | 11 |
| Beyond lesser manifestations | 7 | 7 |
| Beyond intermediate horrors | 6 | 6 |
| Greater Beyond horrors | 6 | 6 |
| Spirits and elementals | 6 | 6 |
| Haven military terror constructs | 11 | 11 |
| Lesser and greater undead | 9 | 9 |
| Spectral undead | 4 | 4 |
| Necromancers | 5 | 5 |
| Demons | 8 | 8 |
| Witches | 6 | 6 |
| Passive wildlife and livestock | 12 | 12 |
| Ordinary hostile wildlife | 8 | 8 |
| Lesser magickal beasts | 8 | 8 |
| Greater magickal beasts and draconic family | 12 | 12 |
| Aquatic magickal beasts | 4 | 4 |
| Ancient and unusual creatures | 4 | 4 |
| Imperial mages and Church of the Chain | 10 | 10 |
| Haven civilian and domestic security | 10 | 11 (Guardian retained) |
| Haven human combatants | 11 | 11 |
| Manufactured warlocks | 4 | 4 |
| Alex's eldritch wolves | 5 | 5 |
| Humans touched by the Beyond | 3 | 3 |
| Beyond environmental hazards | 4 | 4 |
| **Total** | **179** | **180 across 25 families** |

All 180 entries are accounted for; the Guardian is the sole retained-as-implemented exception. Coverage is design review, not an art/implementation completion percentage. No new archetypes, encounters or roster IDs were added.

## Shared decisions and production rules

- **Art and scope:** match the upgraded illustrated Evan reference and established project palette/scale; use approved existing frames and compatible rigs first. The counts below are per animation concept estimates (not mandatory frame budgets or permission to draw every row from scratch). Recomputed from the approved row lists where conversational totals had arithmetic errors. Additional rows, procedural states, shared assets and authored variations are not additive unique sprite-sheet quotas. Treat attack tells, active frames and recovery as readable and independently timed.
- **Combat:** keep actual spatial positions, collisions and committed attack paths reliable despite strange animation. Telegraphs, stagger/recovery, guard-direction, ally attack scheduling and finite restraints preserve agency. Do not invent numeric timings, damage, costs, resistances, XP/loot or thresholds. Existing test values are draft. No automatic player input reading. Formations/rally are primarily tactical positioning and morale, not arbitrary damage/armor multipliers. Preserve phase/story/ability locks and legal-build paths. All new systems are opt-in, not global changes to shared AI modules.
- **Beyond:** normally recognize warlocks as kindred (unless provoked/authored exception); no manifestations before the existing chapter gate; Devour eligible subject to normal activation, Chain effective, usually disperse rather than truly die. Beyond frees rather than corrupts. No universal Sanity for non-warlocks; Sanity overlap should cap/diminish. No forced control reversal or unavoidable hits. Atmospheric noncombat Watchers, Stalkers, Colossi, Beholders etc. can exist without combat UI or rewards and must respect narrative gates. Flayed Hound affinity with Alex and detailed Emissary kit now explicitly approved. Personal summoned wolf pack remains Book Two onwards, Elites after LaCoeur.
- **Modular manifestations:** AUTHOR explicitly approves using whole/partial Beyond entities as manifestations, including eyes, mouths/teeth, flesh, appendages and tentacles as reusable independent pieces for spells, atmosphere, hallucinations, rituals and larger horrors (not always separate enemies). Design articulated body segments/joints/attachments and procedural extension, rotation, curvature, masks and scale. Especially prioritize Tendril, Many-Limbed Horror, Shoggoth, Colossus, Mimic, Hollow, Shrieker, Beholder, Folded Thing, Living Fracture and Emissary. Shoggoth's dynamic assembly should stand out from traditional sprite cycles. Reuse existing **combined Beyond effects set** (specifically Shrieker's Shadow Burst), and existing shadow/eye/teeth/limb effects; verify actual registered asset IDs before ordering anything. Doppelganger uses existing character sprites and reused overlays only; no new character animation or transformation sheets. Living Fracture uses procedural rendering, not conventional sprite sheets.
- **Centralized whispers:** [whisper_library.json](whisper_library.json) contains 31 approved protagonist-targeted lines plus one rare Emissary line, including all 18 exact author-submitted additions. Shared among Beyond manifestations, hallucinations, Mist and Sanity slippage; event gate, character, source, Sanity (warlocks only), cooldown/frequency, tone and delivery. Unresolved event-specific lines must be ineligible until an actual reviewed story flag is mapped; unassigned gates are not unrestricted. No new runtime IDs/flags or exact thresholds inferred.
- **Conventional magick / elemental FX:** AUTHOR explicitly wants effects reused across general FX and spells when suitable. Keep elemental effects independent; parameterize size, color, direction, duration, intensity. Wind darts/blades/gust/whirlwind/dust/leaves for Tulio, conventional mages and environment; firebolts/flame cones/bursts/trails/embers/Burning for Salamanders, pyromancers, drakes, reactive and environmental effects; water ribbons/waves/jets/barriers/ripples/Wet; rock fragments/cracks/eruptions/shockwaves/barriers. Gnome articulated stone and modular reuse explicitly approved. Preserve separate conventional structured symbolism, elemental spirits vs Beyond, and procedural Sophetia Light (do not commission her white Light sprites). Wisp uses procedural glow only.
- **Military machines:** Art Deco industrial forms; articulated rigid chassis, components, optics, hydraulics and shared independent machine FX (sparks, smoke, electricity, warning lights, propulsion, explosions, damaged fragments, repair and shielding). Do not replace mechanical soldiers' Book Two combat restriction; cinematic appearances stay. No ordinary bleed/poison/morale/madness, no Devour of purely mechanical constructs; consider existing electric/cold/heat and mass-dependent effects. Tick is strictly airborne, same unit deployed by Warhawk. Mechanical Hounds do not inherit Alex's canine affinity.
- **Undead:** distinguish existing corporeal remains/spirits and necromantic control from Beyond's impossible anatomy. No repeated XP, loot or Devour farming through reanimation; Devoured/destroyed remains not eligible. Preserve control modes (sustained, autonomous, possessed, independent); Chain has no automatic advantage. No fear/morale for mindless undead; individual intelligent cases differ. Reuse living humanoid rigs and skeletal component art when suitable.
- **Spectral/healing/illusion:** AUTHOR explicitly wants Ghosts rendered from existing NPCs with effects and only a few attack/ability effect assets. Share the Ghost renderer (opacity, desaturation, trails, float, shadows, manifestation) across spectral undead, and reusable designated-prop telekinesis across Poltergeist, Alex, wind and cinematics. AUTHOR explicitly approves procedural Life Drain like Sophetia's beams: reuse beam infrastructure, with distinct necromantic colors and energy flowing toward the caster; no dedicated beam sprite sheet. Use procedural healing channel effects too. Distress-based Banshee Sanity effects concern warlocks only, not universal Sanity. Procedural illusions duplicate existing NPC art, readable false tells, never reverse controls.
- **Demons, witches and rituals:** demons are beings of connected realms, not Beyond; coherent anatomy and variable affinities, motivations and allegiances. Physical damage, morale, casting interruption and defeat outcomes vary by entity and encounter. Preserve canid affinity with Alex (including Hellhounds; temporary canine allies withdraw at half health). Coven anchors, contract summons and bindings need finite caps, readable tells and interrupt counterplay. Use shared procedural geometric seals, portals, tethers, runes, elemental FX, enchantments and attached anatomy, distinct from the Church's metaphysical Chain. Bindings of manifested Beyond bodies are not assumed to restrain the underlying entities. No new spell stats or blanket implementation; reconcile with existing status/ritual systems.
- **Cross-project assets:** AUTHOR explicitly identified reuse for the separate Total War: Shadows project. Prefer engine-independent source art, modular parts/rig anchors, animation rows and FX definitions where practical; share infantry, knights, undead, demons, constructs, beasts and conventional/Beyond effects. Treat action-RPG combat timing, collision, hurtboxes, AI, unit scale, formation behavior, balance, and engine-specific integration as separate. Zaiurst and Black Circle references are asset reuse opportunities, not authorization to change their roster or the separate repository. Do not copy whole games or runtime logic automatically.
- **Wildlife and magickal beasts:** naturally coherent anatomy; neutrality/territory/training/hunger; many are avoidant, friendly or intelligent. Lightweight ambient AI with health/combat UI suppressed unless appropriate; no indiscriminate new encounters, ecology sim or universal hostile behavior. Honor AUTHOR-approved crow reuse for Yarth: ordinary crow sprites with authored deviations and gated whispers; ordinary crows are not all Yarth. Alex's canine affinity remains in force for natural and supernatural canids, with no mechanical or unrelated species extension. Preserve existing wolf-pack story gates; reuse pet/play interactions and packs when appropriate. Rider and mount are independent anchored components; proposed mounts/configurations do not add new roster entries or campaign placements. Shared animal foundation families (canine, feline, cervine, equine, livestock, small mammals, avian, reptilian) and compatible rigs before requesting sprite art.
- **Creature articulation:** independent jaw/head/neck/tail/body and modular arthropod limbs, pincers, wings (feathered and membrane), scales, armor and multiheaded attachment points. Procedural serpentine curves, gait, rolls, wing motion/flight altitude and water submersion masks; one logical enemy with simplified collision and scheduled attack origins, not AI per segment. Coherent biological movement vs mechanical precision vs impossible Beyond motion. Bounded restraint with interruption/escape or ally aid, readable attacks, directional armor where approved. Grounded windows for flying enemies, no full 3D aerial or underwater combat or fluid/naval/destruction simulation; water zones and attack sections explicitly designated. Bounded optional regeneration/rebirth, no farming. Shared assets cross-project, not new Total War roster approval.
- **Conventional mages and Chain:** reuse ordinary mage/caster body atlases, procedural seals, cones, beams, elemental arcs, wind, barriers, projectile/terrain effects, ward links and enchantment overlays. Pyr/Cryo/Storm/Geo/Ward and caster-first Battle Mage differ by config, not six bespoke full sheets. Conductive water uses defined regions; Chain Lightning is a conventional electrical effect and does not imply metaphysical Chain. Petrification builds through exposure (slow → advanced slow → temporary immobilization), LOS/exposure break stops buildup; procedural stone overlay on existing sprites, duration/recovery reconcile with existing statuses. Protective, reinforcing and suppressing Chain effects are distinct from ritual/spectral restraint; luminous interlocking geometry, temporary bounded area/Art restrictions, collective links. Preserve Veraken's authored progression and the absence of the removed Witch Hunter plot; exact interaction with existing Silenced/status systems remains open.
- **Compatibility:** do not modify existing IDs or generated outputs by hand without respecting generator ownership (e.g. tools/act2/foes.py). Update shared modules only via scoped opt-in or per-enemy override; test existing Haven vertical slice and Act II builds. Add new catalog IDs to runtime only when needed for authored encounters, not wholesale now. Preserve named boss plans, known routes, unlocks and mandatory/optional rules. No blanket authorization to implement all 180 catalog entries or regenerate any approved art.


- **Final Church pass:** Chain Knight martial specialist, Inquisitor control/containment, High Chainer collective field specialist. Reuse `veraken_chain_fx` (six presentation-only components: links, projectile, lash, binding loop, shield ring, fragments), ordinary knight and caster pose foundations. Bound and Chain Ward remain distinct from conventional Silenced. Preserve physical momentum of objects telekinetically launched outside wards, and the existing authored Inquisitor sparing/other boss outcomes. No early Veraken grants.
- **Articulated mechanical rigs:** AUTHOR explicitly favors reusable modular rigging for nonhuman enemies, especially rigid machines. Standardize chassis, torso/waist, head/optic, limb segments, joints, grippers, pistons linked to joints, armor and independent tools/weapons with anchors. Extract compatible existing art first; civilian service, Sentinel/Marshal/Bulwark/Gunner and military chassis share compatible components but remain visually/tactically distinct. Procedural scan, glow, propulsion, charge, heat, smoke, sparks, repair, shield and recoil effects. Use full illustrated sprites for humans where quality demands it; don't force attachments into incompatible baked hand poses.
- **Haven humans and rogue machines:** Existing Ruffian A/B 34-frame casts and civilian/military libraries before additional boards; only supplemental attacks/armed poses when scheduled. Preserve nonlethal `haven_tough` tutorial vs `street_thug` fixture. Rogue machines are configurable base chassis/allegiance/overlays (remote, autonomous, malfunctioning), not new species. Defeating operator stops sustained enhancements, not automatically autonomous machines. Repairs/deployment/summons finite, no farming. Domestic security is contextual and apprehension-oriented, not military; retain stealth NPCs and later-book military combat gates. AUTHOR retained Guardian as implemented; no redesign or new artwork requested.
- **Warlocks:** Generic manufactured warlock specializations are illustrative individualized Arts, not a replacement for named Rainoc/Case/Mays or early unlocks. Direct access to Beyond vs conventional structured channeling (all conventional magick ultimately draws on Beyond through symbols); Ichor coping, soft red irises in darkness, innate Silenced resistance. Capped summons, valid teleport destinations, readable materialization/recovery, psychic pressure and illusions with no forced controls/rewards, modular shadow enhancement. Chain suppression separate.
- **Alex's personal pack:** Shared antlered lupine rig with individualized play, affection, curiosity, protective and mischievous traits; common quadrupedal/semi-upright, lighter winged, heavy brute, upright elite, pup proportions. Share articulated jaws/antlers/ears/tails/limbs, membrane wings, procedural secondary motion, optional coat/rifle, paired pet/hold/carry. Shared lightweight tactical coordinator, no mandatory new UI or psychological simulation. AUTHOR-approved summoning costs Alex Sanity and wolf death deals Sanity damage; numerical values, dismissal, recovery, resummon and pup-relative penalties remain open. No ordinary half-health retreat rule; other Heralds ordinarily cannot override Alex's command. Pack begins Book Two, Elites after LaCoeur; AUTHOR approves adorable/horrifying pup mascots even Book One (optional non-diegetic loading/menu/checkpoint/tutorial/bestiary/achievement presentation only, not early narrative pack or summons). No copying another franchise's mascot design.
- **Touched humans / environmental hazards:** Lost/perception, Distorted/anatomy, Unbound/unstable Arts can overlap and are not inevitable stages or intrinsic hostility. Living humans remain people; default Lost nonlethal/no reward; no blanket dispersal, universal Sanity or mutation. Use existing civilian poses, individualized overlays and authored assistance where appropriate. Watching Walls, Hungry Shadows, Spatial Fractures and Living Architecture are environmental controllers, not one enemy/AI per component. Harmless variants no combat UI. Capped observation, independent surface anchors, local collision, validated destinations, readable hazard tells, safe traversal/exits. Reuse procedural masks, eyes/teeth/limbs/geometry and existing scenery; no global arbitrary physics. Herald-specific architecture and stable-to-liberated presets are authoring tools, not required player meters. Actual traversal/redirection and stabilization systems remain open.

## Runtime/art gap snapshot

Checked `main` at `5175c7a` (after PR #48 and context rebuild); verified the 180 catalog IDs against the directory of runtime enemy JSONs. **55 have exact-ID files (including retained Guardian), 125 do not.** Earlier checkpoint audited 45 / 139 exact IDs. Aliases, variant-only entries, environmental controllers, noncombat NPC foundations and named bosses are not exact-ID matches and do not imply missing implementation. Presence is not confirmation of every approved move or asset. No runtime or art was changed. 
| Family | Existing exact-ID enemy JSONs | No exact-ID runtime file |
|---|---|---|
| Imperial irregular combatants | `bandit`, `brigand`, `highwayman`, `poacher`, `hedge_mage` | — |
| Imperial infantry and knights | `levy`, `swordsman`, `spearman`, `archer`, `knight` | `shieldbearer`, `crossbowman`, `man_at_arms`, `greatsword_knight`, `spellblade`, `champion` |
| Beyond lesser manifestations | `beyond_crawler`, `beyond_watcher`, `maw`, `whisperer`, `skitterer`, `tendril` | `flayed_hound` |
| Beyond intermediate horrors | `beyond_stalker`, `many_limbed_horror`, `shrieker` | `mimic`, `doppelganger`, `hollow` |
| Greater Beyond horrors | — | `shoggoth`, `beyond_colossus`, `beyond_beholder`, `folded_thing`, `living_fracture`, `beyond_emissary` |
| Spirits and elementals | `wisp`, `salamander` | `sylph`, `undine`, `earth_gnome`, `greater_elemental` |
| Haven military terror constructs | `tick`, `shrike`, `warhawk` | `construct_spider`, `leech`, `construct_hound`, `construct_warden`, `bull`, `reaper`, `construct_wraith`, `harvester` |
| Lesser and greater undead | `shambler`, `skeleton` | `revenant`, `ghoul`, `corpse_swarm`, `wight`, `death_knight`, `abomination`, `lich` |
| Spectral undead | `ghost` | `spectral_wraith`, `banshee`, `poltergeist` |
| Necromancers | — | `necromancer_animator` (existing runtime alias `animator`), `necromancer_fleshweaver`, `necromancer_soulbinder`, `necromancer_death_mage`, `necromancer_lord` |
| Demons | — | `imp`, `hellhound`, `gargoyle`, `fiend`, `ravager`, `infernal_knight`, `tempter`, `archdemon` |
| Witches | — | `witch_conjurer`, `witch_binder`, `witch_hexer`, `witch_familiar_keeper`, `witch_pact`, `witch_coven_elder` |
| Passive wildlife and livestock | `deer`, `rabbit`, `squirrel`, `crow`, `cow`, `sheep`, `goat`, `pig`, `chicken`, `horse`, `dog`, `fox` | — |
| Ordinary hostile wildlife | `wolf` | `wild_boar`, `bear`, `mountain_lion`, `giant_constrictor`, `viper`, `crocodile`, `warhound` |
| Lesser magickal beasts | `direwolf`, `thunderstag`, `stoneback`, `giant_spider` | `emberfox`, `frostfang`, `giant_scorpion`, `razorwing` |
| Greater magickal beasts and draconic family | — | `griffon`, `hippogryph`, `manticore`, `basilisk`, `cockatrice`, `chimera`, `troll`, `hydra`, `lesser_drake`, `greater_drake`, `wyvern`, `dragon` |
| Aquatic magickal beasts | — | `kelpie`, `marsh_lurker`, `electric_eel`, `sea_serpent` |
| Ancient and unusual creatures | — | `treant`, `myconid`, `crystal_crawler`, `phoenix` |
| Imperial mages and Church of the Chain | `chainer_acolyte` | `pyromancer`, `cryomancer`, `storm_mage`, `geomancer`, `ward_mage`, `battle_mage` (related draft `imperial_battlemage`), `chain_knight`, `inquisitor` (related draft `chainer_inquisitor`), `high_chainer` |
| Haven civilian and domestic security | `maintenance_construct`, `loader`, `welder`, `sentinel`, `marshal`, `security_watcher`, `bulwark`, `construct_gunner`, `guardian` | `inspection_drone`, `inspection_drone_swarm` |
| Haven human combatants | — | `street_brawler`, `blade_fighter`, `enforcer`, `gunman`, `tech_runner`, `street_mage`, `rogue_construct`, `security_officer`, `military_operative`, `military_engineer`, `haven_combat_mage` |
| Manufactured warlocks | — | `warlock_summoner`, `warlock_skipper`, `warlock_telepath`, `warlock_brawler` |
| Alex's eldritch wolves | — | `beyond_wolf_common`, `beyond_wolf_flying`, `beyond_wolf_brute`, `beyond_wolf_elite`, `beyond_wolf_pup` |
| Humans touched by the Beyond | `beyond_lost` | `beyond_distorted`, `beyond_unbound` |
| Beyond environmental hazards | — | `watching_walls`, `hungry_shadows`, `spatial_fractures`, `living_architecture` |

Haven civilian construct audit (retained and verified against final review): Inspection Drone and Guardian have functioning combat and animation coverage; polish/balance remain. Sentinel, Marshal, Security Watcher, Bulwark, Construct Gunner have draft attack logic and missing dedicated combat sheets. Maintenance and Loader have ambient art but incomplete combat art; Welder incomplete. Mechanical soldier has cinematic art only, with combat deferred to Book Two. This is a status observation, not approval to commission all civilian constructs now.

### Implementation and asset sequencing (recommendations, not new approvals)

1. Prioritize Act II dependencies: shared irregulars, low-tier Imperial infantry and reusable civilian/humanoid art; Maw/Crawler/Stalker and their boss derivatives; Tick/Shrike/Warhawk; basic undead and elementals actually placed. Reuse approved asset libraries and audit real in-engine animations before requesting sheets.
2. Reconcile existing shared module attacks with this review (bandit lunge super armor, alternative weapon sets, Brigand counter/guard, Highwayman retreat slash, Poacher optional trap, Hedge Mage elemental ward/mana), then add optional formation/rally, disciplined ranged/reload, and martial/caster utilities incrementally. Existing numbers stay draft. Keep Tulio/Rainoc/other users of shared modules unchanged unless explicitly targeted.
3. Audit current Act II systems and enemy schema before adding restraint, multiple targets, field/ward/status, allegiance, interruption, flight/grounding, directional projectile defense, occlusion/LOS, morale, summons and respawn/reward safeguards. Some scaffolding already exists; don't reinvent it or assert these systems are fully implemented.
4. Build small reusable component renderers for articulated limbs/rigs, dynamic layered anatomy, spatial distortion/refraction, elemental particles, skeletal reassembly, mechanical joints and fracture masks. Use existing sprites/VFX where possible; stable anchor/pivot/depth/collision, performance budgets, readable tells, opt-in reusable systems and atmospheric modes. No global simulation of arbitrary physics or reality.
5. Implement shared whisper selection with explicit verified event gates, protagonist/source filters, cooldown, frequency and Sanity threshold where appropriate, safe subtitles/audio, and narrative regression checks. Keep exact approved quote text.
6. Before commissioning art, compare runtime animation registry and existing combined Beyond effects/elemental/mechanical libraries; produce only gaps, consistent with the Evan benchmark and art approval workflow. Per-row estimates below can be satisfied by reuse, procedural movement, or newly approved art; no duplicate sheet for a named boss if existing archetype suffices.

## Approved individual reviews

Each animation row is a **planning estimate** (number after each colon). Totals are arithmetic from the rows, not additional production commitments. A blank set denotes an explicit procedural/reuse-only decision; modular enemies with estimates may realize many states procedurally.

### Imperial irregular combatants

#### Bandit (`bandit`)

- **Identity / role:** Low-threat opportunistic melee; mismatched clothing, cheap leather, scavenged one-handed weapon; start with two distinct appearances.
- **Attacks / abilities:** Crude Strike — horizontal weapon swing; Heavy Swing — exaggerated overhead hit with extended recovery; Reckless Lunge — rush and swing, exposed on miss.
- **Behavior / counterplay:** Aggressive with allies, poorly coordinated, overextends; occasionally hesitates or backs off; flee when badly injured/isolated; no formal guard/parry, readily staggered. Remove inherited lunge super armor via enemy override (do not change shared module indiscriminately).
- **Animation estimates:** Idle (4), Walk (6), Run / flee (6), Crude Strike (6), Heavy Swing (6), Reckless Lunge (6), Backstep (4), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk / intimidation (3). **Row sum: 55.**
- **Art, modular rendering and reuse:** Baseline poorly trained humanoid; shared animation structure, weapon/clothing-specific drawings.

#### Brigand (`brigand`)

- **Identity / role:** Moderate heavy defensive bruiser; heavier leather/scavenged mail, two-handed axe or sword; experienced gang leader.
- **Attacks / abilities:** Heavy Slash — horizontal knockback; Overhead Cleave — slow high damage, long recovery; Sweeping Strike — broad reach; Counterstrike — fast retaliation after block.
- **Behavior / counterplay:** Deliberate guarded approach; weapon blocks frontal physical attacks; flank, guard break or magick bypass; less likely to flee, may surrender; committed heavy attacks resist light stagger, powerful attacks still interrupt.
- **Animation estimates:** Idle (4), Walk (6), Run (6), Heavy Slash (6), Overhead Cleave (6), Sweeping Strike (6), Counterstrike (4), Guard stance (3), Guarded walk (6), Block impact (3), Guard break (4), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk / intimidation (3). **Row sum: 71.**
- **Art, modular rendering and reuse:** Bandit leader, mercenary bruiser, smuggler reuse; A1 Devour victim is authored, no extra boss sheet.

#### Highwayman (`highwayman`)

- **Identity / role:** Fast fragile skirmisher; light leather armor, cloak/scarf, short sword or dagger.
- **Attacks / abilities:** Quick Slash — fast weak strike; Double Slash — two strikes with brief opening; Darting Thrust — rapid lunge; Retreating Slash — strike while disengaging.
- **Behavior / counterplay:** Circle, change depth, exploit openings, briefly retreat after attacks, reactive backstep; interruptible, no heavy guard/super armor; may flee when injured/outnumbered.
- **Animation estimates:** Idle (4), Walk (6), Run (6), Quick Slash (4), Second Slash (4), Darting Thrust (6), Retreating Slash (5), Evasive Backstep (4), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk / intimidation (3). **Row sum: 56.**
- **Art, modular rendering and reuse:** Thief, assassin, mercenary skirmisher, light infantry.

#### Poacher (`poacher`)

- **Identity / role:** Hunting bow, quiver, knife, woodland gear; ranged skirmisher.
- **Attacks / abilities:** Aimed Shot — readable draw and release; Hasty Shot — faster weaker shot; Hunting Knife — weak close slash then retreat; Hunting Trap — visible optional snare, brief rooted effect.
- **Behavior / counterplay:** Maintain range and clear line, reposition around cover, avoid firing through allies; interruptible draw; retreat when rushed, may flee; neutral hunter when authored; optional hunting dogs via existing canid AI, not summons, Alex affinity applies.
- **Animation estimates:** Idle (4), Walk with bow (6), Run with bow (6), Nock arrow (4), Draw bow (4), Aim hold (2), Release and recover (4), Draw hunting knife (3), Knife slash (4), Retreat (6), Place trap (6), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 66.**
- **Art, modular rendering and reuse:** Hasty Shot uses accelerated bow row; separate arrow projectile and armed/triggered trap; share with Archer.

#### Hedge Mage (`hedge_mage`)

- **Identity / role:** Basic conventional mage; simple clothes/robes, staff, handwritten scrolls/cheap implements; typically single element.
- **Attacks / abilities:** Elemental Bolt — projectile; Elemental Burst — small marked area then eruption; Repelling Blast — low damage/high knockback close burst; Elemental Ward — brief damage-absorbing barrier.
- **Behavior / counterplay:** Keep safe distance, retreat, repel when cornered, ward under pressure; interruptible, dispellable, finite mana and weakened when exhausted; may flee/surrender; contextual hostility. Structured symbols, gestures and implements distinguish from warlock Arts.
- **Animation estimates:** Idle (4), Walk (6), Run (6), Projectile cast (6), Ground-targeted cast (6), Repelling Blast (5), Ward cast (5), Holding / channeling (4), Interrupted casting (3), Exhausted idle (4), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 66.**
- **Art, modular rendering and reuse:** Reusable fire/frost/air/earth effects and sigils, wards, repelling waves. Base for conventional caster.

### Imperial infantry and knights

#### Levy (`levy`)

- **Identity / role:** Minimally trained, padded gambeson, helmet, provincial colors, sword or spear.
- **Attacks / abilities:** Basic Strike — sword swing; Advancing Strike — step and swing; Spear Thrust — long reach on spear variant.
- **Behavior / counterplay:** Loose coordinated formation, occasional clumsy frontal weapon block, hesitates at losses, morale improved with professional soldiers/knights; susceptible to stagger; breaks/flees/surrenders; no advanced parry/enchant. Formation positioning not artificial damage/armor buff.
- **Animation estimates:** Idle / ready stance (4), Walk (6), March (6), Run (6), Basic Strike (6), Advancing Strike (6), Spear Thrust (6), Block (3), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 60.**
- **Art, modular rendering and reuse:** Shared infantry base; weapon-specific holding poses; guards, militia, conscripts.

#### Swordsman (`swordsman`)

- **Identity / role:** Professional sword infantry, mail/partial plate, helmet and provincial tabard.
- **Attacks / abilities:** Sword Slash — controlled strike; Sword Combination — two slashes with potential third finisher; Advancing Thrust — precise step/thrust; Riposte — post-parry counter.
- **Behavior / counterplay:** Maintain melee range; measured combinations, visible defensive stance before block/parry, exploit recovery, disengage briefly, coordinate; steadier morale than levy but retreat/surrender possible; stagger and magick effective.
- **Animation estimates:** Combat idle (4), Walk (6), March (6), Run (6), Sword Slash (5), Second Slash (5), Finishing Slash (6), Advancing Thrust (6), Defensive stance (3), Block (3), Parry (4), Riposte (4), Defensive backstep (4), Guard break (3), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 82.**
- **Art, modular rendering and reuse:** Veteran mercenaries, guards, grounded knight foundation.

#### Spearman (`spearman`)

- **Identity / role:** Professional reach infantry, long spear, light/medium armor and tabard.
- **Attacks / abilities:** Spear Thrust — narrow depth and long reach; Advancing Thrust — step and extend; Sweeping Strike — broad sweep; Butt Strike — weak close knockback; Braced Thrust — intercept approaching enemy.
- **Behavior / counterplay:** Hold optimal reach, retreat when crowded, brace against charge, attack behind shieldbearers, cover gaps, avoid unnecessary pursuit; depth movement/flanking/displacement counter; committed thrust cannot instantly track dodge.
- **Animation estimates:** Combat idle (4), Walk (6), March (6), Run (6), Spear Thrust (5), Advancing Thrust (6), Sweeping Strike (6), Butt Strike (4), Brace entry (3), Brace hold (2), Braced Thrust (4), Defensive retreat (6), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 75.**
- **Art, modular rendering and reuse:** Levy spears, roadwardens, mercenary spears, dismounted cavalry.

#### Shieldbearer (`shieldbearer`)

- **Identity / role:** Formation anchor, large shield, short sword/mace, medium armor.
- **Attacks / abilities:** Guarded Strike — short strike; Shield Bash — low damage substantial stagger/knockback; Shield Charge — advancing push; Counter Bash — retaliation after block.
- **Behavior / counterplay:** Slow frontal directional guard, blocks physical projectiles, protects allies/formation gaps, bash to create distance, lowers shield to attack; flank/displace/guard break/magick counter; high morale with allies.
- **Animation estimates:** Idle (4), Walk (6), March (6), Run (6), Raise Shield (4), Guard stance (3), Guarded advance (6), Guarded Strike (5), Shield Bash (5), Shield Charge (6), Block impact (3), Guard break (4), Defensive retreat (6), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 81.**
- **Art, modular rendering and reuse:** Counter Bash reuses Shield Bash. Heavy guards, mercenaries, defensive knight, Chainer infantry.

#### Imperial Archer (`archer`)

- **Identity / role:** Professional bow infantry, quiver, sidearm, light uniform armor.
- **Attacks / abilities:** Aimed Shot — ordinary arrow; Quick Shot — faster weaker; Heavy Draw — longer draw, stronger armor penetration; Volley — synchronized group fire into telegraphed area; Sidearm Strike — defensive melee.
- **Behavior / counterplay:** Greater range/discipline than poacher; behind infantry, reposition for clear line, avoid ally fire, coordinate volleys, retreat if breached or formation collapses; draw interruptible; weak melee. Precog reveals shot; TK interacts only per existing ability rules.
- **Animation estimates:** Idle (4), Walk (6), March (6), Run (6), Nock Arrow (4), Draw Bow (4), Aim hold (2), Release and recover (4), High-angle aim (4), Draw Sidearm (3), Sidearm Strike (4), Retreat (6), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 70.**
- **Art, modular rendering and reuse:** Variable timing for Quick/Heavy, separate arrow/volley warning FX, reuse bow foundation.

#### Crossbowman (`crossbowman`)

- **Identity / role:** Heavy ranged, crossbow, bolt quiver, medium armor, sidearm.
- **Attacks / abilities:** Crossbow Shot — strong armor-penetrating bolt; Prepared Shot — longer aim from stationary position for accuracy; Sidearm Strike — close defense.
- **Behavior / counterplay:** Starts loaded; after each shot must visibly reload before firing. Prefer cover behind infantry; may abandon reload to evade/defend, vulnerable until completed; retreat if exposed, resort to sidearm. Loaded/unloaded visibly distinct.
- **Animation estimates:** Loaded idle (4), Unloaded idle (4), Walk (6), March (6), Run (6), Raise and aim (4), Aim hold (2), Fire and recoil (4), Draw mechanism (6), Load bolt (4), Reload interruption (3), Draw Sidearm (3), Sidearm Strike (4), Retreat (6), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 79.**
- **Art, modular rendering and reuse:** Separate bolt, reuse mercenary/garrison ranged.

#### Man-at-Arms (`man_at_arms`)

- **Identity / role:** Veteran heavy infantry; mail/plate, two-handed mace/warhammer/axe.
- **Attacks / abilities:** Heavy Swing — horizontal stagger; Overhead Smash — slow armor-piercing; Sweeping Advance — step and wide swing; Crushing Combination — two heavy hits then lengthy recovery; Shoulder Bash — close knockback.
- **Behavior / counterplay:** Steady advance, reinforce lines, occasional weapon block, elevated stagger resistance during committed strikes but no permanent super armor, strong attacks interrupt; long recovery, slower than swordsman, rare panic but can flee/surrender, mundane armor.
- **Animation estimates:** Combat idle (4), Walk (6), March (6), Run (6), Heavy Swing (6), Overhead Smash (6), Sweeping Advance (6), Combination Follow-up (6), Shoulder Bash (5), Weapon guard (3), Block impact (3), Guard break (4), Heavy recovery (4), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 82.**
- **Art, modular rendering and reuse:** Mercenary, heavy guard, elite brigand reuse.

#### Knight (`knight`)

- **Identity / role:** Elite defensive duelist, full plate, enchanted sword, shield, heraldic surcoat.
- **Attacks / abilities:** Sword Slash; Knight's Combination — three strikes with heavy finisher; Enchanted Strike — visible enchant then hit; Shield Bash — stagger/knockback; Bash and Strike — follow-up sword; Riposte — parry counter; Defensive Enchantment — temporary armor boost, telegraphed interruptible/dispellable.
- **Behavior / counterplay:** Guarded approach, defensive/offensive stances, reliable readable parries, exploit bash openings, rally infantry, high morale/stagger resistance; flank, guard-break, displace, interrupt; surrender by individual context; no innate warlock immunity.
- **Animation estimates:** Combat idle (4), Walk (6), March (6), Run (6), Sword Slash (5), Second Slash (5), Finishing Strike (6), Enchanted Strike (6), Raise Shield (4), Guard stance (3), Guarded advance (6), Shield Bash (5), Block impact (3), Parry (4), Riposte (5), Guard break (4), Defensive Enchantment (6), Rally gesture (4), Hurt (2), Stagger (3), Fall / defeat (5), Kneel / surrender (4), Talk (3). **Row sum: 105.**
- **Art, modular rendering and reuse:** Separate blade/armor enchant and impact FX. Sir Goff, Roadwarden, dismounted knight and Champion reuse subject to authored moves.

#### Greatsword Knight (`greatsword_knight`)

- **Identity / role:** Elite offensive knight, plate, enchanted two-handed greatsword.
- **Attacks / abilities:** Greatsword Slash — long reach; Overhead Cleave — slow stagger; Advancing Sweep; Greatsword Combination — two sweeps and delayed overhead finisher; Enchanted Cleave — telegraphed powerful swing; Pommel Strike — close stagger.
- **Behavior / counterplay:** Control area, quick/delayed attacks, advancing combinations, occasional blade parry, high committed stagger resistance, weaker defense than shield knight, long recovery; no instant swing redirection; high morale and rally.
- **Animation estimates:** Combat idle (4), Walk (6), March (6), Run (6), Greatsword Slash (6), Overhead Cleave (6), Advancing Sweep (6), Combination Follow-up (6), Delayed Finisher (6), Enchanted Cleave (6), Pommel Strike (4), Weapon guard (3), Block impact (3), Blade parry (4), Guard break (4), Heavy recovery (4), Rally gesture (4), Hurt (2), Stagger (3), Fall / defeat (5), Kneel / surrender (4), Talk (3). **Row sum: 101.**
- **Art, modular rendering and reuse:** Enchanted trails and impacts separate. Offensive Champion/retainer reuse.

#### Spellblade (`spellblade`)

- **Identity / role:** Elite hybrid martial caster, enchanted blade, medium/heavy armor, integrated implements. Single-element variants (fire, frost, air, lightning).
- **Attacks / abilities:** Sword Combination — two strikes; Elemental Strike — charged blade hit; Elemental Wave — travelling crescent; Elemental Burst — close discharge; Riposte; Weapon Enchantment — temporary buff; Magickal Ward — short-lived barrier. Casts with visible interruptible gestures.
- **Behavior / counterplay:** Martial-first, ranged wave against retreat, burst under pressure, switch defense and reinforcement, finite mana; fights conventionally when Silenced/exhausted, parry but less shield defense, dispellable magick, high morale.
- **Animation estimates:** Combat idle (4), Walk (6), March (6), Run (6), Sword Slash (5), Combination Follow-up (5), Elemental Strike (6), Elemental Wave (6), Elemental Burst (6), Weapon Enchantment (6), Ward cast (5), Casting interruption (3), Defensive stance (3), Parry (4), Riposte (4), Guard break (4), Hurt (2), Stagger (3), Fall / defeat (5), Surrender (4), Talk (3). **Row sum: 96.**
- **Art, modular rendering and reuse:** Shared procedural elemental trails, waves, sigils and wards. Martial guilds/Champion variants.

#### Champion (`champion`)

- **Identity / role:** Elite commander/miniboss template, individualized heraldry and equipment. Defensive (sword/shield), offensive (greatsword/heavy), magickal (Spellblade) configurations, not new species.
- **Attacks / abilities:** Masterful Combination; Enchanted Heavy Strike; Advancing Assault — consecutive forward strikes; Masterful Riposte; Signature Attack — equipment-specific. Rally improves morale/regrouping, not unconditional damage/armor buffs.
- **Behavior / counterplay:** Varied selection, timings and combo lengths; readable adaptation to repeated patterns, no input-reading automatic counter; coordinates allies, high morale and stagger resistance but interruptible, guard-breakable and flankable; may intensify as allies fall; authored surrender or death.
- **Animation estimates:** Signature Attack (6), Extended Combination Finisher (6), Rally gesture (4), Challenge / taunt (4), Victory stance (3), Unique defeat or kneeling pose (5). **Row sum: 28.**
- **Art, modular rendering and reuse:** Additional only; reuse Knight, Greatsword Knight, Spellblade foundation with individual visuals.

### Beyond lesser manifestations

#### Crawler (`beyond_crawler`)

- **Identity / role:** Low elongated black flesh, human/insect approximation, too many rearranging limbs; basic predator.
- **Attacks / abilities:** Claw Flurry — three irregular limb strikes; Pouncing Lunge — gather/compress then spring; Limb Sweep — simultaneous wide extension.
- **Behavior / counterplay:** Rapid movement on both ground axes, frequent direction/posture changes, folds backward after attacking, aggressive if hostile; fragile/staggerable; wall crawl scripted/ambient; twitching/clicking rather than normal voice. Discontinuous visual movement must preserve real position.
- **Animation estimates:** Twitching idle (6), Slow crawl (6), Rapid crawl (8), Anatomical folding / reorientation (6), Pouncing Lunge (6), Claw Flurry (8), Limb Sweep (6), Hurt (3), Stagger (4), Dispersal (6), Wall crawl (scripted) (6). **Row sum: 65.**
- **Art, modular rendering and reuse:** Separate black matter, shadow trails and localized distortion; reuse modular limbs in hordes/conjurations.

#### Watcher (Beyond) (`beyond_watcher`)

- **Identity / role:** Floating congregation of eyes in shifting black matter; psychic ranged support.
- **Attacks / abilities:** Psychic Pulse — eyes focus before projectile; Overwhelming Gaze — sustained warlock Sanity pressure with LOS; Perceptual Distortion — localized warned psychic burst.
- **Behavior / counterplay:** Float at range, eyes track independently, retreat/maintain LOS, weak close-up; diminishing overlap Sanity; Sophetia perceptual cues/ordinary psychic damage rather than Sanity. Atmospheric variant observes behind scenery (including safe rooms), may vanish on approach, no collision, health bar, reward/combat; chapter gate.
- **Animation estimates:** Floating idle (6), Drifting movement (6), Eye opening / closing (6), Eye tracking (4), Focused gaze tell (5), Psychic Pulse (6), Sustained gaze loop (4), Recoil / evade (4), Hurt (3), Stagger (3), Dispersal (6), Atmospheric appearance (5), Atmospheric disappearance (5). **Row sum: 63.**
- **Art, modular rendering and reuse:** Modular procedural gaze, psychic waves, wisps and distortion. Watching walls, hallucinations, Rainoc imagery.

#### Maw (`maw`)

- **Identity / role:** Amorphous mobile darkness filled with mismatched teeth; burst ambusher.
- **Attacks / abilities:** Expanding Bite — large mouth snaps; Shadow Ambush — sink, travel visible shadow, erupt; Lunging Bite — long forward extension; Tendril Lash.
- **Behavior / counterplay:** Alternate manifested/submerged; visible gather of shadows/teeth, commit emergence location, bounded hide time, contracted vulnerable recovery; interrupt manifested, vulnerable concentrated Light and Chain.
- **Animation estimates:** Contracted idle (6), Manifested movement (6), Sink into shadow (5), Submerged movement (4), Emergence tell (4), Emerge (6), Expanding Bite (8), Lunging Bite (6), Tendril Lash (6), Contract / recovery (5), Hurt (3), Stagger (3), Dispersal (6). **Row sum: 68.**
- **Art, modular rendering and reuse:** Modular teeth, shadow and tendrils. Couronne Horror oversized reuse: larger expansion/sweep, radial shadow expulsion, pronounced recovery; design at appropriate fidelity.

#### Whisperer (`whisperer`)

- **Identity / role:** Indistinct elongated humanoid with shifting features/mouths, slow drift.
- **Attacks / abilities:** Whispering Presence — proximity warlock Sanity drain; Shadow Manifestation — reaching shadows; Psychic Touch — Sanity-heavy close strike; Chorus — stationary temporary intensification, interruptible.
- **Behavior / counterplay:** Slow pursuit, favors proximity over aggression, pressure increases stationary, easy interrupt, overlapping pressure diminishing returns. Non-warlocks perception/audio without Sanity meter. Character-specific whispers fluctuate cruelty, temptation and apparent compassion; central library shared across Beyond and instability.
- **Animation estimates:** Shifting idle (6), Slow drift (8), Whispering posture (6), Shadow cast (6), Psychic Touch (6), Chorus entry (5), Chorus loop (6), Interrupted Chorus (4), Hurt (3), Stagger (3), Dispersal (8). **Row sum: 61.**
- **Art, modular rendering and reuse:** Shared shadow, face overlays, psychic ripples and distortion; spatial/overlapping voices, proximity volume, subtitle accessibility, [whisper bank](whisper_library.json). Reuse phantoms, Choir and Herald-related manifestations.

#### Skitterer (`skitterer`)

- **Identity / role:** Small shifting arthropod-like horror, asymmetrical chitin, teeth/eyes; fragile swarm.
- **Attacks / abilities:** Skittering Bite — pause then weak lunge; Claw Scratch — low damage; Swarm Rush — staggered coordinated convergence, not separate attack.
- **Behavior / counterplay:** Rapid erratic movement, surround, staggered individual attack scheduling, very low health and stagger resistance; area/knockback counter; lightweight swarm logic, curious exploration when nonhostile.
- **Animation estimates:** Twitching idle (4), Skittering movement (6), Limb rearrangement (4), Skittering Bite (4), Claw Scratch (4), Hurt (2), Stagger / tumble (3), Dispersal (4). **Row sum: 31.**
- **Art, modular rendering and reuse:** Modular anatomy variants, not separate sets; small shadow trails/dispersal; conjurations, infestations.

#### Tendril (`tendril`)

- **Identity / role:** Partial muscular shadow/flesh appendage with optional eyes/teeth/grasping limbs, surface anchor; stationary hazard or enemy.
- **Attacks / abilities:** Tendril Sweep — broad arc; Piercing Lash — long extend/retract; Grasp — temporary restraint; Downward Slam — raised then localized impact/knockback.
- **Behavior / counterplay:** Retract between attacks; warned surface distortion/darkening, vulnerable while extended, no pursuit outside reach; multiple appendages may share entity, allied interrupt/escape release; floor/wall/ceiling share logic; destroyable or recurrent hazard.
- **Animation estimates:** Dormant surface (4), Emergence (6), Extended idle (6), Tendril Sweep (6), Piercing Lash (6), Grasp (6), Restraining loop (4), Release (4), Downward Slam (6), Retraction (5), Hurt (3), Stagger (3), Dispersal (6). **Row sum: 65.**
- **Art, modular rendering and reuse:** PRIORITIZE modular base, flexible body segments, interchangeable tips (claw/teeth/eyes), procedural curvature/length and surface FX. Reuse as independent spell/ambient manifestations, not necessarily enemies; Alex/Xeras/living architecture.

#### Flayed Hound (`flayed_hound`)

- **Identity / role:** Exposed muscle/sinew/teeth, vaguely canine, independently contracting muscle; distinct from Alex's antlered personal pack.
- **Attacks / abilities:** Lunging Bite; Running Tackle — knockback; Rending Flurry — rapid bites/claws; Grasping Bite — brief restraint/head-shake.
- **Behavior / counterplay:** Rapid pursuit, circle, compress before pounce, attack from varying directions in groups, vulnerable recovery, stagger/displace, occasional reorientation, persistent. AUTHOR APPROVED Alex affinity: curious approach, temporary following, occasional assistance against hostiles, retreat rather than retaliate if Alex attacks; not his commanded pack. Shared follower limits still need tuning.
- **Animation estimates:** Twitching idle (6), Walk (6), Run (8), Muscular contraction / crouch (4), Lunging Bite (6), Running Tackle (6), Rending Flurry (8), Grasping Bite (5), Head-shaking restraint (4), Release (4), Anatomical reorientation (5), Curious approach / sniff (4), Relaxed posture (4), Hurt (3), Stagger (3), Dispersal (6). **Row sum: 82.**
- **Art, modular rendering and reuse:** Muscle fragments, trails, dispersal; reusable quadruped anatomy.

### Beyond intermediate horrors

#### Stalker (`beyond_stalker`)

- **Identity / role:** Tall emaciated humanoid, elongated arms/fingers, wrong joints; spatial ambusher.
- **Attacks / abilities:** Distended Strike — unnaturally long arm; Claw Sweep — wide; Displacement Strike — vanish/reappear with warning then strike; Grasping Lunge — advance and restrain.
- **Behavior / counterplay:** Alternate motionless observation and long strides, reposition/retreat through displacement, visible emergence cue and vulnerable recovery, interrupt manifested; kin rules. Atmospheric recurrent authored placements across rooms, no omniscient pursuit simulation.
- **Animation estimates:** Motionless idle (2), Unnatural observation (4), Long-stride walk (8), Joint rearrangement (5), Distended Strike (6), Claw Sweep (6), Grasping Lunge (6), Restraint loop (4), Release (4), Disappearance (6), Reappearance (6), Hurt (3), Stagger (4), Dispersal (6). **Row sum: 70.**
- **Art, modular rendering and reuse:** Spatial fractures, distortion, procedural limb extension. Ardenne enhanced boss reuses foundation, false images, shadow projectiles, greater reach, concentrated White Light reveals vulnerable form.

#### Many-Limbed Horror (`many_limbed_horror`)

- **Identity / role:** Irregular arachnid-like flesh, many human appendages and infantile face; sizes vary per manuscript.
- **Attacks / abilities:** Sweeping Limbs — sequential broad sweeps; Lunging Charge — scuttle then strike; Grasping Appendage — restraint; Crushing Slam — localized impact; Acid Tears — damaging temporary pools; Panicked Thrashing — powerful sequence/long recovery.
- **Behavior / counterplay:** Controls several depth planes, extend limbs, interrupt grabs, clear anatomical unfold tells, substantial but not absolute stagger resistance, strong attack recovery; scripted wall crawl and normal kin rules.
- **Animation estimates:** Anatomical idle (8), Slow crawl (8), Rapid scuttle (8), Wall crawl (8), Sweeping Limbs (8), Lunging Charge (8), Grasping Appendage (6), Restraint loop (4), Release (4), Crushing Slam (6), Acid Tears (6), Panicked Thrashing (8), Exhausted recovery (5), Hurt (4), Stagger (5), Collapse / dispersal (8). **Row sum: 104.**
- **Art, modular rendering and reuse:** AUTHOR especially prioritizes modular articulated body, infantile face, limbs, secondary graspers, eyes/mouths and procedural tendrils. Support multiple scales; Honeyed Ham story variant preserves existing authored handoff/finisher, not generic AI override.

#### Mimic (`mimic`)

- **Identity / role:** Imperfect civilian imitation unfolding into original flesh/eye/mouth/appendage form. Broad body-horror inspiration from The Thing (original design, no copied assets/creatures).
- **Attacks / abilities:** Sudden Unfolding — telegraphed transformation/initial strike; Distended Limb; Appendage Sweep; Grasp.
- **Behavior / counterplay:** Disguised: familiar civilian gestures loop too consistently, repeats whispers, incorrect shadows/features/limb movement, may be curious/indifferent. Revealed: warns and gives genuine reaction window before damage, interruptible unfolding, closes/restraints, doesn't repeatedly disguise during combat. Do not punish ordinary NPC interaction inevitably.
- **Animation estimates:** Unnatural civilian gesture (4), Disguise instability (5), Unfolding transformation (8), Revealed idle (6), Revealed movement (6), Distended Limb (6), Appendage Sweep (6), Grasp (6), Restraint loop (4), Release (4), Hurt (3), Stagger (3), Dispersal (8). **Row sum: 69.**
- **Art, modular rendering and reuse:** Additional only; reuse civilian sprites, modular limb deformation/detachable features/eyes/mouths/Tendril/Maw; different human appearances share revealed rig.

#### Doppelganger (`doppelganger`)

- **Identity / role:** Imitates specific meaningful character, wrong expression/shadow/timing. Distinct from generic Mimic.
- **Attacks / abilities:** Curated Evan imitation: Shadow Blade, TK Throw, selected Sketch only after unlock; Alex: Shadow Claws, Shadow Lash, short displacement; Sophetia: Elemental Projectile, Burst, Ward. Universal Anatomical Distortion and False Image. Never clone entire player build.
- **Behavior / counterplay:** Mimic combat habits/mannerisms, stagger destabilizes, use character whispers with narrative gates; authored personal encounters (false Alex/Evan or Sophetia's past), not frequent randomized spawns; differentiate genuine ally.
- **Animation estimates:** No dedicated sprite-sheet frames.
- **Art, modular rendering and reuse:** AUTHOR REVISION: NO new assets or dedicated animation sheet (replaces earlier 49-frame proposal). Existing character sprites with unnatural twitchiness, irregular speed, abrupt pose transitions, reversed segments, pauses, subtle deformation, wrong shadows, afterimages and existing modular eyes/mouths/tendrils overlays.

#### Hollow (`hollow`)

- **Identity / role:** Humanoid shell with opening torso onto impossible dark interior; summoning support.
- **Attacks / abilities:** Emergent Tendrils; Shadow Expulsion — radial burst; Maw Manifestation — temporary torso mouth bite; Lesser Conjuration — bounded lesser horror summons.
- **Behavior / counterplay:** Slow, behind allies, opens visibly before attack/summon, exposed interior vulnerable, interruptible channels, cap active summons, closes during recovery, may withdraw with no allies, concentrated Light/Chain effective. No corpse/contract requirement.
- **Animation estimates:** Closed idle (6), Slow movement (6), Torso opening (8), Open interior loop (6), Conjuration posture (6), Shadow Expulsion (6), Interrupted manifestation (4), Torso closing (6), Hurt (3), Stagger (3), Dispersal (8). **Row sum: 62.**
- **Art, modular rendering and reuse:** Separate animated interior; reuse eyes, Tendrils, Maw and Crawler/Skitterer sprites emerging, distortion/shadow/mist. No dedicated body attack sheets for Tendril/Maw beyond opening.

#### Shrieker (`shrieker`)

- **Identity / role:** Variable avian/batlike body, elongated membrane wings and large mouth; aerial assault.
- **Attacks / abilities:** Swooping Strike — dive/claws/teeth then ascend; Eldritch Shriek — directional psychic wave, stagger and warlock Sanity; Shadow Burst — airborne projectile; Grounded Lunge.
- **Behavior / counterplay:** Circles, alternates harassment and dives, wing contraction/mouth expansion telegraphs, vulnerable low altitude, can be grounded by powerful attacks then struggle/takeoff, coordinated group scheduling. Ground shadow and indicators show actual 2.5D position; no Sanity for non-warlocks.
- **Animation estimates:** Hovering flight (8), Forward flight (8), Wing rearrangement (5), Swoop preparation (4), Swooping Strike (6), Ascending recovery (6), Shriek preparation (5), Shriek loop (4), Shadow Burst (5), Falling / grounded impact (5), Grounded movement (6), Grounded Lunge (5), Takeoff (6), Hurt (3), Stagger (3), Dispersal (6). **Row sum: 85.**
- **Art, modular rendering and reuse:** Independent wings, mouths/eyes, procedural mouth expansion/shriek, claws/Tendrils. AUTHOR: Shadow Burst projectiles reuse combined Beyond effects set; body casting pose still useful. No new projectile art.

### Greater Beyond horrors

#### Shoggoth (`shoggoth`)

- **Identity / role:** Amorphous shifting organic mass and transient eyes, mouths and appendages; regenerating heavy.
- **Attacks / abilities:** Pseudopod Sweep; Crushing Sludge — raises/drops mass; Grasping Pseudopod — restraint/pull; Ravenous Mouth — forms mouth then lunge; Mass Expulsion — short-range organic projectiles. Regeneration — withdraw and restructure, heal, clear interruptible window; Chain interferes, bounded healing.
- **Behavior / counterplay:** Slow flow, change shape, multi-sided attacks, sudden expansions, vulnerability after mass expenditure; kin rules; disperse/inert matter. Helena's beloved pet is bespoke behavior/personality.
- **Animation estimates:** Flowing mass idle (8), Advancing mass (8), Compression (6), Expansion (8), Regeneration / restructuring (8), Hurt deformation (4), Collapse / dispersal (8). **Row sum: 50.**
- **Art, modular rendering and reuse:** AUTHOR APPROVED predominantly dynamic engine-assembled creature, intentionally distinct animation style. Procedural pseudopods, stretchable organic textures, Tendrils, Maw, Watcher eyes and combined effects.

#### Colossus (`beyond_colossus`)

- **Identity / role:** Towering humanoid approximation of overlapping faces, torsos, ribs and limbs; set piece/miniboss.
- **Attacks / abilities:** Titanic Slam — radial shockwave; Vast Sweep; Crushing Step — impact stomp; Anatomical Assault — smaller appendages; Rupture — strike creates localized distortion/hazards.
- **Behavior / counterplay:** Slow and immense reach, readable limb/ground telegraphs across depth, long recovery, independent body regions attack without turning, high stagger resistance but exposed regions can interrupt; no ordinary summons. Atmospheric distant silhouettes behind ruined buildings/Mist may never fight.
- **Animation estimates:** Body idle / breathing (6), Forward lumber (8), Anatomical restructuring (6), Heavy attack preparation (6), Body recoil (4), Recovery posture (5), Destabilization (6), Collapse (8). **Row sum: 49.**
- **Art, modular rendering and reuse:** Articulated torso/head/faces, arms, legs, ribs, Tendrils, eyes/mouths/masses; separately animated overlapping attacks, combined Beyond FX.

#### Beholder (`beyond_beholder`)

- **Identity / role:** Huge congregation of independently tracking eyes, floating fragments and shadows, no fixed orientation.
- **Attacks / abilities:** Concentrated Gaze — collective focus pulse; Sweeping Gaze — telegraphed beam; Eldritch Barrage — irregular projectiles; False Reflections — distorted copies; Tendril Interception; Perceptual Rupture — local psychic damage/warlock Sanity.
- **Behavior / counterplay:** Maintain distance/LOS, continuous observation pressure, alternate major attacks fairly, defend with Tendrils, vulnerability during focused cast, false images dispellable/damage destabilization; shared whispers; rare distant eye-tracking atmospheric variant.
- **Animation estimates:** Central mass idle (6), Central mass drift (6), Anatomical rearrangement (6), Collective gaze preparation (5), Psychic recoil (4), Destabilization (5), Dispersal (8). **Row sum: 40.**
- **Art, modular rendering and reuse:** Additional only; scale modular Watcher eye positioning/rotation, Tendrils, fragments, shadows, existing projectile effects, procedural beams/distortion. Original visual design.

#### The Folded Thing (`folded_thing`)

- **Identity / role:** Intersecting planes of impossible anatomy, overlapping flesh and limbs appearing elsewhere.
- **Attacks / abilities:** Impossible Reach — remote appendage strike; Spatial Collapse — warned region compression; Folded Passage — folds/unfolds elsewhere; Displacement — warned player relocation to nearby valid location; Unfolding Assault — expands and strikes several directions.
- **Behavior / counterplay:** Folded/unfolded configurations, spatial rather than conventional travel; actual remote zones visibly telegraphed, vulnerable after unfolding/major attacks; consistent hitboxes, no displacement into blocked/out-of-bounds/unavoidable hazards.
- **Animation estimates:** Folded idle (6), Unfolding (8), Folding (8), Anatomical rearrangement (6), Destabilization (5), Collapse / dispersal (8). **Row sum: 41.**
- **Art, modular rendering and reuse:** Predominantly procedural overlapping textured planes, articulated flesh, masking/transforms, warped scenery, reused eyes/mouths/appendages, spatial/shadow FX; no actual non-Euclidean simulation.

#### Living Fracture (`living_fracture`)

- **Identity / role:** Mobile tear in reality, glimpses of other environments/incomplete eyes and limbs; encounter objective or elite.
- **Attacks / abilities:** Fracture Lash; Spatial Rupture — warned smaller fracture zones; Eldritch Discharge; Dimensional Conjuration — capped lesser horrors; Reality Shear — moving elongated distortion damage.
- **Behavior / counterplay:** Cycle dormant → opening tell → exposed vulnerable attack/summon → closing; slow drift, interrupt opening, Chain containment, repeated cycles until sealed/destabilized; closing not necessarily death. Provide valid-build vulnerability windows.
- **Animation estimates:** No dedicated sprite-sheet frames.
- **Art, modular rendering and reuse:** NO conventional sprite sheet; procedural fracture outlines, animated masks, layered interior glimpses, reusable Tendril/Maw/Watcher, existing effects and emerging sprites, geometric particles. Small interior texture library only as needed. Reuse for conjurations, Gates, ruins, reality cancer, Heralds and room transitions.

#### Emissary (`beyond_emissary`)

- **Identity / role:** Rare intelligent miniboss; towering humanoid approximation, cephalopod head, independent tentacles, claws, membranous wings, dark green/grey/black shifting markings.
- **Attacks / abilities:** Claw Sweep; Tentacle Lash; Eldritch Projection — psychic/shadow projectile; Descending Strike — aerial ascent then warned landing; Spatial Passage — fracture relocation; Lesser Conjuration — occasional bounded summons; Psychic Communion — focus, intense proximity/Sanity pressure.
- **Behavior / counterplay:** Deliberate observant posture, alternating physical/psychic, selective displacement, not constant summons, vulnerable after communion/descending strikes, interruptible communion. May recognize warlocks, communicate, permit passage, withdraw; rare noncombat encounters, no premature revelation; use library + rare encounter-specific lines.
- **Animation estimates:** Contemplative idle (6), Deliberate walk (8), Claw Sweep (6), Tentacle Lash (6), Eldritch Projection (6), Wing extension (6), Takeoff (6), Airborne hover (6), Descending Strike (8), Landing recovery (5), Psychic Communion (6), Conjuration gesture (6), Recognition / communication (6), Hurt (4), Stagger (4), Dispersal (8). **Row sum: 97.**
- **Art, modular rendering and reuse:** Dedicated detailed base; articulated wings/procedural facial tentacles, Tendril, combined projectile FX, Living Fracture spatial passage, psychic distortion. Approved rare line in whisper bank; exact placement/gate open.

### Spirits and elementals

#### Wisp (`wisp`)

- **Identity / role:** Minor luminous floating spirit, gentle particles/aura, variable color; normally neutral.
- **Attacks / abilities:** Magickal Bolt — weak projectile; Spirit Pulse — weak nearby burst when threatened.
- **Behavior / counterplay:** Gentle float, curious approach/follow or authored guidance to discoveries, illumination, retreat if threatened; hostile maintains range, physical resistance not immunity, magick effective, particle dispersal.
- **Animation estimates:** No dedicated sprite-sheet frames.
- **Art, modular rendering and reuse:** NO conventional sheet. Procedural glowing core, pulsating light, particles, soft trails, shared projectile/color. Reuse forest/cave guide, illumination, ambient wildlife, lantern, spells.

#### Sylph (`sylph`)

- **Identity / role:** Translucent humanoid of air, cloud and spirals; aerial mobility.
- **Attacks / abilities:** Wind Dart — compressed air projectile; Gust — displacement; Wind Dash — fast pass-through area strike; Whirlwind — brief vortex damage/displacement.
- **Behavior / counterplay:** Playful/evasive/indifferent by context; rapid airborne movement, distance and direction changes; stationary stronger cast tell; wind/knockback resistance, immobilize/intercept, air dispersal.
- **Animation estimates:** Floating idle (6), Airborne movement (6), Wind Dash posture (4), Wind casting gesture (6), Whirlwind preparation (5), Hurt deformation (3), Dispersal (6). **Row sum: 36.**
- **Art, modular rendering and reuse:** Procedural translucent motion/deformation. AUTHOR values wind FX reuse: narrow darts, crescent blades, broad gusts, spirals/whirlwinds, dust/leaves, speed trails; Tulio, air mages, Sophetia, Spellblades, environment.

#### Salamander (`salamander`)

- **Identity / role:** Reptile of ember/flame and charcoal/volcanic solid anatomy.
- **Attacks / abilities:** Flaming Lunge — bite may inflict Burning; Flame Breath — heat gather then cone; Ember Burst — radial fire; Burning Trail — temporary fire areas.
- **Behavior / counterplay:** Warm environments/forges/volcanoes; passive, territorial or hostile; alternate lunges/fire, gathering flame tell, temporary ground pressure; fire resistant, cold/water vulnerable, ember dispersal.
- **Animation estimates:** Idle (6), Crawl (6), Rapid movement (6), Flaming Lunge (6), Flame Breath posture (5), Ember Burst preparation (4), Hurt (3), Stagger (3), Collapse / dispersal (6). **Row sum: 45.**
- **Art, modular rendering and reuse:** Separate intensity-adjustable flame from body. Firebolts, fireballs, streams, radial bursts, burning ground/status, embers/smoke, trails; reuse Pyromancers, weapons, drakes, reactors, spells.

#### Undine (`undine`)

- **Identity / role:** Fluid humanoid water spirit with pool-like lower body; support/displacement.
- **Attacks / abilities:** Water Lash — nearby stream; Surging Wave — travelling push; Water Burst — radial Wet/knockback; Water Jet — sustained direction; Water Ward — damage absorption self/ally; Restorative Current — limited interruptible allied healing.
- **Behavior / counterplay:** Pool/river/fountain guardian, contextual hostility, fluid movement, knockback, allied support, near authored water source; water resistance, electrical susceptibility, liquid/mist dispersal.
- **Animation estimates:** Flowing idle (6), Fluid movement (8), Water Lash (6), Wave casting gesture (6), Water Burst posture (4), Sustained Jet posture (4), Ward casting (5), Restorative channel (5), Interrupted channel (3), Hurt deformation (3), Dispersal (6). **Row sum: 56.**
- **Art, modular rendering and reuse:** Procedural fluid limbs/layers; ribbons, jets, waves, droplets, barriers, ripples, evaporation/Wet; water spells, restoration, rivers/fountains, elemental interactions.

#### Gnome (Earth Spirit) (`earth_gnome`)

- **Identity / role:** Compact stone/soil/mineral entity around luminous core, floating joints; not humanoid race.
- **Attacks / abilities:** Stone Fist — heavy knockback; Ground Slam — shockwave; Rock Throw; Earth Eruption — warned ground burst; Stone Barrier — temporary collision/projectile blocker, bypass/destroy or authored TK.
- **Behavior / counterplay:** Slow deliberate cave/mountain/mineral guardian; contextual hostility, strong attacks and long recovery, brace, high stagger/knockback resistance but crushing/armor-break/magick effective; collapse into stones, possible core.
- **Animation estimates:** Idle (6), Lumbering movement (6), Stone Fist (6), Ground Slam (6), Rock Throw (6), Earth Eruption gesture (5), Barrier casting (5), Brace (4), Hurt (3), Stagger (3), Collapse (6). **Row sum: 56.**
- **Art, modular rendering and reuse:** AUTHOR especially approves articulated modular rocks/joints, damaged fragments, scales, TK-compatible props; shared projectiles/cracks/dust/spikes/shockwaves/barriers/mineral fragments for geomancy, caves, puzzles, constructs.

#### Greater Elemental (`greater_elemental`)

- **Identity / role:** Shared elite guardian/summon framework; fire volcanic matter, air translucent spirals, water reforming mass, earth articulated stones; configurations not extra entries.
- **Attacks / abilities:** Elemental Strike, Projection, Eruption — enhanced and telegraphed; Elemental Defense; Elemental Manifestation — temporary intensification. Fire burning/area damage, air mobility/push, water waves/barriers/restoration, earth heavy impact/guard.
- **Behavior / counterplay:** Contextual territorial guardian/natural or summoned, major attacks and recovery, stronger affinities not universal immunity, interruptible, authored elemental source interactions, not automatic aggression.
- **Animation estimates:** Greater manifestation (8), Heavy attack preparation (6), Elemental intensification (6), Overloaded / staggered state (5), Vulnerable recovery (5), Final dispersal (8). **Row sum: 38.**
- **Art, modular rendering and reuse:** Additional shared concepts, not four full hand-drawn sheets; make larger composed bodies from lesser components, central art only if needed, shared FX.

### Haven military terror constructs

#### Tick (`tick`)

- **Identity / role:** Small fragile flying intelligent missile, streamlined chassis, sensors/warning indicators.
- **Attacks / abilities:** Detonation — approach, visible/audio warning then burst; no other attacks.
- **Behavior / counterplay:** Rapid flight, destructible before burst (no detonation on pre-destruction), collides with obstacles, small groups/Warhawk deploys exact same enemy; no crawling, latch or melee/subtypes.
- **Animation estimates:** Flight / hover (4), Turning (3), Detonation preparation (4), Damaged flight (3), Shutdown / destruction (4). **Row sum: 18.**
- **Art, modular rendering and reuse:** Modular chassis, sensor, warning lights, propulsion and metal fragments; separate shared explosion, sparks, trails, smoke, electricity/shutdown FX.

#### Spider (construct) (`construct_spider`)

- **Identity / role:** Compact armored chassis, long mechanical blade limbs, small optical lenses; precise stillness and sudden motion.
- **Attacks / abilities:** Blade Lunge; Alternating Slashes — rapid series; Circular Sweep — upper chassis rotation/blades; Piercing Strike — raised limb downward stab.
- **Behavior / counterplay:** Observes stationary, sudden approach, short sequences, retreat/recovery, may hide behind scenery; vulnerable during recovery, electric disruption; fear/madness immune.
- **Animation estimates:** Dormant posture (2), Activation (4), Walking cycle (8), Attack preparation (4), Defensive retraction (4), Damaged posture (3), Mechanical collapse (6). **Row sum: 31.**
- **Art, modular rendering and reuse:** Articulated chassis, rotating sensor, upper/lower legs, joints, blades, lights; pose/interpolation procedural locomotion and limb attack, not full body per attack. Reaper/industry reuse.

#### Leech (`leech`)

- **Identity / role:** Segmented centipede-like mechanical disruption unit with gripping limbs and energy conduits.
- **Attacks / abilities:** Gripping Lunge — attach; Disruption Pulse — brief movement interference; Energy Drain — attached magick resource drain/ability disruption; Defensive Discharge — weak close pulse.
- **Behavior / counterplay:** Low-ground approach, exploit distracted targets, attach for bounded duration or until interrupted, detach/retreat, electric/TK counter; no indefinite ability suppression or chained restraints. Resource appropriate to each protagonist, no universal Sanity. Emera engineering counter only where authored.
- **Animation estimates:** Idle (4), Segmented crawl (6), Lunge preparation (4), Gripping Lunge (5), Attached posture (4), Energy Drain loop (4), Detachment (4), Damaged posture (3), Shutdown / collapse (5). **Row sum: 39.**
- **Art, modular rendering and reuse:** Modular head/repeated segments/grippers/conduits/tail, procedural crawling/attach. Shared pulses, energy transfer, disruption, sparks; cable/hazard reuse.

#### Hound (construct) (`construct_hound`)

- **Identity / role:** Mechanical quadruped with elongated chassis, articulated legs and compact optics, mechanical jaw.
- **Attacks / abilities:** Pouncing Strike; Running Tackle — knockback; Mechanical Bite; Pursuit Strike — rapid hit at retreating target.
- **Behavior / counterplay:** Fast pursuit, circle then commit, intercept, coordinated attacks, vulnerable after missed charge, electric disruption/stagger; no fatigue/morale; Alex canid affinity does NOT apply to machine.
- **Animation estimates:** Idle (4), Walk (6), Sprint (8), Pounce preparation (4), Pouncing Strike (6), Running Tackle (6), Mechanical Bite (5), Turning / reorientation (4), Recovery (4), Damaged movement (4), Stagger (3), Shutdown / collapse (6). **Row sum: 60.**
- **Art, modular rendering and reuse:** Articulated torso/legs/head/jaw/hydraulics/plates, procedural head tracking/leg movement, sparks, trails/impacts; Bull base.

#### Shrike (`shrike`)

- **Identity / role:** Angular birdlike reusable reconnaissance construct, wings, rotating optics and integrated energy weapon.
- **Attacks / abilities:** Energy Bolt; Strafing Burst — move/fire sequence; Swooping Strike — descend and attack then ascend; Repulsion Pulse — close discharge.
- **Behavior / counterplay:** Aerial patrol/scan, maintain range and reposition, alternate fire/swoop, vulnerable low/ascending, powerful attacks can ground; ground shadow communicates depth/altitude; NPC detection/alert authored only; critical damage retreat/shutdown as programmed.
- **Animation estimates:** Hover (4), Forward flight (6), Banking / turning (4), Scanning posture (4), Weapon preparation (3), Firing recoil (3), Swoop preparation (4), Swooping Strike (6), Ascending recovery (5), Falling (4), Grounded recovery (4), Damaged flight (4), Destruction (6). **Row sum: 57.**
- **Art, modular rendering and reuse:** Chassis/independent wings/optics/gun/propulsion/damageable parts; shared bolts, scan beams, trails, pulses, sparks. Case's drones and Warhawk reuse.

#### Warden (`construct_warden`)

- **Identity / role:** Broad armored Art Deco energy platform, expandable emitter arrays.
- **Attacks / abilities:** Energy Discharge — projectile; Suppression Field — temporary slow/damage zone; Repulsion Pulse — radial push; Electrical Eruption — warned area strike; Protective Field — visible source reduces allied construct damage.
- **Behavior / counterplay:** Slow ally-support positioning, alternate fields and attacks, exposed emitters during major abilities, cooldown/interruption, substantial armor/limited mobility, no indefinite overlapping fields. Domestic lineage remains open.
- **Animation estimates:** Idle (4), Heavy movement (6), Emitter deployment (6), Energy charge (5), Discharge recoil (4), Field maintenance (4), Emitter retraction (5), Overheated recovery (5), Exposed core (3), Hurt (3), Stagger (4), Shutdown / collapse (6). **Row sum: 55.**
- **Art, modular rendering and reuse:** Articulated chassis/arrays/core/plating/sensor/conduits. Shared zone, field/barrier, pulses, charge and cooling FX, reactor/installations/war walker reuse.

#### Bull (`bull`)

- **Identity / role:** Heavy armored quadruped, wedge front, massive hydraulic legs/core; shock assault.
- **Attacks / abilities:** Ram Charge — braced committed straight charge with knockback; Hydraulic Stomp — shockwave; Armored Shove; Sweeping Turn.
- **Behavior / counterplay:** Slow between attacks, establishes distance, lowered posture/hydraulics/core tell, cannot redirect charge, staggers on substantial obstacle collision; frontal armor, side/rear vulnerable, stagger resistance and long recovery.
- **Animation estimates:** Idle (4), Heavy walk (6), Bracing (5), Charge preparation (4), Charge (8), Collision / impact (5), Hydraulic Stomp (6), Armored Shove (5), Sweeping Turn (6), Exhausted recovery (5), Damaged movement (4), Hurt (3), Stagger (4), Shutdown / collapse (6). **Row sum: 71.**
- **Art, modular rendering and reuse:** Reuse Hound articulated quadruped framework, reinforced legs/front/shoulders/core/damage pieces; steam, shockwaves, debris, sparks.

#### Reaper (construct) (`reaper`)

- **Identity / role:** Heavy industrial insectile rotating chassis, articulated arms with blades/impact tools.
- **Attacks / abilities:** Alternating Blades — sequence; Rotating Sweep — multi-limb radial; Hydraulic Cleave — overhead; Extended Strike — unfolding arm; Mechanical Overdrive — brief increased rotational attack speed then overheat.
- **Behavior / counterplay:** Slow area control, independent appendages, directional/radial alternation, rotation/arm telegraph, multiple depth planes, high but not absolute stagger resistance, exposed recovery after overdrive, no morale loss; cannot attack endlessly.
- **Animation estimates:** Idle (6), Heavy locomotion (8), Attack preparation (5), Chassis rotation (6), Hydraulic extension (5), Overdrive activation (5), Overheated recovery (6), Damaged movement (4), Hurt (3), Stagger (4), Mechanical collapse (8). **Row sum: 60.**
- **Art, modular rendering and reuse:** Modular chassis/rotation/legs/arms/blades/conduits/core; articulated strikes, trails, steam, sparks, overheat and impacts. Industrial robots, heavy machinery.

#### Wraith (construct) (`construct_wraith`)

- **Identity / role:** Elite expensive streamlined chassis, dark plating, integrated optical camouflage.
- **Attacks / abilities:** Precision Strike; Advancing Combination; Displacement Dash — rapid lateral physical movement and attack; Ambush Strike — visible reveal then strike; Energy Bolt. Optical Camouflage — temporary refracted concealment, disruptible.
- **Behavior / counterplay:** Frequent repositions/evasion, openings, intermittent camouflage faintly visible, reveal before attack, damaged destabilization and cooldown; detect/electric counters, vulnerable committed recovery, attempts withdrawal if critically damaged; no input reading. Technology, not spatial teleport.
- **Animation estimates:** Combat idle (4), Walk (6), Run (8), Precision Strike (5), Combination Follow-up (5), Combination Finisher (6), Lateral dash (5), Evasive movement (5), Ambush Strike (6), Ranged firing (5), Camouflage activation (4), Camouflage disruption (4), Hurt (3), Stagger (4), Damaged movement (5), Shutdown / defeat (6). **Row sum: 81.**
- **Art, modular rendering and reuse:** Procedural refraction/transparency/distorted silhouette/sensor glints/damage flicker; stealth equipment and detection FX.

#### Harvester (`harvester`)

- **Identity / role:** Asymmetric industrial recovery machine, arms/tools/compartments/core.
- **Attacks / abilities:** Manipulator Strike; Tool Discharge — close energy; Repulsion Pulse. Field Repair — interruptible allied healing; Emergency Restoration — limited disabled recoverable ally restoration, never completely destroyed; Salvage — designated wrecks replenish finite repair supplies.
- **Behavior / counterplay:** Avoid combat, prioritize valuable/damaged machines, seek eligible wrecks if needed, defensive attacks, visible vulnerable repair, bounded use/no endless cycle, withdraw if allies defeated. No repeated rewards for restored enemies.
- **Animation estimates:** Idle (4), Movement (6), Manipulator deployment (5), Repair loop (6), Restoration (6), Salvage / collection (6), Tool Discharge (4), Repulsion Pulse (4), Defensive Strike (5), Interrupted repair (3), Hurt (3), Stagger (4), Shutdown / collapse (6). **Row sum: 62.**
- **Art, modular rendering and reuse:** Articulated chassis, replaceable tools, arms, storage, emitter, gripper; repair beams, energy transfer, welding sparks/industrial debris. AUTHOR approved restoration principle; exact eligibility, times and budgets open.

#### Warhawk (`warhawk`)

- **Identity / role:** Large aerial/ground assault boss, angular Art Deco armor, claws, elemental propulsion, integrated cannon, Tick compartments. Fort Grossir S3; preserve existing boss contract.
- **Attacks / abilities:** Airborne: Aethertech Cannon, Area Bombardment — warned zones, Strafing Assault — fire while travelling, Tick Deployment — exact existing Tick, bounded. Grounded: Claw Sweep, Crushing Strike, Advancing Assault, Repulsion Pulse (review framework; reconcile named boss-specific kit before changing runtime).
- **Behavior / counterplay:** Readable aerial/ground landing/takeoff, ranged pressure in air, heavy melee ground, capped Ticks, vulnerable components during designated openings, high stagger resistance not permanent immunity. Keep approved boss transitions/resolution.
- **Animation estimates:** Airborne idle (6), Forward flight (6), Banking / turning (5), Cannon preparation (5), Cannon recoil (4), Deployment compartment opening (5), Tick release (4), Compartment closing (4), Landing (8), Grounded idle (4), Ground movement (6), Claw Sweep (6), Crushing Strike (6), Advancing Assault (6), Repulsion Pulse (5), Exposed component / stagger (5), Overheated recovery (5), Takeoff (8), Damaged flight (6), Destruction / collapse (10). **Row sum: 114.**
- **Art, modular rendering and reuse:** Independent fuselage, wing/flight, propulsion, claws, rotating cannon, compartments, damageable plates/core; simultaneous fire/deploy/motion. Shared projectiles/propulsion/warnings/explosions/sparks/debris/shockwaves/smoke and Tick sprites.

### Lesser and greater undead

#### Shambler (`shambler`)

- **Identity / role:** Slow reanimated corpse in deteriorating original armor/clothing.
- **Attacks / abilities:** Clumsy Strike — slow uncoordinated swing; Grasping Lunge — stumble/restrain; Bite — close, potential grasp follow-up.
- **Behavior / counterplay:** Relentless slow approach; no defense/evade, morale immunity, easy stagger; sustained animation collapses on controller defeat, autonomous persists.
- **Animation estimates:** Slumped idle (4), Shambling walk (8), Clumsy Strike (6), Grasping Lunge (6), Restraint loop (4), Bite (5), Release (3), Hurt (2), Stagger (3), Collapse (6), Reanimation / rising (6). **Row sum: 53.**
- **Art, modular rendering and reuse:** Reuse civilian/humanoid art with decay/desaturation, posture/timing, wounds, necromantic energy; persistent eligible corpses. No rewards farming or reanimating Devoured bodies.

#### Revenant (`revenant`)

- **Identity / role:** Intact reanimated martial combatant retains motor coordination/equipment, not necessarily personality or memory.
- **Attacks / abilities:** Weapon Strike; Advancing Strike; Relentless Combination — repeated weapon attacks; Defensive Block — rudimentary. Curated former martial kit.
- **Behavior / counterplay:** Faster than Shambler, persistent, basic retained martial skill, no advanced tactics, no fear/morale, reduced injury response but stagger/interrupt; autonomous or controlled.
- **Animation estimates:** Rigid undead idle (4), Unnatural twitch (3), Reanimation / rising (6), Undead stagger (3), Collapse (6). **Row sum: 22.**
- **Art, modular rendering and reuse:** Additional only; reuse original living actor's weapon animations and equipment, stiff transitions, pauses, reduced breathing, desaturation/decay/wrong head posture, necromantic joints/wounds.

#### Skeleton (`skeleton`)

- **Identity / role:** Lightweight animated bones, optional armor and former weapons. Configurations, not new entries.
- **Attacks / abilities:** Sword: Quick Slash, Advancing Strike, Basic Block; spear: Thrust, Sweep, Butt Strike; archer: Aimed Shot, Quick Shot; shield: Guarded Strike, Shield Bash.
- **Behavior / counterplay:** Quick jerky motion, basic equipment skill/formations, no fear/tiring/bleed/poison, crushing vulnerability, stagger/knock apart; bone pile after defeat, eligible reanimation unless destroyed or Devoured.
- **Animation estimates:** Idle (4), Walk (6), Run (6), Basic melee strike (5), Weapon thrust (5), Guard (3), Bow draw and release (6), Hurt (3), Stagger (4), Bone collapse (6), Skeletal reassembly (8). **Row sum: 56.**
- **Art, modular rendering and reuse:** Articulated skull/ribcage/pelvis/limb bones, interchangeable armor, existing weapons, necromantic joint wisps; fall apart and reassemble. Reuse humanoid pose structures and bone objects.


#### Ghoul (`ghoul`)

- **Identity / role:** Fast undead predator; emaciated, feral, hunched humanoid alternates quadrupedal and upright movement; elongated fingers and teeth.
- **Attacks / abilities:** Rending Claws — rapid alternating; Pounce — crouch then leap; Ravenous Bite — close; Grappling Assault — short pin.
- **Behavior / counterplay:** Fast on all fours, circles, rises for claws, pursues weakened or isolated opponents, disengages then pounces; staggerable, no ordinary fatigue or fear; independent or controlled.
- **Animation estimates:** Crouched idle (4), Upright idle (4), Quadrupedal walk (6), Sprint (8), Rising/lowering (4), Rending Claws (8), Pounce preparation (4), Pounce (6), Ravenous Bite (5), Grappling Assault (6), Restraint loop (4), Release (4), Hurt (3), Stagger (3), Collapse (6). **Row sum: 75.**
- **Art, modular rendering and reuse:** Reuse Crawler and Flayed Hound motion structures while preserving coherent humanoid anatomy, flesh/decay, quadrupedal movement, grasp and claw impacts.

#### Corpse Swarm (`corpse_swarm`)

- **Identity / role:** One logical enemy, assembled from severed animated hands, bones, limbs and fragments.
- **Attacks / abilities:** Grasping Hands — slow; Clawing Mass — weak repeated; Swarming Advance — converge; Entanglement — brief restraint.
- **Behavior / counterplay:** Spreads and surrounds to restrict movement, low direct damage, vulnerable to area attacks and knockback; bounded restraint, no morale, scatters inert. Do not assign independent AI/collision to each fragment.
- **Animation estimates:** Hand crawl (6), Grasping motion (4), Limb drag (5), Bone movement (4), Fragment collapse (3), Reanimation (4). **Row sum: 26.**
- **Art, modular rendering and reuse:** No full-body sheet. Modular hand/forearm/bones/skulls/decayed tissue plus necromantic overlay; dungeon hazards, summoning, Abomination, animated corpse scenery.

#### Wight (`wight`)

- **Identity / role:** Intelligent ancient undead warrior/elite duelist retaining consciousness, personality and martial expertise; ancient decayed armor and weapons.
- **Attacks / abilities:** Ancient Blade — disciplined; Relentless Combination — two to three hits; Necrotic Strike — empowered blade; Riposte — parry counter; Withering Touch — weakening; Command the Dead — certain Wights coordinate lesser undead rather than raise them.
- **Behavior / counterplay:** Deliberate observation, visible stance/parry/counter, coordinated, high fear and stagger resistance; may converse, negotiate, allow passage; individual motives determine hostility.
- **Animation estimates:** Ancient combat idle (4), Necrotic Strike (6), Withering Touch (6), Command gesture (4), Unnatural recovery (4), Reanimation (6), Defeat/collapse (6). **Row sum: 36.**
- **Art, modular rendering and reuse:** Reuse living martial sprites, separate necrotic FX, spectral wisps and command gestures; tomb guardians, Death Knights, intelligent servants.

#### Death Knight (`death_knight`)

- **Identity / role:** Armored undead elite emphasizing force and resilience over Wight finesse.
- **Attacks / abilities:** Grave Cleave — wide; Executioner's Blow — telegraphed overhead guard break; Shield Bash — if shield-equipped; Deathly Counter — defensive empowered retaliation; Necrotic Eruption — surrounding burst; Undying Resolve — temporary armor/stagger resistance.
- **Behavior / counterplay:** Slow deliberate advance, guarded movement and heavy attacks; high stagger resistance but long recovery; can command lesser undead, retain memory and motives, recur as adversary or neutral guardian.
- **Animation estimates:** Undead combat idle (4), Grave Cleave (8), Executioner's Blow (8), Deathly Counter (6), Necrotic Eruption (6), Undying Resolve (4), Unnatural recovery (4), Reanimation (6), Armored collapse (8). **Row sum: 54.**
- **Art, modular rendering and reuse:** Reuse armored humanoids, shields/weapons, independent energy at joints, glowing helmet eyes, separate weapon enchantments, aged/corroded armor. Nearly motionless guard followed by sudden force.

#### Abomination (`abomination`)

- **Identity / role:** Heavy artificially assembled corporeal construct from existing remains, not impossible Beyond anatomy.
- **Attacks / abilities:** Crushing Sweep — broad knockback; Corpse Hammer — downward localized slam; Crushing Grasp — short restraint; Lumbering Charge — displacement; Frenzied Flailing — several uncoordinated blows; Death Throes — final convulsions.
- **Behavior / counterplay:** Slow approach, targets groups, considerable stagger/knockback resistance, long recovery, no conventional morale; necromancer repairs, controller-linked collapse where appropriate.
- **Animation estimates:** Idle (6), Lumbering walk (8), Charge (6), Crushing Sweep (8), Corpse Hammer (8), Crushing Grasp (6), Restraint loop (4), Release (4), Frenzied Flailing (10), Hurt (4), Stagger (4), Reanimation (8), Death Throes and collapse (10). **Row sum: 86.**
- **Art, modular rendering and reuse:** Interchange oversized torsos, mismatched arms, heads, exposed bone/stitched flesh, crude armor/reinforcement and independent binding FX; shared Zaiurst and Black Circle visual unit.

#### Lich (`lich`)

- **Identity / role:** Intelligent undead archmage preserving consciousness and individual specialties, from well-preserved to skeletal; potentially neutral scholar/noble/ruler.
- **Attacks / abilities:** Necrotic Bolt; Raise Dead — eligible remains or heal existing undead; Death's Grasp — vitality drain; Unhallowed Ground — strengthen undead/weaken opponents; Bone Spikes — damage/obstruction; Necromantic Ward; Ghost Walk — temporary incorporeal reposition without attacking; Soul Anchor — optional return after physical destruction, not universal.
- **Behavior / counterplay:** Keeps distance behind servants, restores and controls space, alternates attack/ward, can retreat/negotiate, centuries of memory possible. Anchor only for appropriate authored encounters.
- **Animation estimates:** Lich idle (6), Levitation loop (6), Directed casting (6), Area casting (8), Sustained channeling (6), Command gesture (4), Ward activation (5), Spectral transition (6), Reconstitution (8), Hurt (3), Physical destruction (8). **Row sum: 66.**
- **Art, modular rendering and reuse:** Existing mage/skeletal art, modular bodies/robes/crowns/armor/staffs/jewelry, floating ornaments and procedural levitation/spectral lower body, common necromantic spells. Zaiursti lords and necromancer heroes.


### Spectral undead

#### Ghost (`ghost`)

- **Identity / role:** Lingering recognizable deceased spirit, conditional combatant or NPC.
- **Attacks / abilities:** Spectral Strike — briefly manifest; Chilling Touch — light damage/slow; Apparition — sudden manifestation, possible Fear/Dread; Phase Shift — designated obstacles/withdrawal; Fade.
- **Behavior / counterplay:** Residual (repeat life), distressed (communicate/seek help), territorial, bound or hostile. Resistant to ordinary physical damage while incorporeal; more vulnerable while manifesting/attacking, magick effective.
- **Animation estimates:** Manifestation (6), Spectral Strike overlay (6), Chilling Touch (5), Dissipation (6), Spectral wisps loop (6). **Row sum: 29.**
- **Art, modular rendering and reuse:** AUTHOR: use existing NPCs with effects plus a few attack/ability effects, no new dedicated bodies. Adjustable translucency/desaturation, trails, vertical oscillation, silhouette distortion, selective fades, suppress ground shadows; faces/clothing recognizable. Gretta ancestral apparitions, haunted rooms, summons, illusions, deceased character encounters.

#### Spectral Wraith (`spectral_wraith`)

- **Identity / role:** Aggressive spirit, conventional necromancy distinct from Beyond Wraith; incorporeal stalking then sudden manifestation.
- **Attacks / abilities:** Spectral Rake — elongated hands sweep; Phantom Rush — spectral vapor trail; Deathly Embrace — briefly envelop/drain; Wraith's Passage — designated obstacles; Terrifying Manifestation — Fear/Dread.
- **Behavior / counterplay:** Stalk, manifest, attack, retreat; isolate vulnerable targets; spectral condensation telegraph, residual vulnerability after attack; physical resistance when incorporeal, independent or controlled.
- **Animation estimates:** Spectral Rake (6), Phantom Rush trail (6), Deathly Embrace (8), Aggressive manifestation (6), Spectral recoil (4), Violent dissipation (6). **Row sum: 36.**
- **Art, modular rendering and reuse:** Ghost renderer with existing humanoid/robes/bones, separate tapering lower body, procedural stretch/trails, spectral hand overlays, configurable opacity/color/intensity. Ghosts can become hostile using same source NPC.

#### Banshee (`banshee`)

- **Identity / role:** Distressed/malevolent spirit, sound, terror and disruption; potentially nonhostile warning/omen/grief.
- **Attacks / abilities:** Piercing Wail — directional wave; Cry of Anguish — expanding radial stagger; Lament — sustained Dread, possible warlock Sanity distress not eldritch truth; Spectral Claw; Vanishing Scream — brief burst then fade/reposition.
- **Behavior / counterplay:** Medium range; align groups, retreat from melee, interrupt vulnerable casters; head tilt, shoulders and gathering energy tell; vulnerable during sustained cries/recovery.
- **Animation estimates:** Wail preparation (4), Screaming pose loop (4), Screaming recovery (4), Directional sound wave (8), Radial spectral wave (8), Sustained lament effect (6), Vanishing Scream (6). **Row sum: 40.**
- **Art, modular rendering and reuse:** NPC bodies + spectral overlays, articulated hair/cloth, procedural rings/air distortion/mouth particles/environment vibration. Shared sonic spells, thunder/shockwaves/dragon roars, strategy morale support.

#### Poltergeist (`poltergeist`)

- **Identity / role:** Environmental controller, mostly unseen, telekinetic rather than direct physical manifestation.
- **Attacks / abilities:** Violent Displacement — designated prop throw; Debris Barrage — sequence; Orbiting Debris — protective/threatening; Environmental Obstruction — temporarily move debris/furniture; Unseen Force — shove; Manifestation — briefly visible during intensive activity.
- **Behavior / counterplay:** Hidden/incorporeal, designated object pool, shake/lift/aim tell, vulnerable while sustaining, stagger drops objects, on defeat props fall; mischievous/distressed/malevolent. Alex can intercept/redirect with telekinesis. No general physics simulation.
- **Animation estimates:** Spectral object-binding effect (6), Telekinetic force burst (6), Partial manifestation (6), Concentration break (4). **Row sum: 22.**
- **Art, modular rendering and reuse:** No dedicated body; procedural levitation, rotation/trajectory/orbits, attached trails, dust/impact, Ghost shader. Shared Alex TK, air attacks, environmental destruction, hauntings, cinematics, Beyond manifestations.


### Necromancers

#### Animator (`necromancer_animator`)

- **Identity / role:** Conventional corporeal summoner/support caster, potentially neutral scholar/healer/animated labor practitioner.
- **Attacks / abilities:** Raise Dead — eligible Shambler/Skeleton/Revenant or heal undead; Necrotic Bolt; Undead Command; Touch of Death — empowers servant attacks; Bone Barrier — existing bone obstruction.
- **Behavior / counterplay:** Behind servants, raise available remains, restore damaged servants, retreat when screen collapses, offense/defense commands, interrupted casting, bounded reinforcement; no repeated rewards.
- **Animation estimates:** Sustained reanimation ritual (8), Command gesture (4), Necrotic projectile (6), Reanimation energy (8), Undead healing effect (6), Touch of Death overlay (6), Bone Barrier emergence (8). **Row sum: 46.**
- **Art, modular rendering and reuse:** Existing mage/civilian clothing, staffs/ritual implements/books/bone ornaments, common FX and undead rising; no unique body.

#### Fleshweaver (`necromancer_fleshweaver`)

- **Identity / role:** Biological construct and control specialist using existing biological material, never Rip's arbitrary matter-to-flesh transformation.
- **Attacks / abilities:** Bone Spikes; Grafted Limb — sweep/grasp; Ossified Armor — caster or servant; Flesh Barrier — existing material; Reconstitution — reuse Raise Dead healing, not separate heal system; Assemble Abomination — elite using designated remains.
- **Behavior / counterplay:** Prefers prepared material/corpses, controls lanes, reinforces allies/self, interrupt substantial construction, versatility decreases as available resources exhausted; designated anchors/simplified resources, no mass simulation.
- **Animation estimates:** Biological manipulation gesture (6), Bone Spikes emergence (8), Grafted Limb extension (6), Grafted Limb sweep (6), Grafted Limb retraction (5), Ossified Armor formation (6), Flesh Barrier formation (8), Construct assembly effect (8). **Row sum: 53.**
- **Art, modular rendering and reuse:** Corpse Swarm hands/bones/limbs, Abomination components, procedural bone armor, separate appendages and binding FX; labs, dungeon scenery, organic hazards/constructs.

#### Soulbinder (`necromancer_soulbinder`)

- **Identity / role:** Spirit specialist; binds/communicates with deceased, not bodies.
- **Attacks / abilities:** Bind Spirit; Spectral Bolt; Soul Shackles — temporary movement restriction; Ghost Walk — phase/reposition without attacking; Spectral Veil — conceal; Spirit Command.
- **Behavior / counterplay:** Ghosts/Wraiths/occasionally Banshees; immobilizes targets, phases away, concealment, interrupt binding, bounded spirit anchors. Freed spirits may leave, become peaceful, turn on former master if freed before defeat, or remain hostile.
- **Animation estimates:** Spirit-binding ritual (8), Spectral Bolt (6), Soul Shackles formation (6), Soul Shackles loop (4), Soul Shackles release (4), Spectral Veil (8), Spirit liberation (6). **Row sum: 42.**
- **Art, modular rendering and reuse:** Existing mage sprites, spectral chains/vapor/wisps, Ghost rendering, floating implements, command gestures. Shackles visually distinct from metaphysical Church Chain. Neutral mediums, investigators, exorcists.

#### Death Mage (`necromancer_death_mage`)

- **Identity / role:** Offensive attrition caster dangerous without servants.
- **Attacks / abilities:** Bolt of Decay — damage/weakening; Life Drain — channel restores caster health; Withering Curse — combat effectiveness and healing received reduction; Unhallowed Ground — undead buffs/enemy debuffs; Creeping Decay — slows and damages over time; Touch of Death — weapon/melee magick.
- **Behavior / counterplay:** Medium range, curses first, drains isolated enemies, hazardous zones, distance, minor distracting servants optional, interrupt sustained casting.
- **Animation estimates:** Bolt of Decay (6), Life Drain initiation (6), Life Drain channel loop (6), Life Drain termination (4), Withering Curse overlay (6), Unhallowed Ground loop (8), Creeping Decay loop (8), Vitality absorption (6). **Row sum: 50.**
- **Art, modular rendering and reuse:** AUTHOR: Life Drain beam uses Sophetia's existing procedural beam infrastructure with distinct color/particles and flow toward caster, not dedicated beam sprites. Conventional casting/Touch of Death reuse. Desaturation overlays, ground particles, runes, decay clouds; muted violet, gray-green, bone-white, black rather than Beyond red eyes/teeth. Row estimates include conceptual beam states, not new sprites.

#### Necromancer Lord (`necromancer_lord`)

- **Identity / role:** Elite multi-discipline caster/commander, customizable specialties; Wulfric named example, not generic sprite.
- **Attacks / abilities:** Greater Raise Dead — multiple eligible remains or heal; Death's Dominion — buff controlled undead; Greater Life Drain — interruptible; Soul Prison — containment field; Unhallowed Ground; Necromantic Ward; Greater Conjuration — elite servant aligned to specialty; Signature Spell — named.
- **Behavior / counterplay:** Coordinates retinue, combines disciplines, capped replenishment, protective ward/servants for channels, adapts as defenses collapse; conventional intelligence/morale/self-preservation; named motivations and personality.
- **Animation estimates:** Greater ritual casting (8), Overhead command gesture (6), Dominion energy pulse (8), Soul Prison formation (8), Soul Prison loop (6), Soul Prison collapse (6), Greater ward effect (6). **Row sum: 48.**
- **Art, modular rendering and reuse:** Elaborate interchangeable robes/crowns/armor/staffs, floating books/implements, procedural circles, layered necromancy FX, optional levitation; shared Zaiursti/Black Circle lord/hero templates; drain uses procedural beam.


### Demons

#### Imp (`imp`)

- **Identity / role:** Small clever expressive demonic skirmisher/familiar, variable affinity.
- **Attacks / abilities:** Claw Swipe; Pouncing Scratch — leap and retreat; Minor Magick Bolt — individual element; Wing Dash — if winged; Mischievous Disruption — distraction/interrupt.
- **Behavior / counterplay:** Scurry, evade sustained melee, attack distracted, retreat when injured, investigate objects, taunt/communicate; familiar/contracted/independent, malicious or merely troublesome.
- **Animation estimates:** Idle (6), Scurry (6), Flight loop (6), Takeoff and landing (6), Claw Swipe (5), Pouncing Scratch (6), Casting (6), Evasive movement (4), Mischievous gesture (6), Hurt (3), Collapse (6). **Row sum: 60.**
- **Art, modular rendering and reuse:** Interchange horns/wings/tails/ears, skin palettes, optional clothing/miniature weapons; shared elemental projectiles/compatible wings.

#### Hellhound (`hellhound`)

- **Identity / role:** Supernatural canine, coherent anatomy and individual affinity, distinct from Alex's wolves; guardian/hunting companion/servant.
- **Attacks / abilities:** Rending Bite; Bounding Lunge — knockdown; Savage Mauling — rapid bites; Elemental Breath — close burst; Elemental Burst — surrounding discharge.
- **Behavior / counterplay:** Fast pursuit, pack coordination, isolate/circle/lunge, guard or accompany controller, retreat by temperament. Alex canid affinity applies, may become friendly or temporary ally; temporary ally flees at half health.
- **Animation estimates:** Idle (6), Walk (6), Run (8), Threatening stance (4), Rending Bite (6), Bounding Lunge (8), Savage Mauling (8), Elemental Breath pose (6), Elemental Burst pose (4), Friendly or playful behavior (6), Hurt (3), Collapse (6). **Row sum: 71.**
- **Art, modular rendering and reuse:** Ordinary wolf/warhound structure, horns/variants of skin and fur, elemental eyes/overlays, procedural fire/frost/electric trails, collars/armor/ritual marks; common elemental FX.

#### Gargoyle (`gargoyle`)

- **Identity / role:** Winged stone-skinned armored guardian/ambusher, disguises as statuary.
- **Attacks / abilities:** Diving Assault; Stone Claws; Wing Buffet — knockback; Crushing Pounce; Stone Guard — wing shield.
- **Behavior / counterplay:** Motionless designated perch, glowing eyes/dust/wing tell, dive when space allows, ground/short aerial movements, guard under pressure, returns to perch; contractual guardian possible.
- **Animation estimates:** Dormant statue (1), Awakening (6), Grounded idle (4), Walk (6), Takeoff (6), Flight loop (6), Diving Assault (8), Stone Claws (8), Wing Buffet (6), Crushing Pounce (6), Stone Guard transition (4), Stone Guard loop (4), Landing (6), Hurt (3), Collapse (8). **Row sum: 82.**
- **Art, modular rendering and reuse:** Articulated wings, heads/horns/tails, stone textures, earth-elemental crack/dust/stone particles. Dormant sprite doubles as nonanimated statue; wing system for wyvern/griffon/flying demons.

#### Fiend (`fiend`)

- **Identity / role:** Intelligent humanoid demonic infantry, variable anatomy, culture and equipment.
- **Attacks / abilities:** Rending Combination — claws/weapon; Piercing Thrust; Demonic Rush; Innate Magick Bolt — affinity; Elemental Enchantment — weapon or claws; Guard and Counter.
- **Behavior / counterplay:** Martial coordination, melee and innate spells, flank opportunities, negotiate/retreat/surrender/refuse orders; contracted/loyal/coerced/independent disposition.
- **Animation estimates:** Demonic combat idle (4), Rending Combination (8), Demonic Rush (6), Innate casting (6), Elemental Enchantment pose (4), Threatening gesture (6), Natural weapon guard (4), Demonic collapse (6). **Row sum: 44.**
- **Art, modular rendering and reuse:** Existing humanoid infantry where coherent, modular horns/tails/claws/heads/digitigrade legs, skin/markings, weapons/armor, optional wings, elemental/enchant FX. Avoid uniform red-horned design.

#### Ravager (`ravager`)

- **Identity / role:** Heavy naturally coherent demonic assault creature, not assembled Abomination.
- **Attacks / abilities:** Sundering Swipe — broad; Brutal Charge — displacement; Crushing Slam — local area; Demonic Grasp — brief restraint; Hurl — throw restrained target; Innate Eruption — magical burst.
- **Behavior / counterplay:** Aggressive closes distance, targets clusters/exposed defenses, stagger resistance, charges distant opponents, long heavy recovery, retreat or rage by temperament; independent/contracted.
- **Animation estimates:** Idle (6), Heavy walk (8), Charge preparation (4), Brutal Charge (8), Sundering Swipe (8), Crushing Slam (8), Demonic Grasp (6), Restraint loop (4), Hurl (6), Innate Eruption pose (6), Roar (6), Hurt (4), Stagger (4), Collapse (8). **Row sum: 86.**
- **Art, modular rendering and reuse:** Oversized humanoid torsos/limbs, horns/tusks/heads, natural armor/equipment, independent tails, shared bursts/impacts. Heavy humanoid motion reusable for trolls/ogre-like creatures.

#### Infernal Knight (`infernal_knight`)

- **Identity / role:** Elite armored disciplined warrior, military order/contract/loyalty, varied affinity (not universal fire).
- **Attacks / abilities:** Infernal Cleave — empowered; Martial Combination — two to three; Impaling Thrust — armor piercing; Demonic Riposte; Elemental Armament; Aegis; Command the Legion.
- **Behavior / counterplay:** Observe, guard, attack combinations, parry predictable attacks, coordinate allies, may challenge, negotiate, surrender, honor agreement/resent summoner, high morale not universal fear immunity.
- **Animation estimates:** Infernal combat idle (4), Infernal Cleave (8), Demonic Riposte (6), Elemental Armament pose (4), Aegis activation (5), Command gesture (4), Formal salute or challenge (6), Armored collapse (8). **Row sum: 45.**
- **Art, modular rendering and reuse:** Imperial Knight/martial reuse, armor/weapons/helmets/horns/ornaments, optional wings/tails/claws, independent enchantments/inscriptions/wards.

#### Tempter (`tempter`)

- **Identity / role:** Illusion/deception caster; ambition, curiosity, vanity, fear or forbidden knowledge, not necessarily seduction.
- **Attacks / abilities:** Mirror Images — imitate movement/cast; Phantom Strike — false tell hides genuine attack; Bewilderment — perception/accuracy; Beguiling Ward; Veiled Passage — conceal reposition; Mind Spike — psychic damage.
- **Behavior / counterplay:** Keeps distance, duplicates, conceal tells/reposition, bargains, retreats/negotiates when deception fails. Readable inconsistent shadows/animation/environment interaction; no forced reversed controls.
- **Animation estimates:** Illusion casting gesture (6), Mirror Image formation (6), Duplicate dissolution (6), Phantom Strike overlay (6), Bewilderment effect (6), Veiled Passage (6), Mind Spike (6). **Row sum: 42.**
- **Art, modular rendering and reuse:** No dedicated duplicate bodies: delayed/mirrored playback, variable translucency, color, shadow inconsistencies, distortion/dissolution. Illusionists, hallucinations, disguises, Sanity events. Perceptual deception distinct from actual Beyond reality alteration.

#### Archdemon (`archdemon`)

- **Identity / role:** Individual major supernatural entity, elite boss or significant neutral NPC, personality and native realm.
- **Attacks / abilities:** Configurable pool: Sovereign Strike; Greater Elemental Manifestation; Demonic Dominion; Greater Conjuration — bounded; Sovereign Ward; Realm Manifestation — conventional local environmental manipulation, not Beyond reality collapse; Signature Ability — bespoke.
- **Behavior / counterplay:** Individual combat tactics, phases and allies, bargains/contracts/knowledge/help, surrender/retreat/banishment possible. May sense warlocks are wrong without automatically recognizing Heralds.
- **Animation estimates:** Greater casting (8), Sovereign gesture (6), Greater summoning (8), Ward manifestation (8), Realm manifestation (8), Banishment (8). **Row sum: 46.**
- **Art, modular rendering and reuse:** Modified/enlarged Fiend/Ravager, articulated wings/tails/horns/ornamental armor, shared elemental/summon FX, procedural auras/environment particles. Bespoke silhouette and authored attacks where needed; no generic new boss requirement.


### Witches

#### Conjurer (`witch_conjurer`)

- **Identity / role:** Ritual summoner of contracted demons/spirits, supernatural beings retain personality.
- **Attacks / abilities:** Conjuration — visible seal then manifestation; Lesser Summoning — imp/hellhound/minor elemental; Greater Summoning — stronger; Summoner's Ward; Command; Banishment — dismiss/disrupt appropriate conjuration; Arcane Bolt.
- **Behavior / counterplay:** Rituals behind servants, selects contracted entities, keep distance, retreat or bounded resummon, interrupt sustained ritual; not mindless extension.
- **Animation estimates:** Ritual preparation (8), Conjuration seal activation (8), Summoning portal formation (8), Summoning portal loop (6), Portal collapse (6), Banishment effect (8). **Row sum: 44.**
- **Art, modular rendering and reuse:** Mage casting, ward/command/projectile reuse. Largely procedural seals using geometry, inscriptions, rotating rings, symbols, particles and discipline colors; reduce sprites where procedural.

#### Binder (`witch_binder`)

- **Identity / role:** Magical containment/restraint, support rather than damage.
- **Attacks / abilities:** Binding Seal — slow then immobilize; Arcane Shackles — concentration; Seal of Prohibition — obstruct passage; Protective Circle — ward/repel appropriate summons; Sever Binding — disrupt hostile conjuration/restraint; Repulsion — shove.
- **Behavior / counterplay:** Chokepoints, restrains dangerous foes, targets summons, protected concentration, interrupt loses sustained binding, designated destructible anchors; manifested Beyond form may be restrained without authority over underlying being; exact efficacy unresolved.
- **Animation estimates:** Binding gesture (6), Sustained concentration (6), Binding restraint formation (6), Restraint loop (4), Restraint release (4), Seal disruption (6), Repulsion effect (6). **Row sum: 38.**
- **Art, modular rendering and reuse:** Procedural seals/rings/tethers/barriers, Soulbinder restraints, ward/repulsion, existing prop anchors; prisons/puzzles/sanctuaries/cinematics. Not the Church Chain.

#### Hexer (`witch_hexer`)

- **Identity / role:** Debuff and indirect magick, most dangerous supporting allies.
- **Attacks / abilities:** Hex of Frailty — physical offense reduction; Hex of Vulnerability — defense; Misfortune — accuracy; Binding Hex — movement/evasion; Illusory Distraction; Hex Bolt; Curse Mark — makes compatible subsequent curses more effective.
- **Behavior / counterplay:** Prioritize dangerous opponents, support servants/allies, complementary curses with defined stacking caps, reposition/illusion distractions, fragile in melee; reuse status system.
- **Animation estimates:** Hexing gesture (6), Sympathetic casting ritual (6), Curse Mark application (6), Curse Mark loop (4), Hex Bolt (6), Curse activation burst (6), Curse dissolution (6). **Row sum: 40.**
- **Art, modular rendering and reuse:** Procedural sigils, curse overlays, Tempter illusions, projectiles, talismans/dolls/implements generic props. Neutral blessing, protective charm and curse removal services.

#### Familiar Keeper (`witch_familiar_keeper`)

- **Identity / role:** Persistent companion relationship (friend/partner/contract/captive), not disposable summon.
- **Attacks / abilities:** Familiar Command — attack/defend/pursue/return; Empower Familiar; Sympathetic Ward; Familiar Restoration — healing channel; Coordinated Assault; Recall — defensive position; Arcane Bolt.
- **Behavior / counterplay:** Coordinate, maintain distance, protect/heal familiar, interception, autonomous while incapacitated, reacts to familiar defeat by relationship (grief/panic/anger/surrender/indifference); bonded companion may defend unconscious witch.
- **Animation estimates:** Familiar-directed gesture (4), Empowerment effect (6), Sympathetic Ward (6), Healing initiation gesture (6), Recall effect (6), Friendly interaction gesture (6). **Row sum: 34.**
- **Art, modular rendering and reuse:** Existing Imp/Hellhound/Gargoyle/Wisp/elementals/Ghosts/animals (e.g. crow, cat, dog; cat reference not roster addition), no dedicated body or exclusive familiar models. Healing beam procedural, companion AI reuse for pets/warhounds/allies/narrative companions.

#### Pact Witch (`witch_pact`)

- **Identity / role:** Transformation hybrid borrowing characteristics of external patron, not archetypal self/liberation.
- **Attacks / abilities:** Patron's Aspect; Manifested Claws; Borrowed Armor; Patron's Gift — affinity; Borrowed Wings — short aerial/evasive; Aspect Release — local burst/reversion. Configs: Salamander flame, Gnome stone, Sylph wind/movement, Undine water/protection/heal, Infernal Knight armor/weapon, Gargoyle stone/claws/wings.
- **Behavior / counterplay:** Alternate conventional cast and empowered combat, timing according to affinity, aggressive while empowered, retreat near end as appropriate, interruptible transform/revert.
- **Animation estimates:** Pact activation gesture (6), Partial transformation (8), Aspect stabilization (4), Patron's Gift casting (6), Aspect Release (8), Reversion (6). **Row sum: 38.**
- **Art, modular rendering and reuse:** Existing martial/demon/elemental animations; attach claws/wings/tails to humanoid anchors, incremental armor layers, swap parts and elemental overlays. Shared enchanted gear, temporary buffs and character-specific manifestations; lore distinction preserved.

#### Coven Elder (`witch_coven_elder`)

- **Identity / role:** Experienced elite ritual coordinator, preparation and versatility; neutral teacher/authority/quest NPC possible.
- **Attacks / abilities:** Greater Ritual — configurable prepared effect; Greater Conjuration — contracted demon/elemental; Coven Ward — multiple allies; Hexing Circle; Greater Binding — sustained; Coven Empowerment — witches/familiars; Ritual Reversal — designated opposing seals/wards/conjuration; Signature Ritual — bespoke.
- **Behavior / counterplay:** Defensive ritual position, allies/servants coordination, combines curse/bind/summon, designated anchor persistence and vulnerability on disruption; negotiate/surrender/retreat; prepared sanctum more dangerous.
- **Animation estimates:** Elaborate ritual gesture (8), Coven coordination gesture (6), Greater seal activation (8), Ritual anchor disruption (6), Coven Empowerment pulse (6), Ritual collapse (8). **Row sum: 42.**
- **Art, modular rendering and reuse:** Layered procedural circles, candles/crystals/books/implements, existing mage clothing, animated floating objects/caster-anchor links; cooperative casting, puzzles, cinematics, Black Circle lords/heroes.

### Passive wildlife and livestock

#### Deer (`deer`)

- **Identity / role:** Forest/meadow ambient prey, noncombat by default.
- **Attacks / abilities:** None.
- **Behavior / counterplay:** Grazes/wanders, raises head at movement, freezes before fleeing, individual/herd, reacts to predators and nearby combat, avoids settlements; no ordinary combat UI. Injury/collapse important for Evan's Book One hunting scene.
- **Animation estimates:** Idle (4), Grazing (6), Alert stance (4), Walk (6), Trot (6), Bounding run (8), Startled reaction (4), Hurt (3), Collapse (6), Dead pose (1). **Row sum: 48.**
- **Art, modular rendering and reuse:** Antler configurations, coat/scale variation, shared quadruped locomotion, grazing/alert, Thunderstag foundation.

#### Rabbit (`rabbit`)

- **Identity / role:** Ambient prey in grassland, forest edges, farms, hedges.
- **Attacks / abilities:** None.
- **Behavior / counterplay:** Hops between feeding spots, graze/investigate, ears raise, flee characters/predators/combat into designated burrows or scenery; lightweight.
- **Animation estimates:** Idle (4), Grazing (4), Alert stance (3), Casual hopping (6), Rapid hopping (6), Startled reaction (3), Hurt (2), Collapse (4). **Row sum: 32.**
- **Art, modular rendering and reuse:** Fur/ear variations, rabbit/hare proportions, shared small-animal flee and acceleration between hops.

#### Squirrel (`squirrel`)

- **Identity / role:** Woodland/urban ambient in forest, park, gardens and settlements.
- **Attacks / abilities:** None.
- **Behavior / counterplay:** Scurries between points, forage/investigate, upright alert, flee to designated trees/behind scenery, pauses/direction changes; no full climbing simulation.
- **Animation estimates:** Idle (4), Foraging (5), Upright alert stance (4), Scurry (6), Climbing (6), Startled reaction (3), Hurt (2), Collapse (4). **Row sum: 34.**
- **Art, modular rendering and reuse:** Fur palette, articulated bushy tail procedural swaying/twitching, shared small mammal movement/forage. Also Haven parks.

#### Crow (`crow`)

- **Identity / role:** Ambient bird, potential familiar and scripted Yarth manifestation; forests/settlements/battlefields/ruins.
- **Attacks / abilities:** None for ordinary crow.
- **Behavior / counterplay:** Perch on scenery, ground hop/forage, gather near corpses and abandoned battlefields, caw/head tilt, flee by flight, small flocks. Scripted Yarth variants stare at Evan/Alex, remain still when approached, watch conversations, timely head tilts, appear impossibly, vanish out of view; not every crow is Yarth.
- **Animation estimates:** Perched idle (4), Head tilt (4), Cawing (4), Ground hopping (6), Pecking (4), Wing spreading (4), Takeoff (6), Flight loop (6), Gliding (2), Landing (6), Hurt (3), Collapse (4). **Row sum: 53.**
- **Art, modular rendering and reuse:** AUTHOR explicitly approves crow art reuse for Yarth: ordinary crow sprites plus optional shadow overlays, unusual timing and gated whispers. Witch familiars, background flocks, strategy battlefield scenery, avian flight.

#### Cow (`cow`)

- **Identity / role:** Domestic cattle, farms/pastures/settlements/markets.
- **Attacks / abilities:** None.
- **Behavior / counterplay:** Slow wandering/grazing, rest/chew, loosely congregate, turn to disturbances, startled by combat/loud effects, flee when threatened.
- **Animation estimates:** Idle (4), Grazing (6), Chewing (4), Walk (8), Startled reaction (4), Run (6), Resting (4), Standing up (6), Hurt (3), Collapse (6). **Row sum: 51.**
- **Art, modular rendering and reuse:** Coat/horn/proportion variations, procedural ears/tails, large quadrupeds, yokes/harnesses and oxen; markets/caravans.

#### Sheep (`sheep`)

- **Identity / role:** Domestic livestock in pastures/hills/rural settlements.
- **Attacks / abilities:** None.
- **Behavior / counterplay:** Graze/wander designated pastures, loose flocking, bleat/raise head, move away from characters, scatter when startled, simple shepherd route.
- **Animation estimates:** Idle (4), Grazing (6), Walk (6), Trot (6), Fleeing run (6), Bleating (4), Startled reaction (3), Hurt (2), Collapse (5). **Row sum: 42.**
- **Art, modular rendering and reuse:** Modular wool, horns, shorn/unshorn, lamb/adult scale, herbivore movement, lightweight flocking for herds/caravans, no complex simulation.

#### Goat (`goat`)

- **Identity / role:** Domestic/mountain grazing wildlife.
- **Attacks / abilities:** Defensive Headbutt — when cornered.
- **Behavior / counterplay:** Browse/wander, investigate, climb designated low rocks, loosely congregate, retreat threats, curious/stubborn relative to sheep.
- **Animation estimates:** Idle (4), Browsing (6), Walk (6), Trot (6), Run (6), Jump (6), Headbutt (5), Startled reaction (3), Hurt (2), Collapse (5). **Row sum: 49.**
- **Art, modular rendering and reuse:** Horns, beards, coats, domestic/mountain proportions, sheep/deer structures, procedural ears/tail, jumping/headbutting reusable.

#### Pig (`pig`)

- **Identity / role:** Domestic livestock in farm/pen/village.
- **Attacks / abilities:** None; wild boar separate.
- **Behavior / counterplay:** Wander/root, sniff food/objects, grunt/squeal, rest, scatter, briefly investigate characters; village refuse.
- **Animation estimates:** Idle (4), Rooting (6), Sniffing (4), Walk (6), Run (6), Resting (4), Startled squeal (4), Hurt (2), Collapse (5). **Row sum: 41.**
- **Art, modular rendering and reuse:** Skin/coat variants, ears/curly tails, piglet/adult scale, root/sniff and boar foundation.

#### Chicken (`chicken`)

- **Identity / role:** Domestic bird in farms/courts/markets/streets.
- **Attacks / abilities:** None.
- **Behavior / counterplay:** Small groups, peck/scratch ground, cluck/preen, scurry when approached, startled flutter, rooster crow; ambient scattering.
- **Animation estimates:** Idle (4), Walk (6), Run (6), Pecking (4), Ground scratching (4), Preening (4), Clucking or crowing (4), Startled flutter (6), Hurt (2), Collapse (4). **Row sum: 44.**
- **Art, modular rendering and reuse:** Plumage/combs/tail feathers, hen/rooster/chick, articulated wings, bird locomotion, shared feather particles.

#### Horse (`horse`)

- **Identity / role:** Transport, domestic animal, cavalry and mount foundation.
- **Attacks / abilities:** Defensive Kick — cornered; Trampling Charge — cavalry configuration only.
- **Behavior / counterplay:** Unattended graze/rest/wander, respond to rider/handler, designated routes, startle at combat/fire/frightening manifestations, rear/flee, trained warhorse higher panic resistance.
- **Animation estimates:** Idle (6), Grazing (6), Walk (8), Trot (8), Canter (8), Gallop (10), Turning or sidestepping (6), Rearing (8), Defensive Kick (6), Startled reaction (4), Resting (4), Standing up (8), Hurt (4), Stagger (4), Collapse (8). **Row sum: 98.**
- **Art, modular rendering and reuse:** Horse/rider separate animated parts synchronized via mount anchors. Coats/manes/tails, saddles/reins/harnesses/bags/barding/heraldry, procedural equipment; supplemental humanoid mount/dismount/seated poses when needed. Reuse drake/wyvern/griffon mounting and Total War cavalry.

#### Dog (`dog`)

- **Identity / role:** Domestic companion/ambient NPC.
- **Attacks / abilities:** Defensive Bite; Warning Bark — danger/hostility.
- **Behavior / counterplay:** Wander/sniff, follow owner/friendly character, bark, play, sit/rest/sleep, flee or defend owner depending temperament. Alex affinity: approach him, hostile dogs refuse attack per baseline, strays may follow, affectionate despite unsettling presence; reusable pet interaction.
- **Animation estimates:** Idle (4), Walk (6), Trot (8), Run (8), Sniffing (4), Sitting (4), Lying down (4), Standing up (4), Barking (4), Play bow (4), Playful hopping (6), Friendly approach (6), Receiving pets (4), Defensive Bite (6), Hurt (3), Collapse (6). **Row sum: 81.**
- **Art, modular rendering and reuse:** Ears/tails/muzzles/coats/sizes, procedural wag, collars/harnesses/armor, wolf/hellhound/direwolf/warhound foundations; playful poses for Alex's eldritch wolves despite different anatomy.

#### Fox (`fox`)

- **Identity / role:** Elusive ambient canine in woodland, farmland, grassland and outskirts.
- **Attacks / abilities:** Defensive Bite — cornered; Hunting Pounce — small prey, limited defensive use.
- **Behavior / counterplay:** Cautious wandering/scent, stalk small animals, listen, avoid most people, retreat into vegetation/burrows, more comfortable with Alex.
- **Animation estimates:** Idle (4), Walk (6), Trot (6), Run (8), Stalking (6), Sniffing (4), Alert stance (4), Hunting Pounce (6), Defensive Bite (5), Resting (4), Startled reaction (3), Hurt (3), Collapse (5). **Row sum: 64.**
- **Art, modular rendering and reuse:** Canine movement, coat, articulated tail/procedural ears, stalking; Emberfox direct foundation.


### Ordinary hostile wildlife

#### Wolf (`wolf`)

- **Identity / role:** Fast pack predator, forest/mountain/wilderness.
- **Attacks / abilities:** Bite; Lunging Bite; Rending Maul — repeated bites; Takedown — pounce/brief knockdown.
- **Behavior / counterplay:** Pack circles/flanks, staggered attack scheduling, pursue isolated/vulnerable prey, growl/territorial tell, withdraw when injured or pack losses, Alex affinity.
- **Animation estimates:** Stalking (6), Threatening growl (4), Lunging Bite (6), Rending Maul (8), Takedown (8), Howling (6), Evasive movement (4). **Row sum: 42.**
- **Art, modular rendering and reuse:** Ordinary dog structure, muzzle/coat/ear/size variations, friendly interactions, pack AI for Direwolf/Hellhound/Alex's future summons, shared bite/impact/restraint.

#### Wild Boar (`wild_boar`)

- **Identity / role:** Territorial charger, forest/undergrowth.
- **Attacks / abilities:** Tusk Gore; Boar Charge — committed path/knockback; Sweeping Tusks; Defensive Rush.
- **Behavior / counterplay:** Roots when calm, aggressive when threatened/approached, lowered posture/pawing tell, no tracking during charge, recover after miss/obstacle, retreat when wounded, defensive rather than hunting people.
- **Animation estimates:** Threatening stance (4), Charge preparation (5), Charging run (8), Charge recovery (5), Tusk Gore (6), Sweeping Tusks (6), Defensive Rush (6), Stagger (4). **Row sum: 44.**
- **Art, modular rendering and reuse:** Pig anatomy, tusks/bristles/coat, procedural dust, charge tells and movement for Stoneback/Thunderstag, shared impacts.

#### Bear (`bear`)

- **Identity / role:** Heavy natural predator and territorial threat, forests/mountains/caves.
- **Attacks / abilities:** Crushing Swipe — stagger; Double Swipe; Rearing Slam; Grappling Maul — brief restraint; Bounding Charge.
- **Behavior / counterplay:** Forage/rest, threat growl/roar/rear, territory/cubs, quadrupedal movement/upright attacks, high mass stagger resistance, long recovery, may withdraw injured.
- **Animation estimates:** Quadrupedal idle (6), Foraging (6), Walk (8), Run (8), Rearing (6), Upright idle (4), Threatening roar (6), Crushing Swipe (6), Double Swipe (8), Rearing Slam (8), Grappling Maul (8), Restraint loop (4), Release (4), Returning to all fours (4), Hurt (4), Stagger (4), Collapse (8). **Row sum: 102.**
- **Art, modular rendering and reuse:** Fur/proportion variants, claw impact/dust/slam, heavy quadruped and upright transitions. Natural miniboss without artificial powers.

#### Mountain Lion (`mountain_lion`)

- **Identity / role:** Agile solitary feline ambusher, mountain/forest/rocky terrain.
- **Attacks / abilities:** Ambush Pounce; Raking Claws; Predator's Bite; Grappling Pounce — brief knockdown/restraint; Bounding Strike — leap/disengage.
- **Behavior / counterplay:** Stalk cover, cautious approach, isolate prey, reposition, agility not durability, retreat if wounded/repelled; visible silhouettes/movement/environment cues for readable ambushes.
- **Animation estimates:** Idle (4), Walk (6), Stalking (8), Run (8), Crouched preparation (4), Ambush Pounce (8), Raking Claws (8), Predator's Bite (6), Grappling Pounce (8), Restraint loop (4), Release (4), Bounding movement (6), Threatening hiss (4), Hurt (3), Collapse (6). **Row sum: 87.**
- **Art, modular rendering and reuse:** Feline anatomy, coats/markings/proportions, independent balance tail, pounce/stalking reuse for Frostfang, feline Chimera/Manticore, other cats.

#### Giant Constrictor (`giant_constrictor`)

- **Identity / role:** Large serpentine ambush predator, marsh/forest/cave/vegetation.
- **Attacks / abilities:** Striking Bite; Coiling Lunge; Constriction — increasing pressure/bounded restraint; Body Sweep; Defensive Strike.
- **Behavior / counterplay:** Concealed/coiled, head draws back and body tightens, isolate prey, release via interruption/escape/ally aid, recover failed lunges, may retreat.
- **Animation estimates:** Head idle (4), Tongue flick (4), Jaw opening (4), Jaw closing (4), Threatening head posture (4), Bite impact (4), Hurt reaction (3), Defeat pose (4). **Row sum: 31.**
- **Art, modular rendering and reuse:** No full-body movement atlas. Independent head/neck/repeating body/tapering tail/scale markings; procedural slither, coil, lunge, constrict, sweep, collapse. Simplified body collision, not separate entities per segment. Reuse Viper, Sea Serpent, Hydra necks, dragon tails, worms and Beyond tendrils with different motion constraints.

#### Viper (`viper`)

- **Identity / role:** Small venom ambusher, rocky/grassland/forest/ruins.
- **Attacks / abilities:** Venomous Strike — Poison; Defensive Snap; Feinting Strike — brief forward tell then withdraw or commit.
- **Behavior / counterplay:** Concealed/motionless, coil, raised head/hiss tell, rapid short attacks and recovery, avoid prolonged large-prey pursuit, escape injured.
- **Animation estimates:** Raised head posture (4), Hissing (4), Fang exposure (4), Venomous Strike (5), Strike recoil (4). **Row sum: 21.**
- **Art, modular rendering and reuse:** Constrictor articulated body/jaw/tongue/coiling/defeat reuse; triangular heads/fangs/scales, optional rattle, procedural slither/strike and existing Poison.

#### Crocodile (`crocodile`)

- **Identity / role:** Armored semiaquatic ambush predator, rivers/swamps/lakes.
- **Attacks / abilities:** Shoreline Ambush; Crushing Bite; Tail Sweep; Grasping Bite — brief restraint; Death Roll — interruptible follow-up.
- **Behavior / counterplay:** Submerged stalk with ripple/eye/surface tell, shoreline strikes, retreat to water, slower land turning, dorsal armor, retreat injured; no full underwater combat required.
- **Animation estimates:** Idle (4), Basking (4), Land walk (8), Land rush (6), Swimming (6), Water emergence (6), Jaw preparation (4), Crushing Bite (6), Shoreline Ambush (8), Tail Sweep (6), Grasping Bite (6), Restraint loop (4), Death Roll (8), Release (4), Water entry (6), Hurt (3), Collapse (6). **Row sum: 95.**
- **Art, modular rendering and reuse:** Articulated jaw/tail, scales/dorsal plates/color, procedural swim undulation, partial submersion masking, ripples/splashes/wakes. Reuse Kelpie/Sea Serpent, drakes.

#### Warhound (`warhound`)

- **Identity / role:** Trained canine assault/pursuit unit with human handler.
- **Attacks / abilities:** Pursuit Bite; Lunging Takedown; Holding Bite — brief restraint; Defensive Snap — protects handler; Warning Bark — alerts allies.
- **Behavior / counterplay:** Patrol with handler, chase, intercept threats to handler, coordinated attacks, defend/flee/disoriented if handler falls, higher panic resistance. Alex affinity overrides hostility; may refuse orders/approach affectionately.
- **Animation estimates:** Disciplined waiting stance (4), Pursuit Bite (6), Lunging Takedown (8), Holding Bite (6), Restraint loop (4), Release (4), Alert indication (4). **Row sum: 36.**
- **Art, modular rendering and reuse:** Dog and Wolf movement/attacks/friendly behaviors, armored collars/harnesses/body armor/markings, handler companion AI, shared strategy assets.


### Lesser magickal beasts

#### Direwolf (`direwolf`)

- **Identity / role:** Heavy canine predator, larger/stronger/more intelligent wolf in ancient forests/northern wilderness/mountains.
- **Attacks / abilities:** Crushing Bite; Predatory Lunge; Rending Claws; Overpowering Takedown — knockdown/brief restraint; Alpha's Howl — rally and possible Fear; Elemental Bite — optional minor affinity.
- **Behavior / counterplay:** Independent or ordinary wolf pack leader, coordination and pursuit, mass/stagger resistance, isolate targets, wary of major threats, defend territory/pack, disengage injured. Alex affinity.
- **Animation estimates:** Heavy combat idle (4), Crushing Bite (6), Predatory Lunge (8), Rending Claws (6), Overpowering Takedown (8), Alpha's Howl (6), Heavy stagger (4), Affectionate approach (4). **Row sum: 46.**
- **Art, modular rendering and reuse:** Canine structures adjusted proportions, fur/head/ears/markings, optional elemental overlays, pack and friendly AI and potential saddle/harness; visually wolf-like not grotesque.

#### Thunderstag (`thunderstag`)

- **Identity / role:** Electrical cervine territorial herbivore, branching antlers, forest/highland/elemental activity.
- **Attacks / abilities:** Antler Gore; Thunder Charge; Antler Discharge — short electrical arc; Static Burst; Thunder Stomp — local shockwave.
- **Behavior / counterplay:** Graze peacefully, flee ordinary threats, defensive when cornered, luminous antler/sparks tell, committed charge recovery, defend herd; ambient harmless sparks.
- **Animation estimates:** Threatening stance (4), Antler Gore (6), Charge preparation (4), Thunder Charge (8), Discharge posture (6), Static Burst reaction (4), Thunder Stomp (6), Stagger (4). **Row sum: 42.**
- **Art, modular rendering and reuse:** Deer body; elaborate antlers, independently attached procedural electrical arcs, illumination, charge dust/shockwaves. Reuse lightning spells, reactors, constructs, environment.

#### Emberfox (`emberfox`)

- **Identity / role:** Small fire canid predator, luminous marks and ember tail.
- **Attacks / abilities:** Searing Bite; Ember Pounce; Flame Burst — cornered; Burning Trail — short embers during dash.
- **Behavior / counterplay:** Hunts small prey, avoids larger threats, stalks/investigates, brighter when threatened, sudden bursts discourage pursuit, disengage; Alex affinity, friendly harmless sparks as it wags.
- **Animation estimates:** Searing Bite (5), Ember Pounce (6), Flame Burst preparation (4), Flame Burst posture (4), Defensive dash (6). **Row sum: 25.**
- **Art, modular rendering and reuse:** Fox atlas, luminous coat variants, procedural ember particles, tail flame overlay, variable emissive and optional light; common Burning/fire FX, no dedicated elemental atlas.

#### Frostfang (`frostfang`)

- **Identity / role:** Cold-affiliated feline ambusher, pale fur/subtle crystal fangs/freezing breath, northern/glacial terrain.
- **Attacks / abilities:** Freezing Bite — Chill; Frost Rake; Glacial Pounce — local frost burst; Icy Breath — cone; Frozen Footfall — temporary frost patches.
- **Behavior / counterplay:** Snow/cover stalk, pounce/bite, reposition, frost slows pursuit, relatively cold-resistant/fire-vulnerable, retreat injured.
- **Animation estimates:** Freezing Bite (6), Frost Rake (6), Glacial Pounce (8), Icy Breath preparation (4), Icy Breath posture (6), Frost-empowered movement (6). **Row sum: 36.**
- **Art, modular rendering and reuse:** Mountain Lion body, pale fur/crystals, procedural vapor, claw/fang frost and footprint decals, shared cold cones/projectiles/Chill for mages, drakes, weapons, hazards. Subtle until combat.

#### Stoneback (`stoneback`)

- **Identity / role:** Armored earth-affiliated charging quadruped, heavy tusks/neck/rock plates, mineral regions.
- **Attacks / abilities:** Stone Gore; Crushing Charge — knockback; Seismic Stomp; Armored Sweep; Stone Brace — frontal defense.
- **Behavior / counterplay:** Peaceful forage, territorial defense, face foes with armored front, committed charge, substantial stagger resistance, vulnerable flanks/underside, long recovery. Directional armor rather than oversized HP.
- **Animation estimates:** Idle (4), Foraging (6), Heavy walk (8), Charge preparation (6), Crushing Charge (8), Charge recovery (6), Stone Gore (6), Seismic Stomp (8), Armored Sweep (6), Stone Brace (4), Hurt (3), Stagger (4), Collapse (8). **Row sum: 77.**
- **Art, modular rendering and reuse:** Heavy quadruped, articulated mineral armor/tusks/protrusions, procedural cracks/dust, earth elemental fragments/shockwaves, distinct armored and exposed regions.

#### Giant Spider (`giant_spider`)

- **Identity / role:** Venomous oversized but coherent arachnid, caves/forest/ruins.
- **Attacks / abilities:** Venomous Bite; Lunging Strike; Leg Rake; Web Shot — slow/short restraint; Web Trap — persistent slowing patch.
- **Behavior / counterplay:** Wait near webs/cover, reacts to disturbance, restrict mobile prey then lunge, retreat to lair, loose coordination, withdraw injured.
- **Animation estimates:** Chelicerae idle (4), Fang deployment (4), Venomous Bite (6), Threat display (4), Web secretion (6), Abdomen contraction (4), Hurt reaction (3), Collapse (6). **Row sum: 37.**
- **Art, modular rendering and reuse:** No full-body movement atlas: separate cephalothorax/abdomen, eight articulated legs with shared upper/lower sprites, fangs/eyes/markings, procedural gait/placement/lowering/lunge. One logical enemy unless authored limb target. Reuse scorpion/mech spider/Beyond Crawlers/Many-Limbed with distinct motion styles, webs/adhesive terrain/restraints.

#### Giant Scorpion (`giant_scorpion`)

- **Identity / role:** Armored desert/cave arachnid with pincers and venom tail.
- **Attacks / abilities:** Pincer Strike; Double Pincer Sweep; Crushing Grip — restraint; Venom Sting — Poison; Defensive Tail Sweep; Grasp and Sting — interruptible follow-up.
- **Behavior / counterplay:** Cover/burrow, armored front raised pincers, raised/retracted tail tell, restrain before sting, vulnerable flanks, retreat injured.
- **Animation estimates:** Pincer opening (4), Pincer closing (4), Pincer impact (3), Grasping transition (4), Stinger preparation (4), Stinger impact (4), Threat stance (4), Hurt reaction (3), Collapse (6). **Row sum: 36.**
- **Art, modular rendering and reuse:** Eight articulated Spider legs, independent pincers, Constrictor segmented tail curves/extension/rotation, modular exoskeleton/stinger/venom, existing restraint/Poison/impact. Crustacean/mechanical manipulators and Manticore/venom Wyvern tails.

#### Razorwing (`razorwing`)

- **Identity / role:** Agile predatory bird, magically hardened feathers, cliffs/highland.
- **Attacks / abilities:** Diving Strike; Talon Rake — flyby; Razorfeather Volley — spread; Wing Buffet — gust; Hooked Beak — grounded.
- **Behavior / counterplay:** Circle, altitude/wing posture tell, attack passes and reposition, projectiles at range, periodically ground/low flight for melee, retreat wounded, possible guardian.
- **Animation estimates:** Perched idle (4), Ground movement (6), Takeoff (6), Flight loop (8), Gliding (3), Banking (4), Diving Strike (8), Talon Rake (6), Razorfeather Volley (6), Wing Buffet (6), Hooked Beak (5), Landing (6), Hurt (3), Falling or collapse (8). **Row sum: 79.**
- **Art, modular rendering and reuse:** Articulated feathered wings/head/talons/plumage, procedural flight/banking/altitude and ground shadow, feather projectiles, Sylph gusts. Altitude as combat state, no full 3D air combat. Griffon/Hippogryph/Phoenix foundation.


### Greater magickal beasts and draconic family

#### Griffon (`griffon`)

- **Identity / role:** Powerful aerial feline-avian predator and trained mount, mountains/highlands.
- **Attacks / abilities:** Diving Assault; Talon Pounce; Rending Talons; Wing Buffet — gust; Raking Flyby; Crushing Beak.
- **Behavior / counterplay:** Circles territory, aerial/ground attacks, perches/nests, defend offspring, retreat into air, trainable; substantial grounded windows for melee.
- **Animation estimates:** Grounded combat idle (4), Feline gallop (8), Wing-assisted takeoff (8), Diving Assault (8), Talon Pounce (8), Rending Talons (8), Wing Buffet (6), Raking Flyby (6), Crushing Beak (5), Heavy landing (8), Stagger (4), Collapse (8). **Row sum: 81.**
- **Art, modular rendering and reuse:** Feline torso/hindquarters/tail, avian head/foretalons, Razorwing wings/plumage, coat, saddles/barding/rider anchors and wind/dust. Strategy air cavalry.

#### Hippogryph (`hippogryph`)

- **Identity / role:** Agile aerial equine-avian beast/mount, faster/lighter than Griffon.
- **Attacks / abilities:** Swooping Talons; Bounding Strike; Powerful Kick; Wing Buffet; Hooked Beak.
- **Behavior / counterplay:** Repeated quick passes/air repositions, avoid prolonged ground, less stagger resistance, domesticated/trained, retreat frightened/wounded, riders command, wild not automatically hostile.
- **Animation estimates:** Grounded idle (4), Wing-assisted gallop (8), Rapid takeoff (6), Swooping Talons (8), Bounding Strike (6), Powerful Kick (6), Aerial evasion (4), Landing (6), Collapse (8). **Row sum: 56.**
- **Art, modular rendering and reuse:** Horse hindquarters, Griffon avian foreparts/Razorwing articulated feather wings, compatible wing buffet/beak, plumage/coat and light barding/rider anchors. Strategy scout/aerial cavalry.

#### Manticore (`manticore`)

- **Identity / role:** Feline hybrid predator with scorpion tail and optional wings/innate affinity.
- **Attacks / abilities:** Rending Claws; Predatory Pounce; Venom Sting; Tail Sweep; Venomous Quills — tail projectiles; Innate Magick Bolt.
- **Behavior / counterplay:** Alternate melee and ranged, independent tail facing, favorable position, tail tells, recovery reposition, territorial/retreat, optional short aerial movement. Overlapping claw/tail combos leave readable evasion gaps.
- **Animation estimates:** Heavy feline idle (4), Rending Claws (8), Predatory Pounce (8), Venomous Quill preparation (4), Quill release (4), Innate casting posture (6), Threatening roar (6), Heavy stagger (4), Collapse (8). **Row sum: 52.**
- **Art, modular rendering and reuse:** Mountain Lion feline, head/mane variation, Scorpion tail/stinger/projectile emitters, optional articulated membrane wings; shared Poison/elemental projectiles. Tail procedural.

#### Basilisk (`basilisk`)

- **Identity / role:** Heavy reptilian predator, petrifying gaze, ruins/caverns.
- **Attacks / abilities:** Petrifying Gaze — progressive directional buildup; Crushing Bite; Tail Sweep; Reptilian Lunge; Defensive Roar — possible Fear.
- **Behavior / counterplay:** Facing target, luminous eyes/stationary tell, pursue slowed prey, tail sweep nearby, armored scales, recovery after sustained gaze. Initial slow → advanced slow → temporary immobilization; break exposure/LOS stops buildup, configurable duration/recovery through existing status system.
- **Animation estimates:** Raised combat idle (4), Heavy reptilian walk (8), Petrifying Gaze preparation (6), Gaze channel loop (4), Gaze recovery (4), Crushing Bite (6), Reptilian Lunge (8), Defensive Roar (6), Stagger (4), Collapse (8). **Row sum: 58.**
- **Art, modular rendering and reuse:** Crocodile body/jaw/tail, scales/horns/crests, procedural gaze field, progressive stone overlay/desaturation/texture and restricted animation on existing targets, cracks/crumbles on recovery. No petrified atlas per character; reuse Cockatrice/spells/statues/puzzles.

#### Cockatrice (`cockatrice`)

- **Identity / role:** Agile smaller avian/reptilian beast, minor petrification, hills/ruins/forest.
- **Attacks / abilities:** Piercing Peck; Leaping Rake; Petrifying Glare — short buildup; Tail Lash; Defensive Flutter.
- **Behavior / counterplay:** Quick reposition, physical attacks and brief glances, exploit slows, retreat, small groups, nest territory. Weaker repeated exposure rather than Basilisk sustained gaze.
- **Animation estimates:** Aggressive idle (4), Rapid running (6), Piercing Peck (5), Leaping Rake (8), Petrifying Glare preparation (4), Glare posture (4), Defensive Flutter (6), Hurt (3), Collapse (6). **Row sum: 46.**
- **Art, modular rendering and reuse:** Chicken/Razorwing body, articulated reptilian tail, heads/crests/feathers/scales/wings, shared petrification and talon/beak/feather FX.

#### Chimera (`chimera`)

- **Identity / role:** Coherent multiheaded magical hybrid; typical lion body/goat head/serpent tail, variants possible.
- **Attacks / abilities:** Leonine Maul; Horned Gore; Serpent Strike — Poison option; Elemental Breath — designated head; Combined Assault; Crushing Pounce.
- **Behavior / counterplay:** Separate attack sources/positions/tells, choose appropriate head, overlaps with deliberate openings; durable but committed movement vulnerable. One logical enemy with scheduled independent heads, not separate AI entities.
- **Animation estimates:** Heavy hybrid idle (4), Hybrid locomotion (8), Leonine Maul (8), Horned Gore (6), Crushing Pounce (8), Combined Assault coordination (6), Heavy stagger (4), Collapse (10). **Row sum: 54.**
- **Art, modular rendering and reuse:** Mountain Lion/Manticore torso, goat and herbivore heads, Constrictor/Viper tail, articulated neck/head, optional wings, shared breath/venom. Coherent procedural assembly vs impossible Beyond.

#### Troll (`troll`)

- **Identity / role:** Heavy magical humanoid, intelligent/temperament variable, regeneration, forest/mountain/caves.
- **Attacks / abilities:** Crushing Blow; Sweeping Smash; Ground Slam; Grapple; Improvised Weapon — club/log; Boulder Throw — designated prop; Regeneration — limited.
- **Behavior / counterplay:** Threaten before attack, broad reach, high stagger resistance, long recovery, may withdraw to recover, communicate/negotiate/coexist. Configurable regen, no unlimited healing or mandatory elemental counter.
- **Animation estimates:** Idle (6), Heavy walk (8), Crushing Blow (8), Sweeping Smash (8), Ground Slam (8), Grapple (6), Restraint loop (4), Release (4), Two-handed club swing (8), Boulder Throw (8), Threatening gesture (6), Hurt (4), Stagger (4), Collapse (8). **Row sum: 90.**
- **Art, modular rendering and reuse:** Ravager/Abomination motion adapted naturally, heads/hair/skin/proportion, separate weapons/clothing/armor/ornaments, regen overlay, shockwave/dust/thrown trajectories.

#### Hydra (`hydra`)

- **Identity / role:** Heavy multiheaded reptile, serpentine necks, water/wilderness, regeneration.
- **Attacks / abilities:** Serpentine Bite; Alternating Strikes; Converging Assault — staggered; Sweeping Necks; Tail Sweep; Venomous Spit optional; Regeneration — bounded tissue/head regrowth in appropriate encounter.
- **Behavior / counterplay:** Independent head positions/cues/targets, alternating strikes, slow heavy body, retreat water. Head destruction encounter-specific, bounded regrowth; one logical enemy with multiple attack origins.
- **Animation estimates:** Torso idle (4), Heavy locomotion (8), Head threat display (4), Jaw strike (6), Head recoil (4), Head defeat (6), Neck regeneration (6), Torso stagger (4), Body collapse (8). **Row sum: 50.**
- **Art, modular rendering and reuse:** Reptilian torso/limbs, configurable neck anchors, articulated serpentine necks/heads/crests/jaws, procedural curvature/reach/recovery, layers for overlap. Reuse Chimera, dragons, Sea Serpent, Beyond appendages with motion distinction.

#### Lesser Drake (`lesser_drake`)

- **Identity / role:** Smaller normally wingless draconic predator, simple innate affinity.
- **Attacks / abilities:** Crushing Bite; Raking Claws; Tail Sweep; Bounding Lunge; Lesser Breath — short affinity burst.
- **Behavior / counterplay:** Stalk/pursue, territory/nests, mostly physical with occasional breath, energy around jaws tell, reposition, retreat, some trainable.
- **Animation estimates:** Idle (6), Walk (8), Run (8), Crushing Bite (6), Raking Claws (8), Bounding Lunge (8), Breath preparation (4), Breath channel loop (4), Breath recovery (4), Threatening roar (6), Hurt (3), Stagger (4), Collapse (8). **Row sum: 77.**
- **Art, modular rendering and reuse:** Reptilian torso/limbs/articulated tail, heads/horns/crests/scales, jaws/claws, mouth/body FX anchors, optional tack; procedural tail and elemental breath. Common draconic component library.

#### Greater Drake (`greater_drake`)

- **Identity / role:** Heavy draconic assault beast, developed elemental power, possible mount.
- **Attacks / abilities:** Devastating Bite; Draconic Cleave; Crushing Charge; Tail Slam; Greater Breath — sustained cone/beam; Elemental Eruption; Ground Tremor.
- **Behavior / counterplay:** Alternate heavy physical/elemental area denial, mass/stagger resistance, posture/energy tell, long recovery, territory/offspring/handlers, retreat possible.
- **Animation estimates:** Heavy combat idle (6), Heavy walk (8), Devastating Bite (8), Draconic Cleave (8), Crushing Charge (8), Greater Breath preparation (6), Breath channel loop (6), Breath recovery (6), Elemental Eruption posture (6), Ground Tremor (8), Heavy stagger (6), Collapse (10). **Row sum: 86.**
- **Art, modular rendering and reuse:** Lesser Drake structures scaled for mass, armor/horns/crests, energy under scales, procedural breath/beam/tail, particles/light, heavy saddles/barding. Element variants change FX/config not atlas.

#### Wyvern (`wyvern`)

- **Identity / role:** Two hindlegs, membrane wings and long tail, aerial draconic predator/trained war mount.
- **Attacks / abilities:** Diving Assault; Aerial Talon Strike; Draconic Bite; Wing Sweep; Tail Sting — optional venom; Strafing Breath — committed flight path; Tail Sweep.
- **Behavior / counterplay:** Air circle, dive/strafing/ground, designated perch, banking/altitude tell, escape air, periodic grounded melee, domestication.
- **Animation estimates:** Perched idle (4), Grounded movement (8), Takeoff (8), Flight loop (8), Gliding (3), Banking (5), Diving Assault (8), Aerial Talon Strike (6), Draconic Bite (6), Wing Sweep (6), Breath posture (6), Landing (8), Damaged flight (6), Falling and collapse (10). **Row sum: 92.**
- **Art, modular rendering and reuse:** Draconic head/scales, independent membrane wings, venom/nonvenom tail via reptile/scorpion articulation, rider/saddle, procedural altitude/bank/shadow, elemental breath/poison/wind. Wing library for Dragons/demons.

#### Dragon (`dragon`)

- **Identity / role:** Major intelligent magical entity, NPC/boss; individual ancestry/affinity/history/personality.
- **Attacks / abilities:** Configurable pool: Draconic Maw; Rending Talons; Tail Cataclysm; Wing Tempest; Dragon's Breath; Aerial Bombardment — designated zones; Elemental Dominion; Draconic Spellcasting; Signature Ability.
- **Behavior / counterplay:** Individual intelligence/communication/relationships, guardian/ally/mount/ruler/adversary, tactics per magic, ground/air as appropriate, readable tells, may retreat/surrender/negotiate; not generic larger drake.
- **Animation estimates:** Majestic idle (6), Heavy grounded movement (8), Draconic Maw (8), Rending Talons (8), Wing Tempest (8), Greater takeoff (10), Heavy flight loop (8), Heavy landing (10), Breath preparation (8), Breath channel loop (6), Breath recovery (6), Draconic casting gesture (8), Communicative head gestures (6), Heavy stagger (6), Collapse (12). **Row sum: 118.**
- **Art, modular rendering and reuse:** Compatible Drake/Wyvern parts, individual head/horns/crests/proportion, articulate neck/tail/wing, scales/armor, procedural breath/flight/secondary motion, individual FX and optional ceremonial gear/riders/barding. Bespoke poses when required.


### Aquatic magickal beasts

#### Kelpie (`kelpie`)

- **Identity / role:** Aquatic deceptive equine, apparently ordinary attractive horse, lakes/rivers/marshes. Exact native vs connected-realm classification remains open.
- **Attacks / abilities:** Shoreline Lunge; Crushing Kick; Watery Grasp — brief restraint; Undertow — bounded pull toward shallow water; Water Arc; Submerge.
- **Behavior / counterplay:** Concealed in water, potentially harmless disguise then hostile, shoreline preference, movement control, retreat water, territorial/deceptive/peaceful by individual. Counterplay, no forced drowning/full underwater combat.
- **Animation estimates:** Aquatic idle (4), Submerged movement (6), Shoreline emergence (8), Shoreline Lunge (8), Watery Grasp posture (6), Water Arc casting (6), Submergence (6), Defeat (8). **Row sum: 52.**
- **Art, modular rendering and reuse:** Horse atlas, waterlogged mane/tail, partial submersion masks, procedural ripples/wakes, Undine ribbons/waves, water restraints/wet sheen; ordinary appearance with gradual reveal.

#### Marsh Lurker (`marsh_lurker`)

- **Identity / role:** Low amphibious camouflage predator, swamps/bogs/reeds.
- **Attacks / abilities:** Sudden Emergence; Grasping Jaws — restraint; Muddy Sweep; Mire Discharge — slow; Concealing Vapor — ordinary natural/elemental vapor, not eldritch Mist.
- **Behavior / counterplay:** Conceal in water/mud/reeds, stalk, ripple/vegetation tell, isolated ambush, retreat cover, less dangerous on dry open terrain.
- **Animation estimates:** Concealed idle (4), Crawling movement (8), Sudden Emergence (8), Grasping Jaws (6), Restraint loop (4), Release (4), Muddy Sweep (6), Mire Discharge (6), Retreat into water (6), Hurt (3), Collapse (6). **Row sum: 61.**
- **Art, modular rendering and reuse:** Crocodile compatible movement/submersion, amphibious components, mottled skin/fins/growths, mud/vegetation overlays, existing splash/ripple/vapor, mud projectiles and slow decals.

#### Electric Eel (`electric_eel`)

- **Identity / role:** Large serpentine electrical fish, water hazard.
- **Attacks / abilities:** Electric Bite; Localized Discharge; Conductive Pulse — designated water region; Shoreline Lunge.
- **Behavior / counterplay:** Primarily submerged patrol, sparks/luminous markings tell, discharge when threatened, occasional shoreline lunge, retreat deeper. Defined conductive water regions rather than fluid/conductivity simulation.
- **Animation estimates:** Head idle (4), Electric Bite (5), Discharge preparation (4), Shoreline Lunge (6), Hurt reaction (3), Defeat (5). **Row sum: 27.**
- **Art, modular rendering and reuse:** Articulated head/tapering body/fin/marking, procedural swim/discharge/submersion, reusable Thunderstag lightning, ripple/wake/light. Conductive regions for spells, machines, puzzles.

#### Sea Serpent (`sea_serpent`)

- **Identity / role:** Large aquatic predator/boss, oceans/deep lakes/coasts/ship encounters.
- **Attacks / abilities:** Surface Ambush — designated area; Crushing Bite; Serpentine Sweep — exposed portion; Tail Slam; Tidal Surge — wave; Elemental Breath optional; Submerge.
- **Behavior / counterplay:** Circles underneath, shadows/ripples/displacement tell, exposes different portions, direct/wave attacks, mass and recovery, disposition varies. Ship attacks target designated deck sections not full naval physics/destruction.
- **Animation estimates:** Head idle (6), Jaw preparation (4), Crushing Bite (8), Head emergence (8), Threatening roar (6), Elemental Breath posture (6), Head recoil (4), Defeat and sinking (8). **Row sum: 50.**
- **Art, modular rendering and reuse:** Large draconic/serpentine head, articulated body/neck/tail/fins, water clipping/partial submersion, waves/wakes/underwater silhouette, shared breath/impact, render only visible sections; Blue Rose cinematic reuse.


### Ancient and unusual creatures

#### Treant (`treant`)

- **Identity / role:** Intelligent tree-like woodland guardian, old-growth/sacred grove.
- **Attacks / abilities:** Branch Sweep; Timber Slam; Root Grasp — restraint; Uprooting Charge — slow; Rooted Defense — brace; Regrowth — conditional.
- **Behavior / counterplay:** Dormancy like ordinary tree, awakens if disturbed, roots restrict then strike, slow broad reach, can communicate/negotiate/protect, conditional fire vulnerability.
- **Animation estimates:** Dormant tree pose (1), Awakening (8), Heavy locomotion (8), Branch Sweep (6), Timber Slam (8), Rooted Defense transition (6), Bark fracture or hurt (4), Collapse (8). **Row sum: 49.**
- **Art, modular rendering and reuse:** Scenery trunks/branches/roots interchangeable; articulated limbs, seasonal foliage/bark/growths, procedural root extension and leaf sway, wood splinter/dust; animated vegetation/nature magick/forest guardians.

#### Myconid (`myconid`)

- **Identity / role:** Fungal guardian, intelligent individual or mobile colony extension; possible peaceful settlement/quest.
- **Attacks / abilities:** Fungal Strike; Spore Burst — Poison; Sedative Spores — slow/weaken; Mycelial Grasp — restraint; Colony Defense — nearby designated growths release spores.
- **Behavior / counterplay:** Peaceful unless provoked, protect colony, area control, slow near growths, potential magical/chemical communication, cease hostility on threat withdrawal.
- **Animation estimates:** Idle (6), Walk (6), Fungal Strike (6), Spore preparation (4), Spore release (6), Communicative gesture (4), Hurt (3), Collapse (6). **Row sum: 41.**
- **Art, modular rendering and reuse:** Modular caps/stalks/growths, proportions/luminescence, procedural spores, articulated mycelium, scenery and Poison FX, potion/environment/hazards. Strange but natural not Beyond.

#### Crystal Crawler (`crystal_crawler`)

- **Identity / role:** Armored mineral-associated low-slung organism, crystalline shell, caves/elemental sites.
- **Attacks / abilities:** Crystal Ram; Shard Volley; Crystal Growth — shell reinforcement; Resonant Pulse — minor element; Defensive Shatter — shed outer crystals.
- **Behavior / counterplay:** Slow wander mineral deposits, defensive not predator, retract vulnerable appendages, luminous tell, withdraw as shell damaged, regrow outside combat.
- **Animation estimates:** Idle (4), Ram preparation (4), Crystal Ram (6), Defensive retraction (4), Crystal Growth (6), Resonant Pulse (6), Shell fracture (4), Collapse (6). **Row sum: 40.**
- **Art, modular rendering and reuse:** Arthropod gait, articulated legs/body, interchangeable crystals, procedural growth scaling/layers and luminescence, shatter/mineral projectile, cavern scenery/reactors/barriers/equipment/earth spells.

#### Phoenix (`phoenix`)

- **Identity / role:** Rare majestic intelligent fire-affiliated guardian, generally benevolent/indifferent, hostility exceptional.
- **Attacks / abilities:** Blazing Dive; Solar Wings — radiant flame wave; Ember Volley — burning feather projectiles; Purifying Flame — designated debuff cleanse; Restorative Radiance — allied healing; Rebirth — authored/bounded not endless.
- **Behavior / counterplay:** Air/elevated perch, avoid unnecessary conflict, guide/protect, powerful displays against threat, alternate aerial and radiant area effects, ally/guardian/knowledge.
- **Animation estimates:** Majestic perched idle (6), Blazing Dive (8), Solar Wings (8), Ember Volley (6), Restorative posture (6), Dissolution into ashes (8), Rebirth (10). **Row sum: 52.**
- **Art, modular rendering and reuse:** Razorwing feather components, independent wings/long tail feathers, procedural independent flames/light, reused feather/fire FX, procedural healing beams, ash dispersal/reassembly; no baked flame on every frame.


### Imperial mages and Church of the Chain

#### Pyromancer (`pyromancer`)

- **Identity / role:** Offensive conventional Imperial fire caster/area denial.
- **Attacks / abilities:** Firebolt; Fireball — impact blast; Flame Jet — sustained cone; Scorching Ground — burning area; Flame Repulsion — knockback; Burning Armament — allied weapon fire.
- **Behavior / counterplay:** Behind infantry, clustered targets, burning ground controls approach, reposition away from melee, interrupt channels, orange seals/gathering flames tell.
- **Animation estimates:** Projectile casting (6), Area casting (8), Sustained casting (6), Defensive casting (4), Weapon enchantment gesture (4). **Row sum: 28.**
- **Art, modular rendering and reuse:** No unique body/fire atlas: existing humanoid mage, Salamander/Emberfox fire, drake breath, procedural cones/beams/seals, Burning decals; shared conventional/environment/strategy library.

#### Cryomancer (`cryomancer`)

- **Identity / role:** Cold controller, movement restriction/defensive terrain.
- **Attacks / abilities:** Frostbolt — Chill; Frost Lance — piercing ice spear damages along path; Ice Barrier; Frozen Ground — slow; Freezing Burst — radial; Frost Armament.
- **Behavior / counterplay:** Slow approaching melee, barriers protect allies/self, Frost Lance clusters/advance, withdraw behind formation, spearmen/ranged pairing, frost/vapor/geometric seal tell.
- **Animation estimates:** Frost Lance casting (6), Barrier formation gesture (6), Sustained freezing gesture (6). **Row sum: 18.**
- **Art, modular rendering and reuse:** Pyromancer conventional casting, Frostfang vapor/particles, Chill, procedural ice growth/shatter, Crystal Crawler components, terrain decals, projectile trails, modular barrier formations.

#### Storm Mage (`storm_mage`)

- **Identity / role:** Mobile wind/lightning caster and disruption.
- **Attacks / abilities:** Lightning Bolt; Chain Lightning — limited nearby targets; Wind Gust — knockback; Storm Dash — wind reposition; Lightning Channel — interruptible; Tempest — localized wind/intermittent electricity.
- **Behavior / counterplay:** Reposition, disperse melee, chains vs clusters, use designated conductive water, stationary powerful channels, static/swirl tell.
- **Animation estimates:** Storm Dash posture (4), Lightning Channel preparation (6), Sustained lightning casting (6), Tempest invocation (8). **Row sum: 24.**
- **Art, modular rendering and reuse:** Conventional casting, Thunderstag/Eel lightning arcs, Sylph gusts/blades/particles, Sophetia procedural beam infrastructure, conductive regions, dynamic illumination, existing knockback/electric effects. Multiple connected target origins; Tulio/environment/aerial creatures reuse.

#### Geomancer (`geomancer`)

- **Identity / role:** Earth/stone defensive terrain control.
- **Attacks / abilities:** Stone Shard; Earth Spike — designated ground; Stone Barrier — temporary; Tremor — stagger; Stone Armor — ally/self; Boulder — committed trajectory.
- **Behavior / counterplay:** Separate foes and guard formation, reinforce vulnerable allies, ground eruptions beneath stationary/advancing foes, defensive, cracks/debris/vibration tell, interrupt major spells; temporary defined obstacles not full dynamic geometry.
- **Animation estimates:** Ground-directed casting (6), Barrier raising gesture (8), Armor formation gesture (6), Heavy projectile casting (6). **Row sum: 26.**
- **Art, modular rendering and reuse:** Gnome articulated stone, Stoneback plates, Crystal Crawler minerals, procedural cracks/debris, modular barriers/spikes, shockwaves/dust, layered armor; construction/fortifications and cave-ins reuse.

#### Ward Mage (`ward_mage`)

- **Identity / role:** Defensive support protection of allies/formations.
- **Attacks / abilities:** Protective Ward — individual; Formation Ward — group; Arcane Barrier — intercept appropriate attacks/projectiles; Reinforcement — defense; Personal Ward; Repulsion Pulse; Arcane Bolt.
- **Behavior / counterplay:** Behind formation; priority injured/key allies, maintain coverage, ranged defense, retreat if line collapses, interrupt concentration. Visible protective links show beneficiaries.
- **Animation estimates:** Ward activation gesture (6), Sustained warding (6), Formation Ward gesture (8), Emergency defensive casting (4), Concentration break (4). **Row sum: 28.**
- **Art, modular rendering and reuse:** Procedural geometric shields/domes/auras/links, impact ripple/fracture/runes; shared protective FX across conventional magic, spirits, equipment.

#### Battle Mage (`battle_mage`)

- **Identity / role:** Caster-first trained martial combatant vs martial-first Spellblade.
- **Attacks / abilities:** Martial Strike — equipped weapon; Empowered Strike — element; Elemental Projectile; Elemental Burst — close; Combat Ward; Tactical Spell — specialization (e.g. Ice Barrier/Wind Gust).
- **Behavior / counterplay:** Alternate casting and capable physical attacks, soldier coordination, ward before danger, withdraw to cast when able, block/evade, specialized tactics; better self defense than support.
- **Animation estimates:** Armed casting stance (4), Weapon-assisted casting (6), Empowered Strike (8), Defensive spellcasting (6), Martial-to-casting transition (4). **Row sum: 28.**
- **Art, modular rendering and reuse:** Infantry/mage poses, weapons/robes/light armor variants, existing elemental enchants/wards/seals, independent hand/weapon FX. Configure discipline rather than unique atlas.

#### Chainer Acolyte (`chainer_acolyte`)

- **Identity / role:** Lesser Church support caster, protective collective Chain and limited suppression; peaceful clergy/healers/community figures possible.
- **Attacks / abilities:** Chain Ward — appropriate eldritch protection; Lesser Reinforcement — small area; Chain Touch — close, particularly effective on manifestations; Suppressing Invocation — briefly weakens Arts; Collective Prayer — supports coordinated invocations.
- **Behavior / counterplay:** Behind experienced Chainers/martial allies, protect vs eldritch, maintain small reinforced areas, coordinate, interrupt sustained effects, limited offense. Preserve conventional options, timed restrictions, existing gates.
- **Animation estimates:** Prayer stance (4), Chain invocation (6), Sustained prayer (6), Protective gesture (4), Collective invocation (6), Interrupted invocation (4). **Row sum: 30.**
- **Art, modular rendering and reuse:** Procedural luminous interlocking chains, reinforced-area boundaries, protective fields, links between participants, distortion suppression in defined area. Ordered reality reinforcement distinct from ordinary spectral chains; support Veraken without revealing later abilities prematurely.

#### Chain Knight (`chain_knight`)

- **Identity / role:** Elite anti-Beyond martial specialist in consecrated armor, proposed sword/shield. Church affiliation not inherently hostile.
- **Attacks / abilities:** Sword Slash; Knight's Combination; Shield Bash; Riposte; Consecrated Strike — heavy Chain-infused hit particularly effective against warlocks/manifestations; Binding Strike — eligible target briefly Bound (weaker Arts); Chain Reinforcement — temporary eldritch defense.
- **Behavior / counterplay:** Guarded advance, alternate martial/Chain strikes, protect acolytes, prioritize hostile warlocks/horrors, coordinate infantry; flank, guard break, displacement, physical attacks/objects, conventional elemental options. No large suppression field (Inquisitor's role).
- **Animation estimates:** Weapon consecration (6), Consecrated Strike (6), Binding Strike (6), Chain Reinforcement (5), Interrupted invocation (4). **Row sum: 27.**
- **Art, modular rendering and reuse:** Knight foundation; separate gold luminous links on armor/weapons and target binding. Reuse registered veraken_chain_fx links/projectile/lash/binding_loop/shield_ring/fragments as appropriate; existing Bound status. Ordinary knight art remains code placeholder; no exact-ID Chain Knight. Later-book library; no new Book One placement.

#### Inquisitor (`inquisitor`)

- **Identity / role:** Anti-Art controller/containment specialist; ordinary physical combat remains viable.
- **Attacks / abilities:** Mace Strike; Chain Lash — ranged stagger; Chain Binding — brief immobilization; Chain Ward — temporary local suppression; Consecrated Strike; Disrupt Manifestation — targeted weakening (generic addition).
- **Behavior / counterplay:** Establish wards, fight inside, lash near boundaries, bind for allies, coordinate Chain Knights, retreat/recast on expiry; interrupt, lure out, evade binding; physical projectiles launched telekinetically from outside cross ward normally. No total arena suppression.
- **Animation estimates:** Armed caster idle (4), Mace Strike (6), Chain Lash (6), Binding invocation (6), Ward invocation (8), Sustained invocation (6), Consecrated Strike (8), Interrupted invocation (4), Disruption gesture (6), Kneel/surrender (4). **Row sum: 58.**
- **Art, modular rendering and reuse:** Reuse Veraken Chain FX, acolyte gestures, mace/heavy humanoid, procedural boundaries/links/target wrap. Existing related chainer_inquisitor uses ward_keeper and has mandatory authored sparing; generic variant cannot override Geralt Manor outcomes. No dedicated exact-ID art.

#### High Chainer (`high_chainer`)

- **Identity / role:** Elite collective Chain practitioner; substantial defensive/containment area, individually authored; not a conventional elemental mage.
- **Attacks / abilities:** Greater Chain Lash; Greater Binding; Sanctuary — reinforced area weakens Arts, protects from Beyond; Chain Barrier; Sever Manifestation — destabilizes manifested body, not underlying entity; Reinforcing Prayer; Collective Invocation — participatory larger/stronger area.
- **Behavior / counterplay:** Behind defenders, establish zones, prioritize dangerous manifestations, strengthen allies, coordinate acolytes, withdraw under physical pressure. Interrupt sustained invocation or participants, separate group, leave area, use physical/elemental attacks, recovery; no permanent arena-wide denial.
- **Animation estimates:** Composed idle (4), Greater Chain Lash (8), Greater Binding (8), Sanctuary (10), Sustained invocation (6), Chain Barrier (6), Sever Manifestation (8), Reinforcing Prayer (6), Collective Invocation (8), Interrupted invocation (4). **Row sum: 68.**
- **Art, modular rendering and reuse:** Caster poses, repeated articulated gold links, interlocking rings, visible participant links, pulses, procedural stabilization of distortion (reality stitched back together). Potential Veraken infrastructure, not early grants. No exact-ID runtime; later-book only.

### Haven civilian and domestic security

#### Inspection Drone (`inspection_drone`)

- **Identity / role:** Basic hovering civilian inspection machine; tutorial combatant; often harmless.
- **Attacks / abilities:** Collision Charge — eye flare/shake then straight committed charge; Mechanical Stall — altitude loss and punish window.
- **Behavior / counterplay:** Normal patrol/scan equipment, avoid pedestrians; hostile hover/tell/charge/stall loop, reposition; dodge perpendicular, stagger outside protected charge, obstacles where supported. Preserve Level 1 legacy implementation.
- **Animation estimates:** Existing atlas: Hover (6), Windup (3), Attack (3), Hurt (3), Fall/destruction (3). **Row sum: 18.**
- **Art, modular rendering and reuse:** 18 registered density-4 frames in drone_illustrated; ambient haven_constructs scan/idle; procedural altitude/optic flicker/sparks, scan beams, warning lights, damage overlays. Runtime alias construct_drone. No new board.

#### Inspection Drone Swarm (`inspection_drone_swarm`)

- **Identity / role:** Group encounter preset, not separate species or chassis.
- **Attacks / abilities:** Collision Charge inherited; Sequential Charges and Converging Charges are group coordination patterns, not new individual attacks.
- **Behavior / counterplay:** Distribute/space around target, schedule windups, avoid routine all-at-once charges, reposition during recovery, independent survivors; dodge gaps, isolate, area attacks, cover where supported.
- **Animation estimates:** No additional frames; inherit 18-frame drone atlas.
- **Art, modular rendering and reuse:** construct_drone_swarm uses drone_charger and ordinary art at 75% scale; current size/draft values not universal. Optional group scheduler polish. No new board.

#### Maintenance Construct (`maintenance_construct`)

- **Identity / role:** Civilian industrial worker; reinforced interchangeable tool arms; contextual hostility.
- **Attacks / abilities:** Tool Swing; Overhead Slam; Mechanical Shove. No dedicated offensive weaponry.
- **Behavior / counterplay:** Work/inspect/repair, carry tools, ignore pedestrians; hostile direct approach, exaggerated rigid tell, commit, long recalibration; flank, range/disruption, disable or restore where authored.
- **Animation estimates:** Walk (6), Tool Swing (6), Overhead Slam (6), Mechanical Shove (4), Hurt/malfunction (3), Shutdown (5). **Row sum: 30.**
- **Art, modular rendering and reuse:** Existing haven_constructs idle/hold_wrench/repair/recover; runtime heavy_striker, disabled sweep currently; swing/shove extensions. Attach wrench/drill/cutter/gripper where compatible; shared mechanical FX. Combat poses only when encounter requires.

#### Loader (`loader`)

- **Identity / role:** Heavy civilian cargo hauler with hydraulic arms/reinforced chassis.
- **Attacks / abilities:** Hydraulic Punch; Overhead Slam; Sweeping Arm; Hydraulic Grab — finite restraint; Cargo Toss — optional designated movable prop only.
- **Behavior / counterplay:** Lift/carry/stack, station work; hostile slow direct advance, brace/heavy hits/grab, hydraulic recovery; flank/dodge/escape, disruption, mobility. No universal prop physics.
- **Animation estimates:** Walk (6), Lift/carry (6), Hydraulic Punch (6), Overhead Slam (8), Sweeping Arm (6), Grab/release (8), Cargo Toss (6), Stagger (3), Shutdown (5). **Row sum: 54.**
- **Art, modular rendering and reuse:** Existing Steamworks crate hauler and cargo_porter_construct ambient art, draft loader heavy_striker, slam placeholder for S08 grab. Articulated chassis/optic, limbs, pistons tied to joints, grippers and attached cargo; extract existing art if suitable. Prioritize rig keyposes over whole-body drawings.

#### Welder (`welder`)

- **Identity / role:** Civilian industrial thermal/magitech tool user; not purpose-built flamethrower.
- **Attacks / abilities:** Welding Torch — short sustained heat cone, Burning where appropriate; Heat Burst — brief nearby sparks/heat; Tool Strike; Cooldown — withdraw/vent.
- **Behavior / counterplay:** Normal welding/repair; hostile approach, glow tell, commit direction at fire, withdraw during cooldown; range/flank/interrupt/cooldown, appropriate disruption/cooling.
- **Animation estimates:** Work loop (6), Locomotion (6), Torch activation (4), Sustained welding (4), Heat Burst (6), Tool Strike (5), Cooldown (4), Stagger (3), Shutdown (5). **Row sum: 43.**
- **Art, modular rendering and reuse:** Existing welder draft heat_burst/cooldown, Steamworks foundry/tracked repair and spark effects. Torch/tool additions. Rig chassis/visor/tool arm/nozzle/vents/cables; procedural arc/heat distortion/sparks/smoke, beam infrastructure (not Sophetia Light visuals), shared flame effects. Inspect extraction compatibility.

#### Sentinel (`sentinel`)

- **Identity / role:** Standard humanoid domestic security machine, streamlined Art Deco protective armor; apprehension rather than lethal default.
- **Attacks / abilities:** Mechanical Punch; Baton Strike; Baton Combination; Suppression Thrust — stagger; Defensive Guard; Counterstrike; Apprehension — where authored and restraint supported.
- **Behavior / counterplay:** Patrol/observe/warn, support officers; guarded advance, coordinated pressure, incapacitate, protect civilians, limited pursuit/directives; flank, break guard, recovery, disruption/displacement, finite escape. No new mandatory Sophetia fight.
- **Animation estimates:** Friendly idle (4), Patrol (6), Run (6), Raise baton (4), Punch (5), Baton Strike (6), Follow-up (5), Suppression Thrust (6), Guard (4), Block impact (3), Counterstrike (5), Apprehension (6), Guard break (4), Stagger (3), Shutdown (5). **Row sum: 72.**
- **Art, modular rendering and reuse:** Existing draft guard_fighter, art request, code-drawn body. Shared articulated human-shaped security chassis: visor, torso/waist, limb segments/grips/feet, armor and baton attachment with procedural electricity. Military soldiers remain distinct and gated.

#### Marshal (`marshal`)

- **Identity / role:** Heavier Sentinel relative specialized in apprehension and knockdown.
- **Attacks / abilities:** Heavy Punch; Grappling Lunge; Restraining Hold; Takedown; Arm Sweep; Reinforced Guard; Interception.
- **Behavior / counterplay:** Methodical advance, capture isolated targets, coordinate Sentinels, intercept/protect, release/recover, stagger resistance not immunity; dodge lunge, finite escape/ally interruption, flank, punish missed grab. Optional placement only.
- **Animation estimates:** Heavy Punch (6), Grappling Lunge (6), Restraining Hold (4), Takedown (8), Release (5), Arm Sweep (6), Reinforced Guard (4), Interception (5), Heavy stagger (4). **Row sum: 48.**
- **Art, modular rendering and reuse:** Reuse Sentinel rig with larger armored torso/shoulders/hydraulic arms/grippers/legs; Loader motion reuse. Draft marshal heavy_striker contact + knockback stands in for true grapple (S08). No dedicated combat atlas.

#### Security Watcher (`security_watcher`)

- **Identity / role:** Light aerial surveillance/security support, not the eldritch Watcher.
- **Attacks / abilities:** Surveillance Scan; Target Tracking; Electrical Pulse — warned ground zone; Security Alert — existing/authored assistance only; Evasive Hover.
- **Behavior / counterplay:** Monitor routes/suspicion, investigate, track/report, keep distance, evade, return to surveillance; LOS/scan cone, dodge marked pulse, ranged interception, interrupt alert where supported. Noncombat stealth observer possible.
- **Animation estimates:** Hover (4), Survey/optic rotation (4), Pulse preparation (4), Discharge (3), Evasion (4), Damaged hover (3), Shutdown (4). **Row sum: 26.**
- **Art, modular rendering and reuse:** Existing level5 drone_security_orb single-frame; draft swooper with pulse only. Procedural rigid chassis/optic/shutters, hovering/banking, scanning cone/LEDs, electricity and sparks; no separate sheet if existing orb works. Reports/alerts extensions.

#### Bulwark (`bulwark`)

- **Identity / role:** Directional defense and protective lines vs area-control military Warden; heavy domestic security.
- **Attacks / abilities:** Shield Guard; Shield Bash; Shield Advance; Shield Charge; Mechanical Strike; Protective Interception; Braced Defense.
- **Behavior / counterplay:** Hold positions, protect allies/civilians, coordinate defensive lines, slow advances/bash, recover position; flank, guard break, recovery, displacement/Arts; bracing resistance not immovability.
- **Animation estimates:** Shield raise (4), Shield stance (3), Shield advance (6), Shield Bash (5), Shield Charge (6), Interception (5), Bracing (4), Block impact (3), Guard break (4). **Row sum: 40.**
- **Art, modular rendering and reuse:** Existing draft guard_fighter/guard break/bash; no dedicated artwork. Heavy Sentinel/Marshal rig, proposed physical shield with elemental reinforcement, shield-arm/plates/optional stabilizers/emitter, procedural impact ripples. Interception/bracing extensions.

#### Construct Gunner (`construct_gunner`)

- **Identity / role:** Ranged domestic suppression machine; lighter Sentinel-derived chassis and proposed integrated elemental suppression weapon, distinct from military soldier.
- **Attacks / abilities:** Suppression Bolt; Burst Fire; Charged Discharge — stagger; Defensive Strike; Vent/Recharge.
- **Behavior / counterplay:** Maintain distance, clear lane, aim, retreat/reposition around cover, support Sentinels/Marshals behind Bulwarks; depth-plane respect, close during recovery, cover, interrupt, isolate.
- **Animation estimates:** Ranged stance (4), Aim (4), Fire/recoil (4), Burst Fire (6), Charged Discharge (6), Defensive Strike (4), Vent/recharge (5). **Row sum: 33.**
- **Art, modular rendering and reuse:** Existing ranged_shooter test/placeholder; final appearance/weapon previously unsettled, author-approved domestic elemental direction. Modular weapon arm/emitter/charge/aiming/recoil/vents and procedural projectile/muzzle/heat FX, compatible with platforms. No separate sheet until needed.

#### Guardian (`guardian`)

- **Identity / role:** Fang's Point implemented boss retained as-is at author direction; review exception.
- **Attacks / abilities:** No new kit approved; preserve existing one-phase encounter, core/counterplay and authored resolution.
- **Behavior / counterplay:** Existing implementation; no new phase, no Foreman conflation.
- **Animation estimates:** Existing registered HD 51 frames; no new estimate.
- **Art, modular rendering and reuse:** AUTHOR explicitly said no need to review Guardian as it is already in game. Count as retained, not a detailed attack/animation redesign or proof every polish item is complete.

### Haven human combatants

#### Street Brawler (`street_brawler`)

- **Identity / role:** Ordinary untrained Haven criminal/bully; human morale and hesitation.
- **Attacks / abilities:** Jab; Lunging Punch; Punch Combination; Kick; Heavy Haymaker; Defensive Step.
- **Behavior / counterplay:** Aggressive when confident, circle/retreat, overextend, intimidate, flinch/flee/surrender; fear of warlocks conditional. Existing tutorial toughs always nonlethal.
- **Animation estimates:** Optional Kick (5), Heavy Haymaker (6), Knockdown/recovery (6), Fearful recoil (3). **Row sum: 20.**
- **Art, modular rendering and reuse:** haven_street_tough_cast A (broader bomber) and B (lean olive hoodie), 34 frames each: locomotion/jab/lunge/hurt/stagger/surrender/talk. Core art complete. street_thug generic test alias differs from implemented haven_tough tutorial; retain both, no obligatory new encounter.

#### Blade Fighter (`blade_fighter`)

- **Identity / role:** Agile casual knife/short-blade skirmisher, fragile when caught.
- **Attacks / abilities:** Quick Slash; Double Slash; Lunging Thrust; Retreating Slash; Sidestep; Backstep; eligible Bleeding under status rules.
- **Behavior / counterplay:** Circle/opportunistic attack, disengage, avoid heavy melee, exploit visible recovery without input reading; morale/flee/surrender; bait lunge, wide attacks, stagger.
- **Animation estimates:** Armed idle (4), Armed walk (6), Quick Slash (4), Second Slash (4), Blade Lunge (5), Backstep/dodge (3), Drop blade (2). **Row sum: 28.**
- **Art, modular rendering and reuse:** Ruffian B, existing skirmisher foundation; shared dagger trails/bleed Reuse slash with backward motion for retreat. Only attach weapon where baked hand pose supports it. No exact-ID file, no Book One placement.

#### Enforcer (`enforcer`)

- **Identity / role:** Heavy human gang bruiser, experienced not soldier.
- **Attacks / abilities:** Heavy Punch; Overhead Smash; Wide Sweep; Driving Kick; Grapple; Throw; Intimidate — morale. Optional improvised weapon variants.
- **Behavior / counterplay:** Confident direct pressure, protect weaker gang, finite grabs, frustrated after misses, reassess against overwhelming supernatural power; tells, recovery, range, escape/ally interruption, stagger resistance not immunity.
- **Animation estimates:** Overhead Smash (5), Wide Sweep (5), Grapple/hold/throw (6), Intimidate (2), Optional improvised swing (5), Driving Kick (5). **Row sum: 28.**
- **Art, modular rendering and reuse:** Ruffian A charge/reactions/locomotion; heavy_striker, existing heavy human animation/impact/dust/weapon-drop foundations. True restraint needs shared system. No exact-ID file; later art only.

#### Gunman (`gunman`)

- **Identity / role:** Criminal with conventional firearm; less disciplined than trained military.
- **Attacks / abilities:** Aimed Shot; Rapid Fire; Panic Shot; Defensive Strike; Reload.
- **Behavior / counterplay:** Maintain range, aim tell, cover/reposition/retreat, hasty when frightened, visible low ammunition, morale/weapon drop; dodge firing line, close during reload, stagger, physical projectile rules.
- **Animation estimates:** Armed idle (2), Armed walk (6), Draw/aim (3), Fire/recoil (3), Reload (4), Aimed retreat (4), Drop weapon (2). **Row sum: 24.**
- **Art, modular rendering and reuse:** Ruffian A/B, ranged_shooter, existing armed character poses/FX (Rose, etc. inspect fit); independent weapon if compatible, procedural muzzle/smoke/casings/impact/trails. Panic Shot extension; no exact-ID file.

#### Tech Runner (`tech_runner`)

- **Identity / role:** Criminal technical operator of civilian/security machines; ordinary engineering, not Case's technopathy.
- **Attacks / abilities:** Construct Control; Overcharge; Emergency Repair — limited; System Reset — eligible malfunction; Electrical Discharge; Deploy Drone — designated capped reserve.
- **Behavior / counterplay:** Behind machines, support important units, retreat/flee/surrender if exposed; interrupt/disrupt/isolate, defeat removes sustained buffs but autonomous units may persist. Potential Emera engineering interaction subject to progression.
- **Animation estimates:** Device idle (2), Control gesture (4), Overcharge (4), Interrupted operation (2), Repair (6), Electrical Discharge (4), Drone activation (4). **Row sum: 26.**
- **Art, modular rendering and reuse:** Ruffian base, technical gestures/devices, green LEDs/spark overlays; reuse existing drones/maintenance/loader/watcher/sentinel and other approved chassis. No unique criminal body; control/support systems needed (S03/S13).

#### Rogue Construct (`rogue_construct`)

- **Identity / role:** Configuration/allegiance variant of existing civilian/security machine; not new species/chassis.
- **Attacks / abilities:** Inherit base attacks (Inspection Drone/swarm, Maintenance, Loader, Welder, Sentinel, Marshal, Watcher, Bulwark, Gunner as hardware permits); optional aggression/safety/overcharge overrides.
- **Behavior / counterplay:** Remote operator, autonomous altered programming or malfunctioning; base weaknesses, interrupt maintained control; no automatic shutdown on operator defeat if autonomous. Restoration/engineering contextual.
- **Animation estimates:** Zero additional body animation frames.
- **Art, modular rendering and reuse:** Reuse all original chassis/rigs, configurable green optics, graffiti, replacement panels/cables/receivers and sparks, irregular timing. Per-spawn variant may avoid separate enemy JSON.

#### Street Mage (`street_mage`)

- **Identity / role:** Inexperienced conventional ranged caster, modern magitech implements/structured runes; not warlock.
- **Attacks / abilities:** Elemental Bolt; Elemental Burst; Personal Ward; Charged Cast; Improvised Strike. Individual specializations fire/frost/electricity/air.
- **Behavior / counterplay:** Behind gang, cast at range, ward/retreat, panic/surrender; interrupt, close, flank/counter element; conventional Silenced vulnerability, no Ichor/Sanity meter.
- **Animation estimates:** Implement idle (2), Cast windup (3), Release (2), Channel (2), Interrupted (2). **Row sum: 11.**
- **Art, modular rendering and reuse:** Ruffian A/B, conventional_caster, modern implement, procedural structured seals and existing elemental/ward FX. No unique cast sheet per spell; no exact-ID enemy.

#### Security Officer (`security_officer`)

- **Identity / role:** Trained human domestic security, apprehension/public safety not military.
- **Attacks / abilities:** Baton Strike; Suppression Thrust; Defensive Guard; Counterstrike; Apprehension; Security Call — existing/authored assistance; Stun Discharge.
- **Behavior / counterplay:** Patrol/observe/investigate/warn, coordinate Sentinels, defensive positions/apprehend, withdraw/escalate against overwhelming threats; detection/cover, flank, interrupt and finite restraint. Preserve authored observer/stealth and nonlethal outcomes.
- **Animation estimates:** Armed idle (4), Baton Strike (5), Suppression Thrust (5), Guard (4), Counterstrike (5), Apprehension/release (8), Radio call (4), Stun Discharge (4). **Row sum: 39.**
- **Art, modular rendering and reuse:** Existing records_guard/stair_guard/admission_guard NPCs, haven_military_cast visual foundation, observer/suspicion; shared human poses, baton/electrical attachments/uniform/radio/equipment. No dedicated enemy file, combat only where authored.

#### Military Operative (`military_operative`)

- **Identity / role:** Advanced human soldier with lightweight armor/integrated magitech, not warlock. Preserve Haven's disruption/attrition philosophy and valuable personnel.
- **Attacks / abilities:** Controlled Fire; Burst Fire; Suppression Fire — marked area; Close-Quarters Strike; Defensive Ward; Evasive Movement; Tactical Coordination; configurable equipment.
- **Behavior / counterplay:** Professional mixed-range movement, coordinate with machines, prioritize mission, avoid unfavorable fights, preserve personnel; interrupt aim/ward, separate support, reload/cover, break coordination; no input-reading evasion/immunity.
- **Animation estimates:** Combat idle (4), Armed walk (6), Tactical run (6), Aim (4), Fire/recoil (4), Burst (6), Reload (5), Close-quarters (6), Evasion (6), Ward (4), Communication (3), Cover/guard (4). **Row sum: 58.**
- **Art, modular rendering and reuse:** haven_military_cast officer/coat design base; gunman/security officer poses, independent weapons, helmet/comms/armor/emitters/projectiles/wards. Strong strategy infantry reuse, no new Book One generic encounters.

#### Military Engineer (`military_engineer`)

- **Identity / role:** Professional technical support, repairs and preserves constructs.
- **Attacks / abilities:** Field Repair; Emergency Reinforcement; Portable Shield; System Recovery — eligible disruption; Support Drone Deployment — finite designated; Overcharge; Sidearm.
- **Behavior / counterplay:** Behind combat units, prioritize valuable damaged machines, establish defense/withdraw, finite repair/deployment, no resurrected XP/loot farming; interrupt, isolate, destroy support, downtime.
- **Animation estimates:** Tool idle (4), Field Repair (6), Drone Deployment (6), Shield (4), Interface (4), Overcharge (4), Interrupted (3), Sidearm (5). **Row sum: 36.**
- **Art, modular rendering and reuse:** Emera emera_illustrated repair(6)/deploy(6)/crouch_work(5)/fire poses as reference not clone; Tech Runner, military uniform, maintenance tools, drone chassis, procedural repair beam/sparks/technical indicator and shields. No dedicated enemy; later availability.

#### Haven Combat Mage (`haven_combat_mage`)

- **Identity / role:** Elite conventional caster, formal scientific magitech training rather than warlock.
- **Attacks / abilities:** Elemental Volley; Focused Beam; Area Saturation — warned local area; Combat Ward; Defensive Screen; Repulsion Pulse; Equipment Amplification; individualized specialization.
- **Behavior / counterplay:** Range/coordinate with military/constructs, ward before channel, interrupt/withdraw if threatened or exhausted, conventional Silenced, elemental counterplay; disrupt equipment/escorts, flank directional effects.
- **Animation estimates:** Equipped stance (4), Projectile cast (6), Beam channel (6), Area Saturation (6), Ward (4), Screen (6), Repulsion (5), Amplification (4), Interrupted (4). **Row sum: 45.**
- **Art, modular rendering and reuse:** Military/caster foundation; reuse Imperial elemental FX with distinct precise targeting geometry, illuminated implements, emitters and Sophetia procedural beam infrastructure not white Light assets. No dedicated enemy; later-series.

### Manufactured warlocks

#### Manufactured Warlock — Summoner (`warlock_summoner`)

- **Identity / role:** Direct Beyond manifestation (not ritual contracts/necromancy); Haven deep-strike conjurer.
- **Attacks / abilities:** Lesser Conjuration — capped crawlers/skitterers; Greater Conjuration — longer channel; Tendril Manifestation; Shadow Bolt; Shadow Barrier; Eldritch Surge; Conjured Coordination. Individual pools, not Alex's wolves.
- **Behavior / counterplay:** Behind summons, escalating capped pressure, replenish losses only within caps, retreat/defend when isolated; interrupt, disperse, Chain restrict, recovery; independently manifested entities may persist vs sustained ones. Ichor coping not source.
- **Animation estimates:** Lesser gesture (6), Greater Conjuration (10), Communion (6), Tendril gesture (4), Bolt (5), Barrier (5), Surge (6), Interrupted (4). **Row sum: 46.**
- **Art, modular rendering and reuse:** Haven warlock coat, low-light red irises, modular eyes/teeth/limbs/flesh/shadows/geometric apertures and approved whole entities. No exact-ID file; named Rainoc/Mays/Case kits and later-book availability unchanged.

#### Manufactured Warlock — Skipper (`warlock_skipper`)

- **Identity / role:** Spatial teleport skirmisher; disregard distance, not just speed; individualized.
- **Attacks / abilities:** Spatial Skip; Ambush Strike — materialize before attack; Shadow Slash; Fracture Bolt; Flicker Combination; Spatial Disengagement; Displacement Pulse.
- **Behavior / counterplay:** Alternate movement/teleport, bypass defense where valid, recover after demands, ordinary movement when blocked; visible destination tell, avoid guaranteed hits/automatic evasion, valid collision/traversal, Chain restrict.
- **Animation estimates:** Disappear (4), Materialize (4), Ambush Strike (6), Slash (5), Bolt (5), Pulse (6), Spatial recovery (4), Interrupted (3). **Row sum: 37.**
- **Art, modular rendering and reuse:** Warlock coat, Alex Shadow Step compatible effects, Living Fracture/Folded Thing, procedural opacity/geometric fragmentation/afterimages/cracks. No dedicated file, no early Alex grants.

#### Manufactured Warlock — Telepath (`warlock_telepath`)

- **Identity / role:** Psychic/perceptual specialist, fragile in direct combat.
- **Attacks / abilities:** Psychic Pulse — warlock Sanity; Psychic Intrusion — interruptible; False Image; Hallucinated Horror; Mental Disruption — eligible concentration/perception debuff; Psychic Repulsion; Shadow Bolt.
- **Behavior / counterplay:** Behind allies, target dangerous casters, false threats/during allies' pressure, retreat, break LOS/interrupt, read genuine tell, Chain; no input reversal/forced ally attacks, non-warlock fear/distress not Sanity, illusions no rewards/Devour.
- **Animation estimates:** Psychic focus (4), Pulse (5), Intrusion (6), Illusion gesture (6), Disruption (4), Repulsion (6), Interrupted (4). **Row sum: 35.**
- **Art, modular rendering and reuse:** Existing sprites duplicated (Ghost/Doppelganger), eyes/manifestations, afterimages/shadows/desaturation/distortions, gated whispers; Dread/Hexed status mapping open. No dedicated file.

#### Manufactured Warlock — Brawler (`warlock_brawler`)

- **Identity / role:** Shadow melee and defense, anatomy temporarily exceeds constraints.
- **Attacks / abilities:** Shadow Punch; Extended Strike; Shadow Combination; Eldritch Slam; Shadow Claws; Shadow Shield; Shadow Armor — temporary; Repulsion Burst.
- **Behavior / counterplay:** Aggressive, alternate physical/extended attacks, defense then combinations, recovery, physical fallback under Chain; flank, interrupt, punishes misses, indicated reach, no permanent invulnerability.
- **Animation estimates:** Shadow Punch (5), Extended Strike (6), Follow-up (5), Slam (8), Claws (6), Shield (4), Armor (6), Burst (6), Shield break (4). **Row sum: 50.**
- **Art, modular rendering and reuse:** Warlock coat/heavy humanoid foundation, attached shadow arms/hands/claws/tendrils/armor/shields/eyes/teeth and procedural extension. Potential Alex/Evan infrastructure without changing progression; no dedicated enemy.

### Alex's eldritch wolves

#### Common Eldritch Wolf (`beyond_wolf_common`)

- **Identity / role:** Wolf-sized antlered semi-humanoid lycanthrope, elongated forelimbs, quadrupedal/semi-upright; most numerous personal companions.
- **Attacks / abilities:** Claw Swipe; Double Claw; Lunging Bite; Pounce; Shadow Prowl; Pack Interception; Guard.
- **Behavior / counterplay:** Circle/flank/scheduled attacks, protect Alex/injured wolves, recover behind pack, panic/protect if Alex incapacitated. Playful/affectionate/protective/mischievous preferences, optional persistence; sit/head tilt/nuzzle/play/carry objects/sleep; other Heralds only with permission or exceptional incapacitation. No ordinary wildlife half-health rule; preserve Sanity rules.
- **Animation estimates:** Combat: Idle (6), Walk (8), Run (8), Stalk (6), Upright transition (5), Claw (5), Double Claw (6), Bite (6), Pounce (8), Shadow movement (4), Interception (6), Hurt/stagger (4), Dispersal (6). Social: Sit (4), Head tilt (3), Play bow (5), Nuzzle (5), Lie down (5), Rest (4), Object pickup/carry (4), Bounce (6). Tail/ear motion procedural. **Row sum: 114.**
- **Art, modular rendering and reuse:** Shared wolf rig: torso/haunches, head/jaw/antlers/ears, forelimbs/hands, hind legs/tail, attached shadows/eyes/teeth; secondary head/ear/tail tracking. Herald Alex mockup reference only, no production rig. Book Two.

#### Flying Wolf (`beyond_wolf_flying`)

- **Identity / role:** Smaller lankier winged antlered wolf, scouts/intercepts/harasses; lands to socialize.
- **Attacks / abilities:** Diving Assault; Aerial Claw; Swooping Bite; Aerial Interception; Wing Buffet; Shadow Flight; Grounded Claw.
- **Behavior / counterplay:** Circle/scout/mark threats, intercept flyers, pursue on command, recover, land/perch/rest folded wings; chase packmates, land near Alex, wing-wrapped sleep; readable dives and ground windows, no airborne invulnerability, Chain on eldritch movement.
- **Animation estimates:** Wing unfolding (4), Takeoff (6), Flight (6), Glide (3), Dive (8), Aerial Claw (6), Swooping Bite (6), Wing Buffet (5), Landing (6), Perch (4), Wing folding (4), Wing-wrapped rest (4). **Row sum: 62.**
- **Art, modular rendering and reuse:** Common body/social rig, narrow torso/light limbs/smaller head and antlers, modular articulated batlike membrane wings, procedural flight path/fold. Existing Gargoyle/Wyvern wing principles, reference only. Sanity rules and Book Two gate.

#### Brute Wolf (`beyond_wolf_brute`)

- **Identity / role:** Much larger front-heavy antlered wolf, strong but less clever; oversized clumsy lapdog.
- **Attacks / abilities:** Crushing Swipe; Double Slam; Brute Charge; Wide Sweep; Crushing Bite; Ground Pound; Body Block; Defensive Brace.
- **Behavior / counterplay:** Frontline breaks defense, protects Alex and pups/injured wolves, simple commands, heavy recovery; play/roll over/nuzzle/bring oversized objects, no routine friendly damage or scenery destruction. Dodge charge, flank/recovery/Chain, stagger resistance not immunity.
- **Animation estimates:** Heavy walk (8), Run (8), Swipe (6), Double Slam (8), Charge (8), Sweep (6), Bite (6), Brace (4), Body Block (5), Ground Pound (8), Roll onto back (8), Nuzzle (5), Bounce (6). **Row sum: 86.**
- **Art, modular rendering and reuse:** Heavy variant of common rig, enlarged torso/shoulders/forelimbs/claws/head/antlers/haunches, heavy timing and procedural impacts/dust. Reuse idle/social/hurt/disperse. Reference only; Sanity costs relative size undecided; Book Two.

#### Elite Wolf (`beyond_wolf_elite`)

- **Identity / role:** More upright disciplined personal honor guard, imitation Haven military coat, some rifles; still affectionate dogs. After LaCoeur captivity only.
- **Attacks / abilities:** Precision Claw; Guard Combination; Intercepting Strike; Shadow Reposition; Defensive Guard; Rifle Shot and Controlled Burst (equipped variants only); Coordinated Advance.
- **Behavior / counterplay:** Protective formation near Alex, close gaps, complex orders, protect weaker wolves, react if incapacitated; attention/salute/patrol, off-duty canine postures, affection/tail wag/play with pups. Loyalty same as pack.
- **Animation estimates:** Upright idle (4), Walk (8), March (6), Salute (4), Claw (6), Combination (6), Protective stance (4), Interception (6), Rifle carry (4), Aim (4), Fire/recoil (4), Reload (5), Relaxed canine transition (6). **Row sum: 67.**
- **Art, modular rendering and reuse:** Common rig adapted upright, imitation coat panels/secondary motion/insignia, gripping hands, optional rifle, individualized antlers. Shared military equipment poses where compatible. No dedicated art/JSON. Preserve post-LaCoeur gate and Sanity rules.

#### Wolf Pup (`beyond_wolf_pup`)

- **Identity / role:** Small antlered scout and noncombat companion, not routine enemy or disposable scout. Oversized paws, curious adorable/horrifying mascot.
- **Attacks / abilities:** Scout; Alert; Distress Call — nearby adult help; Scurry; Hide; Playful Nibble — harmless social.
- **Behavior / counterplay:** Follow Alex/adults, investigate/play, flee/hide/call pack if threatened; adult interception/retrieval where supported; chase tails, climb resting Brute, imitate/pester Elites, bring objects, seek affection, sleep. Paired pickup/hold/pet/carry; pup loss particularly emotionally meaningful (relative Sanity penalty not finalized).
- **Animation estimates:** Curious idle (4), Scurry (6), Run (6), Investigate (5), Head tilt (3), Play bow (5), Pounce (6), Sit (4), Nuzzle (4), Object carry (4), Distress call (5), Retreat (4), Sleep (5), Held/carry (3). **Row sum: 64.**
- **Art, modular rendering and reuse:** Adjusted common rig, smaller antlers/short limbs/big head/paws, expressiveness via procedural head/ears/tail; paired Alex poses additional. Reference only. AUTHOR approves adorable/horrifying mascot potential even Book One: optional non-diegetic loading/save/checkpoint/bestiary/tutorial/menu/achievement art, playful UI interaction; no actual pre-Book Two pack summoning or change to narrative gate. Not ordinary strategy combat unit (camp/scout/character interactions).

### Humans touched by the Beyond

#### The Lost (`beyond_lost`)

- **Identity / role:** Recognizable human overwhelmed by perception of Beyond, often noncombatant; perceptions not necessarily false.
- **Attacks / abilities:** Wander/stare/react to unseen stimuli, fragmented dialogue, hide/plead/flee; defensive improvised shove only where authored; warn of Watchers/Stalkers.
- **Behavior / counterplay:** Frightened, confused, overwhelmed, entranced, lucid or defensive. Conversation, reassurance, guide to safety, avoid/leave; no rewards or incentive to attack. Default nonlethal.
- **Animation estimates:** Distracted idle (4), Unsteady wander (6), Stare (3), Frightened recoil (3), Cover ears/head (4), Plead (4), Defensive shove (4), Slump/retreat (4). **Row sum: 32.**
- **Art, modular rendering and reuse:** Existing civilian sprites, irregular timing/head tracking, optional shadow/perception overlays, gated whispers; no universal mutations/red eyes. Existing beyond_lost frightened_civilian, no HP bar/rewards, nonlethal leave. Preserve default; defensive/lucid spawn overrides only. Kantsville etc. where authored.

#### The Distorted (`beyond_distorted`)

- **Identity / role:** Living human with temporarily unstable bodily constraints, not corpse/demon/necessarily hostile.
- **Attacks / abilities:** Extended Limb; Manifested Claw; Distorted Lunge; Involuntary Manifestation — eyes/teeth/tendrils/limbs; Defensive Sweep; Reversion. Individually configured.
- **Behavior / counterplay:** Hide/fear/fascination, ordinary movement then shifts, recovery/reversion, retreat/seek help or hostile disposition. Read changes/tells, evade reach, Chain appropriate effects, nonlethal where authored. Living body does not automatically disperse.
- **Animation estimates:** Disturbed idle (4), Anticipation (5), Limb manifestation (6), Extended Strike (6), Claw (5), Lunge (6), Sweep (6), Reversion (6), Distressed reaction (4). **Row sum: 48.**
- **Art, modular rendering and reuse:** Human civilian base with attached articulated elongated limbs/joints/claws/tendrils/eyes/mouths/growths, procedural stretching/masking/interpolation retaining recognizable face/clothing. No unique complete transformed sprites. No dedicated file; later mass Awakening.

#### The Unbound (`beyond_unbound`)

- **Identity / role:** Unstable Awakened whose individualized, sometimes involuntary Arts are uncontrolled; not necessarily hostile or untrained forever.
- **Attacks / abilities:** Uncontrolled Shadow Burst; Shadow Manifestation; Spatial Slip — valid displacement; Psychic Outburst — warlock Sanity; Reality Distortion; Unstable Conjuration — limited component/entity.
- **Behavior / counterplay:** Fear/confusion/fascination or lucidity; sporadic manifestation, attempt control, recovery, retreat/seek help/converse/hostile by disposition. Visible warnings, evade, exploit recovery, Chain stabilization/containment or aid where supported; no unavoidable bursts.
- **Animation estimates:** Unstable idle (4), Distressed casting (6), Burst (6), Manifestation (6), Spatial Slip (4), Psychic Outburst (5), Exhausted recovery (6), Calming (4). **Row sum: 41.**
- **Art, modular rendering and reuse:** Civilian/warlock pose library plus shadow, fracture, emerging eyes/tendrils/limbs, psychic overlays and scenery distortions. No dedicated file; post-mass-Awakening, stabilization mechanics open. Lost/perception, Distorted/anatomy, Unbound/Arts can overlap, not inevitable stages.

### Beyond environmental hazards

#### Watching Walls (`watching_walls`)

- **Identity / role:** Anchored environmental eye manifestations, not independent Watcher; mostly harmless.
- **Attacks / abilities:** Atmospheric, observing, evasive, oppressive — capped/diminishing warlock Sanity, reactive to authored events. No separate attack per eye.
- **Behavior / counterplay:** Independent pupil tracking/blink/open/close, sometimes synchronized, some close on approach, optional gated whispers. Oppressive variant counter by leaving/LOS/Chain or designated source disruption; no health/reward for harmless.
- **Animation estimates:** Eye open/close (6), Organic emergence (6), Retraction (4); pupil tracking procedural. **Row sum: 16.**
- **Art, modular rendering and reuse:** Reuse Watcher eyes and existing level5_fx/PERC cues; surface anchor/mask, scalable/rotatable eye components, organic surroundings/shadow. Group environmental controller, no enemy per eye; minimal extra art.

#### Hungry Shadows (`hungry_shadows`)

- **Identity / role:** Anchored environmental darkness, unlike mobile Maw.
- **Attacks / abilities:** Shadow Extension; Manifested Bite; Claw Strike; Tendril Grab — finite; Shadow Retraction.
- **Behavior / counterplay:** Atmospheric harmless/reactive/predatory configurations; dormant→tell→attack→recover; avoid reach, interrupt exposed appendage, Chain/appropriate Light, ordinary lighting not blanket immunity.
- **Animation estimates:** Shadow gathering (4), Mouth emergence (6), Bite (6), Claw emergence (5), Retraction (4). **Row sum: 25.**
- **Art, modular rendering and reuse:** Level5_fx partial, Maw/Tendril eyes/teeth/jaws/claws, procedural mask/extension, surface anchor, animated particles; zone action, no dedicated body. Reusable as shadow Arts.

#### Spatial Fractures (`spatial_fractures`)

- **Identity / role:** Anchored spatial/geometric breakdown, not Living Fracture entity.
- **Attacks / abilities:** Dormant visual distortion; Spatial Displacement; Spatial Shear — marked localized damage; Manifestation Opening; Traversable Fracture — authored; Projectile Distortion — optional explicit relationship.
- **Behavior / counterplay:** Dormant→distorting tell→open→closing/recovery; evade visible rupture, Chain designated source, safe intervals. Validated collision/destinations/traversal, no out-of-bounds/solid geometry/unavoidable damage; intentional traversal/redirection only if supported.
- **Animation estimates:** Zero dedicated sprite-sheet frames.
- **Art, modular rendering and reuse:** Procedural outlines/polygon masks/layered scenery/geometry repetition/perspective/particles, optional texture/glimpses and existing eyes/limbs/shadows. Partial level5_fx/zone/background motion; full traversal/redirection unverified. Share Living Fracture/Skipper/Alex/Gates.

#### Living Architecture (`living_architecture`)

- **Identity / role:** Environmental reality cancer: familiar architecture freed from constraints, not necessarily conscious/hostile.
- **Attacks / abilities:** Breathing Walls; Contracting Corridor; Living Doorway; Unstable Floor; Impossible Passage; Emerging Appendages; authored Architectural Reconfiguration.
- **Behavior / counterplay:** Atmosphere, timed obstacle/local hazard, puzzle, objective or authored transformation; clear tells/active/recovery, safe exits/local collision and transitions; no universal HP or global physics. Stable→Observed→Unnatural→Unstable→Liberated authoring presets, not visible meter.
- **Animation estimates:** Zero dedicated creature sprite sheets; bespoke architectural transformation art only where necessary.
- **Art, modular rendering and reuse:** Reuse plates/background layers, procedural surface deformation/masks/independent architecture/fractures, articulated eyes/mouths/teeth/limbs, organic textures. Wolf shadow/eyes/teeth/antlers; Knight sketch/perspective; Executioner flesh; Scholar biology; Bard infectious symbols/narrative; Seer coordination; Prince monumental/regal; Priestess devotional. Partial Level5 FX/zone/layer infrastructure: no complete system claimed. Cross-project settlements/campaign, not a new unit.

## Review complete — handoff

All 180 unique catalog IDs have one disposition (179 detailed reviews + Guardian retained), no remaining unreviewed entries. Frame sums are arithmetic from the approved rows, including Brute Wolf's 86 rather than the conversational 84, not production quotas. No new artwork, implementation, numeric balance, placements or cross-repository writes authorized. For strategy-project reuse export engine-independent components, source art, anchors and motion/FX definitions where practical; do not copy RPG-specific timing, collision, balance, AI or assume roster changes. Prioritize actual Act II needs, inspect registered/in-engine assets before requesting new sources, then implement scoped modules with narrative and combat regression tests. Existing authored story and boss decisions take precedence.
