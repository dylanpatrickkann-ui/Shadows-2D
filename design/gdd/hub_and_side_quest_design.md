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

The tier column is a planning index, not an approval of tier-locked interleaving. Three playable leads only; route knowledge and inventory remain separate. Preserve the level cap, power schedule, mandatory story gates and established boss resolutions. Optional encounters must not become mandatory for viable progression. Exact first-hub sequencing and departure behavior remain open where the existing documents say so.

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


## 9. E1 — First Camp: The Warlocks (detailed proposal, 2026-12-09)

**Status [P]** for all new layouts, connective dialogue, objectives and progression details below. **[A]** existing quest premises and Rainoc boss contract remain unchanged. Sources: hub outline E1 and route-wide requirements; production units E1/E1.q1–q5; [boss planning](../book_one_boss_planning.md) §3; [discovery roster](../rules/book-one-discovery-placement.md). This is an author-review pass, not approved level briefs.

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
| E1.q2 | Case quest; retrieve downed drone from bandits | TBD | Case at workbench |
| E1.q3 | Mays quest; hunt elemental spirits for ashes | TBD | Mays at specimen station |
| E1.q4 | Ruins of Couronne; looters and criminals | TBD | Evan's own desire to see the city; route cue |
| E1.q5 | The Conjuration Site; temple and Sanity-draining phantoms | TBD | Discover abandoned temple from ruin streets |

Propose q2–q5 optional, as in unresolved H3; author must explicitly decide. Working titles for q2–q3 are not replacements for register names.

**E1.q1 — Rainoc quest.** Early camp dialogue teaches a disciplined read-and-react approach: avoid a clearly telegraphed attack, reposition on the depth axis, and use existing precognitive warnings and openings. Initial practice is not a separate boss. The actual sparring challenge is available after introduction, with a departure warning before committing. Use approved physical sword slash, thrust, delayed strike, TK pebble (staggers), and occasional precognitive counter. One restrained phase, no conjured sword, no shadow attacks or summons. Rainoc congratulates Evan at nonlethal threshold; retry from safe training state on defeat rather than a story death [P]. Optional drills cannot become mandatory by accident. **Open:** recommend folding the blindfold exercise into the training quest as a drill before sparring (H2), with accessible telegraphs; do not implement before approval or add a second mandatory boss. Numeric threshold and reward TBD. Reward purpose: story progression and core XP/gear budget, not a unique required optional ability.

**E1.q2 — Case quest (working title: Lost Signal).** Accept at the workbench → follow Case's last known location to the woods → inspect wreckage and locate bandits who shot the drone down → defeat the bandits → retrieve protected disabled drone → return to Case. Bandit attacks should use existing archetypes, no new boss. Ordinary clues always suffice; Telepathy/Precognition may support navigation or combat only where the existing contracts allow. Case repairs or examines the drone in a short return scene, thanking Evan; the player learns it was a machine with a practical job, not merely loot. Case's technical enthusiasm recalls Alex. Reward category: quest XP, supplies or approved compensation TBD. Separate optional discovery disc_005 uses the existing roster. No permanent drone companion grant.

**E1.q3 — Mays quest (working title: Elemental Ashes).** Mays explains local elemental spirits and requests specimens → follow grove path → encounter spirits in several authored pockets → collect ashes from defeated targets → return samples to Mays. Use existing elemental families; no bespoke boss or new elemental interaction rules. Teach distinguishing attack tells, space and timing. Ashes must remain obtainable even if normal loot cannot be collected; prevent repeat quest credit from respawns. Mays's attention is on scientific results. Evan can ask what she plans to do with them but cannot force a premature revelation. Reward category: existing approved supplies/XP, exact items and target count TBD. Do not turn the grove into a Mist mutation study (E2's separate premise).

**E1.q4 — Ruins of Couronne.** Evan returns to familiar streets → finds formerly populated spaces damaged and abandoned → encounters opportunistic looters/criminals → explores side rooms and exits. [P] Define a short authored confrontation with looters at an abandoned building, followed by inspection of the devastated street, as the clear quest endpoint; do not invent a required civilian rescue or moral alignment system. Use existing enemy behavior and reuse Couronne assets with changed state. Optional discoveries disc_006 (collapsed shop) and disc_007 (artist's satchel) already budgeted; Drafting Pencils do not grant Sketch. No additional compulsory boss; precise completion trigger and compensation TBD.

**E1.q5 — The Conjuration Site.** Discover the abandoned temple → examine abnormal traces → scripted Sanity damage and first quest-specific intrusive voices → attempt to leave → several phantom Beyond entities confront Evan → drive them off → exit. Approved premise: phantoms drain Sanity, not HP. This is a local authored hostile exception to normal warlock/Mist targeting, not a rewrite of faction rules. [P] Use distinct silhouettes/voices and readable tells; normal traversal/attack counterplay must remain accessible with legal builds. No identifying military emblems, named perpetrators, retrocognition or early Gate explanation. Sanity depletion/failure and retry behavior, exact phantom behavior, threshold and costs must be resolved against existing systems before implementation; do not silently turn Sanity loss into damage or assume a new fail state. Reward: surviving and lore discovery disc_008; any XP subject to balance. Preserve unsettling atmosphere, not a celebratory treasure drop.

### 9.5 Proposed progression and departure

Arrival/recruitment → introductions and short Rainoc practice → mandatory companion downtime → free regional exploration and assignments → confirm readiness at Rainoc → final sparring → approved story transition to E2. Exact departure interface and whether additional quests are required await decision. Recommend explicit warning before the duel because the region closes after the finale. If there is a mandatory unfinished prerequisite under the eventual approved gate, tell the player what remains; never silently fail it. Optional completion persists across return trips and retries. No optional Art, rare item or grinding required. Keep cross-route interleaving unresolved.

### 9.6 Art and production notes

Audit existing assets before requesting new work. Reuse forest and ruined-city kits, camp props, Elysian equipment, existing Evan/Emera/Veraken and military warlock sheets, bandits, elementals, TK/Precognition effects and Rainoc physical sword animations. Potential new art only after coverage review: camp clearing background or modular tent edges, field workbench, drone wreckage and repair state, specimen containers, living-quarter bedroll/meal props, altered temple surface and phantom silhouettes. New dialogue/animation candidates: shared meal, Evan's ordinary drawing, Case at workbench, Mays handling specimen, Rainoc sparring gestures. No image files produced by this brief; no assets or stats are registered.

### 9.7 Author decisions / acceptance tests

- Decide q2–q5 mandatory/optional and exact blindfold placement (existing open decisions). Choose exact q4 endpoint and q5 Sanity failure/retry handling. Resolve region-close UI and campaign interleaving separately.
- Verify all five quests are reachable under their approved entry states, repeatable only until completion, and deliver their unique rewards once. No loss of protected drone/ashes through death, respawn or inventory interaction.
- Verify arrival and mandatory exit path establish Veraken's growing trust, Evan's longing for Alex, and Rainoc's mentorship even with every optional quest skipped.
- Verify Rainoc duel remains nonlethal with approved move set; no premature ability grants, reveal, or scripted ally utility requirements.
- Verify Couronne art can be shared without copying route state; no inaccessible temple after a legal route choice.
- Verify minimum main-route rewards support E2 without optional farming; discovery roster rows disc_005–008 are not duplicated.
- Verify q5 affects Sanity only, has a readable and retryable resolution, and does not disclose perpetrators. Until design of failure behavior is approved, mark implementation blocked rather than inventing a mechanic.
- Test touch/controller navigation, readable depth lanes, checkpoint return, completed-quest persistence, safe retry and final departure warning when implemented.

Once approved, split into E1 and E1.q1–q5 production briefs with registered unit IDs; Claude integrates and validates. No runtime changes in this pass.
