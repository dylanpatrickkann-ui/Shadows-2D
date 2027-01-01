# Demo playtest — exploration and optional content pass

Status: [P] design worklist, awaiting author review. Combined with the engine branch and playtested 2027-01-01 (end of this page). Started after the author's controller playthrough through Couronne. This is not an approval of any new quest, reward, location, or story outcome.

## Parallel work agreement

- This branch owns exploration, optional conversations, quest design, room layouts, and associated content masters. The other branch owns controller/power accessibility, performance, settings and options.
- Avoid runtime code, controller bindings, options, performance budgets, generated outputs, combat numbers, and art master edits here. Use existing interaction and quest vocabulary. If a proposed interaction requires a new engine capability, record the dependency rather than implementing it concurrently.
- Keep every narrative addition [P] until the author approves it. Preserve manuscript dialogue, mandatory quest outcomes and power grants. First aim is worthwhile optional play, not more mandatory walking or combat.
- Do not merge either branch until its changes are reviewed. Once engine work lands, update this branch from main, reconcile content contracts, rebuild and retest together.

## Priority 1 — Couronne before the theft (units 2.11–2.13)

Existing level: `act2_couronne_streets`. Gate `cs_gate` leads to `cs_docks`; the alley `cs_alley` currently serves the theft, pursuit and guard fight; `cs_ruin` is a cinematic location. The docks entry cinematic plays automatically; passage and missing-bracelet beats are explicit interactions. The alley exit checks completion of the missing-bracelet objective in `act2_cs_thief`.

Proposed first expansion: make the city feel like a place Evan and Emera visited rather than a direct route to the disaster. Reuse Imperial civilian sprites, market/street/storage kits and existing props where visually appropriate. Keep the painted gate/docks/alley plates intact; if a new market lane or waterfront yard is approved, scope it as a separate connected room, not a stretched copy of a painting.

| Candidate [P] | Play | Payoff |
|---|---|---|
| Pilgrim's burden | Optional conversation at the gate; help recover a misplaced bundle or direct its owner to the right person. Ordinary interaction is sufficient; an already-learned utility may offer an alternative. | Learn why people travel to Couronne; small reward or gratitude (author to decide). |
| Dockside favors | A dockworker needs help shifting a stranded crate or tracing where a shipment went; talk or use an available utility, with no required combat. | Local color and a practical reason to use powers outside combat; optional supplies or information. No new power grant. |
| Market lane | Optional walkable offshoot, if approved. Merchants, an inspectable religious notice, and a quiet conversation with Emera about being in the Empire. | Context for Imperial beliefs and life outside Haven; possible shop using existing currency mechanics if the stock and prices are approved. |

Timing: candidates are available only before the theft is revealed. Ideally the player can encounter them before choosing to ask for passage, and the missing-bracelet interaction remains a clear point of no return. Once that beat begins, remove or close optional offers cleanly; no chores during the escape. Never lock the existing main path behind a side quest or alter the sailor/bracelet/Veraken outcome. No quest reward may enable bypassing that outcome.

Design and greybox the branching district graph first, then add optional interactions and new rooms in reviewable passes. Confirm available utility and interaction syntax from a current room context before authoring. Obtain a revision-checked narrative/room patch context for implementation.

## Couronne topology — author direction: explorable and branching

The author explicitly requested a less linear, explorable, branching Couronne. That design goal is approved; every proposed room, route, activity and dialogue addition below remains [P] pending review.

The existing pre-Mist Couronne is effectively a chain: pilgrim gate → docks → alley → ritual cinematic. Although the gate/docks connection is reversible, the alley is locked until the missing-bracelet objective completes, and the alley's area-wide story triggers quickly chain into the pursuit and guard fight. More NPCs along that chain alone will not solve the problem.

### Proposed district graph [P]

Build a navigable lower-city district with short rooms linked by visible doors, street edges and depth exits. Room identifiers below are working names, not registered ids. Current masters are marked existing.

- Pilgrim gate (`cs_gate`, existing) ↔ pilgrim square.
- Pilgrim square ↔ market lane, temple courtyard and residential street.
- Market lane ↔ harbor/docks (`cs_docks`, existing) and residential street.
- Temple courtyard ↔ residential street.
- Residential street ↔ waterfront warehouses.
- Waterfront warehouses ↔ harbor/docks and backstreet junction.
- Harbor/docks ↔ backstreet junction.
- Backstreet junction → slum pursuit (`cs_alley`, existing) only after the main quest reaches the existing missing-bracelet milestone; trigger the pursuit once, preserve its guard fight and escape.
- Burned temple (`cs_ruin`, existing) remains a cinematic, not a pre-Mist exploration destination.

This is a nine-room explorable/pursuit district plus the separate ritual cinematic. It deliberately contains multiple navigational loops: square–market–residential–square; square–temple–residential–square; market–harbor–warehouses–residential–market; harbor–warehouses–backstreet–harbor. It is not a sequence of nine mandatory rooms. The current direct gate–docks shortcut can remain if it fits the actual map and does not compromise routing.

### Main story inside the district

1. Arrival: preserve the pilgrim arrival and give the player the broad objective of finding a way out of town. The gate remains enterable from the district; no actual escape or return to the earlier campaign level.
2. Free exploration: before talking to the sailor, the player can reach the docks through market or residential/warehouse routes, visit optional NPCs in any order, and go back. The one-time docks planning cinematic stays anchored to the first docks visit; it explains the salvaged silver bracelet and remains unchanged. Do not start the pickpocket event merely by crossing the docks.
3. Intentional story progression: the existing “Ask for passage” interaction plays the manuscript collision with the boy, negotiation and discovery that the bracelet is missing. The separate missing-bracelet conversation ends with Evan and Emera deciding to walk out through the closest city gate. Preserve those lines and quest objective sequence.
4. Search after theft: optional rumors/route hints on dockside and residential paths may direct the player towards the backstreet junction; they are not prerequisites. Make more than one traversal route available to that junction, and lead the player to the existing slum scene where they find Veraken. No alternate successful departure; the story converges into the manuscript confrontation.
5. Once the pursuit begins, narrow the routes and run existing cinematic/combat sequence. Following the ritual, Mist evacuation is a separate state/level: provide meaningful escape choices where approved, but no leisurely commerce or guaranteed survival for new NPCs. Pre-Mist discovery may make a later route familiar, not magically move props or unlock a story contradiction.

### Make choices meaningful without inventing a divergent ending

- **Navigation:** fast direct route or a detour through a different set of streets; allow backtracking freely before the pursuit commitment.
- **Discovery:** a few optional shops, environmental details and character conversations; avoid empty rooms or invisible exits. At least one reason to enter every district.
- **Mechanics:** optional shortcuts or rewards using already-learned Telekinesis, Telepathy or Precognition only when supported by the current runtime and story grants; ordinary route remains available. No rebalancing or new powers on this branch.
- **Quests:** modest self-contained jobs and hidden discoveries, with alternative solutions where appropriate. Rewards never supersede the bracelet story requirement; keep money/prices TBD.
- **Story:** preserve the main outcomes and manuscript dialogue while making the player's route and discoveries genuinely optional. No mandatory errands simply to extend play time.

Implementation order after author approval: establish district topology and room exits in a greybox using approved kits, test walking the direct route plus every loop and shortcut, then author optional content on the tested graph, then dress with appropriate painted plates. Avoid requesting new art until district layout is stable. Preserve the existing level id, quest id, cinematic ids, flags and main hand-over. Use visual exit labels consistently; check reciprocal spawns, backtracking, saved story state, controller selection of overlapping interactions and no route that bypasses a mandatory beat. If a new map/quest navigation UI is needed, coordinate with the engine branch instead of changing it concurrently.

## Later passes [P]

- **Haven:** audit which existing optional Pomni Park interactions are discoverable and whether the player has reason to explore them. Add character-led optional activities rather than mandatory fillers. Preserve the opening chapter rhythm.
- **Tulio's ship:** only brief optional examination or flavor during safe stretches; the prison escape stays urgent and the required Precognition/rope beats remain unchanged.
- **Alainne arrival (2.08):** `av_village` and `av_tavern` are existing spaces. Optional local exchanges could teach Alex how Imperial society works, give Rose a chance to mediate or expose Alex's impatience. No shopping chores that delay urgent treatment, no conspicuousness mechanic and no repeat of the later A1 quests without author approval.
- **Couronne Mist (2.15–2.17):** keep the escape and loss of the city urgent. If exploration is added, prefer optional short shelter/route discovery or environmental detail rather than ordinary town errands after the disaster.
- **Three regional campaigns:** preserve the approved five-hub-per-lead structure and existing quest plans before inventing more quests. Apply lessons from the first demo expansion to the regional hubs.

## Design questions for author

- Review the Couronne district graph above first; decide which districts and loops to keep before implementation.
- How large should the optional content layer be: a few meaningful encounters per location, or substantially larger free-roaming hubs?
- Does the author want resource/economic choices (e.g. optional shop purchases, earning coin) in addition to quests and exploration? No prices or rewards set yet.
- Approve, revise, or reject each Couronne proposal independently. This document does not authorize new content by itself.

## Implementation and acceptance (after approvals)

1. Obtain `./shadows task context --type exploration --id act2_couronne_streets/<room>` and a room export/revision; use the narrative context for any quest. Check existing assets/utility ownership and present the exact layout or dialogue for approval.
2. Register only approved ids, use existing marks/quest state and flags, and record local scopes, one-shot rewards, and cleanup of temporary quest items. Respect generated-room ownership; do not modify generated assets.
3. Run `python tools/validate.py`, `python tools/build_registry.py`, `./shadows build`, relevant narrative/quest tests, `./shadows campaign check`, `./shadows campaign simulate act2_couronne_streets`, and `python tests/godot/test_godot.py`. Review in Godot.
4. Play straight through with zero optional content; then play each optional route, including declining it, abandoning it for the story, leaving/reentering rooms, and saving/reloading. Make sure the theft, pursuit, guard encounter, ritual, and hand-over remain intact; no duplicate rewards or blocked exits.
5. After engine branch lands, repeat the relevant tests and a controller playthrough with the new interactions and powers. Do not claim validation or a combined merge until those are performed.

## Author-approved greybox scope — 2027-01-01

[A] Branching Couronne, first Chain encounter at gate; basic market supplies without ichor; Gretta in the same church as the interlude and Evan's inexplicable nausea around the Chain and her axe; explicit Havenite prejudice in city/slum conversations; automatic initial docks conversation and dockworker dialogue; three-room warehouse with optional entry puzzle, guards and loot; robber encounter with control-neutral Sanity/power tips; poor quarter contains impoverished and drunk residents, **not Veraken**; NPC dialogue about clothing, crops, business and LaCoeur pilgrimage.

Implemented greybox masters on this branch: 13 rooms total (12 traversable including existing pursuit; one ritual cinematic). The nine new rooms are `cs_square`, `cs_market`, `cs_temple`, `cs_residential`, `cs_warehouse_yard`, `cs_warehouse_loading`, `cs_warehouse_store`, `cs_backstreets`, `cs_slums`. The gate-to-docks original shortcut and original docks-to-pursuit exit are intentionally preserved; the poor quarter also leads to the existing pursuit after the missing-bracelet beat. The three warehouse rooms are a separate optional side dungeon with a contextual TK latch or ordinary search route. The original two guards and story cutscenes are unchanged; the robber and warehouse guards reuse registered enemy archetypes. New room exits are labelled depth/door interactions. No new controller, runtime, stat curve, quest grant, power unlock, or art master changes.

[P] Draft dialogue is authored for review. The shop is a minimal dialogue purchase using marks and registered inventory materials: bread (2), linen bandage (3), rope (4); prices and the four-mark loot reward are provisional. No ichor or healing effect. One of each item at a time because the current ordinary give_item path doesn't increment duplicate quantities. The existing manuscript theft still requires the bracelet. The sacred Chain marker is a greybox placeholder in the existing painted church, and nausea is narrative plus a brief low-intensity reuse of the existing skyway_attention perception cue, not an arbitrary Sanity penalty. The new kit rooms use provisional panels and approved props. Additional art and final room staging are pending author feedback.

Validation: structural checks of the new masters should cover route graph, spawn targets, one-shot loot, item and dialogue IDs, and original quest objective preservation. Full Godot testing, generated registries and a controller playthrough were done on the combined tree on 2027-01-01: see "Combined playtest" at the end.

Greybox refinements: the temple is a sanctuary off the square, not a second through-street. The warehouse interiors are similarly a side branch. The full pre-Mist hub stays accessible while searching for the landward gate after the theft; the pursuit itself still commits to the existing one-way narrative. This deliberately prioritizes the user's exploration goal, while preserving the mandatory events. The core static tests and schema-fragment validation passed on the fetched masters; Godot runtime, visual exits and integration remain to be checked after checkout/build.

## Second author-directed pass — Couronne conversation and Alainne forest (2027-01-01)

[A] Evan explains the supposed drug study to Emera, apologizes, asks why she came to Fang's Point, learns she and his father were frightened, and worries about Alex while assuming Alex is safe in Haven. Keep the reference to his earlier crisis implicit; do not prematurely explain the study or the source of magick. The one-shot residential street dialogue starts automatically on entering that optional district; the original gate, dock and theft scenes remain unchanged. [P] All new dialogue is an adaptation draft for author line review.

[A] Alex explores a small wildlife-only forest dungeon before Alainne (Avinci in the manuscript). Greybox route:

- Existing forest edge (landing, Yarth, injured Rose) -> **forest trail** -> existing village -> tavern. The first exit retains the requirement to finish helping Rose; her existing transitioning follower continues. The wolf is an actual ambient wolf, friendly to Alex due to the existing canid rule. This encounter deterministically follows him within the room; it flees if provoked, including after a stagger. Alex cannot yet explain the affinity. No new power unlock.
- Forest trail -> **woodland glade** (optional, labelled Game trail opening) -> **rocky den** (optional) -> back the same way. Three prey (deer, two rabbits), one territorial mountain lion in the den. No humans, constructs or Beyond enemies, and no forced fight. The player can immediately continue to the village or turn back from the den.
- Combat inputs are enabled only in the three new rooms via the existing room-local disabled override. The base level's board/attack/offense restrictions on landing, village and tavern remain.
- Kills of the three edible prey each grant one portion of raw game meat with an individual stable reward id; fled animals grant nothing. Kills/escapes set a local per-animal gone flag so they do not respawn on a saved arrival. Food is a material awaiting cooking/consumption design, not a new edible healing item. No stat/economy curve was approved.
- Forest wildlife flight uses the existing off-edge AI movement, latched in the three glade spawn patches so prey do not stop when Alex stops pursuing. Rabbit proximity overrides the inherited running-speed conjunction using an explicit one-element condition array. Existing encounters retain their authored dispositions and recorded replay baselines; broader rollout can be tested and rerecorded separately. These are content-only AI changes; no controller or runtime source edits. Mountain lion and meat art/stats are provisional.

Validation: run python tests/couronne/test_exploration.py and python tests/couronne/test_alainne_forest.py; focused Godot test: godot --headless --path engine/godot -s tests/forest_wildlife.gd -- <repo root>. The focused harness uses actual Godot AI/runtime classes plus a minimal host/effects spy (no build bundle or art). Confirmed committed flight, left and right off-edge escape, kill-only food, friendly/following/non-retaliating wolf, predator disposition, and the repository AI vocab validator. Full Godot campaign build, controller navigation, actual follower staging and save/reload: done 2027-01-01, see "Combined playtest". Visual review by the author is still pending.

### Merge-readiness follow-up

GitHub's initial checks found a null AI condition (flag-index validation), a changed legacy wildlife replay baseline, and a stale generated preview used in the registry comparison. Flight latching and rabbit proximity are now deliberate local encounter patches for the forest; the existing shared archetypes are unchanged. The Godot table comparison rebuilds its preview from the same masters as its bundle, and the focused wildlife runtime regression is included in the Godot test runner. No generated page was hand-edited.

## Combined playtest, 2027-01-01

This content and the engine branch (movable controls, Arts on a controller, seating, performance) were put together and played in Godot's main scene with simulated controller input only:
`engine/godot/tests/exploration.gd`, part of `python tests/godot/test_godot.py`.

Covered: every exit of both levels with its arrival place, everybody who talks, all choices with the D-pad, the shop (prices, one of each, nothing unaffordable), the hatch by hand and by Telekinesis, the crate thrown at the robber,
both guards and the robber with blows and with every Art slot, Sanity spent by Arts and by Precognition, loot once, the wolf (friendly, follows, never bites, flees when struck), a deer shot with Shadow Bolt for meat, rabbits that escape,
the lion, Rose following, and a save and a return after each.

Changed by it: **save points**. The new rooms had none, so quitting put the player back at the last story scene without what was bought, found or won since. A `checkpoint` now follows each purchase, the hatch, each won fight,
each loot, the meeting with the wolf, the first sight of the glade, each kill there and the end of the lion. No words, prices, rewards, numbers or rooms were changed.

Not decided by it: everything marked [P] above stays [P], and the look of the rooms is not reviewed.
