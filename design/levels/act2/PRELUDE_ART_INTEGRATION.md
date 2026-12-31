# Act II prelude, 54 approved boards: integration record (2026-12-30)

Lieutenant Mays, Tulio's combat sheet, Imperial soldiers, the Kindred creature, the spider horror, pilgrims, Couronne, Veraken's knife, Evan, Emera, the inn, the church.
Source: `art/source/act2_prelude_2026_12_30/` (54 boards from `prelude.zip`, bytes unchanged, `SHA256SUMS.txt`, `PROVENANCE.json`).

**Status:** source approved; processed; staged in Godot; tested. **The staging has not been seen by the author.**

Frames from the game: [Mays, soldiers, the chain](prelude_art_review_couronne.webp), [duel, Kindred, spider](prelude_art_review_creatures.webp), [church, inn, shack, the Mist](prelude_art_review_rooms.webp);
all people at one scale: [cast](prelude_art_review_cast.webp). Every board, what was cut and what plays: [INVENTORY.csv](../../../art/sheets/act2_prelude/INVENTORY.csv).
Live: `python tools/godot/preview.py act2_couronne_mist --cinematic cine_a2_cm_mist_kindred`.

## The archive

54 of 54 sheets, no two the same, none in the repository before, no superseded draft among them. There was no manifest or assembly kit: asset ids and descriptions were given at import, and
"approved" rests on the author's request. The list of 54 could therefore be checked by number and against the request's description, not name by name.
Exactly one lunge sheet is in it (one rapier, TULIO-C2); only that one is cut.

## Four states

| | Boards | Which |
|---|---|---|
| Imported | 54 | all: filed, hashed, cut or used whole |
| Integrated and tested | 45 | on screen in a scene, room or fight that the story test plays |
| Reserved | 9 | Mays's model sheet, lash and fall; the guard's model sheet and loose equipment; the Kindred studies, damage and mouths; the loose chain |

Of 223 drawings about 160 are in use. The rest of an integrated board (a gesture nobody makes yet) is registered and can be named by a scene.

## What is played now

| Unit | Before | Now |
|---|---|---|
| 2.01 | A guarding pose; bare hands | Evan with tendrils at his back (drawn by the game); Emera with a piece of deck wood |
| 2.04 | Grey walls, a townsman | The parish church; the pastor prays, reads the report, explains, points |
| 2.07 | A reaching pose | Evan draws in the smoke |
| 2.09 | A warlock's coat | Mays waits, kneels, draws the glyph |
| 2.11 | Village houses, townsmen | Couronne's streets, docks and slums; pilgrims; the silver chain in Emera's hand; two Imperial guards, who fight and kneel with drawings of their own |
| 2.12, 2.13 | Kit ruins, a coat | The temple ruin; Mays with the dagger, bleeding, calling |
| 2.14 | Ship's planks, Rose's collapse | The room under the red moon; Rose asleep, propped up, sitting, talking, turned away; Alex in bed with the board |
| 2.15 | Ship's planks; "stop" gesture; fog banks | The shack; the knife out of the boot; the Mist over the city as a picture |
| 2.16 | A labelled box; Alex's shadow drawings | The wall and the way out under it; Tulio's own duel; the creature climbs down, leaps, lashes with its tongue, stands before Evan, goes for the men; Evan crawls out |
| 2.17 | Village houses; shadow drawings | The corrupted street; the gate; a barricade of loose pieces; survivors cower; the spider comes down the tower, grasps, is gutted, spits, dies and stays where it fell |
| E1 | Black; stand-ins | "What had once been Couronne": the picture; two soldiers with the priest; Mays |
| E2 to E5, S5 | Stand-ins | Mays; the relay sentries; the soldier and the sergeant at Captain Monte's |

Words, quests, flags, order, rewards, encounters and combat numbers are as they were. No encounter was added: the Kindred creature and the spider stay figures of their scenes.
`boss_tulio`, `couronne_guard` and `spearman` changed only in how they look.

## Things asked for by name

| Point | Done how |
|---|---|
| Alex's hoodie | Charcoal on the board. The magenta backing shone in the dark cloth; taken out, so it is a neutral grey. A test holds it |
| Magick, Mist, wind, acid | None is in a character sheet. Glyph, blood, tendrils, wind blades and acid are drawn by the game. The Mist is painted only in COU-09, a view of the whole city |
| Evan as the measure | Every known character is matched to his approved sheet by the size of the head; the newcomers to Evan's 68 px |
| Modular scenery | Barricade, rubble, crates, corruption pieces are loose props. Collision and walking bands stay in the rooms, not in the pictures |
| Modular soldiers | Three approved heads laid over the march board, one of them over drill and reactions too (`tools/derive_act2_prelude.py`). No line is redrawn |
| Whip tongue | A loose piece, root at the maw, eight shapes |
| The infant's face | As drawn |
| Weapon points | Each blow keeps the feet on one anchor; blade and halberd are part of the drawing, as on the boards |

## Size

11.5 px to a foot: Mays 66 (5 ft 9), Imperial soldiers 70 with the helmet, the pastor 64, pilgrims 61 to 69, Veraken 55, the creature 55 at the shoulder and 100 reared up, the spider 137 long and 76 high.
Engine px a board px: streets, docks, corrupted street 0.716 (doors a little over 7 ft), slums 0.797, gate and wall 0.953, ruin and church as in their rooms' `painted` blocks, shack 0.315, inn 0.352.

**Rooms are smaller than they were**, so that doors, beds and people agree in size. Everything in them moved with them:

| Room | Width before | Now | Walking depth |
|---|---|---|---|
| `cs_gate`, `cs_docks`, `co_streets` | 1400 | 1060 | down to y 320, was 340 |
| `cs_alley`, `cm_slums` | 1300 | 984 | same |
| `co_gate` | 1300 | 1020 | same |
| `cm_shack` | 760 | 400 | down to 240 |
| `ai_room` | 700 | 420 | down to 272 |
| `cs_ruin` | 1000 | 1280 | as before |

Four fights take place in resized rooms: the alley guards, the run through the Mist, the crawlers, the gate. The enemies, their numbers, waves and rules are the same, but they start closer (about a quarter), the run is a quarter shorter and there is less depth to dodge in.
The courtyard keeps its size; its scenes moved 150 px to the left, so that Veraken uncovers the hole where it is painted, and Tulio starts the duel 150 px further left.

## For the author

1. **The gate (2.17).** COU-04 is painted from outside: streets are seen through the arch. The scene leaves the city through it. Fine for now, or a picture from inside?
2. **Turned pictures.** COU-04 and COU-06 are mirrored, because the way out has to be on the other side. Nothing on them reads wrong; say so if it bothers you.
3. **Tulio's dagger** hangs at his belt on the thrust and lunge boards and not on the others. Left as drawn.
4. **The spearman** of the regions (A4, E2, E3, E5, S3) now looks like the halberdier, from "reuse throughout the Empire". Right, or should he wait for a spear?
5. **Heights** of Mays, the pastor, the creature and the spider are guesses.
6. **The red coat.** Rose sleeps in the captain's coat, as on the board and in 2.08.

7. **Smaller rooms, tighter fights** (see Size). Nobody has played them by hand yet: do the alley, the Mist run and the gate still feel right?

## Still missing

Art: the Mist's crawler and skitterer (A13), Couronne whole from the hill by night (2.09), airships (2.12), archaic pistols, guards aiming, Case, bandits (A11), the priest with two chains, swordsman and archer (A12).
Drawings that would help: Tulio stepping between blows (he circles on two guard drawings), a second walking drawing for each pilgrim, a pastor walking.
Work: scenes for the nine reserved boards; heads c and d on the drill board if they are to fight.

**Known softness:** plates have 1.2 to 3.7 board pixels to a game pixel. In close-ups (zoom 3 and more) the street behind a face is soft while the face is sharp.

## Rebuild and check

`python tools/derive_act2_prelude.py`, then `python tools/build_board_atlas.py build art/requests/act2p_<group>_2026_12_30.board_atlas.json`; portraits `python tools/crop_portraits.py art/requests/mays_portraits.json`.
`python tests/pipeline/test_act2_prelude_art.py`; `python tests/godot/test_godot.py` plays every scene above on foot. 

Results on 2026-12-30, on the final tree:

| Check | Result |
|---|---|
| `tools/validate.py`, `tools/production_report.py` | OK |
| `tests/godot/test_godot.py --tables` (story on foot, fights, saves, registries) | OK, 105 checks |
| `tests/pipeline/test_act2_prelude_art.py`, `test_act2_approved_art.py` | 10 and 7 OK |
| `./shadows test` | 19 of 19 suites |
| `tests/regression/harness.py run` (page; plays the prelude through) | OK |
| `tests/perf/check_performance.py` | OK on the working machine; most art in memory 367 MB of 400 (`act2_couronne_streets`, desktop). **Fails on GitHub**, see below |

Four recorded fights were recorded again (`enc_act2_couronne_streets`, `_mist`, `_outskirts`, `enc_act2_e1_first_camp`), because start positions and prop lists changed: they prove that both engines agree now, not that the fights play as before.
Not done: play by a person, macOS and Windows builds.

**The failing check on GitHub** (`play`, "Performance budgets and leaks"; the browser page only): live canvases, limit 360 MB. `act2_couronne_streets` 394 (`main` failed before this change with 458), `act2_couronne_mist` 384 (`main` 336).
The check reads the number without collecting garbage first. With a collection after every room the same levels hold 194 and 182 MB here, so the likely cause is dropped canvases not yet collected, not the artwork; this was not proved on GitHub's machine. The check and its limit were left alone.
