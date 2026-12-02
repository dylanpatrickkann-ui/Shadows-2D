# Open questions and placeholders (mechanics v4)

The spec (`spec/shadows2d_mechanics_v4.md`) marks decisions LOCKED, DRAFT or OPEN. The engine needs a number for some
OPEN items to run at all; those numbers are **placeholders**, listed in `open_values` in the data and below.
`python tools/validate.py --status` prints the live list. Replace a placeholder by deciding it here, then editing the data.

## Placeholders in use
| Topic | Placeholder | Where |
|---|---|---|
| HP regen | 5 % max HP/s after 1 s out of combat | `rules/mechanics.rules.json` → `hp_regen` |
| Combat exit | 2 s linger after the last hostile | `combat_state.linger_s` |
| XP curve | to next level = 100 + 50 × (L − 1) | `progression.xp_curve` |
| Enemy XP | 0 (keeps Level 1 balance identical until a curve is chosen) | `progression.default_enemy_xp`, drone `rewards.xp` |
| Banked choices | not banked: the choice prompt opens as soon as combat ends | `progression.bank_choices` |
| Respec cost | 0 marks; safe locations not defined (no level field yet) | `respec` |
| Loadout edits | toggles separate from slots; edits out of combat | `loadout` |
| Shadow Strike | cost 1 Sanity, 0.8 s cooldown, ×1.4, reach 76 px, 0.5 s stagger | `abilities/shadow_strike.ability.json` |
| Claw / Blade | ×1.35 speed −8 reach −0.2 stagger / ×0.9 speed +26 reach +0.3 stagger | `shadow_claw`, `shadow_blade` |
| Supernatural scaling | Shadow Strike uses melee Attack × Sanity-band eldritch bonus | engine `updCast` |

## DRAFT values (v3 baseline or prior suggestions, not confirmed)
Sanity regen 1 / 0.3 per s · Breakdown 6 s, back to 15, toggles off, 6 s retrigger lockout · signature cost 75 ·
Devour +5 % HP / −4 Sanity · Precognition −2/s, 0.6 s, 192 px · class Resilience formulas · Gretta +50 % vs eldritch
(applied to attack before armour) · Veraken ward 20 + Res × 3.

## Interpretations made during integration — please confirm
1. **Engineer Mind choice** = +3 Dexterity *instead of* +3 Resilience (spec: "+3 Resilience; +3 Dexterity for
   Engineers"). If engineers get both, set `mind_choice` in `content/classes/engineer.class.json` to both.
2. **Level 1 `player.disabled`** is now honoured (`powers`, `board`); the old engine only read it for Level 2.
3. **Inactive party members** don't regenerate HP/Sanity or tick cooldowns (spec: OPEN).
4. **Characters with no sprites** (everyone but Evan and Alex) fall back to Evan's sheet if they become active.
5. **Precognition's 0.6 s** is measured before the enemy's visible tell starts, not before the hit.
6. **Devour** heals and drains once per kill credited to the active character, even at full HP (recommended).

## Not implemented yet (need a decision or content first)
- Breaking-band misfires (no chance/effect defined) · hallucination content (only a screen effect now).
- Utility handlers: Telekinesis, Telepathy, Strength, Charm, Repair, Arcane and Steal have Alpha implementations (see `utilities-alpha.md`); Rose lockpicking remains provisional. Family-tree assists: primitive exists (`assist`),
  no ability uses it yet (which allies, cost, cooldown OPEN).
- Weapon items: ammo model exists (finite/unlimited reserve, magazine, reload), no weapon content or firing input.
- Safe locations for respec, KO/absent-member XP, revival, Time/Sketch trees, ranks, status resistance formulas.
- Prologue (`PARTY`) is still engine code, so it isn't in the campaign file.

## Enemy AI (2026-12-02, `enemy-ai.md`)
- Example enemies (`street_thug`, `construct_gunner`, `construct_drone_swarm`, `test_boss_foreman`) and all module
  numbers are placeholders; there is no enemy stat curve yet.
- Boss anti-stunlock draft: `boss_rules` (stagger × 0.5, 4 s immunity). Confirm or replace.
- Should `construct_drone` move onto the AI system? Behaviour can be matched; its v4 probes would need rewriting.

## Still open from the spec (§9)
Combat entry/exit incl. hazards · recovery, checkpoints, death · recruitment levels · toggle/utility bindings ·
damage types, knife scaling, ranged pierce, hit/crit/dodge order · stagger durations, boss rules · Sanity regen,
ichor amounts, Breakdown timing · equipment slots, shared inventory, crafting economy · respec price and locations ·
save migration specifics and later caps.

