# Implementation audit — game vs manuscript

Audited 2026-12-05 against `main` e924b4b; revised the same day with the author's adaptation bible (see [decision_log.md](decision_log.md)). Method: read level masters, dialogue JSON, briefs, design docs, TRACKER.csv and art registries; compared them to the manuscript. **No build, playtest or pixel review was done.** Statuses come from repo records. Earlier audit: `design/levels/act_one_haven_repository_audit.md` (2026-11-29); several of its "not built" items are now built (hospital awakening, drone bay, Level 6, interlude, Sadem/Xeras illustrated).

Severity: **High** = contradicts canon in a way players notice, or breaks a later payoff. **Medium** = missing or weakened canon that matters. **Low** = cosmetic or naming.

## Summary

| Area | Strengths | Biggest gaps |
|---|---|---|
| Act I coverage | Ch1 party/diner, Ch2 (all four scenes), Ch3 Rose and Evan, Ch4 Emera exist and are playable. Many verbatim lines kept. Strong attention to restraint (the wrist, the knee beat). | **Steamworks scene missing** (Ch1's emotional core); maintenance room, Skyway Bar and the whole Ch5 finale not built; Valeport (Ch3) absent. |
| Fidelity of look | Evan, Alex, Rose, Sadem, Xeras, Darcy, Emera approved and largely canon-consistent. | Chuck's costume and mustache; currency; level 3 location name. |
| Systems | Cinematics, dialogue with conditions and effects, perception/hallucination controller, fog, lighting, camera reveal, enemy-AI state machines with phases, utilities (TK, telepathy etc. at Alpha), skateboard, roster per story party, checkpoints. | No precognition presentation, time stop, ward fields, Mist volumes, Sketch constructs, follower/escort, two-lead handoffs, ally actions. See [engine_roadmap.md](engine_roadmap.md). |
| Planning docs | Roadmap, boss tracker, five-act architecture, story-adaptation notes, scene plans for the Haven escape. | Planning layers conflict (eight vs three playable); some approved beats contradict canon (see below). |

<a id="act-i"></a>
## Level-by-level

### `prologue_party` (Ch1 balcony) — integrated, tested
- **Strengths:** the knee beat, Corbin, skate park, snap and apology, "Just one more" in every route; the roof cinematic; the drunk status expresses Alex's state; ichor purchase sets up "Want a hit?".
- **Intentional adaptations to keep [A]:** Alex POV (canon is Evan POV); roof instead of balcony; game-original guests and the Erik flirt.
- **Inaccuracies:** prices in **Marks** (Low; see currency). Party guests are invented (fine).
- **Missed opportunity:** Evan's ichor visions ("cold cities beneath black waters") are the first setup for the City of Shadows (Medium; see [act1 §1.1](chapters/act1_haven.md#ch1)).

### `level1_errand` (Ch1 commute) — integrated, tested; partially code-drawn
- **Strengths:** Evan alone in Haven streets, ending at Chuck's booth; train to the Steamworks room exists.
- **Inaccuracies:** **mandatory drone fights** are game-original. Canon's morning is a hungover rush with a train breakdown, and Haven is otherwise orderly (Medium; keep [A], but justify diegetically). The **Blue Line breakdown** isn't staged (Medium). The **wristband** dressing beat is absent (Medium: it sets up Level 5's interview).
- **Keep [A]:** combat baseline introduced early.

### `level2_breakfast` (Ch1 diner) — integrated, partially tested
- **Strengths:** many canon lines (sphinx, Speed Cola, scared-straight, "I said I was sorry"); the plate-slide cinematic (approved reference).
- **Chuck's look:** the approved civilian-duty detective design is **author-confirmed** (D4 resolved). Keep it, even though the manuscript has a diner uniform and mustache. Branches let Evan admit drinking at breakfast (Low, acceptable branching). The diner's name ("Continental Diner") is not used (Low).
- **Progress since the plan's first pass:** the diner now fades to `steamworks_train` (eb528df). That room uses `px_sky_night` for a noon ride (Medium, D29).
- **Missing:** the **Steamworks** cutscene itself (High). It sets up Emera, the soldier motif, the flag's lone star, the bronze plates and "Sometimes I don't want to be anyone". The author specifies it as a fully scripted, skippable cutscene; the approved Skyrail and Steamworks art isn't in the repo yet (D30).

### `level3_arkham_park` (Ch2 Pomni Park) — integrated, tested; dialogue provisional
- **Strengths:** the crown-tower reveal matches "towers… like the blades of a crown"; Tim's one lit window; the graffiti and flyer placement; the sketch viewpoint; good use of the empty district.
- **Inaccuracies:** location named **Arkham Park** vs canon **Pomni Park**. Arkham is a legitimate in-world district name per the author bible, so this is only a question of which name this park carries (Low/Medium; D3). Tim's dialogue is **paraphrased and truncated**: he asks "what's behind the moon?" then "Never mind", whereas canon Tim says "Hey, man, smile! You got a lot to look forward to! They told me so, and They never lie!… They told me They talk to you, too. You might want to get your hearing checked!" (**High**: this is the first prophecy and Tim's whole role). Ichor priced in **Marks** while the flyer pays **$5,000** (Medium: internal inconsistency; canon is dollars). The "Serve Your Country" seal and Evan's snicker ("wasn't Dad always telling him to serve his country?") are missing (Medium: it ties the afternoon to the study). Optional quests (Nessa, Venn, Kit, Merrit) are game-original. Acceptable, but make sure none states lore.
- **Keep:** the graffiti silhouette. Verify it reads as Yarth's later hooded, feather-sleeved form.

### `level4_sneaking_out` (Ch2 Alex) — integrated (partial art), tested
- **Strengths:** stereo diagnosis, Darcy and bodyspray, the fire escape and dumpster, skateboarding, "Not like last time", the father photo (author line).
- **Inaccuracies:** none significant found. Alex's tank top under the hoodie is author intent.

### `level5_the_study` (Ch2 study) — integrated (partial), tested; author-approved dialogue
- **Strengths:** a faithful full pass: air train, Emera's call, the campus and murals, the separate interviews, the wrist handled with restraint, Cassandra Brewer, the lounge talk about Alex's father, testing stations, thirteen participants, "Sleep."
- **Open:** the **older scarred man cast as Xeras** [?] (canon doesn't establish it); the nighttime continuity choice [A]. The "raccoon-brain" vitals beat is original (fine).

### `interlude_01_blue_rose` (Ch2 Rose) — integrated; not author-playtested
- **Strengths:** verbatim call; the thrown burner phone; the Blue Rose exterior. **Keep** the reorder (after "Sleep") [A].

### `level6_infiltration` (Ch3 Rose) — partial
- **Strengths:** stealth identity, staff pass, records room, attack disabled. Canon-consistent.
- **Note:** canon's **second repository** (intake plus "maintenance and material information… critical to deciphering Project Seven") appears as Rose's bark ("The second repository is upstairs."). Confirm the room is reachable, and that it delivers Project Seven evidence without explaining the Project.

### `hospital_awakening` (Ch3 Evan) — partial; narration provisional
- **Strengths:** IV label and plaques verbatim; mirror; lights; camera; waking Alex; the cabinet loot; Rose; the multitool exit; the red moon; checkpoints. Faithful.
- **Gaps:** "You're… cute… ya know that…?" is paraphrased as a nestle narration (Medium: it is the first explicit romantic tell from Alex and the canon line is short and usable). The dream visual (charcoal and canvas ripping, red hum) is a candidate perception sequence (Low).

### `emera_drone_bay` (Ch4 Emera) — partial; test-menu entry
- **Strengths:** diagnostic order, lensing array, scrap test, the lift. Faithful.
- **Gaps:** the lift ascent past docking bays, mechs and **sun-lit farms**; Uncle Pai's; listening to the voicemail. Belongs to the Ch5 cutscene (Low/Medium).

### Not yet built (Act I)
Steamworks (High), Valeport (Medium; supporting cutscene), maintenance room (High; approved TK tutorial), Skyway Bar (High), Emera's search (Medium; approved as cutscene), security construct boss [A original], Xeras split (High), Sophetia/Evan descent (High), Emera at the lower dock (High), Alex/Rose/Sadem corridor (High), the military airship and the fall (High).

## Approved adaptations that conflict with canon (keep, but record)

| # | Approved item | Canon | Risk | Recommendation |
|---|---|---|---|---|
| 1 | Security construct boss before Xeras [A] | No fight; Xeras ambush on the walk | Low | Keep; avoid precognition (first canon use is Ch7). The scene plan's "precognitive flash before Evan reacts" in §7 should be removed. |
| 2 | Sophetia's playable escape "fighting regular security constructs" with Evan captive [A roadmap] | She drags Evan by the wrist through machine rooms; the doorknob; no fights | Medium | Make it pressure-based, not combat-based ([act1 §5](chapters/act1_haven.md#ch5)). |
| 3 | Tulio gate: "Evan defeats Tulio" [A B02] | Evan can't fight Tulio; the creature resolves it | **High** | Survival/push-back duel ending when the creature descends ([act2 §10.3](chapters/act2_empire.md#ch10)). |
| 4 | Yarth urges Alex to draw deeper during the bandits [A B10] | Yarth absent; the power erupts from humiliation | Medium | Trigger on humiliation; at most an ambiguous whisper. |
| 5 | Mad Mage Remereux concept: Veraken steals a **silver bracelet**; Evan says keep it [A optional B13] | The silver item is the **levitator chain** from Emera, stolen in Couronne; Evan's "Keep it" is in Ch13; it becomes Veraken's Chain | **High** if implemented as written | Use the canon chain; if Remereux survives, give him a *different* stolen object. |
| 6 | Night-watch child scout at Sir Goff's pass after the refugee cut-off [A A3] | In a bog near Kantsville, after the deer; immediately followed by Mays's recruitment | Medium | Keep the deer → scout → recruitment chain contiguous. |
| 7 | Serpent as Evan's Act II finale; Chain unlock cutscene *after* defeat [A B07] | The serpent attacks after Evan **deserts**; the Chain manifests mid-fight; **Emera** kills it | Medium | Protect-Veraken fight; manifestation mid-fight; Emera's shot as the kill. |
| 8 | Gretta playable in Couronne; Rose playable after the gun; Veraken's Faith tree unlock [A roadmap]. **Father Emilio is discarded by the author**; remove his gate and Witch Hunter material | Canon-compatible, but superseded by the 2026-12-02 three-lead decision | Medium (planning conflict) | Author to confirm the supersession ([fidelity.md](fidelity.md#decisions-needed)). |
| 9 | Fort Arres, Gareth, the Warhawk, the refugee caravan [A, game-original] (Emilio removed: author bible §6, §8) | Sophetia's canon route is the army camp and the ride to Kantsville | Low (allowed expansion) | Keep the canon anchors listed in [act2 §13.2](chapters/act2_empire.md#ch13); make sure expansions don't reveal the Gate before Ch15 or the Elysian origin of the Mist. |
| 10 | Opening cinematic narration: "the Great War brought an end to Elysium… The Empire declared its victory" [A] | True as far as it goes, but the Mist was Elysium's own doing | Low | Keep. Never add a line blaming the Empire for the Mist. |
| 11 | "Precursor city" label [A] | "A veritable city of shadows"; the ancients are unnamed on the page | Low | "Precursor" is the author's own term (developer-only). Keep it out of Book One player-facing text unless the author approves. |
| 12 | Haven "Marks" [A] | Dollars | Low/Medium | Author decision. If Marks stay, fix the $5,000 flyer inconsistency. |
| 13 | The roadmap's Sophetia route used **Father Emilio** (a Chainer witch hunter) as a gate | Not in the manuscript; **discarded by the author** | High (do not build) | Remove from the roadmap and boss tracker. |

## Missing material most likely to be cut by accident (protect it)
1. The **Valeport altar text** (the prophecy key).
2. **Tim's** full lines.
3. The **Steamworks** conversation.
4. The **voicemail** to Emera ("Thanks for loving me, even if I didn't deserve it.").
5. Alex's "**Yeah—besides me!**" and "**Time is precious…**".
6. The **sewn-in silver coin** and the trader/traitor debate.
7. The **silver chain** chain of custody.
8. The **deer** before the scout.
9. **Gretta coaching Veraken**.
10. **"Stay here, Da-"**.
11. Ellis's journal addressing **Emera Baran**.
12. Evan's precognition **seeing through the pause**.
