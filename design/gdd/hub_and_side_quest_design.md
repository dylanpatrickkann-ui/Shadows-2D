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

