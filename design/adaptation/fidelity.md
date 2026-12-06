# Narrative fidelity — rules, reveal gates, decisions needed

## 1. Rules for every agent
1. **Tag everything.** In briefs, dialogue notes and art requests, mark each beat [C] (with chapter), [A] (with doc and date) or [P]. Never present [P] as canon.
2. **No new canon, and no early saga knowledge.** The author bible's developer-only material (other Heralds, the Chain's origin, later books) prevents contradictions only. It never appears in Book One text, and Book One must not advertise the saga's ending.
2a. **No new canon.** Do not invent lore explanations (ichor's origin, why Veraken can use the Chain, what Heralds are, the ancients' identity, the Gate network). Game-original characters, quests and enemies are allowed **as adaptation** [A 2026-12-02 "broad latitude"], but they must not state or resolve canon mysteries.
3. **Verbatim where it matters.** Keep the manuscript's wording for the lines listed in [themes_imagery.md](bible/themes_imagery.md#foreshadowing-ledger--every-setup-and-its-payoff) and in the "keep" notes in the chapter plans. Paraphrase only connective dialogue.
4. **Characterisation over convenience.** Evan never becomes a willing soldier-killer without cost; Alex stays sympathetic to the end (he holds back from Evan and blunts his attacks); Rose is never a frightened hostage; Tulio's florid honour is sincere; Gretta's distrust has a reason (her dead comrades); Sophetia carries real war guilt.
5. **Restraint on self-harm and gore.** Evan's scars and suicide history, the researchers' suicides and the child scout are handled as the manuscript and [A] Level 5 do: implied, quiet, never lingered on. No graphic close-ups.
6. **Respect the approved layer.** Do not "fix" an [A] adaptation back to canon without author approval. Record the deviation instead (see [audit.md](audit.md)).
7. **Ichor and warlock colour rule** (crimson) and **Sophetia's white effects** are mandatory [A].
8. **Withdrawal is narrative, not mechanical** [A].

<a id="reveal-gates"></a>
## 2. Reveal gates — what the player may know, and when
The canon reader learns some things before the characters do. A game player is also *playing* Alex, Evan and Sophetia, so reader-only knowledge needs a decision. Defaults below are [P].

| Information | Reader learns | Characters learn | Default for the game [P] |
|---|---|---|---|
| Mist creatures exist | Ch3 (Valeport) | Ch10 | Show nothing on-screen before Couronne except Valeport (if placed) and hallucinations. |
| The Valeport prophecy | Ch3 | Gretta (Ch3–7); the leads never read it | Show verbatim in the Valeport cutscene; echo the last line in Gretta's head (Ch7) and the chorus (Ch26). |
| Sadem's name | Ch6 | Alex (Ch6) | Label "White-haired doctor" until Ch6 [A]. |
| Rainoc's name and precog | Ch9 (Sophetia) | Evan (Ch11) | Show in the Ch9 cinematic. |
| Mays's name | Ch12 | Evan (Ch11 camp, unnamed; named later) | Keep her unnamed in Ch8–9 cinematics. |
| **Yarth's true objective** ("Alex must open the Gate") | **Ch12** | Alex (Ch20) | **[?]** Option A: show Yarth eating the cat wordlessly; withhold the line. Option B: show the line (canon dramatic irony). Default A, because it preserves Alex's playable trust in Yarth. |
| The Gate exists | Ch12 (Case) | Evan (Ch15) | Ch12 cinematic may mention "the Gate" in passing; the full pitch in Ch15. |
| **Ellis is Yarth** | **Ch18** (the name stated) | Alex Ch20; party Ch26 | **[?]** Default: Ch18 transformation shown **without** the name; the face matches the Level 4 photo for attentive players. Ch19 "My son" is heard. Alex's "D-dad?" (Ch20) is the explicit reveal. |
| **Elysium caused the Fall** | Ch25 | Emera Ch25; party Ch26 | Never before Ch25. Haven-side texts (murals, posters, museum) must present the official story. The opening cinematic [A] is compatible. |
| More Gates exist / the Innsmouth Gate | Ch23 | Emera | Show the May 23rd entry in Ch23; the June entries in Ch25. |
| Ellis's journal names Emera | Ch25 | Emera | Keep. |

## 3. Power gates — no power before its canon debut
Use the [power ledger](bible/magick.md#power-ledger--first-canonical-appearance-gate-these-in-the-game). Key consequences:
- **No precognition in Act I.** It debuts Ch7. The approved Fang's Point plan proposes "a precognitive flash before Evan reacts" at Xeras; remove it [P].
- **No Sketch weapons before Ch18.** Shadow drawing as a non-combat act from Ch7; the shadow-spear "sketched" at the deer in Ch14 is the only earlier combat sketch, and it is a projectile.
- **Alex's telepathy precedes Evan's** (Ch5 vs Ch6). Alex is the more sensitive warlock throughout.
- **Shadow-step** before **time stop** (Ch7 vs Ch16). Carrying a passenger at Ch15.
- **Devour** only from the bandits (Ch11), foreshadowed in Ch5.
- **Veraken's Chain** only from the serpent (Ch18), and only with the levitator silver chain.
- **Precog seeing through time stop** only at the Ch26 climax (it can be foreshadowed in Ch22 when Evan perceives Alex's "stacked" images).

## 4. Horror gates
See [themes_imagery.md — escalation](bible/themes_imagery.md#horror-escalation-curve-canon-pacing-to-respect). Summary: hallucinations and shadows only until Valeport and Couronne; on-screen creatures from Ch10; complicity horror (Devour memories, the scout) in Act II; siege horror in Act III; cosmic revelation in Acts IV–V.

## 5. Tone gates (humour)
The manuscript is funny under pressure: Alex's banter, the "save the booze" crew, "Spicy water", the huckster's piss potion, Tulio's names, "Ow, my eye". Keep this. It keeps the horror from flattening. Never undercut a grief beat with a joke the canon doesn't make.

<a id="decisions-needed"></a>
## 6. Decisions needed from the author
Numbered for reference in commits and briefs. ★ marks the ones blocking M1 (Haven).

| # | Decision | Context | Options / recommendation |
|---|---|---|---|
| D1 ★ | Confirm that the 2026-12-02 **three-lead** rule supersedes the roadmap's Rose recruitment, Gretta's playable Couronne opening and Veraken's Faith-tree unlock | [audit #8](audit.md) | Recommend: yes; supporting heroics via ally actions (E7) and supporting-cast cutscenes. |
| D2 ★ | Currency: Haven "Marks" [A] vs canon dollars | Ch2; L3 sells ichor for Marks but the flyer pays $5,000 | Choose one; fix the inconsistency either way. |
| D3 ★ | Level 3 location: "Arkham Park" vs canon "Pomni Park" | Ch2; Arkham is a valid in-world district name (author bible) | Narrowed: which name does this park carry? |
| ~~D4~~ | Chuck's look | **Resolved**: keep the approved detective design (author bible §6) | — |
| D5 ★ | Valeport (Ch3) placement | [act1 §3.1](chapters/act1_haven.md#ch3) | Recommend: between L6 and the hospital awakening, as a short cinematic. |
| D6 ★ | Tim's dialogue: replace provisional lines with canon | Ch2 | Recommend: canon. |
| D7 ★ | Remove the precog flash from the approved Xeras scene plan | Power gate | Recommend: remove. |
| D8 ★ | Sophetia's Fang's Point escape: combat or pressure-based | [act1 §5](chapters/act1_haven.md#ch5) | Recommend: pressure-based with the doorknob beat. |
| D9 | Tulio gate (B02): "Evan defeats Tulio" vs canon "the creature intervenes" | [act2 §10.3](chapters/act2_empire.md#ch10) | Recommend: survive or push back; the creature resolves it. |
| D10 | Couronne overrun owner: Gretta playable, Sophetia gap-fill, or cinematic | [act2 §10.4](chapters/act2_empire.md#ch10) | Recommend: Sophetia gap-fill plus a spider-baby cinematic. |
| D11 | Remereux "silver bracelet" vs the canon levitator chain | [audit #5](audit.md) | Recommend: keep the canon chain; change Remereux's object. |
| D12 | Child scout: interactive mandatory shot vs cinematic | [act2 §14.2](chapters/act2_empire.md#ch14) | Author call. |
| D13 | Scout location (Goff's pass [A] vs the bog near Kantsville [C]) and the deer beat | [act2 §14.2](chapters/act2_empire.md#ch14) | Recommend: keep the deer → scout → Mays chain contiguous. |
| D14 | Reader-only reveals: Yarth's goal (Ch12), Ellis's name (Ch18) | §2 above | Defaults in §2. |
| D15 | The serpent fight's kill: Emera's shot [C] vs player kill [A] | [act3 §18.1](chapters/act3_kantsville.md#ch18) | Recommend: protect fight; Emera's ally action kills it. |
| D16 | Bandit trigger: Yarth's urging [A] vs humiliation [C] | [act2 §11.1](chapters/act2_empire.md#ch11) | Recommend: humiliation; at most an ambiguous whisper. |
| D17 | Is the study's scarred older man Xeras? | Ch2 vs Ch5 | Confirm or recast. |
| D18 | Sophetia's route expansions (caravan, Gareth, Fort Arres, Warhawk): keep under three leads? **Emilio is removed** (author bible). | [A] roadmap | Recommend: ship the canon spine first; expansions second. |
| D19 | Optional Act V Sophetia segment vs Case (Gretta lands the kill) | [act5 §24.3](chapters/act5_gate.md#ch24) | Optional. |
| D20 | Evan's lines in "Come back to Haven": fixed, or variants that all refuse | [act4 §20.2](chapters/act4_pursuit.md#ch20) | Recommend: fixed. |
| D21 | Manuscript inconsistencies (Tulio's hair and names; Birch/Brellman; Rico's/Ricos; Case's age; Gretta's axe left behind) | [continuity.md](bible/continuity.md#manuscript-inconsistencies-and-ambiguities-) | Author picks. |
| D22 | Evan's ichor vision on the roof (breaks strict Alex POV) | [act1 §1.1](chapters/act1_haven.md#ch1) | Optional. |
| D23 | Where these spoiler-heavy docs should live (the public repo) | README | Author call. |
| D24 | Does "Precursor" appear in player-facing text? | Author's term (developer-only) | Default: not in Book One. |
| D25–D30 | Gretta as "Chainer"; Veraken's age; Evan's mother's death; Rose's coat; the Steamworks train's night sky; the missing Skyrail and Steamworks art | [decision_log.md](decision_log.md) | See the log. |
