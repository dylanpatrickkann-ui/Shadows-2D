# Combat

How the prototype runs combat. Numbers live in `content/rules/mechanics.rules.json` (status-tagged); this page explains
them. Placeholders for OPEN questions are listed in `design/rules/open-questions.md`.

## Changelog
- 2026-12-05: Book One reviewed combat (handoff rev 2). 69 Arts across nine trees, story grants, shared combat
  primitives, Time Stop freeze clock, Sophetia's Light Bolt basic, art fallback tracking. See "Arts" below.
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
`player.disabled: ["powers"]` blocks both. Precognition reads enemy *intent* (`e.intent`: time until the visible tell,
time until the hit): enemies must expose it; it never evades for the player.

### Book One roster (reviewed, 2026-12-05)
Nine trees, 71 entries / 69 ids (Shadow Strike and Shadow Bolt are one shared file each). Kinds: `active` (slot),
`toggle` (Q), `modifier` (attached to a base Art, no slot), `passive`, `utility` (contextual), `basic` (Sophetia's Light
Bolt, replaces the combo while powers are on) and `foundation` (her rings). `acquisition: grant` nodes are free story
grants (`characters/<id>.char.json` → `story_grants`; `flag: null, on: "join"` grants on joining) and are never offered
as Art choices; `art_choice` nodes cost one level-up Art choice each. Respec keeps grants. Old saves that bought a node
that is now a grant get that choice refunded once (`migrateArts`).

### Units
1 tile = 32 room px (`rules.units.tile_px`), converted with the room scale K. Ability keys ending `_tiles` are tiles;
`hit.reach` without a suffix is runtime px (the existing Shadow Strike convention: 76 px, Blade +26, Claw −8).

### The runner and its primitives
`useArt` resolves the character's effective ability (`effAbility`: base + that character's own modifiers, which replace
only the listed values: `set` / `add` / `scale`, plus the legacy form keys), checks the delivery can fire, charges the
cost **once** (passive cost multipliers first, then Resilience in `sanityChange`; Mana gates casts, Sanity never does),
then runs `cast_s` → `active_s` → `recovery_s` scaled by attack speed. Dash never cancels an Art. The `delivery` names
one primitive in `ART_DELIVERY` (engine): `strike` (shapes box/line/arc/radius with depth, altitude, cover for lines,
per-target caps), `projectile` (range, speed, pierce count, spread, homing, solids stop it), `beam`, `channel`, `zone`
(delayed ground impact), `lunge` (hit windows, optional hold-on-contact), `pull`, `parry` (window + optional riposte),
`teleport` (validated landing), `time_stop`, `barrier` (temporary physical block: stops enemy movement and
projectiles, hit-counted, never blocks the hero), `restrain` (root), `field` (enemy slow/accuracy, ally damage and
stagger reduction), `shield`, `reflect`, `decoy`, `dispel`, `prism` (bead network). New Arts are data; a new delivery is
one key. Control effects respect `resist` (enemy file) or `rules.control` defaults for bosses / large enemies.
Damage: Attack (or Spell Attack for `hit.scaling: "spell"`) × multiplier × mitigation, eldritch band bonus for
eldritch damage (Embrace the Beyond replaces the bands). Kill credit is once per enemy (`killCredited`), so Devour and
rewards can't double. Room changes, knockout and load clear constructs, fields, decoys and projectiles.

### Time Stop
A separate freeze clock (`S.freeze`): hostile AI (attack phases, movement, timers), enemy projectiles and ground zones,
vents, encounter waves and story triggers wait; the caster moves, attacks, dashes and casts at the normal rate and
still pays and recovers normally. The caster's cooldowns and regen pause. Damage and kill credit apply at once;
stagger, knockback, pulls, AI hurt reactions and death reactions apply once at thaw. The Time Stop cooldown starts at
thaw (base: casts at 0 / 21 / 42 / 63 s; tested at 30/60/120 FPS). Repeated input while frozen is rejected. Room exit,
knockout, cinematics and scripts end the freeze (and start the cooldown); it is never saved. Bosses freeze unless the
enemy file sets `resist.time: 1`. Ordinary stagger immunity is unrelated.

### Art and fallbacks
Each ability's `art` block names the hero animation and VFX keys it wants. Missing hero keys fall back visibly to the
listed existing frames and are recorded in `ART_MISSING`; effects are provisional procedural drawings; a hero without a
sheet (Sophetia) draws a labelled provisional figure instead of Evan's body. Inventory:
`python tools/combat_art_inventory.py` → `art/requests/book_one_combat_art_inventory.md`.

Open values, proposed grant schedule and every behaviour chosen where the design was silent:
`design/rules/open-questions.md` → "Book One reviewed combat".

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
