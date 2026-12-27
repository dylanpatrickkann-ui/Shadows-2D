# Godot regression tests

```
GODOT=/path/to/godot python tests/godot/test_godot.py                    # logic, headless
GODOT=/path/to/godot python tests/godot/test_godot.py --live --pictures  # + the real scene, + every Act I room drawn by both engines
```

| Test | Compares | Reference |
|---|---|---|
| Replay | Full state after every 1/30 s step, same inputs and random numbers | `golden/<level>.trace.json.gz`, and `act1`: New Game to the end card |
| Geometry | Depth, elevation, colliders, props, NPCs, spawns, camera targets in 88 rooms | `golden/geometry.json.gz` |
| Live | One recording as keyboard events into `main.tscn` | the same traces |
| Pictures | Rooms without HUD and particles; limits in `compare_frames.py`, exceptions with reasons in `picture_known.json` | drawn fresh from the page |

References come from the current engine through `tools/godot/oracle.py` (`traces`, `geometry`), which never changes the page's files.
Record again only after an intended change of the page's behaviour, and say so in the commit. A change of walking speed by one pixel
per second (210 to 211) makes the replay fail at the first step that walks, so the comparison does bite.

`oracle.py moments` with `moments.json` saves full frames, HUD included, for a look by eye. There is no pass limit on them.
Speed: `engine/godot/tests/bench.gd`, see `design/godot/PERFORMANCE.md`.
