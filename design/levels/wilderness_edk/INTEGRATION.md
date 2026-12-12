# Wilderness EDK v1: integration record (2026-12-12)

Source: `City_of_Shadows_Wilderness_EDK_v1.zip` (25 approved boards, inventory, 25 art requests, `CLAUDE_HANDOFF.md`,
`WREP.md`). The kit's documents are filed unchanged in `handoff/`. Branch `wilderness-edk-integration`.

## Approval and provenance

- Approval statement: the kit README ("Art approval: complete.") and the author's request of 2026-12-12 to integrate
  "the approved artwork". Recorded in the package manifest and `art/source/wilderness_edk_v1/PROVENANCE.json`.
- All 25 boards matched the inventory checksums and dimensions byte for byte. Originals promoted unchanged by
  `./shadows art approve wilderness_edk_v1 --yes` to `art/source/wilderness_edk_v1/` (outside every runtime scan; the
  dist build copies only atlases the page references).
- Every accepted piece: `asset_map.csv` (board, runtime id, kit, crop rect on the board, logical size, frame density,
  role, collision guidance, manual fixes). Reproducible manifests: `art/requests/wilderness_edk_v1.board_atlas.json`
  (package kits) and `art/requests/wilderness_derived.board_atlas.json` (derived kits, written by
  `tools/derive_wilderness.py`).

## Pipeline used (current, not the historical guide)

| Step | Current convention used |
|---|---|
| Ingest | art package (`shadows2d.art_package/1`) → `./shadows art import` (staging, QC, contact sheets) → `art approve` |
| Cutting | `tools/build_board_atlas.py` kits, magenta soft key / backdrop matte, per-piece erase boxes |
| Atlases | lossless WebP, `APAD` 4 px transparent padding per frame (no bleed under filtering), shelf-packed, ≤ 4096 |
| Scale | per-frame density `res` (atlas px per logical px), logical sizes against Evan 68 px; render scale 2 |
| Runtime | kits im 25–36 in `KITS_12`, level-scoped loading through the asset manager (room needs walk the room data) |

The historical "draw at 2× and display at 0.5" rule was not used: frames carry their own density instead.

### Tool changes (all opt-in; every existing manifest rebuilds byte-identically: `./shadows build`, 28 targets, no diff)

- `build_board_atlas.py` kit option `native_max`: each piece keeps its **native source density** up to the cap (4 =
  render scale 2 × zoom 2). Coarser pieces are never upscaled; denser pieces are area-reduced to exactly the cap. Exact
  scale 1 copies the matted crop without resampling.
- Source option `holes` (backdrop matte): see-through gaps in foliage on the near-white boards (WLD_02E, 04, 07)
  that the flat-region test missed. Neutral, flat, bright components whose surroundings are not bright paint; per-piece
  `matte_opts: {"holes": false}` protects white subjects (birches, white clover, anemone, cream blossoms).
- Source option `despill_edge`: magenta baked into opaque outline pixels of the re-cropped low-resolution boards
  (02B–02D) is pulled to neutral within 3 px of the silhouette.
- Kit frames may carry `pivot`, `footprint`, `collision` metadata (placement guidance, not collision by itself).
- `art_ingest.py` passes `holes` / `despill_edge` from the package; `build_graph.py` runs `derive:wilderness` before
  `atlas:wilderness_derived`. Derived PNGs are generated, not committed (`.gitignore`).

## Runtime atlases

| Kit | im | Frames | Atlas px | File MB | Decoded MB | res min / median / max |
|---|---:|---:|---|---:|---:|---|
| wld_trees_kit | 25 | 56 | 4072×1043 | 4.16 | 16.2 | 0.73 / 1.00 / 1.99 |
| wld_undergrowth_kit | 26 | 100 | 4092×536 | 2.28 | 8.4 | 2.10 / 4.00 / 4.00 |
| wld_rocks_kit | 27 | 36 | 3839×533 | 2.00 | 7.8 | 1.18 / 2.48 / 3.62 |
| wld_cliffs_kit | 28 | 18 | 3837×388 | 1.50 | 5.7 | 0.91 / 1.37 / 1.98 |
| wld_debris_kit | 29 | 21 | 4075×279 | 0.96 | 4.3 | 2.05 / 4.00 / 4.00 |
| wld_trail_kit | 30 | 18 | 3997×473 | 1.58 | 7.2 | 1.81 / 2.66 / 4.00 |
| wld_water_kit | 31 | 18 | 3947×390 | 1.39 | 5.9 | 2.28 / 3.47 / 4.00 |
| wld_foreground_kit | 32 | 12 | 4082×551 | 1.66 | 8.6 | 1.11 / 1.62 / 1.88 |
| wld_magick_kit | 33 | 12 | 3958×511 | 1.69 | 7.7 | 1.05 / 3.34 / 4.00 |
| wld_ground_kit | 34 | 20 | 3986×596 | 3.00 | 9.1 | 3.32 / 3.99 / 4.00 |
| wld_parallax_kit | 35 | 21 | 3027×1440 | 5.35 | 16.6 | 1.00 / 1.46 / 1.91 |
| wld_particles_kit | 36 | 32 | 1081×40 | 0.03 | 0.2 | 4.00 |
| **Total** | | **364** | | **25.6** | **97.6** | |

Split by family so a room only decodes what it uses (each kit is fetched when a room first needs one of its frames).
291 pieces from the boards, 73 derived. Memory is set by the source art itself: nothing was upscaled, and the cap only
removes detail no current room can display.

## Families, placement and collision

| Family | Ids | Placement / collision as authored |
|---|---|---|
| Ground | `wld_ground_*` (9 tiles, integer logical width 95, seamless) | `{"sprite", "floor": true}` |
| Transitions | `wld_decal_trail_*` (repeat_x bands), `wld_decal_patch_*` (soft patches) | background entries painted over the floor tile (current floor renderer = one tile) |
| Trail decals | `wld_path_*` (WLD_10 paths, ruts, roots, stepping stones) | background entries; perspective art, not seamless |
| Trees | `wld_tree_*`, `wld_sapling_*` | prop, pivot = trunk base, `solid` with a trunk-only `footprint`; canopy never collides |
| Shrubs, flowers, grass, fungi, vines | `wld_shrub_*`, `wld_bramble_*`, `wld_under_*`, `wld_flower_*`, `wld_grass_*`, `wld_seedling_*`, `wld_fungi_*`, `wld_vine_*`, `wld_groundcover_*` | decorative; dense brambles marked `optin_solid` |
| Rocks / cliffs | `wld_rock_{a,b,c}_*`, `wld_cliff_{a,b,c}_*` | rocks solid by base (small cluster and arch decorative; arch opening stays traversable); cliffs need explicit colliders/exits |
| Debris | `wld_debris_*` | large logs/stumps solid, small debris decorative |
| Boundaries | `wld_trail_*` (fence, wall, signpost, cairn, footbridge, log crossing, steps) | narrow rail footprints; bridges/steps non-solid (no walkable deck in the engine; use exits/flat crossings) |
| Water | `wld_water_*` (static, `baked_water`) | art only; water collision is an authored collider/region (WREP) |
| Foreground | `wld_fg_*` | near-camera props (high `pos.y`, `elev` for hanging canopy), never solid |
| Magick | `wld_magick_*` | conventional Imperial magick only (tags `imperial_magick`, `not_beyond`); same rules as the ordinary equivalent, no sanity or Beyond behaviour |
| Parallax | `wld_px_{a,b,c}_*`, `wld_sky_{a,b,c}` | motion layers: `travel_factor 0`, `camera_factor = 1 − parallax` (.92 .82 .68 .50 .35 .15), repeat_x; sky = separate static layer |
| Particles | `wld_fx_*` | ambient emitter sprites (`design/rules/ambient-effects.md`) |

Heights are tuning estimates against Evan 68 px (~39 px/m): mature trees 230–330, saplings 70–100, shrubs 30–50,
flowers 12–30, boulders 58–66, monolith 130, cliffs 110–150. Per asset, not equalised.

## Demonstration level `test_wilderness` (title menu "Test: Wilderness kit")

Generator `tools/layout_wilderness.py` (through `generated_guard`). Disposable test content: no flags, items, story or
progression. Camera follow, zoom 1.

- `wild_clearing` (set A, day): sky + 5 parallax strips, grass floor, trail band, dirt/litter/moss/mud/gravel patches,
  a side path decal, 7 back-row trees, 3 mid, 2 front (canopy pass-behind verified in captures), boulder, log, stump,
  dense brambles, fence + end, signpost, shrubs/ferns/flowers, a pond bank with lily pads and an explicit blocked
  collider, foreground ferns, grasses and a hanging branch, falling leaves + pollen + seeds with wind gusts.
- `wild_mist` (set C, dusk): 4 strips, moss floor, rocky/dirt patches, litter trail, cliff edge with an explicit
  boundary collider, crag, spruces, hollow snag, mossy stump, luminous fungi (Imperial magick, lit by a soft room
  light), ordinary ground fog (existing room fog, lowered alpha), fireflies (procedural glow) and seeds.
- Arena floor between the trail band and the front row exceeds 320 px; nothing interactive is placed (no NPCs).

Captures (render scale 2, F9 collision overlay in two of them) were reviewed during integration; regenerate with
`tools/screenshot_level.py` and the shots in this folder's history.

## Measurements (headless Chrome, render scale 2, software canvas: compare rows, not target-hardware numbers)

`S2D_RENDER_SCALE=2 python tools/perf_wilderness.py` (fresh page per scene, cold cache):

| Scene | Load ms | Frame median / p95 ms | Draw ms | Ambient ms | Room art file MB / decoded MB | Missing / late |
|---|---:|---:|---:|---:|---:|---|
| wild_clearing (emitters on) | 712 | 14.5 / 17.4 | 14.5 | 0.17 (41 live) | 22.4 / 84.2 | 0 / 0 |
| wild_clearing (emitters off) | 1211 | 13.8 / 15.7 | 13.5 | 0 | 22.4 / 84.2 | 0 / 0 |
| wild_mist | 1280 | 31.6 / 35.9 | 32.1 | 0.20 (16 live) | 22.6 / 84.5 | 0 / 0 |
| baseline residential_street (L1) | 10 | 0.4 / 90.2 | 0.3 | – | 11.4 / 184.7 | 0 / 0 |
| baseline boulevard (L3, zoom 1) | 684 | 0.1 / 0.4 | 0.1 | – | 5.0 / 62.9 | 0 / 0 |
| baseline skyrail_day (res-4 parallax) | 768 | 22.7 / 32.8 | 23.0 | – | 10.1 / 86.4 | 0 / 0 |
| baseline L5 train cabin (motion layers) | 1127 | 0.2 / 0.5 | 0.1 | – | 5.6 / 175.7 | 0 / 0 |

Breakdown (draw, same harness): clearing = parallax motion layers ~9 ms + trees ~7 ms + other props ~3 ms; mist = room
lighting pass ~18 ms + motion layers ~7 ms + props ~5 ms + fog ~3.5 ms. Changing `imageSmoothingQuality` makes no
difference: the cost is software fill of scaled, smoothed draws each frame. Baselines that draw one cached backdrop or
1:1 frames cost almost nothing here; the Skyrail room (scaled parallax every frame) costs as much as the clearing, so
this is the engine's current per-frame resampling path, not something specific to this kit. Load and decoded memory are
in the range of existing exterior rooms. "Decoded" = the room's own needs (kits, casts); shared atlases excluded.

Optimisation options, not done (they change the renderer for existing rooms and need their own regression pass):
pre-scale motion-layer and large prop frames once to device resolution and blit 1:1; bake non-moving far strips into
the cached backdrop; skip the lighting pass where `ambient` is near white.

## Extraction problems found and how they were handled

| Problem | Boards | Handling |
|---|---|---|
| Pale 1–3 px crop leftovers on board edges | 02B, 02C, 02D, 05B | edge erase boxes |
| Neighbour roots inside the read margin (horizontal stray lines above bottom-row trees) | 02B, 02C (and generally) | erase boxes for other pieces' rects in each piece's margin |
| White panel separators / borders | 05A–C, 06, 01 | detected long white runs → erase boxes (white bark, foam and blossoms untouched) |
| Baked checkerboard visible through canopy gaps | 02E, 04A–D, 07A–C | `holes` keying; protected white subjects keep their gaps as drawn |
| Magenta baked into foliage outlines (low-res composite) | 02B, 02C (columnar tree, willow worst) | 3 px edge despill; interior pink tint remains |
| Purple/pink rim on water edges, pink fringe on calm/rapids swatches | 09 | kept as static decor; flagged for WREP replacement |
| Close or overlapping objects | 02E rows 1–2, 06 (logs), 07C (vines), 10 | valley splits, `keep: main`, erase boxes |
| Fragments of the row above along the top edge | 07C, 04D | rects start below the fragments |
| Near-woodland strips cropped flat at the top (an opaque band) and separator lines at their bottom | 14A, 14B, 14C | strips extracted but not used in the demo; see regeneration |
| Strip ends do not match | 14A–C | ends cross-faded over 12 % (premultiplied); colour step at the wrap 141 → 46 worst (snow peaks A), 7–40 typical |
| Ground squares only "seamless in intent" | 01 | half-period cross-fade; wrap step now equals the interior step (e.g. dirt 14.2 vs 14.3) |
| Glows, pollen, fog wisps have no recoverable alpha | 12 | not used; procedural glows, existing fog atlas |
| Dandelion fluff pink halos | 12 | hue neutralised, alpha kept |

Rejected: WLD_02E "great oak" (near-duplicate design of WLD_02A old oak, which is the larger source). Other WLD_02E
trees are kept as seasonal/size variants. All other listed items were accepted.

## Assets requiring regeneration (or replacement)

Measured against what the demo zoom needs (render scale 2 × zoom 1 = density 2; zoom 2 rooms need 4).

1. **Trees, priority.** 56 tree/sapling frames are below density 2; 27 are below 1 (drawn coarser than one source px
   per logical px): all of WLD_02B and 02C, most of 02D and the WLD_02E tree rows. Regenerate 02B–02D at ≥ 3× and
   02E trees at ≥ 2× their current pixel height, on flat magenta (not checker), one tree per cell with real gaps.
   WLD_02B/02C also need clean edges (magenta is baked into outlines).
2. **Cliffs and foreground.** All 18 cliff frames (0.91–1.98) and all 12 foreground frames (1.11–1.88): regenerate at
   ~2× for zoom-1 use, ~3× for zoom 2.
3. **Parallax.** Near-woodland strips (all three sets): need a transparent canopy silhouette top and no separator line.
   All strips are density 1.0–1.9; fine for far haze at zoom 1, soft in zoom-2 rooms. Snow-peak and rocky-mountain
   strips would benefit from art designed to repeat (the cross-fade shows a soft ghost over 12 % of the width).
4. **Water (WREP-01..08).** Seamless surface textures, foam, ripples, splashes, waterfall loops with real alpha; the
   WLD_09 calm/rapids swatches are not seamless and carry magenta fringe. Bank pieces are usable as static decor.
5. **Particles (optional).** Glows, pollen and fog wisps with real alpha (or keep the procedural versions).
6. Minor: magick trees (looping tree, warped conifer, floating birch, luminous trunk) are density ~1.1; regenerate
   at 2× if they will be used in close shots.

## Changed paths

New: `art/source/wilderness_edk_v1/` (originals + provenance), `art/atlases/prototype/wld_*_kit{.json,_atlas.webp}`
(12 kits), `art/requests/wilderness_edk_v1.board_atlas.json`, `art/requests/wilderness_derived.board_atlas.json`,
`art/sheets/wilderness_edk_v1/` (frames.json, contact sheets), `art/sheets/wilderness_derived/` (previews, report;
PNGs generated), `content/levels/test_wilderness/`, `engine/shared/ambientfx.js`, `engine/shared/ambient_presets.json`,
`tools/derive_wilderness.py`, `tools/layout_wilderness.py`, `tools/perf_wilderness.py`, `design/rules/ambient-effects.md`,
`design/levels/wilderness_edk/` (this record, `asset_map.csv`, `WREP_PLAN.md`, `handoff/`),
`design/handoffs/wrep_water_phase1.handoff.json`.

Changed: `engine/prototype/index.code.html` (+ built `index.html`): kits im 25–36, ambient glue, `test_wilderness`
wiring and title button; `tools/build_board_atlas.py`, `tools/art_ingest.py`, `tools/build_graph.py`,
`tools/proto_map.py`; `tests/regression/fog.js` (the "no shipped room has fog" probe skips the designated test level);
`design/rules/content-format.md`, `design/infrastructure/art_packages.md`, `art/README.md`, `INTEGRATION_QUEUE.md`,
`.gitignore`, `content/generated_ledger.json`. No character art, painted backgrounds, story levels or existing atlases
changed. No source art deleted, no history rewritten.

Brief for ChatGPT with copy-paste rules and one tracked art request per item: `REGENERATION_FOR_CHATGPT.md`,
`art/requests/wld_regen_*.artreq.json`.

## Open author decisions

- Regenerate the assets listed above (and in which order), or accept the current densities for zoom-1 rooms.
- Whether to optimise per-frame resampled layers in the renderer (affects existing rooms; separate task).
- Where wilderness rooms appear in Book One (none planned in this task; the kit is library material).
- WREP Phase 1 go-ahead (handoff written, nothing implemented).
