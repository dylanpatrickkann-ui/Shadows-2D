# Act I: polish backlog for author review (2026-12-25)

Act I plays from New game to the fall of the Blue Rose without the menu. Nothing below blocks it. Frames of every unit:
[playthrough_2026_12_25.webp](act_one_review/playthrough_2026_12_25.webp). How it was tested: [tests/e2e/README.md](../../tests/e2e/README.md).

Each entry says what is seen, and what is needed: **decide** (yours), **art**, **text**, **engine**. Ordered by how much a first-time player notices.

## 1. Decisions only you can make

| Id | Where | What is seen now | Question |
|---|---|---|---|
| PB-01 | Bar → concourse | The search montage (unit 1.15) does not exist; the bar cuts straight to Fang's Point. Emera is next seen at the workbench | Is the straight cut acceptable for the pre-alpha, or should the montage come first? It needs a few stills (EM-03) |
| PB-02 | Level 4 → 5 | Alex skates off to meet Evan; the next scene has both on the train. The meeting is not written | Keep the cut, or write a short meeting? |
| PB-03 | Level 6 → later | Rose can take two ichor vials. They stay with her: no scene hands them to Evan, though the engine has the transfer ready | Where does she hand them over, or should the vials go? |
| PB-04 | Hospital onward | A vial bought from Ted in Level 3 is still in Evan's pocket when he wakes in a hospital gown, and all the way to Fang's Point | Should the study or the hospital take it? |
| PB-05 | Prologue → Level 1 | The boys share pockets, so what Alex buys or keeps at the party is Evan's the next morning | Intended, or should each keep his own? |
| PB-06 | Guardian | Beatable with plain combat. The brief's weak point, thrown cargo and dropping shutter are not built | Needed for the vertical slice? |
| PB-07 | Sophetia's descent | A short walk with Evan on a leash, then the doorknob. The brief's shadow hazard bands and the one required ward are not built | Needed for the vertical slice? |
| PB-08 | Level 6 | Rose's two lockpick doors contradict the Book Two rule (open decision `rose_lockpick_book_one`) | Unchanged, still open |
| PB-09 | Fang's Point | The staged choices listed in its [record](fangs_point/INTEGRATION.md): who shouts "Alex!", soldiers in frame, the one door | Confirm in play |

## 2. Look

| Id | Where | What is seen | Needed |
|---|---|---|---|
| PB-10 | Fang's Point, Skyway Bar, hospital, Level 6 | Rose at density 1 next to figures at density 4 to 6: visibly pixelated. More noticeable since she walks along as a follower | art: HD idle, walk, run (street coat; lab coat for the hospital) |
| PB-11 | Level 6, hospital corridors | Flat grey boxes stand for the inner walls; guards and the employee are legacy sprites | art: wall kit; guard sprites. (The striped wedges that covered these walls were a bug and are gone) |
| PB-12 | Level 4, alleys and street corner | Very dark and empty; low obstacles are hard to read at riding speed | decide: brightness; art: a few dressing pieces |
| PB-13 | Skyway Bar | Alex's table slam, Rose's signal and the seated poses are stand-ins; the borrowed clothes do not match the maintenance room | art: BAR-01, BAR-02 |
| PB-14 | Maintenance room | Rose's portrait wears the red street coat while she wears the lab coat | art: MR-10 |
| PB-15 | Level 1 diner, streets | Older, smaller-scale art than the later levels | decide: refresh or keep |
| PB-16 | Level 3 tower lobby and boulevard | Large empty floors around one small figure | decide: camera closer, or dressing |
| PB-17 | Chuck, everywhere | Drawn below his canon 6 ft 11 in | art/engine: rescale (decisions.md, follow-up 10) |

## 3. Interface and pacing

| Id | Where | What is seen | Needed |
|---|---|---|---|
| PB-20 | All rooms | On entry the room name, the goal line and a character's bark can overlap (clearest in Alex's bedroom) | engine: stack or delay them |
| PB-21 | Whole act | Money is called marks on the HUD and in the prologue and Level 3 lines; the approved name is dollars | text + engine: with the two-wallet change (decision D2) |
| PB-22 | Level 4, street corner | At full speed Alex coasts through his two lines to the corner, and the level ends right after the look-back | decide: fine, or longer street |
| PB-23 | Level hand-overs | Levels 3 and 4 fade to black and open on the next lead without a card; only the prologue has one | decide: chapter cards, or none |
| PB-24 | Level 3 | The dealer's lines are provisional; the approved canon exchange needs the manuscript's Chapter Two (D6) | text |
| PB-25 | Haven morning, opening | Lines are still marked proposed | text: confirm |

## 4. Engineering

| Id | What | Numbers |
|---|---|---|
| PB-30 | **Memory.** Decoded artwork grows during a continuous session, because character sheets of finished levels are never released. Likely too much for phones | Peak per level in one run: 550-930 MB until the bar, 1290 MB at Fang's Point; started alone Fang's Point peaks near 900 MB. Its concourse dropped from 756 to 497 MB when the finale's casts became per-room |
| PB-31 | **Sound.** Commands are staged and logged; there is no audio playback | 0 sounds in the act |
| PB-32 | Real phones, tablets and gamepads were not tested in this pass | the touch and pad probes pass |

## Done in this pass, please look at them in play
- Followers: the party on the concourse, Evan behind Sophetia, Rose beside Alex. The spacing (24 to 64 px) is my choice.
- `cine_fp_fall`: Evan no longer walks ahead to the door at the end of the shot; he stays next to Sophetia and is led.
- Pomni Park and Ted now appear on screen, as decided 2026-12-06.
- Alex's Telepathy opens at the split and Evan's stays shut, as in the approved power schedule.
