# Runtime diagnostic packages (Phase 7C)

A diagnostic package is one JSON file that describes what the game was doing when something went wrong, small
enough to attach to a bug report or hand to an AI session, and replayable headless. It is developer data: it is never
content, never injected into the build and never read by the game.

## Making one

- **In game:** Ctrl+Shift+D downloads `shadows2d_<level>_<room>_<time>.diag.json`.
- **Studio:** Playtest panel, "⇩ Export diagnostic" (saves into `build/diagnostics/`, `POST /api/diagnostic`).
- **Tools:** `window.S2D_DIAG.export(note)` in the page; `window.S2D_DIAG.recorder` is the live recorder.

## Reading and reproducing one

    ./shadows diag list                              # build/diagnostics/*.diag.json
    ./shadows diag show <file>                       # summary; error stack frames mapped to source file:line + symbol
    ./shadows diag repro <file> [--inject code.js]   # headless replay from the anchor save; compares errors + end state

`repro` loads the package's anchor save (`loadGame`), steps the recorded number of frames with the recorded frame
times, sets the held / pressed keys from the recorded inputs, then reports the errors it saw (`reproduced_errors`,
`missing_errors`) and whether level, room, flags, wallet and quest states match the package (`state_match`).
`--inject` evaluates a script in the engine scope first: to re-apply a suspected bug, or to check that a fix makes the
replay run clean. The browser run uses the regression harness's seeded `Math.random`.

## What a package holds

| part | contents |
|---|---|
| `build` | `code_sha` (deterministic hash of the engine code, injected by `tools/build_prototype.py`) |
| `engine` | user-agent string, render scale, the engine's own URL parameters only (`assets`, `trim`, `render_scale`, `evan_2x`), Studio / debug session flags |
| state | level, room, hero, party, position, inventory ids, wallet, flag names, active quests with done objectives, encounters that started, abilities and utility unlocks per party member, followers, running event / queue, cinematic, dialogue node, appearance overrides |
| `assets` | estimated decoded MB, the room's needs, missing and late assets, manager counters |
| `engine_diag` | the last 40 engine diagnostics (cinematic / event `cineDiag` codes) |
| `save` | `serialize()`: the game's own save of the current state |
| `screenshot` | a 480 px wide WebP of the canvas |
| `history` | last 300 state transitions (room, level, dialogue, cinematic, quest, encounter, follower, flag), last 40 errors (uncaught errors, unhandled rejections, console errors) with 12 stack lines, last 120 frame CPU times |
| `repro` | the anchor (a save taken on every room entry, level start and load), frames since the anchor, run-length frame times, input entries `[frame since anchor, held keys, pressed]` |

## Privacy and bounds

A package never contains cookies, credentials, other `localStorage` keys, URL parameters outside the engine's own,
file paths of the user's machine or environment data beyond the user-agent string. Recording is always on and costs
O(1) per frame: ring buffers (inputs 3600 entries, notes 300, errors 40, frame times 120, run-length frame times
4000 runs). Typical size: 60–250 KB, most of it the screenshot.

## Limitations

- Replay is exact from the last anchor: inputs are kept for up to 3600 input-carrying frames (≈ 60 s of held input)
  since the last room entry; an older start cannot be replayed (the package says how many frames it has).
- Outside the harness `Math.random` is not seeded, so combat randomness in a player's session may replay differently;
  state and input replay is exact, random rolls are not.
- Asset timing is not replayed: the replay pins every asset (no loading gates).
- Gamepad input is recorded through the same `keys` / `pressed` maps, analogue values are not.

## Code

Recorder and package assembly: `engine/shared/diagfx.js` (pure, node-testable). Engine glue: `BUILD_INFO`, `DIAG`,
error hooks, `DIAG.frame` / `DIAG.perf` in `loop`, notes from `evHook` and `cineDiag`, anchor in `enter()`,
`exportDiagnostic()`. Tools: `tools/diag.py`. Studio: `bridge.exportDiagnostic`, `/api/diagnostic`. Tests:
`tests/integration/test_phase7c.py` (records a fixture bug, reproduces it from the package, verifies a clean replay
without it).
