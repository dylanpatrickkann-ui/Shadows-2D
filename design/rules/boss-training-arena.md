# Boss training arena (development mode)
From the prototype start screen select **Boss training arena**, cycle the level (1, 10, current campaign cap), then choose any defined hero. The mode starts solo in the existing Foreman foundry. Before crossing the encounter trigger, open the Powers menu (I) to assign Arts to keys 1–6, choose forms/upgrades, or activate toggles. All defined owned abilities, including story grants and passives, are known; forms and upgrades start off. This is intentionally not a progression-legal build. Hero stats, attack behavior, resources and boss tuning are unchanged. Some abilities/visuals remain draft; heroes without a playable atlas use the existing provisional renderer. Touch Arts buttons are available in the training toolbar. Restart retains slots and modifiers but resets resources, enemy state and toggles. Victory/defeat offers retry or character change. The original enemy AI test is unchanged; no campaign checkpoint is written.

Verification: run `python tests/regression/harness.py run` after rebuilding (the boss_arena.js probe is registered), then manually verify each hero's attacks, boss phase transitions and touch/controller inputs. Generated index.html is intentionally not edited.

## Boss choice (2026-12-12)
The picker's **Boss** button cycles the encounter: **The Foreman** (default, unchanged) or **The Guardian**
(`content/enemies/guardian.enemy.json`, art `guardian_hd` / `guardian_fx_hd`). Both use the same foundry room, hero list,
level toggle, retry and victory/defeat flow; `arenaSetBoss(id)` / `ARENA_BOSSES` in the engine. The Guardian spawns at
level x 560, plays its activation (2 s, invulnerable) when the fight trigger is crossed, then fights with a hydraulic punch,
a ground slam with a jumpable radial shockwave (radius 165) and a committed shoulder charge that sticks in crates and arena
walls. Phases at 60% (more charges) and 30% (shorter recoveries, sparks and smoke). On defeat the breakdown plays and the
wreck stays until the victory screen. All numbers are DRAFT. Probe: `tests/regression/guardian_arena.js`.
