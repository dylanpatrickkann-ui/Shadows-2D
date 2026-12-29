# Act II: finished scenes

Levels past the greybox stage, in play order. Their masters are edited by hand or in the Studio; `tools/layout_act2_campaign.py` leaves them alone
(`FINISHED` in `tools/act2/prelude.py`). Dialogue is the manuscript's (Publish Cut, chapters 6 and 7), word for word; tags are left out and long
speeches are split across boxes. The manuscript itself is not in this repository.

"Finished" means playable from beginning to end with final words and staged scenes. It does not mean approved: the author has not looked at them yet.
Test: `engine/godot/tests/story.gd`. Look at one: `python tools/godot/preview.py act2_blue_rose_fall`.

| Unit | Level | What is played |
|---|---|---|
| 2.01 | `act2_blue_rose_fall`, the Blue Rose | The stand-off; the coast; a word with Emera |
| 2.02 | same level, Tulio's deck | Captain Lisandro; the first thoughts to Emera; the city; hospitality |
| 2.03 | `act2_xeras_debrief` | Another drink; the window; reaching out for Evan; what it was for |
| 2.04 | `act2_alex_cell`, the church | Gretta and the pastor |
| 2.05 | same level, chamber and skatepark | The claw; the mirror; the pact; the sigil and the crow; the step through the dark; lesson one; a pilot |
| 2.06 | same level, Huxley | The guard in the hall, held and let go; Rose |

## What changed against the greybox, and why
- **The playable fall is gone.** Act I's finale already shows the fall, Emera's repair and the splash as approved cinematics. Act II starts on the next line.
- **The scene on Tulio's deck plays in one piece.** The novel cuts to Alex between its two halves; the game follows the register's order, 2.02 then 2.03.
- **The skiff dock is gone.** The novel cuts from "you owe me" to Evan and shows the airship only when it lands (chapter 8).
- **The guard in the hall is played from Alex's side.** The novel hears it from Rose's bed. He cannot be killed, as decided.
- Alex's two lines about stealing a skiff are his thoughts in the novel, spoken here. A few narration lines are shortened; each dialogue file says so.

## Missing art (a labelled box or stand-in is on screen until it exists)
| What | Request | Stand-in now |
|---|---|---|
| Tulio: sheet and portrait | CH-035, PT-002 | A Calais townsman |
| Tulio's crew, about a dozen | none yet | Calais townsmen |
| Tulio's ship: outside, deck, cabin | MV-006, BG-036 | Labelled box; plain planks |
| The port city from the sea, with its temple | none yet | Labelled box |
| Emera holding a length of deck wood; Evan with black tendrils at his back | none yet | Ordinary poses |
| The chamber over the clouds | none yet | Plain walls, Arkham furniture, the approved cloud plate in the windows |
| The attendant with glowing red eyes | none yet | The hospital receptionist |
| Alex seated, and with the board under his arm | none yet | Standing poses from Fang's Point |
| Gretta: sheet and portrait; her axe | CH-036, PT-002, PR-002 | An Ardenne townswoman |
| The pastor; the church of Couronne | none yet | An Ardenne townsman; plain walls, settlement windows |
| Yarth, the crow | CH-037 | Labelled box |
| Yarth's sigil (key art) | none yet | Labelled box |
| The reflection with too many eyes and antlers | none yet | Narration and the insanity vision |
| The skatepark at night, empty | none yet | The residential street at night |
| Alex's chamber; Huxley | BG-034 for the cell | The approved hospital plates of Act I |
| Rose in bed, cuffed; the guard with a newspaper, and on the floor; coils with eyes and mouths | none yet | Rose's collapse from Fang's Point; a standing guard; the approved shadow coils |
| Guards aiming, with red eyes | none yet | Enlisted guards standing |

## For the author to decide
- Is starting Act II after the splash right, or should the fall also be playable?
- "ACT II / Below" and "The Crow" are shown as title cards, from the chapter titles. Act I shows none. Keep, change or drop?
- Yarth is called "A voice" until he has a body and "The crow" afterwards, though Alex has said a name. Which name should the box show?
- Tulio is "Captain Lisandro" in the box.
