# Tulio's ship, the escape and the wreck: integration record

Units 2.01, 2.02, 2.07 and 2.10. Source: `art/source/tulio_ship_2026_12_28/` (25 approved originals, bytes unchanged, `SHA256SUMS.txt`). Plan:
[TULIO_SHIP_ART_PLAN.md](TULIO_SHIP_ART_PLAN.md), first written in draft PR #50 and brought in line with the Godot migration here.

**Status:** source approved; processed; staged in Godot; tested. **The author has not reviewed it in the engine.**

Frames from the game, made by `engine/godot/tests/review.gd`: [voyage](tulio_ship_review_voyage.webp), [escape](tulio_ship_review_escape.webp),
[beach](tulio_ship_review_beach.webp). To look at it live: `python tools/godot/preview.py act2_tulio_ship_escape --room ts_deck`.

## What is played

| Unit | Staged |
|---|---|
| 2.01 | The damaged Blue Rose adrift; Tulio's ship alongside; two ropes thrown and tied; the plank; Tulio comes aboard |
| 2.02 | The ship under way with the Blue Rose in tow (new room `br_passage`); the deck off Couronne |
| 2.07 | Cell, hold with its rum, Emera's room, stairs, the deck at night; Emera over the rope; the wheel; Evan over the rope and the cut; both vessels aground (new room `ts_shore`) |
| 2.10 | The beach, footprints, Tulio's ship aground with a crew at work, the Blue Rose whole, then the blast and the wreck |

Quests, flags, order and unlocks are as they were. 2.07 still gives only `power_precognition_evan`. There is no bomb object and no fight with Tulio.

## Things asked for by name

| Point | Done how |
|---|---|
| Tulio's frame 9 | The original cell is never cut. TS-05D-F09 is scaled to its neighbours and stands on the same line |
| Contact with the rope | Hands and ankle are found per frame and stored (`contacts`). Body position and angle follow the rope's own curve, and the rope sags under the weight. Measured: less than 4 px off for both |
| Scale | One scale: Tulio 6'2" is 72 px from sole to crown (hat and feather above); the Blue Rose 36 ft; Tulio's ship about 90 ft |
| Movement with the ship | Room `vessels`: hull, sails, ropes and people aboard share one transform |
| Occlusion | Near rail, bulwark, deckhouse and mast are separate pieces with their own depth and hide who is behind them |
| Baked grate | Masked in a processed copy; the hatch that opens is the only one |
| Heraldry | In a processed copy of the harbour (`tools/derive_tulio_ship.py`) the church crosses became the approved two-link Chain device, and the banners the approved crowned eagle in laurel, both from `imp_heraldry_kit` |

## Where things are

- Kits `tulio_ship`, `tulio_ship_rooms`, `blue_rose_wreck`, `imperial_humanoid`; sheets `tulio_cast`, `tow_rope_cast`, `tulio_crew`. Manifests: `art/requests/*2026_12_28*`.
- Rebuild: `python tools/derive_tulio_ship.py`, `python tools/build_board_atlas.py build <manifest>`, `python tools/rigfx.py bake`.
- Crew: `content/rigs/imperial_humanoid.rig.json` (three bodies, 14 motions) and `tulio_crew.people.json` (twelve men). A new sailor or dockworker is a few lines
  of data. Nothing in the rig belongs to this game alone.
- Runtime: `engine/godot/runtime/{tackle,rigs}.gd`, `engine/godot/view/puppet.gd`. Data words: [content-format.md](../../rules/content-format.md) "Ships, ropes and modular people".
- Reused, not redrawn: the Blue Rose and her gangplank, barrels, crates, cot, desk, lanterns, explosion, fire, smoke, water and shadow effects, Evan, Emera and Sophetia.

## Checks

`engine/godot/tests/ships.gd` (part of `python tests/godot/test_godot.py`): hands and ankle on the rope, joints closed, soles on the ground, the rope cut, exactly one
Blue Rose on screen at the blast, a skipped scene leaving the same state as a played one, 2.07 and 2.10 finished on foot with saves and reloads.
Also run and passing: `validate.py`, the page harness, `./shadows test`, `tests/e2e/campaign.py`, `check_performance.py`.
Not run: the picture-by-picture comparison of both engines (`test_godot.py --live --pictures`) and a packed build on a real desktop.

`tests/godot/golden/enc_act2_tulio_ship_escape` was recorded again: the hold's camera was changed on purpose. `test_cinefx.py` no longer expects the page to run
steps marked `support: godot`. The page was changed in three places because its preview misled: parts with their own pivot, hidden solids drawn as crates, and large
pieces left unlit at double resolution. Two older preview pictures changed with it (`tests/perf/pixel_ab.py`), both now as Godot already drew them: the front edge of
the parts tray in the maintenance room (3 px) and the light on the Blue Rose in `cine_fp_wrench_throw`. The game itself did not change there.

## Limits

- The manuscript's words for 2.07 and 2.10 came later the same day ([FINISHED.md](FINISHED.md)), and with them other steps, places and scenes than described above: no sentry below decks.
- The crew's archaic pistols are drawn by code; no approved art exists.
- Evan draws with smoke, and lifts the sword out of the wheel, in his nearest approved poses.
- In the playable deck the helm stands on the deck; it is raised only on the ship seen from outside.
- `bw_overlook` (2.09) uses the approved harbour plate. The frames around loose boards and hiding places in the hold are the game's ordinary marks for those rules.
- Texture memory in the review run: interiors 60 to 82 MB, rescue 140 to 158 MB, deck 121 to 141 MB, beach 166 to 184 MB. The highest reading, 263 MB, was read just
  after the hand-over from the shore to the next level; the art budget is 272 MB.

## For the author to decide

1. The staging as a whole, and Tulio's size next to Evan.
2. Whether the harbour's processed heraldry is right.
3. The twelve crew: Warren and François are the novel's; the other ten have working names.
4. Whether the quarterdeck should be walkable, with the helm raised, in the playable room.
5. Checkpoints were added in `ts_hold`, `ts_deck` and `bw_beach`. Without them a reload put the player back in the first room.
