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
| 10 | Character | draw | Name, level, XP bar, HP, Sanity (warlocks, once shown on the HUD) or Mana, status chips, pending level-ups, marks |
| 20 | Stats | draw | The five attributes (bonus from level-up choices + gear in green) and the derived numbers from `stats.md`, plus the per-class Resilience effect where a formula exists in data |
| 30 | Equipment | list | Slots from `RULES.equipment.slots`, then gear in pockets. E equips / cycles, J removes. The detail panel previews the stat change |
| 40 | Inventory | list | `S.inv` grouped by item kind. E uses items that are `usable` with a non-TODO `effect` (consumables are removed) |
| 55 | Quests | list | The current goal, then the quests of this hub from `QuestFX.journal`: Main, Side, Done, Failed, with progress. Undiscovered quests, later stages and hidden objectives never show |
| 50 | Powers | list | Arts loadout slots 1–6 (E cycles known actives, swapping instead of duplicating; J clears), toggles (E toggles for the controlled hero), forms, talents (utilities). Warlocks before Awakening: "No powers yet." |

| – | Talents | Godot only | The character's Art trees, and where a level-up's Art choice is spent (below) |

Classes are never named (`in_game_name` stays null), so the menu never shows them.

## Talents (Godot only)
Code: `engine/godot/runtime/talents.gd` (rules, keys), `engine/godot/view/talent_tree.gd` (drawing). Test: `engine/godot/tests/talents.gd`.

- **No second economy.** A node costs a level-up's Art choice, as before: one choice per level, Body, Mind or Art. Choosing Art in the
  level-up question opens this tab; closing it without learning anything brings the question back. The question itself is unchanged.
- **Nodes:** known (gold), can be learned (orange), needs another node first (grey), story power still to come ("?"). A disc is an Art of
  its own, a diamond an upgrade of one.
- **Learning takes two presses.** There is no respec for now (author, 2026-12-30), so a slip would be permanent. Not in a fight.
- **Nothing is given away.** A tree in which nothing is known has no name ("? ? ?"); behind a "?" nothing is drawn, not even that
  something follows. Before the Awakening the warlocks see "No powers yet."
- **Keys:** down or E enters the tree, arrows move along it, left past the first column or up past the top row leaves it; J next tree, E learn.
  Outside the tree the arrows change tabs as everywhere. Pointer: click selects, click again to learn.

**Another character** needs data only: abilities with `owner`, `prerequisites` and `unlock.art`, listed in one of his trees' `nodes`
(`content/abilities/README.md`). The layout follows from the prerequisites; any number of steps and branches scrolls. A tree without nodes is
not shown. `tools/validate.py` refuses a prerequisite outside the owner's trees and prerequisites that run in a circle.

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

## Equipment data
- Slots: `content/rules/mechanics.rules.json` → `equipment.slots` (`id`, `name`). **Draft**; slot list and the combat lock are
  open values.
- Gear: an item gets `"equip": {"slot": "<slot id>", "who": ["<char id>", ...] (optional), "stats": {...}}` (schema item/2).
  `stats` keys: an attribute (`strength`, `agility`, `vigor`, `dexterity`, `resilience`) adds to that attribute; `attack`
  adds to Base Attack (the "weapon" term of Melee Attack in `stats.md`); `armor` adds to Armor (the "gear" term).
- State: `S.chars[id].equip = {slot: item_id}`, saved with the character. Old saves without it work. An item can be on one
  member at a time (equipping moves it). Gear that leaves `S.inv` (e.g. `take_item`) stops counting.
- No gear items exist in `content/items/` yet; the tests add temporary ones. ChatGPT may propose gear, but the `stats`
  numbers are set here (rule: ChatGPT never sets combat numbers).

## Open
- Does Ranged Attack get its own gear key once guns are in (`ranged`)?
- Should Resilience from gear count for Sanity resistance? (It does now: `resOf` uses the full stat.)
- Item stacking (counts): `addItem` keeps one entry per id today.
