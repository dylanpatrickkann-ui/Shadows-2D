# Act I — Haven and the Project (Chapters 1–5)

Act function [A 2026-12-02]: open on Alex looking for Evan; establish their lives in Haven; the Project; the hospital escape; ending with the Blue Rose falling. **Haven is the polished vertical slice** (see [production_roadmap.md](../production_roadmap.md)).

Legend for each scene: **Canon** digest → **Status** (what exists) → plan rows. "Agency" lists what the player may and may not change. [C]/[A]/[P]/[?] as in the [README](../README.md).

---

<a id="ch1"></a>
## Chapter 1 — The View from Above (pp. 2–9, Evan POV)

### 1.1 The party balcony → `prologue_party` [A]
- **Canon:** Evan snorts top-tier ichor off a mirror on Walt's private balcony, watching Haven drift above the clouds. Stoned, Alex joins: Corbin, the skate park, "How's things with your dad?" Evan snaps, then apologises. Alex's hand on his shoulder; Evan's hand drifts to Alex's knee and stops. Visions of cold drowned cities and clawing stars. "Just one more."
- **Status:** integrated and tested; Alex POV; roof replaces the balcony; drunk status; Erik flirt and other guests are game-original; rooftop cinematic with the knee beat; "Just one more." ends it [A].
- **Keep:** the knee beat, "Just one more", Corbin, skate park, the snap and apology. These carry the whole romance arc.
- **Gap [P]:** Evan's *visions* are absent because the scene is from Alex's POV (an approved choice). Option: when Evan inhales, a brief hallucination layer is visible only on Evan's side of the frame (a drowned city under black water, stars clawing), so the Ch23 City of Shadows has a visual setup. Use `level5_fx` style. Needs approval because it breaks strict Alex POV.
- **Environmental storytelling:** the mirror and razor; "rusty moon"; airships sliding beneath the clouds; city lights. Alex's knowledge of the stereo sets up Ch2.
- **Agency:** dialogue tone only; the outcome is fixed ("Just one more" in every route [A]).

### 1.2 Late for Dad → `level1_errand` [A]
- **Canon:** wakes at 11:15. Wristband over his scars. Blue Line air-train breaks down (intercom). Airship Guild passenger ships pass. He runs through Sunday crowds of black suits. Arrives 11:53.
- **Status:** traversal level with mandatory and optional drone fights (game-original combat baseline [A]). Ends at Chuck's booth.
- **Gaps [P]:** (a) The **train breakdown** is only referenced in dialogue. Recommend a short scripted air-train interior beat: the intercom apology, the reflection in a too-clean window, airships with the winged-gear livery. Reuse the `level5_kit` air-train. (b) **The wristband** is a quiet morning detail worth an animation beat (hiding the scars, getting dressed). This sets up the Level 5 interview. (c) The drone fights contradict canon tone (a hungover rush, no danger). Keep them as [A], but give them a diegetic reason: **malfunctioning civilian constructs that keep their friendly base silhouettes** (author bible §10). Haven is safe and well run (author bible §4); the fights must not imply street violence.
- **Internal narration to visual:** hangover as screen sway and slowed sprint (reuse the prologue "drunk" status at lower intensity); pounding heartbeat on the intercom.

### 1.3 The Continental Diner → `level2_breakfast` [A]
- **Canon:** "What time is it?" Chuck in a sharp blue HPD uniform, eggs and sausage, a tawny yellow mustache; "Don't riddle a sphinx. Don't bullshit a bullshitter."; the napkin dispenser reflection (sunken pink eyes, a cut on the nose); Chuck slides his leftovers to Evan; a cheeseburger, fries and Speed Cola; "We're going to spend the afternoon together."
- **Status:** authored branching scene; booth plate-slide cinematic [A]. Since commit eb528df, approaching Chuck starts the cinematic and the scene fades to the Steamworks train (author bible §8: verify the trigger and continuity in the build).
- **Accuracy notes:** see [audit.md](../audit.md#act-i). Chuck's approved civilian-duty look (detective: shirt, tie, holster, stubble) is **author-confirmed** [A D4]; don't restore the manuscript's uniform and mustache. Choice lines such as "I had a few." let Evan admit drinking at the diner, whereas canon Evan denies it here and admits it only at the Steamworks. Acceptable branching, but the *canonical* route should deny.
- **Keep:** the plate slide (approved reference scene), the reflection, Speed Cola, the "scared straight" exchange.

### 1.4 The Skyrail and the Steamworks → *steamworks_afternoon* [A: cutscene, author bible §2 and §8]
- **Canon:** air-train between districts; the layered city explained; foundry glow under the Steamworks; mining platforms docking ("Evan wondered if Emera was on one of them"); Ortega and her daughter; the smell of hot metal and ozone; spitting from the window. The talk: art school, the pamphlets, "a future?", HPD. **The Elysian flag**: a black star on red, once more stars. **Bronze profession plates**: scientist, mage, engineer, soldier. "Think you'd ever shoulder a rifle?" / "Like a good soldier? Die for the cause?" Mom. Security gate. Balcony over the factory floor: forges, smelteries, Aether-arrays, workers and constructs indistinguishable. The apprenticeship with New Innsmouth College. **Emera's text** at 10:24 AM: "We need to talk." The argument: "decide what kind of person you want to be." / "Sometimes I don't want to be anyone." "It's not a punishment, son." / "Then why does it feel like it?" (thought) / "I love you, son." / "I know, Dad."
- **Why it matters:** sets up Emera; Evan's suicidal ideation; the soldier motif (Rainoc); the profession plates (scientist, mage, engineer, soldier = Ellis, Sophetia, Emera, Rainoc); the flag's single star (the red star); Chuck's love. **Highest-value missing scene in Act I.**
- **Status:** the diner cinematic already fades to the `steamworks_train` room in `level1_errand` (commit eb528df). That room uses a **night** sky layer for a noon ride [? D29]. The approved Skyrail and Steamworks art packages are not yet in the repo [? D30].
- **Form [A]:** **entirely scripted and skippable**, with story state set either way. Author's shot list: day Skyrail ride with hungover Evan and Chuck → monumental station (bronze reliefs and the flag) → industrial entrance → **ultrawide observation-hallway tracking shot** → balcony conversation → slow pullback. Use the approved paired Evan/Chuck sprites (the corrected train sheet; the rear-facing railing composites need alignment with modular extensions), understated acting, and independent factory animation for depth. Integrate the manuscript's dialogue; don't leave timed silent poses.
- **Tone [A]:** the Steamworks is a genuine civic achievement, not a sinister factory. Humans supervise highly automated production. Chuck sees opportunity; Evan sees a society in which even the machines know what they are meant to do. Palette: heavier steel, concrete, weathered brass, orange foundry glow, cyan energy.
- **Dialogue in the cutscene:** "Sometimes I don't want to be anyone" must play; it is the hinge. The thought "Then why does it feel like it?" as italic internal narration, or as a held silence if the acting carries it (the author bible prefers gesture and pause over text where possible).
- **Internal narration to visual:** hangover through pacing and posture rather than screen effects; the phone buzz and text overlay (a reusable phone/text UI; see engine roadmap E5); the camera dwelling on construct and worker rhythm while Evan looks away.
- **Agency:** none during the cutscene (author direction). My earlier [P] for a short playable walk is **withdrawn**.
- **Assets:** approved Skyrail and Steamworks packages (locate them, D30); Chuck's paired sprites; flag; bronze reliefs.

---

<a id="ch2"></a>
## Chapter 2 — The Study (pp. 10–16)

### 2.1 Rose and Durran → `interlude_01_blue_rose` [A, moved after L5]
- **Canon:** an alcove in a camera blind spot above the airship bay; the Blue Rose in cobalt; "Is the line secure?"; one staff pass; "One is perfect."; blueprints; the record rooms; "the ichor study… the Project"; "No disinfectant like sunlight."; the burner phone thrown into the clouds.
- **Status:** cinematic with 13 verbatim turns, integrated [A]. Keep.

### 2.2 Pomni Park and Tim → `level3_arkham_park` [A, renamed]
- **Canon:** night train toward **Pomni Park**; sketching towers "like the blades of a crown" in fog; the brown air-captain's jacket (a memory of Dad and flying); an empty district built for 20 million, home to 4; Tim's grey tower with one lit window; Tim's glassy crimson eyes; "Hey, man, smile!… They told me so, and They never lie!"; "The people behind the moon!"; buying ichor; **the graffiti** (hooded man, arms spread, feathery tendril sleeves) and **the flyer** over its hand; $5,000; "Serve Your Country"; "wasn't Dad always telling him to serve his country?"
- **Status:** built as **Arkham Park**, with a crown-tower reveal [A] (good: matches "blades of a crown"), Tim, the flyer, sketch viewpoint, and **game-original quests** (Nessa, Venn, Kit, Merrit; "Marks" currency). TRACKER flags the dialogue as provisional and "CANON?".
- **Fidelity actions [P]:** (1) Replace provisional Tim lines with the canonical exchange; it is the first prophecy. (2) Decide Arkham vs Pomni [?]. (3) The graffiti silhouette must read as Yarth's later form (hood, spread arms, feathery sleeves). (4) The flyer text should be the canonical text, including the state seal.
- **Internal narration to visual:** the jacket memory as a one-line thought on first control; "whispers carried on the wind" ambience in this district only.
- **Agency:** optional NPCs are fine as long as none explains the Project or the Mist.

### 2.3 Alex sneaks out → `level4_sneaking_out` [A]
- **Canon:** the Bayze stereo (a $3 capacitor fix, "Fuckin' rich people"); Sword Bodyspray in Darcy's face; Darcy's lines; Crystal's bar; the window, fire escape, collapsing dumpster ("Trash goes in the trash can"); the phone switched off; skateboarding; "This'll be different… Not like last time."
- **Status:** integrated (partial art) with the skateboard model; father photo optional with an exact author line [A]. Strong.
- **Keep:** "Not like last time" as the closing beat (it is the regret motif; present in the level data).

### 2.4 The study → `level5_the_study` [A]
- **Canon:** the train (Alex dosed; "Dopehead." "Takes one to know one."); Emera's call ("You'd better call me back, Brewer."); New Innsmouth campus and murals; "medical smell… rehab"; separate interviews; the wrist; Cassandra Brewer; the waiver; Alex and his father; tests ("standard Aetheric analysis"); thirteen participants; the doctor with the metal box of vials; the white-haired ponytail man and the older scarred man; the impatient woman; overdose; the woman stilled; red eyes; "Sleep."
- **Status:** full pass integrated, 45 dialogue files, approved drafts; the vitals "raccoon-brain" beat is game-original [A].
- **Notes:** the scarred man is cast as Xeras [A/?]. Keep the woman's death ambiguous and implied, as in canon.

---

<a id="ch3"></a>
## Chapter 3 — Awakening (pp. 17–21)

### 3.1 Valeport (missing) → *valeport_outriders* [P, supporting-cast cinematic]
- **Canon:** Gretta and the Outriders (Oswald the scribe, Chainers anointing links, a proverb communion) enter **Valeport**, a Mardennian town touched by the Mist "of Old Elysium". The melted hovel and saliva; the warm breakfast over grey puddles; a fire that doesn't consume its logs; crude murals (a headless figure with a shepherd's crook, bodies in door frames, a crucified spider, *eyes*); townsfolk melted into the church carvings; the disembowelled priest still standing, his entrails as text. **The altar text, verbatim.** "The gods did not step into the Mist."
- **Why:** the only pre-Couronne showing of the Mist's true horror and of the Chain and the axe. It establishes the prophecy and introduces Gretta. In canon it **interrupts** the Haven chapters; the reader sees it before the leads know anything.
- **Placement options [?]:** (a) as written, between `level6_infiltration` and `hospital_awakening`, a short non-interactive cutscene; (b) as Act II's cold open; (c) as Sophetia's route opener. Recommend (a) [P]: it matches the canon rhythm and enforces the "first horror is shown, not explained" rule.
- **Presentation:** the slow walk is mostly cinematic. Optionally let the player walk Gretta through 2–3 rooms with no combat (an "inspection" vignette). Under the 3-lead rule that is a supporting-cast cutscene with light control [A allows supporting cutscenes]. Oswald's dialect lines.
- **Assets:** Gretta (new), Oswald and Outriders (new), horses (distant), a Mardenne village set (reused later for Avinci and Mouselles), church interior, the melted-people mural (silhouette), altar text decal.
- **Horror rule:** silhouettes and props; no explicit gore close-ups.

### 3.2 Rose's infiltration → `level6_infiltration` [A]
- **Canon:** ID scan; small records room; photographing the patient manifest; the casualty rate; more subjects than Durran estimated; a second repository for intake and maintenance data, "critical to deciphering Project Seven".
- **Status:** hospital route through the stairwell implemented; Rose disguise; records props; optional rooms; stealth provisional [A]. Endpoint confirmed by the author.
- **Note:** Rose's attack disabled for the level [A]. Good: canon Rose is a spy, not a fighter, here.

### 3.3 Evan wakes → `hospital_awakening` [A]
- **Canon:** the charcoal/canvas dream that rips ("something red and humming"); IV "Ichor 47% by volume"; hospital whites; coal eyes in the mirror; the lights click on before the switch; Alex in the second bed; the dome camera; waking Alex ("You're… cute… ya know that…?"); the cabinet of ichor looted; plaques C-49 / B-52; Alex: "There's others in there. I can feel them."; Rose; the back stair; the alarm door and multitool; the red moon; umbral outlines.
- **Status:** implemented and tested; narration provisional; checkpoints [A]. Strong fidelity.
- **Small gaps [P]:** the dream's *visual* (charcoal lines cracking glass, torn pages, stitches ripping, red hum) as an opening perception sequence (reuse the Evan sketched-hallucination pool); the "others in there" sensing as a brief radar-of-minds visual (engine E6). Confirm the "cute" line is kept (it is the first explicit romantic tell).

---

<a id="ch4"></a>
## Chapter 4 — Flight (pp. 22–29)

### 4.1 Maintenance room (missing) → *maintenance_room* [A design, P details]
- **Canon:** moonlit 4:12 a.m.; Alex pacing ("they're gonna come for us"); the argument about asking for help ("Yeah—besides me!"); **Evan draws the hospital** to steady himself; Alex rattles a shelf: "I think I did magick, man."; "Can you see the star, too?"; "You gotta want it… think of the star."; Evan's first tendril; "Nothing's free."; the file cabinet knocked over; **voicemail to Emera** (full apology, "Thanks for loving me, even if I didn't deserve it."); "I would kill for a cigarette."; "Who do you want to be?" / "Someone… important. I'm gonna wrap this whole city around my finger"; "Time is precious…"; **land sighted** through a cloud hole; Rose returns with clothes.
- **Status:** author-confirmed as the **telekinesis tutorial**; full scene proposal in `design/levels/haven_escape_scene_and_asset_plan.md` §2 [A]. Not built. The TK handler exists in Alpha (`utilities-alpha.md`).
- **Playable:** Evan. (1) Free movement with nausea and voices at low intensity. (2) The **drawing interaction**: Evan sits at the desk and the player "traces" the hospital. [P] A simple, non-failable sketch interaction that reveals the Level 6/awakening locations as Evan remembers them. It establishes drawing-as-coping before Sketch exists. (3) Alex's demonstration (scripted). (4) The **star**: first-time power UI. The red star appears in the HUD or vignette when Evan "thinks of it" (hold the utility button) [P]. (5) TK tutorial on loose components (approved safeguards). (6) The wall phone: voicemail as a cinematic; power interaction paused.
- **Dialogue:** the help argument is fixed. Keep "Yeah—besides me!" (Alex's hurt) and "Nothing's free".
- **Environmental storytelling:** the brass-key phone kept working by maintenance mechs; the clock; the hospital sketch left on the desk (persists as an item?); the coast.
- **Agency limits:** no exit until Rose returns; cannot call Chuck (Evan refuses: offer the choice and have Evan decline it as characterisation [P]).

### 4.2 Emera's drone repair → `emera_drone_bay` [A]
- **Canon:** sixth drone of the shift; safety protocol; the diagnostic chain; the fried lensing array ("Called it"); the scrap test; pride in Elysian engineering ("teach even machines to use simple magick"); the lift past bays, mechs and **sun-lit farms**; thinking of Uncle Pai's; the 5 a.m. call from Evan; listening only after her soup.
- **Status:** playable scripted repair, sparks, scrap test; hands over to `emera_lift_restaurant` (2026-12-24): lift ascent, farms, Uncle Pai's, and the voicemail heard after her soup [A, author's handoff]. "Evan's call ignored with exact line".
- **Gaps [P]:** the lift ascent (farms, harvest mechs) as a short cinematic. Emera **listening to the voicemail** after her meal as the chapter beat that sends her searching in Ch5; it currently stops at the lift. The audit's "no voicemail here" note is right for the bay. Put the listening in the Ch5 cutscene.

### 4.3 Skyway Bar (missing) → *skyway_bar* [A design, P details]
- **Canon:** Fang's Point, overlooking the docks; the owner kills the cameras; Alex wants a round ("left my wallet in my other pants"); Rose orders three; "An airship captain."; "Awakening"; "targeting ichor addicts"; "Why us?"; Evan: "Then whose fault is it?"; **Sophetia arrives** (old woman, grey bun, grey hooded coat, white skirt, accent); "striking distance of the shore"; "the specter of war"; Alex slams the table, **feels** the stares and a headache; "Magick that's going to eat you from the inside out."; she gives Alex the "he's a problem" look, but apologetic; "Sophetia."
- **Status:** design only (few patrons approved) [A].
- **Playable:** Evan seated: conversation with optional glances. [P] A "**feel the room**" moment from Alex's POV when he slams the table: the stares become visible as eye glyphs around the patrons (telepathic sensitivity) and a temple-throb effect. Brief POV switch in the cinematic only.
- **Exploration:** minimal; the docks visible through the windows (the Blue Rose's livery), a smuggled-goods vignette.
- **Agency:** cannot leave until Sophetia's offer; Evan's "Lady, if I'm going with you…" closes it.

---

<a id="ch5"></a>
## Chapter 5 — The Fall (pp. 30–36)

Approved structure [A] (`haven_escape_scene_and_asset_plan.md` §5–11; roadmap "Haven finale"): Emera's search cutscene → **security construct boss** (game-original, the only Haven boss) → Xeras and the split → Evan and Sophetia below → Emera at the lower docks → Alex, Rose and the doctor above → the drives fail and the ship falls.

**Conflict [?]:** the roadmap's "Haven finale — locked sequence" says the boss precedes the Xeras cutscene, then "**Sophetia's playable escape** … with Evan captive … fight regular security constructs … ends at the hangar". Under the 2026-12-02 decision Sophetia *is* a playable lead, so this is now coherent. But canon has her **dragging Evan by the wrist** through machine rooms with **no fights**, then the dock hostage scene. Recommend [P]: a Sophetia-controlled descent with light pressure (pursuing mech soldiers, or Xeras's presence above as shadows through the ceiling), and Evan's resistance as an interaction (the doorknob grab she severs: "Don't do that again."). Any security-construct fights should be avoidable or brief. Author decision.

### 5.1 Emera's search → *emera_search* (cutscene) [A]
- **Canon:** she has checked Alex's house, the bars, Rico's Plaza skatepark and the Elysian Museum of Artistic Heritage; Chuck and his cop friends are searching; she replays the voicemail; she goes to Fang's Point; her view of the breakup ("confident, brash artist… lose his spark").
- **Plan:** montage of the four locations as quick stills (approved: no new full locations needed) [A]; voicemail audio over them; Fang's Point arrival.

### 5.2 Security construct boss [A, game-original]
- Placement: on the walk from the bar toward the docks, before Xeras [A]. **Fidelity guard [P]:** Evan has had powers for ~12 hours and Alex taught him TK. The fight should showcase *crude* TK (thrown cargo), shadow strikes and Sophetia's restrained competence, not mastery. Never use precognition here (canon first appearance is Ch7). The approved scene plan proposes "a precognitive flash before Evan reacts" in the Xeras scene; remove it [P].
- Source art exists: `art/source/bosses/security_construct/` (combat, breakdown).

### 5.3 Xeras and the split [A]
- **Canon lines to keep:** "Sophetia." / "Xeras." / "I would prefer to take you alive." Evan pushes Alex behind him. "Rose, get them out of here! I'll buy time." Ceiling tide; debris barrier; "Alex, save yourself!… NOW!"; **"I'll find you, man!" as mind-voice**; "Evan, please get behind me."; "you've mutilated this man." / "Improved."; Xeras reveals she is an Imperial wizard "come to finish what you started"; the ring beam cuts the floor; the drop into the machine room.
- **Visual:** Xeras motionless while his shadows act; light constellation vs shadow mirror-limbs; first two-character telepathy rendering (engine E5).

### 5.4 Sophetia drags Evan below; 5.5 Emera at the lower dock
- **Canon:** Evan grabs a doorknob; she severs it; "Don't do that again."; the docks cavern; the Guild trade rules (Albia, Freeport, Fane, Free Kingdoms, never the Empire); the door bursts open in fire and light; **Emera's wrench**; Sophetia's scalding ring at Emera's ear; "Onto the airship. The one with the rose on the side."; the gangplank over a thousand-foot drop; Evan runs aboard; Xeras bursts the hatch: "Your captain won't be arriving anytime soon."; they see Alex at the window above.
- **Playable [P]:** Emera POV for the wrench throw (one action: a tutorial-free "throw" prompt), then a cinematic. This gives Emera her heroic introduction under the supporting-cast rule as a single authored action.

### 5.6 Alex, Rose and the doctor (upper corridor)
- **Canon:** Alex's mantra; the Blue Rose described (30–40 ft, six Aether-drives, boathouse, crates, the blue rose); the doctor with **eight mechanical soldiers**; Rose shoots, a soldier intercepts (arm mauled); "Ah, you remember!"; "C-49… Mr. Conant"; "I'm sick of being in the dark, yo!"; Sadem: "Sophetia is an archmage from the Empire"; Rose: "Those people below aren't just demons! They're people!"; bullets caught by shadow; Alex sees Emera threatened → **shadow jaws strike Rose**; the voice "Maim. Consume. Devour—No!"; he pulls back; "Excellent work, C-49."
- **Playable [P]:** Alex controlled in a confrontation the player **cannot win and cannot avoid**: movement and talk only, while Rose and Sadem argue (dual-pressure dialogue). The strike is involuntary: when Emera is threatened the screen floods, the input is taken, and the strike plays. Then the player regains control **only to pull the shadows back** (hold to restrain). Agency is in the *restraint*, not the attack. This teaches the player Alex's core conflict before Devour exists.
- **Internal narration:** the Devour voice as a stacked whisper text (engine E10).

### 5.7 The military airship and the fall
- **Canon:** Evan reaches for the star but won't risk Emera; "every animal was at its most dangerous when it was cornered"; a ~100 ft military airship rises with two turrets and a dozen mech soldiers; "You sadden me, Xeras. Truly."; Sophetia pushes Emera aside and fires into an Aether-drive; four of six engines die; "And the airship plummeted."
- **Plan:** cinematic. The Act I end card cuts directly into the fall [A]: "follow Evan and Emera the instant the ship falls".

**Act I exit state [C]:** Evan, Emera and Sophetia falling on the Blue Rose. Alex in military custody. Rose unconscious. Powers known: shadow tendril, TK (Evan, Alex); telepathy (Alex); sensing (Alex).
