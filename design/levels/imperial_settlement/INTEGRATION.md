# Imperial Settlement Kit v1 + pilot Imperial civilians: integration record (2026-12-19)

Sources: `Imperial_Settlement_Kit.zip` (21 boards, 126 items) and `imperial_civilian_kit_v02.zip` (12 sheets, 117 parts, offline
compositor). A first integration on 2026-12-14 stayed on a local branch that was never pushed and was lost; this is a new run
from the same packs, following the decisions noted then. Handoff documents are unchanged in `handoff/`.

## Settlement kit

- **Imported:** all 21 boards (hashes verified; twenty approved in the handoff, `IMP_01_rural_homes` by the author on 2026-12-19), unchanged in `art/source/imperial_settlement_v1/` →
  126 pieces. Ids: `imperial_<name>` in the handoff = `imp_set_<name>` at run time (`asset_map.csv`). No id or file duplicates.
- **Chain:** `tools/settlement_crops.py` (connected parts, never a fixed grid → `crops_reviewed.json`) →
  `tools/imperial_settlement.py package <kit dir>` → `./shadows art import build/settlement_package` → `art approve` →
  `art/requests/imperial_settlement_v1.board_atlas.json`.

| Kit | im | Pieces | Atlas px | File MB | Decoded MB | res min / median / max |
|---|---:|---:|---|---:|---:|---|
| imp_set_buildings_kit | 53 | 12 | 4059×900 | 3.5 | 14.6 | 1.3 / 1.4 / 1.6 |
| imp_set_street_kit | 54 | 24 | 3952×1224 | 4.3 | 19.3 | 3.7 / 6.0 / 6.0 |
| imp_set_structure_kit | 55 | 18 | 3909×1144 | 4.1 | 17.9 | 4.5 / 5.5 / 6.0 |
| imp_set_market_kit | 56 | 18 | 4038×808 | 3.4 | 13.1 | 4.3 / 6.0 / 6.0 |
| imp_set_trades_kit | 57 | 12 | 3838×803 | 2.1 | 12.3 | 4.7 / 6.0 / 6.0 |
| imp_set_interior_kit | 58 | 12 | 3793×809 | 2.5 | 12.3 | 5.6 / 6.0 / 6.0 |
| imp_set_civic_kit | 59 | 18 | 3887×984 | 4.0 | 15.3 | 3.5 / 5.9 / 6.0 |
| imp_set_damage_kit | 60 | 12 | 4092×872 | 2.9 | 14.3 | 4.1 / 5.3 / 6.0 |
| **Total** | | **126** | | **26.8** | **119** | |

Lossless WebP, native source density per piece capped at 6, never upscaled. Level-scoped. **Source limit:** the twelve buildings are
drawn at only 1.3–1.6 source px per logical px, so they look softer than the props at zoom 2 or render scale 2.

**Scale.** 1 m = 38.86 logical px (Evan 68 px = 1.75 m). Upright pieces by bounding height, troughs, plough, harrow and bed by width,
buildings so that their painted doors read about 2 m (cottages 5.6–6.8 m, two-storey houses 7.8–9.2 m tall). Fences, walls and gates share one board scale; so do the
door pair and the shutter pair, which also share a canvas and do not move when swapped.

**Placement data** (guidance in the kit JSON): base-only `footprint`; `blocks` for the arch and porch posts; `layer: wall` on doors,
windows, awnings, balcony, signs, wall lamps and the bottle shelf; `anchors.mount` (top centre) on hanging pieces.

**Mattes.** Soft magenta key. New opt-in builder option `keep_violet` (per piece): violet flowers, dyed cloth and glass were washed to
blue by the shared key on 13 pieces and are now kept. One source defect: backing tinted with painted streaks behind the lectern
banner, removed with an erase box. Baked water, fire and glow are static as delivered; no frames or behaviours were invented.

## Pilot civilians

Kit staged in `tools/imperial_civilian_kit/` (sheets in `art/source/imperial_civilian_kit_v02/`; preview PNGs not committed; only change:
`extract.py` reads the sheets from there). `validate.py` passes; `extract.py` reproduces all 117 parts pixel for pixel. The
prototype in `tools/imperial_civilian_poc/` is untouched.

28 finished composites (Ostet 8 village, Calais 9 market, Ardenne 11 refugees) → cast `imperial_civilians`, ids
`civ_<place>_<nn>`; explicit configs in `civilians.json`; generator `tools/imperial_civilians.py`. Adults 61–66 px, children 48.
**Static idle, right-facing, provisional fits**: neck and cuff seams and an approximate skin match remain, as the kit README says. The rust palette on
linen tops was avoided because it reads as bare skin. No walk or talk frames exist.

## Validation level `test_settlement` (menu: "Settlement kit and Veraken")

`tools/layout_settlement.py`: scale and state pairs, Ostet, Ostet outskirts (rural homes), Calais, Ardenne, interiors (zoom 2), Veraken. Every piece is placed at least
once. Pre-alpha block-outs, not final layouts. No existing level uses the new art.

## Tests

- `tools/validate.py` OK. `tests/regression/settlement.js` 20/20, `imperial.js` 26/26 (its counts now exclude `imp_set_`).
- Regression harness: 0 unexpected differences. Five checks fail, all identically on untouched `main` (da4ac2f): Haven recipe,
  `tim_apartment` lighting, two fire-escape landing checks, station/plaza geometry.
- Art QC: no new errors (the `level5_fx` error predates this).
- Builder changes are opt-in: six existing manifests covering every matte type rebuilt byte-identical. A full `./shadows build`
  did not finish in the 8 GB session.
- The harness's 1x/2x render comparison (limit 2 %) reached 2.5 % in `set_ostet` with `prosperous_home` in the entry view: at 1.4 px
  density its timber and shingles resample about half a pixel apart at the two scales. Nothing is misplaced (0.003 % by 4x4 blocks).
  The entry view now starts with the general store; the check itself is unchanged. Expect the same in any room that opens on that house.
- Frame-time profiling was not run.

## Author decisions (2026-12-19)

1. `IMP_01_rural_homes` approved: six homes added to the buildings kit.
2. The emblems (fleur-de-lis, lion, eagle) are canon. Pieces that show one prominently are tagged `heraldry`. Which faction, house or
   region each emblem marks has not been stated, so none is assigned.
3. All 28 pilot civilians are kept for now; their fits remain provisional.

Open: missing states if wanted (open boom gate, open wooden/double gate, fence end caps); higher-density buildings if used close up.
