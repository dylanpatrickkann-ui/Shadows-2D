# Level 6 — Infiltration: opening and design boundary

Working title and level ID subject to current repo conventions. Live authorities: `design/levels/level6_infiltration.md` and `design/dialogues/level5_the_study_new_innsmouth.md`. This is a production summary, not a replacement for the live design. The actual infiltration is implied, not depicted in the novel; the author wants original gameplay here. Later map and narrative outcomes are not approved yet.

## Confirmed requirements

- Start Rose's first playable level immediately after her interlude. Evan and Alex's persistent state survives the switch.
- Reuse Level 5 New Innsmouth Station and medical plaza exactly, including geometry, camera, appearance and landmarks. Keep level-specific interactions separate; avoid duplicate spatial masters. Start at the same station, not on the Blue Rose. Do not replay the boys' train or admission story.
- Same existing bin `pz_bin`, sprite `ra_bin`, at x=225, y=221.36 in the reviewed `medical_plaza` room. Confirm coordinates in latest level. Current plaza camera 2x follow. Durran's staff pass is hidden in that can.
- Level 5: optional inspection; Evan notices a medical pass, considers it none of his business and leaves it. No item pickup or quest, no change to Rose's pickup. Separate interaction from nearby directory/airship triggers.
- Level 6: required single staff-pass pickup at that same bin. Obtain item/flag once, then objective advances toward the hospital. No universal clearance. Character-specific interactions and separate flags. Exact item ID and inventory model to reconcile with current registry.
- Attacks disabled throughout this section; no offense-based solutions, takedowns or compulsory combat. Preserve movement, ordinary interactions and Lockpick. Verify all relevant attack entry points, not just one button. Restriction is scoped to the level; no permanent stat or skill-tree changes.
- Introduce existing `lockpick` utility (owner Rose, engineer, no character resource). Do not invent a competing ability or replace it with reconnaissance. Design intent locked: opens locks. Handler was open when reviewed.

## Dialogue and objectives

Level 5 optional interaction (author-directed substance; minor adaptation in Git):

EVAN (thought): Huh. Some medical pass or whatever.
EVAN (thought): None of my business.

Level 6 opening (proposed, not manuscript dialogue):

ROSE (thought): Alright, Durran. Let's see what you've got for me.
Objective: Retrieve the staff pass.
*Rose interacts with the bin.*
ROSE: Perfect.
Acquire Staff Pass. Objective: Enter the hospital.

## Future original gameplay proposals — not approved implementation

A compact interconnected hospital sandbox; conventional clinical areas conceal the Project. Candidate progression: station, plaza, authorized entrance, staff/service/administration game spaces, record-room objective. Exact hospital entry, restricted interiors, discoveries, evidence, mission outcome, escape and sequel transition require author review. Reuse Level 5 clinical art. No invented mandatory combat, rescue, or final revelation. Most staff are ordinary hospital personnel. Optional environmental records and conversations are candidates only.

Stealth: readable abstract game sight/occlusion, noise, suspicion (unaware/suspicious/investigating/alerted), access permissions and observation. Recoverable errors and noncombat recovery; no locked thresholds, timers, guard arrangements or alarm consequence. Use logical world geometry rather than pixel overlap; camera zoom independent of detection. Keep systems opt-in and reusable. Reconnaissance is an unapproved concept, not a current utility.

Lockpick tutorial: safe compatible object, later combine with abstract stealth pressure, optional exploration. Proposed short interruptible progress action, persistent unlock on success, unchanged locked state on cancellation. Distinguish compatible locks from key/pass/story gates. No real lock simulation, resource/cost, timing or control binding specified. Do not implement a final handler or stealth mechanics without reconciling current engineering and author approval. Art approval does not approve the text or gameplay printed on the boards.
