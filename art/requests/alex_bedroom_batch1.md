# Alex's bedroom — Batch 1: Architectural shell

Status: source art generated in ChatGPT; original PNGs not committed by this document. Claude should receive the original images separately and store them unchanged under art/source/alex_bedroom/. This is not an engine-ready atlas.

Related: design/levels/level4_sneaking_out.md, design/rules/camera-and-interior-scale.md. The novel scene supersedes the earlier generic domestic stealth premise: Alex is in his room repairing a discarded Bayze stereo; Darcy interrupts, he opens the window and sprays Sword Bodyspray, later receives Evan's message, collects hoodie and board, asks Darcy to cover for him, and escapes through his bedroom window onto a fire escape. Electronics repair gameplay is deferred; stereo inspection and scripted dialogue only.

## Source artwork

| Proposed source filename | Original filename | Role |
|---|---|---|
| alex_bedroom_shell_reference.png | a_detailed_pixel_art_game_asset_level_design_sheet.png | Composition and mood reference; not an importable background. |
| alex_bedroom_shell_modules.png | a_clean_pixel_art_game_asset_tilesheet_on_a_bright.png | Primary source for extracting individual modules; magenta key background. |

The first image is a labeled architectural concept with baked directional lighting, perspective walls, floor, blinds and fixtures. It is useful for mood but not a literal room layout or authoritative dimensions. The second image is a 1536×1024 source sheet with individually separated components, a more side-on presentation and subdued blue-grey walls, brown timber and bronze Deco trim. Prefer the second for actual game composition.

## Source map (second sheet)

Rows listed top to bottom, pieces left to right:
1. Decorated large wall, plain large wall, decorated narrow wall, plain narrow wall, decorated corner, plain corner, column/end cap.
2. Wood plank floor, example floor-wall corner (reference only unless perspective matches), two straight trim strips, L-shaped trim, two small trim/end pieces.
3. Closed door, open door, closed window, open casement window, closed blinds, partially raised blinds.
4. Outlet, switch, ventilation grille, cyan magitek wall control, lit ceiling fixture.

Proposed sprite IDs (verify naming against existing registry): bedroom_wall_deco, bedroom_wall_plain, bedroom_wall_narrow_deco, bedroom_wall_narrow_plain, bedroom_corner_deco, bedroom_corner_plain, bedroom_column_end, bedroom_floor_wood, bedroom_trim_top, bedroom_trim_base, bedroom_trim_corner, bedroom_door_closed, bedroom_door_open, bedroom_window_closed, bedroom_window_open, bedroom_blinds_closed, bedroom_blinds_partial, bedroom_outlet, bedroom_switch, bedroom_vent, bedroom_magitek_control, bedroom_ceiling_fixture. Additional ceiling fixture off state may need to be derived or generated. Keep identifiers consistent across future residential rooms.

## Extraction

- Preserve raw originals. Crop using actual visible bounds, not an assumed regular grid. Remove the magenta backing and edge fringe; preserve dark outlines and interior detail. The open window and door apertures should be transparent so the view beyond can be composed separately. Check for magenta reflected/tinted pixels inside open window panes.
- Normalize paired states to shared canvas dimensions and pivots (especially door and window), keeping frames from jumping when toggled.
- Test wall and floor seam continuity, separate trim when needed, and do not assume the generated tiles are exactly seamless. Crop repeatable interior fields, use distinct end/corner elements, and retain nearest-neighbor sampling.
- Scale assets in logical world coordinates with Alex's standing height (approx. 66 logical px) as the reference, not atlas dimensions or viewport zoom. Door around 78–85 logical px tall is a provisional test. Use current camera implementation and measured bedroom layout; don't arbitrarily scale the world to fill viewport.
- For world-facing window, place independent exterior/backdrop behind opening; use a separate interaction/exit trigger when story permits. Do not bake the escape ladder into the bedroom wall.
- Separate base wall, floor, trim, door/window overlays, wall fixtures, later furniture, and lighting. Architecture and wall-mounted details generally nonblocking; use explicit room boundaries and door/window transitions. Furniture depth/collision is handled later.

## Assembly target

Compact, respectable but lived-in Haven apartment. Dark blue-grey plaster, subtle thin geometric bronze molding, worn wooden floor, one bedroom door and one fire-escape window. Avoid conspicuous structural damage or making poverty look like destitution: the shell reference is more decayed than desired, so prefer restrained wear from the primary modules. Haven's technology is approximately 2070s magitek, not vintage technology; use the control panel and ventilation fixture sparingly.

Build the empty room using actual camera/viewport behavior, then add furniture from Batch 2. The source scene begins with the salvaged desk lamp as sole visible light; ceiling fixture must be off (or omitted). Blinds may suppress daylight; opening window can admit a little exterior light if approved, but no baked sunlight in base tiles. Keep HUD screen-space. Test door/window states, player scale, dark outside fill, wall-floor junction, repeat seams and movement/exit interactions. Do not implement electronics crafting or skateboard scoring.

No engine, content or generated build files are changed by this request. Source PNG upload and actual extraction/normalization are outstanding.
