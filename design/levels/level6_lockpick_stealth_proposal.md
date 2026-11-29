# Level 6 — Lockpick handler and reusable stealth: engineering proposal

Status: PROPOSAL for author review (2026-11-29). Nothing here is implemented or locked. No timings, ranges, thresholds,
costs, controls or consequences are approved; every number below is a placeholder slot, not a value. The hospital
layout, detection parameters, evidence and mission conclusion are designed separately.

## 1. What exists today (inspected in `engine/prototype/index.code.html` and `content/`)

| Area | Current state |
|---|---|
| Utility dispatch | `useUtility(uid, target)`: refuses `not_owned` (hero lacks the utility), then looks up `UTIL_HANDLERS[uid]`; the table is empty, so every call returns `no_handler`. Nothing calls `useUtility` and no key is bound to it. |
| Lockpick data | `content/utilities/lockpick.utility.json`: owner `rose`, intent "Opens locks." (locked), `handler_status: open`. Rose has no resource. |
| Interaction chain | `use()` (E / X / Enter): nearest NPC → `S.atInspect` (an `on: interact` trigger whose area the hero stands in) → `S.atDoor` (exit; locked exits bark `locked_bark`) → legacy "things". Exits lock with `locked_if` conditions. |
| Persistence | Only flags, inventory, marks, per-character state and the checkpoint are saved; scripts and room runtime state never are. A door unlocked by a flag stays unlocked after reload for free. |
| Stealth | None. No awareness, sight, noise or suspicion model anywhere; `rose_stealth` tree is empty ("No awareness model yet."). The perception controller is presentation only (Sanity), unrelated. |
| Restriction | New opt-in `disabled: ["offense"]` (this integration) blocks attack, Arts, toggles and assists; movement, jump, dash, interact and utilities stay. |
| Art ready | `rose_atlas`: `lockpick_ready` (4), `lockpick_loop` (8), `lockpick_recover` (4), `crouch_idle` (6), `crouch_walk` (8), `stealth_stop` (4), `listen` (4), `alert` (4), `low_cover` (4), `stealth_interact` (2). Missing: door-free lockpick success/interrupt, alert FX as a separate sprite, lock-state props. |

## 2. Lockpick (proposal)

**Principle:** a contextual action on data-declared locks, reusing interact; opens compatible game locks only.

Data (level JSON, opt-in; absent = today's behaviour):

```json
"lock": {"id": "l6_supply_cabinet", "kind": "pickable", "unlock_flag": "l6_lock_supply_cabinet",
         "pick": {"duration_s": "OPEN", "noise": "OPEN"}, "on_unlock": [ ... effects ... ],
         "locked_bark": "...", "wrong_kind_bark": "..."}
```

- Placed on an exit (beside `locked_if`) or on an `on: interact` trigger / container prop.
- `kind`: `pickable` (Lockpick works) | `key` (needs `has_item`) | `pass` (staff pass rules) | `story` (scripted only).
  Lockpick never opens `key`, `pass` or `story` locks: no bypass of keys, the staff pass or story gates.
- The lock's open state IS `unlock_flag`, so the existing `locked_if: {"not_flag": ...}`, saves and reloads work unchanged.

Behaviour:
1. Standing at a `pickable` lock while the controlled hero owns `lockpick`: the interact prompt reads "Pick lock".
   Other heroes (or Rose at a non-pickable lock) get the lock's bark; nothing else happens.
2. `UTIL_HANDLERS.lockpick(lock)` starts a short progress action: pose `lockpick_ready` → `lockpick_loop`, an abstract
   progress ring at the lock (no lock simulation, no minigame).
3. Interruption: movement input, taking damage, a dialogue/script starting, leaving the area, or (once stealth exists)
   being seen at a configured suspicion state. Result: `lockpick_recover`, lock unchanged, no cost, retry allowed.
4. Success: `set_flag unlock_flag` + `on_unlock` effects; `lockpick_recover`; door/container prop switches state via the
   existing prop `states` (`if: {"flag": ...}`). Persistent; never re-locks.
5. Optional `noise` event on start/loop (feeds §3 when it exists).

Open decisions (author): hold-to-pick vs tap-and-wait; duration(s); whether picking emits noise; whether a dedicated
utility key is wanted in addition to contextual interact (current controls: E/X/Enter interact, C switch, Q toggle,
1–6 Arts); door-free success/interrupt frames vs a synchronized door prop.

Tests (when implemented): compatible / incompatible / wrong-character targets; start, complete, cancel by each
interrupt; repeat after success; reload before and after; `key`/`pass`/`story` locks refuse; no item, resource or
mark change; works with and without `offense` disabled.

## 3. Reusable stealth (proposal)

Opt-in per level (`"stealth": {...}`) and per room; all parameters in data, none chosen here.

- **Observers:** NPCs/props with `"observer": {"facing", "cone": "OPEN", "range": "OPEN", "eye_h", "patrol": [...],
  "zones": [...]}`. Patrols reuse NPC wander/walk animation (`walk_anim` exists).
- **Sight:** logical, in floor space (x, depth z) plus height, against `colliders` and props marked `"occludes": true`.
  Independent of sprite overlap, draw order and camera zoom (same separation the Alpha camera already keeps).
- **Noise:** abstract events (run, land, lockpick, door) with a radius slot; walking/crouching quieter (values OPEN).
- **Suspicion:** per observer, `unaware → suspicious → investigating → alerted`, decays back. Brief sightings and small
  mistakes recover. State shown over the observer (icon + small animation; the board's alert marks become this FX);
  accessible (shape, not colour alone).
- **Permissions:** zones tagged `public | staff | restricted`. Carrying `staff_pass` makes Rose unremarkable in `staff`
  zones (social stealth), never in `restricted`; restricted doors stay `pass`/`key`/`story`/`pickable` locks per §2.
- **Rose's posture:** a crouch toggle using `crouch_idle`/`crouch_walk` (+ `low_cover` behind cover props, `listen` as an
  idle). Needs a key; proposal: a free key (e.g. V or Ctrl), author to confirm.
- **Recovery:** noncombat (e.g. escorted out / reset to the room's entry or last checkpoint). No mandatory combat, no
  takedowns, no permanent cost. Exact consequence OPEN.
- **Save:** suspicion and observer positions are never saved; a reload resets the room (scripts already work this way).

Engine shape (small, opt-in): `updStealth(dt)` called next to `updTriggers` only when the level has `"stealth"`; new
conditions `seen_by`, `suspicion_gte` and effect `noise` for authored beats; F-key debug overlay of cones and occluders
like the existing F9 camera/collision overlay. Earlier levels: no change (regression baseline must stay identical).

## 4. Prototype plan (if approved)

A synthetic test level `test_level6_systems` (like `test_level5_systems`; title menu "Test: Level 6 systems"), one or two
rooms reusing Level 5 clinic kit: a pickable cabinet, a key door, a pass door, a story door, one stationary observer
with a cone, one patrolling observer, one occluding cart, a staff zone and a restricted zone. Probe
`tests/regression/level6_systems.js` for §2 and §3 tests. Not a hospital layout and not canon.

## 5. Not decided here (author)

Hospital entry and route, rooms, guard placement, detection values, alarm consequence, evidence, record-room content,
the mission's end and the next on-page events; Lockpick timing/controls; crouch control; whether Rose's
"reconnaissance" idea becomes anything (it is not an existing ability).
