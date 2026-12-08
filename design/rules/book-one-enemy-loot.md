# Book One — Enemy loot tables (draft, December 6, 2026)

Status: proposed initial tuning; not runtime implementation or final-cut approval for new enemies/bosses. Companion to book-one-items-equipment.md, ../book_one_campaign_roadmap.md and ../book_one_boss_tracker.md. Existing registry contains construct_drone, construct_drone_swarm, construct_gunner, street_thug, test_boss_foreman; several are non-canon test fixtures. All other family names are planning archetypes, not engine IDs. Keep XP and combat stats unchanged.

## Roll contract
Each listed chance is independent, grants one unit unless quantity specified. Cash range inclusive uniform. All omitted rewards are zero. A gear roll chooses uniformly among the explicitly eligible authored pool after filtering by encounter level range, current lead compatibility and appropriate origin/type; no reroll if no eligible item. The enemy's authored level/difficulty controls pools, never player level. Explicit encounter overrides may suppress or replace rewards. Grenade rolls choose equally among fragmentation/smoke for ordinary military troops, Aether only where authored. Do not invent gear or new item definitions. Equipment names, prices, consumables and valuables are from approved catalog; item IDs require implementation mapping. All cash displayed in Dollars.

## Haven
| Archetype | Suggested encounter levels | Independent drops |
|---|---|---|
| Small drone | 1–5 | Scrap Metal 60%; Electronic Components 25%; Copper Wiring 10% |
| Security construct | 3–8 | Scrap Metal 70%; Electronic Components 35%; Power Cell 15%; Magitek Components 5% |
| Mechanical soldier | 6–12 | Electronic Components 60%; Magitek Components 30%; Power Cell 20%; Elemental Core 5% |
| Advanced military construct | 10–16 | Magitek Components 75%; Power Cell 40%; Elemental Core 20%; Military Processor 5% |
| Haven soldier | 5–15 | $5–20 50%; Bandages 15%; Medical Kit 10%; grenade 5%; appropriate military gear 3% |
| Hostile Haven warlock | 7–18 | Half ichor 50%; Full ichor 25%; Refined ichor 5%; appropriate warlock accessory 5% |

## Empire
| Archetype | Suggested encounter levels | Independent drops |
|---|---|---|
| Bandit / mercenary | 3–12 | $5–15 65%; Bandages 20%; Silver Trinket 10%; compatible ordinary gear 3% |
| Imperial soldier | 5–14 | $8–20 50%; Bandages 20%; Healing Draught 10%; Silver Trinket 10%; military/travel gear 4% |
| Imperial Chainer | 7–16 | $10–25 50%; Healing Draught 15%; Enchanted Crystal 8%; protective gear 5% |
| Battle mage / rogue mage | 6–18 | $10–25 50%; Lesser Mana Draught 30%; Greater Mana Draught 10%; Enchanted Crystal 15%; magical gear/rune 5% |
| Imperial commander | 10–18 | $25–50 100%; Gold Trinket 30%; Healing Draught 25%; appropriate equipment 15% |
| Wildlife | 3–10 | Animal Hide 65%; Animal Fang 25% (only where anatomically appropriate) |
| Magickal monster (not Mist) | 6–16 | Monster Claw 60%; Monster Carapace 35%; Enchanted Crystal 10% (anatomy override) |

## December 7 expanded loot families

Approved additional valuable types are listed in the item catalog. The following placement and probabilities are provisional alternatives to the older generic wildlife/monster rows, not additive universal rolls. Choose profiles and anatomical overrides per actual encounter; no loot for friendly creatures or phantoms, and no forced combat for Alex's kindred encounters. Each listed roll grants one unless authored otherwise. Raw Meat is a consumable (Alex only); never include in Sell All Valuables. Hunting yields and sale pricing remain open.

| Archetype | Suggested drops |
|---|---|
| Ordinary wildlife | Animal Hide 65%; Animal Bone 30%; Animal Fang 25% if appropriate; Antler 20% or Feather 50% if appropriate; edible quarry may yield Raw Meat |
| Venomous creature | Venom Sac 25%; ordinary anatomical drops as appropriate |
| Magickal beast | Monster Claw 60%; Monster Carapace 35%; Monster Eye 20%; Magickal Beast Heart 8%; Enchanted Crystal 10% |
| Drake or antlered magickal beast | Drake Scale 30% or Enchanted Antler 15%, respectively; override for named quest antlers and nonlethal encounters |
| Lesser elemental | Elemental Ash 70%; Elemental Essence 20% |
| Greater elemental | Elemental Ash 80%; Elemental Essence 50%; Elemental Heart 10% |
| Corporeal undead | Bone Fragments 70%; Soul Residue 15% |
| Spirit or wraith | Ectoplasm 65%; Soul Residue 30%; Necromantic Crystal 5% |
| Elite undead | Soul Residue 60%; Necromantic Crystal 25%; anatomical remains as appropriate |

Antique Coin, Silverware, Ornamental Weapon, Religious Figurine, Enchanted Jewelry and Rare Manuscript belong to authored ruin caches, bandit/smuggler stock and exploration rewards. No routine looting of friendly civilian or religious NPCs. Ornamental weapons and enchanted jewelry in this category are sell-only, not equippable.

## Eldritch and Precursor
| Archetype | Suggested encounter levels | Independent drops |
|---|---|---|
| Minor Mist horror | 5–12 | Shadow Residue 70%; Eldritch Fang 15%; Unreal Flesh 10% |
| Greater Mist horror | 10–18 | Shadow Residue 80% (1–2); Eldritch Fang 40%; Unreal Flesh 30%; Crystallized Ichor 10%; Impossible Fragment 3% |
| Elite horror | 14–20 | Unreal Flesh 100%; Eldritch Fang 70%; Crystallized Ichor 35%; Impossible Fragment 15% |
| Precursor sentinel | 15–20 | Ancient Alloy 70%; Precursor Circuitry 45%; Ancient Data Crystal 15%; Precursor Relic 5% |
| Heavy Precursor guardian | 17–20 | Ancient Alloy 100% (1–2); Precursor Circuitry 70%; Ancient Data Crystal 35%; Precursor Relic 15%; Intact Precursor Core 5% |

December 7 additions: greater or elite horrors may drop Unblinking Eye, Unreal Bone, Pulsating Mass, Impossible Geometry or Whispering Crystal where appropriate. Provisional encounter-specific bonus roll: 10% for a greater horror, 25% for an elite; choose one eligible item uniformly, exclude Impossible Geometry and Whispering Crystal from lesser/ordinary encounters. Do not award physical remains for a phantom. Recalculate expected values once final pools are assigned.

Horrors and constructs do not drop ordinary cash. Crystallized Ichor is a valuable, not consumable. Never change enemy allegiance to make a loot table accessible. No drops from friendly NPCs or non-hostile encounters.

## Boss and elite encounter rewards
One-time authored encounter completion rewards, not automatic body looting or mandatory gear progression. Preserve narrative outcomes. Planning references follow the boss tracker, not engine IDs; roster remains working-draft only. Named signature items and unique equipment cannot be farmed. No new mandatory bosses.
| Encounter | Guaranteed proposed reward |
|---|---|
| B01 Haven security construct | Elemental Core x1, Magitek Components x2; automatically award before transition |
| B02 Tulio | No physical loot; story progression only |
| B09 Gareth | Full ichor x2, Refined ichor x1, $40; supplies recovered after raid if appropriate to final resolution |
| B10 Bandit group | $50 and Silver Trinket x2 from recovered bandit supplies after encounter, if scene permits; no celebratory drop during Alex's distress |
| B07 Four-armed serpent | Eldritch Fang x2, Unreal Flesh x2, Crystallized Ichor x1 |
| B08 Father Emilio | $50 and Enchanted Crystal x1 from authored area cache only if compatible with final outcome; never strip personal possessions |
| B12 Warhawk | Military Processor x2, Elemental Core x2, Experimental Magitek Core x1 |
| B03 Rainoc at Kantsville | No ordinary loot; scripted loss |
| B04 Rainoc rematch | Proposed nearby recovery cache: Refined ichor x2 and Greater Mana Draught x2, only if pacing allows; no personal loot |
| B05 Alex | No ordinary loot; story resolution |
| B06 Yarth | No ordinary loot; ending |
| B11 Giant spider baby (optional) | Unreal Flesh x2, Eldritch Fang x2, Impossible Fragment x1 |
| B13 Remereux (optional) | Enchanted Crystal x2 and Architectural Drawing Set (Lv9), from tower supplies if included; Veraken keeps his bracelet |
| B14 Sir Goff (optional) | Ring of Protection (Lv7), Gold Trinket x2, from authorized encounter reward/cache if included |
| Other optional boss candidates | One authored compatible signature upgrade or equipment piece plus 1–3 appropriate valuables; choose during level design |

Boss reward prices and placement subject to pacing, route inventory and merchant access. Optional gear reward alternatives if already owned: ordinary resale value in Dollars, only for fixed optional rewards, not mandatory story items.

## Implementation and economy
- Ordinary enemies stay dead within an area/dungeon visit, including room revisits. Leaving the area and returning respawns ordinary enemies (author decision December 6). As an implementation interpretation, each newly spawned ordinary enemy can roll its normal loot again; saving/reloading within a visit does not reset enemies or claims. One-time boss/story rewards, unique equipment and collected exploration rewards remain protected. Areas made inaccessible by story cannot be revisited.
- Temporary summoned enemies, boss adds, disposable swarm drones and hallucinations grant no item/currency rewards by default. Preserve separate XP and Devour rules.
- Award loot automatically at qualifying defeat or encounter clear; present compact pickup summary using existing generic inventory icons; no required corpse search. Persist per-visit claim state and rolled results with checkpoint state; rollback rewards and claims together on retry. Rewards belong to the active route/lead inventory according to eventual inventory ownership rules, never transfer between isolated groups automatically.
- Current construct_drone maps to small drone only in actual campaign encounters. construct_drone_swarm, construct_gunner, street_thug, test_boss_foreman remain test fixtures unless explicitly promoted; don't change tests or add random rewards globally.
- Expected sale-only value per kill: small drone $3.05; security construct $6.90; mechanical soldier $13.50; advanced military construct $30.25; minor horror $14.25; greater horror $40.50; elite horror $85; Precursor sentinel $74; heavy guardian $164.50 (ranges use mean; excludes equipment, consumables and cash). These are budget probes, not encounter frequency guarantees.
- Use authored rewards/merchant stock to guarantee reasonable main-route progression. Avoid mandatory grinding, guaranteed top-tier gear on every enemy, and excess late-game rewards after last merchant. Review expected net income against approved price bands once encounter counts are known. Ordinary gear drop pools, rarity tiers, exact enemy levels and final item IDs remain open.
