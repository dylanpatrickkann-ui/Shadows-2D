# Stats and formulas

Basis: Kingdom Hearts: Chain of Memories (level-up choice structure), minus the card system.
Per-character values (base HP, stats, growth grades, multipliers) live in `content/characters/*.char.json`.

Spec: `design/rules/spec/shadows2d_mechanics_v4.md` (LOCKED / DRAFT / OPEN). Numbers for the systems below are in
`content/rules/mechanics.rules.json`, each section tagged with its status; open questions are tracked in
`design/rules/open-questions.md`.

## Changelog
- 2026-11-28: mechanics v4 integrated. Sanity persists between encounters, Breakdown is temporary instability,
  firearms scale on Dexterity, Book One cap 20 (campaign data, design ceiling 50), one controlled character,
  out-of-combat switching and HP regen, full XP to every available member. Breakdown numbers and Sanity regen
  stay DRAFT. Character trees/utilities added to `content/characters/`.
- 2026-11-27: split out of `design/character-stats.md` (draft v3). Character table moved to content/.

## Primary stats
Typical scale: 4–15 at level 1, 25–95 at level cap (50).

| Stat | Effect |
|---|---|
| Strength | +Melee Attack, +Armor Pierce |
| Agility | +Attack speed, very slight +move speed; faster reloads (engineers); shorter dash cooldown |
| Vigor | +Max HP, very slight +Armor |
| Dexterity | +Dodge; +Ranged Attack (firearms scale on Dexterity — locked); longer dash invulnerability |
| Resilience | Class-dependent (see Classes) |

Growth per level by grade: S 1.6, A 1.3, B 1.0, C 0.7, D 0.4.

## Secondary stat formulas
- **Max HP** = Base HP + (Vigor × 8) + (Level × 4)
- **Melee Attack** = (Base Attack + (Strength × 2) + weapon) × character melee multiplier
- **Ranged Attack** = Base Attack + (Dexterity × 2) + weapon *(Dex scaling locked; formula is a draft baseline)*
- **Armor Pierce %** = Strength / (Strength + 150)
- **Armor** = Base Armor + (Vigor × 0.25) + gear
- **Damage Reduction %** = Effective Armor / (Effective Armor + 100), Effective Armor = Armor × (1 − attacker's Pierce)
- **Attack Speed** = 1 + (Agility × 0.005), cap 1.5×
- **Move Speed** = 1 + (Agility × 0.001), cap 1.08×
- **Dodge %** = 40 × Dexterity / (Dexterity + 80), hard cap 40%

Damage per hit = Attack × skill multiplier × (1 − Damage Reduction). A successful dodge does no damage.
Stat at level L = Lv1 value + grade growth × (L − 1) + level-up investments; fractional internally (display rounding TBD).
These are tuning baselines, not proof of balance.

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
- Persists between encounters and room/level transitions, regenerates naturally, restored by ichor; no withdrawal (locked).
- Regen 1/s out of combat, 0.3/s in combat (DRAFT, v3). Casts never blocked; overcasting drops Sanity to 0 → Breakdown.
- Powers locked at start; the Art level-up choice is unavailable until they unlock in Haven.
- Ability cost tiers: 0 basic 0.5–1 (0 before unlock) · 1 = 2–4 · 2 = 6–12 · 3 = 15–30 · 4 signature ~75.
  Book One reviewed combat (2026-12-05) sets each Art's own cost in its ability file; Time Stop is no longer a tier-4
  signature (10 Sanity with the normal self-cost reduction). Clarity-type passives multiply the base cost first; the
  Resilience reduction is then applied once.
- External loss reduced by Res / (Res + 100); self-inflicted costs at half that rate, cap −25%; tier 4 ignores Res.

| Sanity | State | Effects |
|---|---|---|
| 100–70 | Lucid | Normal |
| 69–40 | Strained | Whispers, light distortion; +5% eldritch damage |
| 39–15 | Fraying | False enemies, audio hallucinations; +15% |
| 14–1 | Breaking | Heavy distortion, misfires; +25% |
| 0 | Breakdown | Temporary instability (locked). Prototype (DRAFT): 6 s timed state, toggles off, movement and attacks stay responsive, ends at 15 Sanity, 6 s retrigger lockout |

Bands are continuous: Lucid ≥ 70, Strained ≥ 40, Fraying ≥ 15, Breaking > 0. Low Sanity → escalating hallucinations
(prototype: screen vignette/ghosting only).

### Wizards — Mana
- Mana regen/s = 1 + (Resilience × 0.04). Can't cast without enough mana. Sophetia: 150 Mana, 1.56/s at Res 14.
- Wizard casts never cause Breakdown. Efficient Runes-type passives multiply Mana costs (applied once).
- **Spell Attack (OPEN)**: candidate only, Base Attack (incl. gear attack) + 2 × Resilience
  (`content/rules/mechanics.rules.json` → `spell_attack`). Used by abilities with `hit.scaling: "spell"`; never uses
  the 0.4 melee multiplier; ignores the Strength pierce term. Damage = Spell Attack × multiplier × mitigation.

### Engineers
- Reload time = base × (1 − Agility × 0.004), floor 60% of base.
- Status resistance = Res / (Res + 100); gadget HP/duration +1% per Res.

### Chainers
- Cooldown reduction = Res / (Res + 150), cap 30%. Veraken's Ward absorbs 20 + (Resilience × 3).

## Leveling (locked)
Automatic growth from grades, plus exactly one choice per level: **Body** +3 Vigor · **Mind** +3 Resilience
(+3 Dexterity for engineers — the engine reads `content/classes/<class>.class.json`; currently engineers get Dexterity
*instead of* Resilience, an interpretation to confirm) · **Art** learn or improve an ability/modifier.
- Level cap comes from the campaign file (`content/campaigns/book_one.campaign.json`: 20). No engine limit.
  Book One = 19 choices. Design ceiling 50.
- Warlocks: Art is not offered until `art_requires_flag` (`awakening_alex` / `awakening_evan`) is set.
  Story-granted powers go in the character's `story_grants`; Haven unlock order is OPEN.
- Respec at safe locations: refunds Body/Mind/Art, keeps level, growth, story grants and quest progress (DRAFT scope).

## Party (locked)
One controlled character. Switch only outside combat (combat = active encounter in the room or a non-idle enemy, plus a
short linger). Assists bring an ally in briefly without switching. Every available story-party member gets the full XP
award. HP regenerates outside combat only; healing effects still work in combat.

## Open questions
See `design/rules/open-questions.md`. Settled by v4: Sanity carries between fights (yes); Breakdown is temporary
instability (yes; numbers draft); guns scale on Dexterity (yes). Time Stop cost settled by the Book One reviewed
combat handoff (10 Sanity, 1.0 s; cooldown after thaw 13.5 s since 2026-12-30, 20 s before). Still open: Haven unlock schedule (grant beats), Spell Attack.
