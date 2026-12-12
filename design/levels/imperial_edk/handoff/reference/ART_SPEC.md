# Art Spec

Generated sheets are cut into game atlases by a script. **Following these rules is the difference between an image that's usable and one that has to be redone.** Include the "prompt checklist" text below in every image prompt.

## Character sprite sheets
1. **Transparent background**, or one flat color (pure #FF00FF magenta is ideal) that appears nowhere on the character. No gradients, halos, vignettes or dark backgrounds.
2. **Fixed grid: 128×128 px cells**, with the feet on the **same baseline in every cell** (about 8 px from the bottom). One animation per row, frames left to right.
3. **One scale across the whole sheet.** A walk or attack frame must be the same height as idle. Past sheets drew some rows 15–35% smaller, which is the most common failure.
4. **No text, labels, panels or captions** on the grid. Put a legend in a separate image or in the JSON.
5. **Facing right**, side or three-quarter view. The engine mirrors the sprite for left.
6. Match the established look of the cast (see `registry.json` → `characters` for the visual descriptions of the party NPCs).
7. The engine packs frames into 112×112 cells with the feet at (56, 108). The finished characters are about 62–68 px tall, so draw them at about 100–110 px tall in a 128 cell.

## Environment boards
1. Leave **at least 6 px of empty background** between props. Touching items can't be separated.
2. Draw **neon and light glows as a separate layer or sheet**. Shared halos ruined past cutouts.
3. Animation states sit side by side in a fixed order (e.g. OFF / ON / PULSE), and the order goes in the art request.
4. Floor tiles have to be **seamless and top-down**. Wall and backdrop slices have to tile horizontally.
5. Props are drawn at about **2×** game scale. Crowd figures on boards end up ~130 px tall and are shown at 0.5.

## Most needed right now
- Attack frames: **Evan** jab, jab, cross; **Alex** jab, jab, front kick (3–4 frames each)
- Evan hurt
- Alex carrying the skateboard
- Tim (full sheet)
- Construct drone variants (idle hover, wind-up flare, charge, stalled/sparking)
- Seamless top-down floor tiles for the party apartment and Haven rooms

## Prompt checklist (paste into every image prompt)
> Sprite sheet on a flat pure magenta (#FF00FF) background, no gradient, no shadows on the background. Strict grid of 128×128 px cells, one animation per row, character feet on the same baseline in every cell. Identical character scale in every frame. Character faces right, side view. No text, no labels, no borders, no panels. Clear gaps between frames.

## Delivering art
Send each image with a matching `*.artreq.json` (see `schemas/artreq.schema.json`) giving the grid size, the row → animation mapping and the frame counts, so the cutter doesn't have to guess.
