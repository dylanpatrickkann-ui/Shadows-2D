# City of Shadows — Book One game design document

**Status: [P] working design, v0.1 (2026-12-06).** This is the design for the whole of Book One as one game. It sits on
top of three existing layers and does not replace them:

| Layer | Where | What it gives this document |
|---|---|---|
| Canon and adaptation plan | `design/adaptation/` (bible, chapter plans, reveal gates, engine and production roadmaps) | What happens, in what order, and what the player may know or use when. Read it for any scene detail. |
| Approved design | `design/general_design_notes.md`, `design/book_one_campaign_roadmap.md`, `design/book_one_boss_tracker.md`, `design/rules/` (combat, items, status effects, stats), `CHARACTER_BIBLE` (project doc), bestiary (branch `design/series-bestiary`) | Locked or approved rules. Where this document disagrees, it says so and asks. |
| Built game | `content/`, `engine/`, `TRACKER.csv` | What already plays. |

Tags as everywhere else: **[C]** canon (chapter), **[A]** approved adaptation (doc, date), **[P]** proposal in this
document, **[?]** needs the author. Nothing here is canon until the author approves it. No combat numbers are set here;
level bands in §7 are pacing targets for the engineer, not stats.

Companion files in this folder:
- [campaign_map.md](campaign_map.md): every level and cutscene of Book One in play order, with lead, type, chapter,
  teaching goal, boss and exit flag.
- [act2_three_routes.md](act2_three_routes.md): Act II rebuilt for the three-lead rule (the largest design change).
- [mardenne_hub_outline.md](mardenne_hub_outline.md): author-approved fifteen regional hubs and 76 quests, plus recurring character throughlines (current Act II working design).
- [kantsville_act3_outline.md](kantsville_act3_outline.md): author-approved nineteen Act III sequences, shared town states, siege infestation, bosses, story gates and cinematic direction (current Act III working design).
- [pursuit_act4_outline.md](pursuit_act4_outline.md): author-approved fourteen Act IV sequences, Mouselles, Old Elysium, cooperative traversal and bunker entrance (current Act IV working design).
- [gate_act5_outline.md](gate_act5_outline.md): author-approved nineteen Act V sequences, Precursor City, final military warlock confrontations, Alex and Yarth bosses, Gate opening and Haven epilogue (current Act V working design).
- [expanded_game_planning_notes.md](expanded_game_planning_notes.md): ideas kept for the expanded game; none implemented, none canon.
- [decisions.md](decisions.md): every open decision with a recommended default, ordered by what it blocks.
- [briefs/](briefs/): level briefs in the roadmap's brief format, starting with the unbuilt Act I levels.
- [production/](production/README.md): the production register (`units.csv`, every unit of Book One in play order with
  its brief, level id, status and blockers), the brief template and `python tools/production_report.py`. Start here to
  pick the next unit to build.

---

## 1. The game in one paragraph

A side-view 2.5D action RPG with floor depth, real-time combat and long quiet stretches, adapting the novel chapter by
chapter. Two nineteen-year-olds from the floating city of Haven are turned into warlocks by their own military, thrown
into the Empire below, and spend the book trying to get back to each other. The player controls one of three leads at a
time: **Evan** (anticipation, creation, protection), **Alex** (speed, hunger, time) and **Sophetia** (investigation, light,
wards). Their routes split after the Blue Rose falls, braid through the Empire, converge at Kantsville and end at the
Gate, where the player fights Alex as Evan, having spent the game learning to play as both.

## 2. Pillars

Every level, mechanic and art request should be checked against these. They are drawn from the character bible and
the approved notes; the wording is new.

1. **Two protagonists, one story.** Evan and Alex get equal playable weight. The player must love Alex before fearing
   him, and is never asked to stop caring about him. The Gate fight works only if the player has *played* Alex's
   time-stop and Devour and *played* Evan's precognition long enough to feel the duel as a meeting of two people they
   know. [A character bible]
2. **Ordinary life matters.** Parties, diners, laundry, a bar, a skatepark, a campfire. Quiet scenes are levels in their
   own right, not loading corridors between fights. [A 2026-12-02]
3. **A power is a scene.** No power appears before its canon debut, and every story power is learned *in* the scene
   that introduces it (the maintenance room teaches telekinesis; the ship teaches precognition; the apothecary teaches
   time stop). Story powers are free grants; Art choices only deepen them. [A roadmap; fidelity §3]
4. **Mechanics are characterisation.** Evan's kit rewards reading and building; Alex's rewards aggression and risk;
   Sophetia's rewards preparation and geometry. Supporting characters act through authored moments, not a squad AI.
5. **What you master can cost you.** The game teaches skills it later turns against the player: the trained reflex that
   kills the deer and then the scout; Devour's healing and its stolen memories; the ward that saves your friends and
   sickens you. Agency lives in restraint as often as in attack. [P, from canon Ch5, Ch11, Ch14, Ch19, Ch22]
6. **Dread underneath, not on top.** Horror escalates on the canon curve: hallucinations in Haven, the first creature at
   Couronne, siege at Kantsville, cosmic revelation at the Gate. Haven is a safe, well-run city; its horror is secret.
   [A author bible; fidelity §4]
7. **Fidelity is a feature.** Verbatim lines where they matter, reveal gates respected, the approved adaptation layer
   preserved. Game-original content is welcome but never answers a canon mystery. [fidelity §1]

## 3. Structure

### 3.1 Shape
- **5 acts, 26 chapters, about 70 scene units** (playable levels, cutscenes and vignettes), listed in
  [campaign_map.md](campaign_map.md). Roughly 40 are playable levels; the rest are cutscenes, interludes and dialogue
  scenes. [P]
- **Areas** group levels. Inside an area the player can backtrack between rooms and side areas. **Leaving an area is
  one-way** and announced by a departure prompt. [A 2026-12-02]
- **Target length [P]:** 12–16 hours on the main path, 18–22 with optional content. Act I about 3 h (partly built),
  Act II 5–6 h, Act III 2–2.5 h, Act IV 1.5 h, Act V 2 h.

### 3.2 Lead rotation

| Act | Leads | How the player moves between them |
|---|---|---|
| I · Haven and the Project | Alex → Evan → Alex → Evan; Rose and Emera in authored segments; **Sophetia's first control at Fang's Point** | Fixed order, chapter by chapter. |
| II · Three routes | Evan, Alex, Sophetia | **Part 1** fixed order; **Part 2** player-chosen order behind a shared barrier ([act2_three_routes.md](act2_three_routes.md)). |
| III · Kantsville | All three, converging | Fixed order with in-scene handoffs (E16) at the Honeyed Ham. |
| IV · The pursuit | Evan (main), Alex (one solo stretch) | Fixed. |
| V · The Gate | Alex (skate, Mays), Evan (descent, Rainoc, Alex, Yarth) | Fixed, ending on Evan. |

Supporting cast (Rose, Emera, Veraken, Tulio, Gretta, Chuck) never become controllable combatants in Book One. They
act through:
- **Ally actions** (engine E7): authored, cued moments inside a lead's level, such as Emera's shot at the serpent,
  Tulio's wind blades at Rainoc, Veraken's Chain at the hounds.
- **Vignettes [A 2026-12-06, G2]:** short supporting-cast scenes with light movement and one or two contextual actions, no
  combat, no XP. Already built: `level6_infiltration` (Rose), `emera_drone_bay` (Emera). Planned: the wrench throw
  (Emera), the bunker labs and journal (Emera). (Valeport is cut, D5.) These are the existing precedent made into a named
  category, so that the three-lead rule and the built levels agree.

### 3.3 The level rhythm
Arrive → orient (a look, a line, a landmark) → local objective → one teaching beat → encounter or confrontation →
aftermath scene → departure. Not every level has every step; quiet levels stop after the aftermath. Bosses only where
the story gives a reason ([A] roadmap "area progression").

## 4. Core loops

| Scale | Loop |
|---|---|
| Seconds | Move on the floor plane, read enemy tells, strike, dash, spend a resource (Sanity or Mana), recover. Out of combat: inspect, talk, use a utility (TK, telepathy, Arcane, lockpick-style contextual actions). |
| Minutes | A room: an encounter, a traversal problem, a conversation or a perception event. Rooms chain into a level. |
| A level | One chapter beat with an objective, a teaching beat and an aftermath. Checkpoint autosave at entry and after the encounter. |
| An act | Lead rotation, area departures, a boss gate where the story has one. |
| The book | Each lead levels separately to the Book One cap of 20, makes Body / Mind / Art choices, collects signature upgrades and equipment, and gains story powers on schedule (§6). |

## 5. The three leads

| | Evan Brewer — the Knight | Alex Conant — the Wolf | Sophetia |
|---|---|---|---|
| Fantasy | See it coming; draw what you need; stand between danger and the people you love | Get there first; take what you need; stop the world for one breath | Understand it; trap it in light; keep everyone alive |
| Resource | Sanity (warlock) | Sanity (warlock) | Mana |
| Trees [A v4/reviewed combat] | Shadow, Sketch, Eldritch (Precognition) | Shadow, Time, Eldritch (Devour) | Element (light), Warding, Apocrypha |
| Utilities | Telekinesis, Telepathy | Telekinesis, Telepathy | Arcane |
| Signature item [A items] | Sketchpad / drawing materials | Skateboard / stickers | Sun Ring / runes |
| Movement | Deliberate; heavier hits; precog dodges | Fast; long dash; skateboard in open streets [A skate model]; shadow-step | Measured; teleport-free; rings and barriers shape space |
| How he/she learns things | Rainoc's instruction, memory reading, sketching what he sees | Yarth's scouting, mind-sensing, Devoured memories | Scrying (water, then mercury), Arcane reading, military contacts |
| Enemy relations | Mist ignores him (rare exceptions); Haven machines and warlocks don't attack him while he is with Rainoc | Mist ignores him; canids may favour him (bestiary S06) | Imperial forces treat her as an ally; Mist attacks her |
| Visual language | Animated graphite sketchwork; red irises in the dark | Living shadows with teeth and red eyes | Literal white light, rings, bead constellations |
| Arc expressed in play | Learns to anticipate (precog drills) → learns to create (Sketch at Kantsville) → refuses the soldier's reflex → sees through Alex's stopped time | Survives (TK, hiding) → is taught (Yarth, shadow-step) → feeds (Devour) → stops time to save someone → skates to the Gate | Investigator who is out of her depth with warlocks → finds the boys → becomes the party's anchor |

Character canon, voice and limits: `CHARACTER_BIBLE` (project) and `design/adaptation/bible/characters.md`.

## 6. Story power schedule

The game's progression spine. Every story power is a **grant** set by a flag in the scene where canon introduces it.
This revises the proposed grant schedule in `design/rules/open-questions.md` (2026-12-05), which grants Precognition and
Devour at Awakening; that breaks the power gates (Precognition is Ch7, Devour is Ch11). **[A 2026-12-06, decision G1.]** Applied to `content/characters/{evan,alex}.char.json` for Awakening, Precognition and Devour; the pull flag is not applied yet (see the notes under the table).

| Order | Scene (level) | Flag (new flags marked *) | Grants | Canon |
|---|---|---|---|---|
| 1 | Hospital awakening (`hospital_awakening`) | — | none (lights and auras are presentation only) | Ch3 |
| 2 | Maintenance room | `awakening_evan`, `awakening_alex` (existing) | Telekinesis utility; Shadow Strike (both); Claw form (Alex) | Ch4 |
| 3 | Skyway Bar | — | Telepathy (Alex, sensing only; presentation) | Ch4 |
| 4 | Fang's Point split | `power_telepathy_send_alex`* | Telepathy utility (Alex) | Ch5 |
| 5 | Fang's Point descent | (on join) | Sophetia's join grants [A]: Light Bolt, Sun Ring, Onyx Ring, Wardcraft, Arcane Lore | Ch5 |
| 6 | Tulio's ship arrival | `power_telepathy_evan`* | Telepathy utility (Evan) | Ch6 |
| 7 | Alex's cell | `power_chronokinesis_alex` (existing, unset) | Chronokinesis (opens Time tree) + **Shadow Step** (grant, A 2026-12-06) | Ch7 |
| 8 | Escape from Tulio's ship | `power_precognition_evan`* | Precognition (toggle) + Blade form | Ch7 |
| 9 | Road bandits (B10 gate) | `power_devour_alex`* | Devour (toggle) | Ch11 |
| 10 | Rainoc's training | — | No new grant; Art choices open up for Precognition upgrades; the sabre stays a training prop (G4: no) | Ch13 |
| 11 | Villages, "the pull" | `power_pull_alex`* | Tracking compass toward Evan (presentation, E8) | Ch14 |
| 12 | Kantsville apothecary | `power_time_stop_alex` (existing, unset) | Time Stop | Ch16 |
| 13 | The serpent (B07) | `power_sketch_evan` (existing, unset) | Sketch Creation, Sketch Platform | Ch18 |
| 14 | The serpent, aftermath | `veraken_chain` (story) | Veraken ally action: Chain ward (E1) | Ch18 |
| 15 | Ch26 duel | — | Scripted: precog sees through time stop (boss mechanic, not a grant) | Ch26 |

**Applied 2026-12-06:** Awakening, Precognition + Blade, Devour, and Shadow Step (now a grant; Alex's Time tree has 18 optional nodes for 19 level-up choices, one spare, author-approved). **Applied 2026-12-25:** per-character telepathy (`utility_requires`): Alex's opens at the split, Evan's waits for `power_telepathy_evan`. **Not yet applied:** the pull compass.

**Art choices** (level-up picks) open per tree once its root grant exists, so the Sketch tree has 6 levels of play
before the Gate and the Time tree has 4. That is enough to matter and short enough that the late unlock still reads as
the story event it is. Rule kept from the roadmap: story content never requires an optional Art.

## 7. Progression and pacing

**Level bands [A 2026-12-06, G5: draft targets for the engineer to balance against].** Each lead keeps their own XP. Optional
fights add roughly one level per act over the main path; side quests and grinding together can reach 20 by the end (2026-12-26).

| End of | Evan | Alex | Sophetia | Notes |
|---|---|---|---|---|
| Act I | 3 | 3 | 2 | Act I is the tutorial; Sophetia gets one short segment. |
| Act II Part 1 | 6 | 6 | 5 | |
| Act II Part 2 | 10 | 10 | 10 | [A 2026-12-26; was 9.] Tiered: all three finish hub N before anyone enters hub N+1. Draft floors at the start of hubs 1–5: 6, 7, 8, 8, 9 (Sophetia 5, 6, 7, 8, 9). |
| Act III | 13 | 13 | 13 | [A 2026-12-26, "like 13"; was 12, 12, 11.] Honeyed Ham and the Rainoc duel are the act's tests. |
| Act IV | 14–15 | 14–15 | 14–15 | [P] Interpolated between the author's 13 and 16. Alex has one stretch in Act IV; catch-up rule needed (G6). |
| Act V | 16 | 16 | — | [A 2026-12-26, "like 16"; was 18–20 and 15–16.] Sophetia isn't a lead in Act V; the Sophetia vs Case segment (D19) is optional. |

**Main path and cap [A 2026-12-26]:** the numbers from Act II on are what the main path gives. Side quests and grinding can take a lead to the cap of
20 by the end. [P] What follows from it: XP awards leave room above the main path, ordinary enemies that come back stay worth fighting, and
no required fight assumes more than the main-path level.

**Catch-up [A 2026-12-06, G6]:** when a lead returns after a long absence, grant enough XP to reach the bottom of the band for that
point, once, so a player who skipped optional content on one route isn't stuck. Never above the band.

**Economy [A items; A 2026-12-06 D2].** Two currencies: **dollars** in Haven, **crowns** in the Empire, kept in separate
wallets (the built Level 3 uses "Marks" and needs renaming; the engine has one wallet today). Merchants appear at Pomni
Park, Avinci, the second town, Fort Arres, Monte's camp, Kantsville and Mouselles. Equipment eligibility is per character [A].

**Sanity and ichor [A].** Sanity is the warlocks' resource and pressure meter; ichor restores it; withdrawal is narrative,
never a timer. Low-Sanity bands raise eldritch damage and perception intensity; Breakdown exists [A v4]. The perception
controller shows hallucinations from the shared, Evan and Alex pools by viewpoint [A 2026-11-29].

## 8. Combat and encounters

What exists [A]: three-hit combo, dash, hit-based stagger, regen out of combat, Arts on 1–6, toggles on Q, Mana for
Sophetia, Time Stop freeze clock, the reviewed 71-node roster, enemy AI state machines with tells, phases, waves and
summons, status effects and items (approved 2026-12-05/06, not yet runtime).

Design rules for Book One encounters [P unless tagged]:
1. **Factions are data** (bestiary S04 / engine E1b). Mist ignores warlocks; Imperials ally with Sophetia and fight the
   Haven fugitives; Haven machines spare Evan while he travels with Rainoc [A roadmap, locked]. A level lists its
   factions and any story override.
2. **Protect, not escort.** When a non-warlock is in danger from things that ignore the lead (Rose at the Honeyed Ham,
   patrons, Veraken), the encounter is a short protect fight with a visible threat meter and authored ally actions, never
   an AI follower that can die off-screen. (E7)
3. **Resolution types (E15):** defeat, survive (timer or event), drive off, scripted loss, restrain. Every boss names
   its type. Tulio (B02) is a *survive*; Rainoc at Kantsville a *scripted loss*; Yarth a *resolve*.
4. **Bosses teach the act.** Each boss tests something the act just taught: the Guardian tests telekinesis, Tulio tests
   precog dodging, the bandits teach Devour, the serpent tests protection and pays off Sketch, Rainoc twice tests
   precognition (first unwinnable, then solved by unpredictability), Alex tests everything.
5. **Humane enemies stay humane.** Imperial guards in Couronne are knocked out, not killed on-screen [C Ch8]; Evan
   kills no people but the scout and Rainoc, and Alex tries not to: whoever they beat is left alive [A 2026-12-30, see decisions.md]; Haven
   security is restraint-oriented [A bestiary]. The kills that matter (bandits, the deer, the scout, Rainoc, Mays) are
   authored and weighted.

Full boss roster for three leads: [campaign_map.md §Bosses](campaign_map.md#bosses).

## 9. Exploration, information and quiet play

- **Inspect and remember.** Every lead comments on things in their own voice (Evan on form and beauty, Alex on how it
  works, Sophetia on what it means). Inspection lines are the main carrier of environmental storytelling.
- **Ways of knowing** [A roadmap]: Alex has Yarth's scouting and mind-sensing; Evan has Rainoc, memory reading and the
  sketchbook; Sophetia has scrying and Arcane. Each reveals optional rooms, items and lines on its own route.
- **Sketchbook [A 2026-12-06, G7].** Evan's sketches persist as a collectible journal: the drawing interaction in Pomni Park and
  the maintenance room, shadow drawings in the ship cell and at camp, the skatepark picture (Ch16). It doubles as the
  game's codex for Evan's route and pays off the character's central object without granting the Book Two sketchpad
  gift early.
- **Downtime actions.** Every hub offers one ordinary activity: draw (Evan), skate or tinker (Alex), read or teach light
  (Sophetia), plus companion conversations that refresh at each hub.
- **Optional content.** Game-original quests are welcome where they deepen a place (Pomni Park's set is the model).
  They must not explain the Project, the Mist, the Gate or Ellis.

## 10. Presentation

- **Cinematics** are data (`design/rules/cinematics.md`). The game uses three registers: full cutscenes (skippable,
  story state set either way, [A] Steamworks rule), in-engine scripted scenes with movement, and dialogue scenes with
  portraits.
- **Telepathy, phone, voicemail, text and the Beyond's voices** each get one consistent on-screen style (E5, E10). The
  Beyond voice style also renders the Gate chorus [P] (Valeport is cut, D5, so the chorus has no earlier text to echo).
- **Camera reveals** for the big vistas: Haven above the clouds, the coast (Ch6), Couronne in the Mist, Kantsville, the
  City of Shadows, the Mist from Haven's edge.
- **Audio** (E20) is the biggest missing system. Phones, the Mist's song and the Gate chorus depend on it. Start a
  prototype bus in M1.
- **Art standard** [A]: illustrated cast at 4× density, 112 logical cell, approved Evan sheet as the benchmark; ichor
  always red; Sophetia's effects white; Evan graphite; Alex black and red.

## 11. Production plan

The milestones in `design/adaptation/production_roadmap.md` (M0–M8) stand. This document adds three things:
1. **M0 now has a single decision sheet:** [decisions.md](decisions.md). Twelve decisions block Act I; the rest can wait
   for their act.
2. **Act I is designed to brief level** in [briefs/](briefs/). With the M0 answers, M1 can start on the maintenance room
   and the Skyway Bar while art for Fang's Point is produced.
3. **Act II's three-route design is complete enough to brief** once the author answers the route questions in
   [act2_three_routes.md](act2_three_routes.md).

Recommended next production steps, in order:
1. ~~Author answers [decisions.md](decisions.md) §A (Act I blockers).~~ Done 2026-12-06.
2. Sync `content/campaigns/book_one.campaign.json` with the built level chain (it lists three of eleven levels).
3. ~~Apply the grant schedule (§6) to `content/characters/*.char.json` once G1 is approved.~~ Done 2026-12-06 (telepathy
   flags and the pull compass still need engine support).
4. Track every unit through the [production register](production/README.md): brief, register, build, test. Run
   `python tools/production_report.py` after each change to it.
5. Build the maintenance room (brief ready), then the Skyway Bar, then Fang's Point (needs bestiary S01 sprite renderer
   and S04 allegiance first).
6. In parallel, M2 systems against test rooms: E4/E3 (time stop is built; precog ghosts are not), E7 ally actions, E1b.
