# Enemy attack, behavior and animation review — December 26, 2026

**Status: author-approved design checkpoint; documentation only.** The author reviewed and approved 55 existing catalog archetypes across this conversation, then explicitly authorized this Git update after Skeleton. Seven families are complete in this detailed pass; lesser/greater undead are partially reviewed (3/9). This is not a new roster, runtime implementation, art completion status, final-cut approval, placement order or numeric combat balance pass. Earlier baseline [BESTIARY.md](BESTIARY.md), [BEHAVIOR_REVIEW_2026-12-08.md](BEHAVIOR_REVIEW_2026-12-08.md) and [Book One approved boss plans](../book_one_boss_planning.md) retain lore/roster/encounter authority. This dated pass supersedes their conflicting *ordinary enemy* attack/animation proposals for reviewed entries. Preserve authored boss/story grants and resolutions; specific boss-kit reconciliation before implementation.

## Progress

| Family | Approved in this pass | Total family entries |
|---|---:|---:|
| Imperial irregular combatants | 5 | 5 |
| Imperial infantry and knights | 11 | 11 |
| Beyond lesser manifestations | 7 | 7 |
| Beyond intermediate horrors | 6 | 6 |
| Greater Beyond horrors | 6 | 6 |
| Spirits and elementals | 6 | 6 |
| Haven military terror constructs | 11 | 11 |
| Lesser and greater undead (partial) | 3 | 9 |
| **Total reviewed** | **55** | **61 across these families** |

The larger approved series catalog has 180 entries; the remaining 125 have not undergone this second detailed attack/animation review. Next within the current family: Ghoul, Corpse Swarm, Wight, Death Knight, Abomination, Lich. Spectral undead and necromancers have not been reached in this pass.

## Shared decisions and production rules

- **Art and scope:** match the upgraded illustrated Evan reference and established project palette/scale; use approved existing frames and compatible rigs first. The counts below are per animation concept estimates (not mandatory frame budgets or permission to draw every row from scratch). Recomputed from the approved row lists where conversational totals had arithmetic errors. Additional rows, procedural states, shared assets and authored variations are not additive unique sprite-sheet quotas. Treat attack tells, active frames and recovery as readable and independently timed.
- **Combat:** keep actual spatial positions, collisions and committed attack paths reliable despite strange animation. Telegraphs, stagger/recovery, guard-direction, ally attack scheduling and finite restraints preserve agency. Do not invent numeric timings, damage, costs, resistances, XP/loot or thresholds. Existing test values are draft. No automatic player input reading. Formations/rally are primarily tactical positioning and morale, not arbitrary damage/armor multipliers. Preserve phase/story/ability locks and legal-build paths. All new systems are opt-in, not global changes to shared AI modules.
- **Beyond:** normally recognize warlocks as kindred (unless provoked/authored exception); no manifestations before the existing chapter gate; Devour eligible subject to normal activation, Chain effective, usually disperse rather than truly die. Beyond frees rather than corrupts. No universal Sanity for non-warlocks; Sanity overlap should cap/diminish. No forced control reversal or unavoidable hits. Atmospheric noncombat Watchers, Stalkers, Colossi, Beholders etc. can exist without combat UI or rewards and must respect narrative gates. Flayed Hound affinity with Alex and detailed Emissary kit now explicitly approved. Personal summoned wolf pack remains Book Two onwards, Elites after LaCoeur.
- **Modular manifestations:** AUTHOR explicitly approves using whole/partial Beyond entities as manifestations, including eyes, mouths/teeth, flesh, appendages and tentacles as reusable independent pieces for spells, atmosphere, hallucinations, rituals and larger horrors (not always separate enemies). Design articulated body segments/joints/attachments and procedural extension, rotation, curvature, masks and scale. Especially prioritize Tendril, Many-Limbed Horror, Shoggoth, Colossus, Mimic, Hollow, Shrieker, Beholder, Folded Thing, Living Fracture and Emissary. Shoggoth's dynamic assembly should stand out from traditional sprite cycles. Reuse existing **combined Beyond effects set** (specifically Shrieker's Shadow Burst), and existing shadow/eye/teeth/limb effects; verify actual registered asset IDs before ordering anything. Doppelganger uses existing character sprites and reused overlays only; no new character animation or transformation sheets. Living Fracture uses procedural rendering, not conventional sprite sheets.
- **Centralized whispers:** [whisper_library.json](whisper_library.json) contains 31 approved protagonist-targeted lines plus one rare Emissary line, including all 18 exact author-submitted additions. Shared among Beyond manifestations, hallucinations, Mist and Sanity slippage; event gate, character, source, Sanity (warlocks only), cooldown/frequency, tone and delivery. Unresolved event-specific lines must be ineligible until an actual reviewed story flag is mapped; unassigned gates are not unrestricted. No new runtime IDs/flags or exact thresholds inferred.
- **Conventional magick / elemental FX:** AUTHOR explicitly wants effects reused across general FX and spells when suitable. Keep elemental effects independent; parameterize size, color, direction, duration, intensity. Wind darts/blades/gust/whirlwind/dust/leaves for Tulio, conventional mages and environment; firebolts/flame cones/bursts/trails/embers/Burning for Salamanders, pyromancers, drakes, reactive and environmental effects; water ribbons/waves/jets/barriers/ripples/Wet; rock fragments/cracks/eruptions/shockwaves/barriers. Gnome articulated stone and modular reuse explicitly approved. Preserve separate conventional structured symbolism, elemental spirits vs Beyond, and procedural Sophetia Light (do not commission her white Light sprites). Wisp uses procedural glow only.
- **Military machines:** Art Deco industrial forms; articulated rigid chassis, components, optics, hydraulics and shared independent machine FX (sparks, smoke, electricity, warning lights, propulsion, explosions, damaged fragments, repair and shielding). Do not replace mechanical soldiers' Book Two combat restriction; cinematic appearances stay. No ordinary bleed/poison/morale/madness, no Devour of purely mechanical constructs; consider existing electric/cold/heat and mass-dependent effects. Tick is strictly airborne, same unit deployed by Warhawk. Mechanical Hounds do not inherit Alex's canine affinity.
- **Undead:** distinguish existing corporeal remains/spirits and necromantic control from Beyond's impossible anatomy. No repeated XP, loot or Devour farming through reanimation; Devoured/destroyed remains not eligible. Preserve control modes (sustained, autonomous, possessed, independent); Chain has no automatic advantage. No fear/morale for mindless undead; individual intelligent cases differ. Reuse living humanoid rigs and skeletal component art when suitable.
- **Compatibility:** do not modify existing IDs or generated outputs by hand without respecting generator ownership (e.g. tools/act2/foes.py). Update shared modules only via scoped opt-in or per-enemy override; test existing Haven vertical slice and Act II builds. Add new catalog IDs to runtime only when needed for authored encounters, not wholesale now. Preserve named boss plans, known routes, unlocks and mandatory/optional rules. No blanket authorization to ship 55 new enemies or regenerate any approved art.

## Runtime/art gap snapshot

Checked `main` at `2bb611a` (Act II structural greybox landed). The 26 listed exact catalog IDs with enemy JSONs have draft behavior; 29 do not have dedicated exact-ID definitions. Presence does not imply every approved attack, art, movement, phase, balance or placement exists. A generic or named variant may exist separately. No live implementation or art was changed by this review.

| Family | Existing exact-ID enemy JSONs | No exact-ID runtime file |
|---|---|---|
| Imperial irregular combatants | `bandit`, `brigand`, `highwayman`, `poacher`, `hedge_mage` | — |
| Imperial infantry and knights | `levy`, `swordsman`, `spearman`, `archer`, `knight` | `shieldbearer`, `crossbowman`, `man_at_arms`, `greatsword_knight`, `spellblade`, `champion` |
| Beyond lesser manifestations | `beyond_crawler`, `beyond_watcher`, `maw`, `whisperer`, `skitterer`, `tendril` | `flayed_hound` |
| Beyond intermediate horrors | `beyond_stalker`, `many_limbed_horror`, `shrieker` | `mimic`, `doppelganger`, `hollow` |
| Greater Beyond horrors | — | `shoggoth`, `beyond_colossus`, `beyond_beholder`, `folded_thing`, `living_fracture`, `beyond_emissary` |
| Spirits and elementals | `wisp`, `salamander` | `sylph`, `undine`, `earth_gnome`, `greater_elemental` |
| Haven military terror constructs | `tick`, `shrike`, `warhawk` | `construct_spider`, `leech`, `construct_hound`, `construct_warden`, `bull`, `reaper`, `construct_wraith`, `harvester` |
| Lesser and greater undead (partial) | `shambler`, `skeleton` | `revenant` |

Haven civilian construct audit from the opening of this review: Inspection Drone and Guardian have functioning combat and animation coverage; polish/balance remain. Sentinel, Marshal, Security Watcher, Bulwark, Construct Gunner have draft attack logic and missing dedicated combat sheets. Maintenance and Loader have ambient art but incomplete combat art; Welder incomplete. Mechanical soldier has cinematic art only, with combat deferred to Book Two. This is a status observation, not approval to commission all civilian constructs now.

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

### Lesser and greater undead (partial)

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

## Remaining review

Resume with Ghoul, Corpse Swarm, Wight, Death Knight, Abomination, Lich. Other unreviewed families remain at their existing earlier baseline, including Spectral undead, Necromancers, other Imperial mages/Church, natural beasts, demons, witches, other Haven families, Alex's pack and environmental hazards. No unreviewed design is implicitly approved in this second pass.
