# Imperial Encampment EDK v1 (EDK-02): integration record (2026-12-12)

Source: `EDK-02_Imperial_Encampment_Claude.zip`: 43 boards, 283 static entries, 66 effect frames, inventories, art
requests and the upgraded Evan reference. The kit's documents are filed unchanged in `handoff/`. Branch
`edk02-imperial-encampment`, built on `wilderness-edk-integration` (EDK-01, PR #27, not yet merged: this branch needs it).

## Approval and provenance

- ENC-01–16 and ENC-18 are approved in the handoff; ENC-17A/B are `accepted_for_reuse`, and the author's EDK-02 brief
  (section 8) directs their use as midground/far compositions. Recorded per file in the package manifest.
- All 43 boards matched `sheet_inventory.csv` (SHA-256 and size) byte for byte; promoted unchanged by
  `./shadows art approve imperial_edk_v1 --yes` to `art/source/imperial_edk_v1/` (+ `PROVENANCE.json`), outside every
  runtime scan. The dist build copies only the atlases a page references.
- Reproducible chain: `tools/imperial_edk.py package <artwork dir>` (reviewed crops `crops_reviewed.json` + scale rules)
  → `./shadows art import build/edk02_package` → `art approve` → `art/requests/imperial_edk_v1.board_atlas.json`
  (`./shadows build` rebuilds the atlases from it). `tools/imperial_edk.py map` writes `asset_map.csv` and
  `asset_index.json`.

## What was built

| Kit | im | Frames | Atlas px | File MB | Decoded MB | res min / median / max |
|---|---:|---:|---|---:|---:|---|
| imp_tents_kit | 37 | 37 | 4045×1927 | 6.6 | 31.2 | 2.1 / 3.0 / 4.4 |
| imp_shelters_kit | 38 | 12 | 4051×822 | 3.2 | 13.3 | 2.4 / 3.2 / 4.5 |
| imp_fort_kit | 39 | 27 | 3977×1440 | 5.7 | 22.9 | 2.6 / 3.7 / 6 |
| imp_military_kit | 40 | 12 | 4072×888 | 2.7 | 14.5 | 5.8 / 6 / 6 |
| imp_vehicles_kit | 41 | 12 | 3908×751 | 2.4 | 11.7 | 4.1 / 6 / 6 |
| imp_furniture_kit | 42 | 27 | 3840×839 | 2.7 | 12.9 | 5.1 / 6 / 6 |
| imp_medical_kit | 43 | 21 | 4057×725 | 2.3 | 11.8 | 4.0 / 6 / 6 |
| imp_kitchen_kit | 44 | 30 | 4034×694 | 2.4 | 11.2 | 4.2 / 6 / 6 |
| imp_storage_kit | 45 | 27 | 3547×276 | 0.8 | 3.9 | 6 |
| imp_domestic_kit | 46 | 18 | 4067×594 | 2.0 | 9.7 | 4.1 / 6 / 6 |
| imp_lighting_kit | 47 | 18 | 2540×381 | 0.7 | 3.9 | 3.0 / 6 / 6 |
| imp_heraldry_kit | 48 | 18 | 3974×627 | 1.8 | 10.0 | 3.0 / 5.1 / 6 |
| imp_ruins_kit | 49 | 12 | 3800×741 | 2.4 | 11.3 | 2.9 / 6 / 6 |
| imp_parallax_kit | 50 | 12 | 4073×611 | 2.2 | 10.0 | 1.4 / 1.6 / 1.8 |
| imp_fx_kit | 51 | 66 | 4085×685 | 1.9 | 11.2 | 4.9 / 6 / 6 |
| imp_icons_kit | 52 | 23 | 4012×911 | 3.2 | 14.6 | 5.6 / 6.9 / 7.4 |
| **Total** | | **372** | | **43.0** | **205** | |

Lossless WebP, 4 px transparent padding per frame, shelf-packed ≤ 4096. Each piece keeps its native source density up to
the kit cap (6 = render scale 2 × zoom 3, the interior zoom range in `camera-and-interior-scale.md`; 4 for the far
clusters; 8 for icons), never upscaled. Small props were drawn very large on the boards, so the cap is what keeps them
cheap: a 0.12 m cup is 4.7 logical px and 28 atlas px, not the 150 px of its cell. Kits are level-scoped: a room decodes
only the kits whose frames it names.

Ids: `imp_<family>_<name>` (stable; families tent, canvas, bed, belong, hearth, kitchen, cook, food, store, drink,
vehicle, med, fort, mil, shelter, furn, dom, light, banner, shrine, ruin, cluster, fx, icon). The handoff id
(`edk02_encXXx_*`) is kept on every frame as `asset`. Every handoff asset is accounted for in `asset_map.csv` (283
static + 66 FX + 23 icon rows = 372).

## Processing

- **Crops.** Background segmentation per board (magenta mask, components grouped to the inventory's item count by area,
  detached parts attached to the nearest item within 70 px), then every board reviewed on numbered overlays. Rects are the
  union of an item's parts; neighbours that intrude into a rect (guy ropes, crumbs, carrot leaves, cart shafts) are
  removed by automatic erase boxes (block-decomposed where they interleave with the item; 10 px lost in total, 16A ruined
  tent). Detached parts (stakes, rope, debris, embers, jewelry) stay with their item. Two items touch a board edge
  (08B Imperial cot left, treatment table right): checked, visually complete.
- **Mattes.** Existing soft magenta key (magenta excess, backing unmixed, despill). Checked per frame for magenta on edge
  pixels (worst 4.9 %, leatherworker chest; no visible fringe) and visually on dark and light grounds: ropes, wheel
  spokes, glass bottles, the violet reliquary glass, burgundy mattress stripes and magelight crystals survive.
- **ENC-18C (RGBA).** Stored alpha with ramp [10, 200] plus a new opt-in `despeckle` [30 px, alpha 90] that drops the
  board's ~4,900 faint isolated speckles while keeping the bright embers. Smoke frames 5–6 reach within 1–5 px of the
  board top: kept, flagged (possible top clip).
- **Animations.** Frames found per column by components (the nominal grid cuts through tall flames and steam), then one
  fixed canvas per sequence aligned on the emitter (flame base centre), mount (pennant top-left, banner/cloth top centre)
  or emitter line (embers): never per-frame fit. One shared scale per sequence (median frame height = inventory height).
  Frame `pivot` = emitter/mount in logical px. Strips reviewed for jitter (`art/sheets/imperial_edk_v1/contact_imp_fx_kit.jpg`).

## Scale (critical)

Evan's live atlas measures **68 logical px** standing (evan_atlas, density 4), so 1 m = 68/1.75 = **38.86 logical px** at
zoom 1. Sprites have no depth scaling in this engine (only zoom), so this holds at every depth. Rules
(`tools/imperial_edk.py` docstring):

- upright props: bounding box = height + 0.25 × depth (the boards' 3/4 view shows about a quarter of the ground depth);
- wall/overhead pieces: height only; flat/low props and clusters: width;
- furniture by its working surface: tabletop/seat height ÷ (1 − surface line), measured on gridded crops, so candles,
  bottles and backrests never inflate a table or chair; beds/cots/stretchers by length (1.9–2.1 m) so a lying adult fits;
- modular families drawn on one board share that board's scale (`scale_of`: palisade corner and banner segment from the
  straight; stone low/corners/ward segment from the high wall; earthwork corner; double shield barricade; canvas walls);
- open/closed tents and the gate: same logical size and a **shared canvas** (state pairs; the builder now gives a pair
  one density under `native_max`, so swaps never move).

Results (logical px): cup 4.6, wine bottle 12, barrel 39, chair 39 (seat 0.45 m), bench 20.5 (seat 0.45 m), rustic table
35 (top 0.78 m), cot 77 long, small wedge tent 78, family wall tent 131, round pavilion 175, covered wagon 114, palisade
100, gate 121, watchtower 219, plank cabin 165. `scale_check.jpg` (generated by `tools/imperial_scale_check.py`) shows the
live Evan beside 18 props on one ground line with metre ticks, plus the real seated frame (`evan_scene_b` lounge_seat) on
bench/chair anchors and the real prone frame (`evan_scene` floor1) on cot/table/stretcher anchors. In engine: room
`imp_scale`. Known stylisation: cots and the Imperial cot are drawn tall for their length (mattress line ~0.7 m when sized
by length); length was kept because it decides whether a lying character fits.

Inventory icons are a separate kit at icon scale (48 logical px tall, or 64 wide for long items, density up to 8, the
Haven item icon convention), never the world sprite scaled.

## Metadata for placement (kit JSON, logical px from the frame top-left)

| Field | Meaning |
|---|---|
| `collision` | guidance: `solid`, `pivot` (ground_contact_center / wall_mount / top_mount), `footprint` [w, d] (base only: never the rendered height; rope/stake extents excluded), `blocks` (fractions that block: gate towers, gatehouse sides, checkpoint posts), the handoff's guidance |
| `anchors` | `seat_*` + `feet` (benches, chairs, stools), `top_*` (tabletops), `head`/`hip`/`foot`/`surface` (beds, head on the pillow side), `carry_left`/`carry_right` (stretchers), `socket_left`/`socket_right` (modular walls), `fx_fire`/`fx_smoke`/`fx_steam`/`fx_embers`/`fx_flag` (fixture attachment points) |
| `sockets` | modular walls: ground contact of each end + segment height; chain by matching `socket_right` to the next `socket_left` (the garrison palisade is chained this way) |
| `layer` | `wall` (lanterns, torches, wall banners, plaques) or `overhead` (awnings, hanging lamps, chandelier) |
| `family`, `asset`, `tags` | family; handoff id; reuse labels (refugee_camp, military_camp, garrison, village, town, tavern, inn, market, workshop, stable, church, shrine, medical, roadside, abandoned, war_damaged, parallax) + `imperial_magick`/`not_beyond` on conventional magick |

Discovery without opening images: `asset_index.json` (317 pieces: size, family, reuse, tags, solid, footprint, layer,
anchors, sockets, icon link; 11 animations). AI context: region `empire` (prefixes `imp_`, `wld_`) in
`tools/ai_context_config.json`; CI regenerates `ai_context/` on main.

## Engine changes (all opt-in; absent = old behaviour)

- Kits im 37–52 registered like every level-scoped kit; `HANIM` = the FX kit's `anims` library.
- Prop `"anim"` naming a kit animation needs no `"anims"` block; `"anim_phase": "random"` gives a stable per-instance
  offset (hash of id + position), so fires and banners never move in step.
- Kit props with `anims` now draw through `drawKitProp` (before, a plain floor prop never animated).
- Frames with a numeric `pivot` [x, y] put that point on the prop's base (FX emitters/mounts). String pivots (wilderness
  guidance) are ignored as before.
- Prop `"haze": {"color", "amount"}`: atmospheric depth for distant decor (frame tinted once at atlas resolution, cached).
- Collider `"if"`: blocks only while the condition holds (gate states).
- Ambient emitter kind `plume` (`engine/shared/ambientfx.js`): point emitter, a frame sequence played over each
  particle's life (one-shot growth), rise/drift/wind, fade in/out, optional `blend`; overlapping lifetimes give a
  continuous column with no loop reset. Presets `imp_smoke`, `imp_steam`, `imp_embers` (additive) in
  `engine/shared/ambient_presets.json`.
- Builder (`tools/build_board_atlas.py`): `despeckle` for alpha boards; state pairs get one density under `native_max`;
  kit frames carry `family`, `asset`, `anchors`, `sockets`, `layer`, `icon_of`. Every existing atlas rebuilds
  byte-identically (`./shadows build`, see Tests).

Flames, smoke, light and fixtures stay independent: a fire is the hearth prop + a flame prop on its `fx_fire` anchor
(kit anim, random phase) + plume emitters on `fx_smoke`/`fx_embers`/`fx_steam` + a room light whose height comes from the
same anchor. Fixture offsets per fire type are in the kit (`anchors.fx_*`) and listed in `asset_index.json`.

## Validation level `test_imperial` (title menu "Test: Imperial kit")

Generator `tools/layout_imperial.py` (through `generated_guard`). Disposable: no story, items or progression; one
registered test flag (`test_imperial_gate_open`). Six rooms chained by edge exits:

1. `imp_scale`: Evan against the lineup; tabletop items with `on_top`; torch, brazier, campfire and cauldron with flame,
   smoke, embers and steam as separate components; seats and beds.
2. `imp_ostet_camp` (Evan's second camp near Ostet): patched tents of seven sizes, communal cooking, laundry, keepsakes,
   chain shrine, improvised treatment corner, pennant on a ridge pole; EDK-01 backdrop and trees; three hazed refugee
   clusters (ENC-17A) behind.
3. `imp_refugee_road` (Sophetia's refugee journey): covered wagon, handcart, lean-to, wagon home, treatment tent with
   cot and stretcher, field kitchen, cold charred hearth, salvaged panel, wind-blown cloth on an A-frame.
4. `imp_garrison`: palisade corner + straights + banner segment + gate + straights + corner chained by sockets; interact
   beside the gate to open/close it (sprite state + conditional door collider; towers always block); watchtower,
   uniform tents, command table, racks, training targets, signal beacon and wards (ordinary Imperial magick, blue room
   light), standards, far military clusters (ENC-17B).
5. `imp_tavern`: zoom 2 interior with shared furniture, food, drink, storage and lights (wall layer, overhead chandelier,
   candle flame on the counter's chamberstick); placeholder walls/floor until EDK-03.
6. `imp_abandoned`: ruined tents, collapsed shelter, overturned cart, extinguished tripod hearth, cold fire pit,
   scattered belongings, no active flame.

No Beyond, eldritch or Mist effects anywhere.

## Tests

- `python tools/validate.py`: OK (one new warning fixed; remaining warnings pre-existing).
- `python tests/regression/harness.py run`: 0 unexpected differences; new probe `imperial.js` 26/26 (kits and frames,
  rooms draw, scale bands, state-pair canvases, kit anims + random phases + pivots + frame advance, plumes stay populated
  after warm-up, gate collision both states and sprite swap, hazed non-solid clusters, tabletop sockets). The two
  remaining failures (Level 3 "every room composes from a Haven recipe", lighting "existing rooms: no lighting pass" for
  `tim_apartment`) are the ones already failing on main and on the EDK-01 branch.
- `./shadows build`: 29 targets, 0 failed; no existing atlas or kit file changed (byte-identical with the builder changes).
- Screenshots of all six rooms were reviewed (render scale 1); regenerate with `tools/screenshot_level.py`.

## Performance and memory

Decoded texture memory of each room's own kits (shared atlases excluded): scale 149 MB, Ostet camp 166 MB, refugee road
136 MB, garrison 159 MB, tavern 54 MB, abandoned 63 MB (EDK-01 clearing 84 MB; Level 1 street 185 MB). The large rooms
pull 11–14 kits because they deliberately use every family; real levels use fewer. The tents (31 MB) and fort (23 MB)
kits dominate; their pieces are at native density 2–4.4, so the cap is not the driver: the source art is.
`S2D_RENDER_SCALE=2 python tools/perf_wilderness.py --imperial` (headless software canvas: compare rows, not hardware):

| Scene | Load ms | Frame median / p95 ms | Draw ms | Ambient ms | Room art file / decoded MB | Missing / late |
|---|---:|---:|---:|---:|---:|---|
| imp_scale | 990 | 29.9 / 46.0 | 29.2 | 0.03 (8 live) | 32.7 / 142 | 0 / 0 |
| imp_scale, lighting off | 1178 | 10.6 / 16.1 | 10.5 | 0.03 | same | 0 / 0 |
| imp_ostet_camp | 2232 | 31.2 / 47.5 | 36.7 | 0.04 (12 live) | 36.6 / 158 | 0 / 0 |
| imp_garrison | 2338 | 30.5 / 43.8 | 33.4 | 0.01 | 34.3 / 151 | 0 / 0 |
| imp_tavern (zoom 2) | 832 | 22.6 / 30.1 | 23.4 | 0 | 10.0 / 52 | 0 / 0 |
| imp_tavern, lighting off | 785 | 3.9 / 5.6 | 3.4 | 0 | same | 0 / 0 |
| imp_abandoned | 1488 | 28.0 / 41.4 | 28.7 | 0.03 (8 live) | 15.9 / 61 | 0 / 0 |
| baseline wild_clearing (EDK-01) | 668 | 13.8 / 20.6 | 15.4 | 0.19 (41 live) | 22.4 / 84 | 0 / 0 |
| baseline residential_street (L1) | 5 | 0.5 / 89.3 | 0.3 | – | 11.4 / 185 | 0 / 0 |

About two thirds of each room's frame is the existing room lighting pass (fires and lamps are lit rooms; the same pass
cost ~18 ms in EDK-01's misty ridge). Without it the props, flames, parallax and plumes cost 3–11 ms; plumes cost under
0.05 ms. Load times of 1–2.3 s are the first decode of 11–14 kits.
Options, not done: optimise the lighting pass (cache the light map while lights and camera are still, or skip it where
ambient is near white): engine-wide, needs its own regression pass; split the tent kit (closed / open + cutaway / canvas parts); a far-use half-density copy of the
cluster kit; a 4-cap variant for exterior-only kits if target hardware needs it (trades zoom-3 sharpness).

## Reuse, duplicates and gaps

- **Reused, not duplicated:** EDK-01 sky, parallax strips, ground tiles, trail decals, trees, undergrowth, rocks, logs
  and the ambient leaves/seeds; existing room lighting, fog, `on_top`, prop states, colliders and the asset manager.
  0 byte-identical duplicates against `art/`. Haven chairs, benches, crates, lanterns and beds are modern and are not
  Imperial equivalents.
- **Overlaps kept on purpose (flag for EDK-03):** `imp_fort_dry_stone_wall` vs `wld_trail_stone_wall` (rustic field wall;
  prefer the Imperial one in settlements), `imp_fort_low_rail_fence` (iron-fitted) vs `wld_trail_fence` (rustic),
  `imp_dom_chopping_stump` (with axe and split wood) vs `wld_debris_cut_stump`.
- **Missing connectors:** palisade end posts, T-junctions and slope transitions; stone wall end caps, an inner/outer pair
  for the high wall at matching course height, a stone gate (the gatehouse is timber) and a stone-to-palisade transition;
  earthwork inner corner and end; ward-wall corner; canvas-wall corner/door-frame panels and tent-to-awning joins.
- **Missing layers:** foreground occlusion masks for the cutaway tents (front edge over interior characters) and for bed
  blankets; real-alpha glows for magelights (room lights stand in); prone/sleeping frames for Alex and Sophetia (Evan's
  `evan_scene` floor frame was used for the anchor tests).
- **Engine follow-ups (not done, need a decision):** a generic sit/lie interaction using the seat/bed anchors (today only
  the diner booth has a hero seating mode); light flicker for fire sources (lights are steady); per-frame pivot for
  static props (sorting uses the frame bottom, so guy ropes in front of a tent sort slightly forward).
- **Release check:** real-world red-cross emblems on the medical satchel (ENC-08C) and the infirmary cluster (ENC-17B).

## Items and Alex's coping mechanic: decisions for the author

Art only was integrated: 23 icon candidates (`imp_icon_*`) and the world props. No item definitions, stats, prices,
sanity values, intoxication effects or balance were created. Existing rules: five approved alcohol types (Beer, Wine,
Whiskey, Vodka, Moonshine) on the existing Intoxicated → Hangover lifecycle; snack, prepared meal, bandages, medical
kit / healing draught, regeneration draught, burn salve (`design/rules/book-one-items-equipment.md`).

1. Alcohol art → approved types (proposal): Beer ← cheap ale bottle; Wine ← wine bottle; Vodka ← clear spirits flask;
   Whiskey ← fine spirits decanter ("expensive Imperial spirits"); Moonshine ← stoneware jug. **Mead** has no approved
   type: a sixth variety, a Beer/Wine visual variant, or décor only?
2. Imperial alcohol prices and regional availability (open in the catalog; "local currency per region").
3. Food (proposal): Snack ← bread loaf, hardtack, smoked fish; Prepared meal ← porridge. Cured meat board stays décor
   (Raw Meat is a separate approved hunting item without art here).
4. Medical (proposal): Bandages ← linen bandages (splints variant); Medical kit ← open physician kit or medical satchel;
   Healing draught ← amber potion; Regeneration draught ← green herbal vial; Burn salve ← ointment jar. Herbal mortar
   and healing scepter: décor, or a future Imperial healer equipment item?
5. Belongings (journal and pendant, rag doll, toy horse, rucksack): keepsake/quest candidates only with a narrative owner.
6. Whether Imperial merchants/tavernkeepers stock these and whether decorative food on tables is ever pick-up-able (no by
   default here).
7. Replace or keep the red-cross emblems (release).
8. Approve the engine follow-ups above (sit/lie interaction, light flicker) as separate tasks.

## Changed paths

New: `art/source/imperial_edk_v1/` (43 originals + provenance), `art/atlases/prototype/imp_*_kit{.json,_atlas.webp}`
(16 kits), `art/requests/imperial_edk_v1.board_atlas.json`, `art/sheets/imperial_edk_v1/`, `content/levels/test_imperial/`,
`design/levels/imperial_edk/` (this record, `crops_reviewed.json`, `asset_map.csv`, `asset_index.json`,
`scale_check.jpg`, `handoff/`), `tools/imperial_edk.py`, `tools/imperial_scale_check.py`, `tools/layout_imperial.py`,
`tests/regression/imperial.js`.
Changed: `engine/prototype/index.code.html` (+ built `index.html`), `engine/shared/ambientfx.js`,
`engine/shared/ambient_presets.json`, `tools/build_board_atlas.py`, `tools/art_ingest.py`, `tools/proto_map.py`,
`tools/perf_wilderness.py` (`--imperial`), `tools/ai_context_config.json`, `tests/regression/harness.py`,
`content/flags.json` (one test flag), `content/generated_ledger.json`, `design/rules/content-format.md`,
`design/rules/ambient-effects.md`, `art/README.md`, `INTEGRATION_QUEUE.md`, `TRACKER.csv`.
No existing art, story level, dialogue or progression changed. No source art deleted, no history rewritten.

## Repository size and archiving

Added: 96 MB originals (`art/source/imperial_edk_v1/`, never loaded at run time), 43 MB runtime atlases, 3.2 MB review
library, 2 MB handoff copies. Candidates to archive later without runtime effect (author approval needed; nothing
deleted): `art/source/imperial_edk_v1/*.png` and `art/source/wilderness_edk_v1/*.png` (atlases rebuild only from them,
so archive = keep outside the active tree with their hashes), `design/levels/*/handoff/reference/evan_style_reference.png`
(copies of the same reference), `build/art_staging/` (untracked, reproducible).
