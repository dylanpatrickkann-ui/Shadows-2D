# Encounter persistence (Phase 7A)

> Brought over from the unmerged branch `phase7a-runtime` on 2026-12-25. Differences here: an encounter **without** `persistence`
> is not recorded as cleared (so older levels are unchanged), checks live in `tools/act2fx.py` and `tools/validate.py` (there is no
> `runtimefx.py` on this branch), and the Studio's encounter-state override was not re-tested.

An encounter's clear is recorded so that bosses and hub fights behave predictably on revisits, rewards are never paid
twice, and quests, events, the Studio and the campaign tools can read it. Runtime `engine/shared/encounterfx.js`
(pure; inlined by the build), checks `tools/runtimefx.py` (`python tools/runtimefx.py encounters` lists every encounter).

## Room master fields (encounters[], all optional)

| Field | Values | Meaning |
|---|---|---|
| `persistence` | absent (legacy) | Unchanged pre-7A behaviour: may start again whenever its trigger fires; `on_clear` runs on every clear. The clear is not recorded on this branch. |
| | `once` | Nonrepeatable: once cleared it never starts again on ordinary revisits. |
| | `repeatable` | Starts again after a clear (arenas, practice). |
| | `resettable` | Like `once`, but re-armed by `{"encounter": {"reset": "room/id"}}` or `reset_on`. |
| | `permanent` | Like `once`; nothing resets it (bosses, set pieces). |
| `rewards` | effect list | Paid exactly once per save, whatever the mode. Prefer this over rewards in `on_clear`. |
| `reset_on` | `["level_start"]` | Resettable only: a level start or hand-over re-arms it. Loading a save never does. |

## State: flags only

`enc:<level>:<room>:<id>:cleared` and `enc:<level>:<room>:<id>:paid` in `S.flags`. The existing save, checkpoint,
hand-over and roster code carries them, so there is no second encounter database. Checkpoint rollback follows the
existing rule: reloading a checkpoint restores the saved flags and the saved wallet together, so a fight cleared after
the checkpoint is unstarted again and its reward is not in the restored wallet either (no duplicate is possible).

Derived states: `unstarted`, `active` (running now), `cleared` (once), `repeatable`, `resettable`, `completed`
(permanent). Condition: `{"encounter": {"room", "id", "state"}}` (`state` defaults to cleared; "cleared" matches every
cleared mode). Effects: `{"encounter": {"reset": "room/id"}}` (resettable only), `{"encounter": {"clear": "room/id"}}`
(scripted resolution: records the clear and pays rewards once).

`startEncounter` refuses an encounter whose state does not allow a start (logged as `encounter_refused` in the cinematic
diagnostics). Quest objectives (`defeat`, `clear_encounter`, `survive`, `protect`) still complete on the
`encounter_clear` hook; a quest condition on the persisted state stays true after reloads.

## Studio

Playtest configurations accept `encounter_state` `{key: state}` (key = `enc:<level>:<room>:<id>`): it overrides the
derived state through `S.debug.encounters` (for inspection or forcing a start) without touching flags; `S.debug`
sessions never save. `playtestState()` lists every encounter with its mode, state and payment.

## Migration of existing content

All shipped encounters are legacy (no field), so nothing changed in play. `tools/runtimefx.py` warns about boss
encounters without persistence and about `rewards` on legacy encounters; choose `once` or `permanent` when the
level is next touched (content decision; Level 1's two drone fights are guarded by flags already).
