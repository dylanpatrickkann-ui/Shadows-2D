# Combat

How the prototype runs combat. Numbers live in `content/rules/mechanics.rules.json` (status-tagged); this page explains
them. Placeholders for OPEN questions are listed in `design/rules/open-questions.md`.

## Changelog
- 2026-12-02: data-driven enemy AI and bosses (`enemy-ai.md`): states, attacks with tell/active/recover, reactions to
  player actions and the environment, boss phases, reusable modules, per-encounter patches. The drone is unchanged.
- 2026-11-28: mechanics v4. Combo, stagger, combat state, HP regen and Sanity read from data. Enemy stats read from
  `content/enemies/`. Shadow Strike and the Eldritch toggles run through a generic ability runner.

## Basic combo (draft)
- 1 unit = 32 px (one floor tile).
- 3 hits, multipliers 1.0 / 1.0 / 1.5. Timings before attack speed: 0.07 s wind-up, 0.09 s active, 0.20 s recovery.
- Dash cancels basic-attack recovery only, never spells or Arts.

## Stagger (locked model)
Simple hit-based stagger: each hit carries its own stagger duration; there is no poise meter and nothing accumulates.
The combo's third hit staggers (0.9 s). Enemies list states in which they can't be staggered
(`behaviour.stagger.immune_states`; the drone: `charge`). AI enemies use `ai.stagger` and `super_armor` on attack
phases instead (`enemy-ai.md`). Boss rules and anti-stunlock: OPEN; draft answer in the `boss_rules` module
(staggers half as long, then 4 s of stagger immunity).

## Combat state
In combat = an encounter is active in this room, or a living enemy here isn't idle; it stays on for `linger_s` after
the last hostile so an enemy's recovery never ends it. Separate from room lock. Used for character switching, HP regen
and Sanity regen rate.

## Knockout, encounters
- Knockout: full HP restore; respawn at last checkpoint; unfinished encounter's enemies removed, trigger re-armed.
- Encounters: every wave spawns at once; second and later enemies get a staggered first tell (~1.2 s).
- HP regenerates out of combat only (locked); rate is a placeholder.

## Arts
Six active slots per character (locked). Toggles (Devour, Precognition) use a separate control (`Q`), Arts use `1`–`6`.
`player.disabled: ["powers"]` blocks both. Shadow Strike numbers are placeholders; Claw/Blade forms modify it.
Precognition reads enemy *intent* (`e.intent`: time until the visible tell, time until the hit): enemies must expose it.

## How to design an enemy (for ChatGPT)
Describe behaviour, not numbers: what it does at range, its tell (what warns the player, how long),
its attack, its punish window, what it's weak to, and when it can't be staggered.
Claude sets stats from the curve so all enemies stay comparable.
Reference: `content/enemies/construct_drone.enemy.json` (4 hits from Evan, 6 from Alex at level 1).

Say how it responds, too, in plain words: to being hit, to the player dashing, jumping, climbing on props or hiding
behind cover, to its allies dying, to switches or flags in the room. For bosses, describe each phase and what starts
it (an HP fraction, an event). Claude turns this into the `ai` block (`design/rules/enemy-ai.md`), reusing the
modules in `content/ai/` where they fit (`melee_brawler`, `ranged_shooter`, `drone_charger`, `boss_rules`).
Worked example of every feature: `content/enemies/test_boss_foreman.enemy.json` (placeholder, not canon).
