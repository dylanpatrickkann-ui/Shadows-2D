# Infrastructure Phase 6C: campaign orchestration (2026-12-08)

Builds on 6A and 6B ([phase6a_report.md](phase6a_report.md), [phase6b_report.md](phase6b_report.md)). Rules and formats:
`design/rules/narrative.md` "Campaign" and "AI context, patches and the task router". Tracker: track `narrative`.

## Summary

The campaign is now a **derived model** (`tools/campaignfx.py`) over the campaign file, the levels' own hand-overs, the
production register when it exists, quests, story power grants and an explicit list of open author decisions. The model
also gives production status (corrected by what is actually built and tested), continuity checks taken only from
approved or canon sources, and a **deterministic, bounded progression search** that proves each level's end reachable or
impossible, finds softlocks and repeatable rewards, and lists what still needs a human playtest. The Studio gained
**Campaign** and **Playtest** tabs. ChatGPT and Claude get compact **task briefings** (`./shadows task context`),
**context packages** and revision-checked **structured patches**. The pre-existing "untouched content validates" failure
is fixed.

## Delivered

| Brief item | Where | Status |
|---|---|---|
| 13 Campaign data model | `tools/campaignfx.py model`, `design/gdd/production/open_decisions.json` | done (register: PR #16 not merged) |
| 14 Studio Campaign Editor | `tools/room_editor/modules/campaign.js` (Campaign tab), `/api/campaign/*` | done (read-only by design) |
| 15 Continuity validation | `design/adaptation/continuity_rules.json`, `campaignfx.continuity` | done |
| 16 Automated progression testing | `campaignfx.Sim`, `./shadows campaign simulate [--chain]` | done |
| 17 Advanced playtest controls | Playtest tab, `bridge.js playtest*`, engine `S.debug` guards, `design/playtest/` | done |
| 18 AI context packages and patches | `tools/narrative_context.py`, Studio "Import patch" / "Export AI context" | done |
| 19 AI task router | `tools/task_router.py`, `tools/task_routes.json` | done |
| 20 CLI, schemas, registries, build | `./shadows campaign|task|narrative`, build target `campaign_report` (manual), suites, registry | done |
| 21 Existing test failures | validator gap fixed, prologue item ids fixed; 2 Level 3 probes still blocked | partial |

## Progression search on the real campaign

`./shadows campaign simulate` (all non-test levels, 20,000-state bound, ~1.6 min):

| level | verdict | states | shortest path |
|---|---|---|---|
| prologue_party | proven reachable | 66 | 2 steps |
| level1_errand | proven reachable | 42 | 12 |
| level2_breakfast | proven reachable | 21 | 2 |
| level3_arkham_park | proven reachable | 7,400 | 9 |
| level4_sneaking_out | proven reachable | 72 | 15 |
| level5_the_study | proven reachable | 10,499 | 18 |
| interlude_01_blue_rose, level6_infiltration, hospital_awakening, emera_drone_bay, opening | proven reachable | 2–1,809 | 1–7 |

No softlocks, no repeatable rewards, no quest-tick inconsistencies. The three Level 3 quests are completable (optional;
the level can end without them, as designed). Two model refinements were needed to make Level 5 tractable without losing
soundness: flags that no condition reads are left out of the search key, and "seen this line" flags local to one dialogue
are merged only when a three-valued analysis shows they hide no state change (the fixture's refusal softlock is caught
because its flag does hide one).

## Task router measurements (`./shadows task measure`)

| task | briefing | manual workflow (documents + masters) | ratio |
|---|---|---|---|
| dialogue `arkham_kit_dialogue` | 6.7 KB (~1.7 k tokens) | 145.6 KB (~36 k tokens) | 4.6% |
| quest `arkham_last_mile` | 6.7 KB | 138.3 KB | 4.9% |
| encounter `test_enemy_ai/ai_yard` | 6.7 KB | 144.6 KB | 4.7% |
| campaign | 5.0 KB | 107.3 KB | 4.7% |

Context packages: 7–17 KB per task (dialogue 9 KB, quest 10 KB, encounter 11 KB, hub 17 KB, campaign 7 KB).

## Engineering notes

- **Engine changes:** `saveGame()` refuses while `S.debug` is set; `hurtPlayer` honours `S.debug.invuln`; the quest
  runtime's 5 Hz tick moved to the top of `step()`, so it also runs while a conversation or a utility modal is open; a save
  migration maps the prologue's old `ichor` inventory id to the registered `ichor_vial` / `ichor_half_vial`. Regression
  harness: 0 unexpected differences.
- **Playtest isolation:** the bridge wraps `cond` / `evHook` only for the session (to log them) and restores the engine's
  own functions on stop; the e2e test checks that the function names are restored, `S.debug` is gone, `localStorage` is
  unchanged and no content file changed.
- **Register:** PR #16's `units.csv` is read when present, with the same columns; tests use a fixture register. Status is
  never upgraded past the evidence (no level → not implemented; no probe → not tested).
- **Studio load:** the Campaign tab loads its model on first open (the derived model runs continuity checks); loading it
  at start-up slowed the threaded server enough to expose a race in the Director e2e test (its staging overlay reattaches
  after a hot reload). With lazy loading the Director e2e passed 4/4 consecutive runs.

## Item 21: existing test failures

- **Fixed:** `tests/validator/test_v4_rules.py` "untouched content validates" (strict mode). Two engineering defects, no
  expectation changed:
  1. the validator did not count atlas cast actors and NPC sheets as valid NPC `character` ids, which
     `content-format.md` documents (30 ambient people in Levels 1–2);
  2. the prologue dealer gave an unregistered item id `ichor`. It now gives the registered `ichor_vial` / `ichor_half_vial`
     (names and descriptions unchanged); the rooftop check no longer needs the stray id; saves migrate.
- **Still blocked (author decision):** Level 3 probes "every room composes from a Haven recipe with a grade" and
  "existing rooms: no lighting pass". The tower lobby's painted plate and lighting are recorded as approved
  (`design/levels/arkham_tower_lobby.md`); no approval record was found for the painted `tim_apartment` / `flyer_lane`
  plates or `tim_apartment`'s lighting, so the probe expectations were not changed.

## Tests

| Suite | Result |
|---|---|
| `tests/campaign/test_campaign.py` (new: model + register evidence, continuity on deliberately invalid content, softlock / impossible / reward / quest fixtures, real levels, route transition, packages, patches, router) | 17/17 |
| `tools/room_editor/test_campaign_e2e.py` (new; acceptance 12, 13, 15, 16, 18) | 21/21 |
| Studio e2e (dialogue 30, quest 31, director 38, studio 59, editor 32, workbench 18) | all pass |
| `./shadows test` quick suites | **12/12** (the validator-rules suite passes for the first time since Phase 3) |
| Engine regression harness | 0 unexpected differences; only the 2 blocked Level 3 probes fail |
| `python tools/validate.py --strict` | OK |

Acceptance (brief): **12** the campaign graph reflects the campaign file and the levels' hand-overs · **13** planning
records stay distinguishable (indicator, never injected, register rows never become levels) · **14** continuity checks
flag deliberately invalid progression (party, act, banned text, power before unlock, unguarded reward) · **15**
representative softlocks, impossible ends and uncompletable mandatory quests detected · **16** debug playtest state
isolated · **17** AI packages compact and task-specific · **18** patches with a stale revision rejected · **19** router
briefings relevant and ~5% of the manual context · **20** `narrative_reports` and `campaign_report` targets, registry ·
**21** existing gameplay, cinematics and character systems unchanged (harness, Studio e2e).

## Incomplete or deferred

- Unit-level campaign data (books / acts / routes / hubs) waits for PR #16; the Campaign tab shows implemented levels
  until then.
- The progression model approximates minigames (success), combat (win), scripted movement and timing; these are listed
  per level as manual-playtest items. Area triggers are modelled as optional walks.
- Playtest "encounter state" covers starting an encounter; marking encounters cleared needs an engine field.
- The campaign report target is manual (about two minutes).

## Blockers and author decisions

Open, listed in `design/gdd/production/open_decisions.json` and never resolved by the tools: fifteen-hub interleaving,
mandatory first-hub quests, the blindfold trial, Rose's lockpick doors on the Book One route. Also: approval of the Level 3
painted plates and lighting (item 21), the [P] tag on the Level 3 quest masters, and the approved renames still open in
player text (Pomni Park, Ted, dollars), reported by the continuity checks.

## Continuation handoff

Next work, if resumed: merge PR #16, then run `./shadows campaign progress` and `./shadows campaign check` to fill unit
status; author the first hub's quests as planning records with `./shadows world template quest …`; add an engine
follower mechanic before exposing escort / protect objectives. Relevant files: `tools/campaignfx.py`, `tools/questfx.py`,
`engine/shared/questfx.js`, `design/rules/narrative.md`. Required tests: `./shadows test --full`,
`python tests/regression/harness.py run`.
