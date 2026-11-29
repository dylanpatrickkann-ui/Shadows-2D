# Level 5 — scene and progression plan

Adaptation of the supplied Book One excerpt. Dialogue below uses source lines wherever provided; connective lines and proposed flag names are implementation suggestions, not canonical manuscript text. Keep the level linear, with optional environmental observations. No skill checks, fail states, medical quiz or mandatory minigames. Room sizes and cameras are to be measured in the existing coordinate system; no invented locked numerical geometry. Keep Level 4 meeting scene unresolved if not yet implemented: start on the train, no need to add a new reunion.

## 1. Air-train (air_train)
Single playable car, rear compartment. Fixed/bounded camera depending on actual room dimensions. Keep Evan and Alex away from other passengers at rear, clear walkable aisle, train doors at arrival. Populate sparsely using approved seated civilian sheets; chairs separate. Night skyline through windows, independent airships, occasional industrial skyline, shared parallax phase across all openings. No baked moving scenery in frame. Alex holds board under arm, looks lethargic; use existing poses if carry frame unavailable. Optional window, transit map or next stop observation. Mandatory opening exchange, then call (advance dialogue, not choices that skip the call):
- Alex: “You’re totally sure about this, yo? I mean, it is a fuckton of cash, but...”
- Evan: “You shouldn’t have dosed up before coming with me.”
- Alex: “Shit, man, I thought it’d calm me down.”
- Evan: “Dopehead.”
- Alex: “Takes one to know one.”
- Phone rings. Evan: “Are you fucking serious…?” / “Hello?”
- Emera: “Evan?”
- Evan: “Yeah.”
- Emera: “How are…? Look, we need to talk. I know you… that we…”
- Evan: “Please don’t do this.”
- Emera: “We need to. You know we do.”
- Evan: “Fine. Can I get back to you? I’m kind of in the middle of something.”
- Emera: “You’d better call me back, Brewer.”
- Evan: “I will. Once I’m done.” / “Take care of yourself.”
- Emera: “You, too.”
- Evan hangs up. Alex notices, says nothing. Do not add a joke. Use offscreen speaker portrait/phone indicator only if supported, otherwise ordinary dialogue. Reuse existing character phone animation or static gesture.
- Arrival: ease scenery speed toward zero, unlock exit once call and arrival complete. Proposed flags l5_train_call_done, l5_train_arrived.

## 2. New Innsmouth station (new_innsmouth_station)
Short elevated platform with canopy, signs, railings and safe boundary. No traversable track unless already supported and specifically wanted. Train exit -> clearly marked plaza access (stairs/elevator via existing transitions acceptable). Replace generated departure board text referring to LaCoeur/Kantsville with confirmed Haven district names or generic destinations. No ticket fee. Ambient civilian traffic.

## 3. Central plaza (medical_plaza)
Prestigious white-domed classical medical school in background past trees, modern steel/glass research annex as actual destination. Use neutral architectural sprites + night ambient, warm window/entrance lights and separate night sky. Civic murals celebrating science and medicine on entrance walls. Sparse civilian drones are scenery/ambient actors, not hostile encounters. Optional directory, mural, campus observation. Evan called ahead; his reassurance that a sting would be entrapment is his own in-world reasoning, not objective legal exposition. No extra quest needed. At entrance Alex: “Ugh, I hate that medical smell. Reminds me of rehab.” Evan: “Think of the money.” Alex shrugs.

## 4. Reception (research_lobby)
White tile, harsh clinical light, abstract art, administrative desk, seating, clear directions. Legitimate-looking public facility, no visible sinister specimens. Receptionist checks medical information and escorts them; separate interviews for stated privacy. Source gives narration rather than exact receptionist dialogue: adapt concisely without inventing detailed medical history. Flag l5_checked_in. Alex temporarily leaves visible party formation; keep party membership/board inventory intact using existing scene system.

## 5. Interview (interview_room)
Compact office; interview doctor (generic female physician candidate, not Sadem) at table, neutral clinical lighting, clipboard. Routine topics: amount/frequency of ichor, impact, other substances, reason for use, underlying medical/psychological illness, education, work and family. Do not invent specific dosages, diagnoses, answers or stats. Present unspecified routine questions as compressed montage/narration. Source exchange:
- Doctor: “Any other underlying psychological or medical illnesses?”
- Evan: “I, uh…” (hesitates, lowers wristband, reveals three old scars; understated, no graphic close-up; doctor makes a note silently).
- Doctor: “Your mother was Cassandra Brewer, correct?”
- Evan: “This is supposed to be anonymous.”
- Doctor: “Everything is confidential, I assure you. She was a medic, lost in the Fall, correct?”
- Evan: “Yeah, thanks for the reminder. I got a question. What are we doing for the study?”
- Doctor: “We want to study the effects of the ichor on subjects in real-time, so we’ll medically administer dosages for you. And we’ll be monitoring your physical and psychological responses. Please just sign this waiver.”
- Evan skims waiver; believes anonymity guaranteed; signs. Doctor: “Excellent. Thank you.”
- Transition back to lounge, flag l5_waiver_signed. Static interaction pose acceptable for wristband/signing until art revised; no mandatory new animation dependency.

## 6. Lounge (research_lounge)
Compress half-hour wait; Alex returns reflective. Restore companion visibility. Mandatory dialogue:
- Evan: “They ask you about your dad?”
- Alex: “Yeah.” (downcast, then forced grin)
- Alex: “As if I know anything about the guy! Darcy barely remembers him, and she’s got a memory like an Aether-core.”
- Both laugh. Evan thinks about his mother and wishes he had ichor to get his mind off it; convey through internal line or restrained narration. Link thematically to Level 4 father photo, not mechanically required. Flag l5_reunited.

## 7. Medical tests (testing_wing)
Questionnaire terminal, vitals, blood draw (non-graphic), standard Aetheric analysis. Compress hours through montage or short walkable stations; choose simplest supported approach, no exact doses, no invasive procedure interaction minigame. Proposed l5_questionnaire_done, l5_vitals_done, l5_samples_done, l5_aetheric_done if stations used; unlock group room when required tests completed. Night remains outside. Bright neutral interior; powered displays have subtle cyan spill, ichor-related analyzer active red. No lore-expanding diagnostics or rewards.

## 8. Group testing room (group_testing)
13 participants, three staff/observers: attending doctor, Sadem and Xeras (internal names only). Arrange seats across walkable depth so both main characters, impatient young woman and both men are readable. Nine other subjects on floor after collapse; elderly pair slumped in chairs. Prefer an uncluttered clinical room, no openly monstrous specimens. Xeras stands rigid with hands behind back; his scar/eyepatch orientation must remain consistent, subtle red iris flicker. Sadem long white ponytail, glasses, red tie, lab coat; neither identity revealed in UI. Use named internal IDs but neutral speaker labels, e.g. White-haired doctor / Scarred man. No dossier labels in player UI.
- Impatient young woman: “Hey, enough waiting around. Let’s get that free shit.” (choose suitable participant row, provisional assignment).
- Attending doctor: “Of course. Please note that your dosage has been based on your biological metrics, psychological profile, and past history of use, so do not exchange samples. And take the entire dose.”
- Woman: “You don’t have to tell me twice.”
- Staff hands out red glowing vials; swallowing poses approved; no item economy changes. Source Evan misses chair while weak; stage him standing or getting up before stagger so fall makes sense. Alex can be seated initially; board separately placed or held, no lost item.

## 9. Exposure and ending (script in group_testing)
Use existing script runner, optional perception cue system. Actual input lock and fade are scene actions, not automatic consequences of effect intensity. No real resource mutation or Awakening. Provisional cues/timing:
- 2–4s onset: pleasant thinning, distant sounds, haze, fleeting sketched impossible vistas in Evan viewpoint. Start subtle; shared pool allowed. Alex-specific overlays reserved for Alex POV or explicit narrative override.
- 3–5s weakening: limbs heavy, muffled sight/sound, Evan tries chair and falls, cries fail. Stagger other subjects' reactions over several beats rather than synchronized. Elderly subjects stay seated. Alex collapses to floor, board remains owned. Use provisional pose sequences; no new physics or real-time needle/drug minigame.
- 2–4s intrusion: darkness, whispers, eyes/tendrils, subject trembles; Sadem leans over her, she goes still, then approaches Evan. Xeras observes. Sadem eyes brighten crimson; mental tendrils may be independent overlay, not a player cast. Keep readability, no strobe.
- Sadem (speaker label unknown): “Sleep.” Fade to black, complete level exactly once. No payment, power grant or new inventory consumable. End at stable next-level transition; do not invent next scene. Cleanup scene effects, preserve current campaign resources. Checkpoint before event; reload must not duplicate triggers.

Flags above are draft naming only. Follow existing schema and progression conventions, add explicit stable checkpoint states and validate. Preserve optional observations without blocking the main route.
