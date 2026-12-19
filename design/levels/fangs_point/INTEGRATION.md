# Fang's Point: the wrench beat, blocking pass (2026-12-19)

**Status: draft, not shipping.** Unit 1.19 of `design/gdd/briefs/fangs_point.md`. Test menu → "Fang's Point: wrench beat, blocking (Emera)".
Every key pose of this beat is a stand-in. Preview: `wrench_beat_blocking.webp`.

## Where to edit
Studio (`python tools/room_editor/server.py`) → Director → `cine_fp_wrench_throw`, or the file itself.

| | |
|---|---|
| Cinematic | `content/levels/test_fangs_point/cinematics/cine_fp_wrench_throw.cinematic.json` |
| Level / room / engine key | `test_fangs_point` / `fp_lower_dock` / `fptest` |
| Trigger | `fp_wrench` (interact, once) in `test_fangs_point.level.json` |
| Wrist-grab contact | clip `grab_contact` |
| The next two steps | `soph_drag_1`, `soph_drag_2` with `evan_drag_1`, `evan_drag_2` |
| Throw | `emera_windup`, `wrench_to_hand`, `emera_release`, `wrench_flight` (time, arc, spin) |
| Contact | `soph_hit`, `evan_free`, `sparks_hit`, `wrench_drop`, `cam_contact` share one start time: the end of `wrench_flight`. Move them together |
| Framing | camera track: `cam_wide`, `cam_grip`, `cam_emera`, `cam_flight`, `cam_contact`, `shake_hit`, `cam_back` |
| Pose frames and speed | `poses` |
| After the beat | NPCs `fp_sophetia_after`, `fp_evan_after` and prop `wrench_floor` in the level: keep them where the last clips end |

After editing: `python tools/build_prototype.py`.

## Art inventory (main e6052666 and the open PRs)
**Already on main, reused:** Evan (`evan`, `evan_attacks`), wrench (`haven_engineering_kit`, 6 views), dock kit and Blue Rose
(`haven_dock_kit`), workbench (`machine_room_kit`), dockworkers. Also there for later beats: Guardian (`guardian_hd`), Xeras, Sadem,
`haven_mech_soldier_cast`, Rose, Alex.

**Approved, connected here:**
- Emera's illustrated sheet (approved 2026-12-03, on main but never loaded). Opt-in per room with `hero_sprite: "emera_illustrated"`;
  the atlas is referenced where it already is. The default Emera and the drone bay are unchanged.
- Sophetia, 15 of PR #25's 126 actor frames: idle 4, walk 8, reach, hurt 2. Three source boards byte-identical; packed cells are
  pixel-identical to the donor's. Cast `sophetia_cast`, no kit slot (PR #25's 25–27 belong to the Wilderness kits on main).

**Not approved for final use:** those 15 Sophetia frames. Her cloth is too red for the 2026-12-19 guide (dark cloth around #4A3035 against
a cloak base of #362D35), so they are blocking only.

**Missing.** No Fang's Point or airship-drop sheet is on main, on any branch or in an open PR. Names are proposed ids for the request:

| Beat | Needed |
|---|---|
| Reference | Approved Sophetia full-body PNG, 1024×1536, SHA-256 `7b22f6a0…b59b9bb` (named in `sophetia_visual_reference.md`, file not in the repo) |
| Grab | `sophetia_wrist_grab_contact`, `evan_wrist_held` |
| Two steps | `sophetia_drag_step0-7`, `evan_dragged0-7` |
| Throw | `emera_throw0-3` (wind-up ×2, release, follow-through) |
| Contact | `sophetia_grip_break0-1`, `evan_grip_break0-1` |
| Hostage, left out | Sophetia ring threat, Emera restrained, Evan surrender |
| Airship drop, left out | military airship with two turrets, Blue Rose damaged-drive and tilt states, boarding and fall poses |
| Set | lower-dock plate, service door intact and blasted |

## Not on main
There is no Fang's Point level, so there was no existing throw trigger, Sophetia descent or Alex run to keep. The trigger here is an
ordinary room interaction. The Guardian exists only in the boss arena and is unchanged. The descent (1.18) and Alex's run (1.20) are
still briefs and were not invented here.

## Engine changes
- `prop_move` (already a script step) also runs in cinematics; the prop goes back to its place on end, skip and abort.
- Fix: a scaled prop now scales around its current position while it moves. No earlier moving prop was scaled.
- `evan_companion`: Evan as an NPC, drawn from his hero sheet.

## Memory
Level only: `sophetia_cast` 12 MB decoded, illustrated Emera 51 MB (3584 px atlas). Nothing is added at boot.

## Checks
Probe `tests/regression/fangs_point.js`. Lighting, positions and timing are DRAFT.
