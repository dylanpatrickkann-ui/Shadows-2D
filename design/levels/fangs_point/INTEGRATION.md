# Fang's Point: level blocking, HD cinematic art and the Blue Rose (2026-12-20, continued 2026-12-24)

**In the campaign since 2026-12-25** as level `fangs_point` (was the draft test level `test_fangs_point`; flags `test_fp_*` are now `fp_*`, old saves are migrated). Units 1.16 to 1.21 of
`design/gdd/briefs/fangs_point.md`. It follows `skyway_bar` and ends Act I. Play: New game, or the test menu → "Fang's Point: …" (whole level, or start at one unit). Author review of the staging is still pending; nothing approved was restaged.

## Campaign integration (2026-12-25)
- **Hand-overs.** The Skyway Bar cinematic ends in the concourse. The last shot sets `act1_complete`, saves and shows the End of Act I card; Continue shows that card again.
- **Checkpoints.** Level start, checkpoint entry (Evan), landing (Sophetia), dock (Emera), corridor (Alex), berth before the gunship. Each resumes with the right lead, alone in the party.
- **Pockets.** Sophetia and Emera bring their own (`player.lead_rosters`); Evan and Alex share the boys' inventory as in the rest of the act.
- **Followers** (`follow`, `design/rules/content-format.md`). Alex, Sophetia and Rose walk the concourse with Evan. In Godot they now move and attack during the Guardian fight (2027-01-01); in the Studio's legacy preview they retain their entrance blocking. Evan follows Sophetia on a
  24 px leash. Rose runs beside Alex. In `cine_fp_fall` the three clips that walked Evan ahead to the door were removed: they existed only because there was no follower. He now waits next to her and comes along.
- **Power.** The split sets `power_telepathy_send_alex`, which opens Alex's Telepathy (GDD section 6). Evan's stays shut.
- **Skipping.** `cine_fp_split` and `cine_fp_floor_cut` now also set `fp_landed` when skipped.

Preview: `level_blocking.webp`; HD art review: `hd_2026_12_20_review.webp`.

## Guardian introduction and combat support (2027-01-01)
- `cine_fp_guardian_intro` / `fp_guardian_intro_talk`: escaped-subject recognition on crossing the trigger, skippable dialogue over the real locked encounter, then release to combat. C-49 is Alex; B-52 is Evan. Existing `fp_guardian_down` and `cine_fp_split` are unchanged.
- `fp_guardian.support` is local to this encounter. Three autonomous NPCs reposition and deal damage without interrupting boss tells; Sophetia reduces occasional nearby hits. The boss gets provisional 1.35× HP in Godot only. The training arena stays solo and unchanged. No roster, power, ammunition or resource changes. The companion attack poses reuse existing art; no new sheets.
- Weak-point/cargo improvements are outside this change. Support is provisional (NPCs are not individually damageable); playtest on desktop before adjusting the HP multiplier, intervals or damage.

## The finale: window, gunship, fall and sea (2026-12-24)
Twelve boards approved by the author, filed byte-identical in `art/source/fangs_point_finale_2026_12_24/` (hashes 12/12; the package's texts in `handoff_finale/`; its six reference
images are already filed and were not imported). Cut together with the fall boards of 2026-12-20 by `art/requests/fangs_point_finale_2026_12_24.board_atlas.json`. In-engine frames: `finale_2026_12_24_review.webp`.
**Dedicated art production for Fang's Point is closed (author, 2026-12-24).**

| Registered | From | Used by |
|---|---|---|
| `fp_window_cast` (54 frames, density 6): `evan_fpk`, `sophetia_fpk`, `rose_fpw`, `alex_fpw` | doorknob, ring aim, window pair (cut apart), pistol, knife, collapse, eruption, restraint | `cine_fp_doorknob`, `cine_fp_window`, `cine_fp_strike` |
| `fp_shoulder_cast` (6 joined frames, density 6) | Sadem's hand on Alex's shoulder | `cine_fp_strike` |
| `fp_fall_cast` (36 frames, density 5): `sophetia_fpr`, `emera_fpr`, `evan_fpr` | release and drive cast, plunge, railing, climb, repair, recovery | `cine_fp_airship`, `cine_fp_plummet`, `cine_fp_falling`, `cine_fp_splashdown` |
| `fp_finale_fx` kit (slot 69, 37 pieces) | gunship reveal, Rose's weapons; from the recovered kits: shadow coil and limbs, blast, splash, foam, clouds, turret, blasted door | all of the above |
| `fp_hangar_foreground.webp` | the hangar plate itself (`tools/extract_plate_foreground.py`, `--check`) | `hangar_front`, `dock_floor_front` in `fp_lower_dock` |
| slot 70 | alias of Alex's approved `alex_combat_fx` atlas, so its frames work as props | the strike |

**Order.** `cine_fp_doorknob` | `cine_fp_hostage` > `cine_fp_xeras_dock` | `cine_fp_window` > `cine_fp_below` > `cine_fp_strike` | `cine_fp_airship` > `cine_fp_plummet` > card > `cine_fp_falling` >
`cine_fp_splashdown`. `>` is a cut inside one skip group: skipping any part lands where the group ends. Lines are the manuscript's (pp. 32-35 and 37), in `dialogue/`; the hostage lines come from the manuscript branch.

**Sync points.** Doorknob `cut`. Window `sadem_stop`, `fire`. Strike `strike` (the maw reaches Rose), `pull` (Alex drags it back), `pair` (the shoulder drawing takes over from both actors). Gunship `gun_up`, `hit`, `drop`.
Fall `catch` (the drive starts). Sea `impact`.

**The rig.** One cinematic step, `rig`, moves a set of props and actors as one drawing about a shared pivot: offset, rotation, scale, sway (`design/rules/cinematics.md`). The Blue Rose, her rails, cabin, six drives and all three aboard
are one rig; the gangplank is another, hinged on the dock; the gunship, its turret and its deck soldiers a third; the sky plate a fourth. In the fall the camera rides with the ship and the sky turns over behind it, so nobody is
redrawn upside down. Gripping hands stay on one rail point: each pose carries an offset measured from the hand on its board.

**Scale.** Gunship 1183 engine px, Blue Rose 425.87: 100 ft to 36, 2.78 to 1. In the dock they lie at the same depth; outside both are drawn at half size. The hull runs out of the hangar opening on both sides, behind the crane.

**Decided by the author, 2026-12-24.**
- The dead drives are both forward pairs (p1, p2, s1, s2): the bow goes down first, as in the text. Emera restarts p2.
- The "End of Act I" card cuts into the fall, as the brief says; kept for now. The fall itself and the first three lines on the water then play. The confrontation that follows (p. 37) is not staged.

**Staged choices still open for the author.**
- "Alex!" from below is given to Evan. The whispers carry no speaker name.
- Six of the dozen soldiers on the gunship are in frame. Alex is not drawn behind the dock's painted window.
- Sophetia reaches the dock through the door whose knob she cut (the approved layout has one door).

**Matte.** Evan's doorknob board has no transparent pixel (alpha 80 to 190 around him, 246 and up on him); cut with a ramp of 218-246, checked on dark, light and grey.

**Memory, decoded.** `fp_window_cast` 58.2 MB, `fp_shoulder_cast` 6.7, `fp_fall_cast` 36.3, `fp_finale_fx` 21.7, hangar layer 3.9, the soldier cast 43.4 (existing): about 170 MB more in this level only, on top of the 82 MB of the split. Nothing is added at boot.
The whole level now loads its casts at once; loading them per room would cut that and is worth doing before it ships on phones.

## Continuation: the split, the floor cut and the descent (2026-12-24)
Eleven boards approved by the author, filed byte-identical in `art/source/fangs_point_continuation_2026_12_24/` (hashes 11/11; the package's own texts in
`handoff_continuation/`; its three reference images are already in the repository and were not imported). Cut by `art/requests/fangs_point_continuation_2026_12_24.board_atlas.json`. In-engine frames: `continuation_2026_12_24_review.webp`.

| Registered | From | Used by |
|---|---|---|
| `fp_split_cast` (37 frames, density 6): `xeras_fps`, `evan_fps`, `alex_fps`, `sophetia_fps` | both Xeras walks, his command board, single poses of the shove, Sophetia's floor cast | `cine_fp_split`; `sophetia_fps__ring_aim` in `cine_fp_doorknob` |
| `fp_split_pairs` (14 frames, density 6): `fp_shove_pair`, `fp_retreat_pair`, `fp_descent_pair` | the joined poses | `cine_fp_split`, `cine_fp_fall` |
| `fp_shadow_tide` kit (slot 68, 6 states) | the tide board | prop `fp_tide` |
| four overhead floor plates, uncut | the floor board | room `fp_floor_overhead` |
| `xeras_sweep_cast` (12 frames) | both sweep boards | **nothing yet**, no level loads it |

**Ring aim.** Superseded the same day: the doorknob now plays the finale package's own turn, aim and warning. `sophetia_fps__ring_aim` stays registered.

**Order.** `cine_fp_split` (checkpoint) cuts to `cine_fp_floor_cut` (from above) and to `cine_fp_fall` (service corridor), then Sophetia is in control. Skipping any of the
three ends on the same spot. Lines are the manuscript's (pp. 31-32), in `dialogue/fp_split_talk` and `fp_fall_talk`: he is "Scarred man" until Sophetia names him, and
Alex's "I'll find you, man!" is the first mind-voice (`"voice": "mind"`). No precognition flash.

**Marks (room x).** Xeras 264, Sophetia 342, Evan 378 then 303, Alex 398 then 452, collapse 420 (was 402, narrower so both sides stay visible), door 478. The floor is cut at 353,
which is over the landing at 92 in the corridor (was 138 under the collapse). Xeras faces right throughout: he is never mirrored, because of the eyepatch and medals.

**Edit in the Director.** Sync points: `tide_on` (the tide, the crack and the shove), `contact` (the shove), `release` (Alex flies, the panel falls), `cut_floor` (the end of the ring's
sweep). In the fall: `p_drop`, `p_air`, `dust_out`. `a_hide`, `a_cue` and `a_show` must keep the times of `shove_reach`, `contact` and `release`: they swap Alex for the joined frame.

**Added later the same day.** Sophetia's lance caught by a coil of shadow, and the limbs behind Xeras (existing kits, released by the author). Not used:
his left walk, the sweeps, `command_extend`, `ring_recover`.

**Matte and scale.** The retreat board carries a faint haze over its whole background; it is cut with a steeper ramp (215-248), the others with the usual one. Heights are measured per board to the canonical ones
(Xeras 80, Evan 68, Alex 66, Sophetia 65). All cast frames are density 6 against a closest zoom of 2.9.

**Engine.** Cinematic step `beam` (a ray of light from a hand to a point, optional sweep and depth); `"voice": "mind"` on dialogue lines; Sophetia as the lead now stands on her shadow (she floated 32 px above it), and her walk can no longer hang the page.

**Memory, decoded.** `fp_split_cast` 51.2 MB, `fp_split_pairs` 24.4 MB, `fp_shadow_tide` 6.4 MB: 82 MB more, in this level only (5.9 MB of webp). The sweep atlas (16.5 MB) is never loaded. Nothing is added at boot.

## HD art handoff (2026-12-20, approved)
47 sheets approved by the author, filed byte-identical in `art/source/fangs_point_hd_2026_12_20/` (package `approved`; the author's brief, approvals,
provenance and advisory crops in `handoff/`). Hashes: 47/47. Cut only what a scene plays; the rest stays filed.

| Registered | From | Used by |
|---|---|---|
| `emera_throw_cast` (same ids, teal) | `emera_wrench_throw_hd` | `cine_fp_wrench_throw`, unchanged |
| `fp_wrench_pairs` (24 frames, density 6) | wrist grab, drag 1 and 2, grip break | `cine_fp_wrench_throw` |
| `sophetia_cast` (same ids, + run, talk) | idle/walk, run, interactions, hurt, dialogue | her NPCs and the Sophetia lead |
| `fp_hostage_pairs` (26 frames, density 5) | restraint, surrender, boarding hostage, Evan boarding | `cine_fp_hostage` (new) |
| `blue_rose_hd` kit (slot 63, 14 pieces) | bare and damaged hull, deckhouse, rails, gate, six drive states | the berth in `fp_lower_dock` |

**Filed, not cut:** 20 Sophetia sheets (dash, jump, portraits, KO, abilities, ritual, rest, refugees, aid, equipment), the release and drive cast, plunge, Evan's railing,
Emera's rail climb and repair, deceleration and wet recovery, the overhead ship views and the master (registration reference only). Their mattes were checked on black and
white with the builder's ramp: the three flagged sheets come out clean.

**Contact and scale.** Heights per board from the canonical heights (Evan 68, Sophetia 65, Emera 64) and checked in lineups. The grip spacing was measured from the cut
frames: the stand-ins stood 22 room px apart, the drawn arms need 34.5 at the grab and 33.5 while dragging. Sophetia's marks and every time are unchanged; Evan's marks
moved right to keep the grip, and the wrench now lands on the grip (x 341, h 29) from Emera's open hand (x 212, h 35). The sheet's pivot and pulled frames are left
out: their shorter arms open a gap. Hostage pairs: Emera 11 room px ahead of Sophetia.

**The Blue Rose.** 36 ft = 420 logical px. Every part is an exact canvas with a pivot at one ship origin, so all of them sit on one prop position. The deckhouse and the
drives were fitted to the master by matching; the far rail sits on the far rim; the near rail is sheared (posts stay vertical) to follow the sloping near rim, and its
stern section drops its first bay so the gate opening is 3.3 ft, as the brief asked, instead of stretching anything. Drive states are registered on their front pipes
and bands. Paint order: starboard drives, far rail, hull, deckhouse, deck actors, near rail and gate, port drives. Six drives `br_drive_p1..p3`, `br_drive_s1..s3`
(the starboard three are hidden behind the hull in this view), each with off, on, burnt, open, repaired closed and repaired open. Port side to the camera, bow left.
Since the gangplank supplement (below) it is moored beyond the hangar edge and boarded by the approved gangplank; the staged deck stairs are gone.

## Gangplank supplement (2026-12-20, approved)
One author-approved sheet, filed byte-identical as its own package `art/source/blue_rose_gangplank_2026_12_20/` (SHA-256 `f2173edb…40a7b2`; brief, approvals,
provenance and crops in `handoff/`); the 47-sheet package is unchanged. Cut by `art/requests/blue_rose_gangplank_hd.board_atlas.json` into kit `blue_rose_gangplank_hd`
(slot 64, 3 pieces, 1494x428, density 4): `brg_plank` (deck and far rail), `brg_gate_plate` (the gate-end plate, split off at its hinge) and `brg_rail_near`. The assembled
preview at the top of the sheet is the registration reference only: never cut, never loaded.

**Registration.** The two runtime layers are separately generated perspectives. The near rail is scaled 0.888 of the deck and sheared -0.0126 so its six post feet sit on
the deck's front trim between the two hinges (deck crop: first foot 127,307, last 709,121); the assembled view matched by eye, and the layers rebuilt from the atlas by their
pivots are shown on dark, light and grey in the review. Every piece shares one pivot, the gate-end hinge on the deck centre line, so all three sit on one prop position.
Matte: the sheet's alpha (max 254, lots of alpha 1 dust) through the usual ramp 24-210; clean on all three backgrounds.

**Fit.** Scale 0.25 engine px per source px: near posts about 22 engine px (1.9 ft) against Evan's 68, density 4.0. All pieces get a vertical shear of -0.088 (posts stay
vertical; the slope is about 4.5 degrees steeper than drawn) so the plank climbs from the dock edge to the deck (4.5 ft) in 103 room px. It runs lower left to upper right
from the dock edge (plate tip x 441 on the dock, hinge x 457.2, depth 192.4) to the side gate (hinge x 560.35, depth 184.8, h 36), the centre of the 3.2 ft opening between the
near-rail sections (x 547.7-573.0). Its length is about 13.7 ft and its rails are low: with the art's proportions, a nominal 8-10 ft plank would bring the rails down to the
knee, so the rail height won.

**The ship.** Moored beyond the hangar edge: origin x 430 (was 350), depth 180 (was 192); keel and port drives now clear the dock's far edge, the bow starts at the opening's
column. Still 36 ft (425.87 engine px), six drives, one shared origin. The plate is flat, so the bow is drawn over the opening's column (a foreground cut of the column
would need art). The deckhouse is now at the right edge of the frame.

**Depth (keys in room px).** Ship far rail 178.2, hull 178.7, gangplank plate 179.6, deck actors 179.8-180.3 (Sophetia 183.8 with her +3.5), ship near rails and gate
184.2-184.3 (sort_offset raised 1.5 for that), plank 184.4, everyone on the plank 184.8 and up, plank near rail 205, actors on the dock 212 and up. So the far rail stays
behind the walkers, the near rail covers only their feet and shins, and people step behind the ship's rail only at the gate.

**Choreography.** Every time and sync point is unchanged; the old dash/climb, walk and stairs windows now carry the longer route. Evan: dash, plate, plank in linear legs
at one speed in the old window (give_in +1.0 .. +2.05), sprint cycle 11 fps; step through the gate (+2.05), brake, hands up at x 582. The pair: dock -> plate tip ->
dock-end hinge before the `aboard` barrier (which still closes the 1.3 s walk), up the plank in the old stairs window, through the gate at aboard +1.0. Escort cycle 8 fps
so the strides match. Emera on the centre line; Sophetia 11 px behind with her feet on the slope and the flat-dock screen offset (0.5 px), up to 3.2 px of depth toward the
far rail, so the grip holds; `fp_sophetia_after` sorts +3.5 to keep her hands over Emera's wrist and ear. Deck marks: Sophetia 553, Emera 564, Evan 582 (and the aboard NPCs).

**Withdrawal.** The plank is a dock prop with its own position (never parented to the ship) and hides with flag `fp_plank_withdrawn`. Nothing sets it yet: the first
beat that moves the ship (departure or the fall, not built) must set it first. No stairs or second bridge remain in the room.

**Review.** `gangplank_2026_12_20_review.webp`: before and after, the crossing, dock edge, gate (Evan, then the pair), lineup on the plank (a staged still) and on deck,
the layers on dark/light/grey. Edit in the Director: `evan_dash`, `evan_plate`, `evan_climb`, `emera_walked`, `emera_plate`, `emera_gate`, `soph_walk`, `soph_dock`,
`soph_plate`, `soph_gate`; move the gangplank with the three `brg_*` props together.



## Author decisions (2026-12-20)
- **Emera:** teal jacket and backpack are canonical. The six throw poses are being redrawn; the red-jacket ones stay as stand-ins. Choreography and Director values are unchanged.
- **Sophetia:** the 2026-12-19 master is definitive; every older sprite of her is a temporary stand-in. **Evan:** the railing sequence is being redrawn in his approved outfit.
- **Blue Rose:** basis is the open-deck schooner, not the liner or the blimp. A definitive master is coming: 30-40 ft, open cargo deck, rear deckhouse, blue rose insignia, six
  independently switchable Aether-drives. The hull at the berth is a placeholder; deck and drive pieces stay in their staged kits.
- **Plates approved:** Guardian arena `steampunk_art_deco_checkpoint_concourse`, concourse `steampunk_art_deco_skyport_concourse`, Skyway Bar `skyway_bar_at_fangs_point` (not placed yet),
  `fangs_point_industrial_corridor`, `steampunk_hangar_over_a_cloudlit_dawn`, `steampunk_observation_corridor_at_dawn`. The dressed sunset bar is a visual reference; the other plates stay library candidates.
- **Pieces approved:** the 41 in `fangs_point_blocking`. The hull among them (`brs_b_worn`) is still only a placeholder. The rest of the staged kits is not approved.
- **Window height:** about ten feet above the dock, as painted, is accepted (the brief said twenty).
- **Dock entrance:** the door is now in view. The wrench beat moved right by 90 px as one block; timings, distances and poses are unchanged.

## One spatial frame
World x in room px; the lower dock is 0. `FP_WORLD` in the engine, checked by the probe.

| Room | Left edge | Lines up with |
|---|---|---|
| `fp_skyport` | -1157 | its right edge is the checkpoint's left edge |
| `fp_checkpoint` | -588 | the floor cut (room x 353) is over Sophetia's landing (room x 92) |
| `fp_observation` | -18 | its window centre (261) is over the dock's painted window (243) |
| `fp_service_corridor` | -327 | its door (385) is the dock's entrance (58) |
| `fp_lower_dock` | 0 | entrance 28-88, bench 174, grip 324-368, berth 460 onward |

## What plays
| Unit | Lead | Playable now | Left out |
|---|---|---|---|
| 1.16 | Evan | concourse walk with the party; the registered Guardian in the checkpoint, unchanged | weak point and TK cargo, shutter drop |
| 1.17 | Evan | `cine_fp_split`, `cine_fp_floor_cut`, `cine_fp_fall`: Xeras, the tide, the shove, the retreat, the lance, the cut, the fall, with dialogue | – |
| 1.18 | Sophetia | walk to the door; `cine_fp_doorknob` | hazard bands, the one required ward |
| 1.19 | Emera | `cine_fp_wrench_throw`, then `cine_fp_hostage`: restraint, surrender, boarding, with dialogue; `cine_fp_xeras_dock` | – |
| 1.20 | Alex | run to the window; `cine_fp_window`, `cine_fp_below`, `cine_fp_strike` | – |
| 1.21 | none | `cine_fp_airship`, `cine_fp_plummet`, `cine_fp_falling`, `cine_fp_splashdown` | the confrontation on the water (Chapter Six) |

## Where to edit
Studio (`python tools/room_editor/server.py`) → Director → `cine_fp_wrench_throw`
(`content/levels/fangs_point/cinematics/cine_fp_wrench_throw.cinematic.json`); level `fangs_point`, room `fp_lower_dock`, trigger `fp_wrench`. The others: `cine_fp_split`, `cine_fp_floor_cut`, `cine_fp_fall`, `cine_fp_doorknob` (sync `cut`), `cine_fp_window`, `cine_fp_airship`.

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

**Connected to the runtime, this level only:** `emera_throw_cast` (6 poses), five plates read from `art/source/`, and `fangs_point_blocking` (slot 62): 41 approved pieces cut with the
staged rectangles. It is retired when the full kits are registered, and the probe fails if another level uses it.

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
No art. Open: sound, the hazard bands and the required ward of unit 1.18, the Guardian's weak point and TK cargo, per-room loading.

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
- `sophetia_standin`: Sophetia as the controlled lead from her cast (now the approved design, with run frames).
- Atlas builder: `mirror` (left-facing art stored facing right) for cast frames, `shear` for kit pieces. Room previews honour numeric frame pivots like the engine.

**Limits**
- A cinematic plays in one room, so Alex's view down is the painted window, not a live shot of the dock.
- Plates are one flat image: nothing passes behind their railings, cranes or window frames.
- No sound backend.
- Plates have 2.3-3.1 source px per logical px; the frame shows 4 to 6.4. Soft in close shots.
- The two corridors use zoom 2.35 and 2.3 to fill the frame (validator warning; the plates are filtered, so no shimmer was seen).
- Guardian numbers are DRAFT. A simple scripted player at level 1 beat it in 25 s without dying.

## Memory
One blocking kit 24.5 MB, one plate 6.3 MB per room. Level art loaded while walking through: 43-90 MB, plus Emera's sheet (51 MB), `sophetia_cast` (19.2 MB, was 12) and `emera_throw_cast` (7.7 MB).
New for the dock, decoded, this level only: `fp_wrench_pairs` 31.0 MB, `fp_hostage_pairs` 24.6 MB, `blue_rose_hd` 17.7 MB (73.3 MB; 6.3 MB of webp on disk). Nothing is added at boot.
Gangplank: `blue_rose_gangplank_hd` 2.6 MB decoded (0.23 MB webp), this level only; the sheet itself is never loaded.
All staged kits together would be 117 MB. Densities: pairs 6 and 5, the ship 3.4 (hull, its native) to 8; the benchmark is 4.

## Checks
End to end: `tests/e2e/campaign.py` (scenarios `full`, `resume`, `companions`). Probe `tests/regression/fangs_point.js` (112 checks): the finale (poses, props, the 2.78 scale, crane registration, order of lines, one drawing per person and weapon, four of six drives, one rigid rig, skip at fifteen points, abort), the continuation (poses, order of rooms and lines, one Alex at a time, Xeras never mirrored, skip at eight points, abort), the wrench beat and its grip spacing, the hostage beat, the whole level played and skipped, the ship's shared origin,
six drives with six states, deck layering, the gangplank (three layers on one origin, not on the ship, hinge in the gate, plate at the dock edge, depth order,
withdrawal flag, feet on the surface, the grip on the slope, skip at six times and abort mid-crossing), the ship clear of the dock edge, the spatial frame, the blocking kit confined to this level. Lighting, positions and timing are DRAFT.
