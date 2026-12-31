# Enemy AI (data-driven enemies and bosses)

Status: **DRAFT** (system built 2026-12-02; every number in the example enemies is a placeholder).
Engine: "enemy AI" block in `engine/prototype/index.code.html` (`aiDef`, `updAI`, tables `AI_MOVES`, `AI_CONDS`,
`AI_ACTS`). Validator: `tools/ai_checks.py` (run by `validate.py`). Tests: `tests/regression/enemy_ai.js` (65 checks), `tests/regression/bestiary_ai.js` (49 checks).
Playable test: title menu → **Test: enemy AI & boss** (level `test_enemy_ai`, not campaign content).

## The idea in one paragraph
An enemy is a small **state machine described in JSON**. It moves between named **states** (how it moves while it
waits), picks **attacks** (each a *tell → active → recover* sequence), and runs **reactions** when something happens
(it gets hit, the player dashes, its charge hits cover, a flag is set). Bosses add **phases** that switch on at HP
thresholds. Shared behaviour lives in **modules** (`content/ai/*.ai.json`) that any enemy can reuse; an enemy overrides
what it needs, and an **encounter can patch a single spawn** for one fight without touching the enemy file.

Enemies without an `ai` block (today: `construct_drone`) keep the original hand-coded behaviour, unchanged.

## Where things go
| What | File | Who |
|---|---|---|
| Reusable behaviour (a brawler, a shooter, boss defaults) | `content/ai/<id>.ai.json` (`python tools/new.py ai <id>`) | Claude |
| One enemy type: stats, look, which modules, its own attacks/phases | `content/enemies/<id>.enemy.json`, key `ai` | Claude (ChatGPT describes behaviour in words) |
| One fight: who spawns, wave timing, per-spawn tweaks, arena anchors, boss bar | the level's `encounters[]` | Claude |
| Environment the AI reacts to | level props with `blocks_drone` (cover), triggers that set flags | level JSON |

Layering (later wins): modules in `use` order → the enemy's `ai` → the spawn's `ai` patch. Objects merge key by key;
arrays and plain values replace; `null` deletes a key. `add_reactions` appends to the reaction list instead of replacing it.

**Units**: engine px (the same units as the combo `reach` in `mechanics.rules.json` and the drone's `speed_px_s`) and
seconds. Level positions (`pos`, `anchors`, `player_in_area`) stay in level JSON px as everywhere else.
A value written `[a, b]` for a duration or cooldown means "random between a and b".

## Format: the `ai` block
```json
"ai": {
  "use": ["melee_brawler"],          // modules, merged first
  "start": "idle",                  // state before the enemy notices the player
  "engage": "close_in",             // state it returns to between attacks
  "fallback": "close_in",           // when no attack is possible right now (out of range, cooldowns)
  "senses": { "aggro_px": 320, "react_px": 320, "ignore_above": 60, "leash_px": 0 },
  "center_y": 36,                   // ground enemies: body-centre height (hits are checked there)
  "hover_y": 44,                    // flying enemies ("flies": true): hover height
  "vars": { "speed_mult": 1, "damage_mult": 1, "armor_mult": 1 },
  "stagger": { "state": "staggered", "resist": 0, "cooldown_s": 0, "immune_states": [] },
  "knockback_scale": 1,
  "states": { ... }, "attacks": { ... }, "reactions": [ ... ], "phases": [ ... ]
}
```
`vars` are live per-enemy numbers. Three are built in and used by combat: `speed_mult` (all movement),
`damage_mult` (its hits), `armor_mult` (its armor). Any other name is free for your own conditions (`var_gte`).

### States
```json
"close_in": { "move": { "type": "approach", "range": 44, "speed": 95 }, "duration": [0.5, 1.1],
              "then": "@attack", "exit_if": [ { "if": { "hp_below": 0.2 }, "to": "flee" } ],
              "on_enter": [ ... ], "on_exit": [ ... ], "anim": "walk", "y": 30 }
```
- `then` (when `duration` runs out): a state, `"@attack"` (pick an attack), `"attack:<id>"`, or a list
  `[{ "if": cond, "to": target }, ...]` (first match). Without `then`: `engage`, or `@attack` if this *is* `engage`.
- `exit_if`: checked every frame; leaves early. No `duration` = the state lasts until something moves it on.
- `y`: hover height while in this state (flyers only).
- A `staggered` state always exists (hold still); define your own to change it.

**Move types** (`AI_MOVES`): `hold` · `flee` · `follow` (see Allegiance) · `wander` (range around spawn) · `approach` (range, closes in and lines up in
depth) · `keep_distance` (range, `side`: near/behind/front, `jitter`) · `retreat` (range) · `strafe` (range, depth) ·
`to_anchor` (anchor, `arrive`: state) · `dash` (speed, `aim`: player/forward/predict, `on_blocked`: state) ·
`leap` (`to`: anchor, height; lasts the phase's duration). All take `speed` (engine px/s) and `face: false`.
Ground enemies slide along solid props; `dash` stops at cover (`blocks_drone`) and fires `blocked`.

### Attacks
```json
"lunge": {
  "range": [62, 180], "weight": 2, "cooldown": 2.5, "if": { "player_airborne": false },
  "tell":    { "duration": 0.6 },
  "active":  { "duration": 0.32, "super_armor": true, "move": { "type": "dash", "speed": 330 },
               "hit": { "shape": "contact", "multiplier": 1.2, "reach": 30 } },
  "recover": { "duration": 0.8, "then": "back_off" },
  "chain":   { "to": "jab", "chance": 0.5, "if": { "player_within": 60 } }
}
```
- Picking: every attack whose `range` (distance to the player), `if`, cooldown and phase pool allow it, weighted by
  `weight`. `weight: 0` = never picked on its own; only a reaction can start it (counters).
- Melee hits (no `shape`) also wait until the enemy is lined up in depth (`depth_max`, default the hit's `depth`).
- Phases are optional: skip `tell` for an instant attack. `tell` shows the "!" marker and is what Precognition reads.
- `active.hit` = one hit at the start; `active.events` = a timed list: `{ "at": 0.15, "multiplier": 0.8, "reach": 40 }`
  is a hit, `{ "at": 0.3, "do": [actions] }` runs actions (projectiles, zones, summons).
- **Hit shapes**: default = a box in front (`reach`, `depth` 18, `height` 50); `contact` = body overlap, checked every
  frame until it lands (charges); `around` = radius `reach` (spin attacks). `multiplier` × the enemy's attack, same
  damage formula as the player's. `knockback` pushes the player.
- `super_armor` / `stagger_immune` on a phase: the player's hits still do damage but can't stagger it.
- Each phase can have `move`, `on_start`, `on_end`, `anim`, `y`.

### Reactions (respond to the player and the environment)
```json
{ "on": "player_dash", "if": { "player_within": 120 }, "chance": 0.5, "cooldown": 4, "once": false,
  "phase": "p2", "do": [ { "attack": "sweep" } ] }
```
**Events**: `spawn` · `aggro` · `hurt` · `ally_hurt` · `staggered` · `attack_start` (filter with `"attack": id`) ·
`hit_player` · `player_evaded` (a hit met dash i-frames) · `blocked` (dash hit cover) · `shot_blocked` · `phase` ·
`death` · `ally_died` · `yield` · `ally_yielded` · `tick` (every frame: needs `cooldown`, `once` or a `flag` condition) ·
player actions seen within `react_px`: `player_attack` · `player_dash` · `player_cast` · `player_jump`.

A reaction that does `goto` or `attack` interrupts whatever the enemy was doing (guard with `{ "attacking": false }`).

### Phases (bosses)
```json
"phases": [
  { "id": "p1", "attacks": ["slam", "shockwave"] },
  { "id": "p2", "when": { "hp_below": 0.6 }, "invulnerable": 1.4, "goto": "roar", "attacks": [...] },
  { "id": "p3", "when": { "hp_below": 0.3 }, "set": { "speed_mult": 1.25 }, "weights": { "leap_slam": 4 },
    "on_enter": [ { "bark": "Enough!" } ], "stagger_immune": false }
]
```
Checked every frame; the highest phase whose `when` holds is entered; phases never go back. A phase without `when` is
entered immediately. `attacks` limits the pool, `weights` overrides weights, `set` changes vars, `invulnerable`
gives seconds of immunity (the bar turns grey), `goto` starts a state (a roar, a retreat to a platform).
The boss bar shows a tick at each `hp_below` threshold.

### Conditions (single key, like level conditions)
Player: `player_within` / `player_beyond` (px) · `player_x_within` · `player_depth_within` · `player_hp_below` (0–1) ·
`player_attacking` · `player_dashing` · `player_casting` · `player_airborne` · `player_elevated` (standing on a prop) ·
`player_facing` · `player_in_area` {x,y,w,h level px} · `player_behind_cover`.
Self: `hp_below` / `hp_above` (0–1) · `phase` · `state` · `attacking` · `attack_phase` · `var_gte` / `var_lte` {name: n} ·
`time_in_state_gte` · `fight_time_gte` · `hits_taken_gte` (since the state began) · `hurt_within` (s) · `cooldown_ready` ·
`aggro` · `near_cover` (px). Others: `allies_gte` / `allies_lte` · `chance` (0–1). Plus `all` / `any` / `not` and every
level condition (`flag`, `has_item`, `sanity_lte`, …). An object with several keys means all of them.

### Actions
`goto` (state, `@attack`, `attack:<id>`) · `attack` (id, or a list to pick from) · `set` / `add` {var: n} ·
`say` / `bark` (string: a bubble over the enemy) · `heal` (fraction) · `invulnerable` (s) · `cooldown` {attack: s} ·
`face_player` · `aggro` · `sparks` {n, color} · `teleport` (anchor) · `push_player` {x, z} · `hit` (a hit spec, now) ·
`projectile` {speed, multiplier, aim, count, spread°, radius, life, color, ignores_cover} ·
`zone` {at, radius, delay, duration, multiplier, jumpable, ring, count, gap, tick} (a ground telegraph that fills, then
hurts; `jumpable` zones miss an airborne player) · `spawn` {enemy_type, count, at, spread, max_alive, ai, stats,
delay, stagger} (summons join the current encounter) · `die`.
Presentation (2026-12-12, Guardian): `shake` {amp, t} (screen shake + pad rumble) · `hitstop` (s) · `vfx` {frame | pick [frames] |
anim (frame-name prefix, played in order), dx, dy, jitter, life, fps, scale, yscale, ground} (pieces from the Guardian FX
kit `GFX`). Dash moves take `"walls": true` to stop at the arena edge like cover (`on_blocked`). Attacks may name a
`sprite` anim; `render.kind: "sprite"` draws a cast-atlas character (`cast`, `char`) with `state_anims` and per-phase
`attack_frames` (tell frames spread over the tell, the striking frame held for the active window), `keep_wreck` and
`clear_after` (seconds of death animation before the encounter clears). More keys and per-spawn looks: "Sprite looks" below.
Any level effect also works (`set_flag`, `clear_flag`, `start_dialogue`, `bark` {speaker, text}, `checkpoint`, …).
Any action can carry `"if"`.

`leave` takes the enemy out of the fight without dying (it counts as gone for the encounter).

### Non-lethal defeat (2026-12-19, `haven_tough`)
Enemy file: `"defeat": {"state": "give_up", "text": "He's had enough."}`. At 0 HP the enemy yields instead of dying: it can't be hit,
gives no kill credit, XP or on-kill effects, fires `yield` (allies get `ally_yielded`) and enters `state`. That state must lead to one
whose `on_enter` runs `{"leave": true}` (validator). Module `street_tough`: winded with hands coming up, backs away facing the hero, then runs to `anchor:escape`.

### Sprite looks (2026-12-21, Haven street toughs)
The look (`render`) is independent of the behaviour (`ai`). All keys are opt-in; reference block `content/enemies/haven_tough.enemy.json`,
reuse plan `design/bestiary/HAVEN_CRIMINAL_CAST.md`.
- **Per spawn**: an encounter spawn may carry `"render": {"char": "haven_tough_b"}`, merged over the enemy file's `render` for that
  one enemy. Never stats or behaviour.
- `attack_frames` keys are anim names: the attack's `sprite` if it has one, else the attack's own id, else `punch`.
- `state_anims` values: an anim name (loops), or `{"anim", "frames": [0, 0, 1], "once": true, "fps"}` for chosen frames; `once` spreads
  them over the state's duration.
- `stride`: engine px covered by one walk cycle. Walk frames then follow the ground covered, and play backwards when backing off.
- `flinch`: seconds the `hurt` anim shows after a hit (not during an attack). `spawn_sparks: false`: no arrival sparks.
- `projectile`: `{"frame": <kit frame>, "lift": px}` draws the shot as that picture, turned along its flight (Godot; the page keeps its glowing dot). `lift` is
  how much higher than the line it hits on it leaves the hand; it sinks within 140 px. Hits do not change.
- A spawn may name another `cast` too, not only another `char`; Godot loads it with the room.
- A cast without a `death` row holds its last `staggered` pose if killed: give it a non-lethal `defeat` or draw the row.
- Effect `enemy_anim`: `{"id": <spawn id>, "anim", "frame"}` poses an enemy while a cinematic or script runs (gestures before a fight);
  `frame` holds one frame, `"anim": null` ends it, and it always ends with the scene.

### Allegiance and disposition (2026-12-21, bestiary S04 v1 / S05 / S06)
Hostility is contextual (BESTIARY §1). An `ai` block may carry a **disposition**; without one the enemy is always hostile (every
enemy before 2026-12-21 is unchanged).
```json
"disposition": {
  "default": "neutral",                                   // hostile | neutral | afraid | friendly
  "rules": {                                              // an object, so a module or a spawn can patch or null one rule
    "hurt":     { "order": 10, "if": { "provoked": true }, "is": "afraid" },
    "startled": { "order": 40, "if": { "all": [ { "player_within": 120 }, { "player_speed_gte": 150 } ] }, "is": "afraid" } },
  "states": { "neutral": "graze", "afraid": "flee", "friendly": "greet" }
}
```
- Checked every frame: the first rule (by `order`, default 50) whose `if` holds wins, else `default`. Only **hostile** aggroes,
  attacks, shows Precognition intent and puts the room in combat. Turning non-hostile drops aggro, interrupts any attack and goes
  to `states[d]` (afraid defaults to `flee`, others to `start`); turning hostile aggroes and goes to `engage`. Event `disposition`.
- **Provocation**: any hit records the controlled hero (`provoked`, `provoked_by: "alex"`), then the rules run again at once.
- Conditions: `hero` (id or list: the controlled hero), `hero_warlock`, `provoked`, `provoked_by`, `disposition`,
  `player_speed_gte` (px/s: a running hero startles animals). Action `{"disposition": "afraid"}` pins one; `null` releases it.
- The hero switch is honoured live (D07 proposal): switch from Alex to Evan and a wolf stops trusting.
- Shared layers in `content/ai/`: `faction_beyond` (ignores warlocks unless attacked, the locked Book One rule; a rare exception
  is the spawn patch `{"disposition": {"rules": {"warlock_kin": null}}}`), `faction_imperial` (stands down for Sophetia),
  `faction_haven_civil` (works, defends itself), `wildlife_prey`, `livestock`, `ambient_bird`, `territorial`,
  `frightened_civilian`, and `canid_affinity` (Alex's rule; list it last in `use`).
- **Moves** `flee` (`speed`, `leave`: default true = runs off the room edge, fires `fled` and leaves the fight, no kill, no reward;
  false = scatters inside the room) and `follow` (`range`, `speed`, `leash`, `spread`: trails the hero inside the room).
  Followers don't fight yet (ally targeting, S07).
- **Ambient encounters**: `"ambient": true` on an encounter spawns its waves without `S.enc`, room lock or aggro: wildlife,
  workers, bystanders. Something in it that turns hostile still starts combat through its own aggro.
- Sanity pressure (S09) uses the existing `sanity` effect, which only ever reaches warlock heroes; guard it with
  `{"if": {"hero_warlock": true}}` when a non-warlock should get something else. Tick reactions run whatever the disposition, so
  a Watcher that ignores a warlock still unsettles one. No overlap cap yet.

### Guard (2026-12-21, bestiary S11)
```json
"guard": { "states": ["advance", "hold_guard"], "arc": "front", "reduce": 0.75, "break_after": 4, "break_state": "guard_broken",
           "reset_s": 2.5, "bypass": ["eldritch", "spell"] }
```
While in a guard state (not mid-attack) or after `{"guard": true}`, a hit from the side the enemy faces loses `reduce` of its
damage; flanking hits (`arc: "all"` guards everywhere) and damage types in `bypass` go through. Events `guarded` (each blocked
hit: hang a weight-0 counter on it) and `guard_break` (every `break_after` blocked hits within `reset_s` of each other; then
`break_state`). Applies to combo hits, Arts (`artDamage`) and assists; telekinesis throws are not guarded. Condition `guarding`.
Module `guard_fighter`.

### Vanish and emerge (2026-12-21, bestiary S12)
`{"hide": true}`: untargetable and invisible (no shadow, can't attack or hit; event `hidden`). `{"emerge": {"at": anchor,
"warn": 0.7}}`: a dark cue grows at the exit point for `warn` seconds, then the enemy appears there facing the hero (event
`emerged`). Turning non-hostile while hidden surfaces it in place. Condition `hidden`. Module `ambusher` (Stalker, Maw).

### Defeat looks and placeholders (2026-12-21, bestiary S02)
`render.death`: `fade` (default) · `collapse` (topples; with `keep_wreck` it stays as a dead pose: the deer) · `disperse`
(Beyond: stretches and fades, dark motes) · `shutdown` (machines: darkens and slumps). `render.kind` adds `beast` (quadruped)
and `bird` placeholders; `render.no_hp_bar` hides the small bar (animals, bystanders). `say` takes a list (one line at random).

**Anchors** (`at`, `to`): `player` · `self` · `home` (spawn point) · `behind_player` · `front_of_player` · `cover` (far
side of the nearest cover) · `anchor:<id>` (encounter `anchors`, then the room's `spawns`).

## Encounters (level JSON)
All optional; without them an encounter behaves exactly as before.
```json
"encounters": [{
  "id": "ai_foreman", "lock_room": true,
  "anchors": { "gantry": { "x": 1350, "y": 205 } },
  "waves": [
    { "spawns": [ { "enemy_type": "test_boss_foreman", "pos": {...}, "boss": { "name": "The Foreman" },
                    "ai": { "vars": { "speed_mult": 1.1 }, "add_reactions": [ ... ] },
                    "stats": { "hp_mult": 1.5, "attack_mult": 1.0 }, "start_state": "idle", "delay": 1.0 } ] },
    { "when": { "alive_lte": 1 }, "stagger": 0.8, "spawns": [ ... ] },
    { "manual": true, "spawns": [ ... ] }
  ],
  "reactions": [ { "on": "wave", "wave": 1, "do": [ { "bark": { "speaker": "narrator", "text": "..." } } ] } ],
  "reset_effects": [ { "clear_flag": "..." } ],
  "on_clear": [ ... ]
}]
```
- Waves without `when` spawn at the start (as before). `when` waits for an encounter condition: `alive_lte`,
  `elapsed_gte`, `wave_cleared` (index), `boss_hp_below`, or any level condition. `manual` waves spawn only from a
  reaction's `spawn_wave`. The encounter isn't cleared while a non-manual wave is still waiting.
- Encounter reactions: `start` · `wave` (with `"wave": n`) · `enemy_died` · `tick` · `clear`; `do` takes level effects
  and `spawn_wave`. They fire once unless `"once": false`.
- `boss` on a spawn shows the boss bar (name, HP, phase ticks).
- Knockout during an AI encounter (any level): its enemies are removed, its trigger re-arms and `reset_effects` run,
  so flags used inside the fight (a lever, a one-shot signal) reset with it.

## Environment
- **Cover** is any solid prop or collider with `blocks_drone: true`. It stops dashes (`blocked` → e.g. "stuck"),
  projectiles (`shot_blocked`), and drives `player_behind_cover`, `near_cover` and the `cover` anchor.
- **Height**: `player_elevated` (on crates), `player_airborne` (mid-jump), jumpable zones.
- **Level state**: triggers set flags, AI conditions read them. Pattern for a one-shot environmental event (the test
  level's breaker): the trigger sets `<signal>` + `<used>`; the boss has
  `{ "on": "tick", "if": { "flag": "<signal>" }, "do": [ { "clear_flag": "<signal>" }, { "goto": "overloaded" } ] }`;
  the encounter's `reset_effects` clear both.

## Recipes
- **New enemy from existing parts**: `python tools/new.py enemy rust_hound`, set `"ai": { "use": ["melee_brawler"] }`,
  then override only what differs (`"attacks": { "lunge": { "cooldown": 1.5 } }`).
- **One tougher copy in one fight**: put `"ai": { "vars": { "damage_mult": 1.2 } }` and `"stats": { "hp_mult": 1.5 }`
  on that spawn. The enemy file is untouched.
- **A counter to dash spam**: an attack with `weight: 0` plus a `player_dash` reaction that starts it (`cooldown`!).
- **Punish window after a charge into a wall**: `dash` with `on_blocked: "stuck"`, and a `stuck` state that lowers
  `armor_mult` in `on_enter` and restores it in `on_exit`.
- **Summon at 50%**: a phase with `when: {hp_below: 0.5}` and `goto` a state whose `on_enter` has `spawn`.
- **Boss that won't be stun-locked**: `"use": ["boss_rules"]` (half-length staggers, 4 s immunity after each).

## Act II components (2026-12-25)
Eleven reusable modules (wards, support casters, flyers, commanders, sparring, false images, two-phase mounts, exhaustion windows,
shared factions) plus new moves, conditions and actions. Reference: `act2-systems.md`. The `test_*` enemies that use them are
fixtures with placeholder looks and numbers; they are not the named characters.

## Adding to the engine
New move types, conditions or actions are one entry each in `AI_MOVES`, `AI_CONDS` or `AI_ACTS`. Add the name to the
matching set in `tools/ai_checks.py` and a line in this doc. Enemy art: `render` picks a placeholder (`figure`,
`brute`, `orb`, or `drone` for flyers) until a sheet exists; `state`/`anim` names are what a sheet's rows will map to.

## Series bestiary
Book One AI pass (2026-12-21): 42 enemy files and 23 new modules; the roster map is `design/bestiary/AI_PASS_2026-12-21.md`.
Playable: title menu → **Test: enemy AI & boss**, walk west from the yard into the **bestiary pen** and step on the markers by the entrance to play Evan, Alex or Sophetia.
Probe: `tests/regression/bestiary_ai.js`.
The approved enemy roster for all five books is `design/bestiary/BESTIARY.md` (lore rules in its §1). Its
`enemy_catalog.json` is a planning aid, not a registry. `design/bestiary/README.md` maps each entry to runtime ids,
modules and art, and lists the engine systems (S01–S19) and the ordered backlog the roster needs.

## Open (for the author)
- All example stats and timings are placeholders; there's still no enemy stat curve in `stats.md`.
- Boss anti-stunlock: `boss_rules` uses resist 0.5 and a 4 s cooldown as a draft answer to the OPEN question in `combat.md`.
- Whether `construct_drone` moves onto this system (it would need its probes in `v4_acceptance.js` rewritten).
- Real enemy sprite sheets; enemy XP (still 0 everywhere).
