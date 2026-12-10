# Currencies and wallets (Phase 7A)

**Decision D2 [A 2026-12-06]:** Haven uses **dollars**, the Empire uses **crowns**: two separate currencies in separate
wallets. Nothing here defines an exchange rate, a conversion, a price or a balance; `book-one-economy-progression.md`
leaves those undecided, and the engine never converts one currency into the other.

## Registry and state

- Registry: `content/rules/mechanics.rules.json` → `currencies` `{default, list: {id: {name, singular, plural, region}}}`.
- Runtime: `engine/shared/walletfx.js` (pure; inlined by the build; node tests in `tests/phase7/`). Checks:
  `tools/runtimefx.py` (run by `tools/validate.py`).
- State: `S.wallet = {dollars, crowns}` (integers). Saved in the one save store (`wallet`), carried by level hand-overs,
  rolled back with checkpoints, and kept **per roster**: a route that hands over to another party stores its own wallet
  (`S.rosters[r].wallet`), so route wallets never merge or multiply.

## Local currency and legacy content

Each level has a local currency: level master `player.currency` (wired as `LEVELS[k].currency`), else the registry
default (`dollars`). Every existing level is in Haven, so it is dollars.

Legacy money content keeps working and means **the local currency**: `add_marks`, `transfer_marks`, `marks_gte`,
`marks_lt`, `respec.cost_marks`, item `price_marks`, level `marks` (starting balance / top-up), the dialogue token
`{marks}`, and `S.marks` in probes and the Studio (an accessor onto the local wallet). D2: "Level 3's Marks become
dollars" — the behaviour of every shipped level is unchanged; only the displayed word changes ("12 dollars").

New content should name the currency:

| Kind | Format | Notes |
|---|---|---|
| Effect `add_money` | `{"crowns": 10}` (several keys allowed; a plain number = local) | negative amounts only when affordable |
| Effect `take_money` | `{"crowns": 12}` | atomic: all currencies charged or none |
| Condition `money_gte` / `money_lt` | `{"dollars": 20}` | every listed currency must satisfy it |
| Item `prices` | `{"crowns": 12}` | display only (no merchant UI yet); legacy `price_marks` = local |
| NPC `merchant` | `{"currency": "crowns"}` | its dialogue may only charge / test that currency (validator) |
| Encounter / quest `rewards` | any of the effects above | paid once (encounter-persistence.md, narrative.md) |

## Display

HUD money chip, Character tab "Money" (the local wallet always, other currencies when non-zero), item prices, reward
toasts and end screens use `WalletFX.format` ("1 crown", "20 dollars").

## Save migration

`save_version` 1 → 2 (`content/campaigns/book_one.campaign.json`): a version-1 save's `marks` (and each roster's `marks`)
becomes that save level's local wallet (`{dollars: n, crowns: 0}` for every Haven level). Nothing is converted, nothing
is lost; newer saves are refused by older builds as before.

## Open author decisions (not resolved here)

- **Player-facing "marks" strings in dialogue.** The continuity rule for D2 already reports them (prologue Ted and the
  stairwell dealer, Level 3 Ted's prices, Level 5 student lines). D2 names Level 3 explicitly; whether the prologue and
  Level 5 lines become "dollars" verbatim (and whether "marks" survives as slang) is the author's call. Engine and HUD
  already say dollars.
- **Region hand-over funds** (dollars → crowns at the Act II boundary): the economy rules require an explicit authored
  provision, never a silent conversion. Which scene establishes Alex's / Evan's first crowns is a content decision.
- **Shared merchant access after the reunion** stays an explicit inventory/ownership decision (economy rules).
