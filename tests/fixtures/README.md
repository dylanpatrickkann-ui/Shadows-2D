# Test fixtures (Phase 7C)

Reusable, noncanonical fixtures for engine scenarios and Studio playtests. Catalog: `catalog.json`.

- **Builders** — `fixtures.js` is evaluated inside the engine (the regression harness's probe runner, first in the
  probe list) and installs `window.S2D_FIX`: a fixture hub level, encounters per persistence mode, NPCs, quests,
  cinematics, clean starts, encounter clears, inspection helpers and `cleanup()`. Example:
  `harness.run_probes(page, ["tests/fixtures/fixtures.js", "my_scenario.js"])`, then in the scenario
  `const X = window.S2D_FIX; X.hub(); X.fresh('zz_it_hub', 'alex'); … X.cleanup();`.
- **States** — `states/*.fixture.json` are Studio playtest configurations (`shadows2d.playtest/1`, the same keys).
  Studio lists them read-only in the Playtest panel as `fixture: <name>`; `S2D_FIX.state(cfg)` applies the same keys
  in a scenario.

Rules: ids start with `zz_` / `zz_it_` or use a `test_` level; nothing is written to `content/` or to a save; values
in fixtures (balances, positions) are test values, never prices or balancing; never reference canon beats as if they
were decided. Add a fixture to `catalog.json` with the subsystems it serves so `./shadows task context` can list it.
