# Level 5 — The Study: lounge reunion and medical testing

Status: author-approved for implementation (2026-11-29); integrated 2026-11-29 (`content/levels/level5_the_study/dialogue/`, via `tools/layout_level5.py`; deviations listed in `design/levels/level5_the_study.md`). This Markdown is the authoritative dialogue specification; retain adaptation provenance below. Continues level5_the_study_interview.md. Source: supplied novel excerpt from the doctor's return of Evan to the lounge through the next hours of tests. The father exchange is manuscript dialogue; other spoken lines, optional observations and interaction staging below are proposed game adaptations. Preserve the boys' established history and the quiet emotional tone.

## 1. Waiting for Alex

*The doctor escorts Evan into the lounge.*

DOCTOR: Your friend should be finished shortly. Please make yourself comfortable.
EVAN: Thanks.

*She leaves.*

Objective: Wait for Alex. Return control to Evan. Alex is temporarily absent as an actor, not permanently removed from party or inventory. The half-hour wait in the manuscript is story time; no required real-time wait.

Optional interactions (new, not manuscript dialogue):
- Abstract painting — EVAN: Huh. I kinda like this one.
- Medical information terminal — EVAN: Nothing about how long we're supposed to be here.
- Phone — EVAN: I'll call her when we're done.
- Vending machine — EVAN: Not really hungry.
- Empty chair — *Sit and wait for Alex.*

The chair interaction immediately advances to Alex's return (brief fade/time transition if supported). No purchase, forced expenditure, time gate or hidden optional prerequisite. If no suitable seated pose is available, use narrator and existing standing pose.

## 2. Alex returns (mandatory; manuscript exchange)

*Alex returns to the lounge carrying his board. He looks unusually reflective. Evan approaches.*

EVAN: They ask you about your dad?
ALEX: Yeah.

*Alex looks down. Then he puts on a dopey grin.*

ALEX: As if I know anything about the guy! Darcy barely remembers him, and she's got a memory like an Aether-core.

*Alex laughs, and Evan joins him.*

Keep unbranched. The Level 4 father's photograph interaction adds context but is not a prerequisite; no conditional lore reveal about Ellis/Yarth or Alex's father. Restore Alex as companion in safe staging position, board ownership preserved.

## 3. Quiet aftermath (optional internal reflection; adaptation of narration)

After the mandatory exchange, allow a brief silence. Optional one-time Evan thought upon interacting with Alex again or sitting in lounge:

EVAN (thought): Thinking about Mom's bad enough. Talking about her's worse.
EVAN (thought): Everyone lost somebody in the Fall. Doesn't make it any easier.

No additional Alex dialogue required; their shared laughter is the emotional beat. Do not have Alex suddenly disclose more about his father or force Evan to explain Cassandra's death. A second optional thought may be attached to Evan's inventory/phone only if appropriate to existing item state:
EVAN (thought): Could use some ichor right now.

Do not remove any carried ichor or change Sanity to force the line. The thought is narrative, not a resource requirement; omit it if inappropriate to current inventory or pacing. No consumption prompt, reward or withdrawal mechanic. No relationship meters or lasting choices.

## 4. Medical testing transition (new adaptation)

*An ordinary member of the medical staff approaches.*

STAFF: If you're both ready, we'll begin the preliminary tests.
EVAN: Alright.
ALEX: How long's this gonna take?
STAFF: We have a few assessments to complete before this evening's group session.

*They follow the staff member.*

Objective: Complete the preliminary medical tests.

The excerpt summarizes questionnaires, checking vitals, drawing blood and standard Aetheric analysis over several hours. Compress into a short walkable station sequence or montage. Existing assets and scripts; no new medical minigame or invented test results.

Proposed stations (short barks, optional exact staging):
- Questionnaire terminal: STAFF: Please complete the questionnaire on the terminal. *Evan completes the assessment.* 
- Vitals: use the mandatory expanded conversation below (both boys).

### Vitals — expanded character beat (author-directed addition, 2026-11-29)

*Evan sits on the examination table. The doctor finishes taking his blood pressure and reviews the readings.*

DOCTOR: Excellent. Do you exercise regularly?
EVAN: Yeah. Pretty much every day.
DOCTOR: It shows. You're in very good shape.
ALEX: Dude practically lives at the gym.
EVAN: You could come with me sometime.
ALEX: Yeah, that ain't happening.

*Alex takes Evan's place. The doctor checks his pulse.*

DOCTOR: Your heart rate's a little elevated.
ALEX: Probably my meds. They keep my raccoon brain from bouncing off the walls.

*The doctor consults his medical chart.*

DOCTOR: Ah, yes. Attention Disorder.
ALEX: Yep...

*Evan suppresses a smile. Alex looks toward the opposite wall.*

DOCTOR: Alright. Everything else looks fine.

*She enters the readings into her terminal.*

Objective: Proceed to blood sampling.

Canon from author: Evan is in good shape from working out; Alex's heart rate is slightly elevated, which Alex attributes to his prescribed attention-disorder medication. He avoids naming the condition directly and prefers "raccoon brain"; the doctor matter-of-factly uses the in-world term "Attention Disorder." Alex's "Yep..." is a brief embarrassed acknowledgment. Do not make the doctor mocking or turn the diagnosis into a joke at his expense. Additional gym banter and gestures are proposed adaptation, not manuscript quotations. No specific drug, dose, measured vital values, diagnosis beyond the author's terminology, or verified causal medical finding. No stat/resource changes. Use available poses or narrator fallback. Keep exchange linear and unskippable as a story beat, subject to ordinary dialogue advance/accessibility conventions.

### Remaining stations
- Blood samples: STAFF: We'll need a blood sample. *The technician collects a sample.* Non-graphic, no procedural details.
- Aetheric analysis: STAFF: Stand still for a moment, please. *The analyzer runs a standard scan.* Keep ordinary magitek lighting; if equipment specifically handles ichor, red convention applies. No visible indication of an Awakening or confirmed extraordinary result.

Optional Alex bark after final station (new):
ALEX: Man, I better get the whole five thousand for this.

Keep station prompts short. If walkable, clear objectives and completion order or independent flags; if montage, compress without requiring actual hours. No score, accuracy checks, patient stats or clinical quiz. No compensation or gameplay ichor consumption.

## 5. Group session summons

*Time passes. The staff summons both boys to the group testing room.*

STAFF: We're ready for the group session. This way, please.

Objective: Join the other study participants.

Game remains nighttime in continuity with Level 4 and train. Show passage of hours through transition or narration rather than a daytime reset. Thirteen participants total in next scene (Evan, Alex and eleven others). No overt horror or supernatural player effects yet.

## 6. Integration

Design labels only; reconcile actual Level 5 content before registering: l5_lounge_reunited, l5_lounge_reflection_seen (optional), l5_preliminary_tests_complete. If testing is interactive use one flag per required station; no need to invent a new counter. Use existing dialogue/script conventions, narrator fallback for unavailable poses, and existing NPC presence flags/animations. Checkpoint after safe reunion or completed tests, not inside scripted input lock. Re-entry/reload cannot duplicate reunion, strand companion, or block progress. Preserve board, inventory, resources and story party. No new engine implementation, canonical artwork or executable dialogue data changed here.

Open for author review: optional dialogue, exact station interaction vs montage, reflection placement, and time compression. Next scene: group testing, impatient participant, crimson ichor, unidentified Sadem/Xeras, perception breakdown and Sleep.
