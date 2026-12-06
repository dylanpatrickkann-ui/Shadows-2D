# Level 5 — The Study: air-train dialogue

Status: author-approved for implementation (2026-11-29); integrated 2026-11-29 (`content/levels/level5_the_study/dialogue/`, via `tools/layout_level5.py`; deviations listed in `design/levels/level5_the_study.md`). This Markdown is the authoritative dialogue specification; retain adaptation provenance below. Source: author's supplied novel excerpt beginning aboard the air-train. Mandatory spoken dialogue follows the excerpt; optional interactions, stage direction implementation, objective wording and announcement are proposed game adaptations, not additional manuscript canon.

## 1. Opening — study conversation

Controlled character Evan; Alex accompanying him, board under arm. Start at rear of a single passenger car, a generous distance from others. Night outside (game continuity). Motion continues during conversation. Trigger automatically once on entry after a short establishing beat; ordinary locomotion suspended during dialogue. No timed response or choice to skip the story.

*Alex hugs his board a little closer under his arm, head lolling lazily.*

ALEX: You're totally sure about this, yo? I mean, it is a fuckton of cash, but...

EVAN: You shouldn't have dosed up before coming with me.

ALEX: Shit, man, I thought it'd calm me down.

EVAN: Dopehead.

ALEX: Takes one to know one.

*Evan's phone rings.*

Continue directly to phone call.

## 2. Phone call — Emera

EVAN: Are you fucking serious...?

*Evan considers letting it ring, then answers.*

EVAN: Hello?

EMERA (phone): Evan?

EVAN: Yeah.

EMERA (phone): How are...?

*She trails off.*

EMERA (phone): Look, we need to talk. I know you... that we...

EVAN: Please don't do this.

EMERA (phone): We need to. You know we do.

EVAN: Fine. Can I get back to you? I'm kind of in the middle of something.

EMERA (phone): You'd better call me back, Brewer.

EVAN: I will. Once I'm done.

*A brief pause.*

EVAN: Take care of yourself.

EMERA (phone): You, too.

*Evan hangs up. Alex watches from the corner of his eye but says nothing.*

Return player control. Emera is a remote speaker, never spawned in this room. Use existing phone pose or narrator fallback; no new artwork dependency. Preserve Alex's silence immediately after the call. No relationship scoring, missed-call branch or mandatory phone-answer interaction.

## 3. Optional interactions (new adaptation, author review)

Available only after the call; no rewards or requirements. Keep each brief and repeatable only where useful. No new districts, medical facts or detailed transit lore.

Phone, one-time internal thought:
EVAN (thought): We used to end those calls with "I love you."

Window:
EVAN (thought): At least the view's nice.

Study flyer (or existing tablet/phone if flyer prop unavailable):
EVAN (thought): Five thousand dollars. They confirmed everything on the flyer when I called.

Passenger reading, optional ambient line:
PASSENGER: Sorry, was I in your way?

No mandatory passenger interaction. Keep seated passengers using background animations and avoid intrusive dialogue pop-ups. The above lines are proposed, not verbatim manuscript (including currency terminology; reconcile with existing flyer text before integration). Do not grant the study compensation here.

## 4. Arrival (new adaptation)

ANNOUNCEMENT: Now arriving at New Innsmouth.

*The city scenery gradually slows. The train comes to a stop.*

Objective: Leave the train.

Door becomes usable after arrival. Exit to New Innsmouth station; proceed toward plaza in next scene. No required additional Alex dialogue; preserve quiet aftermath of phone call.

## 5. Proposed state and integration

Design labels only; register or reconcile with actual existing content IDs before implementation.
- l5_train_call_complete: set when mandatory conversation and phone call conclude, not before.
- l5_train_phone_reflection_seen: optional one-shot reflection.
- l5_train_arrived: set after arrival announcement and scenery stop; unlock exit.
- Allow optional exploration after call; arrival may trigger automatically after a short interval or via a clearly marked continue/arrival interaction. Do not trap player in real-time waiting; exact timing open for author review. Suggested approach: optional interactable exit/arrival cue immediately available after call, allowing player to finish exploring before departing; script slows motion and unlocks door. Do not require unimplemented timers.
- Existing background_motion.in_dialogue = move. background_speed effect tween to zero at arrival, no phase reset. On reload/re-entry with arrival flag, ensure scenery stopped and exit available; use existing engine conventions rather than inventing a new API.
- Use standard narrator stage directions for unavailable poses. 1–3 lines per dialogue node. Spoken choices absent in mandatory dialogue. No resource mutation, Awakening, combat or actual drug-use interaction.
- Stable checkpoint before mandatory conversation or after safe completion; no saved in-progress input lock. Ensure no duplicated calls on re-entry after completion, and no softlock from optional interactions or skipped presentation.

Open for review: optional lines, arrival trigger and exact duration, UI treatment of remote speaker, whether to display internal reflection automatically or only on phone inspection. No engine/content changes made.
