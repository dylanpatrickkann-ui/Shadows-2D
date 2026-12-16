# Engine performance tools (2026-12-15)

Profiling aids, not pass/fail tests. The pass/fail checks for the optimised paths are
`tests/regression/engine_perf.js` (run by `python tests/regression/harness.py run`).

Run `python tools/build_prototype.py` first. All tools reuse the regression harness page setup (served artwork,
every asset pinned, seeded `Math.random`) and run in headless Chrome at render scale 2 unless `S2D_RENDER_SCALE=1`.

| Command | What it reports |
|---|---|
| `python tests/perf/run_perf.py [out.json] [--html page.html]` | Every owned cinematic: step and draw JavaScript ms per frame (mean, p95), amortised frame ms including raster, and gameplay draw ms in the same room. `--html` profiles another build (A/B against `main`: `git worktree add /tmp/base main`, build there, pass its `index.html`). |
| `python tests/perf/run_perf.py --breakdown` | `di_cost.js`: synchronous cost of each `drawImage` grouped by source image and caller, in the heaviest states (Skyrail train, its cinematic, the roof, the opening reel). `S2D_PERF_PROBE=cache_mem.js` instead: baked room-cache memory after touring several levels. |
| `S2D_PERF_PROBE=lighting_perf.js python tests/perf/run_perf.py --breakdown [--html page.html]` | LightFX cost per room (Haven vertical slice, unlit rooms, the lighting test level): draw JS mean/p95, amortised frame ms, LightFX stats. Results 2026-12-16: design/rules/room-lighting.md §8. |
| `python tests/perf/cpu_profile.py <level_key> <room> [cinematic\|-] [frames]` | Chrome CPU profile (self time; `INCL=1` adds inclusive) of N frames of `step()` + `draw()`, plus the first-frame cost after entering the room. |

Numbers are headless Chrome on a software GL device (SwiftShader). They are an upper bound for desktop GPUs and close to
what the canvas costs when Chrome falls back to software rendering (blocklisted GPUs, low-end laptops). Compare runs on
the same machine only; confirm a change on a real device before quoting it as a frame-rate gain.
