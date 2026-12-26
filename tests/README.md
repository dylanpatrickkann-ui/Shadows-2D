# Tests

`./shadows test` runs the quick suites below (validation, validator rules, painted camera bounds, AI context, editor
server, pipeline, room graph); `./shadows test --full` adds the room renderer, fog, the editor and studio e2e and the
engine regression harness, and writes `build/reports/test_report.json`.

| Command | Checks |
|---|---|
| `python -m unittest discover -s tests/pipeline -p 'test_*.py'` | Production pipeline: build graph (incremental = full, one change rebuilds only its dependents, tool changes invalidate, drift reported, dry run writes nothing, a committed cast rebuilds byte-identical), art packages (all 14 steps, originals byte-identical, metadata, unchanged re-import reused, candidates and conflicts never promoted, invalid packages rejected), QC never writes art, handoff/completion validation, CLI (`--json`, timings, standalone scripts), storage audit and `clean` (dry run changes nothing; only untracked reproducible paths). |
| `python tests/regression/harness.py run` | Rebuilds the prototype, replays `probe.js` (stats, damage table, Level 1 walkthrough, encounter lock, knockout, hand-over, Level 2 scene, prologue, input soak) and compares it with `baseline.json`; then runs the spec v4 acceptance checks (`v4_acceptance.js`). Fails on any page error. |
| (in `run`) `act2_systems.js`, `act2_playthrough.js` | Act II systems: 160 checks over 28 arenas, then a bot finishes the 18 arenas that have a fight or an objective, using ordinary inputs. |
| `node tests/act2/act2_modules_node.cjs` | Pure Act II modules (statuses, factions, routes, light geometry, followers, encounters). |
| (in `run`) `book_one_combat.js` | Book One reviewed combat (handoff rev 2): roster 71/69, grants, Art-choice costs, save migration, hit geometry and caps, every reviewed Art, Time Stop freeze at 30/60/120 FPS (0/21/42/63 s). Writes playtest notes and art fallbacks to `build/book_one_combat_report.json`. |
| `python tests/regression/harness.py capture <index.html> <out.json>` | Records a new baseline from any build (e.g. a git checkout of an older `index.html`). |
| `python tests/validator/test_v4_rules.py` | Breaks v4 data on purpose and checks `validate.py --strict` rejects it. |
| `python tests/render_room/test_render_room.py` | Room PNG renderer without a browser: whole-room size and scale, hero at arrival, seated diner, explicit missing-art reports, runs with browser/network/subprocesses blocked. Python + Pillow + numpy only. |
| `python tools/room_editor/test_studio_e2e.py` / `test_editor_e2e.py` | Room editor in headless Chromium: renderer parity (all rooms), multi-select, asset browser, scale reference, prefabs, rooms and graph, AI context export and patch import, no-op saves |
| `python -m unittest discover -s tools/room_editor -p 'test_*server.py'` | Editor server, room patches, room graph, generator ownership guard, prefab saves, asset catalog |
| `python tests/ai_context/test_build_ai_context.py` | AI context generator: byte-identical reruns, nothing rewritten when unchanged, tracked files untouched, packs exist and are indexed, hashes and dimensions, approval only from records, engine vocabulary documented, `--check`, incremental WebP previews. Python + Pillow. |
| `python tests/fog/test_fog.py` | Fog generator and room fog (atlas reproducible from its request, engine wiring, presets, front/back/drift in the Pillow port, camera frame, animation); generator: seeded output, thickness/opacity/shape/tiling, sprite merge (fog unchanged away from sprites, fade, haze, embed), CLI bank/merge/preview. Python + Pillow + numpy only. |

`baseline.json` was captured from the build at commit 6b0827a (before mechanics v4). Allowed changes and their reasons:
`regression/expected_changes.json`. The harness injects a test-only hook into a temporary copy of the page; the shipped
`index.html` is never modified. Needs Playwright for Python and Chrome at `/usr/bin/google-chrome`.


Logic-only utility fallback (Python + Node, no Chrome or atlas download required):

```sh
# (needs no browser; v4_acceptance.js and book_one_combat.js need the browser harness: encounters don't start under the mock)
node tests/regression/utilities_node.cjs
node tests/regression/utilities_node.cjs utilities_batch2.js
node tests/regression/utilities_node.cjs v4_acceptance.js
```

These inject real content masters into the real engine but mock rendering. They do not replace
the browser harness or visual playtesting. Both utility probes are included in the browser harness.

Outer district props and moving E inspection: `node tests/regression/utilities_node.cjs outer_district_props.js`.

Crown tower cinematic: `node tests/regression/utilities_node.cjs crown_reveal.js` (input lock, crown hold, return, save flag and room change cleanup).

Lobby furnishings, transitions and optional light flicker: `node tests/regression/utilities_node.cjs lobby_dressing.js`.
