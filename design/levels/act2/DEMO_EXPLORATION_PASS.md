# Demo playtest — exploration and optional content pass

Status: [P] design worklist, awaiting author review. Started after the author's controller playthrough through Couronne. This is not an approval of any new quest, reward, location, or story outcome.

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

Do not add the market and all three candidates at once; first author-review one small optional interaction in an existing room, then add a room if it helps. Confirm available utility and interaction syntax from a current room context before authoring. Obtain a revision-checked narrative/room patch context for implementation.

## Later passes [P]

- **Haven:** audit which existing optional Pomni Park interactions are discoverable and whether the player has reason to explore them. Add character-led optional activities rather than mandatory fillers. Preserve the opening chapter rhythm.
- **Tulio's ship:** only brief optional examination or flavor during safe stretches; the prison escape stays urgent and the required Precognition/rope beats remain unchanged.
- **Alainne arrival (2.08):** `av_village` and `av_tavern` are existing spaces. Optional local exchanges could teach Alex how Imperial society works, give Rose a chance to mediate or expose Alex's impatience. No shopping chores that delay urgent treatment, no conspicuousness mechanic and no repeat of the later A1 quests without author approval.
- **Couronne Mist (2.15–2.17):** keep the escape and loss of the city urgent. If exploration is added, prefer optional short shelter/route discovery or environmental detail rather than ordinary town errands after the disaster.
- **Three regional campaigns:** preserve the approved five-hub-per-lead structure and existing quest plans before inventing more quests. Apply lessons from the first demo expansion to the regional hubs.

## Design questions for author

- Where should the first exploration pass begin: Couronne, Haven, or both?
- How large should the optional content layer be: a few meaningful encounters per location, or substantially larger free-roaming hubs?
- Does the author want resource/economic choices (e.g. optional shop purchases, earning coin) in addition to quests and exploration? No prices or rewards set yet.
- Approve, revise, or reject each Couronne proposal independently. This document does not authorize new content by itself.

## Implementation and acceptance (after approvals)

1. Obtain `./shadows task context --type exploration --id act2_couronne_streets/<room>` and a room export/revision; use the narrative context for any quest. Check existing assets/utility ownership and present the exact layout or dialogue for approval.
2. Register only approved ids, use existing marks/quest state and flags, and record local scopes, one-shot rewards, and cleanup of temporary quest items. Respect generated-room ownership; do not modify generated assets.
3. Run `python tools/validate.py`, `python tools/build_registry.py`, `./shadows build`, relevant narrative/quest tests, `./shadows campaign check`, `./shadows campaign simulate act2_couronne_streets`, and `python tests/godot/test_godot.py`. Review in Godot.
4. Play straight through with zero optional content; then play each optional route, including declining it, abandoning it for the story, leaving/reentering rooms, and saving/reloading. Make sure the theft, pursuit, guard encounter, ritual, and hand-over remain intact; no duplicate rewards or blocked exits.
5. After engine branch lands, repeat the relevant tests and a controller playthrough with the new interactions and powers. Do not claim validation or a combined merge until those are performed.
