# Level 5 — The Study

Status: draft for author review. Narrative beats below are from the supplied novel excerpt; environmental staging, optional gameplay and timings are proposals. Level 4 remains the Alpha vertical slice for later polish. Do not reopen its implementation as part of this design.

## Scope

Evan controlled, Alex accompanies him and carries his skateboard. Start on Haven air-train after the boys meet; the exact Level 4 reunion dialogue is still open. End when the white-haired doctor tells Evan "Sleep" and Evan loses consciousness. Do not depict the next scene or unlock powers yet. No combat, boss encounter, actual medical quiz, repair/crafting or board scoring. Use existing camera, lighting, prop, dialogue and scripted-beat systems wherever possible. No new mandatory mechanics pending review.

Time continuity: Level 4 was approved as nighttime, whereas the novel passage mentions the sky fully darkening during medical testing. For this game draft retain nighttime continuity, let the passage of hours be shown through transitions/announcements, and leave exact time-of-day reconciliation for the author. Do not reset to daytime without approval.

## Sequence and rooms

1. Air-train rear passenger compartment. Begin with Evan and Alex keeping their distance from fellow passengers. Alex is visibly lethargic and hugs his board. Dialogue: "You're totally sure about this, yo? I mean, it is a fuckton of cash, but..." / "You shouldn't have dosed up before coming with me." / "Shit, man, I thought it'd calm me down." / "Dopehead." / "Takes one to know one." Emera calls Evan; use the supplied excerpt exchange, including her insistence on talking, Evan promising to call back, and their sad goodbyes. Alex notices but does not comment. Brief optional window or passenger observations, then arrival. No phone dialogue choice that removes the conversation, no mandatory minigame.
2. New Innsmouth station exit and central plaza. Medical school visible beyond trees: prestigious white dome and classical architecture. Secondary research building is steel and glass, with entrance murals of Elysian progress. Make the contrast architectural, not an obvious villain lair. Optional inspection of directory, study entrance, murals and campus skyline; signage should guide the player. Evan has already called the study and verified the flyer details; his reassurance about a possible police sting may be presented as internal dialogue, not a factual legal claim about the real world. Alex: "Ugh, I hate that medical smell. Reminds me of rehab." Evan: "Think of the money."
3. Research lobby. White tile, harsh clinical light, abstract art, reception, queue/seating and clean modern magitek fixtures. Receptionist checks them in, obtains medical information, escorts them. Separate interviews for stated privacy. Use a scripted movement/transition to separate Alex from Evan and restore party later; do not lose board or change permanent party state.
4. Interview. Compact room with table, chairs, clipboard/tablet, doctor. Questions cover ichor amount, frequency, impact, other drugs, reason, psychological/medical illness, education, work and family. The excerpt does not specify numerical doses or answers to most questions; do not invent canonical medical data. Evan silently reveals three old scars under his wristband; handle with restrained staging or dialogue, no graphic close-up required. Doctor makes note without comment. Preserve "Your mother was Cassandra Brewer, correct?" / "This is supposed to be anonymous" and the doctor's reference to her being a medic lost in the Fall. Waiver guarantees anonymity according to Evan's reading; doctor explains medically administered doses and monitoring. Evan signs. Player may advance dialogue or inspect waiver, but no alternate branch allowing the canonical scene to be skipped. Do not add legal or clinical assurances beyond the excerpt.
5. Waiting lounge. Evan waits, then Alex returns approximately half an hour later in story time (not real-time). Preserve exchange about Alex's father, Darcy barely remembering him, Aether-core memory, mutual laughter and Evan's grief. Link to father's hallway photo thematically, not as a prerequisite. Alex's defensive grin matters; no gratuitous joke at his expense.
6. Medical testing wing. Questionnaires, checking vitals, drawing blood, standard Aetheric analysis. These take hours in story time. Propose short station interactions and/or compressed montage with lighting/time transition; no needle minigame, medical accuracy scoring, or tedious wait. Use neutral efficient equipment and staff. Don't introduce new supernatural player abilities. If station interactions used, clear objective and no softlock on skipped optional detail.
7. Group testing room. Thirteen participants total: Evan, Alex, eleven others, mixed ages with most around Evan's age. Doctor and two newly observed men: white-haired hawkish lab-coated man with ponytail, older scarred grim man. No names or identities revealed in excerpt; maintain mystery. Older man appears to watch them; Evan thinks he sees faint red in irises. Impatient young woman asks for the promised ichor. Doctor says samples tailored to biological metrics, psychological profile and past use; do not exchange them, take entire dose. Labeled vials in metal box, glowing ruby rust. Sequence is narrative, not a drug-use tutorial or consumable reward. Evan/Alex take theirs and other participants collapse.
8. Perception breakdown. Begin with gradual sensory attenuation, hazy/thinning surroundings and fleeting impossible vistas; then slowed limbs, muffled sound, Evan misses chair and falls. Darkness and indistinct voices surround him. Other participants down, some motionless or twitching, Alex also down. White-haired man leans over trembling woman; she goes still. He approaches Evan, red eyes shine, implied mental tendrils. Exact line "Sleep." End in darkness. No fight, resistance skill check or premature warlock unlock. Preserve user accessibility: avoid flashing/strobing and excessive camera shake; provide reduced-effect fallback. Keep HUD legible until intentional fade.

## Visual design

- Air-train: futuristic Haven public transport, Art Deco geometric trim combined with advanced technology, passenger seats/handrails/doors, broad windows with moving night skyline. Use layered parallax instead of moving entire room. Compact rear compartment with bounded camera; urban exterior not physically simulated.
- Plaza: pale monumental classical medical campus contrasted with modern research annex, trees, paths, signage, public infrastructure. Night architectural lighting maintains continuity; not abandoned, ruined or Gothic.
- Clinic: clean white tile, steel/glass, abstract art, strong cool white lighting, restrained cyan display accents and occasional warm neutral waiting furniture. Modern equipment, not a retro asylum. Make spaces believable relative to current Alex/Evan scale, not viewport-sized by default.
- Testing room: enough floor space and seating for all thirteen participants, staff and observation. Show participant variety and keep important actors visible. Early room ordinary; final horror generated by separate scripted visual/audio layers rather than baking eldritch marks into walls.
- Sensory effects use room lighting and existing scripted sequence support where feasible. Possible additions: gradual color attenuation, vignette, audio low-pass, slowly drifting silhouettes, short non-strobing overlay, input restriction during collapse. Prefer reusable, optional effect system only if existing renderer lacks it. Effects do not alter game stats, grant powers or simulate real dosage.

## Asset assessment and production plan

Reuse current Evan/Alex/Emera art, Haven architecture/skyline, civilian NPCs, interior creation kit, tablet/phone, chairs, lights and existing ichor item art where compatible. Confirm current registries before making duplicate art.
New source batches proposed:
- Air-train construction kit: shell, doors, windows, seats, handrails, displays, platform/station modules and night parallax.
- Medical campus: white dome/classical colonnades, landscaped plaza, modern steel/glass research entrance, Elysian progress murals and wayfinding.
- Clinical interior creation kit: clean walls/floors/doors, reception desk, seating, abstract art, office/interview furniture, fixtures.
- Medical equipment: monitors, vitals station, blood collection props (non-graphic), Aetheric scanner, labeled ichor vials and case, group testing seating.
- Medical staff and participants: receptionist, interviewer/doctor, white-haired man, scarred older man, impatient woman and varied generic participant sprites. Combine reusable existing civilians with new art; do not clone same person across all seats.
- Scene animation/effects candidates: phone conversation, Alex holding board/lethargy, Evan wristband gesture, clipboard signing, seated/standing and collapse poses, subtle red eyes, fade and sensory distortion. Canonical character atlas remains authoritative.

## Alpha priorities and acceptance

First develop train and campus design/art; then clinic rooms and dialogue; then scripted testing and ending. Keep dialogue and story adaptations in design until approved; integrate engine data through existing repository pipeline. No new art or engine implementation implied by this document.

Acceptance: arrival and check-in lead to separate interview; Alex returns correctly; medical testing time compressed; group has 13 participants; white-haired and scarred men not prematurely named; final event occurs once, no player combat or powers; input locks and transitions cannot softlock; checkpoint/reload does not duplicate state/rewards; no payment actually granted in this passage; no item/Sanity change unless specifically approved. Existing levels unaffected. Validate and regression-test when implemented.

Open author decisions: level title, exact time continuity, optional interaction density, train station/plaza geography, whether medical tests are walkable or montage, final visual effect intensity, and exact transition after Sleep. All numbers, room dimensions and runtime are provisional except the source participant count and quoted story details.

## Implementation status (2026-11-29, first full pass)

Playable end to end: title menu "Level 5: The Study" (engine level `study`, master `content/levels/level5_the_study/`,
layout `tools/layout_level5.py`). Probes: `tests/regression/level5.js` (46 checks). Not author-playtested.

| Room | Built from | Notes |
|---|---|---|
| `air_train` | train interior modules, 8 animated layers (city strips, industrial strip, airships) behind 3 masked windows | call is mandatory (script + linear dialogue); scenery eases to 0 over 7 s; doors unlock after `l5_train_arrived` |
| `new_innsmouth_station` | station modules, parked exterior car, derived departures board (Haven names), night layer | stairs to the plaza |
| `medical_plaza` | classical school modules (background), research annex, murals, trees, lamps, monument, drones (static props) | 2x camera (establishing shot); entrance exchange unlocks the annex |
| `research_lobby` | clinic kit, reception desk, receptionist | check-in narration; Alex hidden while at his interview |
| `interview_room` | clinic kit, workstation desk, physician candidate B | excerpt dialogue; waiver -> fade -> lounge |
| `research_lounge` | clinic kit, armchairs | compressed wait, father exchange (`l5_reunited`) |
| `testing_wing` | clinic kit + medical equipment, Aetheric analyzer (idle cyan -> active crimson), night window | four stations in any order: terminal + nurse/nurse/tech dialogues |
| `group_testing` | clinic kit, 11 participants + Evan + Alex, attending doctor, Sadem, Xeras | scripted dose and exposure; ends once at "Sleep." |

Decisions taken here (open to change): medical tests are short walkable stations (no montage screen); hours pass via
narration; Evan stands (weak) before falling so the empty chair appears; Sadem "approaches" by a second placement under
the intrusion darkness (no scripted NPC walking in the engine); impatient woman = participant_06; the phone call uses
an "Emera (phone)" speaker label. Unsupported in the engine and not invented: NPC walk paths, emissive masks (lights use
existing sources + glow), audio (whispers/muffle mixed but silent). Visual debt: `art/character_art_registry.json`.

## Approved dialogue integration (2026-11-29)

Sources: the five author-approved drafts in `design/dialogues/level5_the_study_*.md` (authoritative). Converted by
`tools/layout_level5.py` into 45 files in `content/levels/level5_the_study/dialogue/` (each file's notes name its
source section). Spoken lines are verbatim; stage directions are narrator nodes; "(thought)" lines use the speaker label
"Evan (thinking)". Tested by `tests/regression/level5.js` (66 checks: every interview branch, all optional interactions,
companion separation/reunion, room transitions, checkpoint reloads, single end).

Flag names: the existing ids are kept and mapped to the drafts' proposed labels in `content/flags.json` (e.g.
`l5_train_call_done` = l5_train_call_complete, `l5_study_done` = l5_study_complete).

Deviations and staging choices (for author review):
- Air-train: arrival is player-initiated at the doors (the draft's suggested option). Evan's phone has no UI, so the phone
  reflection is an interaction at the rear bench; the study flyer thought is the phone's second interaction (no flyer prop).
- Plaza: the airship observation is anchored to a static airship added to the plaza sky; the drone observation uses the
  cleaning drone (groundskeeping). The sting conversation is talking to Alex.
- Reception and interview: the escort is a fade + room change (no NPC pathing). The interview starts on entering the room.
- Lounge: the doctor's lines play as the lounge fades in (she is not spawned there). "Sit and wait" is narrated and
  advances through a fade. The staff summons plays when Evan heads for the door (or presses it). "Could use some ichor
  right now." appears on the phone only when Evan carries ichor; nothing is consumed.
- Tests: four stations in any order; the vitals doctor is the reusable nurse actor labelled "Doctor".
- Group room: optional lines assigned to participant_01 (nervous young man), _05 (student), _06 (impatient woman),
  _10/_11 (elderly). The scarred-man inspection is talking to him. "He reaches for the chair, misses" is staged by
  Evan's weak -> fall poses after the narration.
- Minimal adaptations added only for repeat interactions or time passage (not in the drafts): "Alex nods toward the
  annex." (plaza, after the sting talk), "Alex doesn't say anything. Neither does Evan." (lounge, after the reflection),
  "Alex waits his turn." (tests, before all stations), station repeat lines ("That's everything from you.", "You're all
  set."), "Evan sits down to wait for Alex.", and "Outside, it's full dark now." in the summons narration (night continuity).
- No journal system exists in the prototype, so there are no journal entries; NPC tags and speaker labels keep Sadem and
  Xeras anonymous. NPCs without dialogue answer E with "...". No audio (whispers/muffle mixed but silent).
Missing animations (narrator fallback): `scene_animation_debt` in `art/character_art_registry.json`.
