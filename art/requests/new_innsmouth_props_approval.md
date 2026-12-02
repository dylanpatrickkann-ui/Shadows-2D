# Approved New Innsmouth supplemental props

Approved 2026-12-02. Preserve both raw sheets unchanged.

- Top two rows: use `art/source/2026-12-02_new_innsmouth_props_v1.png` (bench, shuttered kiosk, dark transit terminal, recycling station, delivery cases, planter, idle maintenance construct, utility cabinet).
- Bottom row: use `art/source/2026-12-02_new_innsmouth_props_v2.png` (unlit wall lantern, unlit pedestal crystal fixture, amber light overlay, cyan light overlay).

Both source sheets are 1536 x 1024, four columns by three rows. Do not substitute v2's upper rows for the approved v1 designs. Extraction, alpha cleanup, exact sprite bounds, scale matching, and atlas packing remain integration tasks. Verify transparency; generated previews contain backgrounds and light halos that must not become opaque rectangles in game. Keep glows separate from fixture bodies. Use sparingly in nearly deserted New Innsmouth streets; no additional NPC population is implied.

## Outer district integration

The eight upper-row props are extracted with `python tools/extract_new_innsmouth_props.py` into `art/sheets/new_innsmouth/` and appended to the existing Haven kit atlas without moving its original frames. Six props are placed in outskirts, retaining the quest terminal and sole human NPC. The maintenance construct uses ambient motion (90-second cycle, 120-unit range) and the normal E inspection action. Bottom-row fixtures and glows remain available for later extraction.
