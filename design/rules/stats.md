# Stats and formulas

Basis: Kingdom Hearts: Chain of Memories (level-up choice structure), minus the card system.
Per-character values (base HP, stats, growth grades, multipliers) live in `content/characters/*.char.json`.

## Changelog
- 2026-11-27: split out of `design/character-stats.md` (draft v3). Character table moved to content/.

## Primary stats
Typical scale: 4–15 at level 1, 25–95 at level cap (50).

| Stat | Effect |
|---|---|
| Strength | +Melee Attack, +Armor Pierce |
| Agility | +Attack speed, very slight +move speed; faster reloads (engineers); shorter dash cooldown |
| Vigor | +Max HP, very slight +Armor |
| Dexterity | +Dodge; +Ranged Attack (proposed); longer dash invulnerability |
| Resilience | Class-dependent (see Classes) |

Growth per level by grade: S 1.6, A 1.3, B 1.0, C 0.7, D 0.4.

## Secondary stat formulas
- **Max HP** = Base HP + (Vigor × 8) + (Level × 4)
- **Melee Attack** = (Base Attack + (Strength × 2) + weapon) × character melee multiplier
- **Ranged Attack** = Base Ranged + (Dexterity × 2) + weapon *(proposed)*
- **Armor Pierce %** = Strength / (Strength + 150)
- **Armor** = Base Armor + (Vigor × 0.25) + gear
- **Damage Reduction %** = Effective Armor / (Effective Armor + 100), Effective Armor = Armor × (1 − attacker's Pierce)
- **Attack Speed** = 1 + (Agility × 0.005), cap 1.5×
- **Move Speed** = 1 + (Agility × 0.001), cap 1.08×
- **Dodge %** = 40 × Dexterity / (Dexterity + 80), hard cap 40%

Damage per hit = Attack × skill multiplier × (1 − Damage Reduction). A successful dodge does no damage.

## Dash (all characters)
- **Distance** = 2.5 units × character dash multiplier × move speed
- **Invulnerability** = 0.15 s + (Dexterity × 0.001 s), cap 0.25 s
- **Cooldown** = 0.8 s × (1 − Agility × 0.003), floor 0.5 s
- Free; cancels basic-attack recovery (not spells or abilities). Double-tap or dedicated button.

## Classes (never named in-game)
| Class | Resource | Resilience does |
|---|---|---|
| warlock | Sanity (max 100) | Reduces sanity loss |
| wizard | Mana, regenerates | Increases mana regen |
| engineer | None: ammo/reload + gadget cooldowns | Status resistance, gadget durability |
| chainer | None: abilities on cooldown | Cooldown reduction, Chain power |

### Warlocks — Sanity
- Regen 1/s out of combat, 0.3/s in combat. Casts never blocked; overcasting drops Sanity to 0 → Breakdown.
- Powers locked at start; the Art level-up choice is unavailable until they unlock in Haven.
- Ability cost tiers: 0 basic 0.5–1 (0 before unlock) · 1 = 2–4 · 2 = 6–12 · 3 = 15–30 · 4 signature ~75.
- External loss reduced by Res / (Res + 100); self-inflicted costs at half that rate, cap −25%; tier 4 ignores Res.

| Sanity | State | Effects |
|---|---|---|
| 100–70 | Lucid | Normal |
| 69–40 | Strained | Whispers, light distortion; +5% eldritch damage |
| 39–15 | Fraying | False enemies, audio hallucinations; +15% |
| 14–1 | Breaking | Heavy distortion, misfires; +25% |
| 0 | Breakdown | Stun / loss of control or Beyond event; regen restarts from 0 |

### Wizards — Mana
- Mana regen/s = 1 + (Resilience × 0.04). Can't cast without enough mana.

### Engineers
- Reload time = base × (1 − Agility × 0.004), floor 60% of base.
- Status resistance = Res / (Res + 100); gadget HP/duration +1% per Res.

### Chainers
- Cooldown reduction = Res / (Res + 150), cap 30%. Veraken's Ward absorbs 20 + (Resilience × 3).

## Leveling
Automatic growth from grades, plus one choice: **Body** +3 Vigor · **Mind** +3 Resilience (+3 Dexterity for
engineers) · **Art** learn/upgrade an ability.

## Open questions
- Does Sanity carry between fights, or reset at save points?
- What exactly happens at Breakdown?
- Time Stop: fixed 75, or 75% of current Sanity?
- Guns on Dexterity (proposed) or Strength?
- Haven unlock schedule for warlock powers.
