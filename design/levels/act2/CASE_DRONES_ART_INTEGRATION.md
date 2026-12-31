# Case and the mechanical drones, 14 approved boards: integration record (2026-12-30)

Source: `art/source/act2_case_drones_2026_12_30/` (`Act_II_Case_and_Drones.zip`, bytes unchanged, `SHA256SUMS.txt`, `PROVENANCE.json`; the archive's own instructions and manifest in `handoff/`).
All 14 originals match the manifest's checksums. Nothing was repainted or generated.

**Status:** source approved; processed; staged in Godot; tested. **The staging has not been seen by the author.**

Frames from the game: [the five camps, before and after each of Case's quests](case_drones_review_camps.webp), [Chapter Eleven and the wreck](case_drones_review_scenes.webp).
Every board, what plays and what is only registered: [INVENTORY.csv](../../../art/sheets/act2_case_drones/INVENTORY.csv).
Live: `python tools/godot/preview.py act2_e1_first_camp --cinematic cine_a2_e1_q0_camp`.

## By name

| Sheet or kit | Boards | Holds |
|---|---|---|
| `case` (`case_cast`) | CASE-01 to 04, 06, 07 | 66 drawings; costume `case_default`; person `content/npcs/case.npc.json` |
| portraits `case` | CASE-05 | neutral, wry_smile, speaking, laughing, sarcastic, concerned, distant_focus, strained |
| `case_ritual` (`case_ritual_cast`) | CASE-08 | 12 drawings; a sheet of its own, so the camps do not load it |
| `recon_drone` (`recon_drone_cast`) | DRONE-01 to 03, first row of 04 | 34 drawings |
| `case_drone_kit` (`cd_...`) | rows 2 and 3 of DRONE-04, DRONE-05, four standing drones of DRONE-03 | 32 props: wrecks, service hatches, loose parts, radio, relay, toolbox, power pack, cables, analysis array |
| `attack_construct` (`attack_construct_cast`) | DRONE-06 | 12 drawings; reserved |

Things in Case's hands: attachments `case_part_held`, `case_radio_held`, `case_sensor_head_held`, at hand points measured on five drawings. Checked in Godot with the actions `inspect` and `examine_object`; no scene uses them yet.

## Four states

| | Boards | Which |
|---|---|---|
| Imported and processed | 14 | all |
| Staged and tested | 9 | CASE-02, 04, 05, 06, 07; DRONE-02, 03, 04, 05 |
| Registered only | 5 | CASE-01 (turnarounds), CASE-03 (run), CASE-08 (ritual), DRONE-01 (views), DRONE-06 (construct) |
| Reviewed in engine by the author | 0 | |

A staged board is not used up: 36 of Case's 78 drawings are on screen somewhere, the rest can be named by a scene.

## What is played now

Case has a corner of his own in every camp, right of the doorways (x 740; he stood at 290). The workbench moved there from behind Mays, who got the writing desk. What he does follows the state of his quest, so it survives saving and loading without a flag of its own.

| Camp | Until his quest is done | During | Afterwards |
|---|---|---|---|
| E1 | On the ground over the open radio | same; kneels over the drone while he talks | Sits and sees through the drone, which stands beside him |
| E2 | At the bench, the relay on it | the relay is gone (Evan has it) | Hands in pockets, radio shut |
| E3 | Kneels by the drone, its side hatch open | Stands, eyes elsewhere: he is looking through it | Hands over the drone, aligning it |
| E4 | On the ground over the radio | same | Sits by the shut radio |
| E5 | On a crate; open wreck, parts, analysis array | same | A snap of the fingers; the drone stands whole |

- **Chapter Eleven (E1):** Case is on the ground with the radio when Rainoc brings them in, gets up, shrugs, holds out the vial; at night he explains something to Emera. In both scenes and in "Case quest" his approved drawings replace the Haven officer; portraits with expressions in the camp conversations (scenes keep portraits off, as before).
- **E1 salvage:** torn wing, plates and tail where the wreckage is examined; the drone itself, dark, where it is picked up; loose salvage for `disc_005`.
- **E2 tower, E4 abbey:** the relay and the radio stand on their mounts once installed. The mounts themselves have no art and stay labelled boxes.
- **E3:** the drone Evan protects is Case's scout; it was the civil inspection drone standing in.
- **E5 field:** the parts to recover, and the processor of `disc_021`.

Words, quests, flags, order, rewards, encounters and combat numbers are as they were. No encounter was added.
`inspection_drone`, `construct_drone_swarm`, `tick` and `shrike` were not touched. Haven officers elsewhere stay Haven officers.

## Reserved, and where it belongs

| Drawings | Scene (none of them built) | Limits kept |
|---|---|---|
| Ritual idle, palm, focus, alarm | K06, the four positions at Kantsville | effects, glyphs and light by the game |
| Overload, recovery | K06, when Evan turns the flow | the outline decides who falls and how |
| Expendable construct | P11 (Case at the bunker), G04 (the bridge) | two are left at P11, both spent at G04; **none in G08**; no enemy, no numbers |
| Run, brake, sidestep, turnarounds | any scene | |

## Extraction

- **Size:** 68 px standing, as Evan; no source gives his height, so this is a guess. Seated and kneeling drawings are larger on their boards and were matched by the head (factors .82 to .97), never stretched to standing height.
- **Walk:** walk0 and walk3, walk4 and walk7 are nearly the same step, so played as numbered it hitches. Order used: 0 1 5 6 4 1 5 2. All eight show the same arm forward; the drawings were not altered.
- **Run:** plays as numbered; registered, no scene.
- **Snap:** `snap_prepare` and `snap_release` only; `small_gesture` (other hand) stands alone, as the index asks.
- **Drones:** 28 px from beak to tail, about 2 ft 5. Flight drawings hang from one point of the chassis, 38 px above the ground, so the body stays still while the wings beat; shadow by the game. Rows 2 and 3 of DRONE-04 are drawn larger and were brought to the size of row 1.
- **Loose parts** are near the size they have on the bird; they are not made to join at the pixel.
- **Backing:** keyed and cleaned at the edge; a test holds it. The coat's wine-brown cast is in the paint, portraits included, and was left.
- **Density:** 5 px a game px for Case (boards have 4.6 to 7), up to 8 for drones and props: nothing reduced below what a camp shows.

## For the author

1. **Case's height** (as Evan) and the **drone's size**: right?
2. **"See, the rotor's fine"** (draft line, E1.q2): the approved drone has wings and no rotor. The line was left; a word from you changes it.
3. **The construct has claws.** The bestiary's Tick has "no legs". Is the construct the Tick, or a machine of its own? Neither was wired to the other.
4. **The scout as the Shrike's body?** Its drawings would serve, but it carries no weapon. The Shrike keeps its placeholder.
5. **Case's corner** at the far side of the camps: a longer walk to him, more room for his things.

## Remaining visual debt

- Case: a second half of the walk with the other arm forward; hands on something he works at (the drawings hold nothing, the things lie beside him).
- E1: `mays_rest` in both Chapter Eleven scenes is still the Haven warlock's coat, not Mays. Left over from the last batch; not part of this one.
- Labelled boxes near this work: relay mount, transceiver mount, latch, drone feed (E3), damaged field storage (E5), antlers.
- No scan light, sparks at the snap or charging glow yet: they would be the game's own effects.
- Take-off, landing, cruise, damage and fall of the scout have no scene.
- E2 to E5 still have placeholder words, so Case's talking drawings and portraits show only in E1.
- Close-ups over zoom 3 are soft: the boards have no more to give.

## Planning note

Evan's possible pseudo-crush on Case is kept in [expanded_game_planning_notes.md](../../gdd/expanded_game_planning_notes.md): not implemented, not a route.

## Rebuild and check

`python tools/build_board_atlas.py build art/requests/act2r_case_2026_12_30.board_atlas.json` (and `act2r_drones_...`); `python tools/crop_portraits.py art/requests/case_portraits.json`, then `python tools/build_portrait_atlas.py`.
E1's rooms are hand-owned; E2 to E5 come from `CASE` and `corner` in `tools/act2/evan.py`.

Results on 2026-12-30, on the final tree:

| Check | Result |
|---|---|
| `tools/validate.py`, `tools/production_report.py` | OK |
| `tests/godot/test_godot.py --tables` (recorded fights of all five camps, story and E1 on foot, saves, registries) | OK, 105 checks; no recording made again |
| `tests/pipeline/test_act2_case_drones_art.py` (new) | 10 OK |
| `./shadows test` | 19 of 19 suites |
| `tests/regression/harness.py run` (page; walks every quest of E1 to E5) | OK |
| `tests/perf/check_performance.py` (the campaign) | OK |
| the same with `--levels act2_e` | desktop OK; **mobile E1 fails, as it did before**: 341 MB of 300 (320 before this change). The game ships for desktop only |
| Dialogues, triggers, fights, exits of E1 to E5 against `main` | 77 dialogues, no word, condition or rule differs |

Most art in memory, desktop, MB of 400 (before): E1 388 (378), E2 388 (390), E3 393 (384), E4 363 (349), E5 371 (357).
E2 to E5 are walked by the page's test, not on foot in Godot: that test refuses placeholder words. Not done: play by a person, macOS and Windows builds.

`tools/act2/docs.py` used to delete `PRELUDE_ART_INTEGRATION.md` when the lists were written again; it now keeps it and this page. `engine/godot/tests/review.gd` puts the camera on the hero it is told to place.
