# Book One decisions — one sheet

**Status: 2026-12-06.** The author answered almost every open question on 2026-12-06 (G1, G9, G10 and D12 on the
campaign whiteboard; the rest in chat). Answers below are **[A 2026-12-06]** and supersede the defaults in the GDD,
the adaptation plan (`design/adaptation/fidelity.md`, `decision_log.md`) and the bestiary branch where they differ.
Sources: **D#** fidelity / decision log; **B-D#** bestiary (`design/bestiary/open_decisions.csv` on branch
`design/series-bestiary`); **G#** this GDD.

## Decided 2026-12-06

### Act I
| # | Question | Decision | What it changes |
|---|---|---|---|
| G1 | Grant each story power in its canon scene | **Yes.** Shadow Step is also a free grant (with Chronokinesis, Alex's cell) | Applied to `content/`: Alex's Time tree has 18 optional nodes for 19 choices |
| G2 | Supporting-cast vignettes as a named type | **Yes** | Rose, Emera (and others) get short light-control scenes, no combat, no XP |
| G3 | Alex's restraint in the upper corridor | **Cutscene** | Alex runs to the window (playable); the strike and the restraint play as a cutscene |
| D1 | Evan, Alex and Sophetia are the only playable leads | **Yes, for Book One** | Retires Rose's recruitment, Gretta's playable Couronne and Veraken's Faith tree for Book One |
| D2 | Currency | **Haven uses dollars; the Empire uses crowns.** Two separate currencies | Level 3's "Marks" become dollars; the engine needs two wallets (engine work) |
| D3 | Level 3 park name | **Pomni Park** | Rename player-facing "Arkham Park" text; level id `level3_arkham_park` unchanged |
| D5 | Valeport (Ch3) | **No scene** | Valeport is cut. Gretta is introduced in Act II. The prophecy has no on-screen source, so the Gate chorus stands on its own |
| D6 | Tim's lines | **Use the canon exchange** | Needs the manuscript text |
| D7 | Precog flash at Xeras | **Remove** | — |
| D8 | Sophetia's descent | **The doorknob moment; pressure, no fights** | No Sentinel fight in the descent |
| B-D02 | Mechanical soldiers in the bestiary | **Yes** | Add `haven_mech_soldier` (art exists) |
| B-D08 | Regenerate the Guardian at native size | **Yes** | Art request |

### Act II
| # | Question | Decision | What it changes |
|---|---|---|---|
| G8 | Part 1 in canon chapter order | **Yes** | Alex's cell, Yarth and Huxley interleave early |
| G9 | Blindfold trial as Evan's Part 2 gate; serpent to Act III | **Yes** | — |
| G10 | Roadwarden checkpoint replaces Father Emilio | **Yes** | — |
| G11 | Merge Monte's camp and Fort Arres | **No** | Separate areas: Fort Arres (Warhawk) first, then the Imperial camp with Monte's map toward Kantsville |
| G4 | Evan's basic combo uses Rainoc's sabre | **No** | Evan keeps his own combo; the sabre stays a training prop |
| D9 | Tulio | **Survive** | — |
| D10 | Couronne overrun | **Sophetia** | She meets Tulio and Gretta; the spider baby is witnessed or optional |
| D11 | Remereux's stolen object | **A golden locket** | The silver chain stays Evan's gift |
| D12 | The child scout | **Cinematic** | Precog confirm, then the shot plays as a cinematic |
| D13 | Scout placement | **After Evan's final Act II hub** (the camp evening) | Order: camp evening → scout sequence; location stays as canon (the bog) unless told otherwise |
| D14 | Reader-only reveals (Yarth's goal, Ellis's name) | **Hide both** until Alex learns them | — |
| D16 | What makes Alex snap at the bandits | **Humiliation and fear** (being laughed at), no Yarth coaching | — |
| D18 | Sophetia's caravan/Gareth and Fort Arres/Warhawk | **Keep both** | — |
| D25 | Gretta | **An Outrider.** Her ancestral axe harms unnatural entities. She knows much of the Church but is not a Chainer | — |
| D26 | Veraken's age | **12** | — |
| D28 | Rose's coat | **Keep the approved art** | — |

### Later acts
| # | Question | Decision |
|---|---|---|
| G5 | Level bands per act as balance targets | **Yes** |
| G6 | One-time catch-up XP | **Yes** |
| G7 | Sketchbook journal | **Yes** |
| D15 | Serpent's kill | **Emera, as a cutscene, once the serpent reaches 25% health** |
| D19 | Optional Sophetia vs Case in Act V | **Yes** (optional) |
| D20 | "Come back to Haven" | **Fixed lines** |
| D21 | Manuscript inconsistencies | **Tulio Miguel Lisandro, red hair · Brellman · Rico's · Case is 27 · Gretta's axe is left behind** |
| D24 | "Precursor" in player-facing text | **Not in Book One** |

Earlier: D4 (Chuck's look) resolved 2026-12-05; D29/D30 (Skyrail and Steamworks art) found resolved on main 2026-12-06.

### Final answers (2026-12-06, later)
| # | Question | Decision |
|---|---|---|
| D17 | Is the study's scarred older man Xeras? | **Yes** |
| D22 | Evan's ichor visions on the roof (breaks strict Alex POV) | **Yes, show them**: a brief hallucination layer on Evan's side of the frame when he inhales (drowned city, clawing stars), setting up the City of Shadows |
| D23 | Spoiler-heavy docs in a public repo | **Leave public** |
| — | Merge the design branches into main | **Yes** (done 2026-12-06) |
| — | Chuck's height | **6 ft 11 in** (scale change is art work) |
| — | Dealer's name on screen | **Ted** on screen; keep the `tim` id |

## Decided 2026-12-09 — first-tier hubs

Author approvals in [hub and side quest design](hub_and_side_quest_design.md) §§9–11 supersede the earlier H2/H3 proposals.

| # | Decision | Scope |
|---|---|---|
| A2 | E1.q1, A1.q1, S1.q1 and S1.q3 mandatory; other first-tier quests optional | The Leylines precedes the Scavengers regional finale; A1 has guaranteed mandatory-route provision shortfall resolution |
| A3 | Blindfold exercise folded into E1.q1 training | Rainoc's sparring remains the regional boss; no separate mandatory boss, exact drill mechanics TBD |

## Decided 2026-12-21 — Level 3 painted rooms

| # | Decision | Scope |
|---|---|---|
| A5 | Painted plates of `tim_apartment` and `flyer_lane`, and `tim_apartment`'s lighting: **approved as they are in the game** | Record: `content/levels/level3_arkham_park/brief.md`; probes `level3.js` and `lighting.js` now require them |

## Author answers, 2026-12-26 (Act II) [A]

| # | Question | Answer | Where it lives |
|---|---|---|---|
| A1 | Order of the fifteen Act II hubs | Up to the player inside a tier; nobody moves into the next hub until the other two leads have finished theirs (Evan 3 and Sophetia 3 before Alex 4) | `ROUTE_ORDER` in `tools/layout_act2_campaign.py`; every region ends at `act2_crossroads` |
| A8 | What happens when Sanity runs out against the phantoms (E1.q5, E3.q3) | Insanity and horrifying visions | The existing Breakdown (temporary, recovers) plus the `insanity` vision cue and false phantoms. Health is never touched and nobody is knocked out |
| A9 | Levels along the main path | About 10 at the end of Act II, 13 at the end of Kantsville, 16 at the end of the book; side quests or grinding can reach 20 by the end (an earlier answer the same day said 12 for Act II) | `BAND_END` in `tools/act2/evan.py`; band table in [README.md](README.md) §7 |
| A10 | Side quests or grinding in Acts III to V | Side quests; all seventeen on the list kept (six from the act outlines, eleven new) | [acts3-5_side_quests.md](acts3-5_side_quests.md), register units `K.q1` to `G.q4` |
| A11 | Miniboss of The Smuggler's Passage | A buffed mercenary | same document |
| A12 | One Last Sketch gives XP | Yes | same document; `disc_070` |

XP that follows from A9 is drafted in `design/rules/book-one-xp.md` [P] (Act II in the game). Still to follow: draft discovery items
above the main-path level of their region: disc_037 (11), disc_060 (12), disc_017 (13), disc_022 (14), disc_041 and disc_061 (15) in Act II;
disc_067 and disc_068 (16) in Kantsville; disc_073, disc_074 (17) and disc_075 (18) at the Gate.

## Still open
Remaining bestiary decisions (B-D01, B-D03–05, B-D07, B-D09) on the bestiary docs.

**Author-decision register (Phase 6D, 2026-12-09).** Blockers the tools report and never resolve
(`design/gdd/production/open_decisions.json`; engineering side in `design/infrastructure/phase6d_report.md`).

| # | Question | Where it bites | Options on file |
|---|---|---|---|
| A4 | Rose's lockpick on Level 6 (`staff_corridor`, `records_corridor` exits) | `level6_infiltration.md` (author-confirmed 2026-11-29: Lockpick tutorial in her first level) conflicts with `book-one-environmental-interactions.md` (approved 2026-12-06: Rose's Lockpick is Book Two onward, report conflicts) | Keep as an approved Level 6 exception · replace with authored scene / key / ordinary route · move Level 6 to Book Two |
| A6 | The three Level 3 side quests (`arkham_last_mile`, `arkham_technical_difficulties`, `arkham_forgotten_towers_quest`) are tagged [P] | Quest masters' design tag | Confirm as [A] · keep [P] |
| A7 | Discovery rewards, counters and placements; local reputation groups | Deferred engine/Studio features | Proposals in `design/rules/book-one-discovery-placement.md`, `design/rules/book-one-dialogue-consequences.md` |

## Follow-up work the decisions create
1. **D2 two currencies:** engine wallets (`S.marks` today) → dollars and crowns; rename Level 3 prices; merchant data.
2. **D3 Pomni Park:** player-facing strings in `content/levels/level3_arkham_park/` (id unchanged). **Applied 2026-12-25.**
3. **D6 Tim's lines:** needs the manuscript's Ch2 exchange.
4. **G3, D8:** reflected in [briefs/fangs_point.md](briefs/fangs_point.md).
5. **D5:** Valeport removed from the campaign map; Gretta's first appearance moves to Act II.
6. **D11:** the boss tracker and roadmap now say golden locket.
7. **D21, D25, D26:** recorded in `design/adaptation/decision_log.md` for the bible.
8. **D22:** roof vision layer in `prologue_party` (Evan sketched-hallucination pool, perception cue at the inhale).
9. **Ted:** player-facing "Tim" → "Ted" in Level 3 (NPC name, speaker labels, "Tim's apartment"); ids unchanged. **Applied 2026-12-25.**
10. **Chuck 6 ft 11 in:** rescale Chuck's sprites relative to Evan (5 ft 11 in) in every scene he appears in.

## Bestiary checkpoint (2026-12-08)

- Mechanical soldier (`haven_mech_soldier`): B-D02 roster approval retained; combat deferred to Book Two. Preserve existing art and approved noncombat appearances; no Book One combat requirement.
- Completed behavior review: all 25 families, 180 catalog entries (178 original plus Flayed Hound and Emissary); see [behavior specification](../bestiary/BEHAVIOR_REVIEW_2026-12-08.md).
- Devour works on undead, including spectral undead. Approved family rules and reanimation interaction documented in checkpoint.
- Add Flayed Hound (vaguely dog-like exposed-muscle manifestation); roster addition approved. Detailed attacks and Alex affinity remain proposals.
- Whisperer dialogue targets current protagonist (Evan: paint the world better; Alex: Failure. Waste. Addict.). Atmospheric Watchers explicitly approved. Expanded voice pools/selection logic pending.
- Emissary: rare Star Spawn-inspired Lovecraftian miniboss; detailed appearance and attacks pending approval.
- Alex's wolves: summoning consumes Sanity; wolf death deals Sanity damage. Numeric costs and dismissal/resummoning semantics TBD. Existing mapping D04 confirms Book Two debut, Elite wolves post-LaCoeur.
- All environmental hazard behavior reviewed and approved. No new placement or engine changes implied.

## Act II, author's answers (2026-12-30)

- **Conspicuousness (E12):** the eye glow stays in the dialogue for now; no mechanic.
- **B02 Tulio:** 240 seconds or half his health confirmed.
- **Sensing Evan (2.14; E6, E8):** no compass on screen for the moment.
- **2.17:** Sophetia, Tulio and Gretta speak when they meet; the scene is a draft [P] for the author to adjust.
- **B11, the spider:** cutscene only. The optional fight in `campaign_map.md` is withdrawn.
- **Words of the hubs:** to be drafted from context and marked [P]; the author adjusts them. Reading copy: `design/levels/act2/DRAFT_LINES.md`.
- **Tulio's name in the dialogue box:** "Captain Lisandro" in 2.02, "Tulio" from 2.07 on.

## Adaptation review, author's answers (2026-12-30)

All **[A 2026-12-30]**, after a full reread of the manuscript against the hubs.

- **The Project (Ch13):** Rainoc tells Evan the truth about it in E2, in a mandatory scene, at the start of "Orders are Orders". The words in the game are a draft [P].
- **Evan does not kill people.** He hates killing. Human enemies on his route visibly survive: they yield, run, or lie unconscious. Creatures, the
  dead and machines fall as before. In the game: `spares` in `content/characters/evan.char.json`. The only people who die by his hand are the scout
  (E4) and Rainoc (G07). He spares the necromancer of E4.q4, which replaces the older "kill the necromancer".
- **Alex at least tries not to kill people, though he does when pushed.** In the game he leaves people alive by default. How "pushed" works [A]: they
  die while Devour is on (`spares_unless` in his character file), and in fights the story makes deadly (`"to_the_death": true` on the encounter):
  the seven bandits of A1 and the Witch Hunter of A2. Sophetia is unchanged; she has not been discussed.
- **Rose's healing in A3 is partial.** She can travel. Alex's hurry undoes some of it, and that is the fever of Ch16.
- **The Kantsville apothecary:** the army has bought all the stock, so the player's money is no use there.
- **Act II takes three to four weeks.** Lines that date it shorter are corrected as they are met (E1.q4's journal: done; P01's "this week": when its
  dialogue is written).
- **Alex does not know the way to Evan until A4.** From A1 to A3 he senses only that Evan is alive. Rose leads them northeast towards LaCoeur. In A4
  he gains the direction (Ch14); it is northwest, not her route, and she chooses to trust him. The changed lines in the A1 arrival are approved [A].
