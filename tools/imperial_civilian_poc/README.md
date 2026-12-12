# Imperial Civilian NPC Kit — prototype 01

Provisional approved artwork and static Family A compositing experiment. Not integrated into gameplay or atlas.

## Source artwork import pending

The ChatGPT handoff ZIP `imperial_civilian_poc_01.zip` contains the original magenta sheet, four transparent test sprites, comparison image, this script and instructions. Extract the contents of its `imperial_civilian_poc/` folder here. The Git commit contains only the text files; PNGs must be imported separately.

## Reproduce the test

Install: `python -m pip install pillow numpy scipy`.

Run: `python imperial_npc_poc.py --directory .` from this directory.

Source: `a_clean_highly_detailed_illustrated_sprite_sheet.png` (1254 x 1254, 3 x 3, magenta). Outputs: `npc_test_0.png` (control), 1 (linen), 2 (green), 3 (hair and green); comparison: `imperial_npc_composite_test.png`.

384 x 384 RGBA masters; proposed feet origin (192,360), right-facing idle. Offsets manually calibrated. Palette masks, seeded configuration, animation, body family compatibility and atlas mapping not implemented. Minor seams remain; verify at gameplay scale. Keep bespoke NPCs separate. Do not add these to the runtime atlas until integration is approved. No existing engine files or atlas changes are needed for this experiment.
