# Alex Conant — combat art handoff
City of Shadows 2.5D | 2026-12-11 | Approved source artwork

**32 sheets: 28 character animation sheets, 3 animated VFX sheets, 1 modular VFX board. 186 animation frames + 12 discrete effects.**

This is a source-art package, not a ready-to-import atlas. No repo changes, combat stat changes, or new gameplay abilities are implied by these names. Use existing registry/animation naming where available. The JSON manifest is an informational inventory, not an engine .artreq.json. Create actual cutter inputs after checking the current repo pipeline.

## Processing and quality gates

1. Use the included existing Alex atlas as the geometric reference and Evan as the illustration-quality reference. The uploaded Alex atlas is 3584 × 4032 (8 × 9 of 448 × 448 cells); prior thread identified standing height about 268 px. Verify actual scale, baseline and foot/root pivot from live metadata; the older November pack may describe smaller 112 px output cells. Do not revert the current high-resolution pipeline.
2. Extract individual frames in reading order (left to right, top to bottom); source grids are nominal, not guaranteed equal crop boxes. Several extended attacks, downed poses and VFX span nominal cell boundaries. Inspect each silhouette and use variable crop rectangles or manual masks. Never cut off teeth, claws, feet, detached wisps or the adjacent frame.
3. RGB sheets have no alpha and require extraction. RGBA sheets also need inspection: partial alpha, background halos, and checkerboard remnants are possible. See manifest alpha statistics. Remove background and halos without erasing dark clothing or shadows, preserving sharp antialiased edges. Do not use a global dark-color key. Inspect each on both light and dark backdrops.
4. Normalize character anatomy to the existing atlas, not total effect bounds. Keep consistent body scale and world-space foot/root anchors. Do not stretch individual poses to fit; preserve intended crouch, airborne, prone and wide effects. Allow larger VFX bounds or use independent overlays if the 448 cell cannot fit. Avoid encoding world displacement twice.
5. Retain facing right; engine mirrors to left. Mirror attachment points and effect orientation as well. Compare loops/entry and exit with existing idle. If needed reuse identical guard frame(s) at boundaries; do not regenerate approved art without approval.
6. For Frenzy 02, the user-approved merged image is canonical. Remove the obvious rectangular background seam during extraction. Frames 1–3, 5–6 are from the earlier right-arm sheet and frame 4 from the alternate corrected pose. Preserve right-arm continuity. Exclude all earlier Frenzy 02 drafts.
7. Check visual continuity in-engine, including speed, ground contact, hand/feet alignment, clipping, lighting, alpha, and front/back depth order. Produce a contact sheet and test clips. Add to existing atlas/manifest with minimal churn, retaining existing keys and unrelated content. Keep source files out of shipping asset bundles; only consider deleting sources after successful integration and external backup.

## Animation and VFX direction

- Physical attacks: use the contact pose (jab/cross frame 3; hook frame 3 or 4; uppercut/front kick frame 4) as initial animation event suggestions, then tune against the engine hitboxes. No magick is baked into these attacks.
- Block: allow holding the braced pose if gameplay supports sustained block. Dodge and rush: movement belongs to gameplay/controller, not duplicated in sprite placement. Knockdown holds frame 6 until recovery; ground recovery starts from a matching downed pose. Combat exit may reverse combat entry.
- Time Stop: suggested activation at frame 4; freezing the world is engine-managed. Shadow Step: relocate during frame 4 (shadow-only), then reform; handle actual displacement independently.
- Devour: use the corrected arm-continuous source only. No victim baked in. Trigger actual consumption according to current ability rules; optional impact/dissipation overlay at contact.
- Shadow Bolt: cast frame 4 includes a projectile drawn in the source; remove/mask that detached bolt in the runtime character frame or use clean casting instead. Spawn the independent 6-frame chomp loop at the hand attachment event. Keep projectile translation engine-driven; align jaw/eye anchor; stop flight loop and play shadow impact once on contact.
- Gnashing Maw: use clean cast animation with the separate standalone maw. Do not use the superseded character+maw sheet. Effect stretches forward (frames 1–2), opens (3–4), slams shut (5), dissipates (6). Suggested damage event at snap, not automatically on every frame. Anchor near caster or at selected attack origin per existing rules.
- Shadow Grasp: use the clean cast/channel loop and separately controlled tendril overlay when target range or hold duration varies. Target movement is engine-owned. Keep original approved baked variant available if useful, but avoid duplicate overlays.
- Frenzy: three separate six-frame clips, left → right → left (18 source frames). Chain through the transition poses, with one hit per strike; do not reset to idle between strikes. Trim or shorten boundary holds only after testing. The third strike is the larger finishing manifestation.
- Low-sanity idle: ambient character state, not an offensive cast. Involuntary teeth/eyes appear briefly around Alex. Can use modular effects to accent this state without making it look like a deliberate attack. Low-sanity movement and new ichor sprites were not commissioned in this batch.

## Modular effects board — row-major indices

| Index | Effect | Example integration |
|---|---|---|
| 01 | Rising claws | Uppercut or shadow claws |
| 02 | Descending claws | Heavy slash or finisher |
| 03 | Horizontal slashes | Frenzy or rush |
| 04 | Crescent sweep | Wide melee |
| 05 | Eye burst | Contact/critical feedback |
| 06 | Shadow fragments | Impacts and dissipation |
| 07 | Gnashing jaws | Devour accent |
| 08 | Tendril cluster | Grasp/channel |
| 09 | Curling shadows | Charge, ambient |
| 10 | Ground eruption | Ground-based effects where appropriate |
| 11 | Shadow streak | Rush/step trail |
| 12 | Dissipating wisps | Recovery and spell expiration |

Recommended VFX architecture: per-frame events; hand/body/ground/contact anchors; independent lifetime, opacity, scale, rotation, playback speed and front/back layer; mirroring; pooling and particle limits. For the modular board, each item is a static effect to animate procedurally, not a consecutive frame. Optional sanity-based VFX intensity: increase intermittent wisps, eyes and persistence at low sanity; cap emissions and keep silhouettes readable. Tune thresholds with current sanity system; do not alter game balance or add gameplay hazards automatically. Avoid layering the same effect over a baked equivalent.

## Complete asset inventory

| Category | Sheet | Source poses/items | Background check |
|---|---|---:|---|
| physical | `jab` | 6 | RGBA — verify edges/halo |
| physical | `cross` | 6 | RGB — extract background |
| physical | `hook` | 6 | RGBA — verify edges/halo |
| physical | `uppercut` | 6 | RGBA — verify edges/halo |
| physical | `front_kick` | 6 | RGBA — verify edges/halo |
| defense | `block` | 6 | RGBA — verify edges/halo |
| defense | `backward_dodge` | 6 | RGB — extract background |
| defense | `duck_weave` | 6 | RGB — extract background |
| states | `combat_idle` | 6 | RGBA — verify edges/halo |
| states | `combat_entry` | 6 | RGBA — verify edges/halo |
| states | `hit_light` | 6 | RGBA — verify edges/halo |
| states | `hit_heavy` | 6 | RGBA — verify edges/halo |
| states | `knockdown` | 6 | RGBA — verify edges/halo |
| states | `ground_recovery` | 6 | RGBA — verify edges/halo |
| magick | `shadow_strike` | 6 | RGB — extract background |
| magick | `shadow_claws` | 6 | RGB — extract background |
| magick | `devour` | 6 | RGBA — verify edges/halo |
| magick | `time_stop` | 6 | RGB — extract background |
| magick | `shadow_bolt_cast` | 6 | RGB — extract background |
| magick | `shadow_grasp` | 6 | RGBA — review matte/partial alpha |
| magick | `savage_rush` | 6 | RGBA — review matte/partial alpha |
| magick | `shadow_step` | 6 | RGBA — verify edges/halo |
| magick | `frenzy_01_left` | 6 | RGBA — verify edges/halo |
| magick | `frenzy_02_right` | 6 | RGB — extract background |
| magick | `frenzy_03_left` | 6 | RGBA — verify edges/halo |
| utility | `cast_clean` | 6 | RGBA — verify edges/halo |
| utility | `channel_loop` | 6 | RGBA — verify edges/halo |
| utility | `idle_low_sanity` | 6 | RGBA — verify edges/halo |
| vfx | `shadow_bolt_chomp` | 6 | RGBA — verify edges/halo |
| vfx | `gnashing_maw` | 6 | RGBA — verify edges/halo |
| vfx | `shadow_impact` | 6 | RGBA — verify edges/halo |
| vfx | `shadow_modular_board` | 12 | RGBA — review matte/partial alpha |

## Deliberately excluded

Rejected first Devour, original Savage Rush, superseded right-arm Frenzy drafts, combined Gnashing Maw character sheet (standalone VFX replaces it), and the redundant casting sheet rejected after channeling. No images from unrelated characters or earlier unapproved experiments. The two reference PNGs are not new animations and should not be reimported as new art.

All included source PNGs are copied byte-for-byte from the approved artifacts. Two sheets (Shadow Claws and Shadow Bolt cast) were recovered by original file ID after filename collisions. No new background removal or slicing has been applied.
