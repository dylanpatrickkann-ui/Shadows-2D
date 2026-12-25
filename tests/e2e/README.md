# End-to-end campaign tests

Plays Act I from **New game (opening)** to the fall of the Blue Rose on the built page, the way a player does.

```
python tools/build_prototype.py
python tests/e2e/campaign.py                      # every scenario, about ten minutes
python tests/e2e/campaign.py full skip            # only these
python tests/e2e/campaign.py --list
python tests/e2e/campaign.py full --shots build/e2e_shots    # a frame of every level and room entered
python tests/e2e/campaign.py full --realtime      # the page's own frame loop at render scale 2, real speed
./shadows test --only "end to end"
```

Report: `build/e2e_campaign_latest.json` (checks, state at each level start, rooms, resume points). CI: `.github/workflows/campaign-e2e.yml`.

| Scenario | What it proves |
|---|---|
| `full` | All 15 levels in campaign order without the menu. Lead, party, group, HP, pockets, marks, powers and drunkenness at each hand-over. No missing pose, prop, camera or artwork. The end card is saved |
| `skip` | The same with Esc held through every cinematic: same levels, same story flags |
| `resume` | The page is closed and continued at every checkpoint (about 55); the loaded state equals the save |
| `interrupt` | The page is closed at arbitrary moments, also mid-scene and mid-fight |
| `retry` | All four fights are lost once, then won |
| `caught` | Level 6: seen by the guard, back to the safe checkpoint, then through |
| `companions` | Followers at Fang's Point: leash, combat position, no stolen E key, reload |
| `controls` | Held Esc, lost window focus, pause menu, no switching away from a story lead |
| `old_saves` | A save from the draft level `test_fangs_point` continues and can be finished |
| `finale` | Fang's Point alone, from the test menu; its fourteen cinematics once each, in order |

## How it plays
- `player.js` runs in the page. It **reads** engine state to decide where to go, and **acts** only through keyboard events on the window
  (with auto-repeat) and Playwright clicks on the page's buttons. It never sets flags, positions, HP, items or levels.
- `routes.js` holds the mandatory path: per room, the first rule whose condition holds is the next thing to do. Rules depend on state, not on
  history, so the same route works after a reload, a knock-out or a restart. **Add a level's route here when it joins the campaign.**
- The clock is pumped at 30 steps per second in the same order as `loop()`, which makes a 17-minute game run in about 30 seconds.
  `--realtime` uses the untouched frame loop.
- `scenarios.py` holds the expected leads, powers and story outcomes. Change them only together with the approved campaign map.

## Not covered
Optional conversations, side quests, every dialogue branch, real gamepads and phones, sound (there is none), feel and difficulty.
The player picks the least used choice, first in order; combat is a simple walk-up-and-hit, which wins every Act I fight.
