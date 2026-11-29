# Level 5 — The Study: New Innsmouth arrival and admissions

Status: author-approved for implementation (2026-11-29); integrated 2026-11-29 (`content/levels/level5_the_study/dialogue/`, via `tools/layout_level5.py`; deviations listed in `design/levels/level5_the_study.md`). This Markdown is the authoritative dialogue specification; retain adaptation provenance below. Continues level5_the_study_air_train.md. Source: author's supplied novel excerpt from the duo stepping off the air-train through separate interviews. Only the medical smell/rehab and money lines are direct spoken dialogue from this portion; other lines are proposed adaptations of narration or new optional dialogue. Maintain nighttime game continuity. Do not reveal the Project or make the public facility visibly sinister.

## 1. Station arrival

*The doors open. Evan and Alex step onto the platform.*

Optional conversation (new):
ALEX: Yo, you know where we're going, right?
EVAN: Medical school's supposed to be right outside the station.
ALEX: Sweet. Less walking.

Objective: Find the clinical research facility.
Player may proceed immediately through station signage toward central plaza. No mandatory transit puzzle or new ticket cost.

## 2. Central plaza

Evan controlled; Alex accompanies him, board carried rather than ridden. Main white-domed classical medical school visible beyond a row of trees; modern steel/glass research annex is the actual destination. Elysian progress murals cover entrance walls. Maintain approved architecture and nighttime lighting; signs and normal activity should communicate a functioning campus. No overt Beyond intrusions yet.

Optional one-shot environmental observations (new):
- Medical school dome — EVAN: That's the main campus. Probably worth sketching sometime.
- Scientific progress mural — EVAN: I wonder how long something like this takes to make.
- Groundskeeping drone — ALEX: Little dude's probably got a better work ethic than me.
- Campus directory — EVAN: Clinical research annex. This way.
- Passing airship — ALEX: Man, I'd love to get my hands on one of those engines.

Airship observation only if an airship is actually visible or the interaction has a sensible fixed anchor; otherwise omit. No sketch collectible, currency or item reward implied. Companion barks only when Alex is present. Optional content cannot gate progress.

### Staff pass foreshadowing — author-directed addition (2026-11-29; integrated 2026-11-29)

Existing plaza prop: `pz_bin` (`ra_bin`, at x=225, y=221.36 in current medical_plaza room). Preserve its appearance and location for Rose's return in Level 6. Optional one-shot interaction, using a separate observation trigger near the can and not overlapping existing directory/airship interactions. Suggested dialogue ID `l5_obs_staff_pass` (verify availability).

EVAN (thought): Huh. Some medical pass or whatever.
EVAN (thought): None of my business.

No pickup, inventory grant, quest marker, journal revelation, flag consumed by Level 6, or compulsory interaction. Leave pass in place regardless of whether Evan inspects it. Author supplied the substance of both lines; "Huh" and split into two lines are minor adaptation. Update tools/layout_level5.py and regenerated level/dialogue masters through the existing pipeline when implementing; do not silently patch generated content alone. Existing Level 5 integration remains intact. Integrated 2026-11-29: trigger `obs_staff_pass` in `tools/layout_level5.py` (interact only, one-shot, box in front of the bin clear of the directory/airship boxes), dialogue `l5_obs_staff_pass` (two `evan_thought` lines).

## 3. Study reassurance (optional conversation; adaptation of internal narration)

Trigger: speak to Alex in the plaza before entrance; one-time. No required branch or police encounter. Evan's confidence reflects his subjective judgment, not an authoritative statement of law.

ALEX: You sure this ain't some kinda sting?
EVAN: I called ahead. Everything on the flyer checked out.
ALEX: Yeah, but cops can lie, right?
EVAN: My dad's a cop, Alex. I know how this stuff works.
EVAN: They can't advertise free ichor, ask us to show up and then arrest us for it. I'd have a field day with that.
ALEX: Alright, man. You're the expert.

End. No approval/relationship mechanic. Preserve Alex's residual apprehension without making him omniscient; Evan believes his own reasoning. Do not frame this as reliable real-world legal advice. 

## 4. Entrance (mandatory, manuscript dialogue)

*Alex wrinkles his nose as they approach the annex.*

ALEX: Ugh, I hate that medical smell.
ALEX: Reminds me of rehab.
EVAN: Think of the money.

*Alex shrugs.*

Enter research facility. Trigger at doorway once; do not interrupt optional conversation. Objective: Check in at reception.

## 5. Reception (proposed dialogue adapting narrated events)

Clinical white tile, harsh light, abstract art, working terminals. Receptionist is ordinary professional staff. Interact with desk to initiate. No invented demographic/medical history fields or actual questionnaire input.

RECEPTIONIST: Good evening. How can I help you?
EVAN: We're here for the ichor study. I called earlier.
RECEPTIONIST: Of course. I'll just need some information from both of you.

*She checks them in and enters their medical information.*

RECEPTIONIST: We'll be interviewing you separately, for privacy reasons.
ALEX: Separately?
RECEPTIONIST: It's strictly procedure.
EVAN: Alright.

*She indicates the interview rooms.*

RECEPTIONIST: If you'll follow me, please.

Transition: receptionist escorts them; Alex is taken to his separate interview, Evan to his. Use existing scripted movement/room transitions or narrator fallback; do not invent unsupported NPC pathing. Preserve board ownership and party membership independently of temporary actor visibility. Do not show Alex's private interview or reveal Sadem/Xeras identities.

Objective: Complete the interview.

## 6. Progression and acceptance

Proposed labels only, reconcile with existing content/flags and current Level 5 implementation:
- l5_annex_arrival_complete: mandatory entrance exchange completed; gate replay.
- l5_reception_complete: check-in conversation and safe transition complete.
- Optional reassurance/reflection flags if one-shot behavior needed.
- Mandatory entrance and reception remain linear; optional observations and reassurance are player-initiated. No choice that abandons study or changes canon. No actual payment, study dose, Sanity change, power unlock, combat, or new equipment reward.
- Use 1–3 lines per dialogue node, narrator stage directions and existing speaker IDs. Keep input locks scoped, and restore control after transitions. A reload cannot duplicate check-in or strand Alex; use stable checkpoints and existing save conventions.
- Reuse art and lighting, no new production art required. Exact staging, optional text and admissions exchange pending author review. No engine or content files modified here.

Next: Evan's private interview, including Cassandra Brewer, wristband gesture and waiver.
