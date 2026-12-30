# Book One campaign map

> **Partly superseded 2026-12-07.** Act I and Act II Part 1 (units 1.0–2.17) are current. Act II Part 2 (2.18–2.33) and
> the Act III–V tables predate the approved [five hubs per lead](mardenne_hub_outline.md) and the
> [Kantsville](kantsville_act3_outline.md), [Pursuit](pursuit_act4_outline.md) and [Gate](gate_act5_outline.md)
> outlines, which win where they differ. The whole book in play order, with build status, is now the
> [production register](production/units.csv); [production/README.md](production/README.md) maps each old row here to
> its new unit.

**Status: [P] v0.1 (2026-12-06).** Every scene unit of Book One in play order. Ids in `code` exist in the repo;
*italic* names are working labels (register real ids with `tools/new.py` only when the author approves a brief).
Scene detail, canon digests and keep-lines: `design/adaptation/chapters/act*.md` (linked per act). Decisions referenced
as D# (fidelity / decision log), G# (this GDD) and B-D# (bestiary): see [decisions.md](decisions.md).

**Type key:** **L** playable level · **H** hub (talk, shop, rest, optional content) · **B** boss or gate encounter ·
**C** cutscene (skippable, story state set either way) · **V** supporting-cast vignette (light control, no combat, no
XP; needs G2) · **D** dialogue scene · **I** reader-only interlude (short cinematic).

**Status key:** **Built** integrated and tested · **Partial** integrated with gaps · **Designed** scene design exists in
`design/` · **Planned** only in the adaptation plan and this map.

---

## Act I — Haven and the Project (Ch1–5) · [chapter plan](../adaptation/chapters/act1_haven.md)

Plays in one run since 2026-12-25, except 1.15. Exact status per unit: [units.csv](production/units.csv).

| # | Unit | Ch | Lead | Type | What it is for | Encounter / power | Status |
|---|---|---|---|---|---|---|---|
| 1.0 | Opening cinematic | — | — | C | Elysium's history (official story), the Project's shadow, an Alex/Evan morning | — | Designed [A 2026-11-30] |
| 1.0b | `haven_morning` | 1 | Evan | L | The playable part of the opening: home, the district, the first fight (combat tutorial) | Two street toughs; they run, nobody dies | Built 2026-12-19; toughs are placeholder figures, lines proposed |
| 1.1 | `prologue_party` | 1 | Alex | L | Movement, talk, a real party; the rooftop knee beat; "Just one more." | — | Built; add Evan's ichor vision on the roof [A D22] |
| 1.2 | `level1_errand` | 1 | Evan | L | Hungover rush across Haven; drone combat baseline | Malfunctioning inspection drones | Partial (code-drawn rooms; train breakdown and wristband beats missing) |
| 1.3 | `level2_breakfast` | 1 | Evan | D | Chuck; the plate slide | — | Built |
| 1.4 | *steamworks_afternoon* | 1 | — | C | Skyrail, station, observation hallway, balcony talk; "Sometimes I don't want to be anyone." | — | Built; five cinematics with the Chapter One dialogue staged |
| 1.5 | `level3_arkham_park` | 2 | Evan | L/H | Night district, Tim, the flyer; first shop and side quests | — | Built; Pomni Park and Ted on screen; canon dealer lines to apply [A D6] |
| 1.6 | `level4_sneaking_out` | 2 | Alex | L | Darcy, the stereo, the fire escape, the skate ride | Skate model | Partial (art; the meeting with Evan is not written) |
| 1.7 | `level5_the_study` | 2 | Evan/Alex | L | New Innsmouth, interviews, the dose, "Sleep." | Perception controller | Built |
| 1.8 | `interlude_01_blue_rose` | 2 | Rose | C | Rose and Durran; the burner phone | — | Built |
| 1.9 | `level6_infiltration` | 3 | Rose | V | Records, the manifest, stealth | Observer suspicion | Partial |
| 1.10 | ~~*valeport_outriders*~~ | 3 | — | — | **Cut** [A 2026-12-06, D5]. Gretta is introduced in Act II (2.4) | — | Cut |
| 1.11 | `hospital_awakening` | 3 | Evan | L | The dream, the IV, waking Alex, the escape with Rose | Checkpoints | Built |
| 1.12 | *maintenance_room* | 4 | Evan | L | Drawing to cope; **telekinesis tutorial**; voicemail; land sighted | Sets `awakening_evan`, `awakening_alex` | Built; author review pending; [brief](briefs/maintenance_room.md) |
| 1.13 | `emera_drone_bay` → `emera_lift_restaurant` | 4 | Emera | V | Emera's competence; the lift and farms; soup at Uncle Pai's; the voicemail | Scripted repair, then scripted scenes | Partial (author review; hands over to 1.14) |
| 1.14 | *skyway_bar* | 4 | Evan (Alex beat) | D | The Awakening explained; Sophetia arrives; Alex feels the room | — | Partial (seated poses); hands over to 1.16; [brief](briefs/skyway_bar.md) |
| 1.15 | *emera_search* | 5 | Emera | C | Montage; the voicemail at last; to Fang's Point | — | **Not built** [A]; the bar cuts to 1.16; folded into [Fang's Point brief](briefs/fangs_point.md) |
| 1.16 | *fangs_point* (concourse) | 5 | Evan | B | **B01 Guardian** (security construct): TK exposes its core | Guardian | Playable (`fangs_point`); weak point and cargo open; [brief](briefs/fangs_point.md) |
| 1.17 | *fangs_point* (split) | 5 | — | C | Xeras; the ceiling falls; "I'll find you, man!" | Sets telepathy for Alex | Built |
| 1.18 | *fangs_point* (descent) | 5 | **Sophetia** | L | Sophetia's first control: light, wards, Evan in tow; the doorknob | Pressure only, no fights [A D8] | Partial (Evan follows; hazard bands and the ward open) |
| 1.19 | *fangs_point* (lower dock) | 5 | Emera | V | The wrench | — | Built |
| 1.20 | *fangs_point* (upper corridor) | 5 | Alex | L | Run to the window; Rose vs Sadem; the strike and the restraint play as a **cutscene** [A G3] | — | Built |
| 1.21 | *fangs_point* (the fall) | 5 | — | C | Military airship; four of six drives die | — | Built |

**Act I exit:** Evan, Emera, Sophetia falling; Alex in custody; Rose unconscious. Evan and Alex: Shadow Strike, TK;
Alex: telepathy and Claw. Sophetia: join grants.

---

## Act II — Three routes through the Empire (Ch6–14) · [route design](act2_three_routes.md) · [chapter plan](../adaptation/chapters/act2_empire.md)

### Part 1 — fixed order (canon chapter order)

| # | Unit | Ch | Lead | Type | What it is for | Encounter / power | Status |
|---|---|---|---|---|---|---|---|
| 2.1 | *blue_rose_fall* | 6 | Evan | L | Hold on; the sea; Emera speaks first; first sight of the coast | Reactive hazards, no combat | Planned |
| 2.2 | *tulio_ship_arrival* | 6 | Evan | C+L | Tulio; **two-way telepathy tutorial** with Emera | `power_telepathy_evan` | Planned |
| 2.3 | *xeras_debrief* | 6 | Alex | L/D | The chamber; the **mind-sweep** finds Xeras; "Such elevation requires sacrifice." | Mind radar (E6) | Planned |
| 2.4 | *gretta_church* | 7 | Gretta | I | "The Crow has found our Heralds." | — | Planned; Gretta's first appearance (D5) |
| 2.5 | *alex_cell_yarth* | 7 | Alex | L | Hallucinations; ichor calms; draw the sigil; the crow; **shadow-step** out | `power_chronokinesis_alex` (+ Shadow Step) | Planned |
| 2.6 | *huxley_rescue* | 7 | Alex | L | Stealth between shadows; the guard released in time; the pistol; "Like a hawk." | Restrain (non-lethal) | Planned |
| 2.7 | *tulio_ship_escape* | 7 | Evan | L | Smoke painting; the bluff; **precognition** reveals hazards; cut the rope | `power_precognition_evan` (+ Blade) | Planned |
| 2.8 | *avinci_arrival* | 8 | Alex | H | Fake-hostage act; lanterns hide eye glow; the tavern | Conspicuousness (E12), Rose follower | Planned |
| 2.9 | *mays_draws* | 8 | — | I | Unnamed officer above Couronne | — | Planned |
| 2.10 | *blue_rose_wreck* | 8 | Sophetia | L | Beach investigation; Arcane reads the trap; the explosion; the split with Tulio | Arcane timed read | Planned |
| 2.11 | *couronne_streets* | 8 | Evan | L | Pilgrim cover; chase the pickpocket; telepathy catches him; guards beat Veraken | Guards (non-lethal); first combat precog | Planned |
| 2.12 | *couronne_ritual* | 9 | (Sophetia) | C | Sophetia vs Rainoc: the visual grammar of both kits | — | Planned [A cinematic] |
| 2.13 | *mays_summoning* | 9 | — | I | "And in They poured." | — | Planned |
| 2.14 | *avinci_inn* | 9 | Alex | D | Project Seven explained; Yarth: "Destined."; Evan "like a torch" | Compass seed | Planned |
| 2.15 | *veraken_shack* | 10 | Evan | L/D | The **memory dive**; the knife; the deal | Memory dive (E5b) | Planned |
| 2.16 | *couronne_mist_escape* | 10 | Evan | L/B | Mist chase; "come with us"; **B02 Tulio (survive, A D9)**; the kindred creature | Tulio | Planned |
| 2.17 | *couronne_outskirts* | 10 | Sophetia | L | Fleeing the bead-blast; meets Tulio and Gretta; spider baby (cinematic or optional elite) | Mist creatures attack her | Planned (D10) |
| 2.18 | *refugee_caravan* | — | Sophetia | H/L/B | Caravan hub; supplies; Arcane investigation of the ritual; **B09 Gareth** | Gareth + summons | Planned [A expansion] |
| 2.19 | *alex_road_bandits* | 11 | Alex | L/B | Starving road; Yarth scouts; **B10 bandits**; **Devour**; "What am I?" | `power_devour_alex` | Planned |

**Part 1 exit:** three gates cleared (B02, B09, B10). Part 2 opens.

### Part 2 — free order behind a shared barrier

| # | Unit | Ch | Lead | Type | What it is for | Encounter / power | Status |
|---|---|---|---|---|---|---|---|
| 2.20 | *forest_patrol* | 11 | Evan | L | Dream; the radio; **precog arrow dodge**; the Chainer drops Evan; Rainoc | Imperial patrol; Chain field (victim side) | Planned |
| 2.21 | *rainoc_camp* | 11–13 | Evan | H | Case, Mays (unnamed), Rainoc; the dose; mirror-labyrinth dream | Perception room (E11) | Planned |
| 2.22 | *rainoc_training* (×3 sessions) | 13 | Evan | L | Fell the tree; the theory; the **pebble drill**; the sabre | Training (no boss) | Planned |
| 2.23 | *remereux_tower* (optional) | — | Evan | L/B | Veraken's theft; the rescue; mentorship deepens | Optional B13; the stolen object is a **golden locket** [A D11] | Planned [A optional] |
| 2.24 | *camp_evening* | 13 | Evan | H | Tag with Veraken; the kiss; the shadow flower; **the chain gift** | — | Planned |
| 2.25 | *rainoc_trial* | 13 | Evan | B | **Blindfold trial** (Rainoc's "tomorrow"): Evan's Part 2 gate [P, G9] | Rainoc sparring (survive / land one touch) | Planned |
| 2.26 | *bog_watch* | 14 | Evan | L | The deer; Veraken's rebuke; first watch; **the scout** (precog confirm, then cinematic [A D12]); the vial | Trained reflex (D13) | Planned |
| 2.27 | *second_town_inn* | 12 | Alex | H | Stolen memories; "Spicy water."; **Alex gives Rose the pistol** (ally from here) | Rose ally actions (E7) | Planned |
| 2.28 | *yarth_cat* | 12 | — | I | Yarth feeds (line withheld per D14) | — | Planned |
| 2.29 | *squad_debate* | 12 | — | I | Case's drone footage; Kantsville; Mays named | — | Planned |
| 2.30 | *alex_villages_pull* | 14 | Alex | L | Fever; the temptation dialogue; **the pull** compass; "Partner?" | `power_pull_alex` | Planned |
| 2.31 | *kantsville_road* | 14 | Alex | B | **Roadwarden checkpoint** (replaces Father Emilio): Chain ward vs Alex's mobility; Rose in the carriage [P, G10] | Roadwarden + acolyte | Planned |
| 2.32 | *fort_arres* | — | Sophetia | L/B | The caravan arrives; Maginot and his advisers; preparations; **B12 Warhawk** | Warhawk, Ticks | Planned [A expansion] |
| 2.33 | *imperial_camp* | 13 | Sophetia | H | Horses and the rancher's guilt; the **scrying bowl**; the sergeant; Monte's map → Kantsville | Scrying (E14) | Planned (separate from the fort, A G11) |

**Part 2 exit:** all three finales cleared (B-T trial, B12 Warhawk, Roadwarden). Act III opens.

---

## Act III — Kantsville (Ch15–19) · [chapter plan](../adaptation/chapters/act3_kantsville.md)

| # | Unit | Ch | Lead | Type | What it is for | Encounter / power | Status |
|---|---|---|---|---|---|---|---|
| 3.1 | *mays_pitch* | 15 | Evan | D | The Gate named for the first time | — | Planned |
| 3.2 | *kantsville_arrival* | 15 | Alex | L | Shadow-step carrying Rose to Yarth's flare; the town from the alley | E8 marked step | Planned |
| 3.3 | *kantsville_sophetia* | 15, 17 | Sophetia | H | Stables, market, the huckster; later the **mercury scrying** and arrow of light | Arcane comedy beat | Planned |
| 3.4 | *kantsville_medicine* | 16 | Alex | L | No coin; the cart; **Time Stop**; coins in a frozen moment | `power_time_stop_alex` | Planned |
| 3.5 | *camp_before_ritual* | 16 | Evan | H | Emera, Case, Veraken; the skatepark drawing; the choice to desert | Sketchbook | Planned |
| 3.6 | *kantsville_ritual* | 17 | Evan | L | Twin-vision trace; **sabotage** by tracing against the flow; flight on shadow footholds | E11 | Planned |
| 3.7 | *alex_mist_pulse* | 17 | Alex | L | Panicked town; Alex meets Sophetia's party ("Maybe.") | E12 crowds | Planned |
| 3.8 | *kantsville_serpent* | 18 | Evan | B | **B07 serpent** (protect Veraken); **Sketch debuts** (sword → spear, shield); Chain flares; Emera's shot; ichor destroyed | `power_sketch_evan` | Planned |
| 3.9 | *ellis_revealed* | 18 | — | I | Yarth's transformation (no name card, D14) | — | Planned |
| 3.10 | *kantsville_breach* | 18 | Evan | L/B | Barbed wire on anchors; **B03 Rainoc, scripted loss**; the crows | E9, E15 | Planned |
| 3.11 | *honeyed_ham* | 19 | Alex → Evan | B | Tavern defence (horror ignores Alex); handoff: Evan's spear; **the reunion** | Many-limbed horror (B-D03) | Planned |
| 3.12 | *rainoc_vs_ellis* | 19 | — | C | "My son." | — | Planned |
| 3.13 | *kantsville_escape* | 19 | Evan | L | Inside the axe ward (hurts the warlocks); hounds; Veraken's Chain; the cant mark | E1 moving ward | Planned |

---

## Act IV — The pursuit (Ch20–22) · [chapter plan](../adaptation/chapters/act4_pursuit.md)

| # | Unit | Ch | Lead | Type | What it is for | Encounter / power | Status |
|---|---|---|---|---|---|---|---|
| 4.1 | *campfire* | 20 | Evan | H | Every companion's oath; Sophetia's resolve | — | Planned |
| 4.2 | *come_back_to_haven* | 20 | Evan | C | "Come back to Haven. With me." (D20) | — | Planned |
| 4.3 | *d_dad* | 20 | Alex | L/C | Walk from the fire; the voices; "D-dad?" | E10 | Planned |
| 4.4 | *emera_sensor* | 21 | Emera | V | Building the sensor | — | Planned |
| 4.5 | *i_kissed_alex* | 21 | Evan | D | Evan tells Emera | — | Planned |
| 4.6 | *mouselles* | 21 | Evan | H | Last town; horses; Alex's suspicious calm | Last Imperial merchant | Planned |
| 4.7 | *mist_crossing* | 22 | Evan | L | Inside Veraken's ward; leaving it stops the party | E1, E10 | Planned |
| 4.8 | *case_bunker* | 22 | — | I | Case opens the bunker | — | Planned |
| 4.9 | *gate_bunker_entry* | 22 | Evan | L | Turret gauntlet; Sketch shield; Alex's time-stop rescue as ally action; Case's barks | Turrets, warding engines | Planned |

---

## Act V — The City of Shadows and the Gate (Ch23–26) · [chapter plan](../adaptation/chapters/act5_gate.md)

| # | Unit | Ch | Lead | Type | What it is for | Encounter / power | Status |
|---|---|---|---|---|---|---|---|
| 5.1 | *bunker_labs* | 23 | Emera | V | The labs; the May 23rd journal entry | Document reader (E17) | Planned |
| 5.2 | *city_of_shadows_descent* | 23 | Evan | L | The descent; the city revealed; the bridge; the unavoidable fall | camera_reveal | Planned |
| 5.3 | *alex_skates_to_gate* | 24 | Alex | L | Listen / refuse loop; **the skate** to the Gate | Skate model | Planned |
| 5.4 | *evan_void* | 24 | Evan | C | Perception room; the "No!" | E11 | Planned |
| 5.5 | *rainoc_finale* | 24 | Evan | B | **B04 Rainoc**: damage only from unpredictable sources; the ricochet | E3 + E9 + E7 | Planned |
| 5.6 | *case_upper_city* (optional) | 24 | Sophetia | B | Sophetia and Gretta vs Case's turrets; Gretta lands the blow | Case | Planned [A D19, optional] |
| 5.7 | *journal* | 25 | Emera | V | The June entries; the photograph; "It was us." | E17 | Planned |
| 5.8 | *gate_dais* | 25 | Alex | L/C | Mays's barbs; time-stop finisher; Devour for the key | — | Planned |
| 5.9 | *gate_standoff* | 25 | Evan | C | Alex at the Gate; Evan steps forward | — | Planned |
| 5.10 | *evan_vs_alex* | 26 | Evan | B | **B05 Alex**: the seal race; **precog sees through the pause**; the mercy beat | Gate Alex art exists | Planned |
| 5.11 | *yarth_final* | 26 | Evan | B | **B06 Yarth**: "Wait for it."; reform windows; interrupt his stopped-time attacks on allies | — | Planned |
| 5.12 | *gate_opens* | 26 | — | C | The chorus in Valeport lettering | — | Planned |
| 5.13 | *haven_epilogue* | 26 | Evan | L | The walk through afternoon Haven; the edge; the Mist | — | Planned [A staging] |

---

<a id="bosses"></a>
## Bosses (three-lead roster)

Changes from `design/book_one_boss_tracker.md` are marked **changed**.

| Ref | Boss | Lead | Unit | Resolution | Tests | Change |
|---|---|---|---|---|---|---|
| B01 | Guardian (security construct) | Evan | 1.16 | Defeat; cargo thrown by TK exposes the core; winnable without TK | Basic combat, TK | — |
| B02 | Tulio | Evan | 2.16 | **Survive** until the creature descends; push him back, never knock him out | Precog dodge, protecting Veraken | **changed** (was "Evan defeats Tulio"; D9) |
| B09 | Gareth (Haven warlock) | Sophetia | 2.18 | Defeat / drive off; summons through the fight | Light vs shadow, protecting refugees | — |
| B10 | Bandits | Alex | 2.19 | Defeat; scripted hit; Devour triggered by humiliation and fear, no Yarth coaching | Devour | **changed** trigger [A D16] |
| B-T | Rainoc's blindfold trial | Evan | 2.25 | Survive N exchanges, or land one touch | Precog drill mastery | **new** [A 2026-12-06, G9]; replaces serpent as Evan's Part 2 gate |
| B12 | Warhawk | Sophetia | 2.32 | Drive off; it releases Ticks | Wards vs drones, beams vs flyers | — |
| B-R | Roadwarden checkpoint | Alex | 2.31 | Defeat / break through; the Chain ward denies his powers inside a zone | Mobility, skate, Rose's shots | **new** [A 2026-12-06, G10]; replaces Father Emilio (discarded) |
| B07 | Four-armed serpent | Evan | 3.8 | Protect Veraken; at 25% health Emera's shot kills it in a cutscene [A D15] | Sketch debut, shield | **changed** [A 2026-12-06]: moved to Act III where canon puts it (G9); Faith tree moot under three leads |
| B03 | Rainoc (Kantsville) | Evan | 3.10 | Scripted loss | Precog vs precog | — |
| B04 | Rainoc (the city) | Evan | 5.5 | Defeat via unpredictable sources; scripted finisher | Ricochet, ally actions | — |
| B05 | Alex | Evan | 5.10 | Mercy beat, no kill | Precog through time stop | — |
| B06 | Yarth | Evan | 5.11 | Resolve (heart skewer, not a kill) | Interrupt, protect | — |
| Optional | Spider baby (B11; cutscene only, author 2026-12-30), Remereux (B13), Sir Goff (B14), Case (5.6) | | | | | |
