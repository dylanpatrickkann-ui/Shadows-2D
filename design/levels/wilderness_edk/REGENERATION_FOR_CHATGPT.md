# Wilderness EDK: art to regenerate (brief for ChatGPT)

Status: requested 2026-12-12, nothing generated yet. Why each item is needed: `INTEGRATION.md` ("Assets requiring
regeneration"). Each request has a tracked art request in `art/requests/wld_regen_*.artreq.json`. Deliver as an art
package (`design/infrastructure/art_packages.md`); the cutter keeps each piece's native resolution, so **detail drawn
now is detail kept**, and nothing will be upscaled to hide a small drawing.

## Why: target density

A room at zoom 1 on the default render scale shows 2 screen px per game px; zoom-2 rooms show 4. Each piece should be
drawn at **≥ 3 px per game px** (3 × its game height below). Example: a 330 px mature tree needs ~1000 px of drawing,
so fit **two trees per 1536×1024 image**, not six.

## Rules for every image (paste with each request)

1. Flat pure magenta background **#FF00FF** edge to edge. No checkerboard, no white, no gradient, no texture.
2. No panel borders, separator lines, labels, numbers, captions or frames.
3. Every object complete and separate: at least 48 px of clear magenta between objects and from the image edges.
   Nothing cropped by the edge unless the request says so.
4. No magenta, pink or purple tint in outlines or antialiasing (draw against a neutral idea of the background). Pink
   flowers or blossoms are fine when the request asks for them.
5. See-through gaps in foliage show the flat magenta (not white, not grey).
6. No cast shadow on the background; a small contact shadow at the base is fine.
7. Same painted style, palette and light as the approved Wilderness EDK v1 boards (soft daylight from the upper left,
   painterly 2.5D side view, slight top-down tilt so bases sit on the ground plane). Attach the named original as the
   style reference.
8. Deliver lossless PNG at the generated size. Never upscale, never sharpen, never re-crop.
9. Ordinary nature only. The magick items are conventional Imperial magick, never the Beyond (no eyes, mist horrors
   or reality tears).

## Requests, in priority order

### R1 Conifers (replaces WLD_02B, 6 trees) · `wld_regen_02b_conifers`
3 images, 1536×1024, two trees per image side by side, each ~950 px tall, base on a shared baseline ~60 px above the
bottom. Trees: tall pine (330), spruce (320), blue fir (320), spreading evergreen (300), gnarled pine (260), young
conifer (200); game height in brackets, draw shorter trees proportionally shorter. Style reference: `WLD_02B.png`.

### R2 Broadleaf trees (replaces WLD_02C, 6 trees) · `wld_regen_02c_broadleaf`
3 images, same layout as R1. Weeping willow (290), columnar tree (300), red maple (290), airy open-crowned tree (280),
rounded tree (250), multi-trunk tree (270). Previous version had pink tint in the foliage edges: none this time.
Reference: `WLD_02C.png`.

### R3 Weathered trees (replaces WLD_02D, 6 trees) · `wld_regen_02d_weathered`
3 images, as R1. Bare winter tree (300), split trunk (260), hollow snag (200), twisted old tree (280), sparse birch
(290), broken snag (150). Reference: `WLD_02D.png`.

### R4 Mixed forest trees (replaces the tree rows of WLD_02E) · `wld_regen_02e_trees`
Re-draw on flat magenta (the original was on a checkerboard) at ~2× the previous size. 12 images, 1536×1024, two trees
each: green oak, autumn oak, birch clump, golden birch, red maple, dead oak, gnarled oak, spreading oak, young oak,
pink blossom tree, white blossom tree, golden tree, red multistem, small round tree, fir, dark spruce, scots pine,
umbrella pine, narrow spruce, drooping spruce, tall pine, blue spruce, golden fir (23; the last image holds one).
Saplings, shrubs, stumps and log from that board are fine as they are. Reference: `WLD_02E.png`.

### R5 Cliffs, three rock variants (replaces the cliff panels of WLD_05A/B/C) · `wld_regen_cliffs`
3 images (one per variant A, B, C), 1536×1024, 3 columns × 2 rows, each cliff ~450 px tall: straight cliff (150), left
cliff edge (150), right cliff edge (150), terraces (130), broken cliff section (120), slope (110). Left/right edges end
cleanly so they butt against a straight section. Reference: `WLD_05A.png`, `WLD_05B.png`, `WLD_05C.png`.

### R6 Foreground framing (replaces WLD_11, 12 pieces) · `wld_regen_foreground`
7 images, 1536×1024. Images 1–6: two pieces each, ~500 px tall: left branch, branch arch, canopy edge, right branch,
hanging ivy, looping vines, hanging moss, conifer bough, foreground fern, tall grasses, flowering foreground shrub.
Image 7: the large foreground tree trunk alone (~800 px tall). These sit nearest the camera; keep silhouettes readable.
Pieces that frame the screen may touch ONE image edge (state which). Reference: `WLD_11.png`.

### R7 Near-woodland parallax strip, sets A, B, C (replaces strip 6 of WLD_14A/B/C) · `wld_regen_near_woodland`
3 images, 1536×1024, one strip each, ~420 px tall, across the full width, sitting at the bottom of the image. The top
must be a natural tree-canopy silhouette against magenta (the old strips were cut flat at the top). The left and right
ends must continue into each other so the strip repeats with no seam. No separator line under it. Set A temperate day,
B golden late afternoon, C cool misty blue-grey. Reference: `WLD_14A.png`, `WLD_14B.png`, `WLD_14C.png`.

### R8 Water surface textures (for WREP; replaces the WLD_09 swatches) · `wld_regen_water_textures`
2 images, 1024×1024, **seamless in both directions** (opposite edges match exactly), viewed from slightly above,
filling the whole square (no magenta, no banks): calm pond water, flowing river water (current running left to right).
Subtle highlights only; no objects, lilies, rocks or foam. Reference: `WLD_09.png` (colour only).

### R9 (optional) Imperial magick trees (WLD_13 row 1) · `wld_regen_magick_trees`
2 images, as R1: looping tree (300), warped conifer (300), floating birch (300), luminous trunk (320). Same rules;
magick, not Beyond. Reference: `WLD_13.png`.

## Later, with WREP (not needed yet)

Foam/shoreline edge strips, ripple rings, footstep splashes, waterfall and cascade loops (6–8 frames, real alpha),
caustic overlay, and soft glows/pollen/fog wisps with real transparency. Requested when WREP Phase 2 starts.

## After delivery

Put the images in one zip with an `art_package.json` (or hand them to Claude), then `./shadows art import <zip>`.
Claude cuts them, keeps the same runtime ids (rooms do not change), and reports the new densities against this brief.
