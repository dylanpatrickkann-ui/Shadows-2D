# Production roadmap — Book One

**Status: [P] proposal.** Milestones are scope groupings, not dates. Each milestone ends with an author review gate. Haven (Act I) stays the polished vertical slice and the quality bar for everything after it.

Principles: (1) build **reusable systems** ([engine_roadmap.md](engine_roadmap.md)) only when a milestone needs them, but design them for their later uses; (2) one **shared location** per town serves every route and both its normal and Mist states; (3) **reuse first** ([asset_inventory.md](asset_inventory.md)); (4) every level brief cites canon tags; (5) resolve the [decisions list](fidelity.md#decisions-needed) before the milestone that depends on it.

---

## M0 — Canon decisions and planning sync (no game changes)
- Author answers the decisions in [fidelity.md](fidelity.md#decisions-needed), especially: confirm the three-lead supersession of roadmap items; Tulio gate resolution; currency; Arkham vs Pomni; Chuck's costume; Valeport placement; reader-only reveals (Yarth's goal, Ellis's name).
- Update `design/book_one_campaign_roadmap.md` and `design/book_one_boss_tracker.md` to reflect those decisions (and link here).
- Sync `content/campaigns/book_one.campaign.json` (lists only prologue, L1, L3) with the actual level chain [A gap noted in the 2026-11-29 audit].
- **Exit:** a decisions log; roadmap docs consistent.

## M1 — Haven vertical slice: finish and polish Act I (Ch1–5)
**Scope**
1. **Polish existing levels:** activate the illustrated cast (Evan's and Alex's missing animation families per `non_background_art_status.md` §2); replace provisional dialogue with canon where flagged (Tim's lines; "cute"; the flyer seal); code-drawn rooms in L1 (market crossing, service yard, diner district); diegetic reason for the L1 drones; the Blue Line breakdown beat; the wristband beat.
2. **New:** *steamworks_afternoon*, a **fully scripted, skippable cutscene** per the author's shot list ([act1 §1.4](chapters/act1_haven.md#ch1)). First locate and integrate the approved Skyrail and Steamworks packages (D30), and fix the train room's night sky (D29).
3. **New:** *valeport_outriders* cinematic (if approved for Ch3 placement).
4. **New:** *maintenance_room* (TK tutorial [A]).
5. Extend `emera_drone_bay` → lift and farms → voicemail in *emera_search*.
6. **New:** *skyway_bar*.
7. **New:** *fangs_point_finale*: the security construct boss [A], the Xeras split, the Sophetia/Evan descent, Emera's wrench, the hostage, the Alex/Rose/Sadem corridor (involuntary strike and restraint), the military airship, the drives failing, the fall.
8. Opening cinematic [A 2026-11-30] if its art exists.

**Systems needed:** E19 (story powers: TK unlocked in the maintenance room; telepathy cue at the split); E5 (phone, voicemail, text, mind-voice); E10 (voices at low intensity; hangover state); E6 (Alex senses; the bar); E7 (followers: Alex supported in the hospital, existing; Chuck alongside at the Steamworks); E15 (boss resolution; involuntary-strike scene); E16 (Fang's Point overlapping POVs); E18 (ceiling and floor cuts, drive failure); E13 (Sophetia's beam, ring, constellation); **E20 audio, at least a prototype** (phones, intercom, machine hum).

**Major assets:** Sophetia package (lead), approved Skyrail and Steamworks packages (integration), maintenance room, Skyway Bar, Fang's Point shared layout, mechanical soldiers, military airship, Blue Rose deck and fall states, security construct extraction, Tim redesign.

**Risks:** the Fang's Point overlapping POVs are the most complex staging in Act I; Sophetia's package is large; audio absence weakens the phone and voicemail beats.

**Exit:** Act I playable end to end with author playtest; regression green; every Act I [P] item either approved or reverted.

## M2 — Core cross-act systems (built against small test rooms)
Build the systems Acts II–V lean on, each with a `test_*` level like `test_enemy_ai`:
- **E4 time-scale refactor plus time stop**, and **E3 precog ghosts**, including the "see through the pause" interaction (prototype the Ch26 duel here first, with placeholders).
- **E7** followers and ally actions; **E1b** allegiance; **E1** ward fields; **E2** Mist volumes and transmutation; **E9** Sketch constructs; **E8** shadow-step and compass; **E15** resolution types; **E11** perception rooms; **E17** document reader.

**Exit:** each system has an authoring doc in `design/rules/`, validator checks, and regression tests.

## M3 — Act II, opening (Ch6–10): the fall to Couronne
- Evan: *blue_rose_fall*, *tulio_ship_arrival*, *tulio_ship_escape* (precog unlock), *couronne_streets* (Veraken), the shack (memory dive), *couronne_mist_escape* (Mist chase, kindred creature, Tulio resolution per decision).
- Alex: *xeras_debrief*, *alex_cell_yarth* (summoning, shadow-step), *huxley_rescue* (reuses hospital kits), *avinci_arrival*.
- Sophetia: the beach investigation (Blue Rose explodes), the ritual cinematic [A], the Couronne gate reunion (per decision), the spider-baby cinematic.
- Reader interludes: the Couronne church, Mays drawing, Mays's summoning.

**Assets:** Veraken, Tulio, Gretta, Yarth (crow), Rainoc (cinematic first), Mays (silhouette), Tulio's ship, ocean and coast, the **Empire town kit** (Couronne), the first Mist creature set (maw-head, hounds, spider baby, air-swimmers), Imperial guards.

## M4 — Act II, middle (Ch11–14): routes in the wild
- Evan: forest, patrol, camp hub (Rainoc, Case, Mays), training sessions, bog, deer, scout.
- Alex: road, bandits and Devour [A gate], the second-town inn, the villages and the pull.
- Sophetia: horses, Monte's camp, plus the approved game-original expansions (caravan, Gareth, Fort Arres, the Warhawk) if confirmed under three leads.

**Assets:** countryside and village kits; Case, Mays and Rainoc full packages; bandits; Imperial army kit; drones.

**Risk:** scope creep from the game-original Sophetia expansions. Recommend shipping the **canon spine first** and adding expansions as optional or second-pass.

## M5 — Act III: Kantsville (Ch15–19)
- One shared **Kantsville** map with normal and Mist variants; the three leads' arrivals; the medicine (time stop); the camp before the ritual; the ritual twin-vision and sabotage; desertion; the serpent (protect, Chain, Emera's shot); the breach and barbed wire; the Rainoc duel (scripted loss); Ellis's intervention; the Honeyed Ham (defence, lead handoff, reunion); the confrontation; the escape inside the axe ward; the thieves' tunnel.

**Assets:** Kantsville kit and transmutation sets, serpent, crab ram, man-size spider baby, Ellis (human), Honeyed Ham interior, posters, apothecary.

**Risk:** the densest act in canon; a heavy cinematic load. Mitigate with E16 and reuse of the town map.

## M6 — Act IV: the pursuit (Ch20–22)
- The campfire hub; "Come back to Haven" cinematic; "D-dad?"; Emera's sensor vignette; Mouselles; the Mist crossing inside the Chain ward; Case's bunker cinematic; the turret gauntlet with ally actions; Case's taunts.

**Assets:** Old Elysium plates, bunker exterior and entrance, turrets, warding engines.

## M7 — Act V: the City of Shadows and the Gate (Ch23–26)
- Emera's lab and journal vignettes; the descent and reveal; the bridge ambush; Alex's skate to the Gate; Evan's void; the Rainoc finale (ally-damage and ricochet design); [optional] Sophetia vs Case; Mays devoured; the dais confrontation; **Evan vs Alex** (time stop vs precog payoff); **Yarth**; the Gate opening; the Haven epilogue walk.

**Assets:** City of Shadows (flagship), the Gate and dais, Ellis four-armed and flayed, Gate Alex boss activation (sources exist), the Beyond compositions, the final vista.

**Risk:** the emotional climax depends on E3 and E4 working as designed in M2, and on audio.

## M8 — Book One integration and polish
- Campaign state and checkpoints across acts; area-departure prompts; save compatibility [A target]; full-length playtest; fidelity pass against [fidelity.md](fidelity.md); performance at 1920×1088.

---

## Dependency graph (simplified)
```
M0 ─┬─> M1 (Haven slice) ─────────────────────────────┐
    └─> M2 (systems; can start alongside M1 polish) ──┼─> M3 ─> M4 ─> M5 ─> M6 ─> M7 ─> M8
        E4+E3 must exist before M5 (Rainoc duel) and M7 (Ch26 duel)
        E7 must exist before M3 (followers) and is critical for M5–M7
        E2+E1 must exist before M3 (Couronne Mist)
        E20 audio: start in M1; required for quality in M5–M7
```

<a id="risks"></a>
## Technical and production risks
| Risk | Impact | Mitigation |
|---|---|---|
| No engine time-scale today (E4) | Time stop and precog are core to Alex's and Evan's arcs and the final boss | Do the refactor early (M2) with regression coverage. |
| No audio pipeline (E20) | Horror, phones and the Gate chorus fall flat | Prototype in M1; make it a parallel track. |
| Single-file engine growth (370 KB code copy) | Merge conflicts, regressions | Keep systems data-driven; add tests per system. The author bible asks to avoid a giant embedded HTML file and to prefer independently loadable atlas groups; an asset-loading reorganisation was reported but **isn't on `main`** (e924b4b). Confirm its status before M2. |
| Planning-layer conflicts (eight vs three playable) | Rework of Act II content | Resolve in M0. |
| Large cast of new character packages (11 major) | Art bottleneck | Prioritise by milestone; reuse NPC kits; activate approved sources first (Sophetia, security construct, Gate Alex). |
| Supporting-cast heroics under the one-lead rule | Canon climaxes lose their actors | E7 ally actions; supporting-cast cutscenes [A permits]. |
| Mandatory child-scout shot in interactive form | Player discomfort; ratings | Author decision ([fidelity.md](fidelity.md#decisions-needed)); cinematic fallback ready. |
| Spoiler exposure (public repo) | Novel spoilers | Author decision on doc location. |
| Gore and self-harm content | Tone and ratings | Follow the canon's restraint and existing [A] staging rules. |

## Reuse map (biggest wins)
- **Hospital kits** → Huxley (Ch7) and the bunker labs' clinical dressing (Ch23).
- **Empire town kit** → Couronne, Kantsville (and their Mist states via E2).
- **Village kit** → Valeport, Avinci, the second town, villages, Mouselles.
- **Ritual ruin** → Couronne (Ch9) and Kantsville (Ch17).
- **Haven street kits** → the Act I streets and the Ch26 epilogue.
- **Rainoc's coat base** → all Haven warlocks.
- **Mist creature parts** → the maw-head, horde and skeletal things.
- **Precog and time-stop systems** → Evan, Alex, Rainoc, Ellis, the Gate Alex boss.
- **Ward field** → Chain, axe, priests, warding engines, Gate seals.
