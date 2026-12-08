# Infrastructure Phase 6B: quest, encounter and exploration framework (2026-12-08)

Builds on 6A ([phase6a_report.md](phase6a_report.md)). Rules and formats: `design/rules/narrative.md` "Quests",
"Encounters, interactions and exploration", "Templates". Tracker: track `narrative`.

## Summary

A data-driven quest format (`shadows2d.quest/1`) runs on a small pure runtime (`engine/shared/questfx.js`) whose only
state is namespaced story flags, so saves, checkpoints, roster hand-overs and reloads carry quests with no second
progression store. A Python mirror (`tools/questfx.py`) validates, previews journals and feeds the 6C simulator; 30
conformance checks run on both, the engine side with the engine's own `cond()`. The Studio gained **Quests** (graph,
stages, objectives, alternatives, journal preview, templates) and **Encounters** (encounters from registered enemies in
the live room preview, utility interactions with owners, an exploration overlay). The three integrated Level 3 side quests
are described as quest masters over their existing flags, without changing how they play.

## Delivered

| Brief item | Where | Status |
|---|---|---|
| 5 Unified quest definitions | `content/quests/`, schema `tools/schemas.py`, `tools/questfx.py` validation | done |
| 6 Objective primitives | 16 types backed by existing mechanics; protect / escort refused (no engine mechanic) | done (2 deferred) |
| 7 Quest state management | `engine/shared/questfx.js` + engine hooks (`cond`, `runEffects`, `evHook`, `evNpc`, step poll) | done |
| 8 Studio Quest Editor | `tools/room_editor/modules/quests.js`, `server.py /api/quest/*` | done |
| 9 Encounter designer | `tools/room_editor/modules/world.js`, `tools/worldfx.py` | done |
| 10 Environmental / utility interactions | `worldfx` interaction catalog + findings; Studio interaction authoring | done |
| 11 Exploration and discovery authoring | exploration points + overlay (`bridge.js drawExplore`) | partial (discovery rewards [P]) |
| 12 Templates | `tools/world_templates.json` (13 quest, 3 encounter) | done (escort unavailable) |
| CLI, build, AI registry | `./shadows quest|world`, `narrative_reports` target adds the quest report, quests in `registry/narrative.json` | done |

## Engineering notes

- **Engine changes:** `/*@include engine/shared/questfx.js*/`, `QUESTS` injected (planning records filtered by the build),
  `cond` cases `quest` / `objective`, effect `quest`, `evHook` and `evNpc` forward to the quest runtime, a 5 Hz poll in the
  step loop (skipped in previews), `encounter_clear` also reports the encounter id, the vocabulary gains the `quest`
  effect, conditions and the `quest` event trigger. Regression harness: 0 unexpected differences.
- **Idempotence:** completion sets `done` first and pays only if `paid` is unset; the e2e test runs the completion effect
  three times (including a forced one), ticks again, and reloads: one payment.
- **Re-entrancy:** setting a quest flag fires the `flag` trigger, which can progress other quests; the hook has a depth
  guard and the lifecycle is monotonic, so it converges.
- **Failure only where designed:** the runtime refuses `fail` unless `can_fail`; the validator refuses `fail_if` /
  `on_fail` / fail effects without it.
- **Level 3 masters** observe existing flags with `rewards: []` and `notify: false`. The ids are global, so The Forgotten
  Towers quest is `arkham_forgotten_towers_quest` (the item owns `arkham_forgotten_towers`).

## Findings on existing content (not changed)

- `level6_infiltration`: two exits use Rose's lockpick (`staff_corridor`, `records_corridor`) on a Book One route
  (Book Two utility). Reported for an author decision, per the approved interaction rules.
- The three Level 3 quest masters are tagged [P]: the quests are integrated provisional content; the author should confirm.

## Tests

| Suite | Result |
|---|---|
| `tests/questfx/test_questfx.py` (new: conformance, validation, templates, graph, Level 3 quests through their real dialogues) | 14/14 |
| `tests/questfx/questfx_node.cjs` (engine runtime + engine `cond`) | 30/30 |
| `tools/room_editor/test_quest_e2e.py` (new; acceptance 5–11 in the Studio and inside the engine page) | 31/31 |
| `tools/room_editor/test_dialogue_e2e.py` / `tests/narrative` | 30/30 / 22/22 |
| Engine regression harness | 0 unexpected differences; only the 2 pre-existing Level 3 probes fail |
| `python tools/validate.py` | OK |

Acceptance (brief): **5** sequential, parallel and alternative objectives (vectors + editor) · **6** progress survives save
and checkpoint restoration (engine page: `serialize` / `loadGame`, checkpoint rollback) · **7** rewards and completion
effects exactly once · **8** quest items cleaned up (with evidence archiving and ownership transfer) · **9** encounters
authored from registered enemies in the room preview · **10** utility interactions authored as the existing handlers'
data, Book Two utilities flagged · **11** templates produce unique, valid references.

## Incomplete or deferred

- Protect / escort objectives and the escort template: no follower or NPC-health mechanic in the engine.
- Discovery rewards, counters and placements: [P] (`book-one-discovery-placement.md`); only the overlay and findings exist.
- Quest journal UI inside the game: the engine shows toasts; the journal is previewed in the Studio (approved journal UI
  needs its own menu work).
- Encounter spawn facing: the encounter format has `enter_from`, not a facing key; the designer shows `face` when present
  but the AI turns toward the player on its own.

## Blockers and author decisions

- Rose's lockpick doors on the Book One route (above).
- Approval of the three Level 3 quest masters' [P] tag.
