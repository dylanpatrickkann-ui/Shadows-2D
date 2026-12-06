# Book One decisions — one sheet

**Status: open (2026-12-06).** **Decided 2026-12-06 on the campaign whiteboard: G1 yes, G9 yes, G10 yes, D12 cinematic.** Every decision the design is waiting on, in the order the work needs them. Each has a
recommended default; until the author answers, work proceeds on the default and marks it [P]. Sources: **D#** from
`design/adaptation/fidelity.md` and `decision_log.md`; **B-D#** from the bestiary pass (branch
`design/series-bestiary`, `design/bestiary/open_decisions.csv`); **G#** new in this GDD.

Reply format that works: "G1 yes, D2 Marks, D3 Arkham, D5 default…". Anything unanswered keeps its default.

## A. Blocks Act I (milestone M1)

| # | Question | Recommended default | Why |
|---|---|---|---|
| G1 ✅ | **Decided 2026-12-06: yes.** Grant story powers in the scene that introduces them (schedule in [README §6](README.md#6-story-power-schedule)): Precognition + Blade at Tulio's ship, Devour at the bandits, Shadow Step with Chronokinesis in Alex's cell, telepathy per character, Awakening at the maintenance room | **Yes** | The current proposed schedule grants Precognition and Devour at Awakening, which breaks the power gates and would let the Guardian fight use precog (D7). |
| G2 | Make "supporting-cast vignette" a named type: short light-control scenes for Rose, Emera, Gretta with no combat or XP | **Yes** | Rose's infiltration and Emera's drone bay already are this; naming it reconciles them with the three-lead rule and covers Valeport, the wrench and the journal. |
| G3 | Alex in the upper corridor: after the involuntary strike, does the player **hold to restrain** the shadows, or is the restraint a cutscene? | **Hold to restrain** | Teaches Alex's core conflict through play; agency lives in the restraint. The escape plan leaves the strike itself involuntary either way. |
| D1 | Confirm the three-lead rule supersedes Rose's recruitment, Gretta's playable Couronne and Veraken's Faith tree | **Yes** | Already the 2026-12-02 decision; this just closes the older docs. |
| D2 | Currency: "Marks" or canon dollars (Haven) | **Dollars for Haven, coin for the Empire**; rename Level 3's Marks | Canon prices ($5,000 flyer) are already in dollars. |
| D3 | Level 3 park: Arkham or Pomni | **Pomni Park in the Arkham district** | Keeps the built crown-tower reveal and the canon name. |
| D5 | Valeport placement | **Between `level6_infiltration` and `hospital_awakening`**, as a Gretta vignette | Matches the canon rhythm; the first horror is shown, not explained. |
| D6 | Replace Tim's provisional lines with the canon exchange | **Yes** | It is the first prophecy. |
| D7 | Remove the precog flash from the Xeras scene | **Yes** | Precognition debuts in Ch7. |
| D8 / B-D06 | Sophetia's Fang's Point descent: fights or pressure | **Pressure with one short optional Sentinel fight**; the doorknob beat kept | Canon has no fight; the player still gets a first taste of light and wards. |
| D22 | Show Evan's ichor visions on the roof (breaks strict Alex POV) | **No** for now | Optional; revisit with the Ch23 set-up pass. |
| B-D02 | Add the Ch5 mechanical soldiers to the bestiary | **Yes, as `haven_mech_soldier`** (art exists) | Needed for the corridor and the airship. |
| B-D08 | Regenerate the Guardian at native size | **Yes** | The source figures are about 200 px; the boss needs benchmark density. |

D29 and D30 are **resolved on main**: the Skyrail and Steamworks packages are integrated (day layers with runtime night tint; the five Steamworks cinematics in `level1_errand`). What remains is dialogue staging ([brief](briefs/steamworks_afternoon.md)).

## B. Blocks Act II (milestones M3–M4)

| # | Question | Recommended default |
|---|---|---|
| G8 | Part 1 in canon chapter order (Alex's Haven escape interleaved early) | **Yes**; fallback in [act2_three_routes.md §2](act2_three_routes.md#2-what-changes-and-why) |
| G9 ✅ | **Decided 2026-12-06: yes.** Rainoc's blindfold trial as Evan's Part 2 gate; the serpent moves to Act III (Ch18) | **Yes** |
| G10 ✅ | **Decided 2026-12-06: yes.** Roadwarden checkpoint replaces Father Emilio as Alex's Part 2 gate | **Yes**; alternative: a natural magickal beast on the forest road |
| G11 | Monte's camp and Fort Arres as one area; the Warhawk raid is the strike Monte describes | **Yes** |
| G4 | Evan's basic combo uses Rainoc's sabre from the first training session | **Yes** (canon gives him the sabre in Ch13); check with combat rules |
| D9 | Tulio: survive, not defeat | **Survive** |
| D10 | Couronne overrun owner | **Sophetia gap-fill; spider baby as a witnessed cinematic or optional elite** |
| D11 | Remereux's "silver bracelet" vs the canon levitator chain | **Change Remereux's object** (a ring or locket); the chain stays the evening gift |
| D12 ✅ | The child scout: interactive mandatory shot or cinematic | **Decided 2026-12-06: cinematic.** The player confirms the precog read; the shot plays as a cinematic |
| D13 | Scout location: Goff's pass or the bog | **The bog**, deer → rebuke → scout → Mays contiguous; Goff's pass stays optional |
| D14 | Reader-only reveals: Yarth's goal (Ch12), Ellis's name (Ch18) | **Withhold both** (no line, no name card) until Alex learns them |
| D16 | Bandits: Yarth's urging or the humiliation | **Humiliation**; at most one ambiguous whisper |
| D18 | Sophetia expansions (caravan/Gareth, Fort Arres/Warhawk) under three leads | **Keep both** (they make her route a full storyline); other expansions optional |
| D25 | Gretta "a Chainer" | **Outrider of the Church with an ancestral axe** |
| D26 | Veraken's age | **Art ~12; never stated** |
| D28 | Rose's coat | **Keep the approved art** |
| B-D01, B-D03–05, B-D07, B-D09 | Bestiary decisions (Guardian vs test foreman, Mist creature mapping, wolves, runtime ids, others) | See `design/bestiary/open_decisions.csv` |

## C. Later acts

| # | Question | Recommended default |
|---|---|---|
| G5 | Level bands per act ([README §7](README.md#7-progression-and-pacing)) as balance targets | **Yes, as draft targets** |
| G6 | One-time catch-up XP to the bottom of the band when a lead returns | **Yes** |
| G7 | Evan's sketches as a persistent sketchbook journal / codex | **Yes** (no Book Two gift) |
| D15 | Serpent's kill: Emera's shot or the player | **Emera's ally action** |
| D17 | Is the study's scarred older man Xeras? | **Yes** (already cast) |
| D19 | Optional Sophetia vs Case in Act V | **Optional, second pass** |
| D20 | "Come back to Haven": fixed lines or variants that all refuse | **Fixed** |
| D21 | Manuscript inconsistencies (Tulio's names and hair, Birch/Brellman, Rico's/Ricos, Case's age, Gretta's axe) | **Author picks** |
| D24 | "Precursor" in player-facing text | **Not in Book One** |

## D. Housekeeping

| # | Question | Recommended default |
|---|---|---|
| D23 | These spoiler-heavy docs live in a public repo | **Author call** (make the repo private, or move `design/adaptation/` and `design/gdd/` to a private one) |
| — | Merge `book-one-adaptation-plan` and `design/series-bestiary` into main | **Yes**; this branch already carries a copy of the adaptation plan |
| — | Chuck's height "6;11\"" | **Confirm before any scale change** |
| — | Ted / Tim display name | **Ted on screen, keep the `tim` id** |
