# Infrastructure Phase 6D: integration, reconciliation and stabilization (2026-12-09)

Consolidates Phases 6A–6C ([6A](phase6a_report.md), [6B](phase6b_report.md), [6C](phase6c_report.md),
[audit](phase6_audit.md)) and the Book One production register (PR #16) on current `main`. Integration branch:
`integration/phase6d`. Status per item: [studio_tracker.json](studio_tracker.json). Author decisions:
[decisions.md "Still open"](../gdd/decisions.md). No new narrative content, gameplay rules, balancing values or art.

## 1. Branches and commits integrated

| PR | Branch | State found | Relationship | Integrated as |
|---|---|---|---|---|
| #20 Phase 6A | `infrastructure/phase6a-narrative` (`4f5cef0`) | open, CI green | base `main`@`98f5668` (17 behind) | `28fa2da` (cherry-pick, clean) |
| #21 Phase 6B | `infrastructure/phase6b-quests` (`03bf081`) | open, **studio CI failed** | stacked on #20 (one commit) | `6483043` (clean) |
| #22 Phase 6C | `infrastructure/phase6c-campaign` (`7f8770c`) | open, CI green | stacked on #21 (one commit) | `3ed4e5d` (clean) |
| #16 register | `design/production-register` (`038192a`, `041380d`) | open, 41 behind | independent of #20–#22; #22 reads its `units.csv` when present | `d1e621d` = `038192a`; `041380d` **not** integrated (section 4) |

None was merged or superseded. `main` had moved 17 commits (bestiary and boss design only); none touches a Phase 6 file,
so the stack applied without conflicts. Phase 6D commits: `be78cd6` (Studio race), `725eefe` (register), `7250db7`
(integration tests, CI), `25c7ab0` (regression triage), `b24f8df` (router, guide, protocol), `5b70278` (tracker,
decisions, AI context), plus this report.

## 2. Conflicts and duplicates checked

| Check | Result |
|---|---|
| Merge conflicts | none (no file overlap between the stack and `main`'s new commits) |
| Duplicate implementations / state stores | none: dialogue, quests, events, cinematics, encounters and campaign all use `S.flags` (namespaced `quest:` / `utility:` keys), `S.seen`, `S.inv`, `S.marks`, `S.party`/`S.rosters`; abilities re-derived from flags (`syncStoryGrants`). Verified by integration check D ("no second progression store in the save") |
| Schema changes | additive (quest schema 6B; register/decision files 6C); validator strict OK |
| CLI | one front end; `world template` crashed without arguments: fixed (usage / one-line errors) |
| Event handlers | one `evHook` path feeds QuestFX and events; depth-guarded re-entrancy (6B) |
| Studio modules | 13 modules, no overlapping tab or bridge state; one race (section 3) |
| Registries / generated outputs | full cold build reproduces every committed generated file byte for byte; `ai_context --check` up to date |
| Build dependencies | none missing; no new dependency added |
| Documentation | 6C/6B "blockers" now in one register (`decisions.md`, `open_decisions.json`) |
| Save / checkpoint | 6C save migration (`ichor` → `ichor_vial`) kept; saves, checkpoint rollback and hand-overs carry quests (integration D) |

## 3. Phase 6B Studio CI failure

- **Failing test:** `tools/room_editor/test_director_e2e.py` line 185, `TypeError: Cannot read properties of null
  (reading 'markers')`: `Studio.bridge().stage` was null right after the test waited for it.
- **Cause (genuine defect, asynchronous timing):** `editor.js` `watchChanges()` read the global level `path` *after*
  awaiting `/api/changes`. When the Director opened another level's cinematic while a poll was in flight, the old
  level's signatures were stored under the new path; the next poll saw a false "scene changed", reloaded the preview
  iframe and dropped the staging overlay (and could reset undo history through the revision mismatch). A slower server
  widens the window, which is why 6C's lazy-loaded Campaign tab made it pass without fixing it.
- **Fix:** the poll pins the level it asked about, discards answers that arrive after a level switch and never
  overlaps; `Studio.previewReloading` and a `preview` event mark legitimate reloads and the Director reattaches staging on
  them. A deterministic reproducer (slowed `/api/changes` during a level switch) is now a Director e2e check: it fails on
  the old code (1 spurious reload) and passes on the fix (0).
- **Second race, found by CI on this PR:** a Dialogue validation scheduled or in flight when another dialogue opened
  wrote the previous document's text form into the new dialogue's text box (and "Apply text" then parsed it into the
  wrong dialogue): dialogue e2e "text mode parses…" failed once in CI. Validations now answer only for the document and
  request they were sent for; the Quests validation and Director compile got the same guard. A deterministic check
  (slowed `/api/dlg/validate` across an open) fails on the old code and passes now; the suite passed 4 of 4 runs after.
- All Studio suites pass: editor 32/32, studio 59/59, workbench 18/18, director 39/39, dialogue 31/31, quest 31/31,
  campaign 21/21. CI never ran the Phase 6 suites: the Studio workflow now runs the narrative, quest and campaign
  suites, the integration tests and the Workbench/Dialogue/Quest/Campaign e2e suites, and is triggered by their sources.

## 4. Production register (PR #16)

- Integrated: `units.csv` (182 units: Act I, Act II prelude, fifteen hubs with 76 quests, K01–K19, P01–P14, G01–G19),
  `production_report.py` (OK), README, brief template, superseded banners. The 6C campaign model reads it: Act I
  5 playable / 7 implemented / 9 briefed / 4 blocked; every Act II–V unit `planned`.
- **Not integrated: `041380d`.** It recorded H1 (tiered hub interleaving), H2 (blindfold trial folded into E1.q1) and
  H3 (only boss quests mandatory in E1/A1/S1) as "accepted on the campaign whiteboard". No approval exists on `main`;
  the hub outline on `main` still says the trial "awaits decision"; the whiteboard was last changed 2026-12-06, before
  the commit. These are exactly the decisions this phase must not take, so they stay blockers (`open_decisions.json`
  links the proposal; register README says how to apply it once approved).
- Reconciled with `main`'s 2026-12-09 boss approvals: S1 now names its boss (Couronne Horror in *Scavengers*), S2 the
  enhanced Stalker; nine rows link their approved encounter section in `book_one_boss_planning.md`. Roles, status and
  narrative content unchanged.
- Planning records cannot become playable: register rows never produce levels (the model shows `planned` until a level
  id, build and probes exist), planning quests are filtered by the build. Covered by integration E.

## 5. Progression discrepancies

| Item | Finding | Action |
|---|---|---|
| Rose's lockpick (Level 6) | Two approved documents conflict: `level6_infiltration.md` (author-confirmed 2026-11-29) requires a Lockpick tutorial in her first level; `book-one-environmental-interactions.md` (approved 2026-12-06) reserves Rose's Lockpick for Book Two and says to report such routes. Exits `staff_corridor/exits[2]`, `records_corridor/exits[1]` | Reported (register A4); not changed |
| Telepathy (Evan, Alex) | Approved schedule (GDD §6, G1): Alex at Fang's Point (Ch5), Evan on Tulio's ship (Ch6). Engine gates telepathy on Awakening for both (Ch4). Not reachable in shipped levels (only test levels set Awakening) | Tracker `telepathy_story_gates` (planned); needed before unit 1.12 is built |
| Evan / Alex story powers | `story_grants` match schedule rows 2, 7, 8, 9, 12, 13 (incl. Shadow Step with Chronokinesis, Blade with Precognition) | none |
| Sophetia | join grants match row 5; Arcane is hers only | none |
| Other utilities | Repair, Strength, Charm, Steal, Lockpick appear only in `test_utilities` outside Level 6 | none |
| Party availability | continuity rule `book_one_playable_leads` passes; Rose/Emera/Gretta only as vignettes | none |
| Equipment / quest items | continuity and quest checks: no item before its unlock, no unguarded reward | none |

## 6. Regression failures

| Known failure | Classification | Result |
|---|---|---|
| Level 3 painted rooms vs Haven recipe (`tim_apartment`, `flyer_lane`) | content change without an approval record | **kept failing**; author decision A5 |
| Authored lighting in previously unlit rooms | `tower_lobby` lighting approved (`design/levels/arkham_tower_lobby.md`); `tim_apartment` no record | lobby now asserted as approved lighting; `tim_apartment` **kept failing** (A5) |
| Room renderer pinned to older dimensions (boulevard) | obsolete expectation of the approved crown tower reveal (`arkham_crown_reveal.md`) | expectation set to the exact size the bounds imply (2112 × 3105) |
| Missing / unregistered ambient NPC art (diner) | **genuine tooling defect**: the renderer's engine mirror missed casts loaded with `loadSharedAtlas` (`level5_cast`, `hospital_escape_cast`); the game draws the real cast sheets (verified in the engine page) | fixed in `tools/roomrender/engine.py`; AI-context previews now show the real patrons |
| Fog tests pinned to older atlas dimensions | **genuine defect** behind it: `fog.load_sprite` returned res-4 cells (448 px) with a logical anchor (56, 108); merged characters' feet landed a quarter into the image | fixed (`tools/fog.py`); tests derive sizes from atlas `res` |
| Fog back-layer check | fixed 12-px box assumed the old pixel sprite; illustrated Evan has gaps where back fog rightly shows | measured on the hero's own pixels above the feet, same 5% bound (opaque core: 0% changed) |
| Strict content validation | passes (6C fixed the validator gap) | OK |
| Diner seating workflow | atlas re-cut pixel-identical; live breakfast renders seated | OK |
| New Phase 6 failures | only the 6B Studio race (section 3) | fixed |

No assertion was loosened and no baseline was changed (`expected_changes.json` untouched).

## 7. Cross-system integration tests

`tests/integration/test_phase6_integration.py` (72 checks, ~45 s; in CI and `./shadows test --full`). Fixtures are
in-memory `zz_it_` records on the noncanonical practice levels, or a temporary copy; no canonical quest was created.

- **A–D** run in the real built page through the regression harness (assets pinned, seeded RNG; the engine's own
  dialogue input, QuestFX, events, cinematics, encounters, save/load, checkpoints, `switchChar`): dialogue-driven
  quest paid once; alternative routes (conversation vs telekinesis, non-owner refused); encounter → event → quest stage
  → concluding cinematic → exit unlocked, plus an interrupted cinematic committing nothing and a once-only cinematic not
  replaying; save mid-quest, reload, room transition, character switch, completion, reload, checkpoint rollback, each
  paying exactly once.
- **E** on the real campaign and register: planning rows never playable, decisions attached as blockers, Level 1 →
  Level 3 chain proven reachable with state carried, an invalid path (Level 1's end state into the retired breakfast
  level) and fixture softlocks / impossible ends detected, planning quests never injected.
- **F** Studio round trip on a temporary copy: dialogue edit (undo/redo, save, engine-runtime preview, revision
  conflict), quest from a template (undo, conflict), encounter from registered enemies (unregistered type refused);
  validator OK; incremental no-art rebuild scoped to the affected targets; incremental and full prototype builds
  byte-identical; the edits reach the engine page.

## 8. Test results

`./shadows test --full` on the integrated tree (local, headless Chrome), plus the suites outside it. Every number is a
real run on 2026-12-09.

| Suite | Result |
|---|---|
| Content and schema validation (`validate.py`, `--strict`) | OK / OK |
| Validator rules, painted camera bounds | pass / pass |
| AI context generation (tests; `--check`) | pass; up to date |
| Production pipeline (build graph, art ingestion, QC, handoffs, audit), editor server | pass / pass |
| Character framework, cinematic framework | pass / pass |
| Dialogue framework (narrative), quest framework, campaign + router | pass / pass / 18/18 |
| Room graph (all levels), room rendering, fog | pass / 8/8 / 23/23 |
| Studio e2e: editor, studio, workbench, director, dialogue, quest, campaign | 32/32, 59/59, 18/18, 39/39, 31/31, 31/31, 21/21 |
| Campaign progression search (all levels) | pass (every non-test level proven reachable) |
| Cross-system integration (A–F) | 72/72 |
| Engine regression harness | 94 baseline values, 0 unexpected differences; asset loading 20/20; every probe group passes except Level 3 68/69 and room lighting 22/23 (**known failures, author decision A5**) |
| Diner seating workflow (re-cut atlas pixel-identical, live breakfast render) | OK |
| Production register report | OK |

Known failures: the two Level 3 probes above, kept on purpose. Environmental failures: none (Chrome's background
requests to Google hosts are refused by this environment's proxy and do not affect any test). Not executed here: the
render-only preview workflows (`render-rooms.yml`, `render-evan-diner-preview.yml`), which publish images and assert
nothing beyond the suites above.

During the final run one integration conflict surfaced and was fixed: campaign e2e check 13 asserted the state before
PR #16 ("no units, the tab says the register is missing"). With the register integrated it now checks that units are
listed as planning rows, never as content or level nodes (the no-register branch is kept).

GitHub Actions on PR #23: `rebuild`, `test` and `studio` succeeded on head `d4d63bd` (`update` runs on `main` only),
and the Studio job passed again on a rerun. It ran every Phase 6 suite in CI for the first time: editor 32/32, studio
59/59, director 39/39, workbench 18/18, dialogue 31/31, quest 31/31, campaign 21/21, the narrative / quest / campaign
unit suites, integration 72/72 ([run 48367812496](https://github.com/dylanpatrickkann-ui/Shadows-2D/actions/runs/48367812496)).
Two earlier CI runs on this PR each failed one dialogue check; both were genuine Studio races (section 3), fixed with
deterministic regression checks.

## 9. AI task router: context sizes after integration

`./shadows task measure` (briefing vs reading the named documents and masters by hand):

| Type | Id | Briefing | Manual | Ratio |
|---|---|---|---|---|
| dialogue | `arkham_kit_dialogue` | 6.7 KB | 151.8 KB | 4.4% |
| quest | `arkham_last_mile` | 6.7 KB | 144.6 KB | 4.7% |
| encounter | `test_enemy_ai/ai_yard` | 6.8 KB | 149.8 KB | 4.5% |
| campaign | all | 6.5 KB | 110.5 KB | 5.9% |
| room layout | `level3_arkham_park/boulevard` | 5.6 KB | 108.4 KB | 5.2% |
| exploration (new) | `test_utilities/utility_yard` | 8.2 KB | 90.0 KB | 9.1% |
| cinematic | `prologue_rooftop_sit` | 5.1 KB | 85.4 KB | 5.9% |
| character art | `evan` | 6.2 KB | 34.9 KB | 17.8% |
| art integration | `haven_cast` | 5.4 KB | 34.9 KB | 15.3% |
| bug | `level6_infiltration` | 4.9 KB | 112.2 KB | 4.4% |
| engine mechanic | `follower` | 6.4 KB | 81.6 KB | 7.9% |
| infrastructure | `build_graph` | 4.8 KB | 26.6 KB | 18.0% |

The 6C figures (107–146 KB → 5–7 KB) hold. The router dropped constraints for non-narrative types: a Level 6 bug
briefing omitted the open Rose lockpick decision on that level. Every briefing now carries the open decisions (those on
the task's level first, marked `THIS LEVEL`) and the approved continuity constraints; room-layout briefings get the room
package the code intended; a new `exploration` route covers utility interactions. Tests assert every type stays under
10 KB, under 15% where manual reading exceeds 50 KB, and never drops decisions or constraints. `CLAUDE.md` and
`ASSISTANT_PROTOCOL.md` section 0 now start every task from the router, with exact commands for ChatGPT and Claude.

## 10. Build and pipeline measurements

| Measurement | Result |
|---|---|
| Cold full build of the integrated tree (25 targets, incl. all atlases) | 488 s; reproduces every committed generated file byte for byte |
| No-op build | 0.2 s (0 targets) |
| Tool change in this phase (worldfx, renderer, tracker) | 3 targets (validate 0.6 s, narrative reports 0.5 s, AI context 165 s for previews of rooms whose render changed); no artwork, no prototype |
| One dialogue + one quest + one encounter edited (integration F, temp copy) | scheduled only validate / prototype / reports / registry / AI context; validate + prototype 1.4 s; no art target has these masters as inputs |
| Incremental vs full prototype | byte-identical |
| Quick suites (`./shadows test`) | 12/12, 98 s |
| Engine regression page | boot 1.35 s, 43.7 MB fetched; level chain peak decoded 778 MB, 0 stall frames |

Compatibility checked: unified CLI, incremental build graph, art ingestion and QC suites (pipeline suite), character
and cinematic coverage targets, handoff manifests, AI context generation, generated-file ledger (room-graph and Studio
ownership checks), Studio hot reload (fixed), development status (tracker consumers updated).

## 11. Remaining limitations and prioritized backlog

Essential before the next Book One units:

1. **Per-character telepathy gates** (GDD §6 G1) — before the Maintenance Room / Fang's Point (1.12, 1.16) are built.
2. **In-game quest journal** — 76 hub quests cannot rely on toasts; the Studio journal preview exists.
3. **Follower mechanic, then escort / protect objectives** — the Act II prelude needs a Rose follower (2.08).
4. **Two wallets (dollars / crowns, D2)** — Act II prices are in crowns; the engine has one `S.marks`.
5. **Encounter-cleared persistence field** — boss and hub fights on revisits; playtest "clear" needs it too.
6. **Texture and memory profiling** — decoded peak 778 MB on the Level 1 chain before any hub content.

Helpful soon: automatic asset preloading for cinematic costume changes; Studio art review interface (CLI exists);
character attachment anchors (sabre, pistol; none measured yet); discovery reward integration (when its [P] design is
approved); editable campaign graph (after A1); developer dashboard panel (data layer exists).

Can wait: prop mirroring, prefab instance updates, Eldritch environment editor, audio playback backend (validated and
logged today), engine modularization (high regression risk), local reputation (design unapproved).

Other limitations: the progression search approximates minigames, combat and timing (listed per level for manual
playtest); the AI-context preview rebuild takes ~3 min when the renderer changes.

## 12. Decisions requiring author approval

A1 hub interleaving · A2 first-hub mandatory quests · A3 blindfold trial (A1–A3: proposal H1–H3 in PR #16 `041380d`) ·
A4 Rose's lockpick on Level 6 (conflicting approved documents) · A5 Level 3 painted plates and lighting · A6 [P] tag on
the three Level 3 side quests · A7 discovery rewards and local reputation proposals. Details and options:
[decisions.md](../gdd/decisions.md) "Still open".

## 13. Recommended next engineering assignment

**Phase 7A — Act II hub runtime prerequisites**, built against a noncanonical hub fixture and covered by the integration
suite: per-character telepathy gates, quest journal UI, follower mechanic with escort/protect objectives, dollar/crown
wallets, encounter-cleared persistence, and a memory profile per level. Then, once A1–A3 are decided, build the first
approved hub tier from its outline as validated data through the Studio.
