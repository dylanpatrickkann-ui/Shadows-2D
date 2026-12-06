# Book One item system: implementation record

Implements `design/rules/book-one-item-system-handoff.md` (2026-12-06) on top of the approved catalog
(`book-one-items-equipment.md`) and the loot draft (`book-one-enemy-loot.md`). Scope: Book One, levels 1–20, Evan, Alex and
Sophetia. Nothing here changes story content, combat balance or character art. Values marked **provisional** are prototype
defaults chosen so the systems can be tested; they are not author decisions.

## Where things live
| What | Master | Notes |
|---|---|---|
| Item records (161) | `content/items/<id>.item.json`, schema `shadows2d.item/3` | 75 gear, 30 signature upgrades, 26 valuables, 27 consumables, 3 personal items, plus the existing key items |
| Catalog import / conformance | `tools/book_one_items.py` (`--check`, `--write`) | Reads the approved tables; `--check` fails if an approved field in content drifts from the design doc (provisional fields are ignored) |
| Rules | `content/rules/book_one_items.economy.json` (engine `ECON`) | Currency, aliases, personal items, slot types, modifier rules and caps, consumable defaults, merchant resale, loot profiles, enemy mapping, encounter rewards, icon map |
| Slots | `content/rules/mechanics.rules.json` → `equipment.slots` | `upgrade`, `body`, `hands`, `feet`, `accessory_1`, `accessory_2` |
| Merchants | `content/shops/<id>.shop.json` (engine `SHOPS`), schema `shadows2d.shop/1` | Four non-canon test shops in `test_utilities` |
| Engine | `engine/prototype/index.code.html`, section `// ---------- items:` | Plus small hooks listed below |
| Cross-file checks | `tools/item_checks.py` (run by `validate.py`) | Unknown characters, Arts, trees, groups, items, enemies, shops, rewards; key items in shops; chances |
| Icons | `tools/item_icon_report.py` → `design/rules/book-one-item-icons.md`, `art/requests/book_one_item_icons.artreq.json` | 61 icon types: 15 have art, 46 to generate |
| Tests | `tests/regression/items.js` (121 checks, in `harness.py run`), `tests/validator/test_item_catalog.py`, 13 item cases in `tests/validator/test_v4_rules.py`, `menu.js` updated to the new slots | |

## Item record (`shadows2d.item/3`)
`id, name, kind (gear | upgrade | consumable | valuable | personal | key | material | weapon), description, level, price, sell,
stack, origin, icon, who, starter, provisional[], equip {slot, who[], stats{}, mods[]}, use {...}`.
- `price` is in Dollars. The legacy `price_marks` is still read as an alias.
- `provisional` lists fields (or `use.` paths) that are prototype values: equipment purchase prices, open consumable values.
- `equip.stats`: attributes, `attack` (Base Attack) and `armor`, as before. `equip.mods`: typed percentage modifiers (below).
- `use`: `heal_pct` (+`over_s`, `interrupt_on_damage`), `sanity`, `mana_pct`, `buff {id, duration_s, mods[], then}`, `cure[]`,
  `grenade {...}`, `who[]`.

## Money
Displayed as **Dollars ($)** everywhere: HUD, menu, shops, toasts, end screens and the `{marks}` dialogue token. Spoken
dialogue that named the currency now says dollars (Tim, the stairwell dealer, the Level 5 study pay; masters in
`design/dialogues` and `tools/layout_level5.py` updated too). Storage is unchanged: `S.marks`, `add_marks`, `transfer_marks`,
`marks_gte`, `marks_lt`, `cost_marks` and level `marks` keep working, so no level or save needs editing. Resale can produce
cents; balances keep two decimals.

## Inventory
- Stackable kinds (consumables, valuables, materials) keep one entry with a `qty`. `invAdd` / `invTake` are quantity-aware.
- `give_item` **without** `qty` keeps the legacy rule (one entry per id; `reward` flags still dedupe), so existing levels
  behave exactly as before. Add `"qty": n` to stack. `take_item` with `qty` takes that many; the string form still
  removes the entry.
- Legacy id `ichor_half` resolves to `ichor_half_vial` (economy `aliases`): conditions, grants and saves never duplicate it.
- Route isolation is unchanged: each roster (`main`, `rose`) has its own pockets and money (`S.rosters`). Nothing moves
  between separated groups. Signature upgrades are bound to their lead (`S.chars[id].upgrades`), not to a route's pockets.
  An upgrade obtained before its lead has joined waits in `S.ext.ustash` and is handed over when they join.

## Equipment
- Fixed personal item shown above the upgrade slot (Sketchpad, Skateboard, Sun Ring): never in the pockets, never sold. It
  grants nothing; the Sun Ring foundation Art is untouched.
- Six slots. The signature upgrade slot is never empty: it falls back to the lead's level 1 starter upgrade. Collected
  upgrades stay; swapping never destroys one. Changes are out of combat only (`equipment.edit_out_of_combat_only`).
- Eligibility (explicit `who`) and level requirements are enforced in `equipItem` / `canEquip`, not only in the UI.
- One owned copy can be worn by one character. Copies in the pockets go to wearers in party order; equipping when there is
  no spare copy moves it from the current wearer (same party only). Losing copies unequips the extras (`eqNormalize`).
- The two accessory slots never hold the same accessory.
- **Starter gear is not auto-equipped**: only the bonus-free starter upgrades are. Giving starting clothing would change
  the 94 regression baseline values, so levels should grant it when the author places it.

## Modifiers (`equip.mods`, also used by item buffs)
Keys: `max_hp, max_mana (add), damage, cost (resource), cooldown, cast_time, duration, construct_duration,
construct_durability, reflect_damage, move_speed, dash_distance, dash_cooldown, dash_invuln, attack_speed, sanity_regen,
mana_regen, devour_heal, heal_items, ichor_items, external_sanity_loss, damage_taken (dtype), knockback_taken, impair_duration`.
Filters: `tags` (any Art tag), `abilities`, `tree` (tree family), `group` (economy `modifiers.groups`), `aoe`, `offensive`,
`scope` (`art` default for damage, `basic`, `projectile`, `any`), `dtype` (`eldritch`, `physical`, or `magical` = eldritch,
light, spell), `requires_mod` (a learned modifier, e.g. Shadow Claw), `when` (`sanity_below`, `sanity_state`).
- **Stacking (provisional):** percentages of the same key add, then scale the base once. Different keys multiply. Caps:
  cooldown, cost, cast time, dash cooldown −50%; damage taken −60%; knockback −90%; external Sanity loss −60%.
- stats.md caps stay in force: move speed 1.08, attack speed 1.5, dash cooldown ≥ 0.5 s, dash invulnerability ≤ 0.25 s.
  The elixir and energy-drink speed buffs are marked `uncapped` and apply on top. A +5% move-speed item is often fully capped
  by Agility; the design doc says to revisit caps in playtesting.
- Arts: `effAbility` applies the gear pass after the character's Art modifiers, so costs, cooldowns, cast time, durations,
  Sketch Ward hits and duration, Mirror Ward reflection and damage (`hit.gear`, used by `artDamage`) all change in one
  place. Conditions (Lucid, below 40 Sanity) are read when the Art is cast.
- Basic attacks: `basicGear()` scales the melee combo. Sophetia's Light Bolt is an ability and goes through `effAbility`.
- Incoming: `gearMitigate` in `hurtPlayer`. The type is the shot/zone `damage_type` when given, else eldritch for eldritch
  enemies, else physical. Knockback, Devour healing, natural Sanity and Mana regen, external Sanity loss and max Mana
  (`maxMana(id)`) are hooked where those numbers are applied.
- **Provisional classifications:** "heavy shadow Arts" = `evan_shadow_cleave` (`modifiers.groups.heavy_shadow`);
  area-of-effect = zone / field / prism deliveries, radius or arc shapes, multi-shot or multi-target hits; "light spell
  damage" includes every light-tagged Art and the Light Bolt; "offensive" = has a damage hit and isn't a warding Art.
- **No hook yet:** `impair_duration` (Architect's Boots, −30% movement-impairing status duration). There are no
  movement-impairing statuses on the player; the bonus is stored and shown but has no effect.

## Consumables
- Two quick slots per character, assigned in the Inventory tab (J cycles a consumable through Q1, Q2, none), out of combat.
  Use with **R / G** (gamepad **L3 / R3**). A use takes 0.4 s (provisional), slows the hero like a cast, and is cancelled
  by a hit without consuming the item. A shared 1.0 s cooldown follows (provisional). The item is consumed only when the
  use completes and still has a valid target (not at full HP, not full Sanity or Mana, a status to cure).
- Menu use (E in Inventory) applies at once, out of combat only. Grenades are quick-slot only.
- Buffs and heal-over-time tick only in active play: `step()` returns earlier for menus, dialogue, cinematics, scripts and
  puzzles. The same buff refreshes; different buffs coexist. Only the controlled hero's buffs tick, like regeneration.
- Approved effects implemented as written: bandages, medical kit, healing draught, regeneration draught, snack, prepared
  meal (+15% max HP for 5 minutes of active play), half / full / refined ichor, lesser / greater Mana, clarity, the four
  combat elixirs, energy drink (+15% move speed). Crimson Pendant and World's Okayest Disaster scale ichor and healing items.
- **Provisional:** coffee = −15% dash cooldown for 60 s (the design defers coffee until movement is final; no stamina
  system); energy drink 60 s; ichor stabilizer = +50% natural Sanity regen for 30 s; alcohol (Alex only) = 45 s of +50%
  Sanity regen and −15% damage dealt, then 45 s of −30% Sanity regen, price $5 from the $5–15 band; grenades:
  fragmentation 1.6× Attack physical, radius 1.5 tiles; smoke blinds enemies for 4 s (they can't start attacks); Aether
  1.8× Attack, magical, radius 1.75 tiles (the proposal, not approved). Fuse 0.5–0.6 s, thrown about 4 tiles to the nearest
  enemy in front.
- Status cures (antidote, burn salve, coagulant, purification) exist but say "Nothing to treat.": the player has no poison,
  burning, bleeding or magical debuff statuses yet (`S.chars[id].status` is the hook). Breakdown is never cured.

## Merchants
- `open_shop: "<shop id>"` opens the menu on the merchant's own tabs (Buy, Sell, Buy back); closing leaves the shop.
  Keyboard, gamepad and pointer navigation are the menu's.
- Stock entries without `qty` are unlimited; with `qty` they sell out and never replenish (`S.ext.shops[id].sold`, saved).
  `price` on a stock entry overrides the item price. Optional `if` gates stock by story conditions.
- Purchases never auto-equip. Rows show price, stock left, who can use it, the level requirement and a stat preview.
- Resale: 50% of the item price for gear, upgrades and consumables; valuables at their approved sale price. Buyback costs
  exactly what the merchant paid. **Sell all valuables** sells only valuables the merchant buys (`buys.valuable_origins`).
- Never sold: key items, personal items, starter upgrades, worn copies of gear, the equipped upgrade. Selling the last unit
  of a quick-slotted consumable clears that quick slot.
- Gear prices are interpolated inside the approved level bands, rounded to $5, and marked provisional. Exact prices and
  placements stay open.
- Real shops: none of the shipped levels has a merchant yet. Tim and the stairwell dealer remain dialogue purchases (their
  prices and one-purchase rules are part of the scenes). New Haven merchants can be added as data when their levels exist.

## Enemy loot and encounter rewards
- `loot.profiles` holds all 18 family profiles from the loot draft. `loot.enemies` maps runtime enemies: only
  `construct_drone` → Small drone, and only in `level1_errand`. Test fixtures get nothing.
- Rolls are independent, one unit unless `qty`, cash ranges inclusive. Gear entries roll from an authored `pool` filtered by
  level range and the current lead; every pool is empty for now (open), so no gear rolls.
- Each enemy has a stable claim key (level, room or encounter, spawn). A claim is rolled once with a seeded generator
  (`S.ext.seed` per save + key), so reloading never rerolls and revisits never pay again. Summoned enemies, illusions and
  hallucinations get nothing (`loot.excluded`). XP and Devour are unchanged.
- Loot is awarded at the kill with a compact "Picked up" line under the HUD chips. Loot from an encounter that isn't cleared
  is pending: a knockout retry rolls back the items, money and claims together; clearing commits them.
- Encounter rewards: `grant_reward: "<id>"` grants a `loot.rewards` entry once. Optional fixed gear already owned pays its
  resale value instead. All proposed boss entries are data only; none is placed, because those encounters aren't built.

## Saves and hand-overs
All item state (`S.ext`: shop stock and buyback, loot claims, rewards, seed, upgrade stash) is saved and carried across
level hand-overs. Per-character state (upgrades, equipment, quick slots, buffs, statuses) is in `S.chars`. `migrate()`
normalizes old saves idempotently: aliases resolve, duplicate stackable entries merge, the old `charm` slot becomes
Accessory 1, `weapon` is dropped (no weapons exist), and starter upgrades are added. The save version is unchanged.

## Also fixed
`hBlitS` left `imageSmoothingQuality` at 'high' after drawing an icon, which changed later scaled draws (found because the
fog probe failed after the inventory drew real icons). It now restores both smoothing settings.

## Open (author / level design)
1. Exact equipment prices, stock per merchant and location, which merchants exist where.
2. Gear drop pools for the soldier, warlock, bandit, Imperial and commander profiles; final enemy levels and drop rates.
3. Placement of boss and optional rewards (B01 needs the Fang's Point encounter; see the bestiary backlog).
4. Coffee, Aether grenade, alcohol and ichor stabilizer values; the use time and shared cooldown; buff durations left open.
5. Modifier stacking and caps; which Arts are "heavy shadow"; the area-of-effect classification.
6. Player statuses (poison, burning, bleeding, magical debuffs, movement impairment) so cures and Architect's Boots work.
7. Starter clothing: which leads start with which pieces.
8. Rarity UI (none implemented; no random affixes).
9. 46 generic inventory icons (`design/rules/book-one-item-icons.md`).
