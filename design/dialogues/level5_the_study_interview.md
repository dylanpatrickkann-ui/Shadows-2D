# Level 5 — The Study: Evan's private interview

Status: author-approved for implementation (2026-11-29); integrated 2026-11-29 (`content/levels/level5_the_study/dialogue/`, via `tools/layout_level5.py`; deviations listed in `design/levels/level5_the_study.md`). This Markdown is the authoritative dialogue specification; retain adaptation provenance below. Continues level5_the_study_new_innsmouth.md. Source: supplied novel excerpt. Direct manuscript dialogue is preserved at the wristband, Cassandra Brewer and waiver beats; opening questions, player response branches and transition staging are proposed adaptations. Choices affect Evan's manner of answering, not canonical medical history, statistics, qualification or outcome. Do not invent exact quantities, diagnoses, school/work history, or legal guarantees beyond the excerpt.

## 1. Routine questions

*Evan sits across from the doctor. She reviews his information and smiles pleasantly.*

DOCTOR: Before we begin, I'd like to ask you a few questions about your history with ichor.
EVAN: Sure.
DOCTOR: How would you describe the impact ichor has had on your daily life?

| Player response | Destination |
|---|---|
| It helps me get through the day. | A |
| I manage. I go to school. I have a life. | B |
| It depends. Sometimes it helps me concentrate. Sometimes I just want to stop thinking. | C |

### A — Open
DOCTOR: And how do you feel on days when you don't take it?
EVAN: Not great.
Next: routine convergence.

### B — Defensive
DOCTOR: I'm not suggesting otherwise. We're interested in your experience with the substance.
EVAN: Right.
Next: routine convergence.

### C — Analytical
DOCTOR: Would you describe that second effect as particularly desirable?
EVAN: Sometimes.
Next: routine convergence.

### Routine convergence
DOCTOR: I see.
*She makes a note.*

*The doctor asks about frequency, amount, other substances and Evan's reasons for using ichor.*

No numeric dosage answers or player character-stat questionnaire. Any expanded responses require author review. The dialogue choices do not set lasting state or affect the Sanity system.

## 2. Psychological history

DOCTOR: Any other underlying psychological or medical illnesses?
*Evan hesitates.*

| Player response | Destination |
|---|---|
| I, uh... | D |
| Is this going to affect whether I qualify? | E |
| *Say nothing.* | F |

### D — Attempt to explain
*He struggles to find the words.*
Next: wristband.

### E — Question the doctor
DOCTOR: We need an accurate medical history to conduct the study.
EVAN: Okay.
Next: wristband.

### F — Silence
*Evan looks down at his wrist.*
Next: wristband.

### Wristband (mandatory)
*Evan extends his arm and lowers his wristband, revealing three old scars. The doctor makes a note without commenting.*

Use restrained staging, not graphic close-ups. Narrator fallback acceptable; reference-verified dedicated wristband animation not yet available. No graphic flashback or player choice to simulate self-injury. The doctor is professionally pleasant; no ominous expression, threat or intrusive speech.

## 3. Cassandra Brewer

*More questions follow: education, work history, family.*

DOCTOR: Your mother was Cassandra Brewer, correct?
EVAN: This is supposed to be anonymous.
DOCTOR: Everything is confidential, I assure you. She was a medic, lost in the Fall, correct?
EVAN: Yeah, thanks for the reminder. I got a question. What are we doing for the study?

Preserve the unbranched manuscript exchange. No invented details about Cassandra's death or the doctor's sources. The abrupt shift from a routine interview to personal knowledge is the tension.

## 4. Waiver

DOCTOR: We want to study the effects of the ichor on subjects in real-time, so we'll medically administer dosages for you.
DOCTOR: And we'll be monitoring your physical and psychological responses. Please just sign this waiver.

*She slides a clipboard across the table.*

Optional interaction: inspect waiver before signing.
EVAN (thought): Anonymity's guaranteed. Alright.

This line is a proposed adaptation of Evan's reading in the excerpt, not a claim about the true enforceability or honesty of the document. No full invented legal text. No alternate terms, mandatory legal puzzle or permanent refusal branch.

Required action: *Sign the waiver.*

*Evan signs and passes the clipboard back.*

DOCTOR: Excellent. Thank you.

*The doctor leads him back to the lounge.*

Objective: Wait for Alex.

## 5. Progression and integration

Proposed design labels (reconcile with actual Level 5 implementation): l5_interview_complete, l5_waiver_signed. One-time entry; conversation branches converge; mandatory sign action advances. Do not duplicate spoken choice text in target nodes. Use narrator for action choices and stage directions. Keep 1–3 lines per node. Waiver inspect is optional and cannot softlock or require unavailable art. If sign is presented in dialogue, it is a single action choice (may inspect first); if prop-based, clear objective and safe exit gating. Set completion flags at safe completion and checkpoint after transfer to lounge using existing save policy. No study compensation yet, no power unlock, no actual resource mutation, no new mechanics, no Alex interview depicted. Preserve Alex's party ownership while temporarily absent. No player-visible Sadem/Xeras identity. Test all branches, re-entry and interrupted dialogue/scene transitions.

Next: lounge reunion, Alex's absent father, Evan's grief, and the medical testing montage.
