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
| Arenas | The same comparison for encounters: every archetype (`foes_*`), the Act II encounters (`enc_*`), statuses, factions, objectives and quest effects on purpose (`systems_*`), and scripted scenes for wards, Mist, traps, breakables, watchers, restraint, followers, routes, telepathy, scrying, memories, sweeps and drills (`world_*`); every character's utility (`use_*`). Also compares statuses, dispositions, targets, barriers, guard, messages, XP and marks | `golden/{foes,enc,systems,world,use}_*` from `oracle.py arenas` |
| Looks | What people show at every step: Alex's combat frame, every effect around him with place, size and age, his fall, semantic and shared actions, held objects, costumes, faces, fog, light zones | `golden/look_*` (`oracle.py arenas look_`) |
| Rules | Quest, status, faction and encounter modules without a game (`engine/godot/tests/rules.gd`); every quest walked step by step, and every costume, action, portrait and pair resolved, next to the page's modules | `tests/questfx/vectors.json`, `quest_walk.cjs` (needs node) |
| Geometry | Depth, elevation, colliders, props, NPCs, spawns, camera targets in 88 rooms | `golden/geometry.json.gz` |
| Saves | Where each of the page's checkpoint saves leads | `golden/saves.json.gz` |
| Keys and buttons | The button map, moving keys and buttons, and the real scene with a controller alone | `design/rules/gamepad.md` |
| Open places | Couronne before the Mist and the forest before Alainne with a controller alone: every way, person, choice, purchase, fight and animal, and a save after each (`exploration.gd`) | `design/levels/act2/DEMO_EXPLORATION_PASS.md` |
| Seating | Every room's `seating` names people, props and drawings that exist; ropes come to rest | `design/rules/content-format.md` |
| Caves | The Subterranean kit: every way, portals and jambs, water, state pairs, scenery that never blocks, the three campaign caves (`subterranean.gd`) | `design/levels/subterranean_edk/INTEGRATION.md` |
| Live, build | Recordings as keyboard events into `main.tscn` | the same traces |
| Pictures | Rooms without HUD and particles; `picture_known.json` | drawn fresh from the page |
| Strip | Whole frames, HUD included; `strip_known.json` | drawn fresh from the page |

References come from the current engine through `tools/godot/oracle.py` (`traces`, `arts`, `growth`, `arenas`, `saves`, `geometry`), which never changes the page's files.
Record again only after an intended change of the page's behaviour, and say so in the commit. A change of walking speed by one pixel
per second (210 to 211) makes the replay fail at the first step that walks, so the comparison does bite.

Every encounter of Act II is recorded. `oracle.py arena_shots` draws chosen arena steps in both engines, to look at.

`oracle.py moments` with `moments.json` saves full frames, HUD included, for a look by eye. There is no pass limit on them.
Everybody who sits or lies, as close pictures: `engine/godot/tests/seats.gd`. One scene in milliseconds: `engine/godot/tests/profile.gd`.
Speed: `engine/godot/tests/bench.gd`, see `design/godot/PERFORMANCE.md`.
