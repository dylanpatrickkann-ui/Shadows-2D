# Hub and Side Quest Design — Book One

**Status: living design workspace, 2026-12-09.** This document develops playable hub layouts and individual side-quest flows from the existing Act II outline. It is not a replacement campaign outline, a second quest register, or engine content. New design ideas are [P] until Dylan approves them; [A] refers to previously approved decisions and [C] to manuscript canon. Unresolved decisions remain unresolved.

## 1. Sources of truth

- [Mardenne hub outline](mardenne_hub_outline.md): fifteen regional hubs, 76 quests, approved story outcomes and route-wide companion beats.
- [Five-hub structure](mardenne_five_hub_structure.md): regional progression and route identities; where superseded, use the detailed hub outline.
- [Production register](production/units.csv): stable unit IDs and implementation status.
- [Production brief template](production/brief_template.md): implementation-ready unit handoff.
- [Decisions](decisions.md) and [open decisions](production/open_decisions.json): questions that must not be resolved implicitly.
- [Exploration and rewards](../rules/book-one-exploration-rewards.md) and [economy/progression](../rules/book-one-economy-progression.md): item placement, XP and economy constraints.

After approval, reconcile changes into the appropriate source of truth and individual production briefs rather than maintaining competing quest descriptions here. No new registered IDs or runtime content are created by this workspace.

## 2. Design intent [P]

Hubs should feel like inhabited places, not menus connecting combat arenas. A player should learn the local situation by walking through a settlement, speaking to people, observing activity and following leads. Side quests may be funny, mundane, unsettling, investigative, emotional or combat-heavy. They need not all end in a boss.

Each route should have a distinct everyday rhythm:

- **Evan:** return to a military camp, speak to Rainoc, Case and Mays, spend time with Emera and Veraken, and encounter civilians in nearby settlements. The tension is between military utility and ordinary human needs.
- **Alex:** make ends meet, care for Rose, navigate unfamiliar Imperial customs and learn to use powers under Yarth's influence. Village work and humor should contrast with his growing supernatural predatory instincts.
- **Sophetia:** investigate disturbances, work with institutions and local residents, aid refugees and pursue Rainoc. Her authority opens doors that are closed to Alex, without making the Empire or its people monolithic.

Prefer reuse of room kits, props, enemy families and animation sets, but change room purpose, population, lighting, dialogue and quest state to distinguish locations. Do not require a new bespoke mechanic merely to make a quest unique.

## 3. Hub catalog [A: existing outline]

These are the existing route slots, not new hub registrations. Full quest rosters and outcomes remain in the outline.

| Tier | Evan | Alex | Sophetia |
|---|---|---|---|
| 1 | E1 First Camp (Couronne) | A1 Alainne | S1 Refugee Camp |
| 2 | E2 Second Camp (Ostet) | A2 Calais | S2 Ardenne |
| 3 | E3 Third Camp (Hope's Crossing) | A3 Abandoned Geralt Manor | S3 Fort Grossir |
| 4 | E4 Camp Four (settlement TBD) | A4 Bellereve | S4 Valcroix |
| 5 | E5 Fifth Camp (Veyrac) | A5 Mireval | S5 Captain Monte's Encampment |

Tiers are binding [A 2026-12-26]: any order inside a tier, but nobody enters hub N+1 before all three leads have finished hub N. Three playable leads only; route knowledge and inventory remain separate. Preserve the level cap, power schedule, mandatory story gates and established boss resolutions. Optional encounters must not become mandatory for viable progression. Exact first-hub sequencing and departure behavior remain open where the existing documents say so.

## 4. Regional layout and side-quest principles [P]

- Give each region an identifiable home base, a clear main-story lead, optional leads encountered naturally, and readable routes to adjacent areas.
- Use short return paths and shortcuts when practical; avoid forcing repeated walks through empty rooms.
- Make quests discoverable through NPC routines, overheard exchanges, visual clues, exploration and companion requests, not exclusively quest boards.
- Allow optional quests in different orders wherever the story permits. Show which pending activities become inaccessible before the irreversible regional finale, subject to approval of the departure interface.
- Keep one-time rewards, quest completion and boss flags persistent. Follow existing ordinary-enemy respawn and rest/checkpoint rules.
- Include small ordinary details: changing NPC barks, shops, camp work, children playing, meals, livestock, and visible consequences of completed tasks where appropriate. Keep recurring companion beats on the mandatory story path.
- Rewards should fit the activity (payment, supplies, equipment, information or a meaningful character moment). Use approved catalog and economy rules; do not specify combat numbers or require farming.

## 5. Hub design sheet (copy per hub)

- **Hub ID / name / status:** existing register ID and [C/A/P] source.
- **Entry state:** preceding unit, party, available powers, reveal restrictions, arrival cinematic.
- **Identity:** atmosphere, visual motifs, regional culture, local conflict and differences from adjacent hubs.
- **Home base:** rest/checkpoint, companion positions, merchants/services, major quest contacts.
- **Room graph:** named rooms, connections, exits, critical path, optional branches and return shortcuts.
- **Population:** NPC roles, routines, barks, faction attitudes, state changes.
- **Quest table:** existing quest ID, title, source, mandatory/optional/TBD, discovery, destination, resolution, reward category.
- **Departure:** mandatory prerequisites, boss outcome, warning, closed locations and next story state.
- **Asset plan:** reuse candidates, new backgrounds/props/sprites, cinematic requests.
- **Dependencies:** engine capabilities, flags, unresolved decisions and acceptance tests.

## 6. Side-quest design sheet (copy per existing quest)

| Field | Design notes |
|---|---|
| Unit ID / title / status | Use production register; distinguish approved beats and proposals. |
| Purpose | Character, worldbuilding, teaching, exploration or reward goal. |
| Discovery | Who/what starts it, where, and under what story conditions? |
| Entry | Required flags, available abilities, companions and other prerequisites. |
| Playable sequence | Arrival → exploration/dialogue → challenge → resolution → return if needed. |
| Alternatives | Optional powers, routes or dialogue; preserve approved outcomes. |
| Encounters/puzzles | Enemy behavior, targeting, telegraphs, retry/failure handling; no numeric tuning here. |
| Consequences | Persistent completion, NPC response, environment changes, no duplicate rewards. |
| Rewards | Category and candidate approved item; amounts TBD by balance rules. |
| Art/audio | Reuse first; list only genuinely missing assets after checking current coverage. |
| Integration | Existing or proposed flags, room/destination references, engine blockers. |
| Acceptance | Reachable in correct story state, cannot softlock, can retry, completion persists. |

## 7. Initial design queue [P]

Suggested order: flesh out the three first hubs as a production pilot; then compare their second hubs, where the leads' abilities and roles diverge. The following are layout suggestions, not approved maps or new quests.

### E1 — First Camp

Existing outline: Rainoc sparring, Case's lost drone, Mays's elemental ashes, Ruins of Couronne, Conjuration Site.

Proposed room graph: camp clearing connecting training ground, technical workspace and sleeping area; woodland fork connecting drone/elemental areas and routes into Couronne; ruin streets leading to the abandoned temple. Reuse the Couronne environment where feasible. Keep the conjuration evidence ambiguous to Evan and avoid revealing responsibility for the Mist early. Decide how the blindfold trial and sparring relate before finalizing the exit flow.

### A1 — Alainne

Existing outline: Gathering supplies, A Hunter's Instinct, Missing locket, More Ore, A “Hard Day's Work”, Something in the Dark.

Proposed room graph: inn and village street with market/blacksmith, farm approach and forest fork toward the ore path and cave. Rose remains a person Alex cares for and increasingly depends on, not a quest dispenser. Keep the bandit encounter and first Devour in the authored sequence; settle the supply target and departure sequencing before locking the map.

### S1 — Refugee Camp

Existing outline: Scavengers, Illness of the Mind and Soul, The Leylines, Forearmed, The Corpse Taker.

Proposed room graph: camp entrance, medical/supply area and refugee shelters leading into a reusable but route-specific Couronne ruin network; branch to annex, barracks and cathedral. Show needs and personalities among survivors. Decide the placement of the Scavengers boss relative to other excursions; do not invent mandatory status for the remaining quests.

### Hub 2 — next comparison pass

| Hub | Existing design anchors | Candidate spatial focus [P] |
|---|---|---|
| E2 Ostet | Precognition; A Piece of Home precedes Orders are Orders; optional Dead Signal, Touch of the Mist, Haunter of the Dark | Camp, village bakery/clothes, woodland branches, ruined wizard tower, grove, cave and relay approach |
| A2 Calais | Devour/Shadow Step; Bitter Medicine regional finale; optional Patchwork the Past, Counting Sheep, Sharpening Claws, No Questions Asked | Inn, shepherd's fields, hedge mage's cottage, forest, bandit cache and smuggler hideout |
| S2 Ardenne | Trail of Ash regional finale; optional Those We Saved, Academic Disagreement, Light Beneath the Earth, A Mage's Duty | Market, refugee quarter, guild, catacombs, water source and investigation trail |

The layouts must support the mandatory story/cinematic beats and the existing quest outcomes. They are not final geographical relationships or engine room IDs.

## 8. Approval and handoff

For each hub, work through room graph, NPC population, side-quest sequence, encounters, rewards, art needs and acceptance tests. Record new decisions below, with date and author approval. Approved unit-level work should be transferred into the production brief format; Claude handles registry integration, balance, validation and generated context refresh. Do not edit generated `build/` or `ai_context/` files manually.

| Date | Unit / topic | Decision | Status |
|---|---|---|---|
| 2026-12-09 | Workspace | Created design sheets and first-pass layout candidates | [P] layout candidates pending review |
| 2026-12-09 | E1 | Author approved detailed First Camp proposal, including q2–q5 optional and blindfold drill within training | [A] design direction; technical details remain open |
| 2026-12-09 | A1 | Author approved Alainne design, q2–q6 optional and guaranteed mandatory-route provision resolution | [A] design direction; technical details remain open |
| 2026-12-09 | S1 | Author approved Refugee Camp proposals, including mandatory Leylines before Scavengers finale and optional q2/q4/q5 | [A] design direction; technical details remain open |
| 2026-12-09 | E2 | Author approved Ostet detailed design and five quest flows | [A] design direction; technical details remain open |
| 2026-12-09 | A2 | Author approved Calais; Alex is forced to kill the Witch Hunter in self-defense; select predator from existing bestiary; show treatment through cutscenes and conversations | [A] design direction; technical details remain open |
| 2026-12-09 | S2 | Author approved Ardenne; small mage guild, widespread local disdain for magick, and scholarly frustration at Church censorship/destruction of Elysian magickal knowledge | [A] design direction; technical details remain open |
| 2026-12-09 | E3 | Author approved Hope's Crossing detailed regional design and five quest flows | [A] design direction; technical details remain open |
| 2026-12-09 | A3 | Author approved Geralt Manor; hedge mages share Alex's experience of unusual gifts, mostly self-taught and less orthodox than college wizards, viewing magick as self-discovery | [A] design direction; technical details remain open |
| 2026-12-09 | A3 | Author clarified shared feelings of not fitting in; after Rose is healed, Alex spares the defeated Inquisitor to draw Church pursuit away from the hedge mage village so its residents can remain | [A] mandatory narrative resolution |
| 2026-12-09 | S3 | Author approved Fort Grossir detailed regional design and five quest flows | [A] design direction; technical details remain open |
| 2026-12-09 | E4 | Author approved Fourth Camp detailed regional design and five quest flows | [A] design direction; technical details remain open |
| 2026-12-09 | A4 | Author approved Bellereve detailed regional design, five quest flows and nightmare finale | [A] design direction; technical details remain open |
| 2026-12-09 | S4 | Author approved Valcroix; Old Elysium and New Haven architecture are substantially unchanged, so reuse existing general Haven sprite sets for historical buildings and layouts | [A] design direction and architectural reuse priority |
| 2026-12-09 | E5 | Author approved Veyrac detailed regional design, five quest flows, Drake Knight mercy and final companion sequence | [A] design direction; technical details remain open |
| 2026-12-09 | A5 | Author approved Mireval detailed regional design, five quest flows, partnership, Roadwarden restraint choice and Little Wolf transition | [A] design direction; technical details remain open |
| 2026-12-10 | S5 | Author approved remaining proposals, including Captain Monte's Encampment and five quest flows | [A] design direction; technical details remain open |


## 9. E1 — First Camp: The Warlocks (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved the E1 design pass in chat ("Approved. Next"). Layout, quest flows, companion beats, q2–q5 optional recommendation and blindfold exercise within Rainoc's training are approved design direction. Exact numerical tuning, q4 endpoint details, q5 failure/retry contract, departure UI and cross-route interleaving remain open as identified below. **[A]** existing quest premises and Rainoc boss contract remain unchanged. Sources: hub outline E1 and route-wide requirements; production units E1/E1.q1–q5; [boss planning](../book_one_boss_planning.md) §3; [discovery roster](../rules/book-one-discovery-placement.md). This is an author-review pass, not approved level briefs.

### 9.1 Identity and entry

Belonging, mentorship and the first hints of complicity. After the Couronne escape and recruitment, Evan, Emera and Veraken finally have relative safety among fellow Elysians. Rainoc is a persuasive, competent mentor, Case approachable and reminiscent of Alex, Mays curious and unsettling. Contrast the camp's orderly modern magitek with the devastated Imperial city. Do not portray the military warlocks as openly sinister at arrival. Evan asks about the Mist; operational security is the approved answer, and he accepts it for now. No early confession or definitive evidence of responsibility.

Evan already gained Precognition on Tulio's ship per the approved Act II sequence; Rainoc teaches its disciplined application, not its initial unlock. Use only his existing powers at this point (including TK and Telepathy); no combat Sketch, later-book powers or playable companions. Ordinary drawing is permitted. Resolve actual entry state against the existing campaign schedule, not a new grant here.

### 9.2 Layout and navigation [P]

Working labels only; exact room count, coordinates, and IDs TBD. Camp modules may be combined into a single room if camera scale and performance permit.

```text
                  Military camp / central clearing
                 /             |             \
        Training ground    Perimeter      Living quarters
                               |
                         Woodland fork
                       /       |       \
            Downed drone   Elemental   Couronne outskirts
            / bandits       grove             |
                                        Ruined streets
                                              |
                                       Abandoned temple
```

| Area | Function and interaction |
|---|---|
| Central clearing | Rainoc, briefing area, sentries, supply crates, field comms; Case's workshop and Mays's research station along edges or adjacent tents. |
| Training ground | Clear depth lanes, targets, training props, controlled tutorial and final duel; avoid foreground occlusion. |
| Living quarters | Evan, Emera, Veraken; bedrolls, communal meal, rest/checkpoint under existing rules, quieter conversation. |
| Perimeter / woodland fork | Landmark signposts or dialogue cues, accessible branches, short return paths; no mandatory repeated combat corridor. |
| Drone woods | Wreckage, scattered components and nearby bandit position; optional salvage recess distinct from quest objective. |
| Elemental grove | Distinct natural magickal ecology; encounter pockets and readable approach routes. |
| Couronne outskirts / streets | Reuse ruined city geography/art where practical; route-specific state, looters, visible civilian losses, abandoned shop and artist satchel. |
| Temple | Entrance, ruined ritual chamber, short exit route for phantom confrontation; no additional dungeon boss. |

Couronne and temple share the same branch but are separate quest objectives: visiting the ruins need not automatically activate the temple encounter, and temple access must not require completion of an optional quest unless approved. Do not assume cross-route visits happen simultaneously or share inventory/flags.

### 9.3 Population, ambient life and required relationship beats [P]

| NPC | Placement / interactions |
|---|---|
| Rainoc | Briefing and training; practical instruction, genuine praise, dismisses inquiry into the Mist as operational security. |
| Case | Workbench, drone diagnostics, ordinary technical banter. Evan notices a mannerism that reminds him of Alex; Case is not a romantic alternative. |
| Mays | Specimen station; discusses local elementals and asks for ashes. A little too interested in the results, without disclosing the Mist operation. |
| Emera | Living quarters or helping with ordinary camp tasks. Offers an independent view of military life and checks on Evan. |
| Veraken | Near living quarters; curious about equipment, hesitant about taking food or shelter. Observant and capable, not a helpless escort. |
| Generic sentry / quartermaster | Perimeter and supplies; ambient directions and optional service if supported by approved economy. Do not introduce new inventory or NPC registrations yet. |

Mandatory arrival/downtime before the final duel: Evan notices Veraken hasn't eaten much, offers food, and explains that he does not owe anything for it. Later, Evan quietly draws or looks at a drawing of Alex, wondering where he is and wanting to see and hold him again. Neither moment requires a new quest, relationship score or optional dialogue. An exchange during the mandatory preparation may mention Case's tinkering reminding Evan of Alex even if the player skips the drone job. Optional barks expand these beats (e.g., Veraken asks how Haven's machines work). Keep these as short, ordinary interactions, not confessions or premature reunion. Sample new dialogue for review, not manuscript quotations:

> Veraken: What do I have to do for it?  
> Evan: Eat it, preferably.  
> Veraken: No, I mean after.  
> Evan: Nothing, buddy. It's dinner.

### 9.4 Quest roster and playable flows

| ID | Approved premise | Role in register | Proposed discovery |
|---|---|---|---|
| E1.q1 | Rainoc quest; nonlethal sparring | Mandatory, regional boss | Arrival briefing, training ground |
| E1.q2 | Case quest; retrieve downed drone from bandits | Optional | Case at workbench |
| E1.q3 | Mays quest; hunt elemental spirits for ashes | Optional | Mays at specimen station |
| E1.q4 | Ruins of Couronne; looters and criminals | Optional | Evan's own desire to see the city; route cue |
| E1.q5 | The Conjuration Site; temple and Sanity-draining phantoms | Optional | Discover abandoned temple from ruin streets |

Propose q2–q5 optional, as in unresolved H3; author must explicitly decide. Working titles for q2–q3 are not replacements for register names.

**E1.q1 — Rainoc quest.** Early camp dialogue teaches a disciplined read-and-react approach: avoid a clearly telegraphed attack, reposition on the depth axis, and use existing precognitive warnings and openings. Initial practice is not a separate boss. The actual sparring challenge is available after introduction, with a departure warning before committing. Use approved physical sword slash, thrust, delayed strike, TK pebble (staggers), and occasional precognitive counter. One restrained phase, no conjured sword, no shadow attacks or summons. Rainoc congratulates Evan at nonlethal threshold; retry from safe training state on defeat rather than a story death [P]. Optional drills cannot become mandatory by accident. **Open:** recommend folding the blindfold exercise into the training quest as a drill before sparring (H2), with accessible telegraphs; do not implement before approval or add a second mandatory boss. Numeric threshold and reward TBD. Reward purpose: story progression and core XP/gear budget, not a unique required optional ability.

**E1.q2 — Case quest (working title: Lost Signal).** Accept at the workbench → follow Case's last known location to the woods → inspect wreckage and locate bandits who shot the drone down → defeat the bandits → retrieve protected disabled drone → return to Case. Bandit attacks should use existing archetypes, no new boss. Ordinary clues always suffice; Telepathy/Precognition may support navigation or combat only where the existing contracts allow. Case repairs or examines the drone in a short return scene, thanking Evan; the player learns it was a machine with a practical job, not merely loot. Case's technical enthusiasm recalls Alex. Reward category: quest XP, supplies or approved compensation TBD. Separate optional discovery disc_005 uses the existing roster. No permanent drone companion grant.

**E1.q3 — Mays quest (working title: Elemental Ashes).** Mays explains local elemental spirits and requests specimens → follow grove path → encounter spirits in several authored pockets → collect ashes from defeated targets → return samples to Mays. Use existing elemental families; no bespoke boss or new elemental interaction rules. Teach distinguishing attack tells, space and timing. Ashes must remain obtainable even if normal loot cannot be collected; prevent repeat quest credit from respawns. Mays's attention is on scientific results. Evan can ask what she plans to do with them but cannot force a premature revelation. Reward category: existing approved supplies/XP, exact items and target count TBD. Do not turn the grove into a Mist mutation study (E2's separate premise).

**E1.q4 — Ruins of Couronne.** Evan returns to familiar streets → finds formerly populated spaces damaged and abandoned → encounters opportunistic looters/criminals → explores side rooms and exits. [P] Define a short authored confrontation with looters at an abandoned building, followed by inspection of the devastated street, as the clear quest endpoint; do not invent a required civilian rescue or moral alignment system. Use existing enemy behavior and reuse Couronne assets with changed state. Optional discoveries disc_006 (collapsed shop) and disc_007 (artist's satchel) already budgeted; Drafting Pencils do not grant Sketch. No additional compulsory boss; precise completion trigger and compensation TBD.

**E1.q5 — The Conjuration Site.** Discover the abandoned temple → examine abnormal traces → scripted Sanity damage and first quest-specific intrusive voices → attempt to leave → several phantom Beyond entities confront Evan → drive them off → exit. Approved premise: phantoms drain Sanity, not HP. This is a local authored hostile exception to normal warlock/Mist targeting, not a rewrite of faction rules. [P] Use distinct silhouettes/voices and readable tells; normal traversal/attack counterplay must remain accessible with legal builds. No identifying military emblems, named perpetrators, retrocognition or early Gate explanation. **[A 2026-12-26] At 0 Sanity: insanity and horrifying visions** (the existing Breakdown plus visions; it passes and the fight goes on). Exact phantom behavior, threshold and costs are still draft; do not silently turn Sanity loss into damage or assume a new fail state. Reward: surviving and lore discovery disc_008; any XP subject to balance. Preserve unsettling atmosphere, not a celebratory treasure drop.

### 9.5 Proposed progression and departure

Arrival/recruitment → introductions and short Rainoc practice → mandatory companion downtime → free regional exploration and assignments → confirm readiness at Rainoc → final sparring → approved story transition to E2. Exact departure interface and whether additional quests are required await decision. Recommend explicit warning before the duel because the region closes after the finale. If there is a mandatory unfinished prerequisite under the eventual approved gate, tell the player what remains; never silently fail it. Optional completion persists across return trips and retries. No optional Art, rare item or grinding required. Keep cross-route interleaving unresolved.

### 9.6 Art and production notes

Audit existing assets before requesting new work. Reuse forest and ruined-city kits, camp props, Elysian equipment, existing Evan/Emera/Veraken and military warlock sheets, bandits, elementals, TK/Precognition effects and Rainoc physical sword animations. Potential new art only after coverage review: camp clearing background or modular tent edges, field workbench, drone wreckage and repair state, specimen containers, living-quarter bedroll/meal props, altered temple surface and phantom silhouettes. New dialogue/animation candidates: shared meal, Evan's ordinary drawing, Case at workbench, Mays handling specimen, Rainoc sparring gestures. No image files produced by this brief; no assets or stats are registered.

### 9.7 Author decisions / acceptance tests

- Author approved q2–q5 optional and folding the blindfold exercise into E1.q1 as training, not a second boss. Reconcile E1's portion of the first-hub mandatory decision and the blindfold decision into production records; A1/S1 remain separately open. Choose exact q4 endpoint and q5 Sanity failure/retry handling. Resolve region-close UI and campaign interleaving separately.
- Verify all five quests are reachable under their approved entry states, repeatable only until completion, and deliver their unique rewards once. No loss of protected drone/ashes through death, respawn or inventory interaction.
- Verify arrival and mandatory exit path establish Veraken's growing trust, Evan's longing for Alex, and Rainoc's mentorship even with every optional quest skipped.
- Verify Rainoc duel remains nonlethal with approved move set; no premature ability grants, reveal, or scripted ally utility requirements.
- Verify Couronne art can be shared without copying route state; no inaccessible temple after a legal route choice.
- Verify minimum main-route rewards support E2 without optional farming; discovery roster rows disc_005–008 are not duplicated.
- Verify q5 affects Sanity only, has a readable and retryable resolution, and does not disclose perpetrators. Failure behavior decided 2026-12-26: insanity and horrifying visions.
- Test touch/controller navigation, readable depth lanes, checkpoint return, completed-quest persistence, safe retry and final departure warning when implemented.

Approved; split into E1 and E1.q1–q5 production briefs when ready with registered unit IDs; Claude integrates and validates. No runtime changes in this pass.

## 10. A1 — Alainne: A Stranger in a Strange Land (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved this Alainne design pass in chat ("Approved. Next"), including five optional quests and the guaranteed mandatory-route provision resolution. Exact costs, creature identity, worker detection/retry implementation, departure UI and interleaving remain open. Existing premises and bandit encounter are [A]. Sources: hub outline A1 and route-wide companion requirements; production register A1/A1.q1–q6; [boss planning](../book_one_boss_planning.md) §4; [discovery roster](../rules/book-one-discovery-placement.md) disc_025–028; [economy rules](../rules/book-one-economy-progression.md); [environmental interactions](../rules/book-one-environmental-interactions.md). This is for author review, not runtime content.

### 10.1 Identity and entry

Survival, culture shock and the beginning of transformation. Contrast Evan's sense of belonging at First Camp with Alex being an Elysian city kid in unfamiliar Imperial countryside. He tries to act like a confident hostage taker while relying on Rose to explain almost everything. The village is ordinary and relatively peaceful, not universally hostile: people work, gossip, shop, play and tend livestock. Open hostility to conspicuous magick is local and contextual, not a global reputation system.

From A1 to A3 Alex knows only that Evan is alive, faintly, with no direction; Rose leads them northeast towards LaCoeur. The direction comes in A4 (Ch14), contradicts her route, and she chooses to trust him [A 2026-12-30]. Rose is injured and remains a nonplayable companion; she has not yet received the pistol back (Calais Refuge cinematic). Preserve captivity and her agency rather than retroactively making them equal partners. Alex has TK, Telepathy, skate movement and Shadow Step as already unlocked; Devour is NOT available until A1.q1's scripted bandit awakening; no Time Stop, summoned wolves or playable Rose Lockpick. Temporary ordinary wolf allies are distinct from later summoned pack entities and use only approved behavior.

### 10.2 Regional layout [P]

Working labels, not room IDs or precise geography. Combine areas where useful.

```text
                Inn (common room / private room)
                              |
                       Village square
                     /        |       \
                 Farm     Outskirts    Smithy / market
                              |
                       Woodland fork
                     /        |        \
               Hunting      Ore cart    Cave
               grounds      path        / kindred

       Outskirts -- confirmed departure road -- bandit ambush -- Calais
```

- Inn is the major rest/checkpoint and companion base; common room has ordinary food, drink, gossip and travelers. Rose remains in private room during excursions, unless a specific scripted beat requires her.
- Square supports woman seeking locket, traveler, merchant and village life. Smithy is a fixed merchant/job contact if supported; exact stock TBD. Farm has equipment moving stations and understandable worker sightlines.
- Woodland fork leads to wildlife, ore cart and cave. Nearby ordinary wolf allies are not guaranteed combat summons.
- Departure road is the authored bandit story route, distinct from optional woodland paths. Rose travels with Alex here. Confirm departure and warn of inaccessible content before committing; optional quests need not be completed first. See proposed gate below.

### 10.3 Population and mandatory companion beats [P]

Rose explains Imperial currency, inn customs, food and appropriate public conduct. She is visibly injured, annoyed at captivity and perceptive about Alex's fear. Alex asks about food and lodging prices, awkwardly checks whether she needs anything, and mentions Evan more often than he realizes. Show Alex's recurring drinking problem without forced alcohol purchase, new mechanics or making every exchange about drinking. Mandatory intro and departure dialogue carry the growing relationship and Alex's concern for Evan even if optional quests are skipped. The inn can show him looking for a drink or nursing a bottle in a short authored beat; maintain existing alcohol rules. No early romantic confession; Rose can already recognize that Evan matters a great deal. Preserve Calais's later full Refuge scene.

Sample new connective dialogue (not manuscript quotation):
> Alex: Yo, how much is that in real money?  
> Rose: That is real money.  
> Alex: Yeah, no, I know. But, like, how much?

Optional ordinary interaction: Alex sees a farmer repairing equipment and remarks that Evan would have figured it out already, or remembers Evan sketching while he skated. Rose can ask about him; Alex deflects. At the roadside view disc_028, Rose gives practical local advice. No romance meter, new quest or automatic forgiveness.

### 10.4 Quest roster

| ID | Approved premise | Register role | Proposed discovery |
|---|---|---|---|
| A1.q1 | Gathering supplies; bandit encounter and Devour awakening | Mandatory regional boss | Rose / inn, main objective |
| A1.q2 | A Hunter's Instinct; Yarth, wildlife and ordinary wolf allies | Optional | Yarth on entering woods |
| A1.q3 | Missing locket; thief returns it if allowed to flee | Optional | Woman in square |
| A1.q4 | More Ore; recover lost shipment after beast attack | Optional | Blacksmith |
| A1.q5 | A “Hard Day's Work”; farm labor and discreet TK | Optional | Farmer |
| A1.q6 | Something in the Dark; docile kindred creature and cache | Optional | Yarth near cave branch |

Author approved q2–q6 optional, with no optional quest necessary to finance required travel. Keep the existing names.

**A1.q1 — Gathering supplies.** Rose explains they need money for food and the next lodging. Track the agreed provisions/travel objective without counting the same gold or goods twice. Multiple routes: jobs, ordinary hunting and trade where available, recoverable valuables; no required hunting grind. Economy doc permits a provisional 30-crown travel/provisions target if a purchase target is used, subject to actual balance. Use guaranteed fixed bandit cache/provisions on the departure route to cover any main-only shortfall (proposal); do not gate entry to that encounter on money earned from optional quests. Before departure, make clear any balance needed and the availability of the guaranteed mandatory-route provision resolution without spoiling the ambush. Show warnings before region closure. If user prefers a hard predeparture purchase requirement, provide a guaranteed main-quest funding route, not mandatory side quests by implication.

Bandit ambush: preserve approved manuscript opening, seven minds, protection of Rose, failed negotiation, threat, humiliation, red star, and scripted first Devour on Brigand leader BEFORE free combat. Then three Bandits, two Highwaymen and one Poacher remain. Yarth warns but does not coach the awakening. No extra phase or unique boss AI; guarantee valid first target and safe scripted recovery. Preserve aftermath and intrusive memories with Rose grounding him. Do not present this like triumphant loot farming; if the fixed travel cache is used, separate practical recovery from emotional aftermath, e.g. Rose identifies abandoned supplies during a later brief transition. No final script until checked against manuscript. No pistol return here. Continue to Calais without undoing the aftermath. Checkpoint before encounter, quest/grant once across retries and saves.

**A1.q2 — A Hunter's Instinct.** Yarth suggests hunting; Alex admits he has never hunted. Preserve approved line “Just trust-feel, little wolf.” Follow readable tracks or disturbed foliage to a wildlife clearing; use existing combat/hunting interactions rather than a new tracking system. Return to merchant or review acquired meat/pelts for quest completion. Wolves may be temporary natural allies via approved mechanics, not required kills or summons. Respect actual Raw Meat eligibility and consumption rules; if before the dietary story gate, do not grant early ability to consume it. Selling/ordinary hunting loot subject to merchant eligibility; no guaranteed income from RNG. disc_027 is normal hunting loot, not an extra reward. Reward purpose: survival resources and teaching predatory perception; no new powers.

**A1.q3 — Missing locket.** Woman reports stolen locket and offers reward. Ask travelers or innkeeper, notice a mundane clue (a traveler with a matching description or observed concealment), identify suspect in square/inn area. Optional Telepathy can provide an alternative clue but follows existing one-time minigame and failed-conversation behavior; ordinary evidence must still allow resolution, even if the suspect refuses conversation after failure (use another NPC or a separately authored confrontation interaction subject to approved utility rules). On confrontation, thief agrees to return locket if allowed to leave. Preserve this bargain; no required fighting or invented punishment choice. Return protected locket to woman and collect fixed compensation. Use a story-state departure rather than a real-time irreversible timer; exact time limit mechanics, if any, not approved. This is separate from Remereux's golden locket incident on Evan's route.

**A1.q4 — More Ore.** Blacksmith explains shipment missing → follow mine road → locate overturned ore cart and slain driver → confront minor magickal beast → recover protected shipment → return for payment. Mine itself need not be an additional dungeon. Reuse bestiary and standard combat; exact beast TBD, no added boss. Recoverable ore is quest cargo, not generic inventory subject to loss or sale. Optional hunter pack disc_026 yields Animal Hide ×2, Bandages ×2 per draft roster, separate from cargo. The smith reacts to driver's death; avoid presenting it solely as comedy.

**A1.q5 — A “Hard Day's Work”.** Farmer assigns equipment moving work. Alex is physically unimpressive and dislikes lifting. Proposed lightweight timing/visibility puzzle: a few authored movable props between barn and marked storage spots; workers turn away during ordinary routines. TK can move tagged props when unobserved. Allow ordinary manual interaction as slower fallback; this is not an unrestricted physics system. If spotted, workers object and reset the current task or demand Alex finish normally (proposal); no forced mob combat, permanent lockout or global notoriety. Exact tasks and detection support TBD; if unavailable, use scripted windows rather than invent a stealth simulation. Fixed payment once. Comic relief: Alex insists the work was exhausting despite barely touching anything.

**A1.q6 — Something in the Dark.** Yarth senses a presence → explore a short cave with abandoned belongings and signs of prior visitors → encounter an initially frightening minor supernatural creature → observe its stillness and approach without attacking → it recognizes Alex as kindred and retreats → recover abandoned cache. Preserve approved line “You needn't be afraid of everything that frightens them, little wolf.” No required kill, premature outer-god truth or explicit species assignment. Recommend nonhostile encounter state and readable prompts; if attacked, creature withdraws or the encounter resets (proposal), not extra loot or XP for harming it. Exact creature design, responsiveness and reset contract TBD. disc_025 is the sole draft end cache (No Brakes ×1, Gold Trinket ×1, subject to eligibility/balance); no duplicate boss reward. Emphasize that Yarth appears genuinely useful, and Alex feels oddly safe around something ordinary people fear.

### 10.5 Progression and exit

Arrival/inn and required Rose dialogue → gathering objective opens → free village/woods exploration and optional jobs → confirm departure with warning → travel with Rose → scripted Devour awakening and mandatory bandit fight → faithful emotional aftermath → resolve any outstanding provisions via guaranteed main-route supplies/cache → Calais Refuge opening. Do not permit return to Alainne after the story finale unless explicitly approved. Optional quests remain completable before departure, even if player already meets travel goal. No forced alcohol or optional power to proceed. Exact cash target, cache narrative placement, expiration UI and interleaving remain open.

### 10.6 Art and dependencies

Reuse village, inn, forest, farm, common bandit and magickal beast kits where present; audit before requesting art. Candidate gaps: ordinary village street and market props, inn common/private room, smithy and ore cart, farmhouse equipment/worker props, huntable wildlife, cave and docile creature, protected supply container. Character animation candidates: Alex awkwardly moving equipment, discreet TK, Rose injured resting, inn banter, Yarth voice/perception presentation, approved Devour awakening and aftermath. No new monster roster, art files, stats, shop inventory, scripts or engine implementation in this pass.

Acceptance: mandatory route works with zero optional completions and no favorable random loot; money cannot softlock departure; Telepathy failure still permits locket resolution; spotted TK has safe retry/manual fallback; ordinary wolves never masquerade as summoned pack; no early Devour, Time Stop, pistol return or playable Rose; docile creature need not be harmed; companion and alcohol/longing beats remain on mandatory path; no repeated claims, duplicate discovery rewards or cross-route inventory/knowledge. Validate actual hunting and Raw Meat gate, visibility puzzle support, checkpoint and main-only funding before implementation.

Author approved q2–q6 optional and the departure-first ambush / guaranteed supply shortfall resolution. Exact animal/beast/creature identity, cash target and worker reaction implementation can be handled in later briefs. No approval of S1 or campaign interleaving implied.

## 11. S1 — Refugee Camp: The Cost of War (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved the Refugee Camp proposals in chat ("Great. Proposals approved"), including layout, quest flow, mandatory Leylines before Scavengers finale, and optional q2/q4/q5. Exact implementation, encounter tuning and departure UI remain open. Existing premises and regional boss contract are [A]. Sources: hub outline S1; production units S1/S1.q1–q5; [boss planning](../book_one_boss_planning.md) §5; [discovery roster](../rules/book-one-discovery-placement.md) disc_045–048; [decisions](decisions.md) D1/D10/D25; [environmental interactions](../rules/book-one-environmental-interactions.md). Author review only.

### 11.1 Identity and entry

Duty, compassion and the consequences of the Mist. Evan sees the devastated city without knowing who caused its destruction; Sophetia sees the community she is trying to protect. The makeshift refugee camp is crowded and vulnerable, but people cooperate. Do not present refugees as a faceless quest resource, the Church as uniformly malicious, or Sophetia as flawless. Her duty to protect civilians conflicts with urgency to find Rainoc before another Mist ritual.

Enter after the approved Couronne escape and meeting Tulio and Gretta. Sophetia alone is playable; Tulio and Gretta assist in authored scenes. Gretta is an Outrider, not a Chainer; her ancestral axe harms unnatural entities. No playable companion utility or premature Mercury scrying/directional light arrow. Use available Light, Warding and Arcane only per actual story gates; no general-purpose healing spell assumed, no Sanity meter for Sophetia.

### 11.2 Layout [P]

Working labels, not room IDs or precise geography. Reuse Couronne room geography and art where practical; exact visit chronology remains open.

```text
                     Refugee camp / central clearing
                    /             |                \
         Medical tents       Supply station       Shelters
         and chapel          and perimeter
                                  |
                          Road to Couronne
                                  |
                      Ruined streets / supply district
                        /          |           \
                Witch Hunter     Barracks      Cathedral
                annex/archive    / armory      / crypt

          Camp -- confirmed Scavengers finale -- camp aftermath -- Ardenne
```

| Area | Function |
|---|---|
| Central camp | Arrival, Tulio and Gretta, rest/checkpoint, required planning and departure dialogue. |
| Medical tents / improvised chapel | Wounded, distressed survivors, acolyte and his lost Chain request. |
| Supply station / perimeter | Stores, guarded supplies, volunteer guards, route cues; no forced cash expenses. |
| Shelters | Named or recurring refugee roles, families, requests, changing ambient reactions. |
| Couronne road | Short approach and return; avoid repeated compulsory combat in transit. |
| Ruined streets / supply district | Shared ruin kit, looters and bandits, abandoned supplies; distinct optional routes and finale room. |
| Witch Hunter annex | Broken wards, Church records, insane Witch Hunter encounter, protected leyline map. |
| Barracks / armory | Recover protected weapons; side latch shortcut per disc_048. |
| Cathedral / crypt | Reanimated dead, necromancer, optional Arcane recess per disc_046. |

Use a few conditional props and NPC placements to show the camp improving, not a new settlement simulation. Do not require all optional improvements to safely depart.

### 11.3 Population and required narrative beats [P]

- Sophetia: speaks with survivors, makes practical decisions, balances immediate duty against pursuit. The mandatory path should establish her care and resolve even if optional quests are skipped.
- Tulio: organizes supplies or watches the perimeter in authored scenes; his concern for Rose remains unresolved. Do not give him knowledge of Alex's route or let him take over.
- Gretta: assists injured people or guards the approach, offers practical observations about the Chain and unnatural creatures, without claiming clerical authority.
- Chainer acolyte: grieving his mentor while still helping others; treats frightened people as human beings.
- Refugee volunteers and families: one or two recurring faces can reappear in Ardenne's Those We Saved; no additional named cast or quest IDs required.
- A supply organizer gives the practical main objective; do not invent compulsory purchases or fees from refugees.

Sample connective dialogue (new, not manuscript quotation):
> Sophetia: We need to get these people somewhere safe. Then we can follow him.  
> Tulio: And if he reaches another town first?  
> Sophetia: I know. Believe me, I know.

Show differing attitudes toward the Church and the warlocks, rather than exposition speeches. Small actions such as a refugee offering part of their own ration to another, or volunteers clearing a bed for the injured, establish solidarity.

### 11.4 Quest roster

| ID | Approved premise | Register role | Proposed discovery |
|---|---|---|---|
| S1.q1 | Scavengers; supplies, Couronne Horror | Mandatory regional boss | Camp briefing |
| S1.q2 | Illness of the Mind and Soul; recover mentor's Chain | Optional | Chainer acolyte in medical area |
| S1.q3 | The Leylines; map from annex, insane Witch Hunter boss | Mandatory prerequisite | Discussion of future Mist rituals / Church archives |
| S1.q4 | Forearmed; recover barracks weapons | Optional | Refugee volunteers |
| S1.q5 | The Corpse Taker; necromancer reanimates dead | Optional | Refugee reports or discovery near cathedral |

[A] q2, q4 and q5 optional; q3 mandatory as a story investigation prerequisite before q1's regional finale. This supersedes H3 for Sophetia. Only Scavengers is the regional closing encounter.

**S1.q1 — Scavengers.** Camp needs supplies. Enter Couronne, inspect abandoned storerooms and recover protected food/medical bundles, fighting ordinary looters as necessary. Make clear these are abandoned supplies intended for refugees, not rewards for stealing from survivors. Optional side room disc_045 (Bandages ×2, Lesser Mana draught ×1) is separate from the protected cargo. Proposed pacing: early exploration can discover the supply district, but approaching the final depot with the confirmed finale objective triggers the Couronne Horror. Present warning before irreversible commitment (and any approved q3 prerequisite). Avoid trapping the player in finale merely by exploring the city. Approved boss: oversized existing Maw, one phase, expanding bite, visible submerge shadow, tendril sweep and shadow expulsion. Concentrated white Light is especially effective; ordinary attacks still work, Warding or repositioning for counterplay. No new summons, Sanity meter or forced ally control. On defeat, physical manifestation recedes; ultimate fate uncertain. Recover guaranteed camp provisions; return for scripted distribution and departure to Ardenne. Reward core XP and appropriate compatible resources per balance; no refugee payments or loot RNG required. Preserve safe retry/checkpoint.

**S1.q2 — Illness of the Mind and Soul.** A grieving Chainer acolyte tends people with physical injuries and severe mental distress. His master's Chain was lost in Couronne. Search a marked street or damaged shelter using normal examination, witness clues and optional Arcane where supported. Retrieve the protected Chain from a brief encounter or accessible debris; no extra boss. Return it; acolyte uses it in a short authored scene, and some survivors become calmer. Do not imply the Chain cures all injuries or madness, make it Sophetia's equipment, or give her playable Chain powers. No new healing mechanic. Gratitude, improved camp state and compatible XP/supplies if justified; no payment taken from sufferers. Exact retrieval location and visual presentation TBD.

**S1.q3 — The Leylines.** Sophetia recognizes that the ritual took place on a leyline and Church records may help her anticipate another. Locate ruined Witch Hunter annex → inspect damaged ward and records (disc_047 lore, optional inspection) → confront an insane Witch Hunter blocking access to archive → recover protected map → review with companions at camp. Proposed boss behavior: use existing Witch Hunter archetype, erratic aggression, clear conventional tells, no bespoke phase or added Chain mechanic unless its approved existing kit supports it. Treat madness as a tragic consequence, not proof that all Witch Hunters are evil. Exact encounter resolution and combat kit TBD; do not assume a scripted killing if not approved. Preserve Church tracking of leylines without disclosing the Gate or exact next ritual location. Map suggests possible route and investigation direction, not certainty. If mandatory, do not gate map access on an optional Art or obscure clue; Arcane can shorten route or add lore but required access must be reliable. No Father Emilio restoration. Reward information, appropriate quest XP; no duplicated map loot.

**S1.q4 — Forearmed.** Refugee men want to defend families. Enter ruined barracks, find access to armory, overcome existing hostile encounters or obstacle as appropriate, recover protected weapon shipment. Unlock side latch from inside for short return route disc_048; no required key softlock. Return to volunteers; camp perimeter visibly better equipped in a few NPC/prop swaps, Gretta or Tulio can offer ordinary advice in authored dialogue. Avoid implying that arming them alone makes the camp invulnerable. No playable militia system. Reward character/world consequence and compatible resources if appropriate; not a paid weapons sale.

**S1.q5 — The Corpse Taker.** Reports of walking dead lead to old cathedral → explore nave and crypt, encounter reanimated dead → confront opportunistic necromancer → defeat and kill him as authored, ending his operation. Distinguish conventional necromancy from genuine Beyond manifestation. Use existing undead and necromancer assets/behaviors where available; exact encounter kit and whether residual undead must be defeated TBD. Proposed encounter rhythm: a readable spellcaster encounter with a small number of ordinary undead if supported, not a bespoke multi-phase boss. Sophetia responds to desecration with restrained outrage. No claim that killing caster instantly releases every soul; show the threat resolved and families able to mourn. Optional Arcane alcove disc_046 yields Rune of Focus ×1 and Bone Fragments ×2 subject to eligibility; no duplicate boss gear drop. Return/report to camp or resolve via authored exit.

### 11.5 Progression and departure [P]

Arrival and required survivor/companion conversation → supply objective opens → free access to Couronne branches and side quests → recover leyline map before committing to finale → explicit point-of-no-return warning → final supply depot and Couronne Horror → mandatory return to camp, distribution and travel to Ardenne. Do not lock any optional quest on early entry to the ruin network. Only after the final encounter and required camp aftermath should the regional transition close S1. No additional escort boss or mandatory travel fight.

### 11.6 Shared art and dependencies

Audit existing assets first. Reuse Couronne city/ruin rooms, forest roads, tents, supply crates, bandits, undead, Witch Hunter and Maw art where suitable. Potential gaps: refugee camp background/tent modules, medical beds and wounded/sitting civilian poses, Chainer acolyte, Chain prop, annex archives/ward, ruined barracks armory, cathedral and crypt, necromancer art if missing, civilian weapons bundle. Couronne Horror explicitly reuses/scales existing Maw rather than new creature sheet. Different state overlays and NPC populations convey the perspective change; no cross-route inventory, time or knowledge transfer. No asset files, new enemies, stats or runtime content created.

Acceptance: main route viable without optional content or random drops; guarantee protected supply/weapon/Chain/map retrieval and one-time turn-ins; no premature scrying, playable companion utility or new Sanity system; boss is approved non-elaborate Maw resolution; optional quests and exploration do not accidentally trigger departure; camp state updates persist; survivors' dignity and Sophetia's pursuit are visible on mandatory path; disc_045–048 not duplicated. Verify mandatory q3 gate, Witch Hunter resolution, necromancer behavior and actual engine support before briefing. Synchronize all three first-hub mandatory roles and blindfold decision into production records; campaign interleaving remains separate.


## 12. E2 — Second Camp near Ostet: A Piece of Home (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Ostet's detailed design in chat ("Approved. Next"), including layouts, quest flows, infiltration concept and cinematic staging. Exact optional boss kits, specimen list, hazard implementation, balance and asset coverage remain open. Existing five quests, roles, narrative outcomes, mandatory nighttime scene and regional boss contract remain [A/C]. Sources: [hub outline](mardenne_hub_outline.md) E2, faithful cinematic adaptation notes for Ch13 pp.104–105, Hub 2 integration; production units E2/E2.q1–q5; [boss planning](../book_one_boss_planning.md) §6; [discovery roster](../rules/book-one-discovery-placement.md) disc_009–012. No runtime files.

### 12.1 Identity and entry

Compassion, growing confidence and manipulation. Evan has Precognition already; this region tests its practical use. Rainoc increasingly trusts him, but appeals to his desire to protect Emera and Veraken rather than nationalism alone. Case's tinkering reminds Evan of Alex. Show the ordinary human lives of Ostet's residents in contrast to military abstractions. The nearby settlement is functioning, not a second ruined Couronne.

Evan, Emera and Veraken arrive at relocated military camp. Evan alone is playable. Preserve existing powers and story grants; ordinary drawing is allowed, not early combat Sketch. No premature confession that military warlocks summoned the Mist, no early Gate explanation, no invented allegiance or relationship system.

### 12.2 Layout and population [P]

Working room labels, no engine IDs or exact geography. Reuse First Camp tents and equipment with rearranged layout; avoid rebuilding every hub from scratch.

```text
       Second Camp (clearing, workstations, living quarters)
          |             |             |             |
        Ostet        Woodland       Quiet crest    Mission route
     /       \          fork       (night scene)    (locked)
 clothing   bakery    /  |  \                            |
 shop              tower grove cave                Imperial relay
```

Ostet's village approach can connect to the woodland fork for a convenient return loop if production map supports it. The Imperial relay is its own mission branch, never reached through the optional cave. The crest is accessible for ordinary observation, but required nighttime scene plays only in its authored state.

| Area | Use |
|---|---|
| Camp clearing/workstations | Rainoc training and briefing; Case relay hardware; Mays specimens; supply area and checkpoint according to existing rules. |
| Living quarters | Shared meals, Emera and Veraken, Evan's sketches and private reflection. |
| Ostet street | Residents, bakery, clothing shop, local gossip and cave rumor; normal civilian activity, no blanket hostility. |
| Quiet crest | Dead tree, nighttime watch, required cinematic; no combat arena. |
| Woodland fork | Clearly differentiated paths to optional dungeons/grove, short return routes. |
| Wizard tower | Ruined entry, undead rooms, precarious stair/landing, upper chamber and roof relay installation. |
| Altered grove | Native plants and creatures visibly affected by Mist; specimen inspection points and limited encounters. |
| Cave | Entrance, exploration, beast arena and one end cache. |
| Imperial relay | Approach, patrol lanes, relay mechanism and battlemage arena; confirm mission commitment before irreversible gate. |

### 12.3 Required and ambient character beats [P]

Rainoc observes Evan's protective relationship with Veraken, particularly after A Piece of Home, and reframes the relay mission as keeping the people Evan cares about safe. Preserve genuine mentorship and the manipulative subtext, not an overt villain monologue. Illustrative connective dialogue, not manuscript quotation: Rainoc asks how long Evan thinks he can keep the boy safe if Imperial mages are tracking their camp; Evan asks what he needs to do. This is Rainoc's argument, not established objective truth.

Case works on a transmitter, jokes about damaged equipment or complains about military hardware; Evan thinks of Alex or mentions something Alex used to do. Emera has her own observations and practical concerns, not merely an obstacle to Evan/Alex. Veraken is wary of being a burden, tired of MREs and uncomfortable among Elysians; optional barks before/after new clothes reflect changing trust. Mandatory progression includes Evan's concern for Alex, a drawing or recalled image, and meaningful interaction with Emera and Veraken even if all optional content skipped. No romantic resolution or new quest for these throughlines.

### 12.4 Quest roster and playable flows

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| E2.q1 | Orders are Orders / Rainoc | Mandatory regional finale | Rainoc after q4 nighttime scene |
| E2.q2 | Dead Signal / Case | Optional boss quest | Case's equipment station |
| E2.q3 | Touch of the Mist / Mays | Optional | Mays's research station |
| E2.q4 | A Piece of Home | Mandatory prerequisite | Veraken at camp |
| E2.q5 | Haunter of the Dark | Optional boss quest | Ostet resident/rumor |

**E2.q4 — A Piece of Home.** Establish Veraken's dirty clothes and dissatisfaction with unfamiliar food without portraying him as ungrateful. Evan notices and goes into Ostet discreetly; visits clothing shop and bakery, obtains clean/new clothes and a treat; returns and gives them to Veraken unconditionally. Proposed light exploration of village; no mandatory stealth minigame, theft, combat or spending threshold. Use guaranteed authored purchase funds/protected acquisition rather than an affordability check; do not create a second economy reward. The next mandatory beat is the faithful Ch13 nighttime scene, with Evan alone at a dead tree on a crest, Veraken approaching with knife, questioning why Evan saved him and called him his son, lowering knife as Evan explains his kindness, offering Emera's stolen silver chain, Evan closing Veraken's fingers around it and letting him keep it, inviting him to keep watch, and the quiet exchange about Couronne and Haven. Follow the existing hub outline's scene notes and verify full dialogue against manuscript during cinematic authoring. Do not replace with a summary or use invented lines as canon; no dialogue choice changes trust, chain gift or outcome. No early Chain grant, no Remereux golden locket confusion. q4 completes only after the nighttime scene, enabling q1. Required art candidates: new Veraken clothes, bakery package, knife poses, silver chain closeup/hand gesture, quiet watch tableau.

**E2.q2 — Dead Signal.** Case explains need for Elysian communications relay → gives protected relay kit → Evan approaches abandoned wizard tower → explores lower chambers with ordinary undead → ascends crumbling stairs with readable hazards → confronts wizard's spirit → installs relay on roof → returns/reports to Case. Proposed dungeon rhythm: entry and orientation, undead exploration, stair/landing with optional cache, upper-chamber boss, roof interaction and latch shortcut. Precognition can preview an impending collapse or attack as a pencil-like overlay; conventional visible tells and ordinary route remain sufficient. No retrocognition, mandatory Art choice or early Sketch object creation. Proposed spirit behavior: reuse approved spectral spellcaster/undead kit where available, ranged casting and readable movement or manifestation windows; exact enemy ID, moves and resolution not fixed. No additional boss phase or unique mechanic without approval. Defeating spirit and installing relay are both necessary to finish this optional quest; safe return and protected kit persistence. disc_009 Healing draught ×1 and Copper Ring ×1 (draft); disc_010 permanent latch shortcut; neither duplicates quest payout. Case's repair/technical banter evokes Alex. Keep Elysian relay installed here distinct from Imperial relay disrupted in q1.

**E2.q3 — Touch of the Mist.** Mays directs Evan to altered grove → compare several visible research traces/affected native species → obtain protected research evidence through inspection or necessary combat with hostile native mutations → report findings. Proposed objective mix: examine abnormal vegetation, observe a visibly changed elemental or animal, recover an authored sample/evidence bundle. Exact specimens, enemy selection, counts and effects TBD; do not add quest items merely to pad objectives. Native creatures altered by the Mist are not automatically true Beyond entities; existing faction/target rules determine hostility. Some can be observed without combat where authored; no mandatory attack on docile kindred. Mays asks about extent and function of changes while Evan asks about suffering, a small contrast rather than explicit confession. Avoid framing the Beyond as ordinary poison or universally corrupting force; visual changes express altered constraints and unnatural manifestation. disc_012 lore discovery only, no new bonus samples or extra boss. Reward appropriate XP/supplies subject to balance.

**E2.q5 — Haunter of the Dark.** Ostet gossip describes treasure in a nearby cave and missing adventurers → follow path → examine abandoned equipment and signs of predator → navigate short cave with ordinary environmental hazards/encounters as appropriate → confront dangerous magickal beast in final chamber → recover one treasure cache. Proposed beast candidate is a large native cave-dwelling predator, not necessarily a Beyond entity; select an existing bestiary archetype after review rather than register an invented monster. Emphasize readable territorial tells and use of depth positioning/Precognition; exact beast identity, attack set and arena TBD. Use draft disc_011 Artist's Charcoal ×1 and Enchanted Crystal ×1 as sole end treasure bundle subject to level eligibility, not a second boss gear drop. No early Sketch unlock or mandatory completion. Villager may react to resolution, but no invented rescue of missing adventurers or guaranteed survival.

**E2.q1 — Orders are Orders.** Unlock only after q4 nighttime scene. Rainoc uses protective argument, gives objective to disrupt magickal relay that connects local mages to their superiors. Explain departure warning before committing. Approach via wooded route → observe patrols → avoid or fight ordinary defenders as permitted → interact with relay to disrupt it → battlemage catches Evan regardless of route → mandatory boss → resolve relay state and report/advance to E3. Proposed infiltration: readable patrol routes, timing windows, cover and optional Precognition forecasts if existing engine supports them. Do not require stealth engine or unique Art; ordinary safe combat path remains viable. No instant victory through perfect stealth, no random patrol preventing required progression. Approved battlemage moves: Firebolt, Lightning Strike, Wall of Flame, Elemental Barrier, Gust. One phase, medium-range spacing/control, conventional elemental mage, no teleportation, summons or bespoke weakness system. Precognition useful for warning impact zones and repositioning; normal telegraphs still readable. Exact defeat aftermath and objective interaction order within the confrontation TBD, preserve required disruption and boss resolution, no new choice about allegiance or mandatory kill beyond approved contract. Reward core progression, compatible resources and XP per economy; no optional boss needed. Preserve Evan's belief he is protecting his people even as player sees he is acting as military operative.

### 12.5 Progression and closure

Arrival → camp/companion introductions → q4 opens plus optional exploration → q4 clothing/bakery, return and nighttime cinematic → q1 unlocks → player may finish remaining optional quests → explicit departure confirmation → relay infiltration and battlemage → next camp. q2/q3/q5 can be done in flexible order before departure; q4 does not close them. Preserve no optional boss gates and guaranteed main-only resources. Optional quests/unique rewards persist across rest, return and retries; follow existing area respawn rules. Interleaving with A2/S2 remains unresolved.

### 12.6 Asset audit and acceptance

Reuse First Camp kit, civilian village/shops, forest, existing undead/elementals, existing Imperial mage and elemental spell effects. Potential missing art: Ostet bakery/clothing interior or stall, new Veraken outfit and bakery treat, crest/dead tree nighttime plate, silver chain and knife interaction, relay hardware in portable and installed states (Elysian vs Imperial design distinction), ruined tower stair and roof, altered grove props, cave arena and optional beast/spirit if current assets insufficient. No actual art generation or coverage verification in this pass.

Acceptance: q1 cannot unlock before full q4 nighttime scene; q4 cannot be blocked by currency, failure to sneak or optional rewards; chain gift and cinematic preserve canon; no new Chain or Sketch power; optional quests accessible until confirmed departure; tower kit/relay state persists and tower return shortcut safe; grove preserves correct faction targeting; optional cache rewards not duplicated; q1 stealth and ordinary combat paths both reach approved mandatory boss; no boss bypass; all mandatory relationship beats remain on minimal route; no premature reveal or new allegiance system. Exact optional boss designs, hazard mechanics, sample list, reward amounts, and relay UI require later review/briefs. No numerical tuning, implementation or tests performed.


## 13. A2 — Calais: Learning to Be the Wolf (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Calais's detailed proposal, with three explicit decisions: Alex is forced to kill the Witch Hunter in self-defense; the predator is selected from the existing bestiary; Rose's treatment is shown through cutscenes and conversations. Existing quest premises/roles, Ch12 Refuge cinematic and approved Witch Hunter boss contract remain [A/C]. Sources: [hub outline](mardenne_hub_outline.md) A2 and Ch12 Refuge adaptation notes (pp.90–93); production A2/A2.q1–q5; [boss planning](../book_one_boss_planning.md) §7; [discovery roster](../rules/book-one-discovery-placement.md) disc_029–032; existing exploration and economy rules. Approved design direction; not an implementation brief.

### 13.1 Identity, entry and mandatory cinematic

Fear, dependency and temptation. Calais is larger and more prosperous than Alainne, and Alex is still very much a city kid out of place. He is horrified by his first Devour, but Yarth teaches him to reinterpret it as a useful gift. Rose's health worsens, establishing an immediate human reason to seek help. Contrast ordinary village life and lighthearted work with predatory assignments.

Open with the full faithful Refuge inn exchange, not a summary or abbreviated tutorial. Follow the hub outline's Ch12 pp.90–93 notes and verify complete dialogue against manuscript before scripting. Preserve stolen bandit memories, whiskey, skateboard, Yarth as crow and “Spicy water,” Alex's forced humor, Rose's fear for him, the pistol handoff, crying, cigarette, discussion of why he uses ichor and Rose's brother, Alex's despair and private hope that saving Evan could make Evan love him back, then ichor and sleep. Keep internal thoughts private; no premature confession. The pistol handoff restores Rose's existing authorized ally actions, not playable control. The following separate Yarth/cat interlude remains subject to existing reveal decision. No compulsory alcohol purchase, new addiction meter or changed resource effects.

Alex has already unlocked Shadow Step and Devour. Respect existing TK, Telepathy, skate movement and dietary gates. Devour memories are past experiences, not precognition, omniscient tracking or a new resource system. No Time Stop, summoned wolf pack or playable Rose Lockpick. Rose remains injured and is normally at the inn during optional excursions unless an authored scene needs her.

### 13.2 Regional layout [P]

Working labels only; exact room count, coordinates and IDs TBD. Reuse Alainne's village kit with larger market, better inn and changed architecture/props.

```text
                     Calais inn (home base)
                              |
                         Market street
                      /        |          \
            Shepherd fields  Woodland     Hedge mage cottage
                              junction           |
                           /    |    \      Elemental grounds
                       Bandit Predator Smuggler
                        cache  woods    hideout

       Cottage return after confirmed Bitter Medicine finale:
       Witch Hunter confrontation -> treatment -> urgent departure
```

| Area | Function |
|---|---|
| Inn private room / common room | Opening cinematic, Rose, checkpoint/rest, ordinary supplies, optional conversations. |
| Market street | Merchant shipment contact, local gossip, directions to hedge mage; mundane activity and shop access. |
| Shepherd's fields | Fenced enclosure, wandering sheep, small field paths. |
| Woodland junction | Clear branches and short return routes, stolen-memory landmark hints when relevant. |
| Bandit cache | Familiar landmarks from memories, surviving bandits, protected one-time cache. |
| Predator woods | Tracks, old prey, stalking silhouettes, offspring encounter and final beast. |
| Smuggler hideout | Approach, ledge detour, ordinary guards, leader arena, return latch. |
| Hedge mage cottage | Treatment request, practical local magick, finale confrontation; safe initial visit. |
| Elemental grounds | Ingredient collection for Rose's treatment; final return is story-gated. |

Map note: smuggler hideout is reached from woodland junction, not through cottage or elemental grounds. Reserve witch hunter encounter for explicit finale commitment; cottage remains accessible at initial stage.

### 13.3 Mandatory and ambient character development [P]

Rose retains agency after pistol handoff. Show her pain, practical knowledge, concern for Tulio, and frustration with Alex's drinking without making her his caretaker. Alex checks on her between excursions, brings ordinary necessities and increasingly considers her welfare for its own sake. Mandatory dialogue before finale shows deterioration and motivates treatment even if optional content is skipped. Rose can bluntly recognize Alex's feelings for Evan early; use a short new exchange after the faithful opening, not an insertion into manuscript dialogue. Alex deflects awkwardly, not a full confession.

Illustrative new exchange, not manuscript quotation:
> Rose: You talk about that boy quite a lot.
> Alex: Yeah, well, he's my best friend.
> Rose: I didn't say he wasn't.
> Alex: Yo, why are you looking at me like that?

Yarth's support shifts from survival advice toward predatory thinking. His apparent usefulness must be credible, and his relationship with Alex can remain humorous as well as sinister. Optional barks at inn, fields and return from excursions develop ordinary friendship, but the faithful opening and required treatment quest establish the essential arc.

### 13.4 Quest roster

| ID | Title / source | Approved role | Discovery |
|---|---|---|---|
| A2.q1 | Bitter Medicine / Rose | Mandatory regional finale | Rose's worsening injury, cottage directions |
| A2.q2 | Patchwork the Past / Yarth | Optional | Yarth prompts Alex to examine stolen memories |
| A2.q3 | Counting Sheep / village | Optional | Shepherd in fields/market |
| A2.q4 | Sharpening Claws / Yarth | Optional | Yarth senses predator in woods |
| A2.q5 | No Questions Asked / village | Optional, boss within quest | Merchant at market |

**A2.q2 — Patchwork the Past.** Yarth encourages Alex to make use of the fragments that disturb him → short stolen-memory impressions of landmarks (distinct from Evan's pencil-like future previews) → follow recognizable features to bandit camp → confront survivors who were not at the roadside ambush → recover hidden cache. Proposed memory presentation: brief distorted overlays of a split tree, worn stone marker and familiar camp entrance, plus ordinary readable landmarks; no need to Devour a new target for required clues, no exact mind-reading map or future sight. Preserve memories as emotionally uncomfortable, not just treasure radar. One-time disc_029 cache: The Highwayman's Mark ×1 and Uncut Gemstone ×1 subject to level eligibility; not a second end reward. Ordinary bandit combat, no new boss. Optional lore line that Alex recognizes a place he has never personally visited.

**A2.q3 — Counting Sheep.** Shepherd hires Alex to return several wandering sheep. No supernatural reveal, enemies or surprise boss. Proposed lightweight herding interactions: approach from behind, use ordinary movement to guide sheep to enclosure; one has wandered near a hedge or side path. Sheep react with ordinary avoidance/bleating, not complex animal AI; if necessary use authored waypoints or simple interaction and return loops. Powers confer no meaningful advantage; no damaging or telekinetically throwing livestock, no requirement to use combat or optional Art. Reset/retry if sheep stray; never permanently lose quest target. Alex complains, grows increasingly exasperated, and earns modest fixed payment once. Example bark: “Yo, I've fought actual monsters. Why is this thing harder?” Exact sheep count and engine behavior TBD.

**A2.q4 — Sharpening Claws.** Yarth suggests hunting a native magickal predator → Alex enters its territory and examines tracks and old prey (disc_032 lore) → glimpses beast in distance or briefly sees it retreat → realizes it is hunting him → uses Devour on an offspring as authored → confronts adult beast. Preserve approved unsettling turn; this is Yarth deliberately teaching predation, not ordinary heroic monster hunting. Make optional quest clearly distinct from main path, no need to complete it to help Rose. Proposed staged stalking via silhouettes, sound cues and authored appearances; no expensive free-roaming hunter AI required. [A] Select the adult beast from the existing bestiary, favoring a suitable native magickal predator; do not commission or register a new species. Exact bestiary ID, offspring encounter presentation, Devour target eligibility, attack selection and resolution TBD in the brief. Do not invent a new summoning or Devour power, extra offspring loot or new moral meter. Reward ordinary authored loot/XP per balance, no duplicate discovery reward. Alex may be disturbed or try to rationalize what he did; Yarth reframes fear as hunger.

**A2.q5 — No Questions Asked.** Merchant hires Alex to retrieve shipment from smugglers who double-crossed him → approach hideout → bypass or fight ordinary guards → Shadow Step through explicitly authored safe gaps → confront upgraded Brigand leader using thrown fire potions → retrieve protected shipment → return for payment. Clues reveal both parties intended to cheat the other; avoid turning merchant into innocent victim. Yarth offers cryptic observations about space and distance, without premature lore or new power grant. Proposed optional ledge detour uses disc_030 (Silver Trinket ×2, Healing draught ×1); shortcut latch disc_031 after exploration must not bypass leader. Maintain safe alternate normal approach where needed and valid landing preview; do not allow arbitrary wall crossing or locked-door bypass. Leader uses ordinary Brigand behavior with telegraphed thrown fire potion variant; exact behavior/arena TBD, no mandatory new phase. Payment fixed once, cargo protected from loss/sale; no additional moral alignment system.

**A2.q1 — Bitter Medicine.** Rose's injuries worsen → Alex seeks local help → visit hedge mage cottage outside town → mage agrees to treat Rose for elemental ingredients, not cash → hunt appropriate local elementals and recover protected ingredient bundle → return to cottage after explicit finale confirmation → discover Witch Hunter accosting/arresting mage → mandatory boss → secure treatment for Rose → mage decides sadly to leave her community → Alex and Rose depart before Church reinforcements. First visit and ingredient collection may be available early; optional quests remain accessible until explicit final return confirmation. Warn of irreversible story commitment without spoiling confrontation. [A] Present Rose's treatment through cutscenes and conversations, not a playable medical mechanic. Exact treatment effect, scene location (cottage or inn), ingredient count and enemy family TBD; ensure treatment can be obtained without optional wealth or RNG. Do not fully cure Rose or eliminate later Geralt Manor flare-up. No mandatory extra escort fight or reinforcements.

Approved Witch Hunter: aggressive conventional enchanted sword fighter, one phase. Moves: advancing Sword Combination, glowing Enchanted Slash, Throwing Knife interrupt, Pursuing Lunge with committed trajectory, readable Parry and Counterattack. Shadow Step useful for avoiding committed lunge and flank; ordinary evasive/spacing counterplay works. No Chain suppression, wards or summons; reserve Inquisitor's Chain zone for A3. [A] Alex is forced to kill the Witch Hunter in self-defense. Stage the hunter's aggression so the lethal outcome is clearly defensive; no mercy/spare branch or mandatory Devour. Do not portray Alex as seeking an execution. This confrontation establishes later Church pursuit, not Father Emilio's discarded plot. Preserve mage's sadness at leaving and Alex's motive to help Rose, not abstract anti-Church heroism. Reward mandatory progression, treatment and compatible core XP/resources, not celebratory loot.

### 13.5 Progression

Faithful Refuge cinematic → free exploration and required Rose check-in → Bitter Medicine opens (initial cottage visit, ingredients) with optional q2–q5 available in any reasonable order → confirm final cottage return after ingredients → Witch Hunter confrontation → treatment and departure aftermath → A3 Abandoned Geralt Manor. No optional boss, purchase or alcohol needed. Do not gate initial opening on quest discovery; do not force optional order. Main-only route receives adequate supplies through existing economy. Distinct route inventory and knowledge; campaign interleaving unresolved.

### 13.6 Art and dependencies

Audit existing Alainne village, inn, woodland, bandit, elementals, Brigand and FX assets before new requests. Candidate gaps: nicer inn bedroom/window/bed, full Refuge cinematic props/poses (skateboard, whiskey bottle/glasses, crow, pistol handoff, Alex crying/asleep, Rose comforting/smoking, red-eyed toothed shadow tendrils), shepherd and sheep, cottage exterior/interior and hedge mage, predator and offspring, smuggler fire potion projectile, Witch Hunter distinctive sprite (approved boss does not register new runtime enemy ID), stolen-memory overlay treatment. No actual asset generation, registration or coverage audit.

Acceptance: opening preserves complete approved manuscript beat sequence; Rose's pistol and ally-state granted once; Devour and Shadow Step available but Time Stop and summoned wolves absent; memory trail distinct from Precognition; sheep quest entirely mundane and retryable; optional predation quest does not gate treatment; no unapproved extra Devour unlock; shipment/ingredients protected, rewards claimed once, shortcuts safe; final cottage return explicitly commits only after ingredient collection; mandatory Witch Hunter uses approved non-Chain moves and dies because Alex is forced to defend himself; no mandatory Devour; treatment shown through cutscenes/conversations and Church pursuit preserved, Rose remains injured for later story; no cross-route state leak, optional quests remain accessible until commitment. Exact existing bestiary predator ID, offspring staging, sheep mechanics, defensive-kill staging, treatment scene location/dialogue, economy and actual engine support remain to be resolved in briefs. No runtime change or tests performed.

## 14. S2 — Ardenne: A Mage's Duty (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Ardenne's detailed design, with explicit worldbuilding additions: the mage guild is rather small, many locals disdain magick, and its mages lament the Church's censorship and destruction of Elysian magickal knowledge that could have helped them enormously. Existing five quest premises and roles and the enhanced Stalker boss contract remain [A]. Exact puzzle mechanics, dialogue, encounter selection and implementation details remain open. Sources: [hub outline](mardenne_hub_outline.md) S2 and Hub 2 integration; production S2/S2.q1–q5; [boss planning](../book_one_boss_planning.md) §8; [discovery roster](../rules/book-one-discovery-placement.md) disc_049–052; existing environmental interaction, economy and exploration rules. Approved design direction; not runtime content.

### 14.1 Identity and entry

Responsibility, institutional authority and the limits of understanding. The refugees have reached relative safety; Sophetia is free to pursue Rainoc proactively. Ardenne is a functioning, relatively prosperous Imperial town, showing academic institutions, trade, civic assistance, ordinary family life and prejudices. Sophetia knows its conventions and carries authority that Alex lacks, but this does not mean that mages are broadly admired. [A] Ardenne's guild is rather small, and many locals disdain magick. Its members bemoan the Church's censorship and destruction of so much Elysian magickal knowledge, which they believe would have helped enormously in their present investigations. Avoid depicting Imperial society as uniformly cruel or enlightened. The Church's beliefs and behavior vary by individual and institution.

Enter with S1.q1 and S1.q3 complete: protected refugee supplies delivered and leyline map recovered. Revisit a few recurring refugee NPCs without requiring S1 optional completions; optional S1 flags affect reactions, not whether civilians exist or mandatory S2 content is reachable. Sophetia alone is playable; Tulio and Gretta support via authored dialogue/actions. Respect available Light, Warding and Arcane gates; no Sanity meter, premature Mercury scrying, directional Light arrow or playable companion utilities.

### 14.2 Layout and population [P]

Working labels, not room IDs or scaled geography. The small mage guild serves as a practical home base with checkpoint/rest under existing rules. [P] Favor a modest shared research room and compact archive over a grand academy; convey limited resources through props and dialogue, not a new scarcity system. Reuse rural Imperial town and refugee props with appropriate state changes.

```text
                       Ardenne market square
                   /             |             \
           Refugee quarter    Mage guild       Outskirts
                |                 |             /     \
          Supply/medical    Investigation    Hedge mage  Catacombs
              station         trail          /watercourse
                                 |
                        Warlock experiment site
                                 |
                           Enhanced Stalker
```

| Area | Function |
|---|---|
| Market square | Townspeople, ordinary trade, disputes, quest directions; ambient expressions of local disdain for magick. |
| Guild | Briefing, compact archive and shared instruments, small scholarly staff, experimental puzzles and ordinary merchant/support access if approved. |
| Refugee quarter | Safe but crowded shelters, ongoing aid, returning NPCs and family inquiries. |
| Supply/medical station | Protected supplies and distribution; no payments demanded from injured refugees. |
| Outskirts and watercourse | Hedge mage's home, illness clues, upstream trail and contaminated source. |
| Catacombs | Entrance, old ward network, undead encounters, optional glyph recess and return shortcut. |
| Investigation trail | Missing investigator's traces, residue, landmarks, evidence of warlock movement. |
| Experiment site | Abandoned research remnants, unsettling spatial details, approved Stalker arena and protected pursuit evidence. |

Final investigation branch is separate from optional locations; warn before irreversible commitment. Exact visit chronology and possible relationship to Evan's altered grove remain unresolved; no cross-route knowledge or inventory flags.

### 14.3 Character and worldbuilding beats [P]

Mandatory arrival establishes refugees' relative safety through one or two returning faces and visible ordinary life. A refugee recognizes Sophetia or thanks the group; preserve dignity, not a demand for praise. Tulio is relieved that civilians are safer but remains anxious about Rose. Gretta offers practical observations and helps survivors as appropriate, not clerical pronouncements. The guild requests Sophetia's aid because of her experience and role; scholars are competent people whose frameworks are incomplete, not buffoons. [A] Many locals disdain magick despite relying on mages in times of need. Guild members resent that the Church censored or destroyed so much Elysian research, leaving them without knowledge that could have helped enormously. Establish this frustration in the required guild briefing as well as optional Academic Disagreement and ambient conversations. Distinguish knowledge of Elysian magick from endorsement of the warlocks or the Mist ritual. [P] One scholar might point to gaps in a surviving reference or lament a missing treatise; exact title, history and contents are not established.

Illustrative new dialogue, not manuscript quotation:
> Guild scholar: We've measured it three times. It cannot be doing that.
> Sophetia: And yet it is.
>
> Guild scholar: Do you have any idea how much Elysian research the Church destroyed? Gods know how much of it we could have used now.

Sophetia can use institutional authority to investigate and protect a hedge mage, contrasting Alex's Calais experience. This parallel is for the player, not shared character knowledge. Do not imply universal legal immunity, introduce a reputation meter, or make Sophetia aware of Alex's encounter. Show practical compassionate work alongside her increasingly urgent pursuit.

### 14.4 Quest roster

| ID | Title | Approved role | Proposed discovery |
|---|---|---|---|
| S2.q1 | The Trail of Ash | Mandatory regional finale | Guild briefing |
| S2.q2 | Those We Saved | Optional | Refugee quarter |
| S2.q3 | Academic Disagreement | Optional | Guild laboratory |
| S2.q4 | Light Beneath the Earth | Optional | Guild/ward keeper |
| S2.q5 | A Mage's Duty | Optional | Local illness and accusation |

**S2.q2 — Those We Saved.** Revisit the refugees from S1 → speak with families and medical/supply workers → identify unmet needs → arrange and deliver protected aid through dialogue, guild/civic stores or available donations → return to the quarter. Proposed small objectives: organize food/blankets, obtain compatible medical supplies and pass a message or inquiry about separated relatives. Do not promise a reunion or cure for everyone; show one tangible improvement and ongoing uncertainty. A resident may resent the pressure on town resources while another volunteers help; avoid a caricature or universal prejudice. Use S1 completion-specific barks (Chain aid, armed volunteers or cathedral relief) only where earned, with sensible baseline for main-only route. No required player money or new healing utility; aid is not random loot and cannot be sold. Reward social/world consequence, modest compatible resources/XP where budgeted, no refugee fee. Exact aid objectives and NPC identities TBD.

**S2.q3 — Academic Disagreement.** Guild researchers hold incompatible theories of Mist-altered matter → Sophetia helps run several controlled tests → ordinary results establish expected elemental interactions → one repeatable result violates the model → scholars disagree about interpretation → Sophetia reflects on limits of existing knowledge. [A] The researchers explicitly lament the Church's censorship and destruction of Elysian magickal knowledge; the loss of potentially useful research compounds their frustration. Do not invent a recovered complete Elysian archive or imply the lost material already explained the Beyond. Proposed lightweight experiment stations use existing Arcane/inspection/glyph vocabulary or authored interaction sequence: identify reagent/residue, select a known elemental relation from readable notes, activate the experiment, inspect result. First controls must be understandable without prior real-world science knowledge. The anomalous outcome is authored, not a wrong player answer or an unsolvable puzzle; replay is allowed. No actual Beyond explanation, invented elemental law treated as established canon, new research minigame engine, new spell grant or retcon. Keep guild scholars thoughtful even when frustrated. disc_051 is lore through the existing experimental result; no duplicate loot. Reward knowledge and appropriate ordinary quest XP if budgeted. Exact reactions/experimental demonstration TBD in worldbuilding and scene brief.

**S2.q4 — Light Beneath the Earth.** Ancient catacomb wards are failing → enter tomb corridors → encounter ordinary undead → inspect damaged ward nodes → restore them through existing glyph/Arcane semantics (Bind, Flow, Ward, Reveal as applicable) → resolve central ward and exit. Proposed room rhythm: entrance clue, side passage and undead, ward junction, deeper crypt, central restoration; optional recess puzzle disc_049 (Rune of Economy ×1, Enchanted Crystal ×1, level eligibility applies), and disc_050 restored return mechanism/shortcut. Preserve normal alternate access and retryable puzzles, no irreversible wrong glyph choice. Optional revenant/wraith miniboss candidate remains [P], select existing undead archetype if a boss adds useful pacing; otherwise ordinary encounter guarding final ward suffices. Do not register a new enemy, extra boss payout or new Light mechanics. Keep catacombs distinct from Couronne necromancer site (failed old infrastructure rather than deliberate desecration). Exact ward count, puzzle implementation, enemy selection and optional boss decision TBD.

**S2.q5 — A Mage's Duty.** Townspeople have fallen ill and accuse a local hedge mage of forbidden magick → Sophetia uses professional standing to prevent premature punishment while investigating → interview mage and affected residents, examine common water source → follow upstream clues (tracks, altered water, abandoned belongings) → discover a native magickal creature contaminating the water → defeat it → recover protected evidence and report to authorities → mage cleared. Illness investigation is about ordinary magickal ecology, not a secret Beyond conspiracy or deliberate poisoning by mage. Proposed proof bundle uses witness observations, Arcane inspection where supported, and creature evidence; ordinary readable clues ensure completion. No medical diagnosis minigame, forced bribe, new court system or guaranteed instant recovery of everyone. Select suitable existing native creature rather than design new species unless later approved. Exact contamination mechanism and adjudication dialogue TBD. disc_052 optional side path (Healing draught ×1, Antidote ×1) remains distinct from evidence. This is a thematic contrast to Bitter Medicine: Sophetia can act through legitimate channels whereas Alex was forced into lethal self-defense. Do not make institutions universally fair; her status changes how she is heard. Local disdain for magick makes the accusation credible and her intervention consequential, rather than suggesting universal deference to the guild. Reward compatible resources/XP and visible change in local NPC reactions.

**S2.q1 — The Trail of Ash.** Local mage guild reports unusual disturbances and a missing investigator → review leyline map and known reports (S1 prerequisite already guaranteed) → follow trail into countryside → discover investigator's traces/abandoned equipment and evidence of recent warlock activity → locate abandoned warlock experiment site → confront genuine Beyond entity → recover protected evidence pointing toward Rainoc's movements → report/advance to Fort Grossir. Proposed sequence: an initial briefing and accessible clue area, then explicit commitment before final site; optional quests remain available until warning accepted. No new compulsory companion escort or optional Art. Investigator's fate remains unassigned; do not assume death, rescue or identity. Exact evidence medium and next location linkage TBD; reveal only recent warlock activity and useful direction, not Gate/outer god truth or a definite link to Evan's grove. The scene can feel alien through impossible spatial geometry, shadows and silence rather than adding new simulation systems.

Approved boss: enhanced existing Beyond Stalker (`beyond_stalker`), tall emaciated humanoid with unnaturally articulated limbs. One phase with Distended Strike (impossible arm reach), Shadow Displacement (readable emergence distortion), Ambush Strike (overhead after displacement), Fractured Manifestation (several displaced images, one real with consistent readable distinction), Shadow Bolt. Concentrated white Light disrupts displacement and briefly forces manifestation; ordinary attacks and available Warding/evasion suffice. No optional spell required, no Sanity meter, no elaborate perception system or added phases. Preserve unsettling stillness alternating with sudden action. Use existing Stalker art/FX and sprite duplicates where feasible; exact distinction cue, arena, timings and checkpoint TBD. Defeat resolves immediate threat, evidence remains guaranteed and protected. Do not assume destruction of entity beyond its physical manifestation. Core progression and appropriate XP/resources per approved economy.

### 14.5 Progression and exit

Arrival and required refugee/companion beat → guild briefing opens main investigation and optional quests → free town/region exploration; q2–q5 in flexible order → follow investigation trail when ready → explicit warning before final experiment site → enhanced Stalker confrontation → recover evidence → necessary report/transition to S3 Fort Grossir. Mandatory path establishes safety of refugees, the small guild's frustration over censored/destroyed Elysian knowledge, local disdain for magick and pursuit direction without optional completion. No required merchant spending or random drops. Cross-route interleaving remains open. Optional choices and one-time rewards persist; use current checkpoint/respawn contracts.

### 14.6 Asset audit and acceptance

Reuse Calais/Alainne Imperial architecture, S1 refugee NPCs/props, existing undead, glyph FX, rural roads, existing Stalker and white Light FX. Candidate gaps after audit: modest guild interior with compact archive and shared laboratory instruments, refugee quarter state variants, controlled experiment props/effects, catacomb ward nodes and doors, watercourse/contamination visual state, hedge mage and local authority NPCs, abandoned research site, Stalker stretch and manifestation distinction effect if not already supported. No new Stalker sheet by default; reuse existing bestiary creature for watercourse and potential undead encounter.

Acceptance: S1 required map/supplies state honored; main-only route sees rescued refugees, the guild's limited scale, local prejudice and the loss of Elysian research, and receives pursuit evidence; S1 optional reactions conditional and nonblocking; experimental anomaly is deliberate, readable and replayable without lore spoiler; catacomb glyphs use existing semantics, no required optional boss or new power; illness evidence clears mage without forced combat against civilians; no implied shared knowledge of Calais; Stalker is genuine Beyond entity with approved one-phase kit and reliable true-image cue; ordinary attacks sufficient, no Sanity mechanic; protected quest items and unique discovery rewards not duplicated; no optional quest cutoff until confirmation, safe retry and guaranteed main-route budget. Exact missing investigator fate, experiment, ward design, creature IDs, optional catacomb boss, evidence and numerical tuning remain open. No runtime changes, asset audit or tests performed.

## 15. E3 — Third Camp near Hope's Crossing: No Way Back (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved the Hope's Crossing design pass in chat ("Approved"). Layout, quest flows, companion development and proposed encounter staging are approved design direction. Existing five quests, roles, revised Somewhere Quiet outcome and Sir Goff contract remain [A]. Exact Goff fate, drone escort implementation, phantom depletion behavior, dialogue, room counts, balance and asset coverage remain open for individual production briefs. Sources: [hub outline](mardenne_hub_outline.md) E3, route-wide companion requirements and E3 personal quest adaptation notes; production E3/E3.q1–q5; [boss planning](../book_one_boss_planning.md) §9; [discovery roster](../rules/book-one-discovery-placement.md) disc_013–016. Approved design direction, not runtime content.

### 15.1 Identity and entry

Complicity, manipulation and human cost of war. Progress Rainoc's mentorship from competence (E1) through responsibility (E2) to shame (E3). Evan's increasing confidence and capability do not make him indifferent to civilians. He questions the operation and experiences real moral discomfort; Rainoc exploits his shame at prior helplessness and fear for Emera and Veraken, persuading him to double down. Do not portray the manipulation as an objectively correct moral argument or move Evan's eventual desertion or child scout scene into E3.

Military camp is comparatively orderly and provisioned. Nearby Hope's Crossing, roads and improvised shelters are crowded by refugees, with shortages, rising prices and rumors of Elysian machines and warlocks. Show prices and shortages through authored dialogue and limited appropriate stock where existing economy supports it; no compulsory hardship surcharge or dynamic economy system. Maintain Evan's independent route state, existing TK, Telepathy and Precognition grants; no combat Sketch, playable companion utility or new power. He remains genuinely affectionate toward Emera and Veraken and increasingly conscious of Alex's absence.

### 15.2 Layout and population [P]

Working labels only; reuse camp, rural Imperial town and road kits. Exact room IDs and geography TBD.

```text
                   Third Camp / home base
                 /           |            \
      Hope's Crossing    Woodland valley    Mountain approach
             |           /       |    \           |
       Refugee road   Recon   Shelter  Glen    Confirmed assault
             |        route                         |
       Abandoned wagon                          Sir Goff / pass
```

| Area | Function |
|---|---|
| Camp | Rainoc, Case's drone station, Mays's research station, living quarters, rest/checkpoint and provisions under existing rules. |
| Hope's Crossing | Ordinary shops with limited comforts, refugees, rumors, directions to glen. |
| Refugee road | Families seeking safety, overloaded wagons, path to abandoned wagon. |
| Woodland valley | Terrain-interrupted comms, drone escort segments, safe vantage and observation. |
| Roadside shelter | Abandoned interior, phantom encounter and environmental investigation. |
| Peaceful glen | Native elementals and quiet nighttime outing; no enemies, hidden threat or reward chest. |
| Mountain approach / pass | Imperial defensive positions, authored combat progression, final knight arena and revelation of civilian consequences. |

Final assault is isolated behind a commitment warning; visiting ordinary woods, roads or the approach cannot accidentally close region. Nighttime glen scene is authored and does not lock optional exploration.

### 15.3 Character and worldbuilding beats [P]

Rainoc praises Evan's progress and invokes his fear of being useless. Case discusses civilian movements as intelligence, without gratuitous cruelty; his tinkering and ordinary mannerisms evoke Alex. Mays treats refugees' psychological symptoms as valuable evidence. Evan notices the human cost in required arrival and finale beats even if optional quests are skipped.

Veraken is increasingly comfortable with Evan; include a short scene of Evan teaching him to draw or talking about school and a future in Haven. Veraken does not need to admire military life to admire Evan. Emera is exhausted by camping, homesick and perceptive about Evan's attachment to Alex. Preserve her agency and genuine affection, not jealousy or antagonism. The mandatory Somewhere Quiet outing makes Evan's romantic longing apparent without an explicit mutual confession or premature reunion.

Illustrative new camp dialogue, not manuscript quotation:
> Veraken: Do they really have schools where you just learn how to draw?
> Evan: Yeah. Well, there's a little more to it than that.
> Veraken: Sounds better than learning how to fight.
> Evan: Yeah. It is.

Ordinary art, shared food, humor and thoughts about Alex should remain visible in mandatory progression. No new relationship meter or optional gate to these themes.

### 15.4 Quest roster

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| E3.q1 | No Way Back / Rainoc | Mandatory regional finale | Rainoc after q4 |
| E3.q2 | Eyes in the Sky / Case | Optional | Case at equipment station |
| E3.q3 | Residual Effects / Mays | Optional | Mays at research station |
| E3.q4 | Somewhere Quiet | Mandatory personal prerequisite | Emera at living quarters |
| E3.q5 | The Things We Carry | Optional | Refugee family by road |

**E3.q4 — Somewhere Quiet.** Emera expresses exhaustion and homesickness → Evan visits Hope's Crossing for blankets, clean clothes and small comforts → hears about a nearby glen of peaceful native elementals → invites Emera there at night → they enjoy its beauty → Evan makes a half-hearted romantic advance → Emera gently declines, saying that part of their relationship is over and recognizing that he is already with someone else → Evan is confused → share evening peacefully. This is the approved changed adaptation of Ch13 Panorama pp.103–104, not the original frustrated separation. Do not import the original argument, make Emera resent Alex, force Evan to confess or treat her as a romance reward. No attack, hidden corruption, boss, optional trust choice, collectible or forced combat. Provide guaranteed authored acquisition of comfort items without player wealth gate; no new economy loophole. Ordinary native elemental ambience, quiet music and restrained camera. Completion after conversation unlocks q1. disc_016 is the character moment itself, not extra loot.

**E3.q2 — Eyes in the Sky.** Case assigns escort of reconnaissance drone through valley where terrain disrupts communications → accompany it between authored signal/vantage points → protect it from hostile creatures → view surveillance feeds of Imperial soldiers, refugee caravans and settlements → reach safe return/report. Proposed implementation: drone travels short scripted segments and pauses at fixed checkpoints rather than requiring elaborate dynamic navigation. At pauses, allow ordinary combat and protected progress; safe checkpoint retry if disabled, no permanent quest failure or optional mandatory power. Exact drone behavior/HP, waypoint count and supported escort mechanics TBD; if engine lacks moving escort, use authored stationary protection encounters at successive signal stations. Case reads the observations tactically, while Evan notices families and wagons. Do not reveal exact future enemy locations or cross-route events. disc_013 provides map/valley route and observed refugee-movement lore, not omniscient intelligence. Reward compatible XP/resources under economy, no permanent drone companion.

**E3.q3 — Residual Effects.** Mays asks Evan to investigate abandoned shelter associated with psychological symptoms after Mist exposure → examine damaged furnishings, travelers' messages and evidence of disturbed perception → encounter subjective distortions and phantom entities → drive them off and return observations. Preserve established E1 phantom contract: Sanity-only attacks where designated, no automatic conversion into HP damage, at 0 Sanity insanity and horrifying visions as in E1.q5 [A 2026-12-26]. Proposed staging: familiar space seems subtly different upon return, fragmentary messages and unsettling whispers; distinguish authored audiovisual effects from physical map changes, readable encounter tells and safe retry. No premise that all refugees become violent or that mental illness is equivalent to monstrosity. Mays is delighted by findings and Evan's sensitivity, Evan disturbed. No premature revelation of military Mist responsibility, Gate or Beyond truth. disc_015 concealed compartment yields Artist's Pendant ×1 (draft, level eligibility applies); no phantom loot rolls or duplicate reward. Exact messages, phantom behavior and depletion handling TBD; use approved existing horror/reveal mechanics and resolve open E1 Sanity contract consistently before implementation.

**E3.q5 — The Things We Carry.** Refugee family explains that they fled an attack and abandoned wagon → Evan volunteers → follows road to wagon → avoids or defeats nearby hostile creatures using existing encounters → retrieves protected family possessions such as toys, letters and keepsakes → returns them. Focus on what matters to people, not inventory resale. Keep belongings protected, non-sellable, nonconsumable and guaranteed obtainable; no forced payment to family or player theft branch. Optional disc_014 is separate abandoned supply cache (Healing draught ×1, Silver Trinket ×1), not taking the family's belongings. Family gratitude and ordinary dialogue contrast with military discussion of refugee movements as logistics. Choose recurring civilian details or faces without requiring previous optional quests. No added boss or escort challenge. Exact family possessions and encounter selection TBD.

**E3.q1 — No Way Back.** Unlock after q4 completes. Rainoc frames seizure of mountain pass as necessary disruption of reinforcements and supplies; downplays civilian evacuation function. Explicit point-of-no-return warning before commitment → fight through ordinary Imperial defenders → confront Sir Goff, professional knight in enchanted armor → defeat him and secure pass → reveal that hundreds of refugees are now trapped → Evan challenges Rainoc → required aftermath of manipulation before departure. Proposed visual aftermath: from safe overlook/secured road, show civilian wagon queues and people unable to proceed; scale with grouped silhouettes/props, not hundreds of simulated agents. Do not portray Goff as gratuitously cruel or make refugee harm a player-chosen reward. Exact Goff fate remains open; no mandatory execution assumption. Preserve Evan's objections and Rainoc's invocation of shame and protection of Emera/Veraken; Evan doubles down on becoming a better soldier, not immediate desertion. Illustrative new dialogue only:
> Evan: You said we were stopping reinforcements. Those are families down there.
> Rainoc: And what happens to your family if you let the Empire dictate where we can go?
> Evan: That doesn't make this right.
> Rainoc: Then become good enough that you never have to stand helpless and watch someone you love die again.

Do not present Rainoc's argument as resolving the moral contradiction. No player choice reverses the required pass seizure or canonical aftermath. No child scout scene in this hub.

Approved Sir Goff kit: one phase; Heavy Sword Slash, Advancing Combination, Enchanted Charge, Magickal Ground Slam, Armored Guard. Armor reduces damage and weakens temporarily when staggered; flanking more efficient, normal attacks remain viable. Precognition assists anticipation and movement; no compulsory armor-breaking puzzle, optional Art, new phases, summons or reinforcements. Reuse shared sword and armor FX where practical, distinctive Goff artwork as needed. Exact stats, arena, fate and timings TBD. Core progression, appropriate XP and gear/supplies per existing budget, not celebratory refugee-harm rewards.

### 15.5 Progression and exit

Arrival and refugee/camp contrast → mandatory companion beats and q4 opens, optional exploration available → q4 village errands and nighttime glen scene → Rainoc unlocks q1 → finish any remaining optional quests → explicit assault commitment → Imperial defenders and Sir Goff → reveal trapped refugees and required confrontation with Rainoc → E4. Preserve q4 prerequisite and regional closure only after required aftermath; optional quests cannot be accidentally cut off. Main-only route is funded and sees essential relationship and moral beats. No optional quest, boss or random loot required. Cross-route interleaving remains unresolved.

### 15.6 Art, production and acceptance

Reuse previous military camp, village, forest, refugee and Imperial combat assets. Candidate gaps after audit: crowded roadside/evacuation props, abandoned wagon and protected keepsakes, blanket/clothing bundle, drone escort/observation presentation, abandoned shelter and phantom overlays, peaceful glen nighttime plate and native elemental ambience, Evan/Emera quiet outing poses, mountain pass and guard positions, Sir Goff distinctive armor and enchanted FX. No actual art generation or audit.

Acceptance: q1 cannot open before q4 conversation; q4 affordability guaranteed and no hostility in glen; mandatory path preserves gentle rejection and implicit Alex recognition; drawing remains ordinary, no new power; q2 retryable and does not strand required content; q3 preserves Sanity-only phantom rules and readable encounter/retry contract; q5 family belongings protected separately from optional treasure; q1 approved armor mechanics with no optional power gate; visible civilian consequence and mandatory Rainoc manipulation, no early scout/desertion or new Goff fate; optional completion and reward claims persist; no cross-route state leakage. Exact drone implementation, phantom depletion behavior, Goff fate, dialogue, room counts and balance remain for individual production briefs. No runtime changes or tests.

### 15.7 Next production pass (workflow note)

After the 15 detailed regional designs are approved, convert each hub and each quest into individual production briefs against the existing unit IDs and brief template. Specify entry/exit flags, room-by-room layout (bounds, depth lanes, exits and interactables), NPC placement and state, complete dialogue/cinematic scripts with manuscript fidelity checks, encounter compositions and behavior, puzzle and retry rules, actual catalog reward quantities and merchant stock, art/audio coverage and missing requests, accessibility and acceptance tests. Reuse shared systems and asset kits rather than inventing mechanics per quest. Review dependencies and unresolved cross-route interleaving before committing campaign order; Claude integrates registry/content, tuning, validation and generated context. These are next-phase deliverables, not represented as finished by the current regional planning pass.

## 16. A3 — Abandoned Geralt Manor: Sanctuary (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Geralt Manor's detailed design and clarified the hedge mages' culture: after initial suspicion fades, they find much in common with Alex; most are self-taught, grew up with unusual gifts few others understood, are less orthodox than college wizards, and view magick as an art of self-discovery. Existing five quests, roles and Chainer Inquisitor encounter remain [A]. [A] Alex bonds with them over feeling that he does not fit in, beyond their common magickal experiences. After the healer heals Rose, Alex deliberately spares the defeated Inquisitor to draw Church pursuit away from the village, allowing the community to stay. Exact dialogue and technical details remain open. Sources: [hub outline](mardenne_hub_outline.md) A3 and route-wide companion requirements; production units A3/A3.q1–q5; [boss planning](../book_one_boss_planning.md) §10; [discovery roster](../rules/book-one-discovery-placement.md) disc_033–036. Approved design direction; no runtime content.

### 16.1 Identity and entry

Persecution, acceptance and what it means to be a monster. Rose's injuries flare up despite Calais treatment, forcing Alex to stop traveling and shelter in the decaying abandoned manor. The hidden hedge mage community provides acceptance grounded in human relationships rather than Yarth's predatory encouragement. [A] Once they warm up to Alex, they discover considerable common ground: most taught themselves magick, growing up with strange gifts few people understood. They are much less orthodox than college wizards and approach their art as a form of self-discovery. Their shared alienation is just as important as their powers: Alex recognizes people who know what it feels like not to fit in, and they recognize that feeling in him. Distinguish legitimate grievances about Church persecution from justification for Alex's later actions. Alex's longing for Evan, genuine friendship with Rose and increasingly strange affinity with Beyond entities coexist.

Alex alone playable; Rose remains injured supporting ally with pistol restored in Calais. Existing TK, Telepathy, Shadow Step, Devour and skateboard abilities only; no Time Stop before K04, no summoned wolf pack, no playable Rose Lockpick. Treat Rose's care through cutscenes/conversations, no medical or addiction management minigame. No early Gate or outer god explanation.

### 16.2 Layout [P]

Working room labels, not IDs or measured dimensions. Reuse existing Imperial architecture/forest and interior props.

```text
                       Manor entrance hall
                   /             |           \
            Living quarters   Grounds      Sealed wing
             /          \        |          (memories)
         Kitchen     Storage  Woodland junction
                              /       |       \
                       Temporal   Apprentice  Hidden hedge
                        anomaly     trail      mage community
                                                   |
                                            Sanctuary finale
```

| Area | Function |
|---|---|
| Entrance hall | Circulation; recognizable landmark between house wings. |
| Living quarters / kitchen | Mandatory Rose scenes, checkpoint/rest under existing rules, fireplace, bedding and optional repair state. |
| Storage and grounds | Salvageable furniture, firewood, gardener's shed disc_036. |
| Sealed manor wing | Former occupants' belongings, apparitions, curious minor Beyond entity and one optional cache. |
| Woodland junction | Branches to temporal anomaly, apprentice trail and hidden mage settlement. |
| Temporal anomaly | Authored repeated motion and timing traversal, adapted creature encounter. |
| Apprentice trail | Ingredient-gathering area, evidence of missing apprentice, native creature territory. |
| Hidden community | Healer, scattered shelter/cottages, persecuted hedge mages; distinct from haunted wing, not accessed through mandatory paranormal puzzle. |
| Sanctuary finale | Church discovery and Inquisitor encounter, protected aftermath/exit. |

The community should be reached early in mandatory story progression, enabling its optional assignment without forcing finale. No secret entrance puzzle or ability choice can block treatment. Initial discovery and first treatment dialogue are separate from confirmed final return/confrontation; exact trigger staging remains to be approved.

### 16.3 Character and worldbuilding beats [P]

Mandatory arrival establishes Rose's pain and Alex's willingness to stop and care for her even though he desperately wants to reach Evan. Show small everyday activities, shared food, conversation and mutual teasing independently of optional Home Improvement. Alex's practical ingenuity is a genuine asset; avoid making every success Yarth's doing. Rose retains agency, gives advice and expresses preferences without becoming his therapist or a romantic alternative to Evan. She can catch him comparing the manor to a place Evan might enjoy, or imagining what Evan would draw. No confession or reunion.

Illustrative new dialogue, not manuscript quotation:
> Rose: It needs a little work.
> Alex: Yo, it's got four walls. Mostly.
> Rose: Three and a half.
> Alex: See? You're looking at it all negative.

The hidden mages' initial suspicion is reasonable in light of their danger. A healer offers care without payment. [A] Initial caution develops into genuine rapport, not merely tolerance or admiration of Alex's strength. Most hedge mages recognize something of their own childhoods and self-directed development in Alex's experience of a strange gift. [A] Their connection extends beyond magick: they bond over feeling out of place, being misunderstood, and finding companionship among people who accept them. Show ordinary conversation, humor and belonging as well as discussion of techniques. Alex need not perform or demonstrate his power to be welcome. The community is a home its residents have made for themselves, not merely a refuge or source of assistance. Their magick is personal, exploratory and less orthodox than college wizardry. Make this explicit in mandatory Sanctuary conversations, with optional exchanges about how individual practitioners discovered their gifts, developed techniques through experimentation and learned to understand themselves through their art. [P] Show a few personal notebooks, improvised implements and differing approaches to similar problems, rather than a standardized classroom or uniform ritual practice. Exact practices and dialogue require later design. The apprentice's admiration reinforces this genuinely human source of acceptance. Mages have different opinions of warlocks; shared experiences do not imply identical metaphysical origins, unconditional approval of Devour, or that all forbidden research is harmless. Preserve the distinction between self-discovery and Yarth's encouragement to embrace predation. Alex's first experiences of acceptance are fragile but meaningful; do not manufacture a betrayal by the community. Yarth encourages Alex to question fear, identity, space and time, with no explicit revelations beyond approved story gates.

### 16.4 Quest roster

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| A3.q1 | Sanctuary / Rose | Mandatory regional finale | Rose's injury flare-up, discovery of hidden community |
| A3.q2 | House of Memories / Yarth | Optional | Unusual apparitions in sealed wing |
| A3.q3 | A Matter of Seconds / Yarth | Optional | Temporal disturbance in woodland |
| A3.q4 | The Witch's Apprentice / community | Optional | Missing apprentice report after initial community discovery |
| A3.q5 | Home Improvement / Rose | Optional | Manor living quarters |

**A3.q5 — Home Improvement.** Rose and Alex decide to make a room habitable → gather firewood on grounds → salvage suitable bedding/furniture from abandoned storage → clear debris and arrange room using ordinary interaction and tagged TK props → light hearth and finish. Proposed a few short interactions and prop-state swaps (cold hearth to lit, cluttered to cleared, bare sleeping area to bedding), not a new crafting/building simulation. Ordinary fallback for necessary interactions if needed; no dynamic physics dependency. Alex complains but takes genuine pride in the result; Rose notices. disc_035 is persistent improved room state, not rest buff, XP farm or duplicate reward. disc_036 abandoned gardener shed supplies (Healing draught ×2, Antidote ×1, draft) separate from community resources; no stealing from persecuted mages. Mandatory path has baseline habitable shelter even without quest, no treatment or rest gated by optional work.

**A3.q2 — House of Memories.** Yarth notices something in the abandoned wing → investigate sealed rooms via authored ordinary access → witness apparitions reenacting fragments of former residents' lives → examine physical belongings and compare the impressions → encounter a minor Beyond entity feeding on emotional residue → entity shows curiosity toward Alex → reach old belongings/cache. This is place-linked supernatural environmental storytelling, not stolen Devour memories or precognition. Proposed fragments: family at dinner, an argument in hallway, a quiet bedroom scene; exact family history, reason manor abandoned and chronology remain TBD, do not assert tragic murder or Church involvement without approval. Use silhouettes, looping gestures and short audio rather than elaborate NPC simulation. Entity need not be hostile or killed; choose an appropriate existing bestiary entry if available, identity TBD. Yarth questions distinctions between place, memory and person without explicit cosmology. disc_033 Antique Coin ×2 and Silverware ×1 (draft) from abandoned belongings, one claim; no reward for killing curious entity. Do not force combat or an optional Art. Exact encounter reaction/reset and access props TBD.

**A3.q3 — A Matter of Seconds.** Yarth directs Alex to woodland temporal disturbance → observe leaves reverse, repeated sounds, discontinuous creature motion → traverse a few authored timing hazards → hunt a native magickal creature adapted to anomaly → resolve and inspect optional recess. Suggested banter: Alex notices something moving backward; Yarth asks “Backward relative to what?” Proposed timing puzzle: repeated visible motion and predictable traversal windows; conventional waiting/movement and available Shadow Step where authored, no Time Stop or new chronokinesis unlock. Avoid actual global rewind, timer inversion or inaccessible camera effects. Use local looping animation, sound and hazard state only; safe retry if hit. Select suitable existing bestiary creature where possible, exact species and adaptation behavior TBD; no new boss registration. disc_034 The Wolf's Jaw ×1 (draft, level 9 eligibility) is the sole proposed recess reward; no extra copy from combat. Exact anomaly origin remains unassigned; do not treat it as proof Alex created it. Foreshadow later power without granting it.

**A3.q4 — The Witch's Apprentice.** Community reports young apprentice missing while gathering ingredients → follow ordinary clues and abandoned basket/ingredients into woods → locate apprentice in territory of hostile native creature → defeat or otherwise resolve the creature as authored → rescue and return apprentice via short safe return or cutscene. Proposed no complex escort AI or extra boss. The apprentice's greater fear is discovery by Church; they admire Alex's shadow abilities and ask him about them. Alex is bewildered that someone sees him as interesting or capable rather than frightening. Suggested exchange, not canon dialogue: apprentice asks whether he can really do that with shadows; Alex asks whether they're not freaked out; apprentice says it was amazing. Do not grant teaching system, apprentice warlock awakening, new follower or forced Devour. Grounded acceptance independent of Yarth, not a justification of later harm. Exact creature, apprentice identity/age/dialogue and return implementation TBD; reuse native bestiary where suitable. Optional reward appropriate aid/XP if budgeted, no charge to healer or family.

**A3.q1 — Sanctuary.** Rose's flare-up makes travel impossible → Alex discovers hidden hedge mage community in woods → initial suspicion and dialogue → growing rapport over shared alienation, unusual gifts and self-taught magick → healer agrees to help without payment → healer treats Rose through authored cutscenes/conversations before the finale; the healing is partial, but she is sufficiently recovered to travel [A 2026-12-30] → Church patrol investigating disappearances/suspicious activity closes in → after confirmed finale commitment, Chainer Inquisitor discovers community → Alex intervenes → approved regional boss → Alex deliberately spares the defeated Inquisitor to redirect Church pursuit toward himself and away from the village → Alex and Rose leave for Bellereve so the residents can remain in their community. Do not require optional quests, cash, medical mechanic or random supplies; do not imply the healer's help depends on apprentice rescue. Exact time progression and scene location TBD; allow optional exploration after first visit until confirmed confrontation. [A] The Inquisitor survives and the hedge mage community does not need to abandon its village. Alex intentionally takes the danger upon himself after Rose has been healed, rather than simply escaping or accepting the community's displacement. This is a fixed nonlethal narrative resolution, contrasting with the forced lethal self-defense in Calais. Stage the outcome so his deliberate decision and diversion of Church attention are clear. Exact dialogue, how the Inquisitor reports the encounter, and the pursuit staging remain for the production brief; do not invent a lasting guarantee against all future persecution. No extra mandatory patrol boss or evacuation escort.

Approved Chainer Inquisitor: one phase; Mace Strike, Chain Lash (stagger), Chain Binding (brief immobilization), Chain Ward (temporary stationary suppression zone), Consecrated Strike (enhanced mace blow, recovery). He attempts to fight from within wards. Chain suppression disables warlock abilities only within ward radius; ordinary movement and physical attacks remain usable. Ward cannot cover entire arena. Alex can lure him out, attack physically, or cast from outside ward. Shadow Step from outside follows approved targeting/landing and suppression constraints; no unapproved ward bypass. **Mandatory arena contract:** accessible throwable physical props outside ward radius. Ordinary physical projectile launched by Telekinesis outside ward crosses boundary and hits normally; ward blocks shadow magick, not physical momentum. Preserve this manuscript-established interaction for later Chainer fights, not an exploit. Do not make props/optional Art sole viable strategy; verify a normal legal build and safe retries even when props depleted. Proposed arena readable ward edge, unobstructed exterior space and multiple prop positions; exact props, replenish rules, collision and tuning TBD. The boss defeat must transition to a living, defeated Inquisitor and the authored sparing scene; no lethal finisher, Devour consumption or kill/spare choice for this boss. No mandatory Devour, no new Chain spell grant. Foreshadow LaCoeur captivity, maintain difference from non-Chain Calais hunter. Core XP/progression and compatible resources under existing economy.

### 16.5 Progression and exit

Arrival and mandatory domestic/Rose scene → Sanctuary initial discovery and healer agreement → optional q2/q3/q5 available, q4 opens after community introduction → treatment/healing dialogue and flexible exploration → Rose well enough to travel before finale (partial healing) → explicit point-of-no-return warning before Church confrontation → Inquisitor defeated but spared → Alex draws pursuit away and departs with Rose, leaving the village intact → A4 Bellereve. Do not prematurely trigger finale by revisiting healer or helping apprentice. Main-only route sees the hedge mages' genuine rapport with Alex and their philosophy of magick as self-discovery, shared feelings of not fitting in, Rose's care and Alex's longing for Evan. Home Improvement and other optional states persist until regional closure; no free crafting/rest buff, optional farming or cross-route state sharing. Campaign interleaving remains unresolved.

### 16.6 Art, production and acceptance

Audit existing village/interior/woodland/undead/Beyond/Chainer assets before requesting work. Candidate gaps: manor exterior and entrance hall, habitable and ruined room prop variants, fireplace, furniture/bedding, old family objects, apparition silhouettes, local temporal looping effects, native adapted predator if existing assets insufficient, hidden hedge mage settlement and healer/apprentice NPCs, Chain ward boundary/physical prop feedback, Rose treatment and domestic interaction poses. Reuse existing Inquisitor/mace/Chain effects and native creatures where appropriate. No actual asset creation, registry, audit or runtime code.

Acceptance: flare-up and care mandatory, no optional wealth or rescue gate; q4 unlocked by early community introduction; optional room state visible/persistent without new rest buff; q2 noncombat resolution and distinct memory presentation; q3 timing works without Time Stop; q4 acceptance independent of Yarth and no complex escort required; mandatory Sanctuary dialogue establishes the self-taught hedge mages' shared experiences with Alex and less orthodox approach without conflating their gifts with warlockhood; q1 ward edge readable and partial arena, physical TK projectile crosses ward from outside, legal physical/positioning path viable without optional Art or replenishment; Inquisitor survives through fixed nonlethal resolution with no Devour consumption or lethal finisher; Alex deliberately redirects pursuit and the village remains inhabited; Rose partially healed through cutscenes/conversations before confrontation; final departure only after required aftermath; no new power, hidden lore reveal or duplicate disc_033–036 rewards. Exact family history, anomaly creature, apprentice details, ward implementation, nonlethal defeat and pursuit-diversion staging, treatment staging and balance remain for later briefs. No engine changes or tests.

## 17. S3 — Fort Grossir: Death from Above (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Fort Grossir's detailed hub design in chat ("Approved"). Layout, five quest flows, defensive staging, character development and optional preparation concept are approved design direction. Existing quest roles, Warhawk contract and Fort Grossir naming remain [A]. Exact terror machine roster, defensive encounters, ward puzzles and support effects, escort implementation, dialogue, asset coverage and balance remain open for individual production briefs. Sources: [hub outline](mardenne_hub_outline.md) S3 and Hub 3 integration; production units S3/S3.q1–q5; [boss planning](../book_one_boss_planning.md) §11; [discovery roster](../rules/book-one-discovery-placement.md) disc_053–056. Approved design direction; no runtime content.

### 17.1 Identity and entry

Duty, sacrifice and brutality of technological warfare. Fort Grossir is an active, functioning Imperial military strongpoint under escalating attack by Haven terror machines. Sophetia arrives seeking to pursue Rainoc, but aiding the fort's defense takes precedence. Show competent Imperial defenders struggling against a doctrine of disruption, attrition and terror, not simple technological superiority or an incompetent medieval army. Haven seeks to destabilize and exhaust the Empire, not seize and occupy territory. Convey through fictional reports, character experience and consequences rather than a new strategic simulation. Fort Grossir replaces Fort Arres (same location); no duplicate fortress, Warhawk or Captain Monte's camp. Gareth remains S4.

Enter after Ardenne's mandatory pursuit evidence. Sophetia alone playable, Tulio and Gretta supporting in authored scenes. Preserve currently available Arcane, Light and Warding gates; no premature Mercury scrying, new Sanity system, companion utility or required optional Art. No information reveals Evan's current allegiance/location or connection to Rainoc; keep pursuit and concern for Evan separate. No early Beyond explanation.

### 17.2 Layout and population [P]

Working labels only, no final coordinates, room IDs or scaled map. Reuse Imperial stonework, barracks, tower and road kits where possible. Main defense sequence revisits ordinary fort rooms with authored siege variants.

```text
                      Central courtyard
                   /           |            \
             Barracks       Command       Defensive towers
             Infirmary      quarters            |
                  |            |           Ward chambers
             Maintenance    Outer gate          |
              tunnels          |           Siege arena
                  |         Watchpost         (finale)
             Storerooms
```

| Area | Function |
|---|---|
| Central courtyard | Main hub, checkpoint/rest under existing rules, garrison activity and supply access. |
| Command quarters | Briefings, reports, captured equipment and optional intelligence review. |
| Barracks / infirmary | Soldiers, veterans, recruits, wounded and rescued survivors. |
| Maintenance tunnels / storerooms | Isolated interior horror encounters, recovered salvage. |
| Defensive towers / ward chambers | Resident mages, optional restoration puzzles and shortcut. |
| Outer gate and countryside | Short patrol-rescue route and damaged watchpost. |
| Siege arena / defensive positions | Mandatory authored assault and Warhawk encounter; no access to finale without confirmation. |

Pre-siege state: visible sentries, drills, repairs and wounded. Siege state: smoke, damaged props, soldiers repositioned and authored urgent dialogue; post-siege state reflects immediate threat resolved. Avoid real-time siege clock, random destruction or settlement management; no optional quest cutoff until explicit commitment.

### 17.3 Character and worldbuilding beats [P]

Mandatory arrival establishes a strained but professional garrison. Young soldiers are frightened, veterans remember Elysian constructs and commanders face incomplete intelligence. Some Imperial personnel distrust magick or Elysium, others respect Sophetia and resident mages; no uniform attitudes. Resident mages are capable and their wards demonstrably useful, contrasting Ardenne's small scholarly guild. A few ordinary scenes show soldiers protecting civilians and caring for one another, as well as prejudice or anger born of war.

Tulio wants to find Rose but understands duty and can support defense through authored scenes. Gretta contributes practical judgment and support, not Chainer abilities or a new playable role. Sophetia's duty delays pursuit rather than altering its goal. Keep her concern for Evan separate; no recovered report or companion dialogue discloses Evan's involvement with warlocks.

Illustrative new dialogue only:
> Imperial officer: They've not even tried to take the fort.
> Sophetia: Then perhaps taking it was never their intention.

Show tactical confusion and fear through consequences: communications failure, wounded soldiers, isolated survivors and exhausted defenders. No real-world operational detail or systemic war simulation required.

### 17.4 Quest roster

| ID | Title | Approved role | Proposed discovery |
|---|---|---|---|
| S3.q1 | Death from Above | Mandatory regional finale | Command briefing / escalating attack |
| S3.q2 | An Unseen Enemy | Optional | Missing soldiers reported near storerooms |
| S3.q3 | A Fortress of Light | Optional | Resident ward mage |
| S3.q4 | The Price of Courage | Optional | Patrol missing at outer watchpost |
| S3.q5 | Intelligence and Intent | Optional | Command reports and captured equipment |

**S3.q2 — An Unseen Enemy.** Soldiers have disappeared in isolated storerooms and maintenance passages → inspect recent traces and speak with witnesses → enter increasingly quiet service tunnels → discover small Haven terror machines infiltrating the fort → defeat hostile machines in authored ambush encounters → report and clear the immediate interior threat. Technological horror, distinct from Beyond phantoms: intermittent lights, metallic sounds, discarded equipment, machines briefly visible and disappearing into dark recesses. Select existing small terror-machine archetypes from bestiary, not invented species or a new stealth/hunting AI; no eldritch Sanity damage or revelation. Do not assume missing soldiers' exact fates without approval. disc_053 cleared isolated maintenance recess: Military Processor ×1 and Magitek Components ×1 (draft); unique recovered salvage, no duplicate end reward or repair system. Optional resolution can reduce ambient fear or change soldier barks, but the mandatory siege remains winnable without it.

**S3.q3 — A Fortress of Light.** Resident mages request help with damaged defense wards → visit a small number of tower/ward chambers → inspect and restore interconnected mechanisms using existing Arcane/glyph semantics → verify function through visible light/ward effects → report. Proposed use of Bind, Flow, Ward and Reveal according to actual supported rules; no invented spell or complex power-grid simulation. Provide readable clues, reset/retry and accessible routes. Optional branch disc_054 Rune of Reflection ×1 (draft, level 9 eligibility); disc_055 internal tower connector shortcut, not a bypass of the Warhawk. If completed, siege can show restored ward visuals protecting soldiers or absorbing an authored attack; any gameplay advantage must be minor, budgeted and reviewed, not an obligatory buff or mandatory reduction in difficulty. Baseline defenses remain adequate on main-only route. Demonstrate effective Imperial magick against constructs without implying all machinery vulnerable to Light or universal anti-tech suppression. Exact puzzle nodes and siege support TBD.

**S3.q4 — The Price of Courage.** Missing reconnaissance patrol → leave fort through outer gate → follow abandoned equipment/traces → locate wounded survivors sheltering in damaged watchpost → resolve nearby hostile construct encounters → protect survivors on return. Proposed bounded escort: move through short authored segments, survivors pause at safe positions while Sophetia clears threats; use simple follower behavior if supported or scripted scene transitions, no large dynamic convoy or elaborate AI. Retry from safe checkpoint on failure; no permanent loss of quest NPCs or main progression. Keep survivors characters, not inventory objects; show a frightened young recruit and an experienced soldier with differing attitudes to Elysium and the previous war. On return they receive treatment in infirmary through cutscene/dialogue, not medical minigame. disc_056 separate abandoned field supplies: Greater Mana draught ×1 and Healing draught ×1 (draft), not taken from wounded survivors' necessities. Exact patrol roster, dialogue, attacker IDs and escort implementation TBD.

**S3.q5 — Intelligence and Intent.** Command staff request Sophetia's perspective → review several reports of apparently unrelated incidents and inspect captured Haven equipment → identify connections between disrupted communications, frightened civilians, resource diversion and exhausted defenders → conclude Haven's aim is destabilization rather than occupation → note a clue consistent with Rainoc's movements, but impending assault prevents immediate pursuit. Proposed light investigation using readable report excerpts and object interactions, not a complex intelligence system or real-time strategy mechanic. Captured equipment can show how elemental magick and technology coexist without granting new knowledge/abilities or explaining warlock origins. No unearned cross-route knowledge or identifying Evan. Optional research deepens understanding; guaranteed mandatory briefing/evidence after siege provides all necessary next-hub directions. Exact report text, devices, clue and logic challenge TBD. No duplicate salvage with q2 or invented quest reward.

**S3.q1 — Death from Above.** Required command briefing establishes immediate defense obligation and imminent assault; allow optional activities before explicit commitment → confirm defense mission → authored assault by smaller constructs, aerial drones and terror machines → move among a small number of defensive positions to assist soldiers and protect critical infrastructure → Warhawk arrives → boss defeat → immediate siege resolved → required aftermath and Rainoc pursuit direction → S4 Valcroix. Proposed combat sequence: courtyard/gate defense, short tower or ward-position defense and final arena. Exact encounter count, enemy IDs, infrastructure, assistance and transitions TBD. Use existing enemies, ordinary combat and authored defensive objectives, no mandatory optional preparation, new siege RTS, real-time resource management or unwinnable state if side quests skipped. Optional q3 wards and q4 survivor state may produce visible variations without changing mandatory progression. Tulio/Gretta support through authored actions, no companion micromanagement. No assumption of every defender surviving or permanent conquest; the fort withstands the immediate attack, Haven is not an occupying force.

Approved Warhawk (B12): dedicated Haven military construct designed for warfare including engagements with large Imperial magickal creatures. Alternates recurring airborne and grounded states, not irreversible HP-threshold phases. Airborne: Aethertech Cannon (visible charge), Bombardment (readable impact warnings), Tick Deployment (existing explosive Tick constructs, bounded count/cadence, no farming). Grounded: Claw Sweep, Crushing Strike, Cannon Discharge, Emergency Takeoff (brief downdraft). Grounded components easier to target; stagger exposes internal machinery using Guardian vulnerability pattern. No invulnerability outside exposed windows; ranged magick damages airborne target. No optional spell or preparation required. Maintain readable 2.5D depth targeting and visual tells, safe checkpoint/retry, ordinary legal build viability. Use existing Warhawk and Tick art; exact flight/ground durations, arena, add cap, damage, exposure and timings remain open. No second Warhawk elsewhere in Book One. Core progression and appropriate rewards per economy, no duplicate boss payout.

### 17.5 Progression and exit

Arrival and required garrison introduction → command briefing and optional quests open → flexible q2–q5 and regional exploration → explicit assault commitment → defensive encounters → Warhawk → required aftermath and Rainoc lead → Valcroix. No optional quest prerequisite, supplies RNG, mandatory merchant purchase or automatic timed siege. Optional quest state may alter dialogue and visual defense condition, never required evidence. Main-only route sees soldiers' experiences, effective Imperial magick and Haven's disruptive approach. Distinct route inventories/knowledge; interleaving unresolved.

### 17.6 Asset audit and acceptance

Reuse stone fortification, Imperial soldiers and mages, ordinary barracks and infirmary props, existing Haven machines/drones/Ticks/Warhawk and elemental ward FX. Candidate gaps after audit: fort courtyard, command map table and reports, maintenance tunnels and isolated storerooms, watchpost ruin, ward mechanisms, damaged fort variants, wounded soldiers, siege background activity, Warhawk flight/landing/takeoff/cannon/claw/Tick-release and exposed machinery effects. Do not commission new Warhawk design by default.

Acceptance: mandatory route works without optional defense repairs, rescue, intelligence or salvage; q2 technological horror has no Sanity mechanic; q3 puzzles use supported semantics and safe retries, no boss bypass; q4 survivors return as characters via retryable escort, not consumable inventory; q5 optional insights do not gate Rainoc pursuit or reveal Evan's status; q1 assault is explicit commitment with bounded encounters, approved recurring airborne/grounded Warhawk states, ranged damage viable and limited Tick adds; post-siege evidence guaranteed, no duplicate Warhawk or Fort Arres; rewards unique and compatible with economy; no new abilities or cross-route knowledge. Exact terror machine roster, defense encounter staging, ward support effect, escort mechanics, report content, dialogue, asset coverage and numerical tuning remain for briefs. No runtime changes, asset audit or tests.

## 18. E4 — Fourth Camp: The Burden of Strength (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Fourth Camp's detailed hub design in chat ("Approved"). Regional layout, five quest flows, character development and proposed staging are approved design direction. Existing five quest roles, Thunderstag boss, deer opening and Night Watch ending remain [A/C]. Exact settlement name, encounter mechanics, guild access routes, cinematic dialogue/transcription, TV staging, numerical balance and asset coverage remain open for individual production briefs. Sources: [hub outline](mardenne_hub_outline.md) E4 and Hub 4 faithful adaptation notes (Ch14 Desire and Duty, printed pp.109–114); production E4/E4.q1–q5; [boss planning](../book_one_boss_planning.md) §12; [discovery roster](../rules/book-one-discovery-placement.md) disc_017–020; D12 scout cinematic constraint. Approved design direction; no runtime content.

### 18.1 Identity and required opening

Usefulness, identity and moral injury. Evan fears becoming a burden again and clings to his soldier persona because Rainoc's approval gives him a purpose. He recognizes the war's horrors but doubles down, even while Emera and Veraken see him changing. The artistic and compassionate parts of his identity remain present; he struggles to recognize their worth. This is not his desertion or final rejection of Rainoc; the scout encounter breaks the comfort of Rainoc's praise and leads into the next ritual invitation.

Open with the faithful Ch14 deer cinematic on the group's journey: Evan thinks about art, Haven and Veraken's future; reacts to perceived fear/movement with trained decisiveness and throws a shadow spear; Rainoc kills the wounded deer and praises his reflexes; Emera and Veraken recoil. Rainoc assigns first watch. Preserve the actual manuscript exchange during scripting, not reconstructed quotation; avoid lingering gore. Cinematic spear does not imply an early combat Sketch grant or new ability. Do not duplicate deer or scout events elsewhere.

Evan alone playable. Existing TK, Telepathy, Precognition and story-approved combat kit only; no Sketch weapon or traversal unlock ahead of schedule, no new summoning or companion utility. No new substance-use system. Maintain separation from Alex and other route information.

### 18.2 Layout and population [P]

Working labels only; nearby Imperial settlement name TBD. Reuse camp and rural Imperial town kits, woodland paths and abbey/crypt modules. No final room IDs or geography.

```text
                           Fourth Camp
                       /        |          \
             Imperial town   Woodland     Abbey road
                /      \      hunt            |
          Artisan guild Portrait site    Ruined abbey
                               |            pinnacle
                         (town site)
                     Woodland hunt -> Thunderstag

        At camp: required Night Watch after hunt turn-in
```

| Area | Function |
|---|---|
| Camp | Rainoc, Case's radio/workbench, Mays's research station, living quarters, rest/supplies under existing rules. |
| Imperial settlement | Artisans, civilian conversations, guild access and portrait commission. |
| Artisan guild | Individual works of art, samples of special charcoal, conversation and possible infiltration routes. |
| Portrait site | Quiet ordinary location in town; mother and young recruit. |
| Woodland hunting ground | Native magickal beast territory, readable electrical effects, Thunderstag arena. |
| Abbey approach / ruins | Undead encounters, side crypt, necromancer and ascent to transceiver installation. |
| Watch position | Authored nighttime cinematic and required aftermath; not an open combat area. |

The Thunderstag hunt is mandatory but its completion must not close the region. Optional quests, turn-ins and shortcuts remain accessible until explicit Night Watch commitment. No timed watch obligation that cuts off optional activities.

### 18.3 Character and emotional beats [P]

Rainoc sees Evan's shaken confidence after the deer and offers the hunt as proof of useful strength. Case's tinkering and enthusiasm for ordinary Haven entertainment remind Evan of Alex, independently of his role in military operations. Mays increasingly treats Evan's artistic abilities as tools for summoning. Emera is concerned rather than antagonistic. Veraken misses Evan as the person who first showed him kindness; he is not responsible for managing Evan's guilt. Show an ordinary drawing or thought of Alex in the mandatory path; maintain his relationship with Veraken and concern for Chuck. Optional art quests reinforce that Evan has value as a person and artist apart from soldiering. No relationship meter, new romance quest or premature reunion.

### 18.4 Quest roster

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| E4.q1 | The Night Watch | Mandatory narrative finale | Veraken / assigned watch after q2 turn-in |
| E4.q2 | The Burden of Strength / Rainoc | Mandatory regional boss prerequisite | Rainoc after opening |
| E4.q3 | An Artist's Touch / Mays | Optional | Mays's research station |
| E4.q4 | TV on the Radio / Case | Optional, boss within quest | Case's workbench |
| E4.q5 | A Face to Remember | Optional | Older woman in Imperial settlement |

**E4.q2 — The Burden of Strength.** Rainoc responds to Evan's doubts by assigning a hunt → Case explains need for Thunderstag antlers to amplify radio → track a territorial native magickal beast through woodland → fight Thunderstag → recover protected antlers → return to camp/Case and Rainoc → unlock The Night Watch. Contrast the harmless deer with a genuinely dangerous animal; success is real competence, not proof Rainoc's worldview is right. No random objective drop, additional boss or premature regional closure. Approved Thunderstag one phase: Antler Sweep with electrical reach, Charging Gore with committed direction, Lightning Discharge surrounding burst, delayed Lightning Strike with Precognition warning, temporary Electrified Trail. Strong discharges periodically exhaust the animal (dim antlers, lowered head, labored breathing), giving openings; not invulnerable outside windows. Aggression increases without transformation or new moves. Normal attacks, evasion and existing powers viable without optional gear. Native creature, not Beyond entity. Antlers protected and turn-in once; core XP/reward per economy. Exact stats, terrain patches, exhaustion cadence and artwork coverage TBD.

**E4.q3 — An Artist's Touch.** Mays asks Evan to obtain special charcoal samples from Imperial artisan guild for summoning research → visit guild and examine art → obtain sample by conversation, stealth or combat as approved → return sample → receive upgraded charcoal equipment. Proposed conversation route uses Evan's genuine artistic knowledge, asking about techniques and discussing individual works; readable observation clues, not real-world art trivia or optional-stat requirement. Stealth route uses existing supported exploration and ordinary nonlethal access where appropriate; combat route requires authored hostile opposition, not indiscriminate attacks on artisans or civilians. Exact opponents, access routes and sample ownership/permission TBD; preserve the approved three approaches without inventing notoriety/alignment system. Distinguish protected quest sample from equipment reward. disc_017 Enchanted Charcoal ×1 (draft mapping, level 13 eligibility) is planned upgrade; grant once, no duplicate sample/loot and no premature Sketch weapons or summoning unlock. Let Evan admire beautiful work, then remember Mays wants it for military research. Art as self-expression versus art as instrument of war.

**E4.q4 — TV on the Radio.** Case discreetly requests installation of remote transceiver, ostensibly requiring sufficient distance from camp without exceeding range → reach ruined abbey → clear ordinary undead and ascend → defeat Chainer turned necromancer (Evan spares him [A 2026-12-30]; this replaces the outline's required kill; optional boss within quest) → install protected transceiver atop pinnacle → return to Case → reveal he wanted to watch the finale of Air Force on a jury-rigged television → optional brief watch-along. Reuse approved undead/necromancer archetypes, conventional magick and existing traversal; exact necromancer kit and former Chainer history TBD, do not imply novel Chain/necromancy compatibility or reveal. disc_018 abbey side crypt Silverware ×1, Soul Residue ×1, Regeneration draught ×1 (draft) separate from boss payout; disc_019 return latch after ascent, cannot bypass boss or install. Case is enthusiastic and grateful; Evan is understandably annoyed but ordinary entertainment and tinkering evoke Alex. Suggested new dialogue, not manuscript quotation: Evan asks whether he fought a necromancer so Case could watch television; Case corrects him that it is the season finale. Keep show fictional, melodramatic, short and optional; exact footage and dialogue TBD. Do not require TV footage for quest resolution or grant a new communications system.

**E4.q5 — A Face to Remember.** Older woman cannot afford portrait of son leaving for Imperial army → notices Evan's supplies and asks for help → acquire ordinary materials with guaranteed access (no optional charcoal gear or unaffordable purchase required) → choose a suitable quiet portrait spot → Evan draws the recruit while talking with him → deliver portrait to mother → optional accept or decline modest fixed payment. Recruit approximately Evan's age, anxious about leaving mother and hoping military service gives him purpose. Neither knows they could encounter each other as enemies. Do not invent later combat reunion/death, identify him as scout or lock quest behind artistic minigame. Proposed simple spot choice and observation interaction leading to authored portrait/cinematic; no drawing-skill evaluation, supernatural twist or combat. disc_020 character moment is the reward discovery, not extra payment; no duplicate reward, choice changes payment only. Connect Evan to Chuck and his own desire for purpose, show genuine human usefulness independent of magick. Portrait is a protected deliverable, not saleable loot.

**E4.q1 — The Night Watch.** Unlock only after Thunderstag defeat and antler turn-in. Warn of regional closure before commitment and preserve optional access until then. Required quiet conversation with Veraken: he objects to Evan acting like Rainoc rather than himself; Evan tries to justify usefulness; the child values the person who was kind to him, not stronger soldiering. Proceed to watch, reflect on Chuck, Haven and Alex, notice a shape and perform approved precog confirmation. Preserve D12: subsequent shooting and discovery of young boy scout are cinematic, not a player-triggered shot at a child; no optional targeting, graphic close-up, branch, combat reward or second boss. Rainoc, Case and Mays justify Evan's actions. Rainoc's praise no longer comforts Evan. Mays returns gun, invites him to next ritual and offers vial of ichor to forget; Evan accepts. End on taking vial, then transition E5 (Ch15 Invitation stage), not ritual, new ability or premature desertion. Exact dialogue must be verified/transcribed from Ch14 pp.111–114 during cinematic production; do not reconstruct as source quotation. Preserve the approved consequence irrespective of optional activity or player loadout. No new intoxication mechanic, forced consumable cost or use of inventory ichor to gate scene.

### 18.5 Progression and exit

Faithful deer cinematic -> camp and required companion beats -> optional q3/q4/q5 available with mandatory q2 -> Thunderstag hunt and antler turn-in -> finish chosen optional quests -> explicit Night Watch commitment -> Veraken conversation -> watch/precog confirmation -> fixed cinematic scout discovery and aftermath -> Mays's invitation/ichor -> E5. No boss victory alone closes hub. No required optional art, TV quest, money, random loot or extra fight. Preserve all narrative outcomes on minimal route. No cross-route knowledge or inventory sharing; campaign interleaving remains open.

### 18.6 Assets and acceptance

Reuse camp, woodland, village, undead and crypt modules; audit existing Evan, Emera, Veraken, Rainoc, Case and Mays animation coverage. Candidate gaps: deer cinematic poses/animal, Thunderstag artwork and electrical tells, artisan gallery and individual works, charcoal sample/equipment, recruit and mother, portrait prop and drawing poses, ruined abbey/pinnacle, necromancer, portable/installed transceiver, improvised TV and fictional Air Force scene, nighttime watch plate and fixed scout cinematic/aftermath poses. No graphic injury art required. No actual art, code or audit performed.

Acceptance: faithful deer opening; q2 antlers guaranteed and boss turn-in unlocks q1 without closing optional quests; native Thunderstag uses approved one-phase electrical/exhaustion contract; q3 approved routes viable with ordinary story kit and no premature Sketch, reward one time; q4 necromancer required within optional quest and install/return completes, joke reveal preserved; q5 noncombat ordinary art and optional payment no extra reward; q1 commitment explicit, Veraken scene and scout cinematic fixed after precog confirmation, no interactive shot at child, mandatory aftermath ends with ichor acceptance and next ritual invitation, no premature desertion or ritual; main-only route preserves artistic identity, longing and moral injury. Exact settlement name, encounter designs, guild access alternatives, portrait dialogue, TV staging, scout source transcription, balance and assets remain for production briefs. No runtime changes or tests.

## 19. A4 — Bellereve: Not Like Last Time (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Bellereve's detailed hub design in chat ("Approved"). Regional layout, five quest flows, companion development and proposed nightmare staging are approved design direction. Existing quest roles, five-stage dream and Mercenary Captain contract remain [A]. Rose's healing remains locked from A3; the proposed residual-fatigue transport rationale and exact reconciliation with the manuscript's fever beat remain for cinematic review, alongside puzzle implementation, dialogue transcription, encounter tuning and asset coverage. Sources: [hub outline](mardenne_hub_outline.md) A4 and Hub 4 integration; [Ch14 adaptation index](../adaptation/chapters/act2_empire.md) §14.1; production A4/A4.q1–q5; [boss planning](../book_one_boss_planning.md) §13; [discovery roster](../rules/book-one-discovery-placement.md) disc_037–040; latest author-approved A3 healing and nonlethal departure in §16. Approved design direction; no runtime content.

### 19.1 Identity and entry

The weight of being human, self-worth, human potential and temptation. Bellereve is a comparatively prosperous market village on the road toward Kantsville, contrasting with the secluded manor and hedge mage community. Alex has genuine talents, social charm and meaningful human connections, yet cannot accept his worth. Yarth exploits the fear that Evan needs him and that he is wasting time helping Rose. Alex refuses to abandon her. Spare Parts parallels E4 A Face to Remember; both leads can be useful without becoming weapons.

Continuity: the hedge healer partially healed Rose before Sanctuary's finale [A 2026-12-30]; Alex spared the Inquisitor to redirect pursuit away from the community. Do not undo either outcome. [P] Rose can travel again, but residual fatigue and the distance justify carriage transport and rest rather than an unapproved recurrence of her original wound. Resolved [A 2026-12-30]: Alex's hurry undoes some of the healing on the road, which leads to the Ch16 fever. Show the strain building here. Preserve Rose's agency and Alex's practical care. No new Church boss or forced return to the village.

Alex alone playable with existing TK, Telepathy, Shadow Step, Devour, skateboard and story-available combat kit. No Time Stop before K04, passenger teleportation, summoned wolf pack or playable Rose utility. No substance-use management system. Ordinary current abilities restored after dream; no unapproved powers.

### 19.2 Layout [P]

Working labels, not room IDs or scaled geography. Reuse Imperial village, inn, rural roads and forest/ruin kits.

```text
                         Bellereve market
                      /        |          \
                Inn/tavern   Mill/workshop   Carriage yard
                     |             |               |
                Dream finale   Spatial ruins    Mercenary trail
                 (after q1)    (outskirts)         |
                                                Hideout
                                                Captain
```

| Area | Function |
|---|---|
| Market | Carriage directions, local commerce and conversation. |
| Inn/tavern | Rose's rest, mandatory ordinary companionship, optional dice and final dream commitment. |
| Mill/workshop | Engineering puzzle, replacement components, millwright. |
| Outskirts / spatial ruins | Optional impossible interior, authored room connections and return shortcut. |
| Carriage yard | Transport agreement and horse recovery turn-in. |
| Mercenary hideout | Existing infantry, captain arena, protected horse recovery and separate optional cache. |
| Nightmare Haven | Isolated five-stage authored sequence using existing Haven layouts and uncanny variants; no real world travel or item farming. |

No automatic dream trigger upon incidental rest; after carriage secured, explicitly commit to finale at inn. All optional activities and turn-ins remain open until then.

### 19.3 Character and worldbuilding beats [P]

Mandatory arrival includes ordinary affection, banter and Rose's observation that Alex is capable of caring for people. Alex remembers the hedge mages' acceptance and knows what it felt like to belong; this does not cure his self-loathing. Alex speaks about Evan with genuine affection and worry, not solely guilt or Yarth manipulation. Rose recognizes his attachment without becoming a romantic rival. Yarth's impatience contrasts with the kindness of the community and Rose. His argument uses Alex's real abilities and fear of being a waste to offer a destructive solution. Preserve complexity: Alex is not incompetent or incapable of responsibility, and Yarth's reassurance is partially true but his proposed liberation is dangerous.

Illustrative dialogue, not manuscript quotation:
> Alex: Yo, what am I supposed to do? Just leave her here?
> Yarth: And who is tending Evan-friend?
> Alex: ...Shut up.

Show practical talent and humor on main-only route as well as optional repair/dice scenes. No explicit mutual confession or premature reunion.

### 19.4 Quest roster

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| A4.q1 | The Road Ahead / Rose | Mandatory regional boss prerequisite | Carriage owner |
| A4.q2 | Not Like Last Time / Yarth | Mandatory narrative finale | Inn after q1 |
| A4.q3 | The Shortest Distance / Yarth | Optional | Ruins on outskirts |
| A4.q4 | Spare Parts | Optional | Millwright |
| A4.q5 | One More Round | Optional | Tavern regulars |

**A4.q1 — The Road Ahead.** Agree on carriage transport with owner → recover stolen horses from mercenary hideout → defeat captain and resolve supporting soldiers → guarantee protected horse recovery → return horses and secure carriage → unlock q2. Exact travel logistics and horse state TBD; avoid dynamic animal escort or horse inventory, use authored safe return and cutscene. No fee or optional wealth gate, no forced Devour. Yarth pressures Alex to prioritize Evan, Alex refuses to abandon Rose. Approved captain one phase: Enchanted Sword Strike with glow tell, Advancing Combination (three attacks), Defensive Counter, Rally (surviving soldiers' aggression/frequency), Coordinated Assault (melee/ranged coordination). Two Swordsmen, one Spearman, one Archer present at start, no spawning. Removing subordinates reduces coordination options; prioritizing captain also viable. Exact command implementation, arena, fate, stats and enemy IDs TBD. Reuse professional infantry and enchantment FX, no dedicated sheet by default. disc_040 separate side cache Regeneration draught ×1, Burn salve ×1, Gold Trinket ×1 (draft). No duplicate boss reward or horse loot. Boss victory alone never closes region.

**A4.q3 — The Shortest Distance.** Ancient ruin has impossible interior dimensions → inspect repeated landmarks and overlapping corridors → find authored room connections using existing Shadow Step, telepathy and observation → reach end chamber → unlock folded return route. [P] Implement finite room graph with conditional doorway destinations and consistent visual cues, not arbitrary coordinate warping or infinite maze. Proposed learning order: recognizable landmark reappears where impossible, a safe demonstration of changed connection, then small route puzzle combining available traversal and observation. Telepathic clue optional or available with readable fallback if needed; no required optional Art. Reset to known junction on failure; no permanent softlock. Minor Beyond entity optional, may be nonhostile; identity and presence TBD. Environment central, no additional boss or forced kill. Yarth suggests that distance may not need to exist, foreshadowing future passenger transport without granting it. disc_037 The Unbound Road ×1 and Enchanted Crystal ×1 (draft, level 11 eligibility), one dungeon payoff; disc_038 folded passage return shortcut; no arbitrary global teleport. Exact node graph, Shadow Step targeting/landing and reset behavior TBD.

**A4.q4 — Spare Parts.** Millwright cannot repair a complex magickal mill mechanism → Alex recognizes familiar mechanical/elemental principles from Haven repairs → examine mechanism and identify defective component → obtain replacement components through ordinary local access → perform modest repair puzzle → mill works → millwright pays and compliments Alex, suggesting a trade → Rose recognizes his talent. [P] Use a few readable inspection clues and a short fit/connection/order interaction with reset and visible feedback; no real-world electronics quiz, new engineering system, player crafting economy, optional power or mandatory spending. Exact component, mechanism, reward amount and puzzle TBD; ordinary materials guaranteed. Alex's competence is real and independent of warlock power. disc_039 is character recognition, no second payment. Suggested exchange, not source dialogue: millwright asks whether he has considered doing this professionally; Alex dismisses himself, then struggles to answer a sincere compliment. Rose's admiration is friendly and grounded. Contrast E4 portrait quest and dream's wasted-potential theme.

**A4.q5 — One More Round.** Local tavern regulars invite Alex to play Imperial dice → learn brief rules → play honestly or attempt telepathic cheating → other players' uncertainty frustrates cheating → Rose joins conversation and proves more skilled → ordinary humorous resolution. [P] A short bounded authored dice interaction, no real-money play, mandatory stake, repeatable profit loop, consequential narrative branch or addiction mechanic. Exact dice rules and any token/currency stake TBD; free participation fallback, no forced drinking. Telepathy produces uncertain thoughts, not guaranteed outcome information or new power. Yarth absent/impatient, ordinary human enjoyment does not further his aims. No supernatural twist, combat or boss; no requirement for q2. Optional scene can show Alex's social ease and Rose's enjoyment of his company. No automatic bonus item or repeatable gambling economy.

**A4.q2 — Not Like Last Time.** Mandatory post-boss dream/narrative finale. After transport secured and explicit commitment, Alex sleeps at inn. Five approved stages follow; these are game-original nightmare additions, not literal memories or proof that Crystal, Darcy or Evan mistreated him. Dream shifts through finite authored rooms with readable progression; no new permanent powers, item consumption, loot, conventional boss, or inability to restore real-world kit.

| Stage | Narrative / environment | Proposed playable staging |
|---|---|---|
| 1. Alex's bedroom | Skateboard, clothes, unfinished electronics; Darcy asks him to help Crystal; he promises, but doorway returns to room. | Ordinary movement/interact, temporary dream-only ability restrictions, repeat limited and readable. Familiar room props become subtly wrong. |
| 2. Crystal's bar | Crystal cleans and closes alone; Alex tries to help, room resets; Darcy increasingly exhausted; arguments become exaggerated echoes of Alex's self-criticism. | Simple ordinary helping actions and authored reset, progress after a bounded sequence rather than endless punishment. Keep actual family affection distinct from distortions. |
| 3. Wasted potential | School teachers comment on talent and failure to apply himself; hallways stretch, doors reconnect, unfinished work accumulates. | Restore Telepathy in dream; distorted thought fragments and impossible room connections. Readable clues/fallback, no grading or actual school performance gate. |
| 4. Evan | Initially happy skatepark memory of sitting and joking together turns into separation; Evan vanishes and distance stretches as Alex follows. | Skateboard and Shadow Step return; authored path never actually catches Evan, progress guaranteed by reaching scripted threshold. No actual reunion or claim Evan rejected him. |
| 5. Crimson Sun | Haven dissolves; voices counter his self-loathing; Yarth offers escape. | Restore full currently unlocked warlock kit in dream. Local visual responses to existing abilities and authored transition, no unlocked future spell or new ability. Relief and liberation are seductive, not objective moral victory. |

Dream progression uses checkpoints and finite stages; no permanently lost equipment, stats, Sanity punishment or real inventory changes. Avoid forced repeated failure loops or presenting invented accusations as true. Make increasingly uncanny versions of existing Haven bedroom, bar, school and skatepark; do not commission entirely new environment sets until audit. Exact interactions, line scripts and reset cues TBD.

Transition into faithful Ch14 temptation anchor (adaptation index §14.1): preserve whispers denying worthlessness, Yarth's denial of deception, Alex's admission he enjoyed power and fear he is a monster, Yarth's reframing of monstrosity as protection of friends and invitation to give in, soothing crimson star and strengthened northwest psychic pull toward Evan. Actual source dialogue must be transcribed/verified from manuscript later; proposed dream dialogue not substitute. Fixed outcome, not a real accept/reject branch. Tracking pull is established narrative direction; exact compass implementation subject to existing approved tracking system review, not a new general locator power. Restore all ordinary current abilities on waking. No Time Stop, future passenger traversal or ritual prematurely. Preserve Rose's subsequent trust, agreement to help him find Evan and condition that he hear Sophetia out without attacking her; formal partnership belongs in its approved later sequence (Mireval). Exact carriage/temptation transition and older fever continuity TBD; do not duplicate partnership.

### 19.5 Progression and exit

Arrival and mandatory companion beats -> q1 plus optional q3/q4/q5 -> captain defeat and horse return -> carriage secured -> finish any chosen optional quests -> explicit inn/dream commitment -> five-stage dream -> faithful temptation and strengthened pull -> waking/travel transition -> A5 Mireval. Mandatory route retains constructive/human identity and Rose friendship. Optional quests never gate carriage or dream. No dream boss, loot or permanent loss. Avoid arbitrary time pressure or required gambling. Campaign interleaving remains unresolved.

### 19.6 Assets and acceptance

Audit existing Imperial village, inn/tavern, professional infantry, ruin, Haven apartment/bedroom/bar/school/skatepark, Alex and Rose assets before requesting new ones. Candidate gaps: mill mechanism and repaired state, replacement components, carriage and horses, mercenary camp variants, dice props and social poses, finite folded ruin connections and visual cues, dream versions of domestic and school rooms, unfinished projects/assignments, distorted apparitions and Crimson Sun transitions. No new full captain sheet by default; no actual art, runtime changes or asset audit.

Acceptance: A3 healing and Inquisitor survival not undone; q1 protected horse recovery, five total enemies at start, no spawned reinforcements and ordinary legal build; q2 unlock only after return, no premature regional closure; q3 finite readable spatial puzzle using available abilities, safe reset, no passenger transport; q4 independent engineering talent and unique reward; q5 bounded optional honest/cheat social scene, no forced drink/stake or farming; all five dream stages and increasing existing ability access, real family affection not rewritten as abuse, no boss/loot/permanent loss, faithful temptation and pull preserved; current kit restored on waking, formal partnership not duplicated; no required optional quest, extra power or cross-route knowledge. Exact Rose fever/transport continuity, dialogue/source transcription, dream room scripting, dice and repair puzzles, mercenary fate and balance remain for individual briefs. No tests or runtime changes.

## 20. S4 — Valcroix: The War We Won (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Valcroix's detailed regional design and five quest flows, with architectural reuse clarification: Old Elysium and New Haven architecture have not changed substantially; use existing general Haven sprite sets to construct historical buildings and layouts rather than commission a separate historical architectural kit. Existing quest roles, four-stage historical flashback, Gareth's survivor background and boss contract remain [A/C]. Exact room layouts, dialogue, encounter implementation and asset gaps remain open. Sources: [hub outline](mardenne_hub_outline.md) S4 and Hub 4 integration; production S4/S4.q1–q5; [boss planning](../book_one_boss_planning.md) §14; [discovery roster](../rules/book-one-discovery-placement.md) disc_057–060. Historical anchors from the existing outline's character/world bible and Ch19/Ch26 references; actual manuscript dialogue and exact historical details require verification in production. Approved design direction; no runtime content.

### 20.1 Identity and entry

Guilt, institutional certainty and responsibility. Prosperous provincial town serving as Imperial staging ground and medical center, not continuously besieged like Grossir. Memorials, veterans and recruits celebrate the previous war. Sophetia is celebrated as a Bright Order hero but feels responsible for the consequences of the Imperial invasion fifteen years earlier and for the apparent failure of her covert efforts with Rose and Durran to expose Project Seven and avert another war. Her younger certainty parallels Evan's current soldier identity; this is a player-facing parallel, not shared character knowledge. Do not establish Sophetia's awareness of Evan's recruitment, location, scout incident or association with Rainoc. She does not know the true cause of the Fall. No Gate opening, full Beyond truth or early Act V revelation.

Sophetia alone playable in present and historical sequence. Tulio and Gretta provide authored support. Use story-available Arcane, Light and Warding; no unapproved healing spell, Mercury scrying before its grant, playable companion utility or Sanity meter. Historical temporary kit is isolated from current progression.

### 20.2 Layout [P]

Working labels, not room IDs or final coordinates. Reuse Imperial market town, military and infirmary kits.

```text
                       Valcroix market
                    /       |         \
             Memorial    Command     Medical center
                 |       records          |
          Historical     Residential    Patient ward
           flashback      streets
                            |
                       Countryside
                       /         \
               Courier road     Imperial outpost
                /waystation      Gareth finale
```

| Area | Function |
|---|---|
| Market | Ordinary trade, recruiting and veteran conversations. |
| Memorial | Mandatory opening cinematic and historical recollection; optional inscription lore disc_057. |
| Command/records | Reports, authorized requisition records and pursuit briefing. |
| Medical center | Wounded Imperial soldiers, captured Elysian serviceman, physician. |
| Residential streets | Families affected by supply shortages and requisition, witnesses. |
| Countryside | Courier trail, separate abandoned waystation cache, outskirts concealed mage cache disc_060. |
| Imperial outpost / countryside | Confirmed final investigation, Gareth arena and protected evidence. |

Historical rooms are isolated instances, not revisitable present-day locations or a source of loot. [A] Assemble historical Elysian streets, buildings and interiors using existing general Haven architectural sprite sets wherever suitable; Old Elysium and New Haven share substantially the same architectural language. Distinguish the earlier locations through layout, scene context, period-appropriate details and damage states rather than a wholesale architectural redesign. Optional activities remain accessible until explicit finale commitment; no automatic closure after flashback.

### 20.3 Character and worldbuilding beats [P]

Required opening A Hero of the Empire: elderly veteran recognizes Sophetia at victory memorial, recounts her service and thanks her; she responds politely, Tulio notices discomfort. Brief impressions of burning Elysian buildings and Imperial dragons transition to present-day recruits. Show ordinary gratitude without treating all veterans as malicious or all Imperial people as ignorant. Do not reveal true cause of Fall.

Tulio's own losses and honor, and Gretta's trauma and commitment to protecting people, encourage responsibility rather than absolution. Both remain supportive individuals with their own perspective, not therapists. Sophetia worries about Rose, Durran, Evan and Emera; Tulio's concern for Rose remains visible. Maintain separate search for Evan and pursuit of Rainoc, no current allegiance/location disclosure.

Proposed short present-day reflection (not manuscript dialogue): Tulio asks whether she wants to leave the monument; Sophetia says she would rather remember what happened than hear what people celebrate. No forced claim she opposed the entire earlier campaign at the time. Present remorse coexists with her former conviction and formidable skill.

### 20.4 Quest roster

| ID | Title | Approved role | Proposed discovery |
|---|---|---|---|
| S4.q1 | The War We Won | Mandatory historical flashback | Memorial |
| S4.q2 | The War We Inherited | Mandatory regional finale | Command reports after q1 |
| S4.q3 | The Enemy in the Next Bed | Optional | Physician |
| S4.q4 | In the Name of the Empress | Optional | Families / requisition office |
| S4.q5 | Letters Never Sent | Optional | Missing courier report |

**S4.q1 — The War We Won.** Visit memorial and trigger genuine historical recollection (unlike Alex's distorted nightmare). Four approved stages, with proposed bounded playable staging:

1. The righteous cause: younger Sophetia marches with Imperial troops; comrades articulate fears of forbidden magick and heresy. Ordinary walk/conversation sequence establishes her greater certainty, not a retroactive justification of the war.
2. Kingsport: witness Imperial dragons burning the Elysian city, an established historical anchor. Show the consequences through distant smoke, damaged buildings, displaced civilians and abandoned ordinary possessions; no playable attack on civilians, new canonical atrocities or invented culpability for specific deaths. Exact street/shot staging TBD.
3. The last bastion: play younger Sophetia during the assault on the final Elysian defensive position before Ludendorf. Demonstrate formidable concentrated white Light and temporary historical encounter kit. Use bounded combat against appropriate military defenders/constructs selected from existing bestiary; no boss or new historical fact about exact defending force until reviewed. Proposed stronger historical effects and authored encounter configuration, not new permanent spells or progression grants. Her effectiveness is real; avoid framing the campaign itself as an uncomplicated triumph.
4. Victory: soldiers celebrate, Sophetia walks through aftermath and notices evidence of ordinary lives affected by war. Return to present memorial. Do not depict the Innsmouth Gate opening or expose Elysium's responsibility for Mist/Fall. No new revelation about the cause of Elysium's defeat.

disc_057 present-day memorial inscriptions provide official memory of war, not authoritative hidden truth. Historical inventory, rewards, stats and equipment remain isolated; no flashback farming, loot or permanent kit changes. Safe checkpoint/retry and ordinary current kit restored on return. Actual historical dialogue, encounter composition, young Sophetia appearance and kit configuration TBD. Complete flashback before q2 finale.

**S4.q3 — The Enemy in the Next Bed.** Physician requests assistance with wounded soldiers affected by magick → inspect symptoms/equipment and assist through existing support/Arcane/Warding interactions where appropriate → encounter captured Elysian serviceman → hear differing staff/patient reactions to treating him → help physician provide care → speak with conscious captive. Proposed support objectives: identify disruptive residue, stabilize a ward or retrieve protected medical supplies at physician's direction; exact medical-magick mechanism TBD, no new Bright Order healing spell or real-world diagnosis simulation. No mandatory player expense, optional moral meter or withholding treatment branch. The captive worries about Haven, his family and course of war; his youth and vulnerability remind Sophetia of Evan and Alex, especially her treatment of Evan as a means to an end. Do not identify him as a specific known character or warlock without approval. He does not disclose Evan's allegiance or location, or provide essential pursuit evidence. Exact identity, injury, captivity/future outcome and dialogue TBD. Meaningful care, not instant cure or legal release; no boss. Appropriate one-time quest reward if budgeted.

**S4.q4 — In the Name of the Empress.** Families report deprivation from legitimate military requisition → examine authorized records and interview residents/officer → distinguish legal requisition from its harmful consequences → use Sophetia's Bright Order authority and evidence to seek a remedy. Officer sincerely believes victory justifies the sacrifices; not automatically corrupt or stealing for personal gain. Proposed evidence/dialogue outcomes: persuade officer to revise allotments, arrange protected emergency relief through available civic/military stores, or elevate documented hardship to his superior for corrective action; exact authority and permitted outcomes TBD, not a new law/court or reputation system. All resolutions should address human need without making military logistics magically costless or blocking main progression. No mandatory combat or player-funded aid. Officer's reasoning recalls Sophetia's former certainty and, for player only, Evan's soldier persona. disc_059 is lore from existing authorized evidence, not duplicate XP/loot. Evidence protected and resolution state visible in dialogue or supply props.

**S4.q5 — Letters Never Sent.** Missing courier between town and Imperial positions → follow abandoned belongings and ordinary clues to dangerous native magickal creature's territory → resolve encounter using existing suitable creature → retrieve protected correspondence → help distribute letters to recipients → Sophetia attempts to write to Rose, cannot finish, folds letter away. Letters convey reassurance, homesickness and a possible farewell; no forced revelation that a particular sender or courier is dead. Exact courier fate, creature, recipients and texts TBD. No privacy-invading collectible mechanic: inspect only information necessary for quest and use authored dialogue/letters where appropriate. disc_058 separate abandoned waystation cache Rare Manuscript ×1, Regeneration draught ×1 (draft); not courier property or letters. No duplicate boss reward or extra quest boss. Reflect Sophetia's uncertainty about Rose, Durran, Evan and Emera without new factual knowledge of their current whereabouts. Tulio can participate in closing conversation, exact staging TBD.

**S4.q2 — The War We Inherited.** Mandatory historical flashback completed → learn Haven warlock Gareth is disrupting Imperial movements/attacking positions → Sophetia follows reports in hope of learning Rainoc's route → explicit regional finale commitment → confrontation at countryside outpost → Gareth recognizes Sophetia, blames her for destruction of his homeland → she acknowledges her role and attempts to reason with him without justifying his present attacks → approved boss → recover protected evidence of Rainoc's movements → sober aftermath and S5 Captain Monte's Encampment. No optional quest required. Gareth is an Elysian survivor [A], understandable hatred does not excuse current violence; no invented details of his personal losses or childhood beyond approval. Suggested new dialogue, not manuscript quote:
> Gareth: You're going to lecture me about innocent lives? Wearing that?
> Sophetia: I know what we did.
> Gareth: Then you know why we're here.

Approved Gareth B09 one phase, no transformation: Shadow Bolts (succession), Shadow Tendril (strike/pull), Telekinetic Assault (physical objects), Shadow Barrier (vulnerable to concentrated white Light), Conjuration (lesser Beyond Crawlers and Skitterers, replace fallen within finite cap/cadence). Prefers ranged/summon pressure; defensively repositions. Arena requires accessible throwable props; White Light disrupts shadow manifestations, not ordinary physical projectiles thrown via TK. Reuse established distinction from A3 ward interaction. No unbounded adds, farming or required optional spell; standard legal build viable. Exact arena, cap, timings, stats and art coverage TBD. Gareth's fate after defeat remains unspecified; do not assume kill, spare, redemption, Devour or confession. Recover pursuit evidence regardless of optional quests and preserve a sober rather than triumphal narrative resolution. Evidence must not identify Evan's allegiance/location or expose Gate truth. No second Gareth caravan fight.

**Independent discovery disc_060.** Optional outskirts abandoned mage cache accessed by existing Arcane identification of concealed storage ward. Prism Pendant ×1 (draft, level 12 eligibility). Small detour, no new dungeon or power, not stealing from patients/families; one claim.

### 20.5 Progression and exit

Arrival / A Hero of the Empire -> memorial and The War We Won (mandatory), optional q3–q5 flexible before or after flashback -> q2 available after recollection -> explicit finale warning -> Gareth confrontation and boss -> protected pursuit evidence and required sober aftermath -> S5 Captain Monte's Encampment. Main-only route experiences the historical and present moral consequences without optional research, payments, new power or random drop requirements. Optional access persists until commitment; no automatic closure on memory completion. No cross-route knowledge transfer; interleaving remains unresolved.

### 20.6 Art, production and acceptance

Audit existing Imperial town, memorial, medical center, soldier, Haven architecture and general environment sprite sets, Elysian/construct and warlock assets. [A] Reuse the existing Haven architectural kit as the default for Old Elysium, including building assemblies, street layouts and interiors. Kingsport and the Ludendorf bastion require location-specific layouts, not a separate general building sprite set. [P] Reuse compatible props and effects; request only confirmed missing scene-specific assets or variants, such as historical Sophetia, period-specific military details, damaged/charred variants, dragon silhouettes, the victory memorial, wounded captive, physician, records and letters, and Gareth. Avoid commissioning replacement architecture simply to distinguish the eras. Painted background or other scene-specific requirements remain subject to audit. Use existing Crawlers/Skitterers and TK effects. No graphic civilian injury assets or new dragon boss required. No actual asset generation, audit or runtime code.

Acceptance: opening recognizes Sophetia as former hero and preserves discomfort; genuine four-stage historical recollection mandatory before Gareth, kit restored and no historical loot/new permanent grants; historical anchors honored, existing Haven architectural assets prioritized for Old Elysium with new asset requests justified by actual gaps, and no early Fall truth or invented additional atrocity treated as canon; q3 medical care through physician support without unapproved healing, captive does not reveal Evan; q4 legitimate requisition investigated with meaningful evidence/dialogue outcomes; q5 protected correspondence and separate cache, no assumed courier fate; disc_057–060 one-time and no duplicate rewards; q2 Gareth survivor characterization, approved one-phase kit/finite summons, physical TK distinction and standard build viability, required sober aftermath and evidence with no assumed Gareth fate; main-only route reaches Monte without optional gates or cross-route knowledge. Exact historical scripts, costume and kit, medical/support interactions, requisition resolutions, courier fate, Gareth fate, encounter tuning and asset coverage remain for production. No runtime changes or tests.

## 21. E5 — Fifth Camp near Veyrac: Rediscovering the Self (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Veyrac's detailed regional design in chat ("Approved"). Layout, five quest flows, character development, Drake Knight mercy and final companion sequence are approved design direction. Existing five quest premises and roles, three mandatory sequences, Drake Knight contract and approved encounter dialogue, and Ch15/16 adaptation anchors remain [A/C]. Exact manuscript transcription, drake fate, supply theft staging, repair interactions, encounter tuning and asset coverage remain open for individual production briefs. Sources: [hub outline](mardenne_hub_outline.md) E5 and Hub 5 convergence contract; [Act III adaptation index](../adaptation/chapters/act3_kantsville.md) §§15.1 and 16.2; production E5/E5.q1–q5; [boss planning](../book_one_boss_planning.md) §15; [discovery roster](../rules/book-one-discovery-placement.md) disc_021–024. Approved design direction; not runtime content.

### 21.1 Identity and entry

Rediscovering the self. Enter after E4's mandatory scout cinematic, Rainoc's empty praise and Mays's invitation/ichor gift. Evan is depressed and sick with guilt, withdrawn from conversation and uncomfortable meeting Emera's and Veraken's eyes. He has ceased finding reassurance in being a good soldier. Rainoc reads this as a soldier's first serious moral injury; Mays sees potential for recruiting him into her ritual work. Evan's artistic identity, affection and compassion have not disappeared. His recognition that he wanted purpose rather than soldiering is the culmination of the five camps. Contrast A5 Alex's illusion of recovery; no knowledge of his current circumstances or premature reunion.

[P] Convey mood through performance, subdued idle/portrait expression, ambient music and authored pacing, not movement penalties, stat debuffs or punishment for depression. Evan alone playable, with currently available combat kit, TK, Telepathy and Precognition. Shadow drawing in the Ch16 scene is noncombat and not an early Sketch weapon/traversal grant. No new ichor/addiction mechanic, playable companion utility or required optional Art.

### 21.2 Layout and population [P]

Working labels only, not room IDs or measured geography. Reuse previous camp, Imperial village, woodland and battlefield assets.

```text
                         Fifth Camp
                    /        |         \
             Mays's tent   Case's     Woodland road
             Living area   workshop       |
                   |          |       Drake Knight
                Veyrac     Battlefield
                   |        wreckage
              Village school
                   |
            Abandoned building

        Required final companion sequence at camp
        Departure -> Act III ritual site near Kantsville
```

| Area | Function |
|---|---|
| Camp living area | Mandatory companion beats, rest/checkpoint and existing supplies; Veraken's play, final preparations. |
| Mays's quarters | Required seated Gate-reveal conversation. |
| Case's workshop | Optional repair job and required Ch16 advice, kept distinct. |
| Veyrac / school | Ordinary civilians, teacher, local and refugee children; protected safe area. |
| Abandoned building | Books, writing materials, furniture retrieval and lore discovery; separated from occupied school. |
| Battlefield wreckage | Existing damaged Haven machines, explicitly malfunctioning hostile encounters and salvage caches. |
| Woodland road | Threatening Imperial hunting party, final regional boss and separate roadside field cache. |
| Final camp scene | Required Emera, Case, shadow drawing and Veraken sequence; no boss. |

Optional activities remain available after Drake Knight defeat until confirmed final companion sequence/departure. No automatic regional closure, timed ritual cutoff or actual sabotage here.

### 21.3 Character beats and reveal gates

Mays supports taking Veraken to Haven in her pitch, but her willingness to sacrifice the Empire reveals the moral gulf between her and Evan. Rainoc attempts to restore confidence by assigning a real defensive task, but Evan increasingly rejects his approval as a measure of worth. Case offers sincere advice in the required Ch16 sequence irrespective of whether his optional repair quest was completed. Emera refuses to encourage endless self-punishment. Veraken's childlike guard play and affection recall the ordinary kindness Evan showed him from their first meeting; the boy is not responsible for curing his guilt. Evan still attends to the boy's needs even while depressed. Preserve Chuck/Haven associations, longing to hold Alex and the skatepark shadow memory. No premature adoption declaration, mutual romantic confession or reunion.

Gate name and Mays's weapon claim are revealed in An Invitation at their established manuscript position. No earlier disclosure of the true Fall, outer gods or wider Gate cosmology. Evan's initial horror is not yet open rebellion. Preserve separation between the decision to leave in q5 and ritual sabotage/actual departure from the warlocks at Kantsville.

### 21.4 Quest roster

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| E5.q1 | An Invitation / Mays | Mandatory faithful adaptation | Mays after arrival |
| E5.q2 | The Last Line of Defense / Rainoc | Mandatory regional boss | Rainoc after q1 |
| E5.q3 | Some Assembly Required / Case | Optional | Case's workshop |
| E5.q4 | The World Outside | Optional civilian quest | Teacher in Veyrac |
| E5.q5 | The Guy Who Saved Me | Mandatory faithful narrative finale | Camp after q2 return |

**E5.q1 — An Invitation.** Faithful Ch15 (printed pp.115–121), adaptation index §15.1. Seated two-shot: Mays encounters Evan in his withdrawn state, treats his abilities as too valuable to waste, supports his plans for Veraken, explains limited numbers and temporary conjurations, and reality healing the tear. She wants to drown the Empire in Mist and describes the ancient Gate among Elysium's ruins as a weapon capable of scouring half the kingdom. Preserve the source-indexed exchange: “You'd really…? You'd kill everyone?” / “I'd do it twice if it would protect Haven.” Her sincere patriotism does not excuse the proposed atrocity. Evan is numb and horrified but not openly rebellious. No actual ritual, new power, dialogue branch preventing required reveal or premature disclosure of Fall truth. Exact manuscript dialogue, POV-to-screen adaptation and shot design require transcription and review. Complete q1 before q2.

**E5.q3 — Some Assembly Required.** Case needs replacement components for damaged equipment -> explore nearby battlefield wreckage -> recover protected repair parts -> navigate or defeat explicitly malfunctioning hostile Haven machines -> return to Case -> help with modest repair interaction. Maintain allied Haven targeting contracts: intact allied machines remain allies, no indiscriminate harvesting of friendly constructs or change to global faction hostility. Use clear damaged/malfunction visual tells and existing construct archetypes, not new enemy species or optional combat requirement for later narrative. Proposed simple readable component identification/fitting order using existing interactions, no new crafting system or required player expense. Case's sincere interest in fixing things reminds Evan of Alex; optional repair conversation may complement, but cannot gate or repeat verbatim, the required Ch16 repair metaphor. disc_021 independent wreckage cache Magitek Components ×2 and Military Processor ×1 (draft); disc_022 separate damaged field storage Cognitive Regulator ×1 (draft, level 14 eligibility). Required repair parts separate protected quest objectives, no duplicate reward or farming. Exact salvage locations, hostile machine IDs, repair mechanism and payment TBD.

**E5.q4 — The World Outside.** A teacher keeps a small school operating despite war and refugee influx -> request books, writing materials and furniture from an abandoned building -> retrieve protected supplies via ordinary exploration/available TK for tagged furniture -> return -> Evan draws something for children -> teacher thanks him for giving them an ordinary afternoon. Proposed a few bounded pickup/arrangement interactions, not a logistics, teaching or crafting simulation. Safe school, no combat or supernatural twist there; any outside encounter must not threaten the children as a gameplay objective. One child is approximately the scout's age, Evan is visibly distressed but does not tell the child or teacher why. His contribution matters without absolving him or implying kindness reverses the scout's death. No required money, optional charcoal upgrade or Sketch power; ordinary drawing. disc_023 abandoned classroom alcove lore of interrupted ordinary life, no looting occupied school/refugee possessions or duplicate reward. Exact teacher/children identities, drawing, supplies and room design TBD.

**E5.q2 — The Last Line of Defense.** After Mays's pitch, Rainoc assigns interception of approaching Imperial hunting party threatening camp -> navigate woodland and ordinary patrol encounters -> veteran Drake Knight confronts Evan -> approved two-phase fight -> dismount and defeat knight -> fixed nonlethal resolution -> return to Rainoc and report -> unlock q5. Rainoc hopes success restores Evan's confidence; Evan proves competence while refusing unnecessary execution. Preserve approved dialogue in boss spec §15 rather than replacing it with new lines. Knight initially asks Evan to stand aside, Evan asks him to turn around; after dismount Evan says he does not want to kill him; on victory he refuses the knight's demand to finish it, says “You're a person, man. Just… go.” Rainoc expresses disappointment and concern about reinforcements; Evan replies that he did not have to kill him, ending with “So did I.” in response to Rainoc thinking they had moved past this. These are already approved game-original lines, not manuscript quotes. No player execution, Devour or kill/spare branch. The knight survives and leaves the encounter; do not assign drake's fate or invent later consequences.

Approved phase one mounted: Mounted Charge, Drake Bite, Tail Sweep, Flame Breath, Aerial Dive with readable Precognition impact warning and landing recovery. Sufficient damage forces dismount. Phase two dismounted: Lance Thrust, Sweeping Strike, Enchanted Thrust, Defensive Stance (reduced frontal damage/flanking); easier than mounted phase. Use story-available kit; no early Sketch weapon, mandatory optional Art or extra mount phase. Exact mount transition, drake fate, arena, timings, stats and checkpoint TBD. Use existing knight/drake/lance/enchantment art, audit mounted poses and dismount coverage. Boss defeat triggers living disarmed knight, fixed mercy scene and required Rainoc report. disc_024 separate roadside detour Healing draught ×2 and Coagulant ×1 (draft); no execution reward, duplicate boss payout or random required drop. Main route retains access to optional quests until q5.

**E5.q5 — The Guy Who Saved Me.** Faithful Ch16 guilt-at-camp sequence (adaptation index §16.2), mandatory after q2 return and explicit departure commitment. Preserve source order of essential beats as approved in latest hub outline (supersedes older optional/free-order suggestion in adaptation index):
- Veraken plays guard with the knife, closest to play; Evan's scout guilt and Rainoc's maxims recur.
- Emera reminds Evan that punishing himself cannot bring anyone back. Preserve her grounded challenge without making her absolve him.
- Case offers the repair metaphor while working on equipment, encouraging constructive action rather than endless self-condemnation. This conversation is mandatory regardless of q3.
- Evan draws a shadow memory of the skatepark: himself sketching, Alex mid-trick with the half-smirk. It dissolves under guilt. Noncombat authored shadow drawing, no new Sketch unlock, no required creative sandbox or drawing skill gate.
- Veraken presents stolen ichor; Evan pockets it rather than using it. Preserve “You're the guy that saved me on the street. You'll always be that guy.” and the boy's concern about becoming Rainoc. Do not make the child responsible for Evan's recovery.
- Evan realizes it was purpose he wanted, not soldiering. Senses the thousands at Kantsville as in source; asks Veraken quietly to steal supplies for leaving. Preserve the supply-theft decision and later staging, no optional stealth requirement or morality branch. Exact supply bundle/flags and theft timing per later canonical transition brief; no extra invented theft quest or duplicated consumable grant.

End with decision/preparations and departure toward Act III ritual site, not actual sabotage, failed ritual, reunion or desertion from military group. No extra boss. Source dialogue must be transcribed and verified from manuscript during cinematic scripting; adaptation-index excerpts and proposed connective lines not substitutes. Ichor gift pocketed/unused, no forced inventory expenditure or new drug mechanic. No optional quest can replace any required conversation or change outcome.

### 21.5 Progression and exit

Arrival after scout -> required emotional/companion beat -> An Invitation -> optional q3/q4 flexible and q2 available -> Drake Knight two phases, fixed mercy and Rainoc report -> finish optional quests -> explicit point-of-no-return warning -> The Guy Who Saved Me (all required scenes in order) -> Veraken's supply preparations -> Act III ritual approach near Kantsville. No additional boss, early ritual or premature desertion. All three mandatory quests and their aftermaths must resolve. Minimal route sees Mays's Gate reveal, Evan's mercy and the full rediscovery of purpose. Cross-route interleaving remains unresolved; no forced encounter/reunion or knowledge transfer.

### 21.6 Art, production and acceptance

Reuse previous camp and Imperial village/woodland kits, existing Haven construct and battlefield props, ordinary school furniture/books where available, approved high-detail Evan and companion assets. Candidate gaps after audit: subdued Evan idle/cinematic variants, school interior/refugee children and supply bundles, damaged machine state/repair bench, mounted Drake Knight poses/dismount/flight and flame effects, seated Mays conversation poses, noncombat shadow skatepark drawing and dissolve, Veraken playing guard and ichor gift/companion scene poses. Use existing Haven skatepark reference/assets for recognizable shadow memory, not a new full environment. No actual asset audit, generation, runtime changes or tests.

Acceptance: E4 consequences and q1 Gate reveal intact; no early Fall truth or new power; q2 only after q1, approved two-phase boss and dialogue, knight survives regardless of player build, drake fate unspecified, no regional closure on victory; q3 explicitly malfunctioning hostile machines distinct from allied targeting, unique salvage/repair parts; q4 safe ordinary school, child's age beat without absolution, no forced money/magick; q5 exact mandatory companion sequence, shadow drawing noncombat, ichor gift pocketed, supplies decision and no actual desertion/sabotage until Act III; optional access until confirmed finale, no duplicate discovery rewards or mandatory optional gates; no shared route knowledge or early reunion. Exact manuscript transcription, supply theft staging, encounter and repair details, school assets, mounted combat, numerical tuning and actual asset coverage remain for production. No tests or runtime changes.

## 22. A5 — Mireval: The Illusion of Recovery (detailed proposal, 2026-12-09)

**Status [A 2026-12-09]:** author approved Mireval's detailed regional design in chat ("Approved"). Regional layout, five quest flows, companion development, restraint choice and departure staging are approved design direction. Existing five quests, roles, partnership exchange, Roadwarden contract and Little Wolf departure remain [A/C]. Exact race and performance mechanics, kindred identities, stolen-memory content, encounter tuning, manuscript transcription, Rose's later fever continuity and asset coverage remain open for individual production briefs. Sources: [hub outline](mardenne_hub_outline.md) A5 and Hub 5 convergence contract; [Act II adaptation index](../adaptation/chapters/act2_empire.md) §14.1; [Act III adaptation index](../adaptation/chapters/act3_kantsville.md) §§15.2 and 16.1; [older checkpoint premise](act2_three_routes.md) §5.3 (relocated here); production A5/A5.q1–q5; [boss planning](../book_one_boss_planning.md) §16; [discovery roster](../rules/book-one-discovery-placement.md) disc_041–044. Approved design direction; no runtime content.

### 22.1 Identity and entry

Illusion of recovery: following Bellereve's dream, temptation and strengthened pull, Alex is more confident, funny and comfortable with his abilities, without resolving underlying self-hatred. He mistakes power for self-worth and increasingly dismisses danger. His enjoyment of human companionship is genuine, not wholly fabricated by the Beyond. Rose is relieved he seems happier but worried about his source of confidence; Yarth encourages the false recovery and resents her influence. Preserve Alex's ongoing problematic drinking through appropriate narrative and interpersonal beats, without implying the Beyond has cured his addiction, requiring alcohol as a buff or adding a management meter. Contrast E5 Evan rediscovering purpose independently of military power; no cross-route knowledge.

Enter after A4 transport secured and dream/pull resolved. Rose was partially healed by the A3 hedge mage [A 2026-12-30]; do not undo the spared Inquisitor/village preservation. Carriage use remains approved; residual fatigue/distance rationale remains provisional from §19. Ch16's later fever/medicine sequence and Time Stop anchor remain required; the healing was partial and Alex's hurry undoes some of it [A 2026-12-30]. Alex alone playable with available TK, Telepathy, Shadow Step, Devour, skateboard, tracking pull and story-available combat kit; tracking implementation subject to existing contract. No passenger transport before Little Wolf, Time Stop before K04 medicine, wolf summoning, playable Rose utility or future Herald lore.

### 22.2 Layout and population [P]

Working labels, not final room IDs or measured geography. Reuse Imperial village, inn, countryside, carriage and ruin modules; existing approved high-detail Alex reference assets for character coverage.

```text
                         Mireval market
                     /        |         \
              Inn/carriage   Show     Countryside trails
                    |                       /       \
             Partnership                Race      Ruined temple

                    Northwest road -> Imperial checkpoint
                                  -> Act III Little Wolf arrival
```

| Area | Function |
|---|---|
| Market | Ordinary village interactions, merchants and entertainer. |
| Inn/carriage yard | Required Rose partnership, rest/checkpoint under existing rules, carriage staging. |
| Countryside trails | Short authored skate race, alternative route/shortcut. |
| Ruined temple | Nonhostile kindred exploration, abandoned offerings recess. |
| Northwest road | Tracking direction, separate field cache and explicit finale commitment. |
| Checkpoint | Roadwarden Captain and Chainer Acolyte, ward counterplay, fixed acolyte retreat and optional restraint choice. |

No irreversible exit before confirming q2 checkpoint commitment; optional quest turn-ins remain available beforehand. Little Wolf is a boundary cinematic, not another regional boss or free-roaming transport unlock.

### 22.3 Character and worldbuilding beats [P]

Required arrival shows Alex's increased humor/energy, affection for Rose and longing for Evan. Rose's decision to trust him is her own; do not erase the original coercion or imply that friendship excuses his past harm. Her relationship with Tulio and concern for Sophetia remain her own motivations. Alex's genuine technical and social competence persists; his increasing reliance on Beyond reassurance and dismissiveness of danger coexist with these traits. Show at least one required moment of Rose noticing his growing overconfidence, and ordinary mutual banter independently of optional quests. Yarth's affection is not a substitute for the human acceptance experienced at Geralt Manor; kindred entities' familiarity is a distinct supernatural experience, not a claim they are morally good or harmless to everyone.

### 22.4 Quest roster

| ID | Title / source | Approved role | Proposed discovery |
|---|---|---|---|
| A5.q1 | A Partner, Not a Prisoner / Rose | Mandatory faithful adaptation | Carriage/inn |
| A5.q2 | The Long Way Home / Yarth | Mandatory regional boss | Northwest road after q1 |
| A5.q3 | Among Kindred / Yarth | Optional | Ruined temple |
| A5.q4 | Fast Friends | Optional | Curious young villagers |
| A5.q5 | Nothing Up My Sleeve | Optional | Traveling entertainer |

**A5.q1 — A Partner, Not a Prisoner.** Faithfully adapt Ch14 partnership exchange after A4 Beyond temptation/pull. Rose chooses to trust Alex and help find Evan, retaining her reference to his boyfriend. Condition: he hear Sophetia out fully and not attack her if they meet. Alex is pleased; Yarth resents her influence. Preserve handshake/partnership beat as authored interaction if supported, not a choice that changes the mandatory agreement. This formalizes the end of the hostage relationship after prior acts of practical care and mutual trust. Do not repeat the exchange in Bellereve or reduce it to automatic forgiveness. Exact source dialogue to be verified/transcribed during cinematic production. No optional rapport threshold, payment or quest required. Complete q1 before checkpoint.

**A5.q3 — Among Kindred.** Yarth directs Alex to a ruined temple where Beyond entities gather -> explore ordinary/strange spaces -> observe curious nonhostile beings following, mimicking or attempting to communicate with him -> follow a presence to abandoned offerings -> leave. The entities are frightening to ordinary people but familiar and sometimes affectionate to Alex; he feels belonging without needing to prove himself. [P] Use existing kindred archetypes, idle/follow/mimic loops and authored proximity cues, not a new pet system, summon power, faction reputation or companion mechanic. If danger is needed, use conventional hostile enemies clearly distinguished from kindred; no forced kill of friendly entity. Preserve normal Mist-kindred targeting rules and require explicit justification for any hostile exceptions. No new lore explaining Heralds, wolf pack or shared origins. disc_041 The Merry Fool ×1 and Whispering Crystal ×1 (draft, level 15 eligibility) from abandoned offerings, unique claim, no friendly kill reward. Exact entities, behaviors and temple layout TBD.

**A5.q4 — Fast Friends.** Young villagers intrigued by Alex's skateboard challenge him to countryside races -> learn route and rules -> race along a short authored course with slopes, obstacles, jumps and alternate paths -> finish and receive agreed race outcome -> a villager asks to learn skateboarding. Alex is competitive, obnoxiously delighted when he wins and genuinely enjoys being understood through ordinary hobby. [P] Reuse existing movement/skate and available Shadow Step; readable start/finish, ordered route/checkpoints, reset/retry and optional practice. Shadow Step may help on supported authored gaps; no new passenger ability or arbitrary skip of required checkpoints. NPC racers use simple authored movement/timing rather than complex AI if appropriate. No mandatory win for campaign, permanent failure, real-money stake, new physics system or repeatable reward farming. Exact race difficulty, winning criteria, reward and whether teaching scene is interactive TBD. disc_042 alternate countryside village-trail shortcut, distinct from race payout. Keep race optional, no new lore or supernatural danger twist.

**A5.q5 — Nothing Up My Sleeve.** Traveling entertainer offers inexpensive magick tricks -> Alex volunteers to assist -> perform escalating short authored tricks using available TK, Telepathy and shadow manifestations -> audience applauds -> voices intrude and shadows briefly act independently -> Rose notices -> Alex insists he was in control. [P] Use ordinary prop interactions and existing powers with staged timing cues; no requirement for optional Art, actual new illusion spell or forced mind-reading of important private secrets. Exact tricks TBD; possible simple floating object, guessed selection, shadow silhouette, then subtly wrong final effect. Preserve audience enjoyment and Alex's charm before unease. No attack, forced injury, mandatory intoxication or new boss; no claim that player failed if the authored shadow anomaly occurs. disc_043 character moment (applause/Rose concern), no new ability or separate loot. Exact payment, dialogue, stage props and anomaly cue TBD.

**A5.q2 — The Long Way Home.** After partnership, northwest pull leads toward road blocked by Imperial checkpoint due to Krieger's muster. Carriage stopped; older approved premise has driver bribe accepted but Alex's glowing eyes attract suspicion. Preserve no player-funded mandatory bribe or purchase. Yarth urges Alex through; Rose reminds him winning need not mean killing. Explicit regional commitment before encounter. Reuse approved Roadwarden contract: Captain (Shield Bash, Sword Combination, Shielded Advance, Enchanted Strike) supported by Chainer Acolyte (Chain Ward around Captain, Chain Lash, Protective Blessing). Captain shields acolyte; acolyte supports captain. Ward suppresses Alex's magick within radius, never covers whole arena. Ordinary physical attacks and movement viable. Accessible throwable physical props outside ward; TK-launched objects cross boundary normally, no magick projectile exemption. Skate/dash and Shadow Step from outside follow supported targeting constraints; no passenger transport or Time Stop. Rose can provide authored pistol assistance interrupting invocation on appropriate cues; never required, no playable ally or compulsory gun upgrade. Exact geometry, props, timings, checkpoint, interruption and Rose/carriage staging TBD.

Captain defeat collapses ward; acolyte flees. [A] Alex may spare fallen Captain or Devour him, resulting in a brief stolen-memory flash and Rose's disapproval if consumed. Fixed checkpoint progression regardless; no fundamental main-story branch, forced Devour, separate execution minigame, new power grant or repeatable consumption. Preserve this actual restraint option distinct from fixed A3 Inquisitor mercy and E5 Drake Knight mercy. Exact memory content, choice/UI and dialogue TBD; no unearned cross-route knowledge. Do not treat restraint as curing Alex or consumption as required to demonstrate growing power. No new boss artwork by default; existing infantry/Chainer, sword/shield, Chain and enchanted FX. disc_044 separate abandoned roadside crate (Healing draught ×2, Purification draught ×1, draft) accessible before commitment; no duplicate reward and Purification does not cure Bound. No second Roadwarden encounter elsewhere.

### 22.5 Departure — Little Wolf / Act III boundary

After checkpoint breakthrough and required aftermath, transition to approved Ch15 §15.2 Little Wolf arrival. Yarth guides Alex toward Kantsville; Alex transports himself and Rose through the Beyond into an alley for the first time. Preserve her shivering reaction, his choice to let her rest instead of immediately pursuing Evan, and Yarth's concealment of Evan's proximity. Use source-indexed dialogue for later transcription; reader-only Yarth POV commands about Gate/Heralds not exposed to Alex or player early under existing adaptation decision. Proposed guided authored transition, not early passenger Shadow Step in open hub gameplay, no separate teleport skill grant or general-purpose passenger utility without approval. No meeting Evan before Honeyed Ham. Preserve Ch16 medicine and Time Stop story unlock in Kantsville, not here; Rose's fever follows from the partial healing of A3 and Alex's hurry since [A 2026-12-30].

Progression: arrival -> required partnership -> optional q3–q5 flexible -> explicit checkpoint point of no return -> Roadwarden and acolyte retreat -> optional spare/Devour response, same required aftermath -> Little Wolf boundary arrival -> Kantsville. Mandatory route shows Rose's friendship, Alex's overconfidence and romantic longing, independent of optional quests. No mandatory funds, random loot, additional boss, early unlock or cross-route sharing. Campaign interleaving remains unresolved.

### 22.6 Assets and acceptance

Audit existing village, countryside, temple, carriage, skateboard, Alex/Rose, kindred, Imperial infantry/Chainer and shadow/Chain FX. Candidate gaps after audit: race route markers and villager skate interactions, entertainer props and crowd applause, shadow autonomy effect, kindred curious mimic/follow variations, checkpoint ward readability and Rose ally cue, partnership handshake and first passenger transition/Rose reaction. Reuse existing high-detail character and general environments; no new full Roadwarden sheet or summon roster by default. No actual art generation, audit or runtime changes.

Acceptance: q1 mandatory agreement preserved once, Rose's agency and A3 healing respected; q3 nonhostile kindred targeting and unique offerings, no new summons; q4 optional retryable race with existing movement, no mandatory win or reward farming; q5 ordinary show and authored loss-of-control cue with no new illusion ability; q2 explicit commitment, approved pair/ward/physical-projectile rules, viable without Rose's optional support, acolyte flees on Captain defeat, spare/Devour choice changes reaction not progression; Little Wolf first passenger passage and rest decision occur at Act III boundary, no early Time Stop/reunion/Herald knowledge; all optional rewards separate, no shared route knowledge. Exact race and trick mechanics, kindred identities, ward and choice staging, manuscript dialogue, later fever continuity, tuning and asset coverage remain for production briefs. No runtime changes or tests.

## 23. S5 — Captain Monte's Encampment: Choosing a Different Path (detailed proposal, 2026-12-10)

**Status [A 2026-12-10]:** author approved remaining design proposals in chat ("Proposals approved"); interpreted as including S5 and Act V, the two outstanding detailed design approvals. Regional layout, puzzle staging, interaction details and connective dialogue are approved working direction; exact production implementation remains open. Existing five quests, roles, three mandatory sequences, Hollow Choir contract and Ch13 adaptation anchors remain [A/C]. Sources: [hub outline](mardenne_hub_outline.md) S5 and Hub 5 convergence contract; [Act II adaptation index](../adaptation/chapters/act2_empire.md) §13.2; production S5/S5.q1–q5; [boss planning](../book_one_boss_planning.md) §17; [discovery roster](../rules/book-one-discovery-placement.md) disc_061–064. Approved design direction; no runtime content.

### 23.1 Identity and entry

Choosing a different path: responsibility, understanding and limits of authority. Sophetia consolidates what she has learned about Mist phenomena and the war, and recognizes her own mistakes in treating Evan as a means to an end. She resolves to invite rather than compel him if found. Her pursuit of Rainoc and search for Evan remain independent. Hard continuity lock [A]: she does not know Evan is working with Rainoc, has joined military warlocks, is involved in their operations or killed the scout. No scrying result, recovered object, report, optional lore, companion inference or cross-route flag conveys his current allegiance/location. No premature reunion or disclosure of true cause of the Fall/Gate cosmology. Player knowledge differs from character knowledge.

Captain Monte's Imperial Army field camp is distinct from Fort Grossir, a temporary staging ground rather than another fortress. Enter after S4's sober Gareth aftermath. Preserve manuscript approach beats (Ch13 §13.2): horseback journey with Tulio and Gretta, horses obtained through letter of compensation and Sophetia's authority/sigil, guilt concerning rancher, water-bowl scrying ripples west, LaCoeur/Bright Tower discussion and sergeant encounter. Proposed short authored approach sequence, exact horse acquisition order, staging, dialogue and relation to prior hub exits TBD; do not require player wealth, new horse-riding system or duplicate purchase. Sophetia alone playable; companions support via dialogue/authored actions. Use currently available Arcane, Light, Warding and water-bowl investigation method; mercury refinement belongs in Kantsville, no early grant, no new Sanity meter or healing/companion spell.

### 23.2 Layout [P]

Working labels only; no final room IDs, scale or geographic claims. Reuse Imperial field tents, equipment, ordinary countryside, ruined settlements and scholar interiors.

```text
                        Monte's encampment
                       /        |          \
               Companion     Research     Command tent
                 quarters      tent          map table
                                |
                          Countryside
                       /       |         \
               Abandoned   Leyline      Affected
               laboratory  viewpoints   settlement
                                         Hollow Choir
```

| Area | Function |
|---|---|
| Camp commons | Soldiers, companions, ordinary supplies/checkpoint, required q1. |
| Research tent | Recovered objects and leads to laboratory, optional investigation. |
| Surrounding hills | Water-bowl readings and observation sites, optional q3. |
| Abandoned scholar's laboratory | Optional research dungeon, sealed side compartment. |
| Affected settlement | Mandatory fracture investigation and Hollow Choir; separate safe supply cache. |
| Command tent | Sergeant, Monte, permitted map context and final Twenty Thousand briefing. |

Camp remains accessible after Hollow Choir defeat until explicit final map-table/departure commitment; no siege clock, forced optional research or automatic closure on boss victory. No repeat of Warhawk or Gareth.

### 23.3 Character and epistemic beats

Required arrival retains Tulio's concern for Rose and Gretta's warlock distrust without reducing them to caricatures. Sophetia recognizes Evan and Alex as victims of Project Seven whose transformation was not chosen; she knows her own capture of Evan was coercive, not what happened to him afterward. She remains concerned about the real danger of warlocks and wants to stop Rainoc. Her changed approach is respect for agency, not a declaration all warlocks are harmless. Tulio and Gretta can disagree without forcing a moral alignment choice. Their later encounters with Alex/Evan retain the correct story order.

Sophetia's conclusions progress from observable violations of ordinary magick to evidence of a repeatable conjuration pattern and finally a target deduction using military intelligence. Optional research adds nuance but no required knowledge. She cannot yet explain the Gate, origin of the Beyond or Fall. Mays's revelation to Evan is perspective-specific; do not copy it into her journal. Her decision to travel toward Kantsville follows Monte's information, not locating Evan. Preserve all required beats on minimal route.

### 23.4 Quest roster

| ID | Title | Approved role | Proposed discovery |
|---|---|---|---|
| S5.q1 | A Different Invitation | Mandatory character scene | Companion conversation after arrival |
| S5.q2 | That Which Does Not Belong | Optional research dungeon | Recovered objects in research tent |
| S5.q3 | The Shape of the Wound | Optional scrying/environmental investigation | Existing leyline information |
| S5.q4 | An Echo of Couronne | Mandatory regional boss | Scout report after q1 |
| S5.q5 | Twenty Thousand | Mandatory faithful adaptation and departure | Monte after q4 aftermath |

**S5.q1 — A Different Invitation.** Discuss Evan with Tulio and Gretta -> acknowledge their concerns and ship incident -> explain known Project Seven victimization and lack of choice -> acknowledge capture gave Evan reason to fear her -> decide to ask him to accompany her with genuine opportunity to refuse if found. Fixed character outcome, not a hidden trust meter or a choice to recapture. Proposed new dialogue, not manuscript quotation: “The last time I saw that boy, I gave him every reason to fear me.” / “And you believe he'll listen to you now?” / “I believe I owe him the opportunity to refuse.” Do not imply Sophetia knows his present whereabouts or military involvement. Preserve Tulio's concerns for Rose and Gretta's own beliefs. No optional rapport gate or new power.

**S5.q2 — That Which Does Not Belong.** Examine recovered Mist-altered objects whose temperatures, weight and magickal signatures contradict ordinary expectations -> compare normal controls against anomalous readings -> trace provenance to abandoned Imperial scholar laboratory -> investigate notes and staged anomalies -> conclude these phenomena violate established principles rather than constituting another element. Proposed bounded research sequence: paired ordinary/anomalous objects, short readable observations, existing Arcane/glyph interactions and optional seal puzzle; environmental horror and explicitly hostile existing creature only if suitable, no required additional boss or Sanity meter. Scholar's notes become increasingly incoherent, not an authoritative explanation of origin. Do not present contradictory physics as new permanent player powers or reveal Gate/Fall/Herald lore. disc_061 optional laboratory compartment Rune of the Zenith ×1 and Clarity elixir ×1 (draft, level 15 eligibility); protected one-time loot, no duplicate reward or required optional rune. Exact objects, scholar fate, text, enemy presence, puzzle semantics and route TBD.

**S5.q3 — The Shape of the Wound.** Review existing leyline information (S1 required map) -> visit a small set of viewpoints -> use water-bowl scrying and compare direction/observable Aether disturbances -> identify that ritual locations follow a deliberate pattern -> return and record limited conclusion. Proposed short authored readings with readable direction cues and simple comparison, not real-time triangulation or a global locator. No optional q2 prerequisite, mercury grant, new spell or ability to identify individuals. The recurring disturbances indicate nonrandom ritual-site choice, not Rainoc's precise ultimate objective or Evan's signature. Exact number of sites, reading UI and clue arrangement TBD. disc_062 lore from existing quest, not extra payout. The required q4 and q5 provide all necessary insight independently.

**S5.q4 — An Echo of Couronne.** After required q1, scouts report small settlement affected by localized Mist-like disaster -> investigate traces of lingering fracture and human consequences -> encounter and defeat Hollow Choir -> examine fracture safely -> return to camp with sufficient observation to understand why a concentrated conventional army would be vulnerable. No optional research required; do not prescribe settlement population's exact fate or imply a second Couronne-scale event. Genuine Beyond phenomenon, not ordinary creature warped by Mist. Approved Hollow Choir: floating congregation of pale partly formed faces and disembodied limbs in shifting darkness, overlapping independent and unison voices, no clear central consciousness. Reuse modular faces, arms and shadow masses; entity's speech may be its own or echoes, Sophetia cannot determine which. No required new boss or definitive explanation of origin.

Approved latest boss contract §17 supersedes older exploratory Sanity-pressure/deceptive-boundary concepts: one phase alternating coherent/dispersed states, no new Sophetia Sanity meter, control reversal or misleading collision boundaries. Discordant Cry (visible distorted wave, evade/Warding), Grasping Hands (telegraphed arms, brief immobilization), Choral Barrage (irregular readable projectile succession), Displaced Manifestation (smaller congregations, one actual target identified by consistent cue), Spatial Distortion (visual scenery bending only, collision/controls unchanged). White Light temporarily forces coherence, exposes central shadow mass and provides damage opportunity; ordinary attacks damage true manifestation, no mandatory optional Art. Both visual and audio indicators; readable in 2.5D depth, safe retries. No new permanent scrying or refraction spell. Exact cues, arena, timing, stats and voice fragments TBD. Do not present any whisper about a door as reliable exposition. disc_063 separate abandoned shelter cache Greater Mana draught ×2 and Warding elixir ×1 (draft), no additional boss or required evidence. Post-boss fracture study required, no premature hub exit or optional discovery gate.

**S5.q5 — Twenty Thousand.** After q1 and q4 including fracture aftermath, allow completion of chosen optional quests -> explicit final briefing/departure warning -> sergeant/Monte's map-table scene, faithful Ch13 §13.2 -> Sophetia deduces likely Kantsville target -> Monte dismisses Mist warning as superstition -> Gretta warns “If'n ye see the Mist—run.” -> group departs for Kantsville. Preserve red tokens, Couronne crossed out, Haven attacks then withdraws leaving automata, Imperial Drake Knights, Baron Krieger and approximately 20,000 soldiers gathering at Kantsville. Show military information through authored dialogue/map inspection, not strategic simulation. Sophetia realizes that Rainoc can exploit the assembled army through Mist rather than direct conventional combat. Required conclusion rests on mandatory observed phenomena and Monte's briefing; no optional clue requirement or player deduction failure branch. Her warning is not an attempt to reveal the Gate or knowledge of Evan's role. Monte's skepticism does not establish new canon about his fate or deliberate complicity. disc_064 permitted map-table context lore, not early access to the full Twenty Thousand conclusion; grant only at appropriate story state. Exact manuscript dialogue, map symbols and cinematic timing require transcription/verification. Preserve canonical warning and horseback departure; do not duplicate briefing in later Kantsville content.

### 23.5 Progression and convergence

Horseback/compensation and water-bowl approach -> camp arrival -> A Different Invitation -> optional q2/q3 and mandatory An Echo of Couronne -> Hollow Choir defeat and fracture examination -> finish optional quests -> explicit Twenty Thousand commitment -> Monte briefing, warning and departure -> Act III Kantsville approach. All three mandatory quests and aftermath resolve. No extra boss or premature mercury/other ability grant. Keep E5 ritual preparation/actual sabotage, A5 Little Wolf boundary and S5 pursuit aligned to same-day Kantsville convergence through later campaign reconciliation. Do not duplicate earlier scenes, transfer character knowledge/inventory between routes or reveal Evan's whereabouts to Sophetia before the canonical encounter. Preserve Time Stop at medicine, Sketch weapons and Veraken's first Chain manifestation at serpent, Honeyed Ham reunion/kiss and later Fall truth. Interleaving still open.

### 23.6 Assets and acceptance

Reuse Imperial tents, countryside, field supplies, soldiers, companion sprites, maps, ruined settlement and laboratory/general interior kits. Prioritize modular Hollow Choir faces/arms/shadows and reusable distortion/audio cues, not conventional full-body sheet. Potential gaps after audit: small research apparatus/contradictory object state variants, water bowl and reading cues, fracture effects, map tokens, Monte portrait/poses, horses and compensation letter, historical/general environment props only as needed. Respect approved reuse-first architecture rule for any Elysian references. No actual artwork, asset audit or runtime changes.

Acceptance: distinct camp and preserved horseback/compensation/scrying approach; q1 invitation resolves without Evan intelligence; q2 demonstrates violations without origin reveal, optional seal and one-time reward; q3 water-only pattern and no premature mercury/location/target conclusion; q4 genuine Hollow Choir, approved coherent/dispersed one-phase kit, Light advantage not required optional Art, visual-only spatial distortion, no Sophetia Sanity, readable tells and guaranteed fracture study; q5 mandatory source-indexed army intelligence, approximate 20,000, Monte skepticism, Gretta warning and departure with no optional prerequisites; no early Fall truth, duplicate bosses/scenes or premature reunion, unique discovery rewards. Exact laboratory puzzle, scrying implementation, fracture encounter, voices, map-table and source dialogue, balance, asset coverage and route interleaving remain for production. No runtime changes or tests.

### 23.7 Regional design pass complete [A 2026-12-10]

All fifteen regional hubs and 76 quest flows are now detailed and approved (25 Evan, 26 Alex, 25 Sophetia). Move to individual production briefs using existing registered unit IDs and brief template, not additional hub expansion by default. Reconcile campaign ordering and outdated two-gate/roadmap/boss/adaptation references; preserve latest author-approved outcomes and resolve open interleaving and continuity decisions explicitly. Then design each hub and quest's actual room graph, depth lanes/exits, interactions/flags, encounter composition, checkpoints, dialogue/cinematics, catalog rewards and asset/audio audit with acceptance tests. Existing architectural and character sprite reuse is default; request only verified gaps. These remain planning documents, not implemented levels. Claude integration/optimization and runtime validation are separate from this design pass.
