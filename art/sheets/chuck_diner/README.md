# Chuck diner seating

Rebuild the normalized poses with `python tools/cut_chuck_diner.py` (Pillow and NumPy).
The crop rectangles, shared scale, playback sequences and booth seat/foreground anchors
live in `art/requests/chuck_diner_sheet.json`. The approved source PNG remains unchanged.

Six unique poses are packed into `chuck_diner_atlas.png`. The engine uses them for a
slow idle/coffee loop and a talking gesture loop in both diner scenes. The thinking
pose is extracted for review. The existing `chuck.png` atlas remains available.

The body is drawn as a complete 112-pixel cell, anchored to the left booth seat.
Only the tabletop/apron and central post redraw in front of Chuck. This preserves
his knees and boots, fixing the earlier head-and-shoulders crop and broad bench mask.

Verification: all 54 `tests/regression/chuck_booth.js` checks passed with the real
renderer in headless Edge. Every idle/talk pose has changed boot pixels below the
table in both scenes; furniture collision and the approach remain unchanged.
`diner_idle.png` and `preview_motion.gif` show the real renderer at gameplay scale
beside Evan. Individual animation review by the author remains pending.

The local snapshot lacks seven unrelated prologue/errand backdrop PNGs. Those images
are not used in these diner captures. The repository's existing workflows rebuild
the standalone game and run the complete room-render/regression suite after push.
