# Shadows 2D on Godot (experiment)

A second runtime for the same game content. It reads what `content/` and `art/` already hold; **nothing here is a master**. The report,
gaps and roadmap are in [design/godot/](../../design/godot/README.md).

## Run

Needs Godot 4.7 or later (made with 4.7.2; 4.8 also passes) and Python with the repo's usual packages.

```
python tools/godot/build_content.py          # content/ -> engine/godot/data/ (generated, git-ignored)
python tools/godot/oracle.py backdrops       # once, needs Chrome: three Level 1 rooms whose backdrop is still page code
godot --path engine/godot                    # New Game
godot --path engine/godot -- --level fangs_point
godot --path engine/godot -- --level haven_morning --cinematic cine_hm_intervene --watch
python tools/godot/watch.py                  # beside it: every save in the Studio is exported and the game reloads
```

Keys are the page's: arrows or WASD, Space, E, J attack, Shift dash, U utility, C switch, Esc. A gamepad works through the same actions.

## Layout

| Path | Holds |
|---|---|
| `main.tscn`, `main.gd` | The only scene: clock, input, title and end card |
| `runtime/` | The game without pictures: rooms from data, movement, combat, enemy AI, scripts, cinematics, saves. Runs headless. |
| `runtime/support.gd` | The names of effects, steps and conditions that are implemented. Update it with every addition; COVERAGE.md is made from it. |
| `view/` | Drawing: image streaming, poses, depth-sorted stage, lighting, HUD |
| `tables/engine_tables.json` | Snapshot of data that lives in the page's code (`oracle.py tables`). Goes away in roadmap phase 4. |
| `tests/` | Programs behind `tests/godot/test_godot.py` |

## Rules

- Port behaviour, do not improve it. If the page is wrong, write it in `design/godot/COMPATIBILITY.md`.
- Simulation positions are plain numbers, never `Vector2` (32-bit).
- Unknown content goes to `World.gap()`: skipped, reported, never silent.
