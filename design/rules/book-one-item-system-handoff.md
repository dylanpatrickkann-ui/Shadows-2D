# Claude implementation handoff — Book One item system

Author-approved item/equipment/merchant baseline, December 6, 2026. The enemy loot document is the proposed initial tuning baseline, not final-cut approval of any enemy or boss. This handoff is an implementation brief, not a request to redesign the game.

**December 8 author review:** item-design pass checked off after review of the v2 workbook. Include all five alcohol varieties in place of generic Alcohol; item artwork, tuning and runtime implementation are not yet complete.

## Read first
1. [Book One item and equipment design](book-one-items-equipment.md) — authoritative approved catalog: 30 signature upgrades, 20 body, 15 hands, 15 feet, 25 accessories (105 equipment total), 52 valuables, consumables, merchant classes and pricing.
2. [Enemy loot design](book-one-enemy-loot.md) — original family profiles plus December 7 expanded wildlife, elemental, undead and eldritch profiles, conditional boss rewards, drop semantics, economy and anti-farming rules.
3. [Menu](menu.md), [Stats](stats.md), [Combat](combat.md), [Book One combat integration](book-one-combat-integration.md), [Content format](content-format.md), [Mechanics v4](spec/shadows2d_mechanics_v4.md), and [Asset loading](asset-loading.md).
4. [Campaign roadmap](../book_one_campaign_roadmap.md), [Boss tracker](../book_one_boss_tracker.md), and actual content, schema, registry, engine and tests on main. Inspect existing code rather than assuming design docs describe runtime behavior.

The approved item design supersedes the old provisional three-slot layout and old displayed Marks currency. Do not extend the Book One playable roster or cap: Evan, Alex and Sophetia; levels 1–20. Other character equipment catalogs are later-book scope. Do not create additional story encounters, rewrite narrative dialogue, or change combat balancing merely to implement this system.

## Quest system dependency (December 8)
The author approved the quest framework and temporary key-item cleanup. See [Book One quest system and key-item roster](book-one-quest-items.md) for the audited roster, quest ownership, guaranteed acquisition, turn-ins, completion cleanup, preserved collectibles and conditional entries. Include its quest state and cleanup contracts in the implementation; do not create conditional records before their quest briefs bind them. Artwork remains deferred.

## Discovery rewards (December 8)
The author approved the [exploration framework](book-one-exploration-rewards.md). The [discovery placement roster](book-one-discovery-placement.md) supplies provisional item bundles, shortcut/lore effects, activation conditions and guardrails for all fifteen hubs and later acts. Reuse the item registry and quest reward transactions; do not implement placeholder room IDs or duplicate existing quest/boss payouts. Start with a built Haven cache/shortcut/lore point and carry the same primitives into hub production. No new item definitions are needed solely for discoveries.

## Economy and progression (December 8)
Use [Book One economy and progression balancing](book-one-economy-progression.md) as the provisional playtest budget for XP, equipment valuations, regional funding, candidate stock, alcohol prices, and optional payouts. Preserve existing approved stat/resource/quest rules, route isolation, canonical ichor loss, and current level cap. Actual per-encounter XP and shop inventories require authored content and verification; do not implement the regional budgets as automatic stipends or forced level grants. The newer story outlines override older conflicting boss loot suggestions.

## Implementation order
### 1. Item schema, registry, data, migration
- Establish stable IDs, names, item kind, prices, level requirements, eligibility, icon keys, descriptions, and typed effects. Implement all 105 gear and 52 valuable records from the current approved catalog, and all defined consumables. Apply the December 7 gear revisions (no dedicated Sketch or temporal equipment bonuses in Book One; Imperial parchment board decorations), resistance tinctures and Alex's raw/cooked-meat restrictions. New bonus values, sale prices and loot probabilities are provisional. No illumination consumables. Keep existing key items, collectibles and test fixtures working.
- Preserve current full/half ichor IDs (resolve legacy ichor_half alias if used), existing item grants/takes, conditions, merchant transactions and old save compatibility. No duplicated items through aliases.
- Display Dollars/$ throughout menus, shops, HUD, rewards and appropriate dialogue. Existing numeric prices/balances unchanged. Legacy fields such as marks, price_marks, add_marks and marks conditions may be compatibility aliases; don't blindly rename every field and break content. If changing stored schema, migration must be idempotent.
- Stack counts for stackable items, quantity-aware add/take/use/sell. Gear instances or count accounting must prevent one owned item being equipped by multiple characters simultaneously. Preserve existing route isolation and character persistence; do not move supplies/cash between separated parties without authored rules. Resolve ambiguous inventory ownership explicitly, not by introducing free item transfers.
- Update validation/schema generator/registry and regenerate the content pack with examples as needed. Test content references and legacy fixtures.

### 2. Equipment and UI
- Fixed, non-removable personal item displayed above upgrade slot: Evan sketchpad, Alex skateboard, Sophetia Sun Ring. Six configurable slots: signature upgrade, Body, Hands, Feet, Accessory 1, Accessory 2.
- Implement starter upgrades and appropriate starter gear; protect personal items, allow reversible upgrade swaps outside combat, enforce levels and explicit eligible character IDs at transaction/equip boundaries, not UI only. Two different accessories; no duplicate accessory ID on the same character.
- Keep signature items and Arts distinct; equipment never grants an unlearned Art, bypasses an Awakening/story lock, or consumes a level-up choice. Keep Sun Ring foundation Art.
- Implement reusable modifier evaluation for approved flat and percentage bonuses, resource costs/regen, damage tags, casting/cooldowns, dash/movement, wards, constructs, Devour, low-Sanity/Lucid conditions, consumable potency and status/knockback modifiers. Apply correct units and caps; avoid double-applying stats or modifiers. Preserve fractional precision internally. Don't silently substitute a different bonus when an effect needs a new hook.
- Preview stat deltas, item descriptions, levels, eligibility, equipped items and icon types; support keyboard/controller and existing menu conventions. No character sprite changes. Rarity UI/catalog assignments remain open; don't invent randomized affixes or impose unapproved tier effects.

### 3. Consumables
- Implement approved restoration, interruption, buffs, status cures, quick-use slots and shared cooldown. Consumption only after valid activation, with short vulnerable animation; no resource duplication or use of unusable items. Pause active-play timers during menus/dialogue/cinematics; respect combat/time-freeze rules.
- Implement only fragmentation, smoke and Aether grenade types. Aether's exact effect remains open (magical area damage proposal). No grenade expansion. Alex alcohol variants: Beer, Wine, Whiskey, Vodka, Moonshine; shared non-stacking Intoxicated → Hangover lifecycle. Temporary relief, impairment and rebound; variant-specific strengths, durations and prices remain open. Do not add a sixth generic Alcohol stock item; preserve compatibility for any existing legacy records. No withdrawal/addiction meter.
- Explicitly label unresolved durations/magnitudes, coffee behavior, grenade details and modifier stacking policy; choose clearly marked prototype defaults where needed for testing, document them and don't imply author approval. Preserve existing HP/Sanity/Mana rules and resource caps. Healing status cures should affect supported statuses only.
- Do not introduce a separate stamina system simply for coffee.

### 4. Shop and valuables
- Data-driven fixed shop stock, regional/story gating, unlimited ordinary consumables, finite rare stock/equipment, persistent purchases. Display eligibility and level requirements without automatically equipping purchases.
- Use approved consumable prices, approved valuables sale prices and equipment price bands; individual equipment prices/stock placements can be provisional authored data. 50% gear/consumable resale, buyback at paid sale price, Sell All Valuables excludes everything else. Quest/personal items protected. Avoid selling an equipped or active quick-slot item without a clear safe handling path.
- Add representative test shops and integrate existing real shops where appropriate. No unapproved new NPCs/levels. No full crafting system.

### 5. Enemy rewards
- Implement reusable data-driven independent loot rolls and explicit encounter overrides using the loot design. Each percentage is independent; cash ranges inclusive; one unit unless specified. Gear pools use authored enemy difficulty and compatible equipment, not player level. No roll if no eligible gear.
- Auto-award eligible loot with compact notification. Persist claim state and results within an area visit, including room revisits/save; ordinary enemies respawn only after leaving and returning to the area, and fresh ordinary spawns may roll normal loot again. Preserve permanent boss/story/unique reward claims. Checkpoint retries roll back awards and claim state together. See book-one-checkpoints-rest-and-defeat.md for the superseding respawn rules. No double awards, no loot from temporary summons/adds/hallucinations. XP/Devour eligibility remain separate. No default reward changes to non-canon test enemies.
- Map existing real campaign enemies only; other profiles are templates for future enemy content. Boss rewards are one-time encounter-resolution or authored cache grants, not guaranteed physical drops from narrative opponents. Keep all story gates, faction rules, scripted losses and cutscene timing intact. Do not add bosses based on tracker drafts. No mandatory grind. No difficulty options for now.

### 6. Art and verification
- Reuse existing icon/atlas references and approved Haven item artwork where available. Generic icon per recognizable item category, one sticker sprite for all stickers, one rune sprite, generic pencil/charcoal sets, reusable clothing/footwear/accessory/valuable types. Reuse or alias existing assets before requesting new ones. Never require per-item unique artwork, costume variants or per-sticker board sprites. Keep ichor crimson/red. Use a clearly marked temporary generic icon if an asset is missing.
- Produce an icon inventory/report of existing vs missing canonical icons and stable IDs for remaining art generation. Do not generate redundant images.
- Test all catalog IDs, quantities, purchases/resale/buyback, money migration, equip restrictions/level checks, upgrade swap persistence, duplicate prevention, stat/cap math, conditional bonuses, consumable timing, drop percentages (seeded tests or deterministic injected RNG), single-claim boss rewards, save/checkpoint migration, keyboard/gamepad navigation and unaffected existing story progression.
- Run existing validators/tests and add targeted regression tests. Use staged commits; report changes, tests, blockers, provisional defaults, missing assets and unresolved author decisions. Don't call runtime work finished unless verified.

## Remaining author/level-design decisions (not a blocker for scaffolding)
Exact equipment purchase prices and per-location stock, final drop pools and encounter-specific probabilities, optional boss inclusion and reward placement, quest items as levels are authored, final specialized modifier stacking/caps, consumable cooldown/animations and open effects, balance against actual encounter counts and merchant access. No Book Two+ content or crafting expansion requested.

Deliver a playable Book One item framework and catalog, with a clear implementation report. Keep narrative scope and existing approved assets intact.
