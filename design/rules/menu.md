# Game menu

The in-game menu replaces the old "pockets" overlay. It opens with **I**, **Tab** or **Esc** (touch: the I pad button) and pauses
the world while it is up. `S.invOpen` is still the "menu is open" flag, so existing tests and freezes keep working.

Code: `engine/prototype/index.code.html`, section `// ---------- game menu`. Tests: `tests/regression/menu.js`.

## Controls
| Input | Does |
|---|---|
| ← / → | previous / next tab (wraps) |
| ↑ / ↓ | move the selection in a list tab (skips headers, wraps) |
| E / Space | confirm the selected row (`pick`) |
| J / F | the row's alternate action (`alt`), e.g. unequip, clear slot |
| C | next party member (the menu shows one member at a time) |
| I / Tab / Esc | close |
| Gamepad | d-pad/stick navigate, A confirm, X alternate, LB party member, B or Menu close (see `gamepad.md`) |
| Pointer | tap a tab or party member; tap a row to select it, tap it again to confirm; tap outside the panel to close |

## Layout
Tab bar on top, party strip on the left (name, level, HP, "in control", pending level-ups), content box on the right,
footer with general hints, the selected row's hint, and short messages (`menuSay`).

## Default tabs
| Order | Tab | Type | Shows |
|---|---|---|---|
| 10 | Character | draw | Name, level, XP bar, HP, Sanity (warlocks, once shown on the HUD) or Mana, status chips, pending level-ups, money ($) |
| 20 | Stats | draw | The five attributes (bonus from level-up choices + gear in green) and the derived numbers from `stats.md`, plus the per-class Resilience effect where a formula exists in data |
| 30 | Equipment | list | The fixed personal item, the six slots from `RULES.equipment.slots`, then unequipped gear and upgrades. E equips / cycles, J removes (the upgrade slot swaps back to the starter). Detail: requirements, eligibility, stat preview |
| 40 | Inventory | list | Quick slots, then `S.inv` grouped by kind (key, consumable, valuable, gear) with counts, then money. E uses a consumable (out of combat), J cycles it through quick slots 1, 2, none |
| 50 | Powers | list | Arts loadout slots 1–6 (E cycles known actives, swapping instead of duplicating; J clears), toggles (E toggles for the controlled hero), forms, talents (utilities). Warlocks before Awakening: "No powers yet." |

Classes are never named (`in_game_name` stays null), so the menu never shows them.

## Adding a tab
Call `menuTab(def)` anywhere after the menu section. Registering an existing `id` replaces that tab. Nothing else needs to change.

```js
menuTab({
  id: 'journal',            // unique, snake_case; also the key for the remembered selection
  label: 'Journal',         // tab text (shown upper-case)
  order: 60,                // position; default 50. Leave gaps of 10
  when: who => !!S.flags.has_journal,   // optional: hide the tab (and fall back to another) when false
  badge: who => false,      // optional: dot on the tab (Character uses it for pending level-ups)

  // EITHER a list tab: rows on the left, the selected row's detail on the right
  rows: who => [
    { header: 1, label: 'Active' },                       // section header, not selectable
    { label: 'Find Tim', right: 'Arkham Park',            // right: small right-aligned text (rightCol: colour)
      dim: false, color: null,                            // optional styling
      hint: 'E track',                                    // footer hint while selected
      pick: () => {...}, alt: () => {...},                // E / J
      desc: 'Plain text detail',                          // simple detail ...
      detail: D => { mText('...', D.x, D.y + 22) } },     // ... or draw it yourself in box D {x,y,w,h}
  ],
  empty: who => 'Nothing yet.',                           // shown when rows() is empty

  // OR (or also) a free-form tab
  draw: (C, who) => { /* C = content box {x,y,w,h} */ },
  input: (P, who) => { /* raw pressed keys for this frame, after the list handled them */ },
});
```

Helpers for tabs: `mText(s,x,y,{font,col,align})`, `mWrap(s,x,y,w,o)` (returns the next y), `mBar(x,y,w,h,fraction,col)`,
`mHead(title,x,y,w)`, `mKV(label,value,x,y,w,o)`, `mFmt(v,decimals)`, `pct(v)`, `menuSay(text)`, `mLocked(ruleSection)`
(returns true and shows "Not in the middle of a fight." when that section has `edit_out_of_combat_only` and combat is on),
colours in `MC`. `who` is the party member being viewed; it is not always `HERO`.

Candidates for later tabs: Journal / quests (flags), Map (the room grid already drawn on the HUD), Bestiary, Options
(controls, the perception accessibility values), Save / Load, and Respec at safe locations (`respec(id)` exists; needs `S.safe`).

## Merchant tabs
While a shop is open (`open_shop` effect, `S.shop`), the menu shows only the tabs registered with `shop: 1`: Buy, Sell,
Buy back (`book-one-item-system.md`). Closing the menu leaves the shop.

## Equipment data
- Slots: `content/rules/mechanics.rules.json` → `equipment.slots`: `upgrade`, `body`, `hands`, `feet`, `accessory_1`,
  `accessory_2` (author-approved layout, 2026-12-06). Which item `equip.slot` fits each: economy `slot_accepts`. The combat
  lock is still a placeholder.
- Gear: `"equip": {"slot", "who", "stats", "mods"}` (schema item/3). `stats`: attributes, `attack`, `armor`. `mods`: typed
  percentage modifiers. Full rules, eligibility, copies and upgrades: `book-one-item-system.md`.
- State: `S.chars[id].equip = {slot: item_id}`, `upgrades`, `quick`, `ib` (item buffs), saved with the character and
  normalized on load. One owned copy is worn by one character.
- The 105 approved items are in `content/items/` (generated from the approved catalog by `tools/book_one_items.py`).

## Open
- Does Ranged Attack get its own gear key once guns are in (`ranged`)?
- Should Resilience from gear count for Sanity resistance? (It does now: `resOf` uses the full stat.)
- Stacking: stackable kinds keep counts (`invAdd`/`invTake`); `give_item` without `qty` keeps the legacy one-entry rule.
