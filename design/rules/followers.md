# Followers and escort / protect objectives (Phase 7A)

> Brought over from the unmerged branch `phase7a-runtime` on 2026-12-25. `tests/integration/phase7a_scenarios.js` stayed there; the
> checks here are `tests/act2/act2_modules_node.cjs` and `tests/regression/act2_systems.js`. Fights that need the people kept safe
> use the encounter objectives in `act2-systems.md`.

A **follower** is a story NPC who walks after the controlled character: Rose in the Act II prelude (2.08, Alainne),
escorts, guided walks. A follower is **not** a party member: never controllable, no combat statistics, never in
`S.party`, never in the party menu, and it does not fight by default. A level may explicitly author temporary combat support for existing room NPCs using an encounter's Godot-only `support` block (see content-format.md); this is not a persistent follower or controllable party slot. Runtime `engine/shared/followfx.js` (pure steering and
bookkeeping); the engine owns the NPC object (existing drawing, animation, talk, cinematic actor code).

## Effects (`follower`)

| Effect | Meaning |
|---|---|
| `{"add": npc, "distance"?, "speed"?, "transitions"?, "if"?}` | The NPC (by id, from any room of the level) starts following. `distance` / `speed` in room JSON px (defaults 48 runtime px ≈ 33 JSON px; the hero's walking speed). `transitions`: `true` or a list of room ids it may enter with the leader (default: none). `if`: availability condition: while false it holds where it is. |
| `{"follow": npc}` / `{"wait": npc}` | Resume / hold position. |
| `{"goto": npc, "room"?, "marker" \| "x","y"}` | Walk to a named marker (room `markers`, else a spawn) or a point, then wait; fires `follower_arrive {npc, room, marker}`. |
| `{"place": npc, "room", "marker" \| "x","y"}` | Scripted separation: put it there (waits). |
| `{"dismiss": npc}` | Stops following; stays where it stood as an ordinary NPC (never deleted). |

Conditions: `{"follower": {"id", "state", "room", "with_leader"}}` (states follow, wait, goto, separated, dismissed;
`none` = never added). Triggers (events, quests): `follower {npc, event}`, `follower_arrive {npc, room, marker}`.

## Behaviour

- **Movement**: straight steering to a slot behind the leader; along an obstacle it slides in depth to get round it.
  Pinned or making no progress for 1.2 s (narrow passages), or more than 520 px behind, it **rejoins** at the nearest
  free slot behind the leader. No pathfinding, no squad AI.
- **Room transitions** only where explicitly permitted (`transitions`): it arrives with the leader (`follower_arrive
  {npc, room}`). Otherwise it stays behind as `separated` and **reunites** when the leader walks up to it.
- **Cinematics and scripts** have temporary control: while a cinematic runs the follower does not move; whatever moved
  the NPC object (a cinematic's restore, a script, the Studio) wins afterwards.
- **One instance, never lost**: `folSync()` is the only code that moves NPC objects between rooms; every follower id has
  exactly one NPC object, in its record's room. Dismissed followers remain where they stood.
- **Saves and checkpoints**: records are saved (`followers`) and restored to the same room, place and state. A level
  hand-over brings along only followers in `follow` with `transitions: true` (placed with the leader); others are
  reported (`follower_left_behind`), never silently dropped.

## Escort and protect (QuestFX objective types)

- `escort` `{"target": {"npc", "room", "marker"?}}`: completes on `follower_arrive` with those values (the follower
  arriving in the room with the leader, reaching a `goto` destination, or walking into a named marker's radius while
  following). Intermediate checkpoints = several escort objectives ordered with `requires`.
- `protect` `{"target": {"npc", "room", "encounter"?}}`: completes on the encounter clear **only while the follower is
  with the leader** (guard `{"follower": {"id", "with_leader": true}}`). There is no NPC health in the engine and none
  is invented: survival and failure are explicit authored conditions.
- Objective failure: `fail_if` (condition) + `on_fail` (effects). With `retry: true` the objective stays open and
  `on_fail` runs once per failure (recovery, e.g. `{"follower": {"follow": npc}}`, `{"encounter": {"reset": ...}}`);
  without it the quest fails, which needs `can_fail` (only where designed). Generic guard: `while` on any objective.

## Rose (Act II prelude, 2.08) requirements covered by the fixture

`tests/integration/phase7a_scenarios.js` (noncanonical `zz_it_rose`): follows Alex through a two-room hub, waits at a
door, goes to a named marker, is left behind where a room is not permitted (the tavern case) and reunites, holds while
her availability condition is false (the fake-hostage act can gate her), is moved by a cinematic, survives checkpoint
reloads and room transitions as one instance, and is escorted / protected by a quest with a retry. The real 2.08 scene
still needs its brief, dialogue and room data (unit blocked on A1).
