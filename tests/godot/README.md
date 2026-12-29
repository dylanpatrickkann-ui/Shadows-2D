# Godot regression tests

```
python tests/godot/test_godot.py                      # logic, headless; Godot is $GODOT or "godot" on the PATH
python tests/godot/test_godot.py --live --pictures    # + the real scene, + every Act I room drawn by both engines
python tests/godot/test_godot.py --build              # + the whole act with only the files of the last export
python tests/godot/test_godot.py --strip              # + a full frame of every 150th step of all recordings (about 10 minutes)
```

| Test | Compares | Reference |
|---|---|---|
| Replay | Full state after every 1/30 s step, same inputs and random numbers | `golden/<level>`, `act1` (New Game to the end card), `arts_*` (random fights with every Art), `growth_menu` (level-ups and the menu) |
| Arenas | The same comparison for encounters: every archetype (`foes_*`), the Act II encounters (`enc_*`), statuses, factions, objectives and quest effects on purpose (`systems_*`), and scripted scenes for wards, Mist, traps, breakables, watchers, restraint, followers and routes (`world_*`). Also compares statuses, dispositions, targets, barriers, guard, messages, XP and marks | `golden/{foes,enc,systems,world}_*` from `oracle.py arenas` |
| Rules | Quest, status, faction and encounter modules without a game (`engine/godot/tests/rules.gd`); every quest walked step by step next to the page's module | `tests/questfx/vectors.json`, `quest_walk.cjs` (needs node) |
| Geometry | Depth, elevation, colliders, props, NPCs, spawns, camera targets in 88 rooms | `golden/geometry.json.gz` |
| Saves | Where each of the page's checkpoint saves leads | `golden/saves.json.gz` |
| Gamepad | The button map | `design/rules/gamepad.md` |
| Live, build | Recordings as keyboard events into `main.tscn` | the same traces |
| Pictures | Rooms without HUD and particles; `picture_known.json` | drawn fresh from the page |
| Strip | Whole frames, HUD included; `strip_known.json` | drawn fresh from the page |

References come from the current engine through `tools/godot/oracle.py` (`traces`, `arts`, `growth`, `arenas`, `saves`, `geometry`), which never changes the page's files.
Record again only after an intended change of the page's behaviour, and say so in the commit. A change of walking speed by one pixel
per second (210 to 211) makes the replay fail at the first step that walks, so the comparison does bite.

Encounters that need a system still to come (drills, memories, scripted Devour) are left out of the arenas by `LATER_FX` in `oracle.py`; shorten
it as group 3 lands, then record again. `oracle.py arena_shots` draws chosen arena steps in both engines, to look at.

`oracle.py moments` with `moments.json` saves full frames, HUD included, for a look by eye. There is no pass limit on them.
Speed: `engine/godot/tests/bench.gd`, see `design/godot/PERFORMANCE.md`.
