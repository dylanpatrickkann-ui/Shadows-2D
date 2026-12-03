# Render scale

The prototype is laid out in a fixed **960 × 544 logical space** (`W × H`). The render scale (`RS`) is how many canvas
pixels the main canvas uses per logical pixel: **2 by default (1920 × 1088)**, or 1 (960 × 544).

## What does not change
Room coordinates, `K` (1.4667 engine px per JSON px), character proportions, camera framing (`V`: zoom, viewport,
offsets), HUD reserves, dialogue layout, collision and every gameplay value are identical at both scales. The
render-scale probe compares every room of every level at 1× and 2×.

## How it works (engine, `engine/prototype/index.code.html`)
- `RS` lives only in the main context's base transform. The context's `setTransform` / `resetTransform` /
  `getTransform` are wrapped so they speak logical units: `setTransform(1,0,0,1,0,0)` means "logical identity".
- Logical canvas size is `LW() = cv.width / RS`, `LH() = cv.height / RS`. Use `setCanvasLogical(w, h)` to resize the
  canvas (tools that render a whole room); never compare `cv.width` to logical coordinates.
- `draw()` re-applies the base transform at the start of every frame.
- **Offscreen canvases stay logical** (backgrounds, sky, facades, lighting map, sprite cells). Existing atlases and
  art are used unchanged.
- **Smoothing rule:** a blit that is 1:1 in logical pixels (most sprites, cached backgrounds) is drawn
  nearest-neighbour, so pixel art looks exactly as at 1× (each pixel becomes 2 × 2). A scaled draw keeps its own
  smoothing setting and so resamples at the higher resolution. Painted backdrops whose source is larger than the screen
  (e.g. Level 1 `market_crossing`, the Level 5 study rooms) gain real detail at 2×.
- Text, vector shapes, HUD, dialogue boxes, prompts and fills are rasterised at full resolution.
- Effects that copy the canvas onto itself (drunk ghost, perception distortion, Sanity smear) draw it at the logical
  size `LW() × LH()`; full-screen fades cover `LW() × LH()`.
- Input: pointer events map to logical coordinates (`clientX` → `0..LW()`).

## Configuration (first match wins)
1. URL `?render_scale=1` or `?render_scale=2`
2. `window.S2D_RENDER_SCALE` (set by tools and tests before the page loads)
3. `localStorage['s2d_render_scale']`, written by the start-screen button "Render 2× (1920×1088)" / "Render 1×"
4. Default: 2

At runtime, `setRenderScale(1|2)` switches the scale and redraws. `window.s2dRenderScale()` returns the current
value for tools.

## Tools and tests
- `tests/regression/harness.py` runs probes at 1× (they sample pixels in logical coordinates). `S2D_RENDER_SCALE=2`
  runs the whole suite at 2×: every gameplay baseline value and logic probe passes. Probes that read pixels with
  `getImageData` or resize `cv.width` directly then fail by construction.
- `tests/regression/render_scale.js` covers 2×: canvas size, framing identical in every room, picture equivalence
  (pixel-level for rooms without painted backdrops, 4×4-block layout check for painted ones), HUD transform, pointer
  mapping, self-copy effects, fades, identical gameplay for identical input, and `setCanvasLogical`.
- Room editor (`tools/room_editor/`): runs at the engine default (2×); the bridge maps pointers with `LW()/LH()`.
- `tools/render_room_browser.py --scale 1|2` (default 1). `tools/render_room_parity.py` stays at 1× to compare
  against the Pillow port. `tools/render_room.py` (Pillow) is unchanged and renders at game scale.
- `tools/screenshot_level.py`, `tools/render_breakfast_diner.py`, `tools/render_evan_diner_preview.py`: 1× unless
  `S2D_RENDER_SCALE=2` is set in the environment.

## Cost
About 4× the pixels per frame. Headless measurement in the Level 5 scenery room: static room ~2.4 ms/frame at 2×.

## Higher-resolution sprites (not wired yet)
Sprite cells are still authored at logical size (112 px cells, 160 px cast cells), so characters look the same at
2× as at 1×. To use sprites at twice the resolution, an atlas needs a resolution factor (cell 224 / 320 with
`"res": 2` in `atlas_meta.json`), and the engine's sprite draws must use the logical cell size as the destination size
(`loadAtlas` builds per-frame cell canvases; `drawHeroUnscaled`, `drawNpcUnscaled` and the cast-sheet draws blit them
1:1 at `AX`/`AY`).

The source boards in `art/source/` are full resolution (rule 4), so higher-resolution cells can be regenerated.
Where character art is shrunk today:

| Step | Tool | What it does |
|---|---|---|
| Character sheets (Darcy, Rose, Rose hospital, Emera, Evan/Alex hospital, Chuck) | `tools/cut_character_sheet.py` `main()` → `scale_img(crops[...], scale[sk])` | One scale per source board: `"scale"` or `"height"` ÷ reference-frame height; box resample, hard alpha; 112 px cell, feet at 56,108 |
| Cast sheets (Level 5 cast, dockworkers, hospital escape cast) | `tools/cut_cast_sheet.py` → `scale_img(im0, fs_)` | Per character `"scale"` / `"height"` / per-board `"scales"`; 160 px cells |
| Shared resampler | `tools/cut_library_pieces.py` `scale_img()` | Premultiplied `Image.BOX` resize + hard alpha (≥ .5) |
| Chuck diner booth | `tools/cut_chuck_diner.py` `main()` | `resize(..., BOX)` by the source `"scale"` (0.5), hard alpha |
| Party NPCs (c0–c11) | `tools/cut_npc_sheets.py` | `scale = target / median(idle heights)`, `Image.LANCZOS`, 112 px cell |
| Evan / Alex approved boards | branch `art/approved-2026-11-28-processing`, `tools/cut_approved_art.py` `process()` | `scale = target_h / median(idle)`, then `artcut/layout.normalise()` into 112 px cells |
| Dialogue portraits | `tools/build_portrait_atlas.py` | Crops (lossless, ~284×196, from `tools/crop_portraits.py`) resized with `LANCZOS` to 112×132 cells |

The live `alex_atlas.png` / `evan_atlas.png` came from the original prototype (`tools/extract_prototype.py`) and
have no higher-resolution master on `main`.
