# Claude integration brief — Fang's Point + Sophetia + Blue Rose

## 1. Baseline first

Work against the latest `feature/fangs-point-wrench-blocking` branch and draft PR #33. Read `design/levels/fangs_point/INTEGRATION.md` and `design/gdd/briefs/fangs_point.md` before changes; reconcile with any newer commits. Keep level `test_fangs_point` and one world spatial frame. Do not import this ZIP as-is or overwrite unreviewed source. Keep raw files under the appropriate source location according to repository conventions; process/select atlases through the actual current art pipeline. Prior handoff importer rejected a non-string per-file approval; use importer-compatible `"approved"` string only for the sheets/pieces approved here. Extract, inspect, stage, then promote after verified assembly. Preserve existing registry IDs for upgrades; if adding new IDs use aliases and update consuming clips. Do not add all staged kits to boot memory.

Do **not** duplicate processed recovered artwork. `fangs_point_blocking` is the temporary slot-62 kit with 41 approved pieces; its old `brs_b_worn` hull is only a placeholder. The integration inventory has 12 staged kits (324 pieces): use compatible existing deck/rail/cargo, gangplank, props, repair units, VFX, gunship, clouds and plates. Staged is not the same as independently author-approved/registered; promote only compatible reviewed pieces. Registered high-density wrench `emera_wrench_*`, gear/wire `eng_*`, electricity/smoke/spark `vfx_electric_*`, `vfx_smoke_*`, `stw_fx_welding_sparks_*` should be reused. For overlaps use approved upgrades of the existing ID, not duplicate registrations. Keep source provenance. Run `./shadows art import` with the correct bundle/path/schema only after validating actual current tooling.

## 2. Sophetia general atlas

The 24 boards cover locomotion (idle/walk/run/dash/jump/land), dialogue and 12 portraits, hurt/KO, fallback, light bolt, sustain, onyx absorb, protection, prism beads, dispel, illusion, spear volley, seal inscribe, jewel ward, book ritual, environmental interaction, seated rest, refugee leadership, compassionate aid and equipment. Map each sequence to current actor animation/ability definitions; do not invent mechanics or alter combat stats. Existing gameplay atlas/names should remain backward compatible. Keep light spell mechanics and effects data-driven.

Near sun-ring hand and other black-onyx hand have distinct roles. White-to-warm-white light with restrained gold accents. Author directed **most light attacks to use runtime vectors/particles**, not rendered beams. Suggested implementation:
- Anchor light bolt/lance to the current sun-ring hand; use projectile/beam authoritative endpoints, eased core/taper and separate particle trail.
- Sustained beam: geometry between hand anchor and hit point; separate bloom/particles; no stretching body sprite.
- Onyx absorb: independent intercept/absorption effect and fade, not an offensive gold beam.
- Aegis/ward: independent shape between anchors; prism-bead links/illusion/refraction/ground seal procedural; compatible existing VFX can accent.
- Preserve reduced-flash/accessibility behavior if available. Confirm all relevant cast poses retain ring anchors (not assumed by nominal column).

## 3. Director — wrench beat (1.19)

Open Studio: `python tools/room_editor/server.py` → Director → `cine_fp_wrench_throw`. File: `content/levels/test_fangs_point/cinematics/cine_fp_wrench_throw.cinematic.json`. Room `fp_lower_dock`, trigger `fp_wrench`. Current source file Git blob observed: `bef3f19ae9b4cfe4bbeab7b983f69189f586fc84`. Re-read if changed.

| Existing Director pose/clip | Approved source / frame mapping |
|---|---|
| emera_ready / emera_aim / emera_raise / emera_release / emera_follow / emera_recover | emera_wrench_throw_hd frames 1–6; maintain existing pose IDs and `emera_throw__throw_*` mapping or equivalent verified alias |
| soph_grab; grab_contact | fp_sophetia_evan_wrist_grab_hd top row col 2 → sophetia_wrist_grab_contact (col 1 reach, col 3 pivot optional transition) |
| evan_held | same sheet bottom col 2 → evan_wrist_held (col 1, 3 transitional) |
| soph_step_1 / soph_drag_1 | fp_sophetia_evan_drag_step1_hd top 0–3 |
| evan_step_1 / evan_drag_1 | same sheet bottom evan_dragged0–3 |
| soph_step_2 / soph_drag_2 | fp_sophetia_evan_drag_step2_hd top 4–7 |
| evan_step_2 / evan_drag_2 | same sheet bottom 4–7 |
| soph_hit | fp_sophetia_evan_grip_break_hd top soph_grip_break0–1 |
| evan_free | same bottom evan_grip_break0–1 |

The paired sheets have new anchor geometry. Current grab uses Sophetia x346 and Evan x368 at y212; first/second drag steps move left in 0.55s at 7fps; contact poses 8fps/6fps respectively. Keep current choreography, durations, pose IDs, sync points, camera cuts, and room coordinates unless required for contact alignment. Native left-facing drag/grip-break art: do not double-flip; individual frame orientation noted in manifest. Set per-frame hand/wrist anchors, solve actor separation/contact and z-order on the actual deck y plane, not nominal crop edges. Current 22px separation may need adjusting to prevent a gap or penetrated arm; prefer small joint/blocking corrections over scaling/distorting the actor. Preserve directions of travel and story timing.

- Keep `ready`, `release`, `contact` syncs. At ready use `wrench_in_hand` to hide separately registered prop in baked in-hand frames. At release use `wrench_flight` with its existing arc/time/spin; align launch to hand. Contact hangs off flight completion, so align target to released wrist/near mage without decoupling `soph_hit`, `evan_free`, `sparks_hit`, `cam_contact`. Set the floor wrench state consistently on end/skip. No additional rendered FX needed.
- Keep previously shifted entrance +90 px blocking, approved dock entrance and spatial frame. Preserve ready/after NPC state and cleanup.

## 4. Hostage and boarding beats

Follow canonical Chapter Five p.33 (novel source in project), and current brief: Emera rushes to fallen Evan; Sophetia pulls Emera's arm behind her back and holds a scalding ring near her ear; Evan freezes on one knee, palms up, gives in, rushes onto the Blue Rose, hands up; Xeras arrives and Alex is visible at the window.

| Source board | Suggested sequence/use |
|---|---|
| fp_sophetia_emera_restraint_hd | 3 synchronized columns reach/hold/threat advance; Emera aid reach/arm held/fear. Sophetia directly behind; low grip connects to back wrist, upper gold ring close to ear without contact. |
| fp_evan_surrender_hd | kneel alarm → raise → kneeling surrender (hold dialogue) → rise start/mid → upright surrender; use planted foot, not auto-normalized frame height. |
| fp_boarding_hostage_hd | 4 paired walk frames: native right, shared progress and wrist hold; align ring-ear anchor separately. |
| fp_evan_boarding_hd | hesitant first step → starts running → stride → board step → brake/turn → surrender; use existing run cycle for distance if needed. |

Use literal character sprite layers in Director, not painted stills. Animate ring heat as local particles/glow near ring, and use procedural lighting. No damaging contact or blood. Match story and actual berth side; do not force native art orientation if scene requires mirror (verify ring/hand mapping). Use staged gangplank from `fangs_point_kit`. Preserve cross-room observation/dock spatial reference; current engine cinematics are one room, so do not assume a live window insert exists.

## 5. Blue Rose assembly (1.21 and Chapter Six)

The author approved the NEW master, not old liner/blimp. 36 ft / ~11m target length; draw at logically coherent scale against actors (door ~6.5ft; railing ~3ft). Do not treat an earlier 78m liner diagram as canon. Keep bow LEFT, stern RIGHT in native art. The master has exact 6 drives (3 port, 3 starboard); side view legitimately hides the far three.

Use:
- `blue_rose_master_hd`: assembled broadside and overhead registration/design reference only.
- `blue_rose_base_hull_hd`: bare planking and 6 mounting points. `blue_rose_hull_damage_hd` swaps after ocean impact (moderate, salvageable damage with matching mounts).
- `blue_rose_deckhouse_hd`: place broadside cabin exterior and overhead roof at aft third; fit floor/door threshold to deck. Cabin is separate for proper occlusion.
- `blue_rose_railing_layers_hd`: background/far rail and separately split near rail, gate open/closed. Fit each post foot to actual hull rim and ensure foreground masks the deck actors only where appropriate. Use original master top view or compatible staged rail parts for overhead occlusion; no separate overhead rail sprite generated. Existing clearance for gate is narrow: adjust near segments to resolve gate fit. Gangplank is already staged, no new one.
- `blue_rose_drive_states_hd`, `blue_rose_drive_damage_hd`, `blue_rose_drive_repaired_hd`: independent six drive objects; set stable mount IDs e.g. port fore/mid/aft (P1/2/3), starboard fore/mid/aft (S1/2/3). These are suggestions, not existing registered IDs. Use module state and hatch state separately as practical; choose side/overhead art based on camera. Retain on/off, burnt/open inactive, repaired-open/on and repaired-closed/on, all with stable barrel/ring anchors. Never bake one six-drive flat atlas per combination.

Recommended rear-to-front composition: far drives if visible, structural hull/deck, far railing, aft cabin by depth, staged cargo crates/props, actors by local Y, foreground rail/gate, near drive foreground as appropriate to lower hull, separate lighting/particles. Exact layer order depends on renderer/depth and views; check with actual actor placement. Foreground rail may obscure hands, so use hand occlusion mask or order at grip points. The top and broadside silhouettes are design-consistent but not exact pixel-for-pixel; choose a canonical anchor coordinate map, fit each layer per view, not sheet bbox center. Mount positions derive from 6 bracket centers of bare hull, not camera screen coordinates. Keep native hull orientation and use a shared parent translate/rotate transform (if current engine lacks it, implement/test narrowly scoped support or use calibrated Director props with transforms). Tilt and inverted states are **runtime transforms**, not independent painted tilts; art is not supplied for unseen underside angles. Use coherent pivot at approximate center mass, rotate actors/rails/ship/cargo together when attached, free debris independently only as appropriate. On grip set parented hand anchor and body offset; don't simply spin unattached actors. Far/near perspective swaps must preserve actor layout.

## 6. Fall, drive failure and repair

Current `cine_fp_airship` is draft gunship arrival then blackout, not the completed fall. Integrate after approved story blocking. Use existing military gunship, glare, dawn/cloud plates, collapse/splash effects, and approved recovered props. Canon gunship is ~100 ft, much larger than Blue Rose. Restore existing one-room spatial layout and skip state.

1. Sophetia releases Emera and pushes her aside: `fp_hostage_release_drive_cast_hd` three pairs, sync shove to stumble; caster pivots left and fires toward nearest drive. Use separate procedural bolt, target actual drive mount. No baked beam.
2. First impact fries electrical systems; **four of six drives shut down**, leaving two operating. Make drive IDs/state changes explicit; author did not prescribe which four. Choose based on credible tilt, preserve story, and document choice for review. Staged lights/sparks/smoke or procedural effects; don't rasterize effects into characters.
3. `fp_sophetia_emera_plunge_hd` alarm/reach/grip opposite rails; `fp_evan_railing_grip_hd` reach/grip/brace/crouch/lift/hang. Keep rail contact midpoint anchored to hull parent in all orientations, note baked metal segment on Evan frames 3–5 (see extraction guide). Cargo slides independently as desired using staged crates.
4. **Act I ends during fall per current brief.** The next poses are ready for Chapter Six continuation only, unless author explicitly changes end-card cut.
5. `fp_emera_rail_climb_hd`: alternate reach and grip along rail; use individual fixed world/local hand anchors while rooted to moving ship. Do not slide feet randomly.
6. `fp_emera_emergency_repair_hd`: brace → reach wire → pull → inspect → reconnect → recoil. Use compatible staged repair close-up unit/cables/connectors (not yet all registered; review), anchor working-hand cable end independently, preserve housing grip. Sync frame 5 to one repaired drive coming online; total 3 powered, others remain inactive unless sequence specifies otherwise. No need to regenerate existing sparks. Ship decelerates, not stops instantaneously. Use `blue_rose_drive_repaired_hd` open powered variant, optional closed later.
7. `fp_deceleration_recovery_hd`: top 3 sudden jolt per actor (Evan near over-side); bottom post-water impact recovery poses, Emera seated/slumped, damp clothing. Ocean/splash/foam/debris separate. After bow impact ship bobs afloat, swap modest damaged hull; not total wreck. Keep Act I cut as above.

## 7. Uncovered inventory to review separately

The approved 47 sheets cover the user's ordered production list. They do not automatically complete all art or code required by `INTEGRATION.md`: split scene Xeras casting, shadows and ring beam/party reaction/cut-floor top, doorknob Evan grab/recoil and Sophetia ring aim, the window Alex/Rose/Sadem/soldier reactions, foreground crane occlusion, Guardian required ward, companion/follower and hazard logic. Existing Xeras/Sadem/Alex/Rose art packages and recovered kits may already fulfill some; inspect current atlas registry and draft PR before making additional assets. Never duplicate recovered environment work or commission unnecessary full-screen stills.

## 8. Build and regression

Follow current repository's exact import, build and test commands. After editing Director run `python tools/build_prototype.py`. Existing probe: `tests/regression/fangs_point.js`; verify full play, individual checkpoints, skip/abort, no texture leakage, one spatial frame, wrench release/contact and after-state, blocking kit confined to test level. Add targeted visual/behavior checks for paired grip synchronization, valid assembly layer order, 6 drive mounts, 4-drive failure (2 active), one repair (3 active), pivot/hand registration and end card. Confirm new cut IDs exist in atlases; no duplicate registrations, corrupt cache or missing poses. Check load-on-demand memory cost (raw 47 sheets are ~102.65 MB, decoded runtime much larger); pack only actually used frames at appropriate density, not all raw sheets at boot. Report remaining cleanup and actual test results; do not claim this source handoff has already been run in-engine.

