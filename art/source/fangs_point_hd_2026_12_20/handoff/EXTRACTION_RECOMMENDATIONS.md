# Source extraction and visual QA

## File and crop contract

1. Verify `SHA256SUMS.txt` from archive root (SHA-256 for all 47 source PNGs). Keep source files unmodified; work on derived copies only. Preserve RGBA. Original dimensions range from 1199x1312 to 2172x724 (see manifests).
2. `FRAME_CROPS.json` and `FRAME_CROPS.tsv` identify every main alpha-connected component by reading order, with a proposed name, `opaque_core_bbox_xyxy` and `suggested_crop_xyxy`. The coordinates are **original PNG px, x0/y0 inclusive and x1/y1 exclusive**. A core threshold of alpha >= 128 was used to locate silhouettes; suggested crops expand by 6 px inside the source. All 47 sheets yielded the expected number of primary components. **These are seed rectangles**, not finalized masks: inspect disconnected tiny accessories, curls, translucent edges and contact objects as relevant. Expand if necessary, avoid capturing neighbor pixels, then add transparent padding after extraction. Do not apply a hard alpha-128 cutoff to sprite art.
3. For the two flagged Emera rail-climb frames (`reach_b`, `grip_b`), the padded crop intersects a neighboring core component. Use component-aware selection/masks and inspect visually; a rectangular crop alone is not safe. Other sheets can still have near-zero-alpha bleed or disconnected details; inspect all.
4. Clean low-alpha matte in derived sprites. The PNG viewer may show a dark/brown vignette even where alpha is almost zero. Test on black, white, mid-gray, actual dock plate, and bright sky. Remove saturated red/yellow/magenta fringe where alpha is very low, without erasing hair/antialiasing or holes inside rings/railings. Preserve straight RGBA unless the runtime requires premultiplication; premultiply once at the correct stage. Avoid destructive universal color-keying on HD sheets.
5. Three prominent matte issues from alpha statistics (outside a 10px radius of alpha>=128 silhouettes):
   - `sophetia_seal_inscribe_hd`: outside-region 99th-percentile alpha 28/255; clean matte/checker/vignette.
   - `sophetia_compassionate_aid_hd`: zero fully transparent pixels; outside median 11/255, p99 34/255. Clean background residue carefully and preserve edge detail.
   - `fp_hostage_release_drive_cast_hd`: only 0.63% fully transparent; outside p99 11/255. Clean background before atlas packing.
   - Check low-alpha tinted fringes on portraits, paired drag/boarding, grip-break, deckhouse and rail holes as noted per sheet.
6. Never blindly slice equal cells. Examples: Sophetia dash frame 3 and KO frame 5 cross nominal column boundaries, her rest and aid sheets cross row boundaries, equipment open book crosses columns, Evan railing frame 6 starts above nominal row 2. The crop manifests reflect actual major silhouette bounds.

## Registration and scale

- Use existing branch convention and runtime actor scale; the current draft references Evan at 68 logical pixels, Emera standing 64 and throw 62 in wide stance. Use canonical actor scale/head/torso dimensions; do not resize each frame to its bounding-box height (kneeling, aerial, side poses must retain differences). Sophetia is dignified, mature, comparable adult height; verify relative heights visually. Maintain existing source/art registry IDs if possible and validate on actual 2.5D depth plane. Match build density to camera zoom; target source-density >=4 where available and use density 6 for close zoom-3 shots when feasible. Do not upscale aggressively just to report a density.
- Register common feet/root anchor for locomotion and facing. For crouch, kneel, prone and airborne, preserve pose-specific root or height offsets, avoiding double application of jump offsets. On rail/hostage interactions use per-frame contact anchors instead of just feet.
- Each normalized frame should share its actor's animation coordinate system; keep trimmed rect offsets and pivot metadata, not visibly rescaled sprite frames. Use transparent atlas padding/extrusion as renderer expects.
- Inspect frame playbacks at actual runtime timing and camera zoom. Some approved sequences contain closely related silhouette repeats (e.g. drag/escort and rail climb); tune frame holds and contact motion if required, but do not regenerate approved art silently.
- Labels in crop manifest are suggested descriptive names, not guaranteed current registry IDs. Maintain exact existing IDs for upgrades; add aliases/mappings for new cinematic pose identifiers. Never import `FRAME_CROPS.json` as `art_package.json`; convert to actual importer schema and approved status string based on repo conventions.

## Sophetia palette lock — Dec 19 master

The reference is at `art/source/2026-12-19_sophetia_hd_design_master_v1.png` (SHA-256 7b22f6a026d91be5ba91f2b5d700efef9c2dbcdd77b2517c73a2cbd63c59b9bb). Do not redraw it. These sampled swatches describe lighting anchors, not flat flood fills.

| Material | Shadow | Base | Highlight |
|---|---|---|---|
| Outer slate-charcoal cloak | #29232C | #362D35 | #50424C |
| Warm chestnut-charcoal inner robe | #422D2C | #5E403F | #6E4C4A |
| Ivory linen | #CD9C80 | #EFBC9D | #F8CBAC |
| Silver-grey hair (overall silver, not blonde/brown) | #7A5A57 | #C2968D | #FCE2BD |
| Mature warm skin | #B86C50 | #EA9A71 | #EFA37B |
| Antique gold | #A86D45 | #D5894A | #F6C080 |
| Worn brown leather | #2A1C19 | #452D27 | #65443A |
| Onyx | #0B0909 | #161212 | #1E1D1A |

Sophetia's loose swept bun and wisps, mature face, earrings, twin brooches & cords/tassel, embroidered cloak, ivory center panel, belt and decorated book, flat shoes and distinct rings are design invariants. Verify near gold sun-ring and other black oval onyx ring placement in close-up; avoid unintentional mirrored accessories. Her expression/pose should not turn into an elderly caricature or youthful model. Some sprites have lighting or garment-fold differences; prioritize coherent identity and correct color under scene lighting.

## Prop/FX exceptions and compositing caveats

- Wrench is in-hand on first three throw frames. Hide separate prop while that art is displayed; from release onward spawn the registered compatible wrench, adjusting orientation/scaling only if needed. Baked throw wrench looks steel; registered wrapped handle is a variant. Keep contact timing.
- Evan railing frames 3–5 have small baked metal segments between fists. Align the separate foreground rail behind the fists/bar, or selectively remove only those bar pixels in derived art; never remove any fingers. Anchor at hand midpoint while hull rotates, not feet. Keep reach/hang frames with open space.
- Held book intentionally integrated in book ritual and seated reading poses. No duplicate book prop in those frames. Equipment board has independent rings/books for inventory/detail; inspect transparent inner holes and don't infer precise in-world physical scale from sheet cell size.
- Ship master includes drives/rail/cabin/cargo as an assembled reference; do not render master plus separate drive/cabin overlays simultaneously. Use bare hull for runtime assembly.
- Bare hull has optional secondary rose fin decoration not in master; retained by damage hull, accepted as a minor variation. Cabin top roof fittings differ slightly from master; align to real footprint, prefer matching overhead master if exact view matters. Railing gate is larger than opening relative to post height; fit by adjusting segment spacing and anchors rather than stretching actor scale.
- Drive repaired-state lengths differ slightly; align barrel, front pipes, bronze bands and emitter, not raw bbox center (open hatch shifts bounds). Never recenter state swap based only on sprite trimming.

## Acceptance checks

- All sources hash-identical; all cuts visually inspected with transparent checker and contrasting backdrops.
- No cropped hair, hems, shoes, fingers, rims or railing holes; no halo.
- Same character scale, no unnecessary costume change, consistent grounding/facing; verify contact poses assembled together, not only on sheets.
- Review zoomed motion, grab and release sync, rail/hand occlusion, ship assembly and all drive state switches. Check skip/abort restoration and memory budget. Resolve remaining draft issues separately rather than marking this raw-art batch runtime-complete.
