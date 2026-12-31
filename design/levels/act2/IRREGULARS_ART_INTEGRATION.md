# Imperial irregulars, package A11: integration record (2026-12-31)

Two bandits, the brigand, the highwayman, the poacher, twelve loose things.
Source: `art/source/act2_irregulars_2026_12_31/` (`Act_II_Imperial_Irregulars_Approved_Art.zip`: 38 boards and two replacement drawings, bytes unchanged, `SHA256SUMS.txt`, `PROVENANCE.json`; its README, manifest and task in `handoff/`).

**Status:** source approved; processed; staged in Godot; tested. **The staging has not been seen by the author.**

Frames from the game: [Chapter Eleven's scene](irregulars_review_scene.webp), [the fights](irregulars_review_fights.webp); [everybody at one scale](irregulars_review_cast.webp).
Every board, what plays and what is only registered: [INVENTORY.csv](../../../art/sheets/act2_irregulars/INVENTORY.csv).
Live: `python tools/godot/preview.py act2_a1_alainne --cinematic cine_a2_a1_q1_seven`, `python tools/godot/preview.py act2_e1_first_camp --room e1_wreck`.

## By name

| Enemy | In a fight | For scenes |
|---|---|---|
| `bandit`, club | `irr_bandit_cast` | `irr_bandit_scene_cast` |
| `bandit`, short sword | `irr_bandit_b_cast` | `irr_bandit_b_scene_cast` |
| `brigand` | `irr_brigand_cast` | `irr_brigand_scene_cast` |
| `highwayman` | `irr_highwayman_cast` | `irr_highwayman_scene_cast` |
| `poacher` | `irr_poacher_cast` | `irr_poacher_scene_cast` |

`irregulars_kit` (`irr_...`): club, short sword, axe, dagger, bow, arrow, quiver, sheathed knife, pouch, satchel, bandages, bedroll. Pictures only: no item, no loot. The arrow is in use.

372 drawings are cut, 228 are in use. Two sheets for each man, so that a fight does not load surrender, talk and turnarounds.

## Four states

| | Files | Which |
|---|---|---|
| Imported and processed | 40 | all |
| Staged and tested | 32 | see the inventory |
| Registered only | 8 | the five model sheets (BANDIT-01, 07, BRIGAND-01, HIGHWAYMAN-01, POACHER-01), POACHER-03A, 06, 08-F11 |
| Reviewed in engine by the author | 0 | |

## What is played now

**Chapter Eleven (A1, `a1_road`).** The seven townsmen who stood in are gone: brigand, two clubs and a sword, two highwaymen, the bowman. The same seven stand in the scene and in the fight.

| Line | Now |
|---|---|
| "…nocking an arrow" | The bowman takes an arrow from the quiver and nocks it |
| "Seems he's a bit short…", "Don't exactly look like…" | The speaker gestures, the second one laughs |
| "The man's hand struck him…" | Fist, wind-up (the replacement drawing), blow |
| "A kick sent him rolling" | **No drawing of a kick.** He steps in with his fist closed; sound and shake as before |
| "Fuckin' stupid one, eh, boys?" | He laughs, and one of the others with him |
| "Split his head open!" | The speaker points |
| "…smiling down on him" | He stands over Alex |

**Evan's drone (E1, `e1_wreck`).** Club, sword and axe where the wreckage lies.
**The other ten fights:** E1 outskirts and streets; A1 ore road; A2 wood, cache and smugglers' guards; A5 trail; S1 streets and barracks; S4 waystation. Also the test arenas.

Every second bandit of a fight carries the sword. Fleeing men run, a broken guard shows, a weapon let go stays where it fell.

**Not changed:** stats, AI, timings, reach, positions, waves, rewards, triggers, quests, words, flags, and how Devour is granted. The recorded fights replay step for step against recordings made before this work.

## Which drawing for which blow

| Enemy, attack | Drawing | Registered, no attack uses it |
|---|---|---|
| bandit `jab`, `lunge` | horizontal strike; reckless lunge | heavy overhead |
| brigand `strike`, `bash` | heavy horizontal slash; counterstrike | overhead cleave, sweep |
| highwayman `slash`, `slash_2`, `lunge` | quick cut; follow-up; darting thrust | retreating slash |
| poacher `shot`, `sidearm` | 03C then 03B; knife | knife draw |

## Extraction

- **Replacements:** BRIGAND-08 frame 10 and POACHER-08 frame 11 were never cut; the two single drawings stand in their places. A test holds it.
- **Bow hand:** POACHER-04 frames 9 to 11 are cut as `swap0` to `swap2` and are in no animation. Hurt and stagger use 7, 8 and 12, so his stagger is short of drawings.
- **Clipping:** checked on every board; no figure touches an edge. The axe windup of BRIGAND-04 and the last prone pose of BANDIT-05 are whole.
- **Size:** 68 px as Evan, the brigand 72. Boards of crouched men are drawn up to a sixth larger; their scale lies halfway between standing height and the size of the head. **Heights are guesses.**
- **Walks** hang from the hip, so the body does not rock over the standing foot.
- **Dropped weapons:** drawn only in the kneeling pose of each defeat. The same pixels are laid into the later poses at the same spot (`"dropped"` in `tools/build_board_atlas.py`).
- **Alpha:** haze under 24 of 255 taken off the sheets; the originals keep it. Bowstrings kept.
- **Density:** 5 px a game px (boards have 5 to 7), 8 for the loose things.

## Changes to the engine (Godot, drawing only)

- `view/stage.gd`: `render.projectile` draws a shot as a picture. The arrow leaves at the bow's height and sinks to the line it hits on; the hit itself is unchanged.
- `view/assets.gd`: a spawn that names another sheet gets it loaded with the room, not on first sight.

The page (Studio previews) shows the men, and still a glowing dot for the arrow.

## For the author

1. **Heights** (68; brigand 72) and the size of the **loose things**: right?
2. **The kick:** a drawing for it, or is the step enough?
3. **Two clubs and a sword** among the seven's three common bandits. Right mix?
4. **Smugglers' leader, looters, mercenaries:** A2's `smuggler_leader` is still a code-drawn figure; the package allows reuse "where authorized". Shall he be the brigand?
5. **Surrender** is drawn for all five and no fight uses it, since that would change outcomes. Should bandits give up anywhere?

## Remaining visual debt

- The brigand has one standing drawing, so he stands still between lines.
- A beaten man disappears after 2.2 s without fading. That is how the engine treats every drawn enemy; the code-drawn figures faded.
- Side view only: men who circle keep walking sideways.
- Trap placing (POACHER-06) has no trap and no scene. Labelled boxes near these fights are older gaps.

## Rebuild and check

`python tools/build_board_atlas.py build art/requests/act2i_<bandit|bandit_b|brigand|highwayman|poacher|props>_2026_12_31.board_atlas.json`.

Results on 2026-12-31, on the final tree:

| Check | Result |
|---|---|
| `tools/validate.py`, `tools/production_report.py` | OK |
| `tests/godot/test_godot.py --tables` (recorded fights, story, A1, E1 and S1 on foot, Devour, saves, registries) | OK, 105 checks; no recording made again |
| `tests/pipeline/test_act2_irregulars_art.py` (new) | 10 OK |
| `./shadows test` | 19 of 19 suites |
| `tests/regression/harness.py run` (page) | OK; no baseline value changed |
| `tests/perf/check_performance.py` (the campaign) | OK. One earlier run failed on `act2_couronne_streets`, live canvases, 375 MB of 360; the repeat gave 205. No irregular is in that level; the reading swings from run to run on `main` too |
| the same with `--levels act2_` | desktop OK; **mobile E1 fails, as on `main`**: 354 MB of 300 both times. The game ships for desktop only |
| Levels against `main` | the same but for `render` of spawns and the seven stand-ins' sheet, name and note |

Most art in memory, desktop, MB of 400 (before): A1 366 (363), A2 367 (354), A5 360 (347), **E1 400 (400)**, S1 342 (328), S4 382 (382). E1 has no room left for more.
Not done: play by a person, macOS and Windows builds. A2, A5 and S4 are walked by the page's test and their fights replayed in Godot, not played on foot there.
