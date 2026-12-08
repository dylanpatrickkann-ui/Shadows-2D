# Infrastructure phase 3: production pipeline — implementation report (2026-12-08)

Docs: [production pipeline](production_pipeline.md) · [art packages and QC](art_packages.md) · [AI handoffs](handoffs.md).
Tracker: `studio_tracker.json` (track `pipeline`). No engine rewrite, no gameplay, narrative or art change; standalone
scripts unchanged in behaviour.

## What was added

| area | files |
|---|---|
| Unified CLI | `tools/shadows.py`, `./shadows`, `shadows.bat` |
| Incremental build | `tools/build_graph.py`; `tools/build_board_atlas.py` made deterministic (sources sorted by name; atomic writes; explicit `lazy_levels: []` kept) |
| Art packages | `tools/art_ingest.py`, `design/infrastructure/examples/art_package.example.json`, `tests/pipeline/make_example_package.py` |
| Visual QC | `tools/art_qc.py` |
| Handoffs | `tools/handoff.py`, `design/handoffs/rose_hd_integration.handoff.json`, `design/handoffs/examples/` |
| AI context | `ai_context/registry/handoffs.json` (generated), protocol §9 |
| Storage | `tools/repo_audit.py` (`audit storage`, `clean`) |
| Report | `tools/dev_report.py` (`review`, `status`) |
| Studio | hot reload: `GET /api/changes`, in-place level reload, preview reload, prefab refresh, `?hotreload=0` |
| Tests | `tests/pipeline/` (33 tests), studio e2e hot-reload checks |

## Timings (this container, 4 cores)

| task | before | after |
|---|---|---|
| Rebuild everything that could be stale when nothing changed | 2.7 s (validate + registry + prototype + AI context, each always runs); atlases only by hand | **0.17 s** (`./shadows build`, 0 targets) |
| One level JSON changed | same 4 scripts by hand, ~17 s | 16.8 s, chosen automatically: registry 0.06, validate 0.34, prototype 0.51, AI context 15.5 (re-renders that level's previews); 16 atlases and portraits skipped |
| One board-atlas manifest changed | find and run the right builder, then the 4 scripts | `atlas:<id>` (4.4 s for arkham_tim) + validate + AI context; the 15 other atlases skipped; prototype skipped when the rebuilt atlas is byte-identical |
| All board atlases from scratch | ~506 s, run one by one | 649 s for the whole graph (22 targets incl. a full AI-context preview pass of 157 s), one command |
| Art package, 2 boards, all 14 steps | manual cutting | 2.8 s; unchanged re-import reuses the staging (0 s of processing) |
| Visual QC, 68 atlases | none | 8.1 s cold, cached per metadata + image hash |
| `./shadows test` (quick) / `--full` | separate commands | quick suites ~70 s; full 273 s |

## Acceptance

| criterion | result |
|---|---|
| A package goes through the whole pipeline | `test_full_pipeline_stage_then_approve`: all 14 steps, atlas + kit + meta + registry records |
| Originals unchanged | promoted bytes equal the zip's; PROVENANCE hashes match |
| Correct atlas metadata | cell 448, res 4, anchor 224/432, walk frames in order; kit `im` slot, piece sizes from proposals in reading order |
| QC reviewable | `build/art_staging/<id>/qc/REPORT.md`, overlays, contact sheets; `shadows art review` for the repo |
| Re-importing unchanged art doesn't rebuild | staging reused, report mtime unchanged |
| One change rebuilds only its dependents | scratch graph test + the real dry runs above |
| Incremental equals full | scratch graph test; a committed multi-board cast (darcy_illustrated) rebuilt under a different hash seed is byte-identical; the second full board rebuild left every atlas byte-identical |
| Levels still work | engine regression: 94 baseline values, 0 unexpected differences; acceptance 92/92; asset loading 20/20 |
| Studio compatible | editor e2e and studio e2e pass (studio now includes hot reload) |
| Invalid handoffs and packages rejected | traversal, missing manifest, bad approval/kind, undecodable image, unknown frames; handoff format/fields/paths/hash drift |
| Dry-run clean modifies nothing | snapshot test over the whole tree |
| Candidate art and conflicts never promoted | approval refused; nothing written (writes are planned and checked first) |
| Validation and regression run | `./shadows test --full`: 8/12 suites pass; the 4 failing suites are the pre-existing failures below |

## Pre-existing failures (all fail the same way on main)

| failure | cause | status |
|---|---|---|
| Room fog probe "drift speed" (28 vs 29) | The probe matched raw frames; since the outskirts became a detailed painted plate, its unmoving detail biased the match toward smaller shifts. With the fog-free frame subtracted the best shift is exactly 29 (measured), so the engine is right. | **Fixed in the probe's measurement** (`tests/regression/fog.js`); the assertion is unchanged |
| Validator "untouched content validates" | (1) the temp copy had no images, so every painted room failed "painted image missing"; (2) `--strict` then reports 71 unresolved references: ambient people in Level 1 (`ambient_newspaper`, `baker`, `barista`, `cafe_construct`, …) and the item `ichor` (prologue rooftop dialogue), which are warnings in the normal validation | (1) **fixed**: art is symlinked into the copy. (2) content debt for the author: add the people/item records or decide they stay ambient; the test stays strict |
| `tests/render_room` (2) | Not a renderer bug: the tests pin old content. The boulevard is now 2112 × 3105 (the painted crown-reveal room) instead of 544 tall; the diner reports 8 NPCs whose characters (`commuter_a`, …) have no sheet, which the renderer correctly flags. A concurrent atlas write could also crash them; atlas writes are now atomic | needs the author to confirm the new sizes and the missing NPC art; then update the expectations |
| Engine probe "every room composes from a Haven recipe with a grade" | `tim_apartment` and `flyer_lane` are now painted rooms without an environment recipe | author decision: if painted rooms are approved for Level 3, the probe should accept "recipe or painted plate" |
| Engine probe "existing rooms: no lighting pass" | `tower_lobby` and `tim_apartment` now have authored lighting (`design/levels/arkham_tower_lobby.md` records the lobby's as approved) | author decision: the probe predates room lighting in Level 3; it should check rooms *without* a lighting config only |
| `tests/fog` (2), not in the original list | the merge test expects 112 px cells (atlases are now density 4, 448 px); the drift-share threshold (0.064 vs 0.05) is affected by the painted outskirts like the engine probe | same: expectations pinned to old content |

Test baselines were not changed. The only probe edit corrects the fog drift measurement.

## Findings from the new tools

- QC: one structural error. `level5_fx` frame `evs_vista_architecture` is 1146 px wide in a 1024 px atlas (legacy
  `cut_library_pieces.py` output from `art/requests/level5_beyond_extraction.json`). Not changed; it needs a recut.
  433 heuristic warnings before tuning, 246 after exempting surface roles (walls, floors, signs…). They are listed in
  `build/qc/REPORT.md` for review.
- Storage: 3,922 tracked files, 1,113 MB in the working tree, 1,073 MB in `.git`. Source art with an approval record is
  499 MB; source art without one is 194 MB; engine-loaded files are 179 MB; builder outputs are 98 MB. Duplicates and
  archive candidates are listed in `build/reports/storage_audit.json`. Nothing was removed.
- Build: 16 board-atlas targets and 12 legacy builders (tracked for staleness only; they are not byte-reproducible).

## Not done / deferred

- Studio panels for art review (over `build/art_staging/`) and the development dashboard. Their data layers exist:
  `report.json` and `dev_report.json`.
- The legacy builders aren't converted to the board-atlas format, so they stay manual.
- The pending Rose HD integration is described by `design/handoffs/rose_hd_integration.handoff.json`; the art itself was
  not integrated in this phase.
