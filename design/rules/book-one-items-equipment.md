# Book One item and equipment design — approved baseline

Approved by the author in the December 2026 item-design discussion. Book One equipment content covers levels 1–20 and the three playable leads Evan, Alex and Sophetia. These decisions supersede the older provisional three-slot equipment layout. Numbers below are approved initial playtest targets, subject to balance tuning. This document is design, not runtime implementation.

**December 8 author review: item-design pass complete for now.** The reviewed v2 catalog includes the five alcohol varieties below and the separate [quest-item roster](book-one-quest-items.md). No further item expansion needed at this stage; preserve conditional quest entries as conditional. Runtime implementation, art, per-location distribution and playtest tuning remain separate tasks.

## Equipment layout and restrictions
- A permanent, unsellable, non-discardable personal weapon/focus is displayed above its upgrade slot; it does not occupy an ordinary equipment slot.
- Six configurable slots: one signature upgrade, Body, Hands, Feet, Accessory 1, Accessory 2. No helmet slot.
- Exactly one signature upgrade equipped at a time. Collected upgrades remain available; swapping outside combat never destroys a previous upgrade.
- Evan: sketchpad / drawing materials. Alex: skateboard / stickers and glued Imperial parchment prints. Sophetia: Sun Ring / runes.
- Author revision 2026-12-07: Book One equipment must benefit currently story-available Arts or general attributes; reserve dedicated Sketch and temporal Art equipment effects for Book Two, even though the powers debut late in Book One. Do not alter story grants. Optional Arts are not granted by equipment. All replacement bonus numbers below are proposed initial playtest targets.
- Upgrades never grant unlearned Arts or bypass story power unlocks. Obtain through merchants, quests, exploration, and optional bosses.
- Book Two extends this pattern to other characters, including Tulio's sword and Rose's gun; their upgrade catalogs are out of scope for Book One.
- Equipment eligibility is per item and per character, not merely class/slot. Gretta cannot equip hoodies; Alex cannot equip gauntlets. Other specific compatibility lists remain open.
- One generic inventory icon per recognizable item type; all stickers share a sprite, all runes share a sprite, drawing materials may share one or use separate pencil/charcoal icons. Icons indicate type; names, descriptions and stats identify variants. No unique art per sticker or equipment-driven character costume animation sets.

## Evan — drawing materials
| Level | Name | Bonus |
|---|---|---|
| 1 | Ordinary Pencil Set | None |
| 3 | Drafting Pencils | Dexterity +3; shadow Art casting time -10% |
| 5 | Artist's Charcoal | Base Attack +4; shadow Art damage +10% |
| 7 | Professional Graphite Set | Resilience +4; shadow Art Sanity cost -10% |
| 9 | Architectural Drawing Set | Vigor +4; incoming damage -10% while Precognition is active |
| 11 | Silverpoint Drawing Set | Base Attack +8; projectile damage +15% |
| 13 | Enchanted Charcoal | Strength +6; heavy shadow Art damage +15% |
| 15 | Master Illustrator's Set | Resilience +6; shadow Art cooldowns -15% |
| 17 | Precursor Graphite | Shadow Art damage +25%; shadow Art Sanity cost +10% |
| 20 | Impossible Pigment | Base Attack +12; shadow Art damage +25% while Lucid |

## Alex — stickers and Imperial parchment prints

The first two designs are Haven stickers. Most subsequent decorations are Imperial parchment woodcuts, emblems or prints Alex glues onto the board. Reuse the generic decoration icon with a parchment variant if needed. The revised names below are proposed working names; keep stable item IDs if already registered. Obtain designs through appropriate merchants, exploration, quests or Alex's own handiwork rather than assuming Imperial skate shops exist.
| Level | Name | Bonus |
|---|---|---|
| 1 | Scuffed Brand Sticker | None |
| 3 | No Brakes | Agility +3; move speed +3% |
| 5 | The Jester's Crown | Strength +3; basic attack damage +10% |
| 7 | The Highwayman's Mark | Dexterity +4; dash distance +10% |
| 9 | The Wolf's Jaw | Devour healing +25% relative to normal amount |
| 11 | The Unbound Road | Agility +4; dash cooldown -15% |
| 13 | The Wild Hunt | Strength +5; Agility +5; natural Sanity regen -10% |
| 15 | The Merry Fool | Max HP +15%; health-restoring consumable effectiveness +15% |
| 17 | The Hungry Wolf | Shadow Art damage +15%; additional 10% bonus below 40 Sanity |
| 20 | The World Unmade | Eldritch damage +20%; shadow Art cooldowns -15%; shadow Sanity cost +20% |

## Sophetia — runes
| Level | Name | Bonus |
|---|---|---|
| 1 | Rune of Illumination | None |
| 3 | Rune of Focus | Resilience +3; max Mana +10 |
| 5 | Rune of Radiance | Offensive light spell damage +10% |
| 7 | Rune of Economy | Mana cost -10% |
| 9 | Rune of Reflection | Mirror Ward duration +20%; reflected projectile damage +15% |
| 11 | Rune of Refraction | Area-of-effect spell damage +15% |
| 13 | Rune of Preservation | Max HP +10%; defensive ward duration +25% |
| 15 | Rune of the Zenith | Resilience +7; natural Mana regen +20% |
| 17 | Rune of the Eclipse | Apocrypha Art damage +25%; their Mana cost +10% |
| 20 | Rune of the First Light | Spell damage +20%; offensive spell cooldowns -15%; natural Mana regen -15% |

## Book Two reserve (not Book One stock)

Retain the earlier dedicated Sketch modifiers for future Book Two equipment design: Sketch casting speed, damage, Sanity cost, Ward/Snare duration, cooldowns and construct durability. Retain the former Out of Time temporal cooldown bonus and Broken Watch temporal cooldown bonus as Book Two candidates. Modern Haven sticker slogans (Eat the Rich, Bad Influence, Bite Back, Out of Time, Stay Feral, World's Okayest Disaster, Hungry Like the Wolf, The World Is a Lie) remain candidates for Haven stock in future books; do not add duplicate Book One gear records. The Book One replacements above are design-only and require validation against combat modifier hooks and acquisition timing.

## Related approved consumable and currency decisions
- Currency displayed as Dollars ($), replacing Marks without changing existing numeric prices. Preserve old level/save compatibility during migration.
- Inventory stacking, two quick-use consumable slots configurable outside combat, brief vulnerable use animation, short shared cooldown. Pause temporary buffs during dialogue, cinematics and menus. Same buff does not stack; different buffs may coexist.
- Bandages: 20% max HP over 5s, damage interrupts. Medical kits and healing draughts: 40% max HP immediately. Regeneration draughts: 60% max HP over 15s, not interrupted by damage.
- Half ichor vial: 25 Sanity, $12. Full vial: 50 Sanity, $20. Refined ichor: 75 Sanity. Ichor stabilizer: increased natural Sanity regen for 30s (magnitude open).
- Lesser/greater Mana draught: 25%/50% max Mana. Clarity elixir: -25% Mana expenditure for 30s.
- Coffee: stamina regen or reduced dash recovery (choose once movement mechanics finalized; no new stamina system implied). Energy drink: +15% movement speed, duration open. Snack: 10% max HP. Prepared meal: +15% max HP for 5 minutes of active gameplay.
- Raw Meat: hunting consumable, not Sell All Valuables stock. Author direction December 7: introduce Alex's involuntary raw-meat craving and disgust at cooked meat at Alainne (A Hunter's Instinct). After that beat, Alex cannot eat cooked meat or meat-based meals; ordinary non-meat foods remain usable. Evan and Sophetia cannot consume raw meat. Proposed initial Raw Meat healing: 15% max HP for Alex only. No cooking or survival system required; exact hunting quantities, sale price and timing remain open. No darkness/illumination consumables: Sophetia can produce light and the boys have unnatural darksight; darkness is atmospheric.
- Antidote removes poison; burn salve removes burning; coagulant removes bleeding; purification draught removes conventional magical debuffs, not Breakdown.
- Strength elixir: +20% physical damage; warding elixir: -20% incoming damage; arcane elixir: +20% magical damage; swiftness elixir: +20% move speed. Each lasts 30s.
- Resistance tinctures (author-approved category and naming, 2026-12-07): Elemental Resistance Tincture reduces incoming conventional elemental damage; Antitoxin Tincture provides resistance to poisoning without curing an existing poison; Ironheart Tincture reduces incoming knockback and the duration of movement-impairing statuses. Proposed initial playtest values: 30s each; elemental damage -25%, chance of new Poisoned application -50% relative, knockback and movement-impairing duration -30%. Values, stacking/caps, status application hook and exact prices remain provisional. No immunity to Chain/Bound, Breakdown, or eldritch conditions. Use the shared consumable cooldown and status lifecycle; available to all three leads, primarily from Imperial alchemists. Distinct effects can coexist; identical effects do not stack.
- Grenades restricted to fragmentation, smoke, and Aether. Fragmentation deals physical area damage, smoke disrupts enemy targeting; magical area damage is the proposed Aether effect, not yet approved in detail.
- Alcohol for Alex: five author-approved consumable types — Beer, Wine, Whiskey, Vodka and Moonshine — replacing the generic Alcohol entry. All use the existing Intoxicated → Hangover lifecycle (see [status effects](book-one-status-effects.md)): temporary increased natural Sanity regeneration and reduced hallucinations, impaired combat effectiveness, then rebound. Different alcohol items do not stack. Proposed in-game intensity order is Beer (mild), Wine (moderate), Whiskey (strong), Vodka (very strong), Moonshine (extreme); stronger types are not straight upgrades. Per-item regeneration, hallucination suppression, impairment, intoxication duration and hangover severity/duration remain provisional; retain the existing generic status baseline until explicitly tuned. No new addiction/withdrawal meter.
- Haven pharmaceutical/technological and Imperial herbal/alchemical counterparts may fulfill similar roles. Haven starter scope: bandages, medical kits, full/half ichor, coffee, energy drinks, snacks, meals, alcohol.

## Implementation notes
The existing gear schema handles attribute, attack and armor bonuses and per-character eligibility; specialized modifiers, upgrade slot UI and persistence, consumable effects, stack counts and currency migration need implementation/verification. Define modifier categories (e.g. heavy shadow, projectile, ward, AoE), stacking and caps consistently with the combat rules. No new mechanics or art were implemented by this design commit. Acquisition placement, prices beyond established ichor prices, rarity and ordinary gear catalog remain open.

## Body equipment — approved December 6, 2026
20 items; all values are approved initial playtest targets. Eligibility is explicit; only the two named shared pieces are shared in this catalog.

| Level | Item | Eligible | Bonuses | Generic icon type |
|---|---|---|---|---|
| 1 | Casual Clothing | Evan, Alex | Armor +2 | ordinary shirt |
| 6 | Reinforced Hoodie | Evan, Alex | Armor +6; Vigor +2 | hoodie |
| 3 | Athletic Jacket | Evan | Armor +4; Strength +2 | athletic jacket |
| 5 | Elysian Field Jacket | Evan | Armor +6; Vigor +3 | field jacket |
| 8 | Traveler's Coat | Evan | Armor +9; Resilience +3 | coat |
| 12 | Warded Coat | Evan | Armor +12; Resilience +5 | coat |
| 16 | Guardian's Coat | Evan | Armor +18; Vigor +6; movement speed -3% | coat |
| 20 | Architect's Mantle | Evan | Armor +16; Resilience +8; shadow Art Sanity cost -10% | enchanted mantle |
| 3 | Skater Hoodie | Alex | Armor +3; Agility +3 | hoodie |
| 5 | Street Jacket | Alex | Armor +5; Dexterity +3 | athletic jacket |
| 8 | Runner's Hoodie | Alex | Armor +6; dash cooldown -10% | hoodie |
| 12 | Reaper's Jacket | Alex | Armor +9; Strength +5 | coat |
| 16 | Shadowwoven Hoodie | Alex | Armor +12; shadow Art damage +10% | hoodie |
| 20 | Wolf's Mantle | Alex | Armor +14; Agility +7; damage dealt +10% while below 40 Sanity | enchanted mantle |
| 1 | Bright Mage Robes | Sophetia | Armor +2; Resilience +2 | mage robes |
| 4 | Enchanter's Robes | Sophetia | Armor +4; max Mana +10 | mage robes |
| 7 | Warded Vestments | Sophetia | Armor +7; Resilience +4 | mage robes |
| 11 | Radiant Vestments | Sophetia | Armor +9; light spell damage +10% | mage robes |
| 15 | Archmage's Robes | Sophetia | Armor +12; Mana cost -10% | mage robes |
| 20 | Vestments of the Dawn | Sophetia | Armor +15; Resilience +8; warding Art cooldowns -15% | mage robes |

Approved art direction: seven reusable inventory-only icon types (ordinary shirt, hoodie, athletic jacket, field jacket, coat, mage robes, enchanted mantle). Individual icon assignments above are implementation suggestions, not additional art requirements. Equipped body gear does not change character sprites. No new sprites or runtime item definitions were created in recording this approval.

## Hand equipment — approved December 6, 2026
15 items; bonuses are approved initial playtest targets. Alex cannot equip heavy gauntlets or cumbersome armor.

| Level | Item | Eligible | Bonuses | Generic icon type |
|---|---|---|---|---|
| 1 | Fingerless Gloves | Evan, Alex | Armor +1; Dexterity +1 | fingerless gloves |
| 5 | Reinforced Gloves | Evan, Alex | Armor +3; Strength +3 | reinforced gloves |
| 10 | Enchanted Gloves | Evan, Alex, Sophetia | Armor +4; Resilience +4 | ceremonial mage gloves |
| 3 | Training Wraps | Evan | Strength +3 | hand wraps |
| 7 | Artist's Gloves | Evan | Dexterity +4; shadow Art casting time -10% | fingerless gloves |
| 13 | Warded Bracers | Evan | Armor +6; Resilience +5 | bracers |
| 19 | Architect's Gloves | Evan | Strength +6; Resilience +6; incoming damage -10% while Lucid | reinforced gloves |
| 3 | Skater Gloves | Alex | Agility +3 | fingerless gloves |
| 7 | Brawler's Wraps | Alex | Strength +4; basic attack damage +10% | hand wraps |
| 13 | Reaper's Gloves | Alex | Agility +6; attack speed +5% | fingerless gloves |
| 19 | Wolfskin Wraps | Alex | Strength +6; Dexterity +6; Shadow Claw damage +20% | hand wraps |
| 3 | Silk Gloves | Sophetia | Resilience +3 | ceremonial mage gloves |
| 7 | Ritual Gloves | Sophetia | max Mana +15; Mana cost -5% | ceremonial mage gloves |
| 13 | Spellweaver's Gloves | Sophetia | spell damage +10%; casting time -10% | ceremonial mage gloves |
| 19 | Gloves of the Radiant Hand | Sophetia | Resilience +8; light spell damage +15% | ceremonial mage gloves |

Approved art direction: five reusable inventory-only icons (fingerless gloves, hand wraps, reinforced gloves, bracers, ceremonial mage gloves). Individual icon assignments are suggested implementation mappings. No character sprite changes. These are design definitions, not implemented runtime items.

## Footwear — approved December 6, 2026
15 items; bonuses are approved initial playtest targets.

| Level | Item | Eligible | Bonuses | Generic icon type |
|---|---|---|---|---|
| 1 | Ordinary Sneakers | Evan, Alex | Armor +1; Agility +1 | sneakers |
| 5 | Athletic Sneakers | Evan, Alex | Agility +3; movement speed +2% | sneakers |
| 10 | Enchanted Footwear | Evan, Alex, Sophetia | Armor +3; Dexterity +4 | leather boots |
| 3 | Training Shoes | Evan | Vigor +3 | sneakers |
| 7 | Elysian Field Boots | Evan | Armor +5; Vigor +3 | military boots |
| 13 | Guardian's Boots | Evan | Armor +7; incoming knockback -25% | military boots |
| 19 | Architect's Boots | Evan | Armor +8; Resilience +6; movement-impairing status duration -30% | leather boots |
| 3 | Skate Shoes | Alex | Agility +3; dash distance +5% | skate shoes |
| 7 | Lightweight Sneakers | Alex | Agility +4; movement speed +4% | sneakers |
| 13 | Reaper's Sneakers | Alex | Dexterity +6; dash cooldown -15% | sneakers |
| 19 | Wolf's Treads | Alex | Agility +6; Dexterity +6; dash distance +15%; movement speed +5% | skate shoes |
| 1 | Leather Slippers | Sophetia | Armor +1; Resilience +1 | mage slippers |
| 5 | Pilgrim's Boots | Sophetia | Armor +3; Vigor +3 | leather boots |
| 11 | Enchanted Slippers | Sophetia | Resilience +5; natural Mana regen +10% | mage slippers |
| 19 | Dawnwalker's Boots | Sophetia | Armor +5; Dexterity +6; dash invulnerability duration +15%; Mana cost -5% | leather boots |

Approved art direction: five generic inventory-only sprites (sneakers, skate shoes, military boots, leather boots, mage slippers). Individual icon mappings are implementation suggestions. No character sprite changes. Respect existing movement speed, dash cooldown and invulnerability caps; revisit caps if equipment bonuses become redundant during playtesting. Design only; no runtime item definitions or sprites created.

## Accessories — approved December 6, 2026
25 items. Two accessory slots; equip different accessories, not two copies of the same accessory. Different accessories with similar effects can stack subject to statistical caps and balance. All numbers are initial playtest targets.

| Level | Item | Eligible | Bonuses | Generic icon type |
|---|---|---|---|---|
| 1 | Copper Ring | All three leads | Strength +2 | ring |
| 1 | Silver Necklace | All three leads | Resilience +2 | necklace |
| 3 | Leather Wristband | All three leads | Vigor +3 | wristband |
| 4 | Athletic Wristband | All three leads | Agility +3 | wristband |
| 5 | Quartz Pendant | All three leads | Dexterity +4 | gemstone |
| 7 | Ring of Protection | All three leads | Armor +6 | ring |
| 9 | Vitality Amulet | All three leads | max HP +15% | talisman |
| 11 | Magitek Shielding Bracelet | All three leads | incoming magical damage -15% | bracelet |
| 13 | Ring of Swiftness | All three leads | movement speed +5%; dash cooldown -10% | ring |
| 15 | Amulet of Fortitude | All three leads | Vigor +7; incoming physical damage -10% | talisman |
| 18 | Precursor Combat Processor | All three leads | all Art cooldowns -10% | magitek device |
| 20 | Impossible Jewel | All three leads | all five primary attributes +4 | gemstone |
| 5 | Neural Stabilizer | Evan, Alex | natural Sanity regen +15% | magitek device |
| 8 | Crimson Pendant | Evan, Alex | ichor effectiveness +20% | necklace |
| 11 | Eldritch Ring | Evan, Alex | eldritch damage +15%; Sanity cost +10% | ring |
| 14 | Cognitive Regulator | Evan, Alex | external Sanity loss -20% | magitek device |
| 18 | Fragment of the Beyond | Evan, Alex | damage dealt +20% below 40 Sanity; natural Sanity regen -20% | gemstone |
| 8 | Artist's Pendant | Evan | shadow Art damage +10%; shadow Art Sanity cost -5% | necklace |
| 16 | Guardian's Sigil | Evan | Vigor +5; Resilience +5; incoming damage -10% while Lucid | talisman |
| 8 | Wolf Fang Necklace | Alex | Devour healing +30% relative to normal amount | fang necklace |
| 16 | Wayfarer's Charm | Alex | dash cooldown -15%; movement speed +5% | talisman |
| 3 | Apprentice's Amulet | Sophetia | max Mana +15 | talisman |
| 7 | Sapphire Ring | Sophetia | natural Mana regen +20% | ring |
| 12 | Prism Pendant | Sophetia | offensive light spell damage +15% | gemstone |
| 18 | Archmage's Seal | Sophetia | Resilience +8; Mana cost -15% | talisman |

Approved art direction: nine reusable inventory-only sprites (ring, necklace, wristband, bracelet, gemstone, magitek device, talisman, fang necklace, wristwatch). Individual mappings are implementation suggestions. No character art changes. This completes 105 approved Book One equipment definitions in design; runtime implementation and art generation remain pending.

## Miscellaneous loot and valuables — approved December 6, expanded December 7, 2026
52 stackable items, no weight limit, level requirement or character restriction. No direct combat function; sell to appropriate merchants at listed standard sale prices. Provide Sell All Valuables (never sell gear, consumables or quest items through that action). No full crafting system in Book One. Enemies drop thematically appropriate materials rather than universal cash; bandits may carry cash and stolen jewelry.

| Origin | Item | Standard local-currency sale price (provisional for new items) | Generic icon type |
|---|---|---:|---|
| Haven | Scrap Metal | 2 | scrap metal |
| Haven | Electronic Components | 5 | circuitry |
| Haven | Copper Wiring | 6 | wiring |
| Haven | Magitek Components | 15 | circuitry |
| Haven | Power Cell | 20 | power cell |
| Haven | Elemental Core | 40 | mechanical core |
| Haven | Military Processor | 60 | circuitry |
| Haven | Experimental Magitek Core | 100 | mechanical core |
| Empire | Animal Hide | 4 | hide |
| Empire | Animal Fang | 6 | fang |
| Empire | Monster Claw | 12 | claw |
| Empire | Monster Carapace | 18 | carapace |
| Empire | Silver Trinket | 20 | jewelry |
| Empire | Gold Trinket | 40 | jewelry |
| Empire | Uncut Gemstone | 50 | crystal |
| Empire | Enchanted Crystal | 75 | crystal |
| Eldritch | Shadow Residue | 10 | crystal |
| Eldritch | Eldritch Fang | 25 | fang |
| Eldritch | Unreal Flesh | 35 | hide |
| Eldritch | Crystallized Ichor | 50 | crystal |
| Eldritch | Impossible Fragment | 100 | ancient relic |
| Precursor | Ancient Alloy | 35 | scrap metal |
| Precursor | Precursor Circuitry | 60 | circuitry |
| Precursor | Ancient Data Crystal | 100 | crystal |
| Precursor | Precursor Relic | 150 | ancient relic |
| Precursor | Intact Precursor Core | 250 | mechanical core |
| Empire wildlife | Animal Bone | 3 | bone |
| Empire wildlife | Antler | 8 | antler |
| Empire wildlife | Feather | 3 | feather |
| Empire wildlife | Venom Sac | 12 | sac |
| Empire wildlife | Magickal Beast Heart | 35 | organ |
| Empire wildlife | Drake Scale | 40 | carapace |
| Empire wildlife | Enchanted Antler | 50 | antler |
| Empire wildlife | Monster Eye | 20 | eye |
| Empire elemental | Elemental Ash | 6 | ash |
| Empire elemental | Elemental Essence | 20 | crystal |
| Empire elemental | Elemental Heart | 65 | crystal |
| Empire undead | Bone Fragments | 4 | bone |
| Empire undead | Ectoplasm | 15 | residue |
| Empire undead | Soul Residue | 30 | residue |
| Empire undead | Necromantic Crystal | 65 | crystal |
| Empire treasure | Antique Coin | 10 | coin |
| Empire treasure | Silverware | 25 | silverware |
| Empire treasure | Ornamental Weapon | 45 | weapon |
| Empire treasure | Religious Figurine | 30 | figurine |
| Empire treasure | Enchanted Jewelry | 85 | jewelry |
| Empire treasure | Rare Manuscript | 100 | book |
| Eldritch | Unblinking Eye | 45 | eye |
| Eldritch | Unreal Bone | 40 | bone |
| Eldritch | Pulsating Mass | 45 | organ |
| Eldritch | Impossible Geometry | 125 | ancient relic |
| Eldritch | Whispering Crystal | 90 | crystal |

December 7 expansion: all 26 new valuable types approved; new prices, icon mappings, and drop probabilities are provisional playtest targets. Use appropriate local currency (Haven dollars, Imperial crowns; exchange and cross-region valuation not decided). Reuse icon families where recognizable; new icon families are candidates, not per-item art requirements. Wildlife drops are anatomical, elemental drops are affinity-independent item definitions (optional palette variants), and mundane treasures come from authored caches or appropriate opponents. Ordinary antlers and locket-like treasures are distinct from protected quest objects. Raw Meat is a consumable, not a valuable. No automatic drops from friendly creatures, summoned adds, or hallucinations.

Eldritch flavor: Unblinking Eye continues watching after separation; Unreal Bone changes apparent dimensions with viewing angle; Pulsating Mass refuses to die; Impossible Geometry has contradictory shape; Whispering Crystal emits distant conversation-like sounds. No new combat effects.

Crystallized Ichor is not consumable. Eldritch valuables become more frequent as the Mist spreads; Precursor valuables concentrate late in Book One. Original approved art direction: approximately 12 reusable icons (scrap metal, circuitry, wiring, power cell, mechanical core, hide, fang, claw, carapace, jewelry, crystal, ancient relic), with palette variants for origin when useful. Ichor remains red. Individual icon assignments above are suggested mappings. Prices are initial playtest targets. No runtime items, merchant selling, drops or artwork implemented by this commit.

## Merchants, pricing and resale — approved December 6, 2026
Merchant inventories are fixed, profession-appropriate, region- and story-dependent, not dynamically scaled by player level. Common consumables have unlimited stock; rare consumables and equipment may have limited stock. Purchased equipment does not automatically replenish. Show stats, level requirements and character compatibility before purchase.

### Haven merchant types
- Convenience stores: snacks, meals, coffee, energy drinks, alcohol, bandages, inexpensive personal accessories.
- Pharmacies: medical kits, status remedies and pharmaceutical consumables.
- Ichor dealers: half/full vials, occasional refined ichor.
- Clothing stores: civilian clothing, hoodies, jackets, gloves, footwear.
- Skate shops: stickers, skate shoes, lightweight clothing, mobility accessories.
- Art supply stores: pencils, charcoal, drawing supplies and specialized artistic equipment.
- Magitek suppliers: technological accessories, grenades, specialized gear; buy mechanical salvage.
- Surplus stores: military clothing, reinforced equipment, field boots, protective accessories.

### Imperial merchant types
- General merchants: food, bandages, ordinary clothing, inexpensive jewelry and basic supplies.
- Alchemists: healing and Mana draughts, status remedies, combat enhancements.
- Blacksmiths: reinforced clothing, armor, protective gloves and durable footwear.
- Enchanters: enchanted equipment, magical accessories, runes, occasional enchanted drawing materials.
- Jewelers: rings, necklaces, gemstones and magical accessories.
- Tavernkeepers: meals, alcohol, inexpensive food; optional rumors and quest opportunities.
- Curiosity dealers: unusual artifacts and rare accessories; buy eldritch and Precursor valuables.

### Equipment purchase price bands
Levels 1–5: $15–60; 6–10: $60–150; 11–15: $150–350; 16–20: $350–800. Signature upgrades follow similar bands, but particularly powerful ones should often be exploration, quest or optional boss rewards. Exact per-item prices and placements remain open.

### Consumable purchase prices
| Item | Price ($) |
|---|---:|
| Bandages | 5 |
| Medical kit / healing draught | 25 |
| Regeneration draught | 40 |
| Half ichor vial | 12 |
| Full ichor vial | 20 |
| Refined ichor | 45 |
| Ichor stabilizer | 30 |
| Lesser Mana draught | 15 |
| Greater Mana draught | 30 |
| Clarity elixir | 35 |
| Coffee | 3 |
| Energy drink | 5 |
| Snack | 4 |
| Prepared meal | 12 |
| Ordinary status remedies | 10 |
| Purification draught | 25 |
| Combat enhancement elixirs | 30 |
| Resistance tinctures (provisional price; local currency per region) | 30 |
| Fragmentation grenade | 20 |
| Smoke grenade | 15 |
| Aether grenade | 35 |
| Beer | TBD |
| Wine | TBD |
| Whiskey | TBD |
| Vodka | TBD |
| Moonshine | TBD |

The prior generic alcohol price range was 5–15; individual drink prices and regional availability remain open.

### Resale and economic balance
Merchants buy unwanted equipment and consumables for 50% of original purchase price; valuables use their approved listed sale prices. Buyback at the amount the merchant paid. Quest objects and permanent personal equipment are unsellable. Main-story players should afford a reasonable loadout and necessary consumables without grinding; exploration, optional quests and combat reward build experimentation. Reuse existing merchant NPC art and generic inventory icons; no new merchant art merely for profession unless a significant named character warrants it.

Book One item design is sufficient as an approved baseline. Detailed enemy loot tables/drop probabilities, shop stock per location, actual equipment prices, conditional quest-item mappings, numerical tuning and runtime implementation are not finalized by this design approval.
