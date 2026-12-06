# Level 5 — The Study: group session and exposure

Status: author-approved for implementation (2026-11-29); integrated 2026-11-29 (`content/levels/level5_the_study/dialogue/`, via `tools/layout_level5.py`; deviations listed in `design/levels/level5_the_study.md`). This Markdown is the authoritative dialogue specification; retain adaptation provenance below. Continues level5_the_study_lounge.md. Basis: existing level5_the_study.md design and recovered portions of supplied novel excerpt. Original impatient participant and tailored dosage instructions preserved; final "Sleep" preserved from existing level plan. Full verbatim original passage could not be recovered this turn; all other spoken lines and internal narration below are proposed adaptations. Do not present them as manuscript quotations.

## 1. Enter group room

*Staff ushers the boys into a room with eleven other volunteers: thirteen participants total, mostly young, two elderly.*

ALEX: Finally.
EVAN: You've got somewhere else to be?
ALEX: Nah. Just getting bored.

Optional player-initiated conversations (new):
- Impatient young woman: Been here for hours. They could at least give us something to eat.
- Nervous young man: You guys ever done one of these studies before?
- University student: Five thousand dollars. That's practically my entire semester taken care of.
- Elderly man: Very thorough, aren't they? I don't think my own doctor's ever asked me that many questions.
- Elderly woman: They've all been very pleasant so far.

Optional conversations end immediately; no required responses or rewards. No need to spawn additional participants. Alex carries board. Staff and observers not included in participant count. Objective: Take your seat.

## 2. Observers

White-haired doctor (internal identity Sadem): hawkish, glasses, white ponytail, lab coat. Scarred man (internal identity Xeras): stern, upright, hands clasped behind back. Use approved Bibles. Player-facing names remain generic, including journal, dialogue speaker labels and interaction prompts. No conversation with either.

Optional inspection of scarred man:
EVAN (thought): That guy doesn't look much like a doctor.
*For an instant, Evan thinks he sees a faint red glow in the man's eyes.*
EVAN (thought): Must be the lighting.

Use subtle actor-local crimson eye glow, not general hallucination flood; no new stat effects. Optional inspection is never required. No implication that Evan consciously recognizes a warlock.

## 3. Administration

Trigger: player takes assigned seat after exploring. Start one-time mandatory linear scene.
*Attending physician addresses room.*
DOCTOR: This evening we'll be conducting our first series of physiological tests. You'll shortly be receiving your promised dosage of ichor.
IMPATIENT WOMAN: Hey, enough waiting around. Let's get that free shit.
*Alex snickers.*
DOCTOR: Now, your dosage has been based on your biological metrics, psychological profile, and past history of use, so do not exchange samples. And take the entire dose.
*Attendant opens metal case with labeled ruby-rust vials and distributes samples.*

No exact quantity or procedural simulation, no actual inventory item grant, no transfer, payment or alternate refusal branch. Both boys consume as part of the scripted scene without hesitation, following source. No interaction to consume as ordinary gameplay.

## 4. Onset

*Evan and Alex take their samples. For a moment, everything seems pleasantly hazy.*
EVAN (thought): Huh. That's nice.

*The room begins to look strangely insubstantial.*
EVAN (thought): Something's... different.

*Voices become indistinct. Evan tries to steady himself. He reaches for the chair, misses, and falls.*

These internal lines are proposed; optionally omit the first two if presentation conveys the source's pleasant haze and increasing disorientation better. Do not add loud exposition, screams from the boys or early knowledge of the Beyond. Scene is now fully scripted; no escape, QTE, resistance check or combat. Use gradual authored perception cues, shared hallucination pool with restrained fleeting Evan-specific graphite/ink geometry (Evan viewpoint). No Alex-specific hallucinations unless a later explicit Alex-viewpoint scene is approved. No stat changes, Awakening flags or unlocks. No strobing, reduced-distortion accessibility respected. Sound attenuation when audio support exists; use visual/narrator fallback otherwise.

## 5. Collapse

*Evan lies on the floor. Alex has fallen nearby, motionless. Other volunteers have also collapsed, some twitching.*

Stage eleven NPC reactions: nine younger volunteers can fall to floor; two elderly remain slumped in seats per approved art. Offset reactions naturally; no implication that anyone is confirmed dead. Preserve board ownership; prop can remain beside Alex if existing staging supports it. No player movement at this point. Use available provisional hero collapse sprites and participant animations, narrator fallback if missing.

*The white-haired doctor bends over a trembling woman. She goes still. He turns toward Evan and approaches.*

EVAN (thought): Alex...

*The doctor's irises glow crimson. Something seems to reach into Evan's mind.*

WHITE-HAIRED DOCTOR: Sleep.

*Fade to black.*

The proposed "Alex..." is Evan's internal thought, not spoken; omit if it disrupts source pacing. Do not reveal whether the woman lives or dies. Keep Sadem's action calm and clinical, not a speech or combat encounter. "Sleep" is the last line. End Level 5 after fade; no next scene or abilities shown.

## 6. Integration and acceptance

Design labels only; reconcile live level content: l5_group_session_started, l5_study_complete. Use existing dialogue node convention (1–3 lines, narrator stage directions), NPC animation effects, perception/intrusion/fade/script effects as supported, and existing level transition. Entry chair marks start; optional interactions cannot gate it. Save safe pre-session checkpoint; no persistent partially collapsed state or locked inputs on reload. On interrupted/restarted scene follow existing engine checkpoint policy. End exactly once. HUD legible until deliberate fade. No new player powers, true Sanity drain, ichor reward, marks reward, irreversible death flags or forced real-time waits. Validate regression and capture screenshots of ordinary room, onset, collapse, Sadem approach and final fade. No new engine files or executable dialogue data modified here.

Open author decisions: proposed optional conversations, internal thoughts, exact perceptual intensity/timing, minor staging. Character names in this document are developer-facing only. Source discrepancy: manuscript describes others falling; elderly seated collapse is previously approved game staging. Night continuity remains established.
