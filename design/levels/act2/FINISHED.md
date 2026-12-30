# Act II: finished scenes

Levels past the greybox stage, in play order. Their masters are edited by hand or in the Studio; `tools/layout_act2_campaign.py` leaves them alone
(`FINISHED` in `tools/act2/prelude.py`). Dialogue is the manuscript's (Publish Cut, chapters 6 to 10), word for word; tags are left out, long
speeches are split across boxes, narration is shortened. The manuscript itself is not in this repository.

Three different things, kept apart:
- **Functionally complete:** playable from beginning to end with final words, staged scenes, fights and hand-overs, and tested. True of every level below.
- **Artistically approved:** the author has looked at it and said so. True of **none** of them yet.
- **Final polish:** the missing art below, original audio, balance. Open everywhere.

Test: `engine/godot/tests/story.gd` plays all of it on foot from Act I's card, with a save and reload in each level and a knock-out in every fight.
Look at one: `python tools/godot/preview.py act2_couronne_mist`. New scenes are written with `tools/screenplay.py` ([guide](../../rules/screenplay.md)).

| Unit | Level | What is played |
|---|---|---|
| 2.01 | `act2_blue_rose_fall`, the Blue Rose | The stand-off; the coast; a word with Emera |
| 2.02 | same level, Tulio's deck | Captain Lisandro; the first thoughts to Emera; the city; hospitality |
| 2.03 | `act2_xeras_debrief` | Another drink; the window; reaching out for Evan; what it was for |
| 2.04 | `act2_alex_cell`, the church | Gretta and the pastor |
| 2.05 | same level, chamber and skatepark | The claw; the mirror; the pact; the sigil and the crow; the step through the dark; lesson one; a pilot |
| 2.06 | same level, Huxley | The guard in the hall, held and let go; Rose |
| 2.07 | `act2_tulio_ship_escape` | Painting with smoke; "They don't know that"; the lock; loose boards foreseen; Emera's nicer cell; the bluff; "Halt!"; the rope; aground |
| 2.08 | `act2_alainne_arrival` | "Give me the keys"; Yarth finds a town; Rose's arm over his shoulder; the tavern, the lantern and the bartender; the sins of the father; the stairs |
| 2.09 | `act2_blue_rose_wreck`, above Couronne | An officer kneels and draws |
| 2.10 | same level, the beach | Three clues and the crude spell; the blast; Tulio's oath; the thing she has felt once |
| 2.11 | `act2_couronne_streets`, gate, docks, alley | In with the pilgrims; the sailor and the boy; "in this together"; the chase and the tendril (U); the guards (fight); "I know where we can hide" |
| 2.12, 2.13 | same level, the ruin | Sophetia against Rainoc; the summoning |
| 2.14 | `act2_alainne_inn` | The red moon; Project Seven; a torch on the horizon |
| 2.15 | `act2_couronne_mist`, shack and slums | Looking into the boy's head; four memories; the knife and the deal; "We see you, Knight"; the run from the Mist |
| 2.16 | same level, courtyard and forest | "Veraken, come with us"; outlasting Tulio (B02, 240 s or half his health); Kindred; the forest |
| 2.17 | `act2_couronne_outskirts` | The street (fight); the barricade; holding the gate (fight); the spider and Warren; Gretta and Tulio; out |

## Chapter Eleven: finished parts of two regions
The regions themselves are still greyboxes. Tested on foot by the chapters in `tests/godot/test_godot.py`.

| Region | What is played |
|---|---|
| A1, `a1_road` | Five star service; Rose's brother; seven minds; the red star (fight); "What am I?" and the memories that are not his |
| E1, `e1_road`, `e1_camp` | The dream of the crow and the wolf; Emera and the radio; arrows; the man with the chain (hold out 35 s); Captain Rainoc; "He's my son"; the vial; the maze of mirrors; the Hall of Heroes |

- The bandits' threats against the two are cut short on purpose; Alex reads their minds and the line "he paled at what they planned" says enough.
- No gore: the red star flares, the screen goes dark, the leader is gone. The other six and he are fought as the approved encounter has it.
- Couronne after the Mist is told over black until there is a picture of it.
- **Not from the novel, so still to be written by the author:** the rest of both regions, among them the steps the outline asks for right after ("Ask Rainoc about the Mist", "Veraken hasn't eaten"), and all of S1.
- Missing art besides the list below: Case (CH-041); Imperial soldiers and an acolyte with two chains (A12); bandits (A11); Rose kneeling by Alex; Evan sitting and drawing in the dirt.

## What was decided on the way, and why
Reversible, and listed so the author can object.
- **The playable fall is gone** (author, 2026-12-29): Act II starts after the splash. **2.02 plays in one piece.** The novel cuts to Alex between its halves.
- **2.06 is played from Alex's side.** The guard cannot be killed, as decided.
- **2.07: no sentry below decks.** The greybox had a drunk who turned round; in the novel he has passed out and nobody guards Emera. The danger is the boards, which Precognition shows. Tulio is not on deck until "Halt!".
- **2.08: Avinci is Alainne** on screen (register, A1). The eye glow is Rose's line and a seat by the lantern, not a system: E12 has no approved mechanic.
- **2.11: two guards, not three.** Evan stops Veraken with the same key that works a lock (U). The beating is heard, not shown.
- **2.12 stays a cinematic** (approved). Rainoc is "Warlock" in the box until he gives his name; the summoner is never named.
- **2.15: the call comes in the street,** where the novel has it, not in the shack. The memory cannot be stopped once it starts, as planned; skipping it gives the same result.
- **2.16: Tulio's six men stand round the duel and do not fight.** The approved encounter is a duel. Deaths happen under a flash or off the picture.
- **2.17: Sophetia is the witness** (D10). The novel tells it from Gretta's side and does not show how the three meet, so she arrives without a word. A child's death on Gretta's way is left out.

## Missing art (a labelled box or stand-in is on screen until it exists)
| What | Units | Request | Stand-in now |
|---|---|---|---|
| **Yarth**, the crow; his sigil | 2.05, 2.06, 2.08, 2.14 | CH-037 | Labelled box |
| **Gretta**: sheet and portrait; her axe, swung | 2.04, 2.17 | CH-036, PT-002, PR-002 | An Ardenne townswoman |
| **Rainoc**: closed eyes, two swords; stance, advance, parry, slash | 2.12 | CH-039, PT-003, PR-009 | A Haven warlock's coat |
| **Mays**: kneeling and drawing; a cut finger | 2.09, 2.13 | CH-040, PT-003 | A Haven warlock's coat |
| **The Kindred creature**: descending, tongue, facing Evan, charging | 2.16 | none yet | Alex's approved shadow drawings, assembled (marked TEMPORARY) |
| **Tulio's combat sheet**: rapier thrust, long lunge, wind blade, flourish, parry and riposte, gust retreat, hurt | 2.16 | CH-035 | His approved narrative drawings |
| **The spider horror** (B11): infant's face, arms for fangs, acid | 2.17 | none yet | Shadow drawings, assembled (marked TEMPORARY) |
| City guards with halberds: walk, strike, swing, kneel | 2.11, 2.17 | NPC-006 | Townsmen in scenes, code-drawn figures in the fight |
| The Mist's creatures: crawler, skitterer | 2.17 | A13 | Code-drawn |
| Pilgrims in brown robes, walking | 2.11 | none yet | Ardenne townspeople |
| Alex with Rose's arm over his shoulder (paired walk and stand); both seated at a table with ale; Rose caught on the stairs | 2.08 | none yet | Single poses side by side |
| Rose asleep and sitting up in bed; Alex in bed with the board; Rose cuffed to the hospital bed | 2.06, 2.14 | none yet | Her collapse from Fang's Point |
| Alex seated, and with the board under his arm | 2.03, 2.08 | none yet | Standing poses |
| Evan drawing in smoke, in street clothes; Evan with black tendrils at his back; crawling | 2.01, 2.07, 2.16 | none yet | A reaching pose; lines drawn in code |
| Emera holding deck wood; Emera with the levitator chain (and the chain itself) | 2.01, 2.11 | none yet | Ordinary poses, a glint |
| Veraken holding his boot knife | 2.15 | none yet | His "stop" pose |
| The landed skiff | 2.08 | none yet | Labelled box |
| The furrow under the city wall | 2.16 | none yet | Labelled box |
| Alainne's tavern and inn room; Veraken's shack | 2.08, 2.14, 2.15 | BG for each | Plank walls and floor of the ship's kit, approved furniture |
| Couronne: crooked streets, docks, slums, courtyard, gate, all by night | 2.11, 2.15 to 2.17 | BG-050, BG-051, BG-052, KIT-004 | Settlement kit under night light; the approved harbour plate behind the docks |
| Couronne from above by night; the ritual ruin; airships over the hills | 2.09, 2.12 | BG-051 for the ruin | The harbour plate; settlement ruins, the wilderness kit's fissure |
| Archaic pistols | 2.07 | none yet | Drawn by code |
| The chamber over the clouds; the attendant with red eyes; the reflection with antlers; the skatepark at night; Alex's chamber; Huxley; the pastor and the church; guards aiming | 2.03 to 2.06 | BG-034 for the cell | Plain walls and approved hospital plates; see the levels' notes |

Filled 2026-12-29: Tulio, his crew, his ship and the port from the sea ([record](TULIO_SHIP_INTEGRATION.md)).

## For the author to decide
1. **Conspicuousness** (2.08, E12): is the eye glow a mechanic anywhere, or does it stay in the dialogue?
2. **B02's numbers** (2.16): 900 health, ended at half, or 240 seconds. The test shows it can be won, not that it feels right. Studio tab "Tuning".
3. **The torch** (2.14): should sensing Evan become a compass on screen from here on (E6, E8)? Now it is a line.
4. **Sophetia, Tulio and Gretta** (2.17): is a silent meeting right, or do you want to write the lines?
5. **The spider** (2.17, B11): cinematic only, or also an optional fight later?
6. **The regions' own words** (E1, A1, S1 and on): the novel covers only part of them. Will you write the camp talk and side quests, or should I propose lines marked as proposals?
7. Tulio is "Captain Lisandro" in the box in 2.02 and "Tulio" from 2.07 on. Right?

Decided 2026-12-29: no title cards for now; Yarth is "A voice" until his name is given over the sigil, "Yarth" from then on.
