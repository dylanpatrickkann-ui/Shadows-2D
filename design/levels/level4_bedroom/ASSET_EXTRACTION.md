# Extraction guide and source maps

All files are in `art/source/alex_bedroom/`. These are raw generated boards, not normalized sprites. Source names and checksums are in `source_manifest.json`. Suggested IDs below are descriptive aliases: reconcile with the current art registry, do not create duplicate item definitions.

## General extraction workflow
- Preserve originals. Inspect actual bounds; the boards use irregular spacing, not a fixed grid. Crop each separated object, excluding text, borders, surrounding art and decorative UI. Magenta-backed boards: remove key color and edge fringe; check interior apertures and anti-aliased edges. Dark-backed boards: manually mask or use careful segmentation; global black removal would destroy dark clothing and outlines. For tiny props, hand-clean or use simplified variants. Do not claim alpha or seamlessness until checked.
- Keep world art, icon art and inspection art separate derivatives of the same source. Resize with pixel-art-compatible sampling, then inspect at intended game scale; hand-clean details that become noisy. Pixel dimensions of source art are not dimensions of gameplay objects. Crop paired states to equal canvas sizes and align shared base/pivot.
- Use existing atlas tooling, actual sprite anchor conventions and registry. For people, old pack specifies finished 112×112 atlas cells and feet (56,108); this handoff supplies no character animation sheets. Props use appropriate independent base/attachment anchors, not a character cell requirement.
- No fake regular-grid artreq JSON included: boards do not meet that assumption. Generate extraction manifests against current tools after determining actual crop bounds. Avoid importing generated text, preview characters or scale bars.

## Batch 1 — architectural shell
`01_shell_mood_reference.png`: reference scene only, with overly worn surfaces, baked lighting and perspective; not a background. `01_shell_modules.png`: magenta-backed primary modular sheet. Reading order by row:

| Row | Modules / proposed IDs |
|---|---|
| 1 | bedroom_wall_deco, bedroom_wall_plain, bedroom_wall_narrow_deco, bedroom_wall_narrow_plain, bedroom_corner_deco, bedroom_corner_plain, bedroom_column_end |
| 2 | bedroom_floor_wood, floor-wall corner example (reference unless projection matches), bedroom_trim_top, bedroom_trim_base, bedroom_trim_corner, two small trim/end pieces |
| 3 | bedroom_door_closed, bedroom_door_open, bedroom_window_closed, bedroom_window_open, bedroom_blinds_closed, bedroom_blinds_partial |
| 4 | bedroom_outlet, bedroom_switch, bedroom_vent, bedroom_magitek_control, bedroom_ceiling_fixture |

Open door/window need real transparent apertures with independent background. Magenta in the open panes may need manual cleanup. Floor is visually projected; derive a suitable repeatable strip or use existing neutral floor if seams/perspective do not match. Ceiling fixture is off or omitted in opening scene; off sprite not provided. Keep wall panel trim separate if repeating.

## Batch 2 — secondhand furniture
`02_secondhand_furniture.png`: magenta-backed. Top row left **messy bed — default Alex**; right made bed — retain for other rooms. Middle row: nightstand, desk with drawers, rolling chair, chest of drawers, tall bookcase. Bottom: wardrobe, wall shelf, laundry hamper, stacked crates, side table/stool, low cabinet. Proposed IDs `bed_single_messy`, `bed_single_made`, `nightstand_wood`, `desk_secondhand`, `chair_rolling`, `dresser_wood`, `bookcase_tall`, `wardrobe_deco`, `shelf_wall`, `laundry_hamper`, `crates_storage`, `side_table_wood`, `cabinet_low`. Shared furniture art; no need to place all in Alex's room. Plain chair here and hoodie chair in Batch 3 may differ visually: either extract a matching paired set from Batch 3 or use Batch 2 chair with separate hoodie overlay; do not swap between different chairs during interaction.

| Object | Provisional logical size |
|---|---|
| Bed | 74–82 wide, projected footprint ~30 deep |
| Desk | 48–60 wide, tabletop elevation ~30 |
| Nightstand | 16–22 wide, 20–25 high |
| Chair | 16–22 wide, 30–38 high |
| Dresser / cabinet | 30–45 wide, 30–45 high |
| Wardrobe / bookcase | 30–45 wide, 65–80 high |

## Batch 3 — electronics / workbench
`03_electronics_game_scale_reference.png` is preferred composition and simplified source. Left preview demonstrates desk relative to a character; do not import that character or scene. Right/top workbench variants: empty, mat, drawers/dressed; lamp on/off; chair plain/hoodie. Middle stereo row: intact (reference), **disassembled default**, cover + screws. Test equipment: multimeter, soldering iron, solder spool, helping hand, power supply. Storage: large/small parts drawers, component bin, board bin. Lower row: screwdriver set, pliers, wire cutters, tweezers, spudger, wire stripper, isopropyl bottle, flux, electrical tape, wire spool; grouped capacitors, resistors, ICs, connectors, LEDs; boards, salvage box, coiled cable. Ignore labels and scale ruler.

`03_electronics_high_detail.png` is magenta-backed, useful for icon and future inspection art. Top: large partly overlapping disassembled Bayze stereo, speaker, case/cover, panels, adjustable lamp. Middle: variable capacitor, multimeter, iron/stand, solder, tape, phone, mug; hand tools, parts tray, drawers and power strip. Bottom: individual capacitors, resistors, diodes, LEDs, ICs, connectors, coils, relays, switches, wire, batteries, boards and schematic papers. Overlapping stereo pieces may require manual segmentation or a composite crop. Do not scale this entire board onto a desk.

Suggested art IDs: `bayze_stereo_open`, `bayze_stereo_intact`, `bayze_stereo_cover`, `desk_lamp_on`, `desk_lamp_off`, `chair_hoodie`, `chair_plain`, `multimeter`, `soldering_iron`, `solder_spool`, `component_drawers`, `parts_tray`, `tool_cluster`, `circuit_board_cluster`, `salvage_box`, `coiled_wire`. For other individual items use semantic IDs after checking registry. Keep separate lamp state art; lamp glow itself is handled by room lighting. Prefer off/neutral body with a small emissive bulb for on if state art varies too much.

| Object | Provisional logical size |
|---|---|
| Stereo | 20–28 wide |
| Lamp | 15–22 high |
| Meter | 5–8 high |
| Phone | 5–6 tall/long |
| Screwdriver | 4–7 long |
| Single tiny component | 1–3; group for world view |
| Parts bin / drawers | 8–15 wide |

## Batch 4 — personal belongings and clutter
`04_personal_belongings_clutter.png`: dark panel board. Top left room preview reference only. Top center: seven poster designs, smaller photos, sketches/notes; top right four board views. Middle left: beanie, pullover hoodie, zip hoodie, leather jacket, tank, tee, jeans, belt. Middle center: overflowing hamper, clothing piles, shoes, backpack. Middle right: cigarettes, ashtray, bottle, flask, can, pill bottle, red vial. Next row: books, notebook, sketchpads/notes; phone, headphones, lighter, keys, Sword Bodyspray, takeout carton, coffee cup, dish. Lower row: plant, fan, model, animal figurine, snow globe, speaker, discs, can; decal set; sample inventory icons. Remove icon borders and labels; do not treat sample items as confirmed gameplay objects.

Suggested bedroom subset: ordinary posters and photos, hoodie (black on chair), board (matching Alex's existing equipment if available), clothes pile, shoes, phone, Sword Bodyspray, headphones, books, cup or bottle, spare speaker. Keep room compact. Do not automatically place occult sketches, eldritch posters, ichor vial or a separate sketchbook simply because art exists. Wolf poster can be ordinary music/street art if desired; avoid implying knowledge of Herald imagery. No forced new inventory items.

| Object | Provisional logical size |
|---|---|
| Skateboard | ~27–33 long (roughly 0.8m at character-relative scale), width/height by orientation; disregard generated 56px legend |
| Backpack | 14–20 high |
| Bottle / bodyspray | 6–10 high |
| Phone | 5–6 long |
| Book | 6–10 long |
| Poster | 16–28 high |
| Clothes pile | 12–24 wide, low silhouette |
| Mug / takeout | 4–7 high |

These are approximate target proportions, not engine constants. Validate beside actual character art. Avoid changing established board dimensions in movement animations just to match this sheet; reconcile visually. State swaps should preserve anchoring, and all decorative clutter should not become collision obstacles by default.
