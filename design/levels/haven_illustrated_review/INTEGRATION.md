# Illustrated Haven cast — December 3, 2026

The author approved the finer Evan design, its diner-street animation preview,
the polished Evan sheet, the matching Alex sheet and all four diner-street NPCs,
then explicitly requested upload. This package establishes the illustrated
Haven character direction without replacing incomplete production animation sets.

## Delivered

- Immutable source sheets and the approved Evan style reference:
  `art/source/haven_illustrated_2026-12-03/`.
- One extraction manifest: `art/requests/haven_illustrated_cast.json`.
- Six independent atlases, frame reports and inspection loops:
  `art/sheets/haven_illustrated/`.
- Reproducible extraction: `python tools/build_haven_illustrated.py`.
- Matched-room animation review: `python tools/preview_haven_illustrated.py`.
  This exports a 1920×1088 MP4, a smaller GIF, two stills, and a self-contained
  HTML review with Evan/Alex, pause, speed and inspection controls.
- Visual reference: [matched cast at gameplay scale](haven-illustrated-cast.png).

## Actual frame coverage

| Character | Source poses used | Compatible atlas slots | Covered modes |
| --- | ---: | ---: | --- |
| Evan | 12 | 15 | Four idle poses under seven existing idle keys; eight walk poses |
| Alex | 16 | 21 | Four idle poses under seven keys; eight walk poses; four gestures under six talk keys |
| Mira | 4 | 4 | Two idle, two talk |
| Jon | 4 | 4 | Two idle, two talk |
| Sana | 4 | 4 | Two idle, two talk |
| Outside diner patron | 4 | 4 | Two idle, two talk |

The native atlas cell is 448 pixels with `res:4`, so it represents the same
112 logical pixels as the older hero convention. Feet stay at logical `(56,108)`.
Evan stays 68 logical pixels tall, Alex 66; each NPC retains its old sprite height.
Hip registration replaces a moving feet-centroid anchor, reducing lateral jitter
when the support foot changes. Source dimensions are measured, not assumed:
the Alex and NPC boards are 1254×1254 despite the generation size request.

Fine illustrated sprites use smooth minification in this review. Environment
composition, room camera, actor sizes and foreground occlusion come from the
existing offline room renderer. Scenery is held still. The boys' movement and
NPC conversations are staged for art inspection, not recorded gameplay.

## Production integration

Lifecycle entries are `frame_approved`, with production activation pending.
Complete remaining hero run/jump/land, action, casting/sketching and skateboard
families, and review special outfits and scene poses, before activating a new
production atlas. Evan's new talking poses are still outstanding. Street NPC
locomotion is required only for scenes that move those actors. Other named
Haven characters are subsequent batches, not included in this one.

The earlier Evan-only experiment remains archived with its own source and tool.
Use this matched cast package for subsequent work.

## Verification

- Content validator passes (existing warnings remain).
- All 52 atlas slots have valid alpha, fit their cells and preserve logical size.
- Original generated boards are copied byte-for-byte; SHA-256 provenance recorded.
- New Python tools compile, HTML JavaScript parses, and the scene renderer reports
  no missing assets or unsupported features.
- Production engine source, gameplay data and active atlas metadata are unchanged.
