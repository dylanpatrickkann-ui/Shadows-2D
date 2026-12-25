# Engine performance tools

**Pass / fail:** `python tests/perf/check_performance.py` tours every campaign level under both policies and checks memory, downloads
and leaks against `budgets.json` (about 2 minutes, in `./shadows test --full` and CI). It measures bytes and counts, so it does not
depend on the machine. The optimised drawing paths are checked by `engine_perf.js` and `asset_streaming.js` in the regression harness.

**Before / after:** `python tests/perf/stream_bench.py out.json [--profile mobile] [--html page.html]`, then
`--compare before.json after.json`. Haven, Fang's Point with its cinematics, crowded and lit rooms, the Act I chain and a leak loop, on
a throttled network (mobile: 4x slower CPU, 20 Mbit/s). It keeps estimated memory (the engine's arithmetic), measured memory
(live canvases, process size) and time apart. To profile an older version, keep a copy of its built `index.html`.

**Fidelity:** `python tests/perf/pixel_ab.py before.html after.html` compares every room and cinematic pixel by pixel. Run it after any
change to loading, caching or drawing.

The rest are profiling aids.

Run `python tools/build_prototype.py` first. All tools reuse the regression harness page setup (served artwork,
every asset pinned, seeded `Math.random`) and run in headless Chrome at render scale 2 unless `S2D_RENDER_SCALE=1`.

| Command | What it reports |
|---|---|
| `python tests/perf/run_perf.py [out.json] [--html page.html]` | Every owned cinematic: step and draw JavaScript ms per frame (mean, p95), amortised frame ms including raster, and gameplay draw ms in the same room. `--html` profiles another build (A/B against `main`: `git worktree add /tmp/base main`, build there, pass its `index.html`). |
| `python tests/perf/run_perf.py --breakdown` | `di_cost.js`: synchronous cost of each `drawImage` grouped by source image and caller, in the heaviest states (Skyrail train, its cinematic, the roof, the opening reel). `S2D_PERF_PROBE=cache_mem.js` instead: baked room-cache memory after touring several levels. |
| `S2D_PERF_PROBE=lighting_perf.js python tests/perf/run_perf.py --breakdown [--html page.html]` | LightFX cost per room (Haven vertical slice, unlit rooms, the lighting test level): draw JS mean/p95, amortised frame ms, LightFX stats. Results 2026-12-16: design/rules/room-lighting.md §8. |
| `S2D_PERF_PROBE=raster_cost.js python tests/perf/run_perf.py --breakdown` | Raster time per drawing pass (plates, props, lighting, haze, UI) in the heaviest rooms. |
| `S2D_PERF_PROBE=first_frame.js python tests/perf/run_perf.py --breakdown` | What the first frame after entering a room pays for. |
| `python tests/perf/cpu_profile.py <level_key> <room> [cinematic\|-] [frames]` | Chrome CPU profile (self time; `INCL=1` adds inclusive) of N frames of `step()` + `draw()`, plus the first-frame cost after entering the room. |

Numbers are headless Chrome on a software GL device (SwiftShader). They are an upper bound for desktop GPUs and close to
what the canvas costs when Chrome falls back to software rendering (blocklisted GPUs, low-end laptops). Compare runs on
the same machine only; confirm a change on a real device before quoting it as a frame-rate gain.

## Measuring Chrome's memory

- A page that intercepts requests (`page.route`) has no HTTP cache; block hosts with `--host-resolver-rules` instead.
- `fetch().blob()` leaks in Chrome 159: 200 loads of a 2 MB file grew the browser process by 400 MB, garbage collected or not.
  `arrayBuffer()` levels off. It shows only in the process size, not in canvases or the script heap.
- The renderer also holds a cache of decoded `<img>` pixels that it frees under memory pressure, so process size is an upper bound.
