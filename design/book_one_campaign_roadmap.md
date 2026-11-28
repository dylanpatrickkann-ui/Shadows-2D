# Book One — Campaign and level roadmap

Status: brainstorming draft, v0.19 — not final-cut approved. This is a planning document, not engine data or a claim that the proposed levels are canon or implemented. Update it as level briefs are approved. Existing IDs are taken from TRACKER.csv; draft labels A1, B1, etc. are planning labels only, not registered level IDs.

## Design note — Brainstorming, not final-cut approval

This roster and the expanded campaign are a brainstorming exercise. Bosses, additional areas, game-original characters, quests, encounters, and extensions of the novel's story are being explored as possible adaptation content, not promised features of the finished game. Any of them may be revised, merged, moved, shortened, made optional, replaced, or cut entirely.

Throughout this document, **confirmed**, **approved**, **locked**, **fixed**, **mandatory**, and **gatelock** describe the current working draft and its internal progression rules only. They do not mean final-cut approval, a production commitment, or a change to novel canon. A confirmed gatelock is required only in the current proposed campaign structure. Preserve the ideas for discussion without treating the current boss count or area count as a shipping quota.

Before committing expanded content to production, review it against narrative necessity, pacing, character development, gameplay variety, and implementation/art scope. Obtain explicit author approval for final inclusion; do not promote brainstorming entries into required engine content or production tasks merely because they appear here. If a boss or area is cut, revisit associated story beats, ability unlocks and progression gates so the remaining campaign remains coherent.

## Purpose and scope

Book One is the first complete release of Shadows 2D. Haven is an extended tutorial. Act II interleaves three Imperial campaigns, Act III converges at Kantsville, Act IV pursues Rainoc, and Act V reaches the Precursor city and Gate. Subsequent releases extend the same campaign through later books.

Design constraints: one active character plus assists; switch outside combat only; full XP for all available party members; six equipped Arts; weapon-dependent ammunition; hit-based stagger; HP regeneration outside combat; persistent Sanity; Book One cap 20. Warlock utility powers are Telekinesis and Telepathy. Story events can gate entire Art trees, individual abilities and utilities independently of level. New story-essential powers should be available for the required lesson without forcing a particular optional Art investment (proposed implementation rule).

This outline deliberately avoids enemy stats, exact rewards, final room coordinates, and binding unlock levels. Those belong in the engine data and approved individual briefs.

## Area progression — boss gates

Locked design decision: progression from each main campaign area to the next is gated by a mandatory boss encounter. This provides room to expand the manuscript with game-original adversaries, local conflicts and encounters without changing its major narrative outcomes.

An area is a progression unit, not necessarily one room, dialogue scene or level file. Haven is a single boss-gated introductory area with exactly one boss. Other area boundaries are still to be defined; individual levels and the post-boss escape need not have bosses. Optional side areas may have their own bosses but must not gate the main route unless explicitly designated as required.

Proposed area rhythm: arrival and exploration → local objectives, tutorial or investigation → boss encounter → aftermath and next-area access. Bosses should test mechanics introduced in that area or previously available to its party. They may be defeated, driven off, survived against, or otherwise resolved where the story demands; the required resolution must be recorded before the onward exit opens. Never require an optional Art, absent party member, or a story-locked power to clear a mandatory gate. Avoid arbitrary fights inserted solely to fill a quota; give each boss a narrative or environmental reason to be there.

Draft boss directions (not registered enemies or approved canon):
- Haven: exactly one confirmed boss, a powerful security construct on the way to the Blue Rose. See the locked finale sequence below.
- Path A: Rainoc sparring challenge where appropriate, anomalous construct or Mist creature; test anticipation, positioning and environmental problem-solving.
- Path B: Imperial roadblock champion, predatory Mist creature or local antagonist; test mobility, openings and resource management. Rose's condition may restrict availability.
- Path C: abnormal monster or conventional hostile champion; test warding, dueling and heavy attacks, with military reports and supernatural perception providing foreshadowing.
- Act II Part 4 route finales: Evan faces the four-armed serpentine abomination (replacing the older spider creature), Alex faces Father Emilio, and Sophetia's boss is now unassigned. Gareth has moved to Sophetia's Part 2 gate. Clear order within each part is player-selected.
- Acts IV–V: further regional bosses to be developed from the pursuit and Precursor city. Preserve the confirmed narrative boss sequence below.

Proposed engine contract: each required area gate references its boss encounter and a persistent completion flag. The next-area exit remains locked until the authored encounter resolution and any necessary story conditions are satisfied. In Act II the next numbered part additionally requires all three route gates to be resolved. Checkpoint/retry behavior must avoid softlocks, preserve intended resource pressure and prevent duplicate clear rewards. Perspective switching must not reset a completed boss or allow another party to bypass its own gate. Confirm existing engine support; use current encounter/flag/exit mechanisms where possible. Apart from Haven's single-boss limit, boss counts, stats, rewards, final encounter IDs and gate flags remain unassigned.

## Confirmed narrative bosses — Book One

The following fourteen encounters are locked campaign milestones, grouped by act. The relative order of the three Act II route finales is player-selected within Part 4. Regional and optional bosses may be added outside Haven, subject to the final boss order. See [Book One boss design tracker](book_one_boss_tracker.md) for gate coverage and encounter status.

0. **Security construct — en route to the Blue Rose (Act I).** The only Haven boss. Evan, Alex, Rose and Sophetia are together when attacked. Defeating the construct triggers the Xeras cutscene and party split. No additional boss in the subsequent hangar approach.

1. **Tulio — escape from Couronne (Act II, Path A).** Evan fights Tulio during the escape. This is a narrative confrontation, not a permanent hostile faction assignment. Proposed combat identity: wind-enhanced rapier attacks, parries, lunges and agile footwork. Evan defeats Tulio; a Mist creature emerges, refuses to attack Evan and calls him kindred. Evan, Emera and Veraken escape. Preserve Tulio's later playable status.
- **Giant spider baby — Couronne (Act II, Path C).** Mandatory gatelock boss for Sophetia's first area, after Gretta encounters Tulio and Sophetia rejoins them. A Mist creature; exact arena and moveset TBD. This is distinct from the old spider encounter replaced by Evan's serpentine abomination.

- **Bandit group — Alex's first playable area (Path B).** Mandatory area-ending boss after both Couronne sections. Rose cannot fight. Alex takes a scripted heavy hit, Yarth urges him to draw deeper from the Beyond, and Devour unlocks. Alex restores health by devouring enemies and kills the bandits; he is horrified afterward. See B1 below.

2. **Four-armed serpentine abomination — Evan's Act II finale (Path A).** Replaces the spider creature in the current manuscript. Mandatory route-ending encounter. Defeating the serpent triggers a cutscene in which Veraken manifests the Chain for the first time, unlocking his Faith (Chain) tree. Exact arena remains TBD; the Chain cannot be required to defeat the serpent.
3. **Father Emilio — Alex's Act II finale (Path B).** Imperial Chainer priest and witch hunter searching for Alex. Mandatory route-ending encounter; exact arena and outcome TBD.
4. **Gareth — Sophetia's Part 2 (Path C).** Haven warlock leading a raid on the Imperial refugee caravan traveling toward Fort Arres. Summons minor abominations throughout the fight. Mandatory Part 2 gatelock; exact arena and outcome TBD. Supersedes his former Part 4 placement.
- **Mad Mage Remereux — nearby mage's tower (Act II, Path A, Part 2).** Former Imperial colleges mage who left years ago and has lost his mind. Veraken steals a silver bracelet from him at night; Evan searches for the missing boy, and Remereux attacks. Evan and Emera defeat him and return to the warlock camp. Mandatory Part 2 gate; Rainoc is impressed and commits to mentoring Evan. Exact combat mechanics and Remereux's fate beyond defeat remain open.

- **Sir Goff — Imperial pass (Act II, Path A, Part 3).** Imperial knight with magick armor defending a strategically important pass, one of several the warlocks are engaging. Mandatory Part 3 gatelock. Evan is proud to accompany the warlocks, but realizes their operation has cut off refugees' escape. That night on watch, he shoots an Imperial scout and discovers the scout is a child; the realization shatters him. Armor mechanics and Goff's fate beyond the encounter remain open.

- **The Warhawk — Fort Arres (Act II, Path C, Part 3).** Large Haven construct alternating flight and ground warfare; huge claws, exploding drone swarms and an aethertech cannon. Mandatory fortress gate. Specific phase rules and outcome TBD.

5. **Rainoc — Kantsville (Act III).** Scripted loss; Yarth intervenes. This is a required story resolution rather than an ordinary game-over. Proposed implementation: authored defeat transition, no misleading requirement to reduce Rainoc to zero HP, no accidental victory or endless retry loop. Exact controlled character, conditions for triggering the intervention, and post-fight resource state are open.
6. **Rainoc — Precursor city (Act V).** Rematch following the pursuit. Proposed design: reuse recognizable techniques from Kantsville and earlier training, with meaningful counterplay now possible. Exact outcome and mechanics follow the manuscript.
7. **Alex — the Gate (Act V).** Penultimate boss. Use the narrative version of Alex, drawing on Shadow, Time and Eldritch abilities. His combat identity should be recognizable from his playable segments. Exact phases, player character, and fight resolution remain open.
8. **Yarth — the Gate (Act V).** Final boss, after Alex. His encounter should reflect his established supernatural nature and the actual narrative outcome; do not assume that beating a gameplay encounter means killing him. Exact encounter mechanics and ending transition remain open.

**Cinematic only:** Sophetia approaches the Couronne warlock ritual and is defeated by Rainoc, who forces her back as the Mist erupts. No player control, playable fight or boss entry here. This occurs within Evan's A1 before Tulio's boss; it is distinct from Rainoc's playable scripted-loss encounter at Kantsville.

Implementation proposal: separate playable character data from authored boss encounter profiles. Reuse common abilities and visual assets where practical without making a mandatory boss depend on a player's optional Art investments, equipment or remaining resources from a playable segment. Scripted loss and other nonstandard resolutions need explicit completion conditions distinct from ordinary defeat, failure and retry. These are design requirements/proposals, not registered boss IDs.

## Enemy allegiance and targeting

Locked design rules:
- Mist creatures normally do not attack warlocks (Alex and Evan); rare exceptions exist. They do attack non-warlock party members. A warlock is not automatically a safe escort for other characters.
- Imperial forces do not attack Sophetia, but are hostile to the Evan/Emera and Alex/Rose groups in Act II. Sophetia's military affiliation is a meaningful difference between routes.
- Haven machines and Haven warlocks do not attack Evan while he is with Rainoc. This is conditional protection, not a general immunity to Haven enemies.
- Mercenaries, bandits, magickal monsters (distinct from Mist creatures), and rogue mages can attack any of the three groups.

### Imperial enemy roster

Confirmed Imperial archetypes include conventional soldiers, Chainers, battle mages and commanders. All follow the existing Imperial faction relationship rules unless explicitly overridden. Proposed combat roles:
- Soldiers: baseline physical melee/ranged opposition.
- Chainers: specialized anti-eldritch pressure, wards and binding; particularly dangerous to warlocks.
- Battle mages: conventional offensive and defensive spellcasting, elemental attacks and battlefield control.
- Commanders: elite or boss-capable leaders, coordinating troops and potentially supporting them with orders or buffs.

Exact enemy variants, ability lists, resistance profiles and stats remain unassigned. Imperial Chainers are not automatically a separate hostile faction, and ordinary battle mages are not warlocks.

Distinguish enemy identity, target eligibility, and conditional faction allegiance. Do not make every enemy hostile merely because it occupies a combat-capable room. Do not treat Light magic, Faith, or ordinary magic users as warlocks for Mist targeting. Author rare hostile-to-warlock Mist exceptions explicitly.

Route implications (draft encounter directions):
- Path A: Imperial hostility, general hostile groups and monsters, Mist threats to Emera and Veraken. Haven machines and warlocks can be encountered without attacking Evan when Rainoc is with him; they need not be combat encounters. Rainoc's consensual training fights are separately authored.
- Path B: Imperial hostility, mercenaries, bandits, rogue mages and ordinary magickal monsters. Mist creatures can threaten Rose even when they normally ignore Alex. Yarth can help identify danger without changing creature allegiance.
- Path C: Sophetia can deal with Imperial forces as contacts instead of default enemies. Mist creatures can threaten all three characters. General hostile groups and monsters remain combat candidates.

Single-active-character model requires an explicit solution for Mist threats to inactive companions. Proposed approach: use authored protection/escort or defense encounters where a non-warlock companion is physically present and targetable while the warlock is controlled, without requiring an active squad for ordinary combat. Alternatively, author the encounter for a non-warlock controlled character, or explicitly use a rare Mist exception if justified. Do not silently make all Mist creatures attack Alex/Evan to force a boss gate. Check that every mandatory boss can be resolved with the story-available party and powers.

Open targeting details: whether Sophetia's protection automatically extends to Tulio and Gretta in all situations; whether Rainoc's protection extends to Evan's companions; reactions to being attacked first; neutral-to-hostile transitions; how allegiance changes after story milestones; and how inactive companions participate in protection encounters. The exact scope of party-wide protection is not yet specified.

Engineering proposal: data-driven faction/target rules and story-conditioned overrides, with encounter-level exceptions. Evaluate target eligibility separately from room locks and boss completion. Author non-hostile interactions without automatically starting combat. These are requirements for future design and implementation, not a claim that the current schema already supports them.

## Act I — Haven

Haven teaches the controls and basic RPG systems in a relatively familiar urban environment. It ends with Sophetia kidnapping Evan and Emera and the airship plunging. Do not treat the Empire as a continuation of the same tutorial corridor: the crash changes the available parties, resources and kinds of problems.

### Existing levels (tracked)

- **prologue_party** — Alex searches for Evan at a party. Movement, conversations, exploration; rooftop ending. Already integrated and tested according to the current tracker.
- **level1_errand** — Evan travels through the city to meet Chuck. Traversal and the early drone combat baseline. Integrated and tested; several environments remain code-drawn.
- **level2_breakfast** — Breakfast with Chuck. Dialogue and character development. Integrated, partially tested; transition to afternoon_with_chuck is marked TODO.

### Remaining Haven blocks (draft scope, not a fixed chapter order)

- **Afternoon / ordinary Haven:** expand city exploration, equipment, shops, interactions and mundane combat as supported by the manuscript. Resolve the existing breakfast transition.
- **The Project:** adapt the actual story sequence; establish the relevant warlock manifestations and Sanity mechanics when they become available. Teach basic Shadow abilities and utility powers at their appropriate story moments.
- **Aftermath and early experimentation:** introduce Art choices and the character-specific Shadow forms (Claw and Blade) when appropriate. Yarth becomes available to Alex very early; do not postpone him until the Empire. Exact first-contact scene and unlock order remain to be mapped.
### Haven finale — locked sequence

1. **Road to the Blue Rose:** Evan, Alex, Rose and Sophetia travel together. Available powers and exact room layout follow the story state.
2. **Security construct boss:** a powerful security construct attacks the group. This is a game-original encounter and the first and only boss in Haven. Its defeat triggers the Xeras cutscene immediately; it is not a boss fought at the hangar or during the Project.
3. **Xeras cutscene:** the party splits. Preserve the authored character positions and narrative outcomes.
4. **Sophetia's playable escape:** control Sophetia as she makes her way to the airship with Evan captive. Fight regular security constructs along the way. Evan is not an available combat character in this segment. The playable segment ends upon reaching the hangar; there is no additional boss.
5. **Departure and crash:** preserve the established kidnapping and airship plunge that close Act I and set up the Imperial routes. Exact staging and Emera's position during the escape remain to be mapped.
   
**Rose versus Sadem:** cinematic only. Rose fires at Sadem, but her shots are intercepted. Do not create a playable duel, boss encounter or victory condition for this scene. Its precise placement within the finale follows the authored sequence.

Design proposals: the security construct can test basic combat and the group's available Arts through readable attacks and recovery windows. Sophetia's escape is an opportunity for an initial hands-on introduction to Light magick, Mana and Warding, if those powers are available at this point. The player must be able to complete both sequences with story-available abilities. Boss moveset, controlled-character restrictions during the boss, captive representation, encounter layout and cutscene implementation are not yet specified.

## Act II — The three Imperial routes

All three paths are part of the campaign, not mutually exclusive choices. Part 1 has fixed authored perspective changes; Parts 2–4 allow player-directed group switching subject to a shared progression barrier (see below). Alex and Rose's opening cinematic follows the Haven separation, but their first playable area begins only after both Evan's and Sophetia's first Couronne areas are complete. Sophetia's ritual confrontation during Evan's Couronne area is cinematic only. Path C's first playable area begins immediately after Evan's escape from Couronne, opening with Gretta. Veraken joins Evan and Emera during this act but has not unlocked the Chain. Alex and Rose remain a duo until Kantsville.

The blocks below are intentionally broad. A block can be one level, multiple rooms, a hub or several shorter levels. Names, secondary encounters and optional quests are draft design material, not additions to novel canon.

### Path A — Evan, Emera, then Veraken

Identity: investigation, creation, controlled combat and learning what is happening. Evan and Emera begin as a pair; Veraken joins their traveling group in Couronne after Evan intervenes against the guards; exact playable recruitment timing remains TBD. Rainoc serves as an in-world tutorial engine for Evan. Emera's Repair and Evan's Telekinesis and Telepathy provide different solutions; Veraken adds Steal, Survival and eventually Family assists as appropriate to story and relationships. His Faith (Chain) tree remains locked until the cutscene immediately after the serpent's defeat at the route finale.

#### A1 — Couronne: escape, docks and the Mist (approved sequence)

1. Evan and Emera escape Tulio's ship. Evan unlocks Precognition while sneaking and uses it to avoid obstacles.
2. They reach Couronne. At the docks Veraken robs them; the player must track him down.
3. Confronting Veraken leads to Imperial guards beating him. Evan fights the guards off; Evan, Emera and Veraken flee together. Veraken joins the traveling group here, not in a later area. The exact point at which he becomes selectable in combat remains TBD.
4. Cutscene only: Sophetia makes her way to the warlock ritual. Rainoc defeats her and forces her back just as the Mist erupts. No player control or playable fight.
5. Return to Evan's perspective. Veraken offers to guide Evan and Emera out of the city.
6. **Gatelock boss — Tulio (B02):** Tulio interrupts the escape. Evan defeats him; the encounter must preserve Tulio's later role.
7. A Mist monster emerges and refuses to attack Evan, calling him kindred. Evan, Emera and Veraken escape Couronne. The monster is not an additional required boss. This scene demonstrates the warlock/Mist allegiance rule directly.

Entry party: Evan and Emera. Exit traveling party: Evan, Emera and Veraken. Veraken's Chain stays locked until the serpent finale. No additional area-ending boss is assigned to the dockside guards.

Proposed design focus: early stealth and Precognition traversal, urban search, protecting Veraken, then a conventional duelist boss followed by a non-hostile eldritch encounter. Exact room map, guard encounter size, Precognition interface, selectable party timing, and Tulio fight mechanics remain open.

#### A2 — The Warlocks (approved area and boss)

- Entry: Part 2 begins after all three Part 1 gates. Evan, Emera and Veraken travel through the forest outside Couronne.
- They encounter a surviving Imperial patrol that includes a Chainer priest. He calls Evan an abomination and uses the Chain, weakening Evan. Evan does not understand what the Chain is. This introduces its anti-warlock effect from the victim's perspective; Veraken's own Faith tree remains locked.
- Rainoc kills the patrol and takes the three to his camp, introducing the other Haven warlocks.
- The warlocks' mission prevents them from calling for Evan, but they allow their fellow Havenites to stay with them. Exact mission details and the meaning/means of calling for Evan remain to be specified; do not assume extraction is available.
- Rainoc begins training Evan. This is the confirmed start of his mentor relationship. Specific lessons, exercises and permanent Art unlocks remain open.
- Proposed gameplay focus: forest traversal, the first direct lesson in Chain vulnerability, exploration and conversations at the camp, and practical training in a controlled environment. Whether the patrol confrontation is playable or cinematic, how Rainoc intervenes mechanically, and the camp's roster and layout remain undecided. The patrol is not a designated boss.
- Preserve the established conditional allegiance: Haven warlocks and constructs do not attack Evan while he is with Rainoc. Do not treat the camp as an automatically hostile combat zone.

**A2 finale — Mad Mage Remereux (B13, mandatory gatelock)**

1. The warlocks discuss intelligence about Remereux, a mage in a nearby tower who left the Imperial colleges years ago and has lost his mind. They regard him as a potential threat but expect him to leave them alone if they simply pass through.
2. Veraken only partly trusts Evan and fears being abandoned. Knowing mages tend to possess valuables, he sneaks away at night to rob the tower, taking a silver bracelet.
3. Evan discovers Veraken is missing and goes looking for him. Remereux is furious about the theft and attacks. Evan and Emera defeat the mad mage and return with Veraken to camp. The boss is a local rogue mage, not a Haven or Mist enemy.
4. Rainoc is impressed and decides to take Evan properly under his wing, building on the training already begun.
5. Later, Veraken asks why Evan helped him. Evan has no particular answer: he does not need a reason to help someone. Veraken tries to give him the silver bracelet as payment, but Evan tells him to keep it.

Narrative purpose: Veraken acts out of fear of abandonment rather than malice. Evan's rescue and refusal of payment deepen their bond without turning kindness into a transaction. Rainoc's stronger commitment to mentorship follows the victory. The bracelet stays with Veraken; do not award it to Evan as boss loot.

Proposed gameplay: track Veraken through the forest and explore the tower with Evan and Emera, then face Remereux as a conventional mage boss. Veraken's precise combat/assist availability, tower layout, spell school, moveset, rewards, encounter outcome beyond defeat, and whether the theft is cinematic or playable remain open. No Chain unlock here. Completion of the fight and aftermath resolves Evan's Part 2 gate; Part 3 opens only after all three groups clear Part 2.

#### A3 — The Imperial pass (approved area and boss; working title)

- Entry: Part 3 opens after all three Part 2 gates. Rainoc has taken Evan under his wing following the Remereux encounter.
- Mission: accompany the Haven warlocks as they engage several important Imperial passes. Evan is proud to have been brought along.
- Location: a strategically important pass held by Imperial knight Sir Goff. Its proper name, terrain and room layout are TBD.
- **Mandatory gatelock boss — Sir Goff (B14):** Imperial knight with magick armor defending the pass. Exact armor properties, moveset, victory staging and Goff's fate remain open.
- Moral reversal: Evan realizes that the warlocks' operation has cut off the refugees' escape. The mission is no longer an uncomplicated achievement in his eyes.
- Night-watch aftermath: that night Evan is on watch and shoots an Imperial scout. He discovers the scout is a child, which emotionally shatters him. The scout's fate, exact dialogue, weapon and presentation as playable or cinematic remain unspecified. Do not invent a death or a new ability unlock.
- Narrative purpose: the area contrasts Evan's pride in earning Rainoc's approval with his realization of what participating in Haven's war entails. His prior protection of Veraken gives the revelation particular emotional weight.
- Proposed progression: the mandatory gate includes the boss and its required narrative aftermath before the group's Part 3 completion. No new ability unlock is confirmed. Any additional training, side quests, party availability and exact sequence of the refugee revelation relative to the boss need author approval.

#### A4 — Investigation and experimentation

- Main objective: follow the narrative lead toward Kantsville.
- Gameplay proposal: investigate an Imperial settlement or roadside site, read physical evidence with Emera, consult people, and use Evan's available perception/Sketch techniques.
- Optional: a damaged mechanism, hidden room or artifact whose significance may become clearer in another route.
- Encounter design: a defensive fight or puzzle rewarding preparation rather than pure damage.
- Exit: party has the required information and route to Kantsville.
- Confirmed route finale: four-armed serpentine abomination. It replaces the older spider creature. Defeating it immediately triggers Veraken's first Chain manifestation cutscene and unlocks Faith (Chain). Precise placement at the convergence boundary remains to be mapped.

A2's narrative premise and Remereux gate are approved; A3's pass mission, Sir Goff gate and night-watch incident are approved; A4 content remains provisional apart from the confirmed serpent gate; Rainoc's instruction can span several blocks rather than a single training level.

### Path B — Alex and Rose

Identity: survival, infiltration, opportunism and scarce resources. No third playable party member before Kantsville. Yarth is a recurring tutorial presence and reconnaissance asset, not a normal playable character. Rose becomes playable at the opening of B2 and supplies Lockpick, Stealth, Firearms and Blades thereafter; Alex supplies shared warlock utilities and his individual Shadow, Time and Eldritch manifestations.

#### B0 — Imperial arrival (cinematic only)

Alex and the injured Rose reach the Empire using their stolen airship, which they discard and disguise. Yarth directs them toward the nearest village. Alex promises that he will find Evan. No playable traversal, combat, or boss in this opening scene.

#### B1 — Village and surrounding countryside (approved first playable area)

- Entry: both Evan's and Sophetia's first areas in Couronne must be completed. Another Alex/Rose cutscene precedes control returning to Alex. The exact dialogue remains to be authored.
- Available character: Alex only in combat and exploration; Rose is injured and cannot fight. She remains his traveling companion and conversation partner. Do not require her combat skills or utilities in this area.
- Environment: a village/town hub, nearby forest and farms. Proper name, room map and optional content TBD.
- Main objective: obtain supplies and intelligence to continue the mission and find Evan.
- Character arc: Alex tries to pretend he is in control and Rose is his hostage. His performance is unconvincing; she recognizes the frightened young man underneath. Conversations should preserve this dynamic rather than treat Rose as a genuinely intimidated prisoner.
- Yarth provides navigation/reconnaissance; specific optional discoveries TBD.

**Gatelock boss — bandit group (B10 in the boss tracker).**

1. A group of bandits confronts Alex and Rose, intending to rob and enslave them. Rose cannot fight.
2. During the encounter Alex receives a scripted heavy hit.
3. Yarth speaks to Alex and encourages him to draw deeper from the Beyond.
4. Devour unlocks during this fight. Alex uses it to restore his health and slaughter the bandits.
5. Victory triggers the aftermath, in which Alex is horrified by what he has done. This ends Alex's first section.

Implementation proposals: stage the bandits as one multi-enemy boss encounter, with a readable tutorial transition and a nonlethal scripted damage event that works regardless of entry HP. Provide enough opportunity to use Devour to recover without requiring a particular optional Art build. Exact health change, enemy count, phases, resource balance, retry behavior and tutorial controls are not yet decided. Do not unlock Devour in an earlier encounter.

#### B2 — Second village (approved area premise; boss TBD)

- Entry: after the bandit encounter, Yarth continues guiding Alex and Rose toward Evan. They reach the next Imperial village.
- Opening character scene: Alex feels horrible about the bandits and thinks he is a monster. He tells Rose she should go, all but apologizes, and gives her the gun. Instead of leaving, Rose offers him a partnership. She recognizes that he is not a bad person despite his intimidating front.
- Confirmed recruitment: returning Rose's gun unlocks her as a playable party member alongside Alex. Do not allow her to fight in B1. Her precise injury/recovery mechanics remain TBD.
- Main objectives: earn enough money and obtain enough supplies to continue their journey. The exact money threshold, supplies, economy and acquisition methods are not decided.
- Gameplay opportunities (proposed): village jobs, optional discoveries through Yarth, and introductory opportunities to use Rose's combat and utility abilities. No specific side quest or encounter is approved yet.
- Gatelock boss: unassigned. This is a required main-area gate, but the boss identity, location, motivation and mechanics are open.
- Exit: complete the supply/money objectives and resolve the mandatory boss gate; precise ordering and transition TBD.

#### B3 — Hunger and the cost of power

- Main objective: survive the next narrative obstacle or encounter.
- Gameplay proposal: let Alex experiment further with Devour, already unlocked in the first area's bandit boss; healing on eligible kills costs Sanity while the toggle is active. Teach the temptation of low-Sanity damage bonuses without mandating Breakdown.
- Optional: Yarth-directed anomaly or discovery, with a meaningful reward and an authored consequence when appropriate.
- Exit: progress toward Kantsville while maintaining persistent Sanity and resources.
- Note: this is a proposed gameplay block, not a required new plot event; it can be folded into B1/B2.

#### B4 — Medicine for Rose

- Story anchor: Alex discovers Time Stop while trying to obtain medicine for Rose.
- Main objective: obtain medicine and return to Rose.
- Gameplay proposal: present an obstacle that motivates the first manifestation of Time Stop; teach activation and its Sanity cost in a controlled story context.
- Constraint: the required story action must work regardless of previous Art choices; exact cost, duration, recovery and behavior during Breakdown need engineering/balance approval.
- Exit: the narrative medicine objective resolves, Time Stop availability is recorded, and the duo continues toward the convergence.
- Note: align Rose's condition and the timing of the scene with the manuscript; do not introduce a cure or change its outcome without approval.

#### B5 — Arrival at Kantsville

- Main objective: reach the authored refuge and establish Rose's situation.
- Gameplay proposal: a tense traversal or encounter with limited supplies and increasing evidence of Mist disruption.
- Exit: Alex and Rose remain the only members of this route until the Kantsville meeting.
- Confirmed route finale: Father Emilio, a Chainer priest and witch hunter searching for Alex. Exact placement relative to the medicine sequence and arrival remains open.
- Note: B4/B5 boundaries and ordering must follow the actual medicine scene; the medicine block may itself occur in Kantsville.

### Path C — Sophetia, Tulio and Gretta

Identity: conventional Imperial adventuring, institutional access and magickal investigation. First playable area opens immediately after A1; the preceding ritual confrontation is a cutscene. Sophetia is an Imperial mage with military contacts and sensitivity to eldritch disruptions. Gretta may also sense disturbances through her ancestral connection (proposed implementation). Tulio's Charm provides a different social route. No warlock or Engineer abilities are available in this group.

#### C1 — Couronne: city overrun (approved first playable area)

- Entry: immediately after Evan, Emera and Veraken escape Couronne at the end of A1. Rainoc's defeat of Sophetia and the Mist eruption have already occurred in a cutscene.
- Opening playable character: Gretta, fighting off Mist creatures as the city is overwhelmed.
- Gretta encounters Tulio, who joins her. Sophetia rejoins them following her loss against Rainoc. The group assembles during this area.
- Main threat: Mist creatures overrunning Couronne. Normal Mist targeting applies; all three characters are non-warlocks.
- **Gatelock boss — giant spider baby (B11 in boss tracker):** giant juvenile spider-like Mist creature. This is a distinct encounter from the superseded spider creature in Evan's finale. Resolve the boss gate to complete C1.
- Exit: both A1 and C1 are complete, allowing the next Alex/Rose cutscene and B1.
- Open design details: exact routes through the city, recruitment/selectable timing for Tulio and Sophetia, ordinary creature roster, boss arena, attacks, victory staging and rewards. Proposed gameplay focus: Gretta's anti-eldritch combat, followed by opportunities to use Tulio and Sophetia once available.

#### C2 — Refugee caravan to Fort Arres (approved area and boss)

- Entry: Part 2 opens after all three Part 1 gates. Sophetia, Tulio and Gretta join a refugee train heading toward the Imperial garrison at Fort Arres.
- Narrative premise: despite Sophetia's efforts to avert it, war has begun. Couronne's catastrophe has displaced civilians; reaching safety is the immediate priority.
- Main objective: reach Fort Arres while protecting the refugees. Obtain food, supplies and medicine for the caravan.
- Investigative objective: Sophetia must make sense of the warlock ritual she witnessed in Couronne. The exact evidence, conversations and conclusions are to be authored; do not presume she already understands its purpose.
- **Gatelock boss — Gareth (B09):** a Haven warlock attacks the refugee train. He summons minor abominations throughout the fight. Resolve the raid and complete the group's Part 2 gate; the next part remains locked until Evan and Alex also clear Part 2.
- Proposed gameplay: traveling caravan as a recurring hub, supply-gathering stops, civilian protection encounters and investigation through Sophetia's military contacts or supernatural perception. Exact route map, resource thresholds, optional quests, refugee damage/failure rules, boss arena, outcome and rewards remain open.
- Fort Arres is the destination; exact placement of the boss relative to arrival remains TBD.

#### C3 — Fort Arres (approved area and boss)

- Location: an Imperial fortress guarding a vital crossroads. Sophetia, Tulio and Gretta arrive after their Part 2 refugee-caravan journey and the shared stage transition.
- Lord Maginot rules the fortress. He is an incompetent aristocrat, largely kept functional by his more capable advisers: Waerlyn, a mage of the Sealord Order, and Captain Orlonnes. Both are reasonable and intelligent.
- Political theme: the Empire has a systemic problem with incompetent and arrogant aristocrats relying on much more capable commoners. Fort Arres is an opportunity to demonstrate this through its leadership and the work of its defenders, without making every Imperial figure incompetent.
- Main objective: prepare the fortress for an incoming attack by Haven soldiers and constructs.
- Proposed gameplay opportunities: consult the two capable advisers, inspect defenses, gather intelligence, secure supplies, help defenders prepare, and resolve obstacles caused by Maginot's decisions. Sophetia's Imperial status and military contacts provide access; Tulio and Gretta can contribute through their own established abilities. Exact tasks, character interactions, siege staging and whether preparations affect the subsequent battle are not yet approved.
- **Mandatory Part 3 gatelock boss — The Warhawk (B12):** large Haven combat construct alternating between flight and ground warfare. Confirmed weapons: huge claws, exploding drone swarms, aethertech cannon. Proposed combat identity: aerial bombardment and ground-based melee, with readable opportunities for all three characters to deal damage. Exact flight/landing timing, drone behavior, cannon effects, arena, siege outcome and onward transition remain open. Do not assume a warlock participates in the attack.

#### C4 — Finding Alex

- Story anchor: Sophetia, Tulio and Gretta encounter Alex in the Kantsville sequence.
- Main objective: follow the appropriate lead and reach the meeting.
- Gameplay proposal: use the final stretch of their route to pay off the institutional and supernatural investigation.
- Exit: hand off to the authored Alex/Rose reunion sequence in Act III; do not merge all eight prematurely.
- Part 4 gatelock boss: unassigned. Gareth is now the Part 2 boss, not the route finale.

## Interleaving and convergence — locked Act II progression

Act II has four numbered parts, each containing one main progression area/gatelock encounter per route. These are synchronized campaign stages, not twelve sequential levels. A part may contain multiple rooms or level files. The old draft block labels must be reconciled to this structure as their content is approved; they do not authorize additional numbered parts.

### Part 1 — fixed order

1. Alex and Rose's Imperial arrival cinematic.
2. Evan I: ship escape, docks, Veraken, cinematic defeat of Sophetia by Rainoc and the Mist eruption, Tulio boss and escape.
3. Sophetia I: Gretta opens, Tulio and Sophetia join, giant spider baby boss.
4. Alex I: second Alex/Rose cinematic, countryside exploration, bandit boss, Devour unlock and aftermath.

No free group switching in Part 1. All three first-area gate resolutions are necessary before Part 2 begins.

### Parts 2, 3 and 4 — selectable groups, shared stage gate

- The player may actively switch among the three groups while they have unfinished areas in the current numbered part. Clear the groups in any order; a player need not finish an area before switching away from it.
- Resolving a group's mandatory gatelock boss and required aftermath marks that group's current part complete. The player must switch to an unfinished group; the completed group cannot begin its next part early.
- After the second clear, continue with the remaining unfinished group.
- Only when all three groups have completed the current part does the next numbered part open for all of them.
- Part 4 is the end-of-act stage: Evan's serpent (and Veraken's Chain unlock), Alex's Father Emilio, and Sophetia's as-yet-unassigned finale boss. Their clear order is player-selected. All three completions are required before Act III convergence.

Example: Alex II → Evan II → Sophetia II is valid, as is any other clear order. Switching between unfinished Part II groups midway is also permitted. Alex III is unavailable until all three Part II gates are resolved.

Implementation proposal: retain a shared current-part index plus a completion state and suspended progression snapshot for each route. Persist available party, position, quest progress, resources and encounter state as appropriate. Determine the selectable groups from the unfinished routes in the current part. Trigger the shared transition once after the third clear; do not replay boss rewards or advance twice on save/load. Preserve the existing restriction on switching active party members during combat. Exact group-switch UI, permitted switch locations/combat restrictions, checkpoint handling, inventory sharing and whether completed areas can later be revisited remain undecided; do not silently impose extra restrictions. Script cross-route events so arbitrary completion order cannot cause contradictions or softlocks.

Keep Alex and Rose isolated from the other playable groups until Kantsville. A and C may exchange information indirectly without meeting where supported by the story. The convergence transition must respect all three Part 4 outcomes regardless of order.

### Act III — Kantsville

Story anchors: Sophetia, Tulio and Gretta find Alex; Alex leads them to Rose; Evan, Emera and Veraken rejoin the others during the confrontation. Veraken's first Chain manifestation is a cutscene triggered by defeating the Act II serpentine abomination; it unlocks his Faith (Chain) tree. The current manuscript's four-armed serpentine abomination replaces the older spider-like creature and is confirmed as Evan's Act II final boss. Preserve the revised encounter's narrative resolution and Evan/Alex reunion; do not count the serpent again as a separate Act III boss. Do not assume all eight are freely playable immediately or permanently after a cutscene if the story dictates otherwise.

Draft blocks: arrival and search; reunion at the Honeyed Ham; aftermath or continuation of the Act II serpentine abomination confrontation (precise boundary TBD); Veraken's post-serpent Chain manifestation/unlock and Gretta's explanation (do not repeat the unlock); the required scripted loss against Rainoc followed by Yarth's intervention; aftermath and party regrouping. Exact relative ordering, controlled characters and encounter transitions require chapter mapping.

### Acts IV–V — Later outline only

Act IV: pursuit of Rainoc toward the Gate; leverage the reunited group's utilities, new Faith abilities and distinct combat builds.

Act V: Precursor city (Rainoc rematch), Gate climax (Alex as penultimate boss, then Yarth as final boss) and fallout. Preserve the manuscript's character-specific events and forced perspective changes. Book One ends here; later-book campaigns are not in this production scope.

## Exploration and information design

Information is a reward and a route-opening tool. Each route has a different way of learning things.

- **Alex/Rose:** Yarth's authored reconnaissance reveals hidden areas, optional quests or threats; telepathy, Lockpick and infiltration reveal additional information. Active scouting/crow camera and communion interface are proposals, not required for the first implementation. Yarth should be useful and selective, not automatically expose every secret.
- **Evan/Emera/Veraken:** Rainoc's instruction, psychic perception, physical evidence, engineering and Steal. Sketch provides creation-based puzzle solutions once unlocked. Do not use Veraken's Chain before its story gate.
- **Sophetia/Tulio/Gretta:** Imperial military contacts, Arcane sensitivity, social information through Charm and possible ancestral sensitivity. Treat official reports as perspectives, not necessarily the complete truth.

Optional cross-route investigation example (draft): a missing watchtower patrol is reported to Sophetia; Yarth notices a strange presence beneath a tower; Evan's group finds matching evidence. Each discovery is independently optional. If approved, global discovery flags allow a later conversation or side quest at convergence. Do not require every optional branch to complete the main plot.

## Level brief format for follow-up design

For each approved level, write a brief in the corresponding content/levels/<level_id>/ folder, following repository conventions. Use levelN_name for registered IDs; obtain the next unique number through the existing workflow rather than assigning IDs here.

Each brief should cover:
1. Canon anchor and entry/exit story state.
2. Available party, controlled character restrictions, enabled and disabled powers.
3. Main objectives, room sequence, optional routes and rewards (descriptive until balanced).
4. Tutorial lesson or gameplay focus; mentor dialogue and perception triggers if relevant.
5. Encounters and enemy behavior notes; state faction allegiance, eligible targets, any story-conditioned protection or explicit exceptions, and identify the area-ending boss, its narrative role, available counterplay, required resolution, and next-area gate where applicable. No combat stats authored in the brief.
6. Required flags, checkpoints, dialogue/scenes, art requirements and missing engine support.
7. Acceptance tests: mandatory objectives reachable with story-available abilities, optional content not required, transitions preserve state, required boss gates cannot be bypassed, conditional hostility and target eligibility work, boss retry/completion is consistent (including scripted defeat without game-over), Act II part advancement requires all three route completions and supports every permitted order, and no softlocks from build choices.

## Integration dependencies and open decisions

The existing content format supports rooms, exits, dialogue, encounters, conditions/effects and flags. Use those where sufficient. Any unsupported behavior is a TODO/request for Claude, not an invented schema key.

Potential engineering needs: multiple independent party snapshots, shared part barrier and forced handoffs after boss completion, player-directed group switching in Parts 2–4, authored perspective changes, recruitment and party merging, independent Art tree locks, availability-filtered Family assists, contextual tutorial triggers and optional information discoveries. Confirm which features already exist in the engine before implementation. Separate inventory per route and merging on reunion are proposals; XP handling during splits, recruitment level floors and catch-up rules need confirmation. Preserve the locked full-XP rule for currently available party members; do not assume absent groups gain XP.

Open content questions: exact chapter-to-level mapping within the locked four-part structure; first Yarth contact and remaining warlock unlock sequence; Rainoc lesson order; Veraken's selectable combat unlock timing; the medicine sequence and Kantsville transitions; names and geography of optional areas. No new level files, flags or engine data are registered by this roadmap.

## Next design pass

Current collaborative design focus: Evan's first Couronne sequence is approved, including Veraken's introduction and Sophetia's cinematic ritual defeat. Sophetia's C1 is also approved: Gretta opens, Tulio and Sophetia join, and the giant spider baby gates progression. Next develop the post-Couronne areas. Alex and Rose's B1 and bandit gatelock are approved; B2 premise and Rose's recruitment are approved, but its boss and B3 remain open. Develop the other routes and revisit these gaps later. Evan's and Alex's Part 4 gates remain fixed. Sophetia's C2 refugee caravan to Fort Arres and Gareth gate are approved; her Part 4 boss is reopened. C3 at Fort Arres is approved: Lord Maginot rules the fortress with guidance from Waerlyn (Sealord Order mage) and Captain Orlonnes; prepare for a Haven soldier/construct attack. C3's Warhawk boss is confirmed. Evan's A2, The Warlocks, is approved: forest patrol, Chain exposure, Rainoc's rescue and camp, start of training, and Mad Mage Remereux's tower as the finale. Veraken steals a silver bracelet and Evan rescues him; Rainoc commits to mentorship. Evan's Part 3 pass mission and Sir Goff gate are approved: Evan proudly joins the operation, realizes the refugees' escape is cut off, and is shattered after shooting a child scout on night watch. Alex's Part 2 and 3 gates plus Sophetia's Part 4 gate remain unassigned. Remaining exact area names and intermediate boss identities await author input; do not treat existing draft blocks as approved geographical areas.

Develop the next Haven level from the existing breakfast transition, then map the crash-to-Kantsville chapter beats to these three routes. Approve a small set of representative Act II briefs (one from each route) before producing their room JSON, dialogue and art requests. Update this roadmap as scope becomes clearer.
