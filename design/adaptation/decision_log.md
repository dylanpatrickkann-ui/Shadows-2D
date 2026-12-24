# Decision log

Short record of author approvals, contradictory draft material, assumptions and unresolved issues for the Book One adaptation. Newest first. Each entry says which docs it changed.

Sources referenced:
- **Manuscript**: *City of Shadows*, Publish Cut 2 (Book One canon).
- **Author bible**: *City of Shadows — Author's Adaptation Bible* (working reference, December 2026), supplied 2026-12-05. It contains developer-only knowledge of the five-book saga. **Not committed** to this public repository; ask the author for a copy. Sections cited as "AB §n".
- **Sequel outline**: `Outline (Books 2-5).pdf` (covers Books Two and Three). Referenced by the author bible; **not yet supplied** to this plan.

Authority order (AB §1): explicit author decisions for game adaptations → manuscript for Book One canon → sequel outline for future direction → author bible to interpret and plan. Conflicts are recorded here, not silently harmonised.

---

## 2026-12-06 — Author answers (chat and campaign whiteboard)
Full list in `design/gdd/decisions.md`. Canon and bible facts from these answers:
- **D21:** Tulio's full name is **Tulio Miguel Lisandro**, red hair. The other names are **Brellman** and **Rico's**. **Case is 27.** **Gretta's axe is left behind** (as in the manuscript).
- **D25:** Gretta is an **Outrider**. Her ancestral axe harms unnatural entities. She knows much of the Church but is **not a Chainer**.
- **D26:** **Veraken is 12.**
- **D5:** the Valeport chapter has **no scene** in the game. The reveal-gate default "show the prophecy verbatim in the Valeport cutscene" in fidelity §2 no longer applies; Gretta first appears in Act II.
- **D14:** Yarth's goal (Ch12) and Ellis's name (Ch18) stay hidden until Alex learns them.
- **D2:** Haven uses dollars, the Empire **crowns**.
- **D3:** the Ch2 park is **Pomni Park** (the level id stays `level3_arkham_park`).
- **D24:** "Precursor" does not appear in player-facing Book One text.
- **D17:** the scarred older man in the study is **Xeras**.
- **D22:** Evan's ichor visions on the roof are shown (a brief layer on his side of the frame), an approved exception to the strict Alex POV.
- **D23:** the repo stays public.
- **Chuck is 6 ft 11 in.** The dealer is **Tim** on screen (author, 2026-12-24; the 2026-12-06 answer "Ted" is withdrawn).

---

## 2026-12-06 — Game design document pass
- The Book One GDD (`design/gdd/`) builds on this plan; its decision sheet (`design/gdd/decisions.md`) consolidates D1–D30, the bestiary decisions and new G1–G11.
- **D29 and D30 resolved on main:** the Skyrail and Steamworks packages are integrated (day layers with runtime night tint; five Steamworks cinematics in `level1_errand`). The Steamworks still has no authored dialogue.
- Note for D18 / Act II: the four-armed serpent is placed at Ch18 (Act III) in canon; the GDD proposes moving it out of Act II and giving Evan's Part 2 gate to Rainoc's blindfold trial (G9).

---

## 2026-12-05 — Author bible received

### Resolved by author direction
| Ref | Decision | Source | Docs changed |
|---|---|---|---|
| D4 | **Chuck keeps the approved look**: blond greying hair, broad build, square jaw, light stubble, ivory rolled-sleeve shirt, navy tie, badge, shoulder holster. He is a **detective**. Avoid dark-haired noir drift. The manuscript's diner uniform and mustache are not to be restored. | AB §6 Chuck | characters, audit, asset_inventory, fidelity |
| D18 (part) | **Father Emilio and the Witch Hunters are discarded.** Do not restore them from older design notes. The publish cut confirms they are absent. The roadmap's Emilio gate must be removed. | AB §6, §8 | audit, fidelity, act2 |
| D24 | **"Precursor" is the author's term** for the ancient Gate-builders (developer-only). The manuscript never names them. Player-facing use in Book One stays gated. | AB §5, §8 | audit, fidelity |
| — | **The first Skyrail trip with Chuck and the entire Steamworks visit are a cutscene**: day train with hungover Evan and Chuck → monumental station → industrial entrance → ultrawide observation-hallway tracking shot → balcony conversation and slow pullback. Skippable without losing story state. Manuscript dialogue integrated. My earlier [P] "short playable" Steamworks is withdrawn. | AB §2, §8 | act1 §1.4, production_roadmap |
| — | The air-train's approved name is **Skyrail**; the train environment must remain reusable. Its windows use separately moving exterior layers; a dedicated night panorama plus runtime cool darkening for day layers. | AB §8, §10 | act1, asset_inventory, audit |
| — | Alex's **tank top under the hoodie** is canonical intent (not an adaptation deviation). Black hair under a beanie; resting expression neutral, not a permanent smirk. | AB §6 Alex | characters, continuity |
| — | Evan is slightly taller and more muscular than Alex; he began working out after his suicide attempt. His mother was an army medic who died near the end of the war. | AB §6 Evan | characters |
| — | **Durran survives** Book One (and Book Two in the current outline). Do not follow older suggestions that he dies in the hospital infiltration. | AB §6 | characters, continuity |
| — | **No wolf pack in Book One** (it first emerges in Book Two). The "Wolf" is a title only in Book One. My [P] "wolf silhouette in Alex's shadow" is withdrawn. | AB §6, §7 | themes_imagery |
| — | **Veraken's sketchpad gift is Book Two.** Do not give Evan that gift earlier. Evan's own pocket sketch pad (manuscript Ch1–2) is unaffected. | AB §6 Evan | characters, fidelity |
| — | **Ichor is not the power source.** It is a neuroplasticity drug that helps a mind cope with the Beyond; it doesn't grant magick. Distinguish intoxication, hangover, withdrawal and euphoria from surrender to the Beyond. | AB §5 | magick |
| — | **The Beyond frees rather than simply corrupts.** "Corruption" is a frightened character's word, not the objective account. Not every use of power is villainous or miserable. | AB §3, §5 | magick, themes_imagery |
| — | Haven is **not** a police state: welfare, socialised healthcare (including mental health), a free press, friendly civilian constructs. Avoid portraying the whole population as complicit. | AB §4 | world |
| — | **Arkham and Innsmouth are in-world district names** inspired by Lovecraftian geography. They are not licence to import Mythos canon. | AB §4 | world, fidelity (D3 narrowed) |
| — | Yarth is **not a conventional boss**; he nudges existing vulnerabilities rather than removing agency. Encounters reflect objectives and relationships, not necessarily killing. | AB §5, §6, §11 | act5 (already consistent) |
| — | Story-sensitive Project graffiti and occult symbols should **not be scattered** through early Haven. | AB §10 | themes_imagery |
| — | Time manipulation must preserve quest flags, dialogue, scripted events and progression; design its scope before coding any universal rewind. | AB §11 | engine_roadmap E4 |
| — | Avoid reverting to a giant embedded HTML file; prefer independently loadable atlas groups. An external asset-loading reorganisation was reported as recent work. **Not present on `main` as of e924b4b**; verify before relying on it. | AB §11 | engine_roadmap, production_roadmap |

### Contradictions recorded (need an author decision)
| Ref | Conflict | Sources | Default until decided |
|---|---|---|---|
| D25 | **Gretta "a Chainer"** (AB §6: "resilient front-line Chainer") vs the manuscript: her ancestral faith is "kindred to" the Chainers, not the same; she is an Outrider of the Church. | AB vs Ch3, Ch7 | Treat her as an **Outrider of the Church** with an ancestral axe; use "Chainer" only loosely, as the Empire's people might. |
| D26 | **Veraken's age**: ~11–12 (AB §6) vs ~12–13 in the manuscript's Ch8 description | AB vs Ch8 | Art: ~12. Dialogue: avoid stating an age. |
| D27 | **Evan's mother's death**: "near the end of the war" (AB) vs "lost in the Fall" in Old Elysium (manuscript). Compatible if the Fall is the war's end. | AB vs Ch2, Ch22 | Treat as consistent. |
| D28 | **Rose's look**: AB §6 asks for a "casual coat… not an ornamental aristocrat"; the approved art is a red long coat with gold trim and gold hoops. | AB vs `design/characters/rose.md` | Keep the approved art (AB §1: preserve approved adaptations); confirm it reads as practical. |
| D29 | **The Steamworks train room** in `level1_errand` (`steamworks_train`) uses `px_sky_night`; the ride is around noon on a Sunday. AB §10 specifies day layers with runtime cool darkening for night. | repo vs Ch1, AB §10 | Swap to day layers once the Skyrail package is integrated. |
| D30 | The **Skyrail and Steamworks art packages** are described as recently approved (AB §10) but are **not in the repo** (no `skyrail`/`steamworks` art found at e924b4b). | AB vs repo | Locate the handoff manifests before requesting new Steamworks art. |

### Still open from the first pass
D1–D3, D5–D17, D19–D23 in [fidelity.md](fidelity.md#decisions-needed). D3 is narrowed (Arkham is a legitimate district name; the question is only whether the Ch2 park is called Arkham or Pomni). D18 is narrowed to the non-Emilio Sophetia expansions.

### Assumptions made
- The author bible's Book One guidance overrides my earlier [P] proposals wherever they touch (Steamworks interactivity, the wolf motif).
- The developer-only saga knowledge (later books, the wider Herald court, the Chain's origin) is used only to **avoid contradictions**. None of it is written into player-facing plans, and none of it is summarised in this public repo beyond what Book One needs.

---

## 2026-12-05 — First pass
Plan created from the manuscript and the repository at e924b4b. 24 open decisions (D1–D24) recorded in [fidelity.md](fidelity.md#decisions-needed).
