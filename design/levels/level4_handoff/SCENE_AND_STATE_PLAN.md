# Scene sequence and dialogue reference

This is an authoring plan, not registered engine JSON. Quoted lines below come from the supplied novel passage or the author's explicit photograph line. Stage directions are condensed adaptations; optional choices and extra barks are design suggestions, not manuscript canon. Follow latest engine schema, flags and scene system. Existing Alex bedroom handoff `SCENE_AND_STATES.md` is the starting point; night setting and this plan supersede any contradictory daylight or generic stealth notes.

## 01 — Desk and Darcy interruption (existing bedroom)
Alex at desk in same T-shirt, ripped jeans, sneakers; hoodie on chair. Diagnose damaged variable capacitor in discarded Bayze stereo; no repair minigame. “I swear, if it’s…” / “Easiest fix in the world. And they just tossed it. Fuckin’ rich people…” Footsteps. Open window, grab Sword Bodyspray. Darcy opens door and catches spray. Use simple cutscene or untimed prompts, not punitive timer.

Darcy: “What the hell was that?”
Alex: “Oh. I thought you were Mom.”
Darcy: “It reeks in here. Have you been smoking inside again?”
[Alex gestures for silence.]
Alex: “Where else am I supposed to do it? Outside?”
Darcy: “I don’t want to deal with the smell! Are you growing it or something?”
Alex: “Not here.”
[Darcy glares.]
Alex: “Chill!”
Darcy: “I can smell it out in the hall.”
Alex: “Then close the door.”
Darcy: “If I can smell it, so can she.”
[Alex sprays again.]
Darcy: “Anyway, she needs a hand behind the bar. And no bitching about it this time—it’s your turn.”
[Darcy leaves; Alex closes door. Phone beeps.]

## 02 — Evan's message
Manuscript gives a message, not exact text from Evan or a spoken call. Use beep and short UI message summary (adaptation) if desired: study for ichor users, $5,000 compensation, meet Evan. Alex reads: “Sweet gig. Five thousand bucks. Study for people who use you-know-what.” No immediate payment. Collect/equip hoodie, grab board, use existing inventory if already owned. Optional exploration before hallway departure.

## 03 — Hallway and father's photograph
Optional interactable on wall or console, no mandatory progression effect. Alex: “A photo of Dad. I... I wish I could remember him.” This is the exact author-supplied game line. Hold a small pause; no flashback, identity reveal or supernatural effect. Other family photo variants decorative only unless approved. Optional stairwell bark (new adaptation): “Nope. Not happening.” Stairwell remains nonprogression route.

## 04 — Darcy's doorway
Darcy studies dresses before mirror, holding two dresses as in approved sheet. Alex whispers from threshold. Default scene is canonical exchange; no complex branch necessary for Alpha.

Alex: “Yo.”
Darcy: “What?”
Alex: “You didn’t see me.”
Darcy: “What?”
Alex: “Before, when you went to my room. Just now. You didn’t see me.”
Darcy: “Gods, Alex-”
Alex: “Just tell her. If she asks, I’m gone.”
Alex: “Yo, you owe me for last week.”
Darcy: “Okay, then you owe me for the last twenty years.”
Alex: “Deal. Like I said, you didn’t see me.”
[Alex returns to own bedroom, leaves via window. Do not imply Darcy explicitly agreed beyond this exchange.]

## 05 — Fire escape and dumpster
Window exit → platform → ladder/descent → drop. Scripted contact with lid changes dumpster state, Alex falls into refuse. Crash, yelp. Recover and climb out. Alex: “Of course. Trash goes in the trash can.” [Kick greasy wrapper off heel.] Alex: “Good luck covering that up with bodyspray. Man…” [He runs down alley, turns phone off, mounts board. Internal rationale can be omitted or paraphrased in a bark if needed; manuscript says he plans to claim the phone died and that Darcy missed him.]

## 06 — Ride, guilt, resolve
Player controls ride/push/ollie/steer. No score. Optional unobtrusive bark: “And money and drugs.” After obstacle section, quiet stretch: “Not like last time.” Coast to stop, back foot on ground, look back; “Yeah, this’ll be different.” Resume control and skate to Evan. No forced expository narration or moralizing. Meeting conversation remains open; do not fabricate a final canonical scene.

## Candidate flags — reuse matching existing flags; do not register duplicates blindly
| Flag | Transition / consequence |
|---|---|
| l4_stereo_inspected | diagnosis done, no repeated introduction |
| l4_bedroom_window_open | window opened; visual swap, not necessarily exit enabled |
| l4_darcy_interrupt_complete | first conversation finished; Darcy relocates, phone ready |
| l4_evan_message_read | objective available |
| l4_hoodie_collected | outfit and chair overlay change (existing owned gear counts) |
| l4_board_collected | board collected or ownership verified |
| l4_darcy_cover_discussed | doorway exchange finished; permit window escape if gear ready |
| l4_bedroom_escaped | transition to exterior |
| l4_dumpster_collapsed | lid state changed; persist on reentry |
| l4_dumpster_sequence_complete | player recovered; no repeat scene on reload |
| l4_skate_started | riding tutorial entered/completed as engine supports |
| l4_guilt_scene_complete | quiet beat finished; no replay on retrigger |

Photo has no required flag; optional repeat bark or seen-state according to existing interaction conventions. Phone-off can be narrative-only, no new simulation required. Candidate flags must be integrated with actual save/checkpoint behavior. For multi-action scene, use existing supported actions/conditions and explicit completion gates, or ask for reusable engine support (old pack lists `todo` for new effects); do not invent executable commands. Disable player control only during necessary scripted beats, restore it on completion, interruption, checkpoint/reload and transition. No item duplication or reward loops. Do not use `l4_dumpster_collapsed` alone as sequence completion if player still needs to recover.
