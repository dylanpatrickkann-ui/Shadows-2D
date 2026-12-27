# City of Shadows — Approved Series Bestiary

**Design baseline:** 6 December 2026. **Completed behavior review:** 8 December 2026 — see [approved behavior passes and pending proposals](BEHAVIOR_REVIEW_2026-12-08.md). **Scope:** reusable enemy archetypes across Books One through Five, neutral creatures, companions, variants, hazards and select boss references. Individual named bosses remain a separate design pass; see the [Book One boss addendum](BOSS_ADDENDUM.md) for the current encounter roster and review queue.

**Newer detailed author review:** [ATTACK_ANIMATION_REVIEW_2026-12-26.md](ATTACK_ANIMATION_REVIEW_2026-12-26.md) (all 180 entries accounted for: 179 detailed reviews and Guardian retained as implemented) and [whisper library](whisper_library.json). Use these for the approved attack/AI and animation refinements where they conflict with older catalog entries, including Flayed Hound, Emissary, and the expanded individual whispers. The roster, lore, story gates and named boss plans are unchanged.

## 1. Canon and cross-cutting rules

### Haven: two faces of the same technology
Haven's civilian machines are ordinarily nonhostile. Domestic security is constrained and normally designed for apprehension and suppression. Civilian or security hostility is contextual, not intrinsic. The Empire-facing military terror constructs are deep-strike machines, primarily expendable (except more advanced elite models), associated in the story with disproportionate suffering, disruption and damaged civilian morale and logistics. This is narrative context, not an implementation requirement for simulated harm to civilians. Preserve the contrast between the technology that supports life in Haven and its frightening military application abroad. Art Deco, elemental power and shared manufacturing language can connect both visually. The full conventional frontline military (tanks, piloted war walkers, extensive airships and other battlefield assets) is largely withheld until Book Five; do not substitute these for early terror constructs.

**Tick correction:** the Tick flies; it is essentially an intelligent missile, not a crawling drone. The Warhawk releases Ticks, not a second explosive-drone species. Do not carry forward any earlier crawling/latching Tick design or unapproved Tick subtypes.

**Mechanical soldier timing (8 December):** the separate GDD addendum `haven_mech_soldier` is deferred to Book Two for combat. Retain existing artwork and any already-approved noncombat cinematic staging; do not add Book One fights.

**Tech runner correction:** use existing construct sprites and behaviors, with layered green LED effects and/or sparks. No unique tech-runner chassis is required. Rogue constructs likewise reuse the relevant base machine.

### The Empire
Imperial forces use martial training, formations, conventional magick and trained magickal beasts. Professional soldiers fight cooperatively; irregulars are less disciplined. Regional armor, heraldry, clothing and weapon variants can share animation foundations. Treat mounted and unmounted designs as related, with appropriate rider/animal alignment. The Church of the Chain has a distinct metaphysical source: connection, community and the reinforcement of reality. Its practitioners are not inherently villains, and their Arts are especially effective against Beyond manifestations. Do not conflate the Chain with conventional elemental magick.

### Witches, demons, spirits and necromancers
Witches summon demons and spirits from other realms connected to the world, not the Beyond. They use contracts, seals and spells rather than intrinsic kinship. Their manifestations are structured and coherent: seals form, bindings activate, entities manifest. Demons and spirits are not inherently evil. Their motives and personalities vary; benevolent and neutral ones tend to inhabit places remote from human civilization, including old ruins and wild areas appropriate to their nature. They may bargain, cooperate, resent a contract or coexist peacefully. A released entity's response depends on its nature and agreement; do not hard-code automatic hostility. They sense that something is wrong with warlocks but generally cannot identify what.

Necromancers manipulate corpses, death and the spirits of the deceased. They are especially horrified by warlocks because they can perceive that a warlock's soul is outside the body, in the Beyond. This is a lore distinction, not a requirement to create soul-targeting damage rules. Necromantic creations remain distinct from eldritch manifestations even when their appearance is grotesque. Conventional magick uses structured symbolic systems and should contrast with warlock Arts.

### Wildlife and Alex's canid affinity (required gameplay rule)
Ordinary wildlife follows its own instincts, not universal aggression. Natural magickal creatures are native organisms, distinct from entities summoned from other realms. Neutral, friendly and territorial versions of creatures should be supported where appropriate. Deer is a story-critical asset: Evan shoots one; ensure hit reaction, collapse and a stable dead pose exist alongside normal behavior.

All canids instinctively trust Alex, including wolves, direwolves, dogs and other canids. They do not attack him or flee from him unless he attacks them; if he attacks, they flee rather than retaliate. Some may spontaneously follow Alex during exploration and act as temporary allies. They flee when their health reaches half. This is passive affinity, not a spell, command, permanent recruitment or conjuration. Implement this as an allegiance/behavior override over ordinary canid AI; do not assume it applies to other party members or to mechanical Hounds. Include foxes, emberfoxes, warhounds and canine Hellhounds in the rule. Alex's conjured Beyond pack has its own separate allegiance rules; do not apply the half-health wildlife retreat rule to that pack automatically. Party switching, scripted encounter precedence and companion duration/count need engineer review rather than invented rules.

### The Beyond
The Beyond frees things from the constraints of reality; avoid framing it as mere corruption. Manifested horrors can violate ordinary anatomy and geometry, exert mental pressure, and disperse when defeated without necessarily destroying the underlying entity. Keep attack tells and player responses readable even when the presentation is impossible. Use existing Sanity mechanics: the November 27 game bible says Sanity is a warlock resource, so do not silently add a universal Sanity meter to other characters; ordinary human fear, confusion and distress may be conveyed narratively or via supported statuses. Telepath warlocks explicitly deal Sanity damage and create illusions. The other Sanity effects in the roster are descriptive intents to map onto actual engine capabilities.

**Devour eligibility (8 December):** corporeal and spectral undead are eligible, as are approved demon, spirit/elemental, organic and Beyond targets, subject to normal activation conditions; purely mechanical constructs are not. Devoured servants cannot be restored during the encounter. See the behavior review for details; no new resource yields or boss eligibility rules.

Warlocks have metaphysical kinship with the Beyond; this does not make all horrors automatically friendly. Heralds have stronger relationships with manifested entities. Being Awakened does not make an NPC inherently hostile. Lost, Distorted and Unbound humans should be treated as tragic and potentially nonhostile people where appropriate. The rejected human-host archetype is excluded from the roster. Do not reintroduce it.

Alex's eldritch pack shares an antlered, semi-humanoid lycanthrope base (roughly wolf-sized Cleric Beast-like silhouette for ordinary wolves). They recognize Alex as their own, obey him, and display playful, affectionate and investigative canine behaviors. Other Heralds cannot normally command them unless Alex allows it or is incapacitated; in the latter case the pack may panic, protect him, and seek temporary guidance. Their hostility to other party members follows narrative context and Alex's wishes. Elite wolves appear only after LaCoeur captivity. Pups are scouts/companions rather than routine enemies.

**Pack Sanity economy (8 December):** Summoning wolves consumes Alex's Sanity; wolf deaths deal Sanity damage to Alex. Exact costs, death penalties, dismissal/reset and resummoning semantics remain to be decided. Pack debut is Book Two per existing catalog mapping D04; Elite wolves only after LaCoeur captivity.

### Herald manifestations and series pacing
Use the foundational Beyond roster rather than eight unrelated bestiaries. Alex (Wolf): predators, teeth, eyes, shadow and pack. Evan (Knight): pencil-sketch creations and protective manifestations; retain his established drawn aesthetic. Karvus (Prince): regal and ornamental manifestations. Aaron (Bard): infectious symbols and living narratives. Agnes (Priestess): ritual/devotional imagery. Rip (Executioner): exposed anatomy and matter transformed to flesh. Ruka (Seer): exceptionally precise coordination of conjured horrors. Helena (Scholar): shoggoths and mutable biological forms, especially her individualized pet shoggoth. These are directions for presentation, not a list of newly approved independent enemies. Book One favors recognizable monstrous shapes; later books progressively blur the distinctions among enemy, perception and environment. Do not introduce later revelations prematurely.

## 2. Catalog

Every entry below is an approved design archetype or supporting asset unless explicitly identified as a boss reference, variant, hazard, ambient creature or unsettled detail. Names and ID slugs are planning labels, not verified runtime IDs. The roster intentionally includes non-hostile entities. Avoid making every catalog entry an encounter enemy.

### Haven civilian and domestic security

#### Inspection drone

**Planning ID:** `inspection_drone`. **Role:** Basic aerial / tutorial.

**Appearance:** Small civilian hovering inspection machine; clean industrial styling.

**Behavior:** Hover, flare and shake, charge straight, stall and recover. Existing construct_drone behavior; preserve current implementation.

**Art / animation:** Hover, tell, charge, stalled/sparking, hurt, defeat.

#### Inspection drone swarm

**Planning ID:** `inspection_drone_swarm`. **Role:** Group encounter.

**Appearance:** Several inspection drones; no new body.

**Behavior:** Use the same drone behavior in a group, with readable overlapping tells.

**Art / animation:** Reuse inspection drone; encounter preset rather than distinct species.

#### Maintenance construct

**Planning ID:** `maintenance_construct`. **Role:** Basic melee / ambient.

**Appearance:** Roughly humanoid industrial chassis, interchangeable tools, reinforced arms.

**Behavior:** Slow improvised tool strikes, obvious windup and long recovery; normally nonhostile.

**Art / animation:** Tool work, idle, walk, strike, hurt, defeat.

#### Loader

**Planning ID:** `loader`. **Role:** Heavy melee / ambient.

**Appearance:** Autonomous forklift-like machine, oversized hydraulic arms and reinforced lower body.

**Behavior:** Slow punches, overhead slam and attempted grab; predictable recovery.

**Art / animation:** Lift/carry, walk, slam, grab, stagger, defeat.

#### Welder

**Planning ID:** `welder`. **Role:** Short-range controller / ambient.

**Appearance:** Welding visor and elemental tool arm.

**Behavior:** Brief heat/spark effect, then cool-down window.

**Art / animation:** Work loop, windup, heat burst, cooldown, hurt, defeat; sparks separate.

#### Sentinel

**Planning ID:** `sentinel`. **Role:** Basic security melee.

**Appearance:** Humanoid, streamlined Art Deco armor, security insignia, optical visor.

**Behavior:** Blocks, punches and electrified baton attacks; restraint-oriented by default.

**Art / animation:** Patrol, baton, block, hurt, defeat, friendly idle.

#### Marshal

**Planning ID:** `marshal`. **Role:** Heavy security melee.

**Appearance:** Larger reinforced Sentinel, substantial arms.

**Behavior:** Grapple and knockdown attempts, defensive heavy strikes; release/recovery window.

**Art / animation:** Grapple, knockdown, heavy strike, block, release, stagger.

#### Watcher (security)

**Planning ID:** `security_watcher`. **Role:** Flying security / support.

**Appearance:** Small surveillance drone with clean domestic finish.

**Behavior:** Hover, evade, telegraphed electrical pulses; normally monitors public spaces.

**Art / animation:** Hover, survey, pulse, evade, hurt, defeat.

#### Bulwark

**Planning ID:** `bulwark`. **Role:** Defensive support.

**Appearance:** Armored security construct with physical or elemental shield.

**Behavior:** Slow advance, frontal defense, shield bash and push; counter through stagger, flank or Arts.

**Art / animation:** Shield stance, walk, bash, guard break, defeat.

#### Construct gunner

**Planning ID:** `construct_gunner`. **Role:** Ranged.

**Appearance:** Existing prototype concept; domestic appearance distinct from military designs.

**Behavior:** Maintains range, stops to telegraph and fire, then recovers.

**Art / animation:** Aim, fire, recoil, locomotion, hurt, defeat; final appearance unsettled.

#### Guardian

**Planning ID:** `guardian`. **Role:** Heavy security / boss-capable.

**Appearance:** Existing dock security concept, reinforced industrial frame, large arms, internal power assembly.

**Behavior:** Heavy sweeps, charge, suppression fire, exposed machinery during stagger.

**Art / animation:** Heavy strike, charge, fire, exposed/staggered, defeat. Verify relationship to foreman boss.

### Haven human combatants

#### Street brawler

**Planning ID:** `street_brawler`. **Role:** Basic human melee.

**Appearance:** Ordinary casual clothes; existing street thug concept.

**Behavior:** Punches, kicks, hesitation, flinching and retreat; readable recovery.

**Art / animation:** Human melee base, punch/kick, hurt, fear, defeat.

#### Blade fighter

**Planning ID:** `blade_fighter`. **Role:** Fast melee.

**Appearance:** Casual street fighter with blade.

**Behavior:** Quick lunges, evasion, disengage; fragile when caught.

**Art / animation:** Reuse human locomotion; blade attacks, dodge.

#### Enforcer

**Planning ID:** `enforcer`. **Role:** Bruiser.

**Appearance:** Larger, experienced gang member.

**Behavior:** Heavy punches, kicks, grabs or improvised weapon swings; stronger stagger resistance, visible frustration.

**Art / animation:** Heavy melee, grab, stagger.

#### Gunman

**Planning ID:** `gunman`. **Role:** Ranged.

**Appearance:** Criminal carrying conventional Haven firearm.

**Behavior:** Maintains distance, aims, fires, vulnerable in close combat.

**Art / animation:** Aim, fire, recoil, retreat, hurt.

#### Tech runner

**Planning ID:** `tech_runner`. **Role:** Construct support.

**Appearance:** Human with improvised technical equipment.

**Behavior:** Operates existing constructs and temporary magitech effects; no unique criminal construct bodies needed.

**Art / animation:** Control gesture and human base; reuse existing constructs with green LEDs and/or sparks layered separately.

#### Street mage

**Planning ID:** `street_mage`. **Role:** Conventional ranged caster.

**Appearance:** Ordinary human with magical implements.

**Behavior:** Structured elemental casting; interruptible, prefers distance.

**Art / animation:** Cast, interrupt, recover; ordered geometric effects.

#### Rogue construct

**Planning ID:** `rogue_construct`. **Role:** Variant, not new chassis.

**Appearance:** Existing civilian/security construct modified by criminals.

**Behavior:** Inherits base machine behavior; distinguish faction and effects.

**Art / animation:** Reuse existing assets, optional altered plating/graffiti; green LED/spark overlays for tech runner machines.

#### Security officer

**Planning ID:** `security_officer`. **Role:** Trained human melee.

**Appearance:** Professional protective uniform and suppression equipment.

**Behavior:** Disciplined defense and coordinated combat.

**Art / animation:** Human combat base, guard, suppression attack.

#### Military operative

**Planning ID:** `military_operative`. **Role:** Advanced human hybrid.

**Appearance:** Lightweight Haven military armor, integrated magitech.

**Behavior:** Professional mixed-range combat, controlled movement.

**Art / animation:** Melee, ranged, dodge, cover/guard poses as supported.

#### Military engineer

**Planning ID:** `military_engineer`. **Role:** Support.

**Appearance:** Technical equipment and small support constructs.

**Behavior:** Repairs constructs, uses temporary shields and support effects.

**Art / animation:** Repair, deploy, shield cast; reuse existing constructs.

#### Combat mage (Haven)

**Planning ID:** `haven_combat_mage`. **Role:** Elite conventional caster.

**Appearance:** Military mage with magitech apparatus.

**Behavior:** Structured offensive and defensive casting with geometric projected effects.

**Art / animation:** Cast, ward, interrupt, recover.

### Manufactured warlocks

#### Summoner

**Planning ID:** `warlock_summoner`. **Role:** Beyond summoning.

**Appearance:** Human warlock, soft red iris glow in dark settings.

**Behavior:** Conjures approved Beyond entities, avoids direct combat; pressure escalates if uninterrupted.

**Art / animation:** Human base; shadow conjuration, distortion, interrupt.

#### Skipper

**Planning ID:** `warlock_skipper`. **Role:** Teleport skirmisher.

**Appearance:** Human warlock; spatial distortions.

**Behavior:** Teleports around arena, harasses with brief strikes, disappears and reappears with readable cues.

**Art / animation:** Vanish, appear, attack, recover; distortion overlays.

#### Telepath

**Planning ID:** `warlock_telepath`. **Role:** Mental control.

**Appearance:** Human warlock; subtle psychic effects.

**Behavior:** Deals Sanity damage and creates illusions, false enemies or misleading visual cues; vulnerable in melee.

**Art / animation:** Psychic cast, interrupt, recover; hallucination overlays.

#### Brawler (warlock)

**Planning ID:** `warlock_brawler`. **Role:** Shadow melee / defense.

**Appearance:** Human warlock with shadow-enhanced limbs.

**Behavior:** Melee shadow strikes, extended reach, shadow shield; recognizable shield and attack windows.

**Art / animation:** Shadow punch, extended strike, shield, shield break, hurt.

### Haven military terror constructs

#### Tick

**Planning ID:** `tick`. **Role:** Flying suicide construct.

**Appearance:** Small airborne construct, essentially an intelligent missile; NOT a crawling insect.

**Behavior:** Flies toward player, visible detonation tell, bursts; fragile and creates immediate combat pressure. Warhawk deploys this exact enemy.

**Art / animation:** Flight, turn, warning, burst, destroyed; no ground skitter or leg-based locomotion required.

#### Spider

**Planning ID:** `construct_spider`. **Role:** Ambush melee.

**Appearance:** Small central chassis, long articulated blade limbs.

**Behavior:** Patient stillness, sudden lunge and slashes, withdrawal and recovery.

**Art / animation:** Crouch/stillness, lunge, blade flurry, retreat, defeat.

#### Leech

**Planning ID:** `leech`. **Role:** Disruption support.

**Appearance:** Elongated segmented body, gripping appendages.

**Behavior:** Temporarily interferes with player movement or abilities; weak direct damage; possible engineering interactions.

**Art / animation:** Crawl, leap/latch, release, disruption, defeat.

#### Hound

**Planning ID:** `construct_hound`. **Role:** Pursuit melee.

**Appearance:** Mechanical quadruped, elongated body, compact sensor head.

**Behavior:** Sprint, lunge and knockdown; committed attack gives evasion/recovery opportunity.

**Art / animation:** Run, pounce, knockdown, recovery, hurt, defeat.

#### Shrike

**Planning ID:** `shrike`. **Role:** Flying skirmisher.

**Appearance:** Angular light flying construct with birdlike silhouette.

**Behavior:** Hover, ranged attacks and swoops; vulnerable when descending.

**Art / animation:** Flight, hover, swoop, fire, recovery, defeat.

#### Warden

**Planning ID:** `construct_warden`. **Role:** Area control.

**Appearance:** Broad armored machine with visible energy equipment.

**Behavior:** Creates temporary readable hazard zones and pressure; deliberate movement.

**Art / animation:** Advance, energy cast, zone effect, cooldown, defeat. Domestic lineage undecided.

#### Bull

**Planning ID:** `bull`. **Role:** Heavy shock melee.

**Appearance:** Quadruped, wedge-shaped front and heavy armor.

**Behavior:** Pause, telegraphed charge, long recovery; heavy between attacks.

**Art / animation:** Walk, brace, charge, recovery, stagger, defeat.

#### Reaper

**Planning ID:** `reaper`. **Role:** Heavy melee.

**Appearance:** Industrial, insectile, multi-limbed silhouette.

**Behavior:** Broad sweeps and rotating multi-hit attacks with exposed recovery.

**Art / animation:** Multi-limb strike, spin, recovery, stagger, defeat.

#### Wraith (construct)

**Planning ID:** `construct_wraith`. **Role:** Elite evasive.

**Appearance:** Expensive, sleek integrated chassis, fluid motion.

**Behavior:** Rapid reposition, evasive combat and sudden attacks; possible magitech concealment not settled.

**Art / animation:** Dodge, reposition, strike, recovery, optional distortion, defeat.

#### Harvester

**Planning ID:** `harvester`. **Role:** Recovery support elite.

**Appearance:** Asymmetric mobile industrial body with manipulator arms and compartments.

**Behavior:** Repairs other constructs; possible reactivation of defeated machines, pending engine design.

**Art / animation:** Move, manipulate, repair, recover, defeat.

#### Warhawk

**Planning ID:** `warhawk`. **Role:** Boss reference / aerial-ground elite.

**Appearance:** Large construct with mechanical claws and aethertech cannon.

**Behavior:** Airborne ranged/area-control phase, grounded melee phase; releases existing Tick enemies.

**Art / animation:** Flight, landing, takeoff, cannon, claw strikes, Tick release, phase transitions. Boss appendix scope.

### Imperial irregular combatants

#### Bandit

**Planning ID:** `bandit`. **Role:** Basic melee.

**Appearance:** Mismatched clothes, leather armor, scavenged sword/club/axe.

**Behavior:** Crude strikes, overextension, hesitation and retreat.

**Art / animation:** Shared human melee; weapon variants.

#### Brigand

**Planning ID:** `brigand`. **Role:** Bruiser.

**Appearance:** Experienced bandit with heavier weapons/armor.

**Behavior:** Blocks and deliberate counterattacks; heavier strikes.

**Art / animation:** Heavy weapon, block, counter.

#### Highwayman

**Planning ID:** `highwayman`. **Role:** Fast melee.

**Appearance:** Light armor and short sword or dagger.

**Behavior:** Quick strikes, evasion and disengage.

**Art / animation:** Blade attack, dash, retreat.

#### Poacher

**Planning ID:** `poacher`. **Role:** Ranged / ambient hunter.

**Appearance:** Light equipment and hunting bow.

**Behavior:** Maintains distance, draws and shoots, retreats when approached.

**Art / animation:** Bow draw/release, retreat, hunter idle.

#### Hedge mage

**Planning ID:** `hedge_mage`. **Role:** Basic conventional caster.

**Appearance:** Inexpensive staff, handwritten scrolls or implements.

**Behavior:** Simple elemental casting, less disciplined than guild mages.

**Art / animation:** Cast, interrupt, recover.

### Imperial infantry and knights

#### Levy

**Planning ID:** `levy`. **Role:** Basic infantry.

**Appearance:** Padded armor, simple spear or sword; provincial variation.

**Behavior:** Basic military movement and strikes, stronger in groups.

**Art / animation:** Shared infantry base and weapon poses.

#### Swordsman

**Planning ID:** `swordsman`. **Role:** Professional melee.

**Appearance:** Sword, mail/partial plate, provincial tabard.

**Behavior:** Disciplined strikes, defense, occasional parry.

**Art / animation:** Sword combo, guard, parry.

#### Spearman

**Planning ID:** `spearman`. **Role:** Reach melee.

**Appearance:** Professional spear soldier.

**Behavior:** Thrusts and sweeps; weaker when player closes distance.

**Art / animation:** Spear ready, thrust, sweep, recovery.

#### Shieldbearer

**Planning ID:** `shieldbearer`. **Role:** Defensive infantry.

**Appearance:** Large shield and short weapon.

**Behavior:** Frontal blocks, shield bashes, slow advance; flank/stagger/Arts counter.

**Art / animation:** Guard, bash, guard break.

#### Archer

**Planning ID:** `archer`. **Role:** Professional ranged.

**Appearance:** Military bow and provincial equipment.

**Behavior:** Readable draw and release; vulnerable in melee.

**Art / animation:** Bow draw, fire, recover.

#### Crossbowman

**Planning ID:** `crossbowman`. **Role:** Slow ranged.

**Appearance:** Crossbow and infantry equipment.

**Behavior:** Powerful shot followed by long recognizable reload.

**Art / animation:** Aim, fire, reload.

#### Man-at-arms

**Planning ID:** `man_at_arms`. **Role:** Heavy infantry.

**Appearance:** Veteran with substantial armor and heavy weapon.

**Behavior:** Deliberate powerful attacks, higher stagger resistance; recovery window.

**Art / animation:** Heavy strike, guard, stagger.

#### Knight

**Planning ID:** `knight`. **Role:** Elite defensive warrior.

**Appearance:** Heavy armor, enchanted sword and shield.

**Behavior:** Strong defense, deliberate combinations, magical equipment effects.

**Art / animation:** Sword combo, shield, parry, enchant effect.

#### Greatsword knight

**Planning ID:** `greatsword_knight`. **Role:** Elite offensive warrior.

**Appearance:** Heavy armor and two-handed sword.

**Behavior:** Wide heavy strikes, stagger pressure, weaker defense than shield knight.

**Art / animation:** Greatsword swings, windup, recovery.

#### Spellblade

**Planning ID:** `spellblade`. **Role:** Martial caster.

**Appearance:** Knight with enchanted weapon and conventional spell effects.

**Behavior:** Weapon enchantment, elemental strikes, short-range defensive spells.

**Art / animation:** Enchant, sword strikes, ward.

#### Champion

**Planning ID:** `champion`. **Role:** Miniboss-capable knight.

**Appearance:** Individualized heraldry and enchanted gear.

**Behavior:** Combines martial techniques, intelligent reactions and distinctive abilities.

**Art / animation:** Shared knight base plus bespoke moves.

### Imperial mages and Church of the Chain

#### Pyromancer

**Planning ID:** `pyromancer`. **Role:** Offensive caster.

**Appearance:** Guild mage with fire effects.

**Behavior:** Fire projectiles, bursts, temporary hazard areas; interruptible.

**Art / animation:** Cast, fire, recovery.

#### Cryomancer

**Planning ID:** `cryomancer`. **Role:** Movement controller.

**Appearance:** Guild mage with ice effects.

**Behavior:** Slows, creates barriers, fires ice projectiles.

**Art / animation:** Cast, ice barrier, recovery.

#### Storm mage

**Planning ID:** `storm_mage`. **Role:** Mobile ranged.

**Appearance:** Guild mage with wind/electric effects.

**Behavior:** Fast projectiles and bursts of magical movement.

**Art / animation:** Cast, wind movement, recovery.

#### Geomancer

**Planning ID:** `geomancer`. **Role:** Defensive caster.

**Appearance:** Guild mage with stone effects.

**Behavior:** Barriers, stone armor and localized ground eruptions.

**Art / animation:** Cast, armor, eruption, recovery.

#### Ward mage

**Planning ID:** `ward_mage`. **Role:** Defensive support.

**Appearance:** Guild mage with luminous protective geometry.

**Behavior:** Shields and reinforces allies; changes target priority.

**Art / animation:** Ward cast, maintain, interrupt.

#### Battle mage

**Planning ID:** `battle_mage`. **Role:** Elite caster / melee hybrid.

**Appearance:** Armored military spellcaster, enchanted weapon or implement.

**Behavior:** Combines conventional offensive/defensive magic and competent melee.

**Art / animation:** Weapon attacks, cast, ward.

#### Chainer acolyte

**Planning ID:** `chainer_acolyte`. **Role:** Anti-Beyond support.

**Appearance:** Junior Church practitioner.

**Behavior:** Minor protective effects and eldritch suppression; especially relevant to warlocks.

**Art / animation:** Chain invocation, ward, interrupt.

#### Chain knight

**Planning ID:** `chain_knight`. **Role:** Anti-Beyond melee.

**Appearance:** Consecrated armor and weapons.

**Behavior:** Disciplined defense, weakens Beyond manifestations; attacks especially threatening to warlocks.

**Art / animation:** Weapon combo, guard, Chain strike.

#### Inquisitor

**Planning ID:** `inquisitor`. **Role:** Anti-Art controller.

**Appearance:** Experienced supernatural-threat specialist.

**Behavior:** Temporarily suppresses Arts, disrupts summons, creates localized restrictive effects.

**Art / animation:** Seal/Chain invocation, suppression, recover.

#### High Chainer

**Planning ID:** `high_chainer`. **Role:** Elite / miniboss.

**Appearance:** Powerful practitioner with luminous interlocking chains.

**Behavior:** Substantial Chain manifestations and wards; story-specific or miniboss role.

**Art / animation:** Large invocation, ward, suppression, stagger.

### Lesser and greater undead

#### Shambler

**Planning ID:** `shambler`. **Role:** Basic undead melee.

**Appearance:** Reanimated corpse using civilian/infantry clothing variants.

**Behavior:** Slow advance, grabs, strikes and bites; little defensive behavior.

**Art / animation:** Shamble, grab, bite, collapse.

#### Revenant

**Planning ID:** `revenant`. **Role:** Coordinated undead melee.

**Appearance:** Reanimated body with retained motor skills.

**Behavior:** Runs and uses former martial techniques; can wield weapons.

**Art / animation:** Reuse human animations with undead poses and effects.

#### Skeleton

**Planning ID:** `skeleton`. **Role:** Agile undead weapon user.

**Appearance:** Animated bones held by necromantic magic.

**Behavior:** Jerky movement, weapon attacks; collapses into bones on defeat.

**Art / animation:** Walk, weapon variants, bone collapse.

#### Ghoul

**Planning ID:** `ghoul`. **Role:** Fast undead skirmisher.

**Appearance:** Hunched, elongated clawed limbs.

**Behavior:** Moves on all fours, rises to lunge and strike.

**Art / animation:** Quadrupedal movement, rise, pounce, claw.

#### Corpse swarm

**Planning ID:** `corpse_swarm`. **Role:** Small swarm.

**Appearance:** Animated hands, arms and fragments.

**Behavior:** Small crawling entities pressure movement in groups.

**Art / animation:** Crawl, strike, disperse; reusable necromantic effect.

#### Wight

**Planning ID:** `wight`. **Role:** Intelligent undead warrior.

**Appearance:** Ancient undead warrior with retained memories.

**Behavior:** Parries, evades and uses disciplined martial techniques.

**Art / animation:** Shared armored combat, spectral accents.

#### Death knight

**Planning ID:** `death_knight`. **Role:** Heavy undead elite.

**Appearance:** Damaged ancient armor, internal necromantic glow.

**Behavior:** Resilient enchanted strikes and defensive techniques.

**Art / animation:** Heavy knight combat, necromantic effect, collapse.

#### Abomination

**Planning ID:** `abomination`. **Role:** Heavy undead / miniboss.

**Appearance:** Asymmetrical creature assembled from corpses; physical anatomy still constrained.

**Behavior:** Slow broad strikes and great physical strength.

**Art / animation:** Lumber, slam, sweep, stagger, collapse.

#### Lich

**Planning ID:** `lich`. **Role:** Elite caster / boss-capable.

**Appearance:** Necromancer preserving consciousness after death; skeletal, mummified or humanlike.

**Behavior:** Necromantic spells, undead summons and wards; individualized.

**Art / animation:** Cast, summon, ward, interrupt, defeat.

### Spectral undead

#### Ghost

**Planning ID:** `ghost`. **Role:** Spectral / neutral possible.

**Appearance:** Recognizable deceased person's appearance, translucent.

**Behavior:** Drifts and manifests spectral attacks if hostile; may be a peaceful NPC.

**Art / animation:** Float, manifest, spectral strike, fade.

#### Wraith (spectral)

**Planning ID:** `spectral_wraith`. **Role:** Spectral skirmisher.

**Appearance:** Powerful spirit with obscured former identity.

**Behavior:** Briefly disappears, manifests for sudden attacks; physical resistance while incorporeal is a design option.

**Art / animation:** Float, vanish, appear, strike, fade.

#### Banshee

**Planning ID:** `banshee`. **Role:** Sound / emotional controller.

**Appearance:** Spectral figure expressing anguish.

**Behavior:** Telegraphed cries stagger/disrupt; possible Sanity effects from terror, not eldritch truth.

**Art / animation:** Float, inhale/tell, cry, recover.

#### Poltergeist

**Planning ID:** `poltergeist`. **Role:** Environmental ranged.

**Appearance:** Intermittently visible spirit with floating objects.

**Behavior:** Manipulates debris and furniture, manifests during stronger actions.

**Art / animation:** Appear, cast, fade; reuse prop assets.

### Necromancers

#### Animator

**Planning ID:** `necromancer_animator`. **Role:** Undead summoner.

**Appearance:** Ritual caster with necromantic implements.

**Behavior:** Raises lesser undead; stronger variants may restore fallen undead.

**Art / animation:** Raise, interrupt, recover; reuse undead catalog.

#### Fleshweaver

**Planning ID:** `necromancer_fleshweaver`. **Role:** Organic controller.

**Appearance:** Caster with bone/tissue manifestations.

**Behavior:** Creates or reinforces undead, uses bone armor and skeletal appendages.

**Art / animation:** Cast, armor, appendage strike, summon.

#### Soulbinder

**Planning ID:** `necromancer_soulbinder`. **Role:** Spectral caster.

**Appearance:** Ritual caster with translucent spiritual effects.

**Behavior:** Summons ghosts/wraiths, spectral attacks and bindings; evasive.

**Art / animation:** Bind, summon, spectral attack, retreat.

#### Death mage

**Planning ID:** `necromancer_death_mage`. **Role:** Offensive debuffer.

**Appearance:** Necromantic caster with ritual effects.

**Behavior:** Curses, life-draining effects and weakening projectiles; potential healing suppression.

**Art / animation:** Cast, curse, drain, recover.

#### Necromancer lord

**Planning ID:** `necromancer_lord`. **Role:** Elite / named boss-capable.

**Appearance:** Experienced individualized necromancer.

**Behavior:** Combines multiple disciplines and commands undead; Wulfric is a potential named example, not a generic sprite.

**Art / animation:** Shared necromancer base plus bespoke moves.

### Demons

#### Imp

**Planning ID:** `imp`. **Role:** Small skirmisher / NPC.

**Appearance:** Small expressive demon, optional wings/horns/tail.

**Behavior:** Quick strikes, minor projectiles and evasion; may be friendly or mischievous.

**Art / animation:** Idle, scurry/flight as appropriate, strike, cast, defeat.

#### Hellhound

**Planning ID:** `hellhound`. **Role:** Demonic quadruped.

**Appearance:** Recognizable canine with smoking fur, burning eyes or elemental markings.

**Behavior:** Lunge, bite and short magical bursts; distinct from Beyond wolves. Alex canid rule applies.

**Art / animation:** Canid locomotion, bite, magic burst, flee.

#### Gargoyle

**Planning ID:** `gargoyle`. **Role:** Armored flying melee.

**Appearance:** Winged demon with stone-like skin.

**Behavior:** Stillness, swoop, grounded claw attacks and defense.

**Art / animation:** Perch, flight, land, claw, guard.

#### Fiend

**Planning ID:** `fiend`. **Role:** Basic demonic melee.

**Appearance:** Humanoid demon, variable horns/claws/features.

**Behavior:** Aggressive melee, natural or wielded weapons.

**Art / animation:** Humanlike locomotion, claw/weapon attacks.

#### Ravager

**Planning ID:** `ravager`. **Role:** Heavy demonic melee.

**Appearance:** Large powerful demonic beast.

**Behavior:** Heavy strikes, charges and short-range magic.

**Art / animation:** Heavy locomotion, charge, strike, recovery.

#### Infernal knight

**Planning ID:** `infernal_knight`. **Role:** Elite demonic warrior.

**Appearance:** Intelligent armored demon with supernatural gear.

**Behavior:** Blocks, parries and enchanted strikes; may cooperate or resent contract.

**Art / animation:** Knight-style attacks, guard, cast.

#### Tempter

**Planning ID:** `tempter`. **Role:** Illusion controller.

**Appearance:** Intelligent demon, individualized appearance.

**Behavior:** Illusory doubles and enchantments; can bargain; not Beyond exposure.

**Art / animation:** Cast, illusion, fade, recover.

#### Archdemon

**Planning ID:** `archdemon`. **Role:** Elite / boss / NPC.

**Appearance:** Individualized powerful realm inhabitant.

**Behavior:** Unique magic and possible lesser demon command; binding difficulty varies.

**Art / animation:** Bespoke; defer to named encounter design.

### Spirits and elementals

#### Wisp

**Planning ID:** `wisp`. **Role:** Small floating spirit.

**Appearance:** Luminous orb with subtle effects.

**Behavior:** Minor projectile, guidance or illumination; may be friendly.

**Art / animation:** Float, pulse, cast, fade; color variations.

#### Sylph

**Planning ID:** `sylph`. **Role:** Fast air spirit.

**Appearance:** Light translucent form.

**Behavior:** Rapid flight, wind attacks and evasion.

**Art / animation:** Float, dash, wind cast.

#### Salamander

**Planning ID:** `salamander`. **Role:** Fire spirit.

**Appearance:** Reptilian/serpentine form partly composed of flame.

**Behavior:** Flame bursts, lunges, short fiery effects.

**Art / animation:** Slither/crawl, lunge, flame cast.

#### Undine

**Planning ID:** `undine`. **Role:** Water spirit / support.

**Appearance:** Fluid, often humanoid form.

**Behavior:** Water sweeps and protective effects.

**Art / animation:** Flow, sweep, ward.

#### Gnome (earth spirit)

**Planning ID:** `earth_gnome`. **Role:** Heavy earth spirit.

**Appearance:** Compact body of stone and earth, not a humanoid race.

**Behavior:** Slow powerful strikes, barriers and ground effects.

**Art / animation:** Lumber, strike, barrier.

#### Greater elemental

**Planning ID:** `greater_elemental`. **Role:** Elite elemental.

**Appearance:** Larger manifestation of an elemental realm.

**Behavior:** Enhanced corresponding elemental abilities; may be guardian or summon.

**Art / animation:** Reuse elemental language with larger dedicated forms.

### Witches

#### Conjurer

**Planning ID:** `witch_conjurer`. **Role:** Demon/spirit summoner.

**Appearance:** Occult scholar with books, charms and seals.

**Behavior:** Forms seal, activates contract/binding, manifests demon or spirit.

**Art / animation:** Seal cast, summon, interrupt.

#### Binder

**Planning ID:** `witch_binder`. **Role:** Control caster.

**Appearance:** Ritual specialist with restraint symbols.

**Behavior:** Seals, magical chains and temporary restrictions; effectiveness on Beyond entities not settled.

**Art / animation:** Bind, maintain, interrupt, release.

#### Hexer

**Planning ID:** `witch_hexer`. **Role:** Debuff / illusion caster.

**Appearance:** Ritual witch, personalized implements.

**Behavior:** Curses, defense reduction and distracting illusions; fragile.

**Art / animation:** Hex, cast, recover.

#### Familiar keeper

**Planning ID:** `witch_familiar_keeper`. **Role:** Paired support.

**Appearance:** Witch with a persistent contracted companion.

**Behavior:** Heals, shields and enchants familiar; familiar protects witch.

**Art / animation:** Support cast, companion interactions; reuse familiar entity.

#### Pact witch

**Planning ID:** `witch_pact`. **Role:** Hybrid caster.

**Appearance:** Witch channeling patron traits through agreement.

**Behavior:** Temporarily manifests coherent supernatural armor, limbs or elements.

**Art / animation:** Pact cast, transformation effect, attack, revert.

#### Coven elder

**Planning ID:** `witch_coven_elder`. **Role:** Elite / miniboss.

**Appearance:** Experienced ritual specialist.

**Behavior:** Complex seals, wards, powerful summons and varied witchcraft.

**Art / animation:** Shared witch base plus bespoke cast/seal.

### Passive wildlife and livestock

#### Deer

**Planning ID:** `deer`. **Role:** Story-critical passive wildlife.

**Appearance:** Realistic adult deer; antlered and antlerless variants.

**Behavior:** Grazes, startles and flees; no routine combat. Evan shoots a deer in a required scene.

**Art / animation:** PRIORITY: graze, walk, look, startled, run, hit reaction, collapse and stable dead pose.

#### Rabbit

**Planning ID:** `rabbit`. **Role:** Ambient.

**Appearance:** Small woodland/field animal.

**Behavior:** Pauses, startles and rapidly flees.

**Art / animation:** Idle, hop, run.

#### Squirrel

**Planning ID:** `squirrel`. **Role:** Ambient.

**Appearance:** Small woodland animal.

**Behavior:** Scurries, investigates, exits behind scenery.

**Art / animation:** Idle, scurry, investigate.

#### Crow

**Planning ID:** `crow`. **Role:** Ambient / symbolism.

**Appearance:** Ordinary scavenging bird.

**Behavior:** Perches, gathers near remains, flies away when approached; not always a Yarth signal.

**Art / animation:** Perch, peck, takeoff, flight, land.

#### Cow

**Planning ID:** `cow`. **Role:** Livestock.

**Appearance:** Farm animal.

**Behavior:** Feeds, walks, startles.

**Art / animation:** Idle, feed, walk, startled.

#### Sheep

**Planning ID:** `sheep`. **Role:** Livestock.

**Appearance:** Farm animal.

**Behavior:** Feeds, walks, startles.

**Art / animation:** Idle, feed, walk, startled.

#### Goat

**Planning ID:** `goat`. **Role:** Livestock.

**Appearance:** Farm animal.

**Behavior:** Feeds, walks, startles.

**Art / animation:** Idle, feed, walk, startled.

#### Pig

**Planning ID:** `pig`. **Role:** Livestock.

**Appearance:** Farm animal.

**Behavior:** Feeds, walks, startles.

**Art / animation:** Idle, feed, walk, startled.

#### Chicken

**Planning ID:** `chicken`. **Role:** Livestock.

**Appearance:** Farm bird.

**Behavior:** Pecks, walks, startles.

**Art / animation:** Idle, peck, walk, flutter.

#### Horse

**Planning ID:** `horse`. **Role:** Livestock / mount.

**Appearance:** Riding and farm animal.

**Behavior:** Feeds, walks, startles; supports mounted NPCs.

**Art / animation:** Idle, graze, walk, trot/gallop, startled, mounted alignment.

#### Dog

**Planning ID:** `dog`. **Role:** Ambient / temporary ally.

**Appearance:** Ordinary domestic canid, varied breeds.

**Behavior:** Normal animal/NPC behavior; Alex canid rule applies.

**Art / animation:** Idle, walk, run, follow, bite if allied, flee.

#### Fox

**Planning ID:** `fox`. **Role:** Ambient canid.

**Appearance:** Small elusive predator.

**Behavior:** Usually flees humans; Alex canid rule applies.

**Art / animation:** Idle, walk, run, follow, attack/flee as needed.

### Ordinary hostile wildlife

#### Wolf

**Planning ID:** `wolf`. **Role:** Pack melee / ally-capable.

**Appearance:** Ordinary realistic wolf.

**Behavior:** Lunges, bites, evades; animal self-preservation; Alex canid rule applies.

**Art / animation:** Idle, walk, run, lunge, bite, hurt, flee, follow.

#### Wild boar

**Planning ID:** `wild_boar`. **Role:** Woodland bruiser.

**Appearance:** Muscular tusked animal.

**Behavior:** Telegraphed charge and tusk attacks, stagger pressure.

**Art / animation:** Walk, brace, charge, tusk strike, flee.

#### Bear

**Planning ID:** `bear`. **Role:** Heavy wildlife.

**Appearance:** Large territorial animal.

**Behavior:** Quadrupedal movement, rises to swipe, retreats when appropriate.

**Art / animation:** Walk, rear up, swipe, roar, hurt, retreat.

#### Mountain lion

**Planning ID:** `mountain_lion`. **Role:** Ambush predator.

**Appearance:** Solitary feline.

**Behavior:** Low stalking, sudden pounce, agile melee.

**Art / animation:** Stalk, run, pounce, claw, retreat.

#### Giant constrictor

**Planning ID:** `giant_constrictor`. **Role:** Serpentine predator.

**Appearance:** Large snake from warmer provinces.

**Behavior:** Bite, body sweep, constriction.

**Art / animation:** Slither, coil, strike, constrict, retreat.

#### Viper

**Planning ID:** `viper`. **Role:** Poison hazard.

**Appearance:** Small venomous snake.

**Behavior:** Stillness, quick short-range strike, venom effect.

**Art / animation:** Coil, slither, strike, retreat.

#### Crocodile

**Planning ID:** `crocodile`. **Role:** Aquatic ambush.

**Appearance:** River/marsh reptile.

**Behavior:** Submerged movement and brief lunges; slower on land.

**Art / animation:** Swim, emerge, lunge, bite, retreat.

#### Warhound

**Planning ID:** `warhound`. **Role:** Trained animal / ally-capable.

**Appearance:** Large trained canine used by soldiers/hunters/mercenaries.

**Behavior:** Fast bite and knockdown lunge; Alex canid rule applies, including trained canids.

**Art / animation:** Reuse canid locomotion; trained idle, pounce, flee/follow.

### Lesser magickal beasts

#### Direwolf

**Planning ID:** `direwolf`. **Role:** Heavy pack predator / ally-capable.

**Appearance:** Large coherent natural wolf relative.

**Behavior:** Stronger wolf combat, possible minor innate magick; Alex canid rule applies.

**Art / animation:** Wolf-derived poses, larger dedicated art.

#### Thunderstag

**Planning ID:** `thunderstag`. **Role:** Neutral / defensive.

**Appearance:** Large deerlike creature, electrical antlers.

**Behavior:** Peaceful unless threatened; charge and static discharge.

**Art / animation:** Deer-derived gait, charge, antler discharge.

#### Emberfox

**Planning ID:** `emberfox`. **Role:** Ambient magickal canid.

**Appearance:** Fox with glowing markings and embers.

**Behavior:** Generally elusive, flame burst then flee; Alex canid rule applies.

**Art / animation:** Fox-derived movement, flame cast, flee/follow.

#### Frostfang

**Planning ID:** `frostfang`. **Role:** Cold predator.

**Appearance:** Large feline with crystalline fur and frost breath.

**Behavior:** Lunge, claw and short cold effect.

**Art / animation:** Feline movement, pounce, cold attack.

#### Stoneback

**Planning ID:** `stoneback`. **Role:** Armored bruiser.

**Appearance:** Boarlike animal with mineralized shoulder/back armor.

**Behavior:** Durable, charges and tusk strikes; directional armor.

**Art / animation:** Boar-like movement, brace, charge.

#### Giant spider

**Planning ID:** `giant_spider`. **Role:** Natural arthropod.

**Appearance:** Oversized but biologically coherent arachnid.

**Behavior:** Bites, venom and web restraint.

**Art / animation:** Crawl, bite, web, recoil.

#### Giant scorpion

**Planning ID:** `giant_scorpion`. **Role:** Armored arthropod.

**Appearance:** Large dry-region scorpion.

**Behavior:** Pincer attacks, telegraphed venomous tail strike.

**Art / animation:** Scuttle, pinch, tail windup/strike.

#### Razorwing

**Planning ID:** `razorwing`. **Role:** Aerial predator.

**Appearance:** Large bird with magickally reinforced feathers.

**Behavior:** Swoops, talons and feather projectiles.

**Art / animation:** Flight, dive, talon strike, feather cast.

### Greater magickal beasts and draconic family

#### Griffon

**Planning ID:** `griffon`. **Role:** Flying elite / mount.

**Appearance:** Feline-avian predator, trainable but difficult.

**Behavior:** Flight, dive and grounded combat; territorial or domesticated.

**Art / animation:** Ground gait, takeoff, flight, dive, landing, claw.

#### Hippogryph

**Planning ID:** `hippogryph`. **Role:** Flying mount / skirmisher.

**Appearance:** Lighter flying beast than griffon.

**Behavior:** Agile flight and diving, ground claw strikes; domesticated variants.

**Art / animation:** Ground gait, flight, dive, landing; mounted/unmounted alignment.

#### Manticore

**Planning ID:** `manticore`. **Role:** Wilderness miniboss.

**Appearance:** Large feline, scorpionlike tail, possible additional features.

**Behavior:** Melee, venomous tail attacks and ranged magical effects.

**Art / animation:** Feline gait, claw, tail strike, cast.

#### Basilisk

**Planning ID:** `basilisk`. **Role:** Petrification controller.

**Appearance:** Large reptile.

**Behavior:** Telegraphed gaze gradually petrifies rather than instant defeat.

**Art / animation:** Walk, gaze tell, gaze, recovery.

#### Cockatrice

**Planning ID:** `cockatrice`. **Role:** Small petrification skirmisher.

**Appearance:** Avian/reptilian animal.

**Behavior:** Rapid pecks, leaps, weaker petrification effects.

**Art / animation:** Walk, hop, peck, gaze/cast.

#### Chimera

**Planning ID:** `chimera`. **Role:** Hybrid elite.

**Appearance:** Variable composite anatomy, multiple heads/limbs possible.

**Behavior:** Different body parts provide distinct melee, venom and elemental attacks.

**Art / animation:** Bespoke per silhouette; distinguish tells.

#### Troll

**Planning ID:** `troll`. **Role:** Regenerating heavy.

**Appearance:** Large naturally magickal humanoid, intelligence varies.

**Behavior:** Heavy strikes, grabs and improvised weapons; regeneration; may be peaceful.

**Art / animation:** Walk, heavy strike, grab, regenerate, retreat.

#### Hydra

**Planning ID:** `hydra`. **Role:** Boss-capable regenerator.

**Appearance:** Multiheaded reptile.

**Behavior:** Alternating head attacks, broad strikes, regeneration.

**Art / animation:** Dedicated multibody animation; boss scope.

#### Lesser drake

**Planning ID:** `lesser_drake`. **Role:** Terrestrial predator.

**Appearance:** Smaller terrestrial draconic animal.

**Behavior:** Bite, claw, tail sweep; some elemental breath.

**Art / animation:** Gait, bite, claw, tail, breath variant.

#### Greater drake

**Planning ID:** `greater_drake`. **Role:** Heavy / mount-capable.

**Appearance:** Larger armored terrestrial drake.

**Behavior:** Heavy physical attacks and developed elemental abilities; wild or military.

**Art / animation:** Heavy gait, bite, tail, breath.

#### Wyvern

**Planning ID:** `wyvern`. **Role:** Flying elite.

**Appearance:** Two hind legs and winged forelimbs.

**Behavior:** Flight, dive, bites; optional venom or elemental ability.

**Art / animation:** Flight, landing, ground gait, bite, dive.

#### Dragon

**Planning ID:** `dragon`. **Role:** Rare / NPC / boss-capable.

**Appearance:** Four legs, wings, individualized innate magick and intelligence.

**Behavior:** Varies by individual; may be friendly, neutral, territorial or hostile.

**Art / animation:** Dedicated animation and named encounter design.

### Aquatic magickal beasts

#### Kelpie

**Planning ID:** `kelpie`. **Role:** Aquatic predator.

**Appearance:** Horse-like supernatural creature.

**Behavior:** Water magick, kicks and shallow-water movement; concealment.

**Art / animation:** Swim, emerge, kick, water cast; classification as beast/spirit unsettled.

#### Marsh lurker

**Planning ID:** `marsh_lurker`. **Role:** Ambush predator.

**Appearance:** Mottled amphibious creature, broad jaws, powerful forelimbs.

**Behavior:** Conceals, emerges, attacks; localized natural mist or camouflage.

**Art / animation:** Submerged, emerge, lunge, hide; not capital-M Mist.

#### Electric eel

**Planning ID:** `electric_eel`. **Role:** Aquatic controller.

**Appearance:** Large magickal eel.

**Behavior:** Localized electrical effects in water and occasional shoreline lunge.

**Art / animation:** Swim, electric tell/burst, lunge.

#### Sea serpent

**Planning ID:** `sea_serpent`. **Role:** Large aquatic / boss-capable.

**Appearance:** Enormous aquatic reptilian creature.

**Behavior:** Ship/coastal encounters; large body strikes.

**Art / animation:** Partial body above water, emerge, sweep, dive; bespoke.

### Ancient and unusual creatures

#### Treant

**Planning ID:** `treant`. **Role:** Neutral / territorial heavy.

**Appearance:** Mobile living tree organism.

**Behavior:** Slow heavy strikes, roots and conditional regeneration.

**Art / animation:** Dormant tree, awaken, root cast, strike.

#### Myconid

**Planning ID:** `myconid`. **Role:** Colony creature.

**Appearance:** Mobile fungal organism, unusual anatomy.

**Behavior:** Spores, poison, physical strikes; may be neutral.

**Art / animation:** Walk, spore release, strike, idle.

#### Crystal crawler

**Planning ID:** `crystal_crawler`. **Role:** Cave wildlife / defense.

**Appearance:** Arthropod with magickal crystal exoskeleton.

**Behavior:** Defensive crystal growth, minor elemental discharges.

**Art / animation:** Crawl, crystal guard, pulse.

#### Phoenix

**Planning ID:** `phoenix`. **Role:** Rare neutral / NPC / boss-capable.

**Appearance:** Avian fire creature with regeneration.

**Behavior:** Usually benevolent, neutral or indifferent; hostile encounter bespoke.

**Art / animation:** Perch, flight, flame, regeneration.

### Beyond lesser manifestations

#### Crawler

**Planning ID:** `beyond_crawler`. **Role:** Basic melee.

**Appearance:** Low elongated black flesh, too many limbs; human/insect approximation.

**Behavior:** Rapid crawl, impossible folding, short lunge and erratic claws.

**Art / animation:** Crawl, fold, lunge, claw, disperse.

#### Watcher (Beyond)

**Planning ID:** `beyond_watcher`. **Role:** Sanity / ranged support.

**Appearance:** Floating cluster of independently moving eyes in shadow.

**Behavior:** Tracks characters, deals Sanity damage and creates perceptual distortion; vulnerable close up. Hostile observation pressure breaks with line of sight. Approved atmospheric Watchers observe without attacking, appear behind scenery or even in safe rooms, may disappear when approached, and have no combat UI. Respect story gates.

**Art / animation:** Float, eye tracking, psychic tell, pulse, disperse.

#### Maw

**Planning ID:** `maw`. **Role:** Aggressive melee.

**Appearance:** Mobile shadow and teeth; little other anatomy.

**Behavior:** Sinks into ground, emerges for expanding bite, contracts again.

**Art / animation:** Sink, emerge, expand/bite, contract, disperse.

#### Whisperer

**Planning ID:** `whisperer`. **Role:** Mental pressure.

**Appearance:** Indistinct elongated humanoid.

**Behavior:** Slow movement, voices and gradual Sanity pressure, short-range shadow manifestation. Required: whispers target the current playable character. Evan: “You could paint the world better.” Alex: “Failure. Waste. Addict.” Echo the character's desires and insecurities. Expanded dialogue pools and selection logic remain proposed in the behavior review.

**Art / animation:** Idle, drift, whisper, shadow cast, disperse.

#### Skitterer

**Planning ID:** `skitterer`. **Role:** Small swarm.

**Appearance:** Shifting arthropod-like body, limbs reappear in different positions.

**Behavior:** Rapid erratic movement and weak strikes in groups.

**Art / animation:** Discontinuous crawl, strike, disperse; readable tells.

#### Tendril

**Planning ID:** `tendril`. **Role:** Stationary enemy / hazard.

**Appearance:** Appendage emerging from wall/floor/surface.

**Behavior:** Sweep, grab, extend, retract; reusable in unstable environments.

**Art / animation:** Emergence, tell, extend, sweep, retract, defeat.

#### Flayed Hound

**Planning ID:** `flayed_hound`. **Role:** Pursuit predator (proposed).

**Appearance:** Vaguely dog-like being of exposed muscle. Owner-approved addition.

**Behavior (proposal, pending):** Explosive quadrupedal pursuit, lunging bite/tackle, grab, circling, unnatural folding; muscular contraction/crouch telegraph. Alex's affinity with this creature remains proposed, not assumed.

**Art / animation (proposal):** Idle twitch, walk, sprint, crouch, pounce, bite, grab, stagger, disperse. No runtime ID or encounter placement.

### Beyond intermediate horrors

#### Stalker

**Planning ID:** `beyond_stalker`. **Role:** Ambush skirmisher.

**Appearance:** Tall emaciated humanoid, inappropriate joint angles.

**Behavior:** Stillness, shadow disappearance, reappearance and exaggerated melee strikes.

**Art / animation:** Idle, vanish, appear, stride, strike, disperse.

#### Many-Limbed Horror

**Planning ID:** `many_limbed_horror`. **Role:** Large melee / story-critical.

**Appearance:** Irregular arachnid-like entity with impossible appendages; Kantsville horror.

**Behavior:** Sweeping limbs, lunge and restraint attempts; impossible reach with clear warnings.

**Art / animation:** Limb idle, sweep, lunge, restrain, stagger, defeat; story-specific death as needed.

#### Mimic

**Planning ID:** `mimic`. **Role:** Disguised enemy.

**Appearance:** Imperfect civilian approximation.

**Behavior:** Initially appears ordinary, then unfolds into monstrous manifestation; hostile phase has visible tells.

**Art / animation:** Reuse civilian assets, dedicated transformation, attack, disperse.

#### Doppelganger

**Planning ID:** `doppelganger`. **Role:** Character imitation.

**Appearance:** Approximation of specific party member, subtly wrong expressions/shadows.

**Behavior:** Copies selected character actions; imperfect and readable distortion.

**Art / animation:** Reuse character animations with altered effects; transformation/defeat.

#### Hollow

**Planning ID:** `hollow`. **Role:** Beyond summoning support.

**Appearance:** Humanoid body opens onto impossible dark interior with eyes and shapes.

**Behavior:** Manifests attacks and lesser horrors from its interior; interruptible summon phase.

**Art / animation:** Open body, summon, close, attack, disperse.

#### Shrieker

**Planning ID:** `shrieker`. **Role:** Flying / Sanity pressure.

**Appearance:** Vaguely avian/batlike anatomy that changes.

**Behavior:** Swoops, cries causing Sanity pressure/stagger, eldritch bursts.

**Art / animation:** Flight, swoop, cry tell, burst, disperse.

### Greater Beyond horrors

#### Shoggoth

**Planning ID:** `shoggoth`. **Role:** Regenerating heavy.

**Appearance:** Amorphous organic mass with transient eyes, mouths and limbs.

**Behavior:** Pseudopod strikes, sweeps, shape shifts, regeneration; Helena's pet is bespoke.

**Art / animation:** Flow, appendage formation, strike, regenerate, disperse.

#### Colossus

**Planning ID:** `beyond_colossus`. **Role:** Heavy melee.

**Appearance:** Towering humanoid approximation with overlapping faces, arms and ribs.

**Behavior:** Immense strikes, local distortions and long recovery.

**Art / animation:** Lumber, reshape, slam, recovery, disperse.

#### Beholder

**Planning ID:** `beyond_beholder`. **Role:** Elite ranged / miniboss.

**Appearance:** Large floating eyes, tendrils and partial structures.

**Behavior:** Sanity attacks, illusions, distortion and eldritch projectiles.

**Art / animation:** Hover, eye cast, tendril movement, pulse, disperse.

#### The Folded Thing

**Planning ID:** `folded_thing`. **Role:** Spatial elite.

**Appearance:** Intersecting planes and impossible overlapping anatomy.

**Behavior:** Unfolds, alters apparent reach, displaces characters and manifests attacks away from body.

**Art / animation:** Fold, unfold, spatial tell, remote strike, recover.

#### Living Fracture

**Planning ID:** `living_fracture`. **Role:** Elite / encounter objective.

**Appearance:** Moving tear in reality, distorted scenery, partial eyes/appendages.

**Behavior:** Releases lesser horrors, creates unreality zones; vulnerable only in defined phases.

**Art / animation:** Fracture loop, spawn, open vulnerability, close, collapse.

#### Emissary

**Planning ID:** `beyond_emissary`. **Role:** Rare miniboss.

**Appearance:** Thoroughly Lovecraftian entity inspired by Star Spawn of Cthulhu. Owner-approved roster concept; cephalopod head, wings and clawed humanoid body proposed.

**Behavior (proposal):** Psychic presence, claw/tentacle strikes, winged ascent, projection, spatial passage, lesser summons and distortion. Detailed attacks, phases, noncombat interactions and placement pending. Rare encounter, not routine enemy.

**Art / animation:** Dedicated miniboss sheet; detailed design pending.

### Alex's eldritch wolves

#### Common wolf (Beyond)

**Planning ID:** `beyond_wolf_common`. **Role:** Pack melee / companion.

**Appearance:** Wolf-sized antlered semi-humanoid lycanthrope, elongated forelimbs and claws.

**Behavior:** Lunge, claw, bite and shadow-assisted movement; can play, rest, investigate and comfort Alex.

**Art / animation:** Quadrupedal/semi-upright gait, bite, claw, shadow movement, sit, play, affection, rest, defeat.

#### Flying wolf

**Planning ID:** `beyond_wolf_flying`. **Role:** Pack aerial.

**Appearance:** Smaller lankier antlered wolf with batlike wings.

**Behavior:** Flight, diving attacks, rapid reposition; lands to interact with pack.

**Art / animation:** Takeoff, flight, dive, landing, idle/social.

#### Brute wolf

**Planning ID:** `beyond_wolf_brute`. **Role:** Pack heavy.

**Appearance:** Much larger wolf with huge forelimbs, shoulders and heavy build.

**Behavior:** Slams, charges, sweeps; slower and less clever, playful around Alex.

**Art / animation:** Heavy gait, slam, charge, sweep, play/rest.

#### Elite wolf

**Planning ID:** `beyond_wolf_elite`. **Role:** Pack honor guard.

**Appearance:** More upright wolf in imitation Haven military coat; some carry rifles.

**Behavior:** Disciplined protection of Alex; introduced after LaCoeur captivity.

**Art / animation:** Guard, walk, melee, optional rifle poses, protective stance, social idle.

#### Wolf pup

**Planning ID:** `beyond_wolf_pup`. **Role:** Scout / companion, not routine enemy.

**Appearance:** Small antlered pack manifestation.

**Behavior:** Scouts, plays and seeks attention; cries for pack assistance when threatened.

**Art / animation:** Scurry, investigate, play, follow, distress call.

### Humans touched by the Beyond

#### Lost

**Planning ID:** `beyond_lost`. **Role:** Altered human / often noncombatant.

**Appearance:** Recognizable civilian with altered behavior and expressions.

**Behavior:** Wanders, reacts to unseen stimuli, may be hostile; many are noncombatants.

**Art / animation:** Reuse civilian sprites; disturbed idle, wander, reaction.

#### Distorted

**Planning ID:** `beyond_distorted`. **Role:** Transformed human melee.

**Appearance:** Living human with shifting limbs and features.

**Behavior:** Temporary bodily transformations augment physical attacks.

**Art / animation:** Human base, distortion transition, transformed strike, recovery.

#### Unbound

**Planning ID:** `beyond_unbound`. **Role:** Unstable awakened human.

**Appearance:** Physically unstable but potentially intelligent and aware.

**Behavior:** Rudimentary/involuntary spatial and shadow manifestations and Sanity bursts; relevant after mass Awakening.

**Art / animation:** Human base, unstable cast, spatial/shadow effects, recovery.

### Beyond environmental hazards

#### Watching walls

**Planning ID:** `watching_walls`. **Role:** Atmospheric / Sanity hazard.

**Appearance:** Eyes emerging from surfaces and following party.

**Behavior:** Atmosphere or gradual Sanity pressure when concentrated.

**Art / animation:** Looping eye overlays; no enemy body needed.

#### Hungry shadows

**Planning ID:** `hungry_shadows`. **Role:** Environmental attack.

**Appearance:** Moving darkness with teeth/claws.

**Behavior:** Telegraphed reach and manifested strikes.

**Art / animation:** Reuse shadow casting effects; reach/retract.

#### Spatial fractures

**Planning ID:** `spatial_fractures`. **Role:** Displacement hazard.

**Appearance:** Localized geometric breakdown.

**Behavior:** Warns then briefly displaces character or exposes hostile manifestation.

**Art / animation:** Distortion overlay, activation, recovery.

#### Living architecture

**Planning ID:** `living_architecture`. **Role:** Environmental / encounter objective.

**Appearance:** Breathing doors, watching walls, contracting surfaces and impossible stairs.

**Behavior:** Animated scenery or readable localized hazard/objective as level requires.

**Art / animation:** Layered environment loops and state changes.

## 3. Integration and production

- Inspect current enemy registry and AI before defining new IDs. Existing `construct_drone` is confirmed in the supplied November 27 pack; its existing behavior should remain intact unless an intentional revision is approved. Previously discussed swarm, construct gunner, street thug and foreman definitions need live verification. The Guardian is the approved dock security design; whether it is the same implementation as the foreman is unresolved. Do not silently merge them.
- Distinguish regular enemy definitions, encounter presets (e.g. drone swarm), appearance/faction variants (rogue constructs), summonable entities, noncombatant NPCs, ally behavior and environment hazards. A reusable enemy can have multiple of these capabilities. Boss references in this catalog are not completed boss designs.
- Use the content-pipeline convention: new behavior descriptions in `notes`; no invented HP, DPS, speed, cooldown, cost, spawn rate or loot numbers. The approved half-health canid retreat condition is a design exception. The old pack's fixed drone timings are existing implementation details, not a global enemy standard. Keep encounter JSON schema-compatible; the catalog JSON is a planning aid only. Use actual registered `enemy_type` values in runtime encounters. New effects require explicit support rather than fabricated keys; update schema generator, registry and validator examples when the engine changes.
- Shared AI concepts to audit: idle/patrol, acquisition, readable tell, attack, recovery, stagger/defeat, melee/ranged, hovering, summoning, temporary hazards, teleport/displacement, block/parry, healing/repair, regeneration, illusion, status effects, allegiance, temporary followers and retreat. Support summons through the same reusable definitions as encounter enemies when practical. Avoid unbounded summon/repair loops; engineer determines limits and counterplay. Keep illusion effects perceptible without making actual controls unreliable.
- Reuse base human, humanoid machine, quadruped, avian, serpentine, arthropod and amorphous animation families. Create variants through existing supported tint/overlay/equipment systems where feasible; do not assume the engine can retarget arbitrary painted sprites automatically. Distinct body shapes still need their own artwork. Provide noncombat loops for civilian machines, wildlife and friendly beings. VFX such as sparks, lights, shadow, seals, projectiles and auras should be separated where practical.
- Match the upgraded Evan reference for crisp, detailed illustrated 2D rendering. Consistent scale, facing and baseline, complete bodies, generous gaps, no text on the art, transparent or approved key-color background. Supply matching art request manifest and row/frame mapping using the current pipeline. The old pack's 128-pixel grid and older output sizes predate the art upgrade; check the live cutter/atlas spec before choosing dimensions. Do not upscale old low-detail artwork as a substitute for approved new art. Suggested standard animation groups are idle, locomotion, attack tell, attack, recovery, hurt/stagger and defeat; exact frame counts depend on approved sheets and engine timing.

## 4. Suggested phased backlog (planning, not new canon)

1. **Haven vertical slice:** audit and reuse the existing inspection drone, swarm, gunner, street thug and dock/foreman boss assets. Prioritize civilian and domestic security variants only when the actual levels require them. Tech runner variants are low-art-cost reuse.
2. **Book One story requirements:** deer (hit/collapse/dead pose), common wolf, crow, horse, basic wilderness animals; Imperial infantry/bandits where needed; Spider and Tick when encountered; Beyond Crawler, Watcher, Maw, Tendril, Stalker, Many-Limbed Horror and shoggoth when required by story. Prioritize the Kantsville horror. Alex's personal pack first emerges in Book Two per mapping D04; do not add Book One pack combat.
3. **Expanded enemy library:** conventional mages, witches, necromancers, undead, demons/spirits, other magickal beasts and additional constructs in the order actual chapters need them. Build shared behavior modules before producing many variant sheets.
4. **Later-book progression:** manufactured warlock variants and mass Awakening aftermath as appropriate; stronger Beyond manifestations, Herald-specific variants, elite wolves after LaCoeur, and finally the full Book Five frontline army in a separate design pass. Do not assume all catalog entries must appear on screen.

## 5. Open design and verification items

- Current implementation and art inventory must be checked against the live repo; this handoff has not verified them. Guardian vs. prototype foreman is unresolved.
- Warden's exact relationship to domestic security, Wraith's approved optical concealment subject to engine support, Harvester's possible reactivation, Binder effectiveness against Beyond beings, and Kelpie's realm classification are intentionally open. Optional effects and qualitative balancing in entries require engine decisions, not silent canon additions.
- Duplicate common names are intentional: domestic Watcher vs. Beyond Watcher; construct Wraith vs. spectral Wraith; construct Spider vs. natural giant spider and Beyond Many-Limbed Horror; ordinary wolves vs. Alex's manifested pack; street Brawler vs. warlock Brawler. Use scoped design IDs and map to existing runtime names.
- Generic elite archetypes and large creatures may become bosses, but named boss phases, encounter scripts, individual character design and plot details remain out of scope. No item drops, economy or item effects are finalized here.

## 6. Completed review

All 25 families and 180 roster entries are covered in [the behavior review](BEHAVIOR_REVIEW_2026-12-08.md). Flayed Hound and Emissary are approved roster additions with detailed behaviors pending. The mechanical soldier is a separate Book Two addendum. No implementation or numeric balance is implied.
