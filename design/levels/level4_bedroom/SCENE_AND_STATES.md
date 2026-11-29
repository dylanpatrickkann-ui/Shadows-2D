# Scene and state reference

Derived from the novel excerpt supplied in this conversation. Exact quoted lines are retained where useful; the interaction structure, flags and extra barks are provisional game adaptations. This is not a complete dialogue JSON graph; implement against current repository schemas and confirmed scene scripting support.

## Story flow
1. Start with Alex at desk, lamp on, stereo in pieces. He discovers a damaged variable capacitor; no repair minigame. Dialogue: “I swear, if it's…” / “Easiest fix in the world. And they just tossed it. Fuckin' rich people…” He needs a replacement, not a completed repair. Optional inspect bark: “Three-dollar capacitor. Three-thousand-dollar stereo. Fuckin' rich people.” (adapted; exact amounts are not item prices).
2. Footsteps at door interrupt him. Alex opens window and grabs Sword Bodyspray. Use short scripted motion or simple player interaction prompts without strict timer; no explicit drug-use mechanic. Darcy enters and gets sprayed. If custom particle/animation unavailable, use narration + existing interact/talk poses.
3. Adapt sibling dialogue: Darcy “What the hell was that?” Alex “Oh. I thought you were Mom.” Darcy “It reeks in here. Have you been smoking inside again?” Alex gestures for silence. Darcy “If I can smell it, so can she.” / “Anyway, she needs a hand behind the bar. And no bitching about it this time—it's your turn.” Darcy leaves, Alex closes bedroom door.
4. Phone beeps. Evan's message about study; manuscript does not quote Evan's exact message. Alex reads: “Sweet gig. Five thousand bucks. Study for people who use you-know-what.” Optional adapted UI summary: medical study, $5,000 compensation, Evan wants to meet. Objective: Meet Evan. Preserve continuity with Level 3. No immediate payout.
5. Player collects black hoodie from chair and skateboard. Optional room exploration. Alex wears same tee, jeans and shoes as yesterday; hoodie is added. If no alternate character atlas exists, use current Alex sprite temporarily and mark art need. Do not duplicate gear already owned.
6. Exit to upstairs hallway, speak to Darcy at her doorway; she is choosing between dresses. Canonical exchange: Alex “Yo.” Darcy “What?” Alex “You didn't see me.” Darcy “What?” Alex “Before, when you went to my room. Just now. You didn't see me.” / “Just tell her. If she asks, I'm gone.” / “Yo, you owe me for last week.” Darcy “Okay, then you owe me for the last twenty years.” Alex “Deal. Like I said, you didn't see me.” Keep this exchange default. Optional alternate choices later; no forced bar chores or hostile Crystal encounter. Optional downstairs bar route is unapproved game expansion, not needed for Alpha.
7. Return to bedroom, escape through window after Darcy exchange. Connect to exterior fire escape in next part of Level 4. Alex climbs down, drops onto dumpster, cover folds, he falls in; scripted outcome without punitive failure. “Of course. Trash goes in the trash can.” Then he climbs out, turns off phone and skates toward Evan. Fire escape and alley art/implementation separate upcoming handoff.
8. Later skate segment: freedom and obstacle traversal, then a quiet stretch for “Not like last time.” Alex coasts, stops, looks back, says “Yeah, this'll be different.” He resumes. No score/combo system in Alpha. This is context for future level design, not bedroom implementation scope.

## Proposed state map (rename/reuse existing flags)
| Candidate flag | Set when | Visual/game response |
|---|---|---|
| l4_stereo_inspected | Diagnosis completes | Prevent repeating intro; still optional inspect bark |
| l4_bedroom_window_open | Alex opens window | Swap open frame; independent background visible |
| l4_darcy_interrupt_complete | First sibling scene ends | Door closed, Darcy relocates to her room; phone notification |
| l4_evan_message_read | Message viewed | Meeting objective; departure preparation available |
| l4_hoodie_collected | Hoodie interaction | Chair overlay removed; outfit state if available |
| l4_board_collected | Board interaction / verified owned | Remove room board; ensure board available, don't duplicate |
| l4_darcy_cover_discussed | Second sibling scene ends | Escape window enabled if other prerequisites satisfied |
| l4_bedroom_escaped | Window transition | No repeat intro on reentry/checkpoint; continue fire escape |
| l4_bedroom_lamp_off | Optional lamp toggle | Inverse flag for default-on; light source and lamp state agree |

All flags are illustrative, not registered. Use current conditions and effects (`set_flag`, `not_flag`, `has_item`, `give_item`, `start_dialogue`, `unlock_exit`, `bark`, etc. only when supported). A flag is not itself an animation or prop-swap capability; implement via existing state system or request a reusable extension. Mandatory gating must not trap the player if the board/hoodie was already owned; prefer checking existing equipment and flag progress. Door/window state and light must survive checkpoint/re-entry per current save policy. Avoid automatic one-time rewards or duplicate items.

## Optional examination barks (adaptations, not novel quotations)
- Scrap electronics: “There's some good shit in there.”
- Multimeter: “Found that one outside a repair shop. Works fine.”
- Bed: “Should probably wash those sheets.”
- Clothes: “Clean enough.”
- Posters: “Man, I gotta see them live someday.”
- Lamp: “Little bastard flickers sometimes, but it works.”
- Bodyspray: “Sword. Accept no substitutes.”
- Board: “Let's get the fuck outta here.”

## Animation / sound needs (not supplied)
Alex seated/repair pose, standing, opening window, spraying, phone check, hoodie equip, board carry; Darcy idle/walk/talk/recoil and later dress-holding pose. Use existing interact/talk frames with simple scripting or narration until art is created. Window and door transitions should not require complete ladder system yet. Bodyspray puff and footsteps/phone beep optional effects. No new playable repair or substance-use system.
