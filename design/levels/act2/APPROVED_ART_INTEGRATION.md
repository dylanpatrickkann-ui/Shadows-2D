# Approved Act II art, seven batches: integration record (2026-12-30)

Yarth, Gretta, the debrief, Alex's chamber and the skatepark, the Huxley rescue, Alainne, Rainoc. Source: `art/source/act2_approved_2026_12_30/` (72 approved boards and the author's reference,
bytes unchanged, `SHA256SUMS.txt`, `PROVENANCE.json`, the author's `CLAUDE_TASK.md` and `SOURCE_INDEX.md`).

**Status:** source approved; processed; staged in Godot; tested. **The author has not reviewed it in the engine.** Nothing here is marked approved in the game.

Frames from the game: [debrief, chamber, skatepark, Huxley](approved_art_review_alex.webp), [Alainne](approved_art_review_alainne.webp),
[Gretta and Rainoc](approved_art_review_empire.webp). Live: `python tools/godot/preview.py act2_alex_cell --cinematic cine_a2_ac_summon`.
Every board, what was cut from it and what plays: [INVENTORY.csv](../../../art/sheets/act2_approved/INVENTORY.csv). None of the 72 was in the repository before.

## What is played now

| Unit | Before | Now |
|---|---|---|
| 2.03 | Grey box, a receptionist, standing Alex | The chamber (XD-01) with its furniture; the attendant with red eyes serves; Alex seated, takes the glass, drinks; the bottle bursts and stays broken; a hand to the window |
| 2.04 | A townswoman | Gretta, kneeling, then before the pastor |
| 2.05 chamber | Hospital plate, labelled boxes | AC-01 with bed, sink and mirror; the claw leaves its marks; four states in the mirror; ichor; the soap seal, the drop of blood, the seal turning black; Yarth takes shape and flies to the table; the tear he steps through |
| 2.05 skatepark | A street by night | AC-08 with rail, ledge, funbox, steps, ramps; Yarth on Alex's shoulder; he rides off |
| 2.06 | Combat smoke, Rose's collapse from Fang's Point | The guard with his newspaper; coils with eyes in front of and behind him; he goes down breathing; Rose cuffed, the key, helped up, led out |
| 2.08 | Kits, single poses side by side | Forest edge, village and tavern as painted; the craft with its door open; Rose's arm over his shoulder; both seated with mugs and the coin; the catch on the stairs |
| 2.12 | A warlock's coat | Rainoc draws two sabres, parries, strikes, eyes closed |
| 2.14 | A labelled box; Rose aiming a pistol in bed between scenes | Yarth on the sill; Rose lies down |
| 2.17 | A townswoman | Gretta cleaves, slides under the spider, guards, chops; then talks |
| E1 to E5 | A warlock's coat; code-drawn trainer | Rainoc in camp, his entrance on the road, his lessons (`rainoc_trainer`: same moves, timings and numbers, now drawn) |
| S1 to S5, A1 to A5 | Stand-ins, labelled boxes | Gretta, and Tulio's sheet of 2026-12-29, which these regions did not use yet; Yarth wherever he talks; in A1 Rose in the captain's coat |

Dialogue, quests, flags, order, rewards and numbers are as they were. Speakers Gretta, Rainoc and the attendant have portraits in ordinary conversations.

## Things asked for by name

| Point | Done how |
|---|---|
| Green boards (YARTH-11, HX-04) | Keyed on their own in `tools/derive_act2_approved.py`; the builder still knows magenta only |
| See-through paint | Smoke, whisky glass, dust and hairline cracks had the backing in the paint. It is unmixed, so glass is clear and smoke is black, not violet |
| The cuff (HX-01) | The first two drawings wear it on the other wrist than the third and HX-02. A processed copy moves it; the original is untouched |
| RN-09, top right | Not cut. `kneel` is RN-09-F03 at the size of its neighbours |
| GRETTA-08 | The corrected chop only |
| AV-04 | The corrected dark-haired Alex; Rose in the captain's coat |
| Yarth's teeth | Kept as drawn (`grin`, `maw`) |
| Names | "A voice" until Alex says the name; "Warlock" until Rainoc gives his; Alainne on screen |
| RN-08 knives | One drawing (`rn_knife_flat`), turned by the engine |
| Effects in code | The tendril on the stairs, blood sparks, light and smoke lines stay drawn by the game; the boards' pieces are used where a shape is specific (coils, seal, tear) |

## Size and colour

- 11.5 px to a foot: Evan 68, Alex 66, Rose 67, **Gretta 75** (6 ft 6), **Rainoc 70** with cap, the attendant 64, a crow 13. Boards are matched on the head, not on the height of a crouch
  (`source_scales` in the manifests).
- One character keeps one colour over many boards: a small multiplier per board (`grade`). No line or shape is changed.
- The three plates and the park are as wide as their pictures at human scale: the debrief 427 instead of 760, the skatepark 740 instead of 1200, forest edge and village 926, the tavern 423.

## The author's answers, 2026-12-30

1. **Alex's clothes:** the difference stays for now (open brown zip hoodie and red shoes on these boards, the closed grey-brown hoodie on the hero sheet). The author makes the art consistent himself once the
   whole pre-alpha is done. Do not repaint, and do not ask again before then.
2. **The smaller rooms** look right.
3. **Rainoc's height** is about right: 5 ft 10 without the cap, 70 px with it.

These answer the questions only; the staging as a whole is still to be reviewed.

## Prepared, not yet played

Yarth hurt and cowering (YARTH-06); Gretta praying, struck and falling, pushing and lifting, and the pickpocket she lifts by the collar (GRETTA-11 to 15); her axe alone (GRETTA-02); Rainoc's ritual and
fainting (RN-12, RN-13) and his things (RN-02). All are cut, scaled, anchored and named; a scene uses them with `@gretta_boy:caught1`. `./shadows scene poses gretta` lists them.
In all 403 drawings and pieces are cut, 274 are in use.

## Still missing

Mays, Case, the Kindred creature, the spider, city guards, bandits, Imperial soldiers, Tulio's combat sheet, the cockpit (deferred by the author), Rose asleep, Alex in bed with the board, the church, the ritual
ruin, Couronne by night. List: [FINISHED.md](FINISHED.md).

**Polish:** Gretta's walk has four drawings and Rainoc walks with drawn sabres in guard steps; the attendant's walk has three; Alex has no walk with the crow; the pairs glide between few drawings.

## Memory and checks

- New art per level, decoded, before trimming: `act2_xeras_debrief` 39 MB, `act2_alex_cell` 143 MB, `act2_alainne_arrival` 106 MB, `act2_couronne_streets` 47 MB, `act2_couronne_outskirts` 59 MB, `act2_e1_first_camp` 47 MB. Casts 4 to 8 px per logical px, plates at their full size.
- `python tools/derive_act2_approved.py --check`; `python tests/pipeline/test_act2_approved_art.py`; the story walk in `tests/godot/test_godot.py` plays every scene above.
- Rebuild: `python tools/derive_act2_approved.py`, then `python tools/build_board_atlas.py build art/requests/act2_<batch>_2026_12_30.board_atlas.json`.
- Scenes were staged again with the `restage` block of `./shadows scene write`: directions are rewritten, words cannot change.
