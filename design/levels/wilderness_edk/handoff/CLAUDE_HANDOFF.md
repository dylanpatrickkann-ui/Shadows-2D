# Integration handoff — Wilderness EDK

## Objective
Turn the approved 25-board library into a reusable, optimized environment kit without changing character art, painted location backgrounds, or unrelated levels. Preserve the illustrated detail and subdued woodland palette. Use the current engine's established asset pipeline; inspect it before making changes. The source project guide describes room-local x/y, y increasing toward the camera, z for height, 32 px per unit, bottom-centre feet pivots, background layers -10 through -1 with parallax 0–1, and environment sprites historically drawn at ~2× and displayed at scale 0.5. These values are historical; reconcile with the upgraded resolution and current camera before setting runtime scales.

## A. Ingest and extract
- Use the inventory and art requests to map each board to a working extraction job. Do not assume equal-size cells. Check image extents, actual gaps, white panel borders and occasional overlapping outlines. Split by panel/row and manually correct boundaries where needed. For irregular manifests with no items, enumerate manually from actual art. Preserve reading order and record crop bounds, source board and stable ID for every accepted asset.
- For magenta backgrounds, use tolerance-aware masks with edge decontamination, not a hard exact-color delete. Inspect thin twigs, foliage holes and purple magickal accents; protect intentional internal purple areas. Remove white separators without deleting white bark, snow or foam. For baked checkerboards, use background-connected segmentation and careful alpha matting; never globally remove white/gray (birches, flowers, rocks and fungi would be damaged). If extraction is poor, report and request replacement art rather than silently degrading it.
- For WLD_12 glows, dandelion fluff and fog, original alpha cannot be uniquely recovered from RGB. Use separate grayscale masks/emissive textures, procedural gradients or replacement art where appropriate; do not retain pink fringes. Keep premultiplied/straight alpha consistent with the engine.
- WLD_01: crop the nine square materials, correct edges and verify a 3×3 repeat preview. Generate transition masks or blends using current floor rendering. Do not bake individual 32 px tile files if current renderer can sample an atlas region at native detail.
- WLD_10 path art is a decorative overlay, not guaranteed seamless or truly top-down; keep feet-depth perspective and blend with ground. WLD_05 cliffs need modular join tests. Do not assume a painted slope is walkable; represent topology with actual engine geometry/exits. Water bank pieces may include baked water (see WREP).
- Keep original native-resolution boards outside runtime resource scans. Trim transparent padding but preserve pivot offsets and atlas padding/extrusion appropriate to filtering and mipmaps. Do not arbitrarily upscale low-resolution crops. For large assets, favor high-quality source retention and measured display scale; request larger replacement art only if needed after review.

## B. Registration and placement
Use existing naming rules (`<prefix>_<section>_<NN>` in the supplied guide), or current equivalent. Suggested family prefix `wld`; reserve IDs deterministically and register once. Map provisional `todo_` names to real IDs only after extraction. Update atlas metadata, registry, schema generator if needed and validation pack together. Record native dimensions, render size, anchor/pivot, collision footprint, tags, foreground/background designation, atlas page and source crop. Example tags: biome=temperate, type=tree, season=autumn, magick=ordinary, traversal=solid. These metadata names are suggestions, not engine schema fields.

| Family | Placement and collision recommendation |
|---|---|
| Ground / trail decals | Floor plane, no collision; use tiling/blending rather than depth-sorted sprites |
| Trees | Ground pivot at trunk/root center; collide only with trunk footprint, not canopy |
| Shrubs and brambles | Base pivot; low greenery decorative by default, dense barriers opt-in |
| Rocks and cliffs | Base footprint; big rocks solid, cliffs represented with explicit boundaries/exits; arch opening stays traversable if intended |
| Logs/stumps | Base footprint; small debris non-solid; large obstacles individually marked |
| Water | Explicit region/mask and traversability; bank art does not define water collision |
| Fences/bridges | Narrow collision along rails; walkable bridge deck only where engine supports it; otherwise use exits/flat crossings |
| Foreground | Camera overlay or foreground prop, no collision; fade if obscuring critical gameplay if supported |
| Effects | Non-solid; emitters managed independently from art |
| Magickal anomalies | Same placement rules as normal equivalents; no automatic sanity damage or Beyond classification |

Scale props relative to the actual current character height, not relative to sheet cell size. Suggested world heights in units for tuning: mature tree 5–10, sapling 1–3, shrub 0.5–2, small rock 0.25–1, boulder 1–3. These are proposed ranges, not canonical measurements. Large tree canopies can extend above room framing. Use per-asset review; do not force equal heights across all trees.

## C. Parallax (WLD_14A–C)
Extract each of the six strips separately at full native width. Preserve intentional bottom/edge crops. Remove pink sky/gutters, repair matte spill and inspect seams in horizontal scroll. Blend overlaps or create distinct transition segments if ends do not match; no mandatory repetition of conspicuous mountains. Use a separate sky layer from the existing renderer. Initial tuning values (not schema additions):

| Strip, top to bottom | Suggested parallax | Example layer |
|---|---:|---:|
| Snow peaks | .08 | -9 |
| Rocky mountains | .18 | -8 |
| Rolling hills | .32 | -7 |
| Deciduous treeline | .50 | -6 |
| Conifer treeline | .65 | -5 |
| Near woodland edge | .85 | -4 |

Use whichever strips fit the biome; not all six are required simultaneously. Match the existing camera interpretation of parallax and use current backdrop APIs. Align baselines to the room back edge and scale to avoid gaps. Mix sets sparingly to preserve atmospheric lighting; A temperate, B golden, C cool misty ordinary weather. Never interpret ordinary fog as a Beyond incursion.

## D. Particle emitters
Implement via the existing effect system or a shared lightweight emitter; these are proposed defaults for prototype testing, not hard budgets. Use delta-time motion, seeded variation where useful, spawn culling, pooling, caps and quality levels. Avoid huge baked animations.

| Emitter | Starting tuning |
|---|---|
| Falling leaves | 1–3/s per active screen; drift with wind, rotate, lifespan 4–8 s |
| Pollen | 3–8/s; tiny sprites, slow drift, low alpha, 3–6 s |
| Fireflies | 6–16 active at night; slow wandering and pulsing glow |
| Ground fog | 2–5 broad drifting masks; slow movement; low alpha; do not obscure combat |
| Wind gust | Brief burst of leaves/seeds, local direction, reuse pooled particles |

Scale and caps should be measured on target hardware. Use shader/procedural glows rather than large sprite sheets; provide disable/low settings. Separate normal weather fog from future BYD effects.

## E. Demo room and acceptance
Build one disposable or explicitly designated wilderness test room, using the current valid level schema. Demonstrate dirt path through a forest clearing, trees at several y depths, shrub/rock/log obstacles, foreground canopy, mixed parallax, optional shallow water bank and mild wind effects. Keep navigation/dash space and NPC interaction clear; existing guide suggests at least 320 px arena floor width and 48 px clearance around interactables. Do not modify story progression to test this kit. Validate level and registry against live schema. Test collisions (including canopy pass-behind), camera panning, atlas bleed, transparency fringes, repeated tiles, background seams and effect culling; compare memory/load/frame time against a comparable baseline scene on the same hardware/settings. Check load errors and report actual measurements rather than claiming a target FPS without testing.

## F. Delivery back to the author
Provide extracted-asset inventory (accepted/rejected/manual fixes), mapping from source sheets to runtime IDs, preview contact sheets, changed paths, test results and performance before/after. Document any art requiring regeneration. Keep source sheets external to runtime and discuss any Git cleanup separately. Do not push unrelated changes or delete existing art. WREP is a separate engine task with an incremental implementation plan. Beyond terrain (BYD) is not part of this kit.
