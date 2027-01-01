# Brief — Fang's Point (Act I finale)

**Status: [P] brief, 2026-12-06; updated for author decisions G3, D7, D8, B-D02, B-D08 (2026-12-06).** Units 1.15–1.21 in the [campaign map](../campaign_map.md). Chapter 5 [C], pp. 30–36.
Scene design: `design/levels/haven_escape_scene_and_asset_plan.md` §5–11 and the roadmap's "Haven finale — locked
sequence" [A]. Canon digest: `design/adaptation/chapters/act1_haven.md` §5. Enemy designs: bestiary (Guardian;
mechanical soldiers). Working id: *fangs_point* (one level file, one shared layout, several leads).

## 1. Canon anchor, entry and exit state
- Entry: from the Skyway Bar. Evan, Alex, Rose and Sophetia walk toward the Blue Rose.
- Exit: the Blue Rose falls with Evan, Emera and Sophetia aboard; Alex is in custody; Rose is down. Act I end card.
- Flags [P]: `fp_guardian_down`, `fp_split`, `power_telepathy_send_alex` [G1], `fp_alex_restrained`, `act1_complete`.

## 2. Shared layout [A escape plan: "one coherent Fang's Point layout"]
```
 upper level:   [bar exit]──[concourse / checkpoint: GUARDIAN]──[Xeras collapse]──[upper corridor + window]
                                                     │ floor cut                         │ window looks down
 lower level:                         [machine room]──[service corridor]──[lower dock: Blue Rose, workbench, open edge]
```
The upper window, the hostage position on the lower dock and the ship are fixed references; every perspective sees the
same places [A]. Overlapping events replay selectively, never twice in full (E16).

## 3. Sequence

| Unit | Lead | Type | Beats | Player |
|---|---|---|---|---|
| 1.15 *emera_search* | Emera | C | Montage of stills (Alex's house, the bars, Rico's Plaza, the museum) over the voicemail; Chuck searching; Fang's Point | None [A] |
| 1.16 Concourse | **Evan** | B | The walk; the checkpoint shutter drops; **B01 Guardian** | Combat. See §4. |
| 1.17 Xeras and the split | — | C | Keep-lines: "Sophetia." / "Xeras." / "I would prefer to take you alive."; Evan pushes Alex behind him; ceiling tide; "Alex, save yourself!… NOW!"; **"I'll find you, man!" as mind-voice** (first telepathy, E5); "you've mutilated this man." / "Improved."; the ring beam cuts the floor | None. **No precog flash** (D7). |
| 1.18 Descent | **Sophetia** | L | Machine-room landing; drag Evan toward the docks; the doorknob ("Don't do that again."); pursuers above | First Sophetia control. See §5. |
| 1.19 Lower dock | Emera | V | The door bursts; **the wrench** breaks Sophetia's grip; the ring at Emera's ear; Evan surrenders; the gangplank over the drop; Xeras: "Your captain won't be arriving anytime soon."; they see Alex at the window | One contextual action (throw), then cinematic [G2] |
| 1.20 Upper corridor | **Alex** | L | Run to the window; Rose points out the Blue Rose; Sadem and eight mechanical soldiers; Rose fires, a soldier intercepts; "C-49… Mr. Conant"; Rose and Sadem argue; Emera threatened below → **involuntary strike** on Rose; "Maim. Consume. Devour—No!"; the restraint; "Excellent work, C-49." | Playable run to the window, then cutscene [A G3]. See §6. |
| 1.21 The fall | — | C | Evan won't risk Emera; the military airship (two turrets, a dozen soldiers); "You sadden me, Xeras. Truly."; four of six drives die | None. End card cuts into the fall [A]. |

## 4. B01 Guardian (Evan)
- **Arena:** widened checkpoint with a shutter behind the party, scanner arch, 4–6 cargo props tagged `telekinesis`
  that respawn on their racks. The checkpoint identifies Subjects C-49 and B-52, closes off escape and orders a return to the hospital. The boys refuse. Rose, Alex and Sophetia now help the player autonomously (author request 2027-01-01); keep Evan the only playable lead.
- **Moves [A escape plan, bestiary Guardian]:** telegraphed arm sweep (evade, punish recovery); braced charge (evade
  for an opening); slow suppression shot (move). One phase.
- **Weak point:** a TK-thrown crate staggers it and opens the power core for a short window; hits on the open core do
  the real damage. **Winnable without TK** through basic combat on recovery windows, only slower [A].
- **Evan's kit here:** combo, dash, Shadow Strike, TK throw. No precog, no Blade (G1).
- **Support:** Godot-only encounter-local Alex shadow attacks, Rose pistol shots and Sophetia light bolts / occasional nearby protective ward. Allies avoid the boss attack lane and recover rather than acquire independent HP or KO states. Increase only the campaign spawn's HP (initial draft +35%); playtest and retune. No later power unlocks.
- **Resolution:** defeat → shutdown animation → brief recovery → straight into 1.17.
- Needs: bestiary S01 (sprite renderer for AI enemies), weak-point state, regenerated Guardian art at native size
  (B-D08).

## 5. Sophetia's descent (first control) [A D8: the doorknob moment, no fights]
- Machine room → service corridor → lower-dock door. Evan follows on a short leash (follower, E7); he can't fight and
  isn't targeted. **No combat in this segment.**
- **Pressure:** Xeras's shadows press through the ceiling grates as moving hazard bands; alarms and closing shutters set
  the pace. Sophetia's join grants are live [A] and taught on the environment: Light Bolt clears a jammed vent grille, a
  ward holds back falling debris at the collapse (the one required use), Arcane reads a sealed service door. Mana HUD
  appears.
- **The doorknob [C]:** at one door Evan grabs the knob; a ring-beam prompt severs it; "Don't do that again." Not an
  alternate escape [A].

## 6. Alex's corridor [A G3: the restraint is a cutscene]
- Playable: Alex runs from the collapse to the window with Rose; movement and talk only, no attack input. Sadem and his
  soldiers are story actors.
- At the window the cutscene takes over: Rose and Sadem argue; Emera is threatened below; the shadows strike Rose; the
  whisper text stacks ("Maim. Consume. Devour—") and cuts on "No!" as Alex pulls them back and collapses; "Excellent
  work, C-49." Sets `fp_alex_restrained` whether watched or skipped.
- Rose's fate stays uncertain to Alex (canon).

## 7. Factions
Haven security (the Guardian; mechanical soldiers in cutscenes) is hostile to all four fugitives here; it's restraint-oriented
but fights. Xeras and Sadem are untargetable story actors.

## 8. Art and assets (audit before commissioning)
Exists: `haven_dock_kit_atlas` and cast (Blue Rose interlude), `haven_mech_soldier_cast_atlas` (corridor soldiers),
Guardian source art (to regenerate), Xeras and Sadem illustrated (`xeras_sadem_handoff`), Rose and Emera illustrated.
Needed: concourse/checkpoint kit, machine-room and service corridor (reuse `machine_room_kit_atlas`), lower-dock cavern,
upper corridor with window, **Sophetia full package** (lead), the Guardian regenerated at native size [A B-D08],
`haven_mech_soldier` registered in the bestiary [A B-D02],
military airship backdrop, Blue Rose tilt states, ceiling-collapse and floor-cut set (E18), telepathy mind-voice style
(E5), ring-beam and light VFX (E13).

## 9. Acceptance tests
- The Guardian can be beaten with TK never used and with Sanity at the band the Skyway Bar leaves.
- No precognition and no Blade form are available to Evan anywhere in this level.
- Each perspective preserves the others' positions; the window and the hostage spot line up from both levels.
- Sophetia's descent contains no combat; the one required ward is recoverable if missed.
- The corridor cutscene sets `fp_alex_restrained` whether watched or skipped.
- Act I end state matches the campaign map exit row; save/load at each checkpoint (concourse, descent, corridor)
  resumes in the right perspective.
