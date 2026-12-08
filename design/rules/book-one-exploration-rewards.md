# Book One — Exploration, discovery and navigation [A framework / P tuning]
December 8, 2026. Author approved this framework and delegated a concrete reward-placement pass for playtesting. See [discovery placement and reward roster](book-one-discovery-placement.md) for 76 candidate/existing discovery opportunities across the campaign, including 60 regional entries. All new placements, rewards, quantities, UI behavior and economy targets in this document are provisional, not new canon or locked content. Build reusable scaffolding and tune during playtests. Existing approved rules take precedence.

## 1. Design goals
- Exploring a side path should offer useful resources, a better route, a piece of the world, a character moment, or a combination. Not every curiosity needs an item, fight, quest or XP award.
- Author rewards in existing locations and quests first. Reuse room kits, enemies, items and utility handlers. Do not create a quota of new dungeons, bosses, collectible sets or unique art.
- Evan notices details, composition, people and danger; Alex finds unusual routes, memories, hidden caches and kindred; Sophetia reads magickal structures, historical context and evidence. The same physical obstacle can have different authored solutions across routes, but no cross-route inventory/knowledge sharing.
- Exploration is optional unless an existing main quest explicitly requires it. Never gate required progression on an optional Art, a missable reward or a later-book utility. Preserve the story's reveal order.

## 2. Discovery types and reward defaults
| Discovery | Typical challenge | Suggested reward |
|---|---|---|
| Loose supply | Notice ordinary prop or reachable pickup | One appropriate existing consumable, small cash or valuable stack |
| Ordinary cache | Explore a short dead end, inspect container | Supplies or 1–3 local valuables |
| Concealed cache | Environmental hint, breakable surface, remote object or secret entrance | Better valuable bundle or consumables, occasional eligible gear |
| Utility secret | One meaningful utility/puzzle or short traversal branch | Eligible equipment/upgrade or comparable valuables |
| Lore point | Read terminal, letter, inscription, examine landmark | Journal discovery or brief commentary; no automatic XP required |
| Scenic/quiet point | Find a view or peaceful site | Character observation, drawing opportunity, companion dialogue; no mandatory loot |
| Shortcut | Open latch from far side, solve mechanism, locate hidden path | Permanent connection within area; optionally a minor cache |
| Optional dungeon | Multi-room excursion already supported by hub plan | Authored end cache, consumables or gear; ordinary enemies use normal loot |
| Optional boss | Resolve existing optional boss | One-time authored equipment/upgrade or equivalent valuable bundle; not a second quest reward unless deliberately budgeted |
| Quest discovery | Find named evidence, object or NPC | Quest event/start or protected key item, not random loot |

Use existing catalog names and stable registered IDs. Do not add loot items solely to label a location. Chests do not always contain gear. Containers that imply somebody still owns the contents need an authored context; do not automatically treat every civilian wardrobe as free loot.

## 3. Reward budget — first playable pass
These are placement heuristics, not economy requirements or combat tuning.
- Ordinary cache: target resale value around 10–20% of the current region's typical gear purchase, or a comparably useful consumable. Concealed/utility cache: around 25–50% or one appropriate piece of gear. Dungeon completion: one meaningful gear or signature upgrade opportunity when suitable, or a comparable bundle. Count quest rewards and boss rewards toward this budget; never award the same payoff three times.
- Start with a few small pickups, one meaningful hidden reward and one shortcut/lore opportunity where the hub layout naturally supports them. This is a soft starting point, not a completion quota. Existing optional quests may satisfy all of it.
- Spread rewards by actual level at entry and projected exit. Preliminary placement bands: Haven 1–3; hub 1 3–5; hub 2 5–8; hub 3 8–11; hub 4 11–14; hub 5 14–17; Kantsville/pursuit 16–19; Gate 18–20. These overlap deliberately, are NOT fixed required levels, and must be adjusted against actual XP and narrative grant schedule. Do not auto-scale enemies or item requirements to player level.
- Main-route cash, fixed merchant access and mandatory rewards should support a viable build without farming or secret hunting. Optional discoveries give build flexibility and variety. Avoid hiding the sole reasonable upgrade for a lead behind an optional ability. Offer gear near current level; no reward that requires reaching a future book.
- Currency amounts use local denomination; no invented exchange rate. Use existing gear price bands and consumable prices. Track item utility separately from sell value (especially late Precursor loot after last merchant).
- Discovery XP default: none for ordinary pickups, lore, doors or map reveals. Exceptional authored discoveries may use quest/encounter reward hooks if a meaningful challenge warrants it. Avoid awarding XP twice for the same challenge. Do not change XP curve, stat growth, combat values, level cap or full-party XP rules.
- Reserve a guaranteed core of healing/status supplies for dangerous routes. Ichor scarcity and canonical loss events remain authored. No convenient ichor refill after Kantsville or in final ruins, no exploit by moving supplies to another isolated lead or leaving them in a cache. Alex's alcohol and dietary rules remain unchanged; not required for exploration puzzles.

## 4. Character tools and puzzle vocabulary
| Lead | Early available interaction (subject to existing gates) | Later gate / use | Failure handling |
|---|---|---|---|
| Evan | Telekinesis, Telepathy, normal observation | Precognition after Tulio; show impending trap/patrol/collapse; Sketch traversal only at its approved Kantsville beats | Readable warnings; alternate physical route for required progression; no early weapon Sketch |
| Alex | Telekinesis, Telepathy, skateboard traversal; Shadow Step once granted | Devour memory trail after bandit story grant; Time Stop only from K04 medicine sequence; authored spatial bypasses | Valid landing preview, safe retry, no global teleport/rewind or early passenger travel |
| Sophetia | Arcane inspection, glyph puzzles and existing Light abilities | Mercury scrying and directional light arrow only at K05 | Retryable glyph puzzle, clue review, never rely on unauthored healing or companion utility |

- Use environmental interaction specification and utilities-alpha as actual contracts. TK puzzle props explicitly authored; do not repurpose the destructive combat throw handler for reusable puzzle props. Telepathy retains its one-time success/failure and blocked-conversation consequences; required NPC information has an alternate route. Arcane puzzles reuse Bind/Flow/Ward/Reveal and existing retry behavior; new symbols only when approved.
- Puzzle hints should be visible through lighting, silhouettes, environmental language, short descriptions or appropriate audio. No precision-dependent invisible pixel hunting; touch/controller usable. Hint escalation can reveal obstacle type then suggest an available action, not automatically solve or spoil secrets.
- No playable companion utilities in Book One exploration; scripted companion help remains authored. Existing Rose infiltration exception/conflicts must be reconciled separately rather than silently reworking that scene.
- Movable puzzle props have an accessible reset path, and solved state persists even if the temporary prop disappears. A blocked path must never strand a required quest item.

## 5. Initial regional placement pass
The linked placement roster now supplies concrete candidate rewards and quantities; use that roster over the illustrative examples below when authoring a first pass. Do not treat examples and roster rows as additive rewards. 
All examples below are [P] candidates within existing hubs/quests, not new quests or changes to required objectives. Items are examples from approved catalog, not guaranteed rewards or final placements; select appropriate level/region at production time.
| Hub | Discoveries and opportunities | Candidate reward |
|---|---|---|
| E1 First Camp | Salvage recess near Case's downed drone; Couronne side room and ordinary possessions in ruins; ominous temple examination without revealing ritual perpetrators | Electronic Components, Scrap Metal, Drafting Pencils if level eligible |
| E2 Ostet | Precog warning at crumbling tower stairs; side alcove in Dead Signal; optional cave end cache | Artist's Charcoal or Elysian Field Jacket; Enchanted Crystal as appropriate |
| E3 Hope's Crossing | Recon valley overlook; refugee wagon surroundings (keep family keepsakes protected); peaceful elemental glen with no hidden attack | Silver Trinket or ordinary supplies from an abandoned cache; glen is its own reward |
| E4 Camp Four | Artisan display inspection; abbey side chamber and latch shortcut; portrait location | Training/artist gear appropriate to actual level; rare guild charcoal reward remains separate from sample item |
| E5 Veyrac | Wreckage side cache distinct from Case's quest components; quiet school/art interaction; sketch of Alex as story moment | Magitek Components or Military Processor; Warded Coat if eligible |
| A1 Alainne | Woodland tracking and abandoned adventurer cache in Something in the Dark; mine cart side path | Animal Hide, Animal Fang, No Brakes or Skater Hoodie; no mandatory killing of docile creature |
| A2 Calais | Stolen-memory landmarks and bandit cache; safe Shadow Step bypass in smuggler hideout | Gold Trinket, Uncut Gemstone or The Highwayman's Mark if eligible |
| A3 Geralt Manor | Sealed rooms, old family traces, woodland anomaly; household repairs visibly persist | Antique Coin, Silverware, The Wolf's Jaw if eligible; no early Time Stop |
| A4 Bellereve | Shortest Distance spatial branches, mill inspection, carriage route side cache | Enchanted Crystal, The Unbound Road or Runner's Hoodie if eligible; dream grants no farmable loot |
| A5 Mireval | Kindred temple offerings/abandoned treasure, skate shortcuts, peaceful village contacts | The Wild Hunt if eligible, Whispering Crystal; no reward for harming friendly kindred |
| S1 Refugee Camp | Couronne armory/cathedral side alcove, damaged ward inspection; separate recovered aid and Chain | Bone Fragments, Silver Trinket, Rune of Focus if eligible |
| S2 Ardenne | Catacomb ward side chambers, guild experiments, contaminated water investigation | Enchanted Crystal, Rune of Radiance or Enchanter's Robes if eligible |
| S3 Fort Grossir | Fort storage, isolated tunnels and defensive mechanism shortcuts; captured equipment inspection | Military Processor or Rune of Reflection if eligible; no duplicate siege rewards |
| S4 Valcroix | Memorial, hospital and courier route; abandoned records and ordinary relics | Rare Manuscript, Rune of Refraction if eligible; no theft reward from wounded civilians |
| S5 Monte's Camp | Scholar laboratory hidden compartment, leyline observation sites, fracture examination | Necromantic Crystal only if context supports it, or Rune of Preservation if eligible; no premature scrying upgrade or Evan intelligence |

## 6. Later acts
- Haven: urban environmental discoveries, small supply pickups and optional Pomni Park activities; preserve Forgotten Towers collectible, no pre-Awakening utility requirements.
- Kantsville intact: shortcuts and optional activities before siege; warn before transition. During siege use broken routes, rescue/examination moments, authored caches and post-K10 Sketch traversal. No alternate rescue outcome, permanent early escape or hidden replenishment of destroyed ichor.
- Mouselles: last ordinary merchant and peaceful exploration, One Last Sketch and Odds and Ends; prioritize usable supplies over excess sell-only loot.
- Old Elysium: emphasize dangerous detours, recognizable ruins, war memories and strange terrain; party stays protected according to pursuit outline, optional discoveries never require abandoning vulnerable companions. Kindred targeting unchanged.
- Precursor facility: research documents via journal/viewer with exact reveal gates; late caches favor eligible gear or immediate supplies over excess vendor-only loot. Alternate routes should respect scripted bridge separation and reunion sequence; no extra keys or bosses without approved level need. Final route cannot bypass mandatory Gate resolution.

## 7. Hub navigation and lifecycle (related provisional framework)
- Region contains hub and connected areas, each with stable area ID and explicit entrance/exit. Rooms are subdivisions, not checkpoints. A hub may be a camp, settlement, ruin or fort. Keep approved five-hub route ordering and required aftermath; do not invent campaign interleaving changes.
- Map menu: reuse existing room grid; show current region and discovered areas/rooms, known exits, hub, active tracked quest destination when actually known, and visited merchants/checkpoints. Distinguish visited, known unvisited and unknown; secrets unmarked until discovered. Unknown quest destinations show a broad region/clue, not an omniscient precise pin. No global real-time navigation required. Optional marker filters if useful; use text/icons, not color alone.
- Map shortcuts discovered by actual traversal/unlock. No unrestricted fast travel; initial draft uses normal exits and authored transport. Revisit allowed inside active region; no return to closed regions. Avoid forced backtracking solely for loot or arbitrary reloads. Show clear confirmation at final irreversible departure/commitment; list unfinished known quests, not hidden quest spoilers. Mandatory quests/aftermath must be resolved to depart.
- Persistent records: visited rooms, discoveries, one-time reward claims, opened containers, solved puzzles, unlocked connections, terminal quest state. Area visit record: ordinary defeated enemies and their rolled loot; reset only upon actual exit and re-entry as approved. Saving/reloading or moving between rooms does not create a new visit. Checkpoint retry rolls back all local progress and inventory consistently to snapshot; no duplicate rewards. Flashbacks/dreams isolated from permanent item/XP economy unless explicitly authored.
- Region closure marks remaining inaccessible quests unavailable (not failed unless their actual condition was failed); clean exclusive key items using quest ownership. Journal retains completed/unavailable records and archived lore. No route leakage between lead inventories or journal knowledge.

## 8. Data / QA handoff
- Extend existing schema/registry rather than bespoke per-room code. Candidate discovery record: stable id, route, area, room, type, visibility condition, activation, prerequisites, reward references, completion effects, journal/map reveal, persistence scope. Use authored conditions/effects where sufficient. Reward transaction atomically checks owner/eligibility/claim and grants inventory or quest progress, then commits flags; no rewards from repeated examination.
- Use placeholder icons and existing art for containers, documents, doors and interaction cues. No new asset generation, no new item types or combat stats.
- Validate unique IDs, reference resolution, available tools at each story gate, reachable return paths, closed-region handling, appropriate gear eligibility, safe failure, route-isolated map/quest records, and controller/touch navigation. Test repeated open/inspect, save/load, checkpoint rollback, ordinary enemy revisit vs permanent secret claims, quest cleanup, one-time boss rewards and main path with zero optional rewards.
- Playtest logs: levels/cash/consumables at hub entrance/exit, time spent, optional completion rates, deaths, unspent currency, unused drops, major gear changes, missed cues, backtracking and resource starvation. Compare main-only vs exploratory routes for all three leads. Use these observations to adjust reward density, stock, placement and XP; avoid altering approved combat rules to compensate for exploration imbalance.
- No implementation performed here. Integrate with item and quest systems; maintain existing regression suite and build pipeline. Production decisions: exact maps, locations, quantities, individual prices, level curves, optional inclusion, narrative staging and final UI.

## Sources
- [Environmental interactions](book-one-environmental-interactions.md), [utilities](utilities-alpha.md), [items](book-one-items-equipment.md), [quest system](book-one-quest-items.md), [loot](book-one-enemy-loot.md), [checkpoint rules](book-one-checkpoints-rest-and-defeat.md), [menu](menu.md)
- [Current hub outline](../gdd/mardenne_hub_outline.md), [five-hub structure](../gdd/mardenne_five_hub_structure.md), [Kantsville](../gdd/kantsville_act3_outline.md), [Pursuit](../gdd/pursuit_act4_outline.md), [Gate](../gdd/gate_act5_outline.md)
