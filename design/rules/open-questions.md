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
| Fight and quest XP | Act II draft: `book-one-xp.md`; per-kill XP stays 0 | `tools/act2/xp.py` |
| Enemy XP | 0 (keeps Level 1 balance identical until a curve is chosen) | `progression.default_enemy_xp`, drone `rewards.xp` |
| Banked choices | not banked: the choice prompt opens as soon as combat ends | `progression.bank_choices` |
| Respec cost | no respec in Godot for now (author, 2026-12-30); rules data: 0 marks, safe locations not defined | `respec` |
| Loadout edits | toggles separate from slots; edits out of combat | `loadout` |
| Shadow Strike | cost 1 Sanity, 0.6 s cooldown (0.8 until 2026-12-30), ×1.4, reach 76 px, 0.5 s stagger | `abilities/shadow_strike.ability.json` |
| Claw / Blade | ×1.35 speed −8 reach −0.2 stagger / ×0.9 speed +26 reach +0.3 stagger | `shadow_claw`, `shadow_blade` |
| Supernatural scaling | Shadow Strike uses melee Attack × Sanity-band eldritch bonus | engine `updCast` |

## DRAFT values (v3 baseline or prior suggestions, not confirmed)
Sanity regen 1 / 0.3 per s · Breakdown 6 s, back to 15, toggles off, 6 s retrigger lockout · signature cost 75 ·
Devour +5 % HP / −4 Sanity · Precognition −2/s, 0.6 s, 6 tiles (= 192 room px; runtime 281.6 px — previously 192
runtime px, see below) · class Resilience formulas · Gretta +50 % vs eldritch
(applied to attack before armour) · Veraken ward 20 + Res × 3.

## Interpretations made during integration — please confirm
1. **Engineer Mind choice** = +3 Dexterity *instead of* +3 Resilience (spec: "+3 Resilience; +3 Dexterity for
   Engineers"). If engineers get both, set `mind_choice` in `content/classes/engineer.class.json` to both.
2. **Level 1 `player.disabled`** is now honoured (`powers`, `board`); the old engine only read it for Level 2.
3. **Inactive party members** don't regenerate HP/Sanity or tick cooldowns (spec: OPEN).
4. **Characters with no sprites** draw a labelled provisional figure (no silent Evan body fallback; Book One reviewed
   combat). Sophetia is the case that matters for Part One.
5. **Precognition's 0.6 s** is measured before the enemy's visible tell starts, not before the hit.
6. **Devour** heals and drains once per kill credited to the active character, even at full HP (recommended).

## Not implemented yet (need a decision or content first)
- Breaking-band misfires (no chance/effect defined) · hallucination content (only a screen effect now).
- Utility handlers: Telekinesis, Telepathy, Strength, Charm, Repair, Arcane and Steal have Alpha implementations (see `utilities-alpha.md`); Rose lockpicking remains provisional. Family-tree assists: primitive exists (`assist`),
  no ability uses it yet (which allies, cost, cooldown OPEN).
- Weapon items: ammo model exists (finite/unlimited reserve, magazine, reload), no weapon content or firing input.
- Safe locations for respec, KO/absent-member XP, revival, ranks, status resistance formulas.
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


## Book One reviewed combat (2026-12-05)
Source: Book One Reviewed Combat handoff rev 2 (all nine trees author-approved; numbers are playtest targets).
Live data: `content/abilities/` (`open_values`, `_open_detail`, `_unspecified` per ability). Nothing below is canon
until the author decides it.

**Grant schedule — author-approved 2026-12-06 (decision G1, `design/gdd/README.md` §6).** Each power is granted by the
flag of the scene that introduces it in the novel. Planned scenes are working labels in `design/gdd/campaign_map.md`.
| Character | Flag | Grants |
|---|---|---|
| Evan | `awakening_evan` (maintenance room, Ch4) | Shadow Strike |
| Evan | `power_precognition_evan` (Tulio's ship, Ch7; unset) | Blade form, Precognition |
| Evan | `power_sketch_evan` (the serpent, Ch18; unset) | Sketch Creation, Sketch Platform |
| Alex | `awakening_alex` (maintenance room, Ch4) | Shadow Strike, Claw form |
| Alex | `power_chronokinesis_alex` (Alex's cell, Ch7; unset) | Chronokinesis (opens Time tree), Shadow Step (grant since 2026-12-06; Time tree: 18 optional nodes) |
| Alex | `power_devour_alex` (the bandits, B10, Ch11; unset) | Devour |
| Alex | `power_time_stop_alex` (Kantsville apothecary, Ch16; unset) | Time Stop |
| Sophetia | on joining the party | Light Bolt, Sun Ring, Onyx Ring, Wardcraft, Arcane Lore |
Until the new flags are placed, Sketch and Time trees are unreachable in normal play (by design: no optional talent is
needed for progression). Story content never checks an optional node (tested).

**Missing tiers (TBD, integer is a graph-ordering placeholder):** Shadow Javelin (2), Stolen Moment / Economy of Motion /
Second Hand (3).

**Values the handoff leaves unspecified (prototype placeholders):** cast/active/recovery for most Arts; Shadow Bolt and
spear/bolt projectile speeds and radii; Shadow Cleave reach (102 px = Blade strike reach); knockback values; Light Bolt
release time and "minimal" stagger (0.08 s); Light Lance width; Focused Ray ticks (6) and turn rate; Prism Beads network
duration (3 s), spacing and re-hit interval (0.5 s); Falling Weight fall time (0.45 s); Sketch Ward size/offset and
"heavy hit" (attack multiplier ≥ 1.5 counts double); Locking Lines "nearby" radius (2 tiles); Ravenous Maw inward pull
(0.5 tile); Shadow Grasp pull time and end distance; Seeking Bolt acquisition (4 tiles) and turn rate (240°/s); Shadow
Step small-obstacle height (70 px, `rules.teleport`); control resistance for bosses/large enemies (`rules.control`:
root/slow ×0.5, displacement immune).

**Behaviour chosen where the design was silent (please confirm):**
1. Spell Attack candidate (Base Attack + 2 × Res) is live for Sophetia; spells ignore Strength pierce. At level 6 with
   five Mind choices it more than doubles her Light Bolt damage (20 → 48 vs. the drone): likely too steep.
2. Modifiers: forms (Blade/Claw) are mutually exclusive (`exclusive`); every other upgrade on one base stacks; a
   modifier never applies to another owner. Upgrades set listed values only.
3. Parry: negates one enemy melee hit or projectile (not ground zones) inside 0.35 s; staggers the attacker subject
   to its immunity; Riposte strikes with Blade-reach geometry.
4. Ambush and Stolen Light are consumed when the eligible attack/spell *starts* (a miss still uses it); expire unused.
   Light Bolt (the basic) does not consume Stolen Light.
5. Frenzy: Alex holds at the first enemy reached and the three hit windows land there (that is how one target can take
   all three).
6. Temporal Drag "attack speed" slows the enemy's whole action clock (tells, cooldowns, staggers); movement is scaled
   separately to the movement value. Overlapping identical fields take the strongest, never multiply.
7. Eclipse accuracy applies to enemy melee hits and projectiles, not ground zones; "supernatural perception" = enemies
   marked eldritch or `sees_through_illusion` (same rule for decoys).
8. Sanctuary + Aegis: damage reduction applies first, the shell absorbs the rest; reductions of one kind take the
   strongest (no additive immunity). Recasting Aegis replaces the shell.
9. Mirror Ward reflected damage = the original projectile's damage before the player's armour, × the reflect multiplier,
   not reduced again by the source's armour, credited to the player; ground zones and `reflectable: false` shots are never reflected.
10. Dispel needs a target in range (no cost otherwise); a target with nothing eligible still costs Mana. "Magical"
    damage for Unraveling = light, eldritch and spell types. No current enemy has a dispellable buff or magical cast
    (`buff` AI action and `magical`/`dispellable` attack flags exist for when one does).
11. Devour on construct kills: existing behaviour kept (any kill credited to the player counts, including Sketch
    constructs and reflected shots). Author decision still OPEN.
12. Time Stop: proposed no-recast during Breakdown is on (test rule; global overcast rules unchanged). Toggle drain
    continues during the freeze; regen and the caster's cooldowns pause. Exits during a freeze end it and start the
    cooldown; deferred reactions are applied on the way out. Bosses freeze unless an enemy sets `resist.time: 1`.
13. Precognition radius is now converted from tiles (6 tiles = 192 room px = 281.6 runtime px); before it compared
    192 directly with runtime px (≈ 4.1 tiles).
14. Shadow Step direction = held direction, else facing.

**Balance notes (playtest, level 1 vs. construct drone, `build/book_one_combat_report.json`):** Evan combo 4 hits,
Shadow Strike 3, Bolt 4, Lance 3, Cleave/Falling Weight 2; Alex combo 6, Strike 5, Maw 4, Rush 4; Sophetia Light Bolt
7, Light Lance 3. Body vs. Mind builds don't change warlock damage (Strength growth only).

## Act II systems (2026-12-25, `act2-systems.md`)
- All numbers in `content/rules/act2_systems.systems.json`, `status_effects.statuses.json` and the new AI modules are test values.
- A1: may the player interleave the five hubs freely, or in tiers? `order` supports both; nothing is chosen.
- Does the Mist harm warlocks? The E2 canon note says no; the environment rules list Dread, Fracture or Sanity loss. Default: no.
- Do Chain wards hurt Beyond creatures? Supported, off.
- Can Alex Devour constructs? Unchanged and still open.
- Devour memory flashes are a proposal in the GDD: opt-in per spawn, no content uses them outside the fixtures.
- Should `phase7a-runtime`'s wallets (dollars, crowns) and journal screen be merged, and what happens to 7B and 7C?
