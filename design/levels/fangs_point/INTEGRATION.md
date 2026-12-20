# Fang's Point: level blocking, wrench beat and recovered art (2026-12-20)

**Draft, not shipping.** Units 1.16 to 1.21 of `design/gdd/briefs/fangs_point.md`, level `test_fangs_point`. Play: test menu → "Fang's Point blocking: …" (whole
level, or start at the Guardian, the descent, the wrench or the window).
Preview: `level_blocking.webp`.

## Author decisions (2026-12-20)
- **Emera:** teal jacket and backpack are canonical. The six throw poses are being redrawn; the red-jacket ones stay as stand-ins. Choreography and Director values are unchanged.
- **Sophetia:** the 2026-12-19 master is definitive; every older sprite of her is a temporary stand-in. **Evan:** the railing sequence is being redrawn in his approved outfit.
- **Blue Rose:** basis is the open-deck schooner, not the liner or the blimp. A definitive master is coming: 30-40 ft, open cargo deck, rear deckhouse, blue rose insignia, six
  independently switchable Aether-drives. The hull at the berth is a placeholder; deck and drive pieces stay in their staged kits.
- **Proposed plates, under review (not approved):** Guardian arena `steampunk_art_deco_checkpoint_concourse`, connecting concourse `steampunk_art_deco_skyport_concourse`, Skyway Bar
  `skyway_bar_at_fangs_point`. The dressed sunset bar is a visual reference. The other plates stay library candidates.

## Waiting for the author
1. Approve or reject the three proposed plates, and the three this pass also uses: `fangs_point_industrial_corridor`, `steampunk_hangar_over_a_cloudlit_dawn`,
   `steampunk_observation_corridor_at_dawn`.
2. Approve the pieces in `fangs_point_blocking` (41: service door, workbench, cargo, collapse, dust, gunship, placeholder hull).
3. **Window height:** the brief says about twenty feet above the dock. The hangar plate paints it at about ten (sill 52 px against a 45 px Evan). Accept ten, or have the plate extended upward.
4. **Dock entrance:** the wrench choreography is kept number for number, so the dock plate is cropped 90 px at the left and its painted door sits just off screen. To show the door bursting open,
   the whole beat has to shift right as a block.

## One spatial frame
World x in room px; the lower dock is 0. `FP_WORLD` in the engine, checked by the probe.

| Room | Left edge | Lines up with |
|---|---|---|
| `fp_skyport` | -1247 | its right edge is the checkpoint's left edge |
| `fp_checkpoint` | -678 | the collapse (room x 402) is over Sophetia's landing (room x 138) |
| `fp_observation` | -108 | its window centre (261) is over the dock's painted window (153) |
| `fp_service_corridor` | -417 | its door (385) is the dock's entrance (-32) |
| `fp_lower_dock` | 0 | bench 84, grip 234-278, berth 370 onward |

## What plays
| Unit | Lead | Playable now | Left out |
|---|---|---|---|
| 1.16 | Evan | concourse walk; the registered Guardian in the checkpoint, unchanged | weak point and TK cargo, shutter drop, companions |
| 1.17 | Evan | `cine_fp_split`: ceiling, dust, rubble | Xeras, shadow tide, ring beam, the cut floor, all dialogue |
| 1.18 | Sophetia | walk to the door; `cine_fp_doorknob` | Evan following, hazard bands, the one required ward |
| 1.19 | Emera | `cine_fp_wrench_throw`, the one wrench cinematic, untouched | ring threat, surrender, gangplank |
| 1.20 | Alex | run to the window; `cine_fp_window` (framing) | Rose, Sadem, the soldiers, the strike, the restraint |
| 1.21 | none | `cine_fp_airship`: the gunship arrives | drive failures, the fall |

## Where to edit
Studio (`python tools/room_editor/server.py`) → Director → `cine_fp_wrench_throw`
(`content/levels/test_fangs_point/cinematics/cine_fp_wrench_throw.cinematic.json`); level `test_fangs_point`, room `fp_lower_dock`, trigger `fp_wrench`. The other four: `cine_fp_split`, `cine_fp_doorknob` (sync `cut`), `cine_fp_window`, `cine_fp_airship`.

| | |
|---|---|
| Wrist-grab contact, next two steps | `grab_contact`; `soph_drag_1`, `soph_drag_2`, `evan_drag_1`, `evan_drag_2` |
| Throw poses | `emera_ready`, `emera_aim`, `emera_raise`, `emera_release`, `emera_follow`, `emera_recover`: one clip each |
| Wrench | `wrench_in_hand` (hides the prop while it is drawn in her hand), `wrench_flight` (`from`, target, `t`, `arc`, `spin`), `wrench_drop` |
| Sync points | `ready` (on her mark), `release` (hand opens, wrench leaves), `contact` (the flight has arrived) |
| Contact | `soph_hit`, `evan_free`, `sparks_hit`, `cam_contact` hang off `contact`. Change the flight's `t` and `dur` and they follow |
| Framing | `cam_wide`, `cam_grip`, `cam_emera`, `cam_flight`, `cam_contact`, `shake_hit`, `cam_back` |
| After the beat | NPCs `fp_sophetia_after`, `fp_evan_after`, prop `wrench_floor` in the level |

Keep `wrench_in_hand` with `emera_ready`. After editing: `python tools/build_prototype.py`.

## Recovered art: 46 of 46 files match the inventory hashes
| Where | Files |
|---|---|
| `art/source/2026-12-19_sophetia_hd_design_master_v1.png` | the approved design master (SHA-256 `7b22f6a0…b59b9bb`) |
| `art/source/fangs_point_recovered_2026_12_19/` | 32 candidates, `PROVENANCE.json`, `art_package.json` with the reviewed cuts |
| `art/reference/fangs_point_recovered_2026_12_19/` | 13 references: 9 painted stills, 3 layouts, the older mage board |
| `recovered_handoff/` | the handoff's README, inventory and original manifest |

The handoff's manifest was rejected by the importer (per-file `approval` must be a string); the filed `art_package.json` carries the same statuses in the
accepted form.

**Connected to the runtime, draft test level only:** `emera_throw_cast` (6 poses), five plates read from `art/source/`, and `fangs_point_blocking` (slot 62): 41 candidate pieces cut with the
staged rectangles. It is not a promotion: it is retired when the staged kits are approved, and the probe fails if another level uses it.

**Staged, not registered:** 12 kits, 324 pieces. Contact sheets in `staged_kits/`. Rebuild with
`./shadows art import art/source/fangs_point_recovered_2026_12_19`. The importer refuses to promote them until each file is marked approved; engine slots (`im`) are
assigned then. Sizes are provisional against Evan at 68.

| Kit | Pieces | Decoded | Contents |
|---|---|---|---|
| `skyway_bar_kit` | 56 | 11.8 MB | counters, booths, tables, back bar, glasses in five fill states |
| `fangs_point_kit` | 33 | 18.6 MB | scanner arch, shutter open/closed, **service door intact, knob cut, open, blasted**, workbench, gangplank, dock props |
| `fangs_point_collapse_kit` | 36 | 7.3 MB | ceiling, beams, rubble, cut floor |
| `blue_rose_liner_kit` / `blue_rose_schooner_kit` | 10 / 2 | 8.8 / 5.1 MB | designs A and B |
| `blue_rose_deck_kit` | 33 | 6.5 MB | deck, deckhouse, cargo, broken deck |
| `haven_gunship_kit` | 7 | 7.2 MB | military airship, two turret types |
| `aether_drive_kit` | 23 | 8.5 MB | drive running, arcing, failing, dead; repair unit in five states |
| `fangs_point_fx` | 42 | 13.9 MB | dust, debris, impact, splash, waves |
| `shadow_eruption_fx` | 36 | 14.2 MB | eruption, lunge, recoil, spear, hook, claw marks |
| `sophetia_light_fx` | 20 | 8.1 MB | ring, bolts, ward |
| `dawn_clouds_kit` | 26 | 7.0 MB | clouds and mist |

**Duplicates.** Skipped because the same thing is registered at high density: the adjustable wrenches (`emera_wrench_*`), gears, bearing and wire coil (`eng_*`), and
the drive boards' arcs, sparks and smoke (`vfx_electric_*`, `vfx_smoke_*`, `stw_fx_welding_sparks_*`).
Pliers and screwdriver were also left out; `interior_kit` has low-density ones. Pieces that repeat an old density-1 frame (dock
crates, rail, clamp, beacon, ship views) carry `overlaps: <registered id>`: possible upgrades of that id, never a second registration.

**Plates** (12, filed whole, not sliced):

| Plate | Door in source px | Source px per logical px (door = 90) | Use |
|---|---|---|---|
| `fangs_point_industrial_corridor` | 290 | 3.2 | Sophetia's descent |
| `steampunk_observation_corridor_at_dawn` | 270 | 3.0 | Alex's corridor; its window looks down into the hangar below |
| `steampunk_hangar_over_a_cloudlit_dawn` | 210 | 2.3 | lower dock |
| `steampunk_art_deco_checkpoint_concourse` and four variants | 240 | 2.7 | Guardian concourse |
| `skyway_bar_at_fangs_point`, `the_skyway_bar_at_sunset` | none | not measured | Skyway Bar |
| `dawn_above_the_cloud_ocean`, `dawn_over_the_rugged_coast` | none | backdrop | the fall |

The corridor, observation corridor and hangar share doors, lamps and dawn light, so they fit the brief's one-layout rule.

## Still missing
| Beat | Needed |
|---|---|
| Grab and drag | `sophetia_wrist_grab_contact`, `sophetia_drag_step0-7`, `evan_wrist_held`, `evan_dragged0-7` |
| Contact | `sophetia_grip_break0-1`, `evan_grip_break0-1` |
| Sophetia | production locomotion, casting and portraits in the December 19 design |
| Hostage | Sophetia's ring threat, Emera restrained, Evan's surrender |
| Emera | the throw in her approved outfit, being redrawn |
| Finale | boarding and falling poses; Evan's railing sequence in his approved outfit (the recovered one has a dark coat, red scarf and gloves) |
| Blue Rose | the schooner master, undamaged, with six separately switchable drives; tilt and inverted states |
| Split | Xeras casting and the shadow tide; the ring beam; the party reacting; a top view of the cut floor |
| Doorknob | `evan_knob_grab`, `evan_knob_recoil`, `sophetia_ring_aim` |
| Window | Alex at the glass, the strike, pulling the shadows back, collapse; Rose hit; Sadem and the soldiers |
| Plates | a foreground crane layer for the hangar (the gunship passes in front of the painted crane) |

**Found in this handoff:** the throw, the service door in four states, workbench, gangplank, lower-dock and corridor plates, drive states, military airship, collapse and splash effects, the Sophetia
master.

## Alignment, matte, palette, scale
- Throw: feet on one line, no clipping, no halo. Height 62 in a wide stance against her standing 64. Packed at density 6 for the zoom-3 shots.
- The wrench drawn in her hand is plain steel; the registered one has a brown wrapped handle. A props-only lamp keeps it readable in flight.
- Sophetia's 15 blocking frames stay off palette (cloak around #4A3035 against #362D35).
- Evan's railing board has magenta baked into the boots (worst in pose 4). Not cut.
- Dust and glass had magenta removed and now read slightly cooler. Ocean foam keeps a lavender tint.
- The softest mist wisps get hard edges on dark skies: the board is on white. They need a transparent export.
- Effects and the deck kit have about 2 source px per logical px at the provisional sizes; the benchmark is 4. The plates have 2.3–3.2. Expect softness at zoom 3.
- The gunship at canon length (100 ft) has 1.8 source px per logical px: backdrop use only.

## Engine
- `prop_move` runs in cinematics, takes an optional `from` start point, and is undone on end, skip and abort.
- A scaled prop scales around its current position while it moves.
- `evan_companion`: Evan as an NPC from his own sheet.
- `lead` effect: a story cut hands control to another character.
- `painted.x`: offsets a room plate. `sophetia_standin`: Sophetia as the controlled lead from her NPC cast.

**Limits**
- No follower: Evan waits at the service door.
- A cinematic plays in one room, so Alex's view down is the painted window, not a live shot of the dock.
- Plates are one flat image: nothing passes behind their railings, cranes or window frames.
- No sound backend.
- Plates have 2.3-3.1 source px per logical px; the frame shows 4 to 6.4. Soft in close shots.
- The two corridors use zoom 2.35 and 2.3 to fill the frame (validator warning; the plates are filtered, so no shimmer was seen).
- Guardian numbers are DRAFT. A simple scripted player at level 1 beat it in 25 s without dying.

## Memory
One blocking kit 24.5 MB, one plate 6.3 MB per room. Level art loaded while walking through: 43-90 MB, plus Emera's sheet (51 MB), `sophetia_cast` (12 MB) and `emera_throw_cast` (7.7 MB). Nothing is added at
boot. All staged kits together would be 117 MB.

## Checks
Probe `tests/regression/fangs_point.js`: the wrench beat, the whole level played and skipped, the spatial frame, candidate art confined to this level. Lighting, positions and timing are DRAFT.
