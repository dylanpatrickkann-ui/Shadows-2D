# Tulio's ship — maritime art production plan

**Recorded:** 2026-12-26; reconciled with the Godot migration 2026-12-29. Author accepted the asset-planning direction and authorized the first exterior design sheet. Individual designs, frames and integration remain subject to author review. Estimates are planning allowances, not required new sprite counts.

## Scope and canon

Source: *City of Shadows*, Book One publish cut, printed pages 38–42, 49–51 and 56–57. Existing adaptation: [2.01 The Blue Rose falls](2_01_blue_rose_fall.md), [2.07 Off Tulio's ship](2_07_tulio_ship_escape.md), [2.10 The wreck](2_10_blue_rose_wreck.md), and [Act II adaptation](../../adaptation/chapters/act2_empire.md). These are playable greyboxes; their generated per-level documents should be changed through the generator when implementation begins, not by hand.

| Beat | Assets / staging |
|---|---|
| Ch. 6, rescue | Wooden sailing vessel alongside the damaged Blue Rose; sailors throw two mooring ropes, Sophetia secures them; wide plank bridges vessels; Tulio emerges from his small deckhouse. |
| Ch. 6, voyage | Same deck underway in daylight, armed watch, coastal mountains and port of Couronne, Blue Rose now trailing aft on tow rope. Tulio's grief and anger follow the news about Rose. Evan's first two-way telepathy with Emera follows established narrative unlock. |
| Ch. 7, cells/hold | Night; Evan's storage-area cell (hammock); smoke drawing, drunken sentry, TK lock, precognitive flickers of a breaking plank and collision with a low lantern; hold with ten rum kegs; Emera's nicer room (cot, desk, drawers); moonlit staircase. |
| Ch. 7, deck | Five crew threaten with archaic pistols/daggers, then flee below to protect rum after bomb bluff. No actual bomb. Raised helm, sword wedged through wheel, Blue Rose trailing astern. |
| Ch. 7, escape | Emera shimmies hands/legs on rope. Tulio advances and draws his rapier; Evan cannot fight him at this point. Evan removes the sword, free-spinning wheel rocks vessel, Tulio falls into rail, tendril breaks steering column. Evan crosses rope and cuts it from Blue Rose with shadow blades. Tulio's ship runs aground, not destroyed; Tulio and Sophetia watch from deckhouse. |
| Ch. 8, beach | Tulio's crew work to refloat his separately grounded ship. Sophetia investigates abandoned, beached Blue Rose; unstable spell and explosion leave charred twisted wreck. Use established fire, debris and distortion effects. |

Preserve three-lead route rules, two-way telepathy and early precognition gates, and Evan's early inability to fight Tulio. Later Tulio boss/fencing/wind-magic production is separate. The ship escape is stealth, authored action and dialogue, not a boss fight.

**Status 2026-12-29:** every board of this plan is drawn, approved, filed, cut and staged in Godot; the in-engine staging awaits the author. What was
built, checked and left open: [integration record](TULIO_SHIP_INTEGRATION.md). The plan was written for the page (PR #50) before Godot became the game.
Where the two differ, this holds:

| Plan (2026-12-26) | Now |
|---|---|
| Fang's Point `rig` step of the page moves the ship | Room `vessels` in Godot: one transform for a ship's parts and the people aboard, in play as well as in scenes |
| Procedural ropes and sails, engine open | `engine/godot/runtime/tackle.gd` and `view/puppet.gd`; the page previews the rooms and people, not ropes, moving sails or rope crossings |
| Crew on shared humanoid rigs | `content/rigs/`, an engine-independent rig (`engine/godot/runtime/rigs.gd`); the page shows baked standing pictures |
| Keep greybox geometry until the direction is approved | Room sizes, exits, quests and flags unchanged; solids moved only where the approved ship needs them |
| 11 to 17 boards | 25 originals; no further board is needed to play the three units |

## Production queue

Use existing Book One Raw Asset List request IDs rather than create duplicates. All new sheets require author approval before processing.

| Priority | Existing request | Package | Status at planning checkpoint (history; now see the record) |
|---|---|---|---|
| 1 | MV-006 | TS-01: exterior design master, then modular cutout/rig boards | DRAW; first master for review |
| 2 | BG-036 | TS-02: playable deck and raised quarterdeck | DRAW after TS-01 |
| 3 | BG-037 | TS-03: modular interior structure; cells, hold, stairs | DRAW after TS-01 |
| 4 | BG-036 / BG-037 | TS-04: maritime prop/interactive states | CHECK existing kits; DRAW gaps |
| 5 | CH-035 / PT-002 | TS-05: Tulio master, narrative actor/portrait coverage | DRAW; no registered runtime art as of review |
| 6 | NPC-005 | TS-06: modular crew cast | CHECK humanoid bases; DRAW needed identities/parts |
| 7 | BG-031 / BG-038 | TS-07: ocean, coastal and Couronne panoramas | CHECK existing coast/sky; DRAW uncovered views |
| 8 | CH-035 / supporting character packages | TS-08: rope traversal and special interactions | CHECK pose registries incl. unprocessed artwork; DRAW gaps |
| 9 | BG-039 / FX-010 | TS-09: beach and Blue Rose post-blast wreck | CHECK; DRAW damaged-state gaps |

Budget: ~6–8 environment/prop boards, ~2–4 initial character/crew boards, ~2–3 later special animation boards, ~1–2 scenery/wreck supplement boards (11–17 total, subject to reuse and review). Ship exterior 15–22 independently useful pieces, deck ~8–12 interactive props, interiors ~18–25 pieces after reuse. No fixed number of new images is required. Reassess after each approved board.

## TS-01: design master and reusable vessel rig

Proposed (not canon dimensions): ~80–110 ft length against the approved 36-ft Blue Rose. Initial master may depict a modest two-masted wooden sailing vessel around 90 ft long; confirm silhouette, rig, scale, and layout with author before locking design. Practical open working deck, weathered timber, small stern deckhouse, rear raised helm with steps, usable side boarding point, stern tow point. Avoid a grand warship, modern machinery, levitators, or extravagant pirate emblems. Generic maritime parts should not bake in Tulio-specific decoration.

Match the approved illustrated Evan style for texture, contour and shading (see root art objectives); align shallow elevated side/three-quarter projection with Blue Rose runtime rig. Bow left and stern right for master; use same orientation, scale and shared pivot for subsequent parts. First exterior master is a design reference with a clean cutout matte; subsequent correctly registered isolated parts will provide actual modular runtime art, not an attempt to extract hidden geometry from the fully assembled ship. No sea or effects baked into the hull.

Separate hull/deck, near/far rail sections, bow/stern, cabin, quarterdeck, stairs, masts, boom/spars, cloth sails, rigging, rudder, anchor, boarding plank and towing attachments. Use procedural ropes/rigging where practical, articulated/swaying sails, rotating wheel/rudder. Rig all ship-relative actors and props at shared ship origin (see [Fang's Point integration](../fangs_point/INTEGRATION.md)). Keep foreground occlusion and walkable surfaces independent. Test exterior at cinematic scale and layout close playable deck at character scale without stretching the small exterior sprite. Four configurations: independent sailing, side-by-side boarding, aft towing, grounded with damaged steering. Reuse generic individual components engine-independently for Total War: Shadows; game-specific collisions and choreography remain separate.

## TS-02 / TS-03 / TS-04: environments and props

Current escape rooms (engine room px): `ts_deck` 1300×360; `ts_cell` 760×360; `ts_hold` 1300×360; `ts_emcell` 760×360. Maintain geometry until direction approved; day/night lighting is runtime, not duplicate paintings. Main deck, lower-deck entry/hatch, stern cabin door, raised helm and steps, stern rail/tow point. Wheel, column, wedged sword, hatches, locks, boarding plank and rope are independent. Wheel stationary/spinning; column intact/shattered; sword inserted/removed; rope taut/slack/severed; hatch/door open/closed.

Interior structural kit: horizontal floor planks, curved hull wall, beams/ribs, ceiling/bulkheads, partitions/doors/frames, staircase, foreground masking beams. Evan's hammock, storage and lantern; ten instances of rum barrels, crates, rope coils, hanging lanterns (lit/dead/low obstacle), breakable or loose plank state, crew rest furnishings; Emera's cot, desk, drawers, lantern and door. Inspect registered Imperial lanterns (`imp_set_wall_lantern`, `imp_light_oil_lantern`, `imp_light_wall_lantern`), existing storage/interior props and general dock pieces before generating. No prop for nonexistent bomb. Keep barrel, lantern, loose floorboard etc. modular; light glows/smoke and movement procedural.

## TS-05 / TS-06: cast

Tulio: mid-thirties, tall, sun-weathered complexion, sharp nose, sea-colored eyes, braided vibrant orange ponytail (manuscript description), purple gold-trimmed coat, tricorne with large yellow feather, earrings/rings and intricate rapier. Reference approved Evan proportions/style; keep rapier separate where practical. Initial idle 6–8, walk 8, run 6–8, talk/gestures 6–8, flourish/greeting 4–6, draw 4–6, confrontation 3–4, stumble/recover 5–7 (~42–55 frames before reuse); six portrait expressions (confident, cheerful, grief, rage, concern, composed). Full fencing/wind abilities/riding belong to later scenes; no new combat here.

~12 sailors using three proposed modular body types (lean, heavy, clothed), varied heads, facial hair, bandanas, trousers, shirts, belts; many shirtless and barefoot. Distinct drunk sentry, keep named crew including Warren consistent later. Check Imperial civilians, Haven ruffians and shared humanoid rigs as temporary or adapted foundations. Shared idle 4–6, walk/run 6–8 each, gestures 4–6, rope pull 4–6, drink 4, sleep 1–3, weapon draw 3–4, pistol aim/dagger-ready 2–3; use modular held weapons, animation reuse, and procedural minor movement; not twelve separate sheets. Generic seafarer assets reusable for dockworkers, maritime civilians, naval crews and pirates in Total War: Shadows.

## TS-07 / TS-08 / TS-09: reuse, special poses and FX

- **Do not redraw Blue Rose**: `blue_rose_hd` and `blue_rose_gangplank_hd` atlases include hull, same-pivot damaged hull, cabin, rails/gates, six drive mounts/states, plank; `fp_fall_cast`, `fp_finale_fx` supply fall/cast/repair/railing/recovery and splash, foam, clouds, blast, shadow. Act I already stages the fall and splashdown; avoid duplicating it in 2.01.
- Evan existing walk/run/cast/sketch/draw/jump and Fang's Point poses; Emera locomotion, illustrated crouch/repair, fall rail climb and recovery; Sophetia base cast and approved unprocessed additional boards. Check registered poses and reuse before new drawings. Cautious movement, lock manipulation, rope traverse, Sophetia catch/tie may need gap poses. Rope mount 3–4, loop 4–6, dismount 3–4 per actor as guidelines; rig hands/legs on a procedural rope path. Preserve character costume/scale.
- Use procedural smoke trails for Sketch seed, existing mind-dialogue, precognition ghost previews of **hazards** at this point (no early combat unlock), tendrils for latch and column break, existing blades for cutting rope, procedural flickering lights, rotating/loose planks, rocking ship, camera/impact effects. Distinct conventional magick effects where needed, no new spell VFX sheets without gap.
- Coast/sky layers, existing splash/foam/clouds, procedural waves and wakes/reflections, parallax coast and forest; first sight of mountainous coast and Couronne distinct vista, drawn only if existing material insufficient. Reusable beach; Blue Rose charred hull/twisted metal/wood supplement plus FX; Tulio's grounded vessel remains repairable.

## Handoff / review

One board at a time: author approves, then preserve source bytes with provenance and a manifest, slice/register after approved design, stage in scene/room scopes and verify alignment, scale, depth and cinematic states. Set only necessary art tracks in CURRENT_ART_OBJECTIVES; no claim of processed/approved/integrated art based on generated reference alone. No implementation or new enemy work in this planning change.
