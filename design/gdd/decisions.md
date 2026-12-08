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

### Act II hubs (2026-12-07, accepted on the campaign whiteboard)
| # | Question | Decision | What it changes |
|---|---|---|---|
| H1 | How the fifteen hubs interleave across the three routes | **In tiers:** all three leads finish hub N before any lead enters hub N+1; within a tier the player picks the order | Replaces Part 2's single shared barrier with five barriers (one per tier). Level bands and gate scaling work per tier. Engine: per-tier barrier and lead switching (E16-style handoff) |
| H2 | Rainoc's blindfold trial (old B-T, unit 2.25) | **Folded into E1's sparring** (E1.q1) | No separate trial unit; the precog drill mastery it tested becomes part of the E1 boss |
| H3 | Which first-hub quests are mandatory (E1, A1, S1) | **Only the boss quest** (E1.q1 Rainoc sparring, A1.q1 Gathering supplies → bandits, S1.q1 Scavengers); the rest are optional | Register roles set; story beats in optional quests must not be required later |

## Still open
Remaining bestiary decisions (B-D01, B-D03–05, B-D07, B-D09) on the bestiary docs.

## Follow-up work the decisions create
1. **D2 two currencies:** engine wallets (`S.marks` today) → dollars and crowns; rename Level 3 prices; merchant data.
2. **D3 Pomni Park:** player-facing strings in `content/levels/level3_arkham_park/` (id unchanged).
3. **D6 Tim's lines:** needs the manuscript's Ch2 exchange.
4. **G3, D8:** reflected in [briefs/fangs_point.md](briefs/fangs_point.md).
5. **D5:** Valeport removed from the campaign map; Gretta's first appearance moves to Act II.
6. **D11:** the boss tracker and roadmap now say golden locket.
7. **D21, D25, D26:** recorded in `design/adaptation/decision_log.md` for the bible.
8. **D22:** roof vision layer in `prologue_party` (Evan sketched-hallucination pool, perception cue at the inhale).
9. **Ted:** player-facing "Tim" → "Ted" in Level 3 (NPC name, speaker labels, "Tim's apartment"); ids unchanged.
10. **Chuck 6 ft 11 in:** rescale Chuck's sprites relative to Evan (5 ft 11 in) in every scene he appears in.
