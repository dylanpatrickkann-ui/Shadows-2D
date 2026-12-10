# Phase 7C report: engineering efficiency (2026-12-10)

Branch `phase7c-engineering` (base `911e08a`, Phase 7B). Items 14–22 of the Phase 7 brief. Everything extends the
existing CLI (`./shadows`), task router, AI-context build, Studio and test harness; no new dependencies (Python
standard library, the node and Playwright already in use).

## Audit (before implementing)

- The router (`tools/task_router.py`) briefed engine tasks with the whole engine page (`index.code.html`, 507 KB) as
  the authoritative file; nothing mapped engine code to subsystems or tests.
- `./shadows test` ran fixed quick / full lists; nothing selected tests from a change.
- No symbol index: finding callers meant grepping a 6,000-line single-line-heavy file.
- Engine errors went to the console only; a bug report carried no state.
- Scenario fixtures were inlined in `tests/integration/phase7a_scenarios.js`; Studio playtest configurations lived in
  `design/playtest/` with no shared library.
- Pre-existing failures on `main` (verified on 1d588e7 in a clean worktree) were known only from earlier reports.

## What was built

| item | where | notes |
|---|---|---|
| 14 symbol index | `tools/symbols.py`, `./shadows symbols find\|callers\|dependencies\|subsystem\|show\|map` | token-level JS scanner (strings, regexes, templates, comments, paren depth) + Python `ast`; 2,762 definitions in 94 files; 20,655 confirmed, 2,287 heuristic, 10 dynamic edges, never mixed; locals and parameters shadow globals; `Object.assign(X,{…})` members; object alias for AssetFX's `AM`; built-page source map (difflib, cached) maps `index.html` lines and inlined modules back to source; test references per symbol |
| 15 context packs | `tools/context_packs.py` → `ai_context/engine/<id>.md` (23 + index) | from `tools/subsystems.json` (hand-maintained map: files, rules, constraints, extension points, limitations, tests) + the symbol index + test impact + known failures; ambiguous short names and cross-program edges excluded from the interface lists |
| 16 test impact | `tools/test_impact.py`, `./shadows test --changed\|--base\|--impact <file>\|--subsystem <id>\|--explain` | subsystem files, symbol-level test references, generated files, Studio panels → their e2e suite, rule docs → AI context; unmapped files and shared interfaces → broad suites (conservative); `--full` stays the pre-merge gate |
| 17 change impact | `tools/change_impact.py`, `./shadows impact` | authoritative / generated files, subsystems and definitions, dependent content, levels, constraints, rebuild targets, tests, migrations, packs to refresh, unresolved decisions (marked when they touch the change's level) |
| 18 diagnostics | `engine/shared/diagfx.js`, engine `DIAG` / `exportDiagnostic`, `tools/diag.py`, Studio "⇩ Export diagnostic", `design/rules/diagnostics.md` | bounded recorder; package = build hash, state, history, save, screenshot, repro recipe; `./shadows diag show` maps stack frames to source and symbol; `repro` replays headless from the anchor save and compares errors and end state; `--inject` re-applies a bug or checks a fix |
| 19 fixtures | `tests/fixtures/` (`fixtures.js`, `catalog.json`, `states/*.fixture.json`, README) | builders installed as `window.S2D_FIX` in the engine (hub level, encounters per persistence mode, NPCs, quests, cinematics, fresh start, clears, cleanup); 5 state fixtures listed read-only in Studio's playtest panel (`/api/fixtures`); 7A scenarios refactored onto the library |
| 20 modularization | `engine/shared/assetfx.js` (asset manager core) | see below |
| 21 continuation manifests | `design/handoffs/phase7c.continuation.json` (format from 7A) | |
| 22 router | `engine_change` type; engine context for `engine_mechanic`, `bug`, `infrastructure` | ids resolve to subsystems by subsystem id, symbol, file (through test impact) or word; briefings name packs, line ranges, targeted tests, fixtures, pre-existing failures, open continuations, diagnostics; `./shadows task measure --type engine` |
| — | `design/infrastructure/known_failures.json` | pre-existing failures with match strings; `./shadows test` labels them `[pre-existing on main: id]`, packs and bug briefings list them |

## Item 20: asset manager extraction

1. **Interface documented first** (`design/rules/asset-loading.md` "Phase 7C"): what stays in the module (entries,
   queue, decode, release, holds, profiler, memory and eviction, reports, readiness, policy, summary), the hooks
   (`base`, `info`, `makeImage`, `now`, `extraDecoded`, `cachedOwner`, `party`, `trim`, `log`) and what stays in the
   engine because it reads game data (`roomNeeds`, `enterLevel`, `enterRoom`, `lateFrame`, `lateSheet`, `category`,
   `pinAll`).
2. **Baselines recorded before the move:** regression 94 values, asset loading 20/20, Phase 7B 36/36.
3. **Moved** mechanically (members split from the literal by a scanner, globals replaced by hooks, nothing else
   changed); `AM` is still one object: `AssetFX.create(hooks)` + `Object.assign(AM, engine glue)`.
4. **After:** regression 0 unexpected differences (same 2 pre-existing Level 3 failures), asset loading 20/20, 7B
   36/36, new node suite `tests/phase7/assetfx_node.cjs` 18/18 (fake images: concurrency, need-first ordering, hits,
   holds, budget eviction, party-aware cached eviction, error reports, profiler rows, policy). Build is byte-identical
   between incremental and full builds. Engine source 512,500 → 506,533 bytes (the core is now 12,175 bytes on its own).
5. **Registries updated:** symbol index (alias so `AM.request` resolves to the module), `tools/subsystems.json`,
   test impact (`assetfx_node`), suites in `tools/shadows.py`, tracker.

## Measurements

All sizes are bytes of text; token counts were not measured (bytes/4 is only a rough guide, so no token savings
are claimed).

**Engine-task context (what the briefing tells the assistant to read: briefing + packs + named source).**
`python tools/task_router.py measure --type engine`; "before" is the router at `911e08a` on the same ids.

| task | before: briefing + named source | after: briefing + pack + named source | change |
|---|---:|---:|---:|
| `engine_mechanic follower` | 6,157 + 536,853 = 543,010 | 6,723 + 3,379 + 39,524 = 49,626 | −90.9% |
| `engine_change followers` (new type) | (as above) | 5,454 + 3,379 + 32,792 = 41,625 | — |
| `engine_change asset_management` | — | 5,614 + 3,862 + 49,289 = 58,765 | — |
| `bug asset_management` | 4,756 + 507,152 = 511,908 | 6,312 + 3,862 + 26,320 = 36,494 | −92.9% |
| `bug level6_infiltration` | 4,686 + 507,152 = 511,838 | 6,027 + 507,152 = 513,179 | +0.3% (see limitations) |
| `infrastructure build_graph` | 4,592 + 101,208 = 105,800 | 5,822 + 101,208 = 107,030 | +1.2% |

Content-task briefings (`./shadows task measure`) are unchanged in kind and all stay under 10 KB (4.9–8.0 KB).

**Packs.** 23 packs, 2.5–4.4 KB each (limit 8 KB), 83.7 KB in total, summarising 1.73 MB of subsystem source
(ratios 1.2%–33%; `python tools/context_packs.py sizes`).

**Targeted tests.** 31 registered suites (16 quick, 15 full-only). Selections (`--explain`):

| change | selected | |
|---|---|---|
| `engine/shared/followfx.js` | regression, phase7a, phase7_node | measured 93 s wall (regression 80 s, 7A 13 s) |
| `engine/shared/assetfx.js` | regression, phase7b, phase7b_quick, assetfx_node | |
| `content/quests/arkham_last_mile.quest.json` | phase6, phase7a, validate, questfx, questfx_node, campaign, phase7_node | |
| `tools/room_editor/modules/campaign.js` | editor_server, studio_e2e, campaign_e2e | |
| `design/rules/followers.md` | ai_context | |
| unknown path | regression, phase6, phase7a, validate, pipeline (conservative) | |

The full suite (`./shadows test --full`): 31 suites in 775 s wall; 27 pass, the other 4 fail only on the pre-existing failures (campaign, campaign e2e, Phase 6 integration, engine regression; labelled by `./shadows test`). A typical engine change (`followfx.js`) runs its targeted selection in 93 s, 12% of the full run; `--full` remains the pre-merge gate.

**Query latency** (2-CPU container, while other tests ran): `symbols callers` / `dependencies` 150–160 ms,
`symbols find` 620 ms (includes the source-freshness check), `impact` 300 ms, router briefing 316 ms.

**Diagnostics.** The fixture-bug package is 25.3 KB (screenshot 15.5 KB, save 2.9 KB, repro 3.4 KB). The replay
re-applying the bug reproduces the same error and the same level, room, flags, wallet and quest states; without it the
replay runs clean.

## Fixed along the way

- Studio preview: the 7C diagnostic hooks changed the engine loop that `tools/room_editor/server.py` patches, so
  Studio could not open a level (caught by the Phase 6 integration's Studio round trip). The preview now patches the
  new loop and records diagnostics only for simulated frames; a quick check in `test_phase7c.py` covers it.
- `atlas_trim` (7B) was a "check" target, so art-free builds (`include_art=False`) always scheduled it; it is now an
  art target (Phase 6 integration F back to passing).
- Test impact had no Studio panel → panel e2e mapping and selected nothing for rule docs.

## Tests

| suite | result |
|---|---|
| `tests/integration/test_phase7c.py` | 58/58 full (two browser runs, ~38 s); `--quick` 44/44 (~3 s, in `./shadows test`) |
| `tests/phase7/assetfx_node.cjs` | 18/18 |
| engine regression | 94 values, 0 unexpected differences; asset loading 20/20; 2 pre-existing Level 3 failures (A5) |
| Phase 7A / 7B | 96/96 (fixture library now loaded first) / 36/36 |
| Phase 6 integration | 70/72: the 2 pre-existing decision-register failures |
| Studio e2e / campaign e2e | 59/59 / 20/21 (pre-existing "open decisions are listed") |
| full suite (`./shadows test --full`) | 27/31; the other 4 only on pre-existing failures |

## Limitations

- Bug briefings keyed by a level id still name the whole engine page: levels are not mapped to engine subsystems.
  Ids that are subsystems, symbols, files or diagnostic packages are resolved.
- The symbol index is static: dynamic dispatch (`window[...]`, effect tables keyed by strings) appears as `dynamic`
  or `heuristic` edges, never as confirmed. Same-name definitions in different programs are kept apart only by file.
- Test selection is only as good as `tools/subsystems.json` and the rules in `tools/test_impact.py`; both are
  hand-maintained and the conservative fallback is deliberately broad.
- Packs and symbol data change with any engine edit, so `ai_context/engine/` drifts until the context is rebuilt
  (CI does this on `main`; `test_phase7c.py` checks freshness).
- Diagnostics replay is exact from the last anchor only; random rolls in a player's session are not seeded; asset
  timing is not replayed (`design/rules/diagnostics.md`).

## Author decisions

None raised or resolved by 7C. Open from earlier stages: A8 (legacy marks strings), A9 (first crowns / merchant
access), A10 (frame trim default). The pre-existing failures wait on A5 and the `blindfold_trial` register entry.
