# Phase 7B — Performance and resource management

Branch `phase7b-performance` (on top of `phase7a-runtime`), 2026-12-10. Goal: understand and reduce the decoded artwork
memory (Phase 6D measured 778 MB on the Level 1 chain) before the Empire campaign grows the library, without changing
how anything looks.

## 0. Audit

The asset manager (`AM`, design/rules/asset-loading.md) already had scopes, room needs read from content, two-step
prefetch, a 6-fetch limit, a 256 MB budget with LRU release of level assets, a loading gate and diagnostics. Nothing
replaced it; everything below instruments or extends it. What was missing: per-asset timing and ownership, a runtime
profiler, holds, bounded caching of the `cached` tier, a policy surface, atlas analysis, budgets.

## 1. Measurement method

`./shadows profile campaign` (`tools/perf_profile.py` + `tests/perf/profile_run.js`): the real page, **unpinned**, in
headless Chrome 158 (2 CPUs, Linux, no GPU: software rasterisation, render scale 1). Nine levels in play order (prologue,
Level 1 with the full Skyrail/Steamworks chain into Level 3, Levels 3–6, interlude, hospital awakening, drone bay); every
room entered and played for 60 frames with deterministic input; the chain plays itself. Frames are driven at a
synthetic 60 Hz faster than real time, so frame CPU times are this machine's (headless, software) and only comparable
run to run. Cold = fresh profile with the HTTP cache disabled; warm = same profile again with the cache on.
"Estimated decoded" is the asset manager's own count; "browser RSS" is measured (whole Chrome process tree). Run-to-run
noise measured with repeated identical runs: long frames > 33 ms vary 10–17, boot settle 0.2–1.6 s, frame p95 ±0.4 ms;
peak decoded and fetched bytes are deterministic.

## 2. Before (baseline, instrumentation only)

| Level | gate ms | est. decoded after start (MB) |
|---|---|---|
| prologue | 640 | 526.6 |
| Level 1 (+ chain) | 639 | 621.3 |
| Level 3 | 374 | 693.0 |
| Level 4 | 0 | 615.0 |
| Level 5 | 1093 | 959.4 |
| interlude | 0 | 783.2 |
| Level 6 | 385 | 849.4 |
| hospital | 0 | 784.4 |
| drone bay | 0 | 810.9 |

Peak 971 MB (Level 5); resident at the end: shared atlases 348 MB, cached (hero outfits, illustrated NPC replacements)
247 MB, level casts 229 MB. Seven story-NPC atlases (~200 MB) were `shared`: decoded at boot and never released though
each belongs to one to four levels.

## 3. Changes (all behaviour-preserving)

| Item | Change |
|---|---|
| 8. Asset profiler | `AM` per-asset counters (load/decode ms, loads, hits, misses, releases, errors, owners, residency, last use, peak), bounded event log while profiling, `AM.profileRows()`; CLI `profile assets / level / campaign / compare / baseline` |
| 9. Runtime profiler | step/draw CPU split per frame by state, percentiles, long frames, loading-gate frames, room/level transition latency, fetch volume (CDP), duplicate fetches, JS heap, browser RSS, memory recovery after a level change, cold vs warm |
| 10. Ownership and lifetime | **Level sheets** (Darcy, Chuck, diner sheets, Level 5 cast, hospital escape cast, dockworkers, illustrated Alex study/hospital, Xeras, Sadem) load with the levels/rooms that name their actors and release with the level, with a late-load safety net; **holds** (`AM.hold/unhold`; a running cinematic holds its room); **bounded cache** for hero outfit sheets (evicted over budget only when their character is not in the party; reloaded on demand); eviction also after a load crosses the budget |
| 11. Loading policy | `AM.policy`: prefetch depth, cached eviction, a speculative-prefetch cap (MB), trim; existing de-duplication, 6 concurrent fetches, async decode and loading gate kept (no placeholder flashes: 0 loading-gate frames during play) |
| 12. Atlas analysis | `./shadows profile atlases` (read-only): 45 atlases, 1,174 MB if every cell were cut; **92% of cut pixels are transparent padding**; 31 duplicate frames; 5 textures over 4096 px; ranked recommendations. Representative improvement implemented in the runtime (no artwork change): opt-in **frame trim** (below) |
| 13. Budgets | `design/infrastructure/perf_budgets.json` from these measurements (warnings), `./shadows profile check / structure`, in the development report, the AI context (`registry/performance.json`) and the Studio (`/api/perf`) |

## 4. After (default configuration)

| Measure (cold) | Before | After | Change |
|---|---|---|---|
| Peak estimated decoded | 970.9 MB | 744.9 MB | **−23.3%** |
| End-of-run estimated decoded | 907.1 MB | 619.4 MB | **−31.7%** |
| Browser RSS (measured, end) | 2,785 MB | 2,487 MB | **−10.7%** |
| Level 5 start | 959 MB | 733 MB | −23.6% |
| Prologue start | 527 MB | 268 MB | −49.2% |
| Level 1 start | 621 MB | 467 MB | −24.9% |
| Downloaded over the run | 147.9 MB | 163.3 MB | +10.4% (sheets reloaded when their level returns) |
| Files fetched twice | 13 | 20 | re-entry after release (warm: served from the HTTP cache) |
| Loading-gate frames during play | 0 | 0 | — |
| Room transitions ready on entry | 44 / 46 | 44 / 46 | — |
| Frame CPU p95 | 10.8 ms | 11.4 ms | within noise (±0.4) |
| Late / missing artwork | 0 / 0 | 0 / 0 | — |

Per level after: prologue 268, Level 1 467, Level 3 539, Level 4 619, Level 5 733, interlude 476, Level 6 530,
hospital 549, drone bay 465 MB (estimated decoded after start). Frame cost by state (p95 render): cinematic 11.5 ms,
script 9.9 ms, dialogue 7.5 ms, exploration 5.6 ms; update ≤ 0.2 ms everywhere.

**Opt-in frame trim** (`?trim=1`): peak 290 MB (−61% on top), every level starts between 126 and 214 MB, RSS −11% more.
Frames keep their full cell size, anchors, density and timing; artwork files are untouched. It is not bit-identical for
every smoothed fractional scale (up to 20/255 on edge pixels: Chrome's sampling depends on the texture size), so it
stays off by default pending author decision **A10**. Default draws are verified identical to the pre-7B cut in every
`drawImage` form (`tests/perf/trim_identity.js`).

## 5. Tests

| Suite | Result |
|---|---|
| `tests/perf/test_phase7b.py` (trim identity both modes, unpinned lifetime policy, budgets, audit, trim bounds, aggregation) | **36 / 36** |
| Studio e2e / editor e2e / workbench e2e / room renderer | 59/59 · 32/32 · 18/18 · 8/8 (the Pillow renderer regexes accept the level-sheet call forms; same 141 atlases discovered as on main) |
| Engine regression | 94 baseline values, 0 unexpected differences; asset loading 20/20; 2 known A5 failures |
| Phase 7A suite | unchanged (94/94) |

## 6. Limitations

- One machine, headless, no GPU: absolute frame times are not player numbers; budgets are relative to this machine.
- Estimated decoded memory counts cut canvases and images, not Chrome's internal copies or GPU uploads.
- The hero default sheets (Evan, Alex) stay shared by design (exempted in the budgets).
- Atlas restructuring (splitting by usage, de-duplicating frames, sub-4096 textures) is recommended, not done: it needs
  the art pipeline and approvals. The trim gives most of the memory benefit without touching artwork.
- Level sheets reload when a level returns: +10% downloaded on the campaign run (cold), free when warm.

## 7. Author decisions

- **A10 (new)**: enable the frame trim by default, keep it opt-in, or enable it per level.
- Unchanged: A1–A9.

Continuation manifest: `design/handoffs/phase7b.continuation.json`.
