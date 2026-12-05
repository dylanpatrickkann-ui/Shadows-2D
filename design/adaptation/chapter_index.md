# Chapter index — manuscript → game

Manuscript: *City of Shadows*, "Publish Cut 2", 214 PDF pages. Page numbers are the PDF's printed numbers. Acts follow the approved five-act architecture (`design/general_design_notes.md`, 2026-12-02). Level ids in `code` exist in the repo. *Italic* names are **[P] working labels only**: not registered ids; create real ids with `tools/new.py` when approved.

| Ch | Title | PDF pp. | POV(s) | Act | Existing levels [A] | Missing / proposed [P] | Plan |
|---|---|---|---|---|---|---|---|
| 1 | The View from Above | 2–9 | Evan | I | `prologue_party` (Alex POV, roof), `level1_errand`, `level2_breakfast` | *steamworks_afternoon* (the Steamworks balcony scene) | [act1](chapters/act1_haven.md#ch1) |
| 2 | The Study | 10–16 | Rose; Evan; Alex; Evan | I | `interlude_01_blue_rose` (moved after L5), `level3_arkham_park`, `level4_sneaking_out`, `level5_the_study` | — | [act1](chapters/act1_haven.md#ch2) |
| 3 | Awakening | 17–21 | Gretta; Rose; Evan | I | `level6_infiltration`, `hospital_awakening` | *valeport_outriders* (cinematic) | [act1](chapters/act1_haven.md#ch3) |
| 4 | Flight | 22–29 | Evan/Alex; Emera; Alex | I | `emera_drone_bay` | *maintenance_room*, *skyway_bar* | [act1](chapters/act1_haven.md#ch4) |
| 5 | The Fall | 30–36 | Emera; Evan; Emera; Alex; Evan | I | — | *emera_search* (cutscene), *fangs_point_finale* (boss → Xeras split → Sophetia/Evan descent → lower dock → Alex/Rose/Sadem upper corridor → drives fail) | [act1](chapters/act1_haven.md#ch5) |
| 6 | Below | 37–43 | Evan; Alex; Evan | II | — | *blue_rose_fall*, *tulio_ship_arrival*, *xeras_debrief* | [act2](chapters/act2_empire.md#ch6) |
| 7 | The Crow | 44–51 | Gretta; Alex; Rose; Evan | II | — | *alex_cell_yarth*, *huxley_rescue*, *tulio_ship_escape* | [act2](chapters/act2_empire.md#ch7) |
| 8 | The Kid | 52–63 | Alex; Mays; Sophetia; Evan | II | — | *avinci_arrival*, *couronne_streets* | [act2](chapters/act2_empire.md#ch8) |
| 9 | Old Wounds | 64–69 | Sophetia; Mays; Alex | II | — | *couronne_ritual* (cinematic [A]), *avinci_inn* | [act2](chapters/act2_empire.md#ch9) |
| 10 | Those from Beyond | 70–79 | Evan; Gretta | II | — | *couronne_mist_escape* (Evan), *couronne_overrun* (Gretta/Tulio, supporting) | [act2](chapters/act2_empire.md#ch10) |
| 11 | Warlock | 80–89 | Alex; Evan | II | — | *alex_road_bandits*, *forest_patrol_rainoc_camp* | [act2](chapters/act2_empire.md#ch11) |
| 12 | Refuge | 90–94 | Alex; Yarth; Case | II | — | *second_town_inn*; squad interlude | [act2](chapters/act2_empire.md#ch12) |
| 13 | Panorama | 95–105 | Evan; Sophetia; Evan | II | — | *rainoc_training*, *monte_camp* | [act2](chapters/act2_empire.md#ch13) |
| 14 | Desire and Duty | 106–114 | Alex; Evan | II | — | *alex_villages_pull*, *bog_watch* | [act2](chapters/act2_empire.md#ch14) |
| 15 | Invitation | 115–121 | Mays; Yarth; Sophetia | III | — | *kantsville_arrival* (three routes converge on the town) | [act3](chapters/act3_kantsville.md#ch15) |
| 16 | Fast Fingers | 122–129 | Alex; Evan | III | — | *kantsville_medicine*, *camp_before_ritual* | [act3](chapters/act3_kantsville.md#ch16) |
| 17 | The Hungering Fog | 130–139 | Tulio; Mays; Evan; Alex | III | — | *kantsville_ritual* (cinematic and playable sabotage), *desertion* | [act3](chapters/act3_kantsville.md#ch17) |
| 18 | Clouded | 140–149 | Evan; Yarth; Evan | III | — | *kantsville_outskirts_serpent*, *kantsville_breach*, Rainoc duel (scripted loss [A]) | [act3](chapters/act3_kantsville.md#ch18) |
| 19 | Reunion | 150–160 | Alex; Rainoc; Sophetia | III | — | *honeyed_ham*, *kantsville_escape* | [act3](chapters/act3_kantsville.md#ch19) |
| 20 | Visions | 161–166 | Evan; Alex | IV | — | *campfire* (cinematic/dialogue) | [act4](chapters/act4_pursuit.md#ch20) |
| 21 | To Pierce the Fog | 167–172 | Emera | IV | — | *mouselles* | [act4](chapters/act4_pursuit.md#ch21) |
| 22 | The Land of Mist and Memory | 173–181 | Evan; Case; Evan | IV | — | *mist_crossing*, *gate_bunker_entry* | [act4](chapters/act4_pursuit.md#ch22) |
| 23 | City of Shadows | 182–187 | Emera; Evan | V | — | *bunker_labs* (supporting cutscene/vignette), *city_of_shadows_descent* | [act5](chapters/act5_gate.md#ch23) |
| 24 | No Regrets | 188–194 | Alex; Evan | V | — | *alex_skates_to_gate*, Rainoc finale | [act5](chapters/act5_gate.md#ch24) |
| 25 | Crow of Murders | 195–203 | Emera; Mays; Evan | V | — | *journal* (supporting cutscene), *gate_dais* | [act5](chapters/act5_gate.md#ch25) |
| 26 | The End of the World as We Know It | 204–214 | Alex; Evan | V | — | Evan vs Alex, Yarth, Gate opening, *haven_epilogue* | [act5](chapters/act5_gate.md#ch26) |

## Order changes already approved [A]
- The Ch1 balcony becomes `prologue_party` from **Alex's** point of view, on the roof (`prologue_party/brief.md`).
- Rose's Ch2 burner call (`interlude_01_blue_rose`) plays **after** Level 5's "Sleep", not at the start of Ch2.
- An opening cinematic (Elysium history, the Project, an Alex/Evan morning vignette) precedes the prologue (`design/general_design_notes.md`, 2026-11-30).
- Act II follows a two-part interleaved structure with game-original gates (roadmap 2026-11-28). It is **partly superseded** by the 2026-12-02 three-lead model; see [fidelity.md](fidelity.md#decisions-needed).
