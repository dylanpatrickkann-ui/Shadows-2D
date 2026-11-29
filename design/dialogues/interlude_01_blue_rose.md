# Interlude I — The Blue Rose

Status: draft for author review; not integrated. Source: author's supplied Rose excerpt immediately following the study. Working interlude title and cinematic staging are proposed; spoken dialogue below is verbatim. This is a separate noninteractive story beat after Level 5's final "Sleep" and fade, not another playable level. Do not modify the existing Level 5 ending until interlude integration is approved and assets are ready.

## Establishing shot

Alice Rose stands in a private alcove, a blind spot in the camera network, overshadowed by the blooming plate of the district above. Summer wind makes her draw her coat close. Below, airmen load and unload the spoils of Haven's surreptitious trade. Rose has already finished her work and is waiting. Her own vessel, the Blue Rose, hangs suspended against the sky in gleaming cobalt. Clouds below establish the city's altitude. Do not introduce a specific district name, ship class, cargo contents, or exact time of day not specified in the excerpt. Lighting continuity and timing remain open; use the preceding nighttime game continuity as the initial staging assumption if needed.

Proposed composition: broad establishing view of airship bay, then a closer view of Rose and railing, with dock activity still visible. Reuse existing parallax, independent airship movement and ambient NPC animation where appropriate. If runtime shot changes are unsupported, use a single fixed composition or two scripted room views; no new camera system required.

## Phone call — linear, verbatim dialogue

*Rose pulls her coat close against the wind. At the appointed time, her phone rings.*

ROSE: Is the line secure?

DURRAN (phone): As secure as it can be.

*The line crackles.*

ROSE: Good enough, I guess. Were you able to get the staff passes?

DURRAN (phone): One.

ROSE: So I'm going in alone.

DURRAN (phone): If we hold off for a few days, we might be able to send in a team.

ROSE: One or two might get by. A team? No. We'll all get ourselves killed.

*She considers it, fingers tapping a melody against the railing.*

ROSE: One is perfect. I have the blueprints for the hospital. I should be able to get in and out of the record rooms. And I'll see what evidence I can gather. About the ichor study. About the Project.

DURRAN (phone): No disinfectant like sunlight, right?

ROSE: I take it you'll leave the pass at the usual drop?

DURRAN (phone): Yep. And you'll drop your evidence in your usual spot?

ROSE: Of course. Take care of yourself.

DURRAN (phone): You, too.

*Rose closes the burner phone and hurls it over the railing. It tumbles into oblivion among the clouds below.*

End interlude. No additional dialogue or plot explanation. Durran is a remote speaker; no physical sprite required.

## Proposed production assets

- Rose character Bible and right-facing/mirrored idle, coat-in-wind, phone conversation, railing tap, phone throw and recovery poses. Check for existing approved reference first; use character lifecycle protocol before producing her model.
- Airship bay environment: district underside, elevated docks, cranes/cargo-handling equipment, berth infrastructure, alcove/railing, cloud layers, atmospheric depth.
- Blue Rose: distinctive cobalt vessel, dedicated approved design/reference before reusable sprites are extracted; no definitive silhouette invented here.
- Generic dockworkers and cargo; reuse current civilian/industrial art where suitable.
- Phone prop and falling/rotating animation (or scripted motion); source does not specify any other equipment.
- Wind, dock ambience and phone crackle if audio exists; otherwise visual or narrator cues.

## Integration constraints

- No player locomotion, combat, dialogue choices, rewards, inventory changes, or temporary reassignment of the story party to Rose. Ordinary dialogue advance remains available.
- No interruption of the original Level 5 Sleep ending; keep its fade, then transition into interlude when approved.
- Do not reveal extra Project facts, staff identities, Durran's physical appearance, or what Rose will find in the records.
- Separate one-time completion state and safe checkpoint/transition per current campaign conventions. Never save a locked in-progress script. Preserve Evan/Alex state. Author confirmed 2026-11-29: transition into Rose's first playable level, infiltrating the hospital and introducing stealth mechanics (working title Level 6 — Infiltration; exact level ID pending). Switch control to Rose only when that level begins, retaining Evan and Alex's persistent state. Staff pass collection, hospital access, record-room investigation, and precise outcome/order are open for original gameplay development and author review; the author clarified that the infiltration is implied but not depicted in the novel. Stealth design proposals are tracked separately in design/levels/level6_infiltration.md.
- No implementation or art changes in this draft. Confirm actual current engine cutscene capability and assets before integration.

## Integration status (2026-11-29)

Integrated as a draft cinematic, level `interlude_01_blue_rose` (built by `tools/layout_level6.py`; dialogue
`content/levels/interlude_01_blue_rose/dialogue/int_blue_rose_call.dialogue.json`). Spoken lines above are used verbatim and in
order; the only narrator lines are the ring, the crackle and the melody tap (no audio; no rail-tap frames). Level 5's ending
now hands over to it on black; it hands over to the Level 6 opening. Staging is the proposed two-shot version (fixed bay view,
then the alcove). Record and open items: `design/levels/rose_blue_rose_handoff/INTEGRATION.md`. Not author-playtested.
