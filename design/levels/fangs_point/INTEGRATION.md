# Fang's Point: wrench beat and recovered art (2026-12-19)

**Draft, not shipping.** Unit 1.19 of `design/gdd/briefs/fangs_point.md`. Play: test menu → "Fang's Point: wrench beat, blocking (Emera)".
Preview: `wrench_beat_blocking.webp`.

## Decisions for the author
1. **Emera's throw sheet shows another outfit.** Red cropped jacket, yellow goggle band, no backpack; her approved sheet
   (2026-12-03) has the teal jacket and backpack. `design/characters/emera.md` says to keep her outfit when adding poses. It is wired because you asked
   for it, so she changes clothes at the cut to her and back at the end. Approve the outfit for this scene, or have the six poses redrawn in teal.
2. **Which Blue Rose?** Three designs exist: the registered blimp (`blue_rose_side`), recovered A (long closed hull, side drives, lit
   passenger windows) and recovered B (open deck, rear deckhouse). Canon: 30–40 ft, six Aether-drives, rear deckhouse, cargo crates.
   A has the six drives in its top view but reads as a liner; B has the deck and deckhouse but shows one engine pod, and its "intact" state already has a
   broken canopy and rails.
3. **Approval of everything else.** No recorded approval was found for any of the other 31 candidates.
4. **Concourse:** five alternative plates. **Skyway Bar:** two (one clean, one dressed with foreground furniture and menu text).
5. **Sophetia blocking:** the older 12-pose mage board (reference only) is closer to the new palette than the PR #25 frames in use, but it lacks the
   spellbook, belt and chain. Not used; say if you want it for blocking.

## Where to edit
Studio (`python tools/room_editor/server.py`) → Director → `cine_fp_wrench_throw`
(`content/levels/test_fangs_point/cinematics/cine_fp_wrench_throw.cinematic.json`); level `test_fangs_point`, room `fp_lower_dock`, trigger `fp_wrench`.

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

**Connected to the runtime:** only `emera_throw_cast` (6 poses), in the draft test level.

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
| Emera | the throw in her approved outfit, unless decision 1 accepts this one |
| Finale | boarding and falling poses; Evan's railing sequence in his approved outfit (the recovered one has a dark coat, red scarf and gloves) |
| Blue Rose | one agreed design, undamaged, with six separately switchable drives; tilt and inverted states |
| Levels | 1.16–1.18, 1.20 and 1.21 are still briefs; `main` has no Fang's Point level |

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

## Memory
Test level only: `emera_throw_cast` 7.7 MB, `sophetia_cast` 12 MB, illustrated Emera 51 MB. Nothing is added at boot. All staged kits together: 117 MB; one 2172×724 plate: 6.3 MB.

## Checks
Probe `tests/regression/fangs_point.js`. Lighting, positions and timing are DRAFT.
