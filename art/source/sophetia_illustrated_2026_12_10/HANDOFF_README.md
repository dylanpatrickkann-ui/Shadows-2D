# Sophetia — approved art handoff

Source collection from the author-approved December 10–11 artwork session. 36 named source boards (including reference boards) plus the previously approved modular beam package, expanded into its own folder. These are not finished runtime atlases. Do not infer runtime activation from source approval. No repository modifications are made by this handoff.

## Integration priorities
1. Read current `CLAUDE.md`, `design/rules/character-art-lifecycle.md`, `design/rules/character-appearance.md`, `design/infrastructure/art_packages.md`, `art/requests/book_one_combat_art_inventory.md`, and current character/ability registries. Preserve existing IDs and gameplay tuning. This manifest is a source inventory, not a validated engine art_package schema.
2. Use the approved Evan style source `art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png` and revised Sophetia portraits for consistency. Keep the elder scholar's silver braided bun, laurel ornament, plum/gold/cream robes, sun brooch, book, ring identity, and mature features. No staff. Match existing approved logical character scale; do not infer pixel size from source cells. Early sheets are softer and less saturated than later sheets: compare at actual game scale and reconcile non-destructively; avoid redesign or blanket upscaling.
3. Inspect alpha first: RGB boards and RGBA boards with opaque or contaminated backgrounds need careful matting. Checkerboards/gradients may be baked in. Never treat RGB or alpha presence as proof of clean edges. Manually inspect VFX fringes on both light and dark scenes, preserve soft emission separately, and avoid deleting gold/white detail. Reject or request targeted replacements if extraction damages figures. Custom crop when content crosses nominal cell boundaries. Maintain foot/pelvis anchors, casting-hand and jewelry anchors, and consistent body scale. Keep book and props in the correct hand; inspect continuity and mirroring.
4. Slice P1 assets first: idle, walk, run, dash, jump, land, talk, hurt, ko, physical_fallback, light_bolt and three ring/bolt FX. Source idle has four poses and run six versus requested six/eight; repeat/retime existing frames if supported, never claim new unique art; flag motion quality if insufficient. Use 12 revised portraits; discard first six-portrait attempt. Register HD atlases and character lifecycle records, run the current validation/build/regression tools and review in engine. Then P2/P3 abilities and cinematic gestures. Do not set combat stats or change talent gates.

## Explicit VFX decisions
- Sun ring projects light; onyx blocks/intercepts and absorbs. Do not render the onyx effect as Alex's living shadow or introduce teeth/eyes.
- Prism Beads: use bead sprite states and optional activation bursts from `source/fx/prism_beads.png`; **do not use middle row beam tiles**. Draw connections procedurally in the engine using vector strokes between the projected bead anchors: soft warm-gold outer stroke, narrow ivory core, optional faint prismatic accents, continuous endpoints; avoid flashes in reduced-motion mode. Reuse authoritative gameplay edges; renderer must not decide damage, connectivity or range. No new ray atlas.
- Phantasmal Double: render existing Sophetia actor frames with procedural alpha, offset/refraction or subtle outline; no baked duplicate art needed. Stolen Light: reuse onyx glow with sustained nonflashing charge. Reflected projectiles: existing projectile sprite with recolored trail. All mechanics remain as authored in ability definitions.
- Light Lance and Focused Ray: use `modular_beam/` renderer, anchors, extraction script, sprites and tests. Consult its README; adapt to existing projection/rendering and collision. Beam length comes from authoritative endpoint, not source art. The old fixed-length board is reference only, fourth frame truncated. No stretched full-beam sprite. Include reduced-motion/flash options and test both directions, short and long beams, occlusion and moving endpoints.
- Aegis, Mirror Ward, Sanctuary and Eclipse have distinct source effects; ensure gameplay area/radius determines rendered scale. Keep ground circles aligned to floor depth; separate rear/front layers where required. Loop stable states and use transitions only at state changes. Add reduced-flash variants without inventing new gameplay.

## Source index (grid columns × rows; reading order)
| Source | Grid | Mapping / intent |
|---|---|---|
| `source/reference/master.png` | Reference | Design reference only; not a sprite atlas |
| `source/actor/idle_walk.png` | 4 × 3 | row 1 idle 1–4; rows 2–3 walk 1–8 |
| `source/actor/run.png` | 3 × 2 | run 1–6; cyclic, map to 8 runtime slots only if needed |
| `source/actor/jump_land.png` | 3 × 2 | jump 1–4; land 5–6 |
| `source/actor/talk.png` | 3 × 2 | neutral, explain, think, reassure, reprimand, command |
| `source/actor/light_bolt.png` | 3 × 2 | ready, prepare, gather, release, follow-through, recover |
| `source/actor/hurt_ko.png` | 3 × 2 | hurt 1–2; brace 3; collapse 4–5; recovery 6 |
| `source/actor/physical_fallback.png` | 3 × 2 | ready, windup, shove, swat, recover, ready; reuse safe beats for combo |
| `source/actor/dash.png` | 3 × 2 | ready, initiate, lunge, extend, brake, recover |
| `source/actor/onyx_absorb.png` | 3 × 2 | ready, raise, intercept, absorb, contain, recover |
| `source/actor/book_ritual.png` | 3 × 2 | closed, open, think, page turn, cast, close |
| `source/actor/interactions.png` | 3 × 2 | inspect, reach, sense, kneel, ground reach, ready |
| `source/actor/rest.png` | 3 × 2 | seated idle, seated read, seated talk, ground think, ground read, ground rest |
| `source/actor/refugee_leadership.png` | 3 × 2 | point, beckon, halt, look back, offer help, protect |
| `source/actor/compassionate_aid.png` | 3 × 2 | kneel, offer hand, reassure, examine, comfort, help rise; last frame has clasped hands: inspect before mapping |
| `source/actor/protective_cast.png` | 3 × 2 | ready, prepare, extend, sustain, strain, recover |
| `source/actor/beam_sustain.png` | 3 × 2 | ready, prepare, extend, sustain, strain, recover |
| `source/actor/bead_toss.png` | 3 × 2 | ready, pouch reach, grasp, toss, follow-through, recover |
| `source/actor/dispel.png` | 3 × 2 | ready, prepare, point, pinch, unravel, recover |
| `source/actor/illusion_cast.png` | 3 × 2 | ready, prepare, hand to chest, sweep, release, recover |
| `source/actor/spear_volley.png` | 3 × 2 | ready, prepare, raise both hands, gather, release, recover |
| `source/actor/seal_inscribe.png` | 3 × 2 | bend, kneel, ground contact, trace, finish trace, lift hand |
| `source/actor/jewel_ward.png` | 3 × 2 | ready, reach brooch, touch brooch, raise hand to earring, touch earring, ready |
| `source/portraits/expressions.png` | 4 × 3 | neutral,talk,concerned,determined,surprised,confused,happy,amused,frustrated,hurt,angry,in_thought |
| `source/items/equipment.png` | 3 × 2 | sun ring front, sun ring angle, onyx ring, closed book, open book, angled closed book; custom crops for wide open book |
| `source/fx/sun_ring_bolt.png` | 4 × 3 | row 1 fx_sun_ring_glow; row 2 fx_light_bolt flight; row 3 impact |
| `source/fx/onyx_absorb.png` | 3 × 2 | fx_onyx_ring_absorb; inward pull, peak, fade |
| `source/fx/onyx_ward.png` | 3 × 2 | onyx interception/absorption; form, hold, impact, retract |
| `source/reference/beam_legacy.png` | 3 × 2 | approved appearance reference only; fourth frame truncated; use modular renderer instead |
| `source/fx/prism_beads.png` | 4 × 3 | row 1 beads; row 3 optional burst; DO NOT USE row 2, draw rays with vectors |
| `source/fx/dispel.png` | 4 × 2 | row 1 fx_dispel_burst; row 2 fx_unraveled_vulnerability |
| `source/fx/crystal_spear.png` | 4 × 3 | row 1 formation; row 2 projectile; row 3 impact |
| `source/fx/sanctuary.png` | 3 × 2 | fx_sanctuary_runes; formation 1–3, active 4–5, dissolve 6; project circle to floor plane |
| `source/fx/aegis.png` | 3 × 2 | fx_aegis_shell 1–3; impact 4; fx_ward_shatter 5–6 |
| `source/fx/mirror_ward.png` | 3 × 2 | fx_mirror_surface 1–3; impact 4; reflect 5; break 6; projectile spawned by engine |
| `source/fx/eclipse.png` | 3 × 2 | fx_eclipse_dome; formation, expansion, active, contraction, dissipate |

## Acceptance
- Existing ability art keys resolve to registered frames or explicitly documented procedural implementation, with no accidental generic fallback for P1.
- Pose continuity, hand anchors, correct costume, visual consistency alongside Evan/Alex, alpha and no clipped limbs verified at gameplay scale. Test dialogue portrait expressions, locomotion and every spell in both facings.
- No superseded concept boards or first portrait sheet imported; no duplicate source filenames. Preserve source hashes. Keep source art separate from deployable assets and avoid unnecessary duplication.
- Report actual status for source approval, slicing, packing, activation and visual testing independently. Run project-native tests and regenerate AI context registries after integration. Any new frame requests or unresolved matte/scale problems should be listed clearly.
