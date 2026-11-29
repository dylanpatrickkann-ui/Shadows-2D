# Alex bedroom handoff: integration record (2026-11-28, first pass)

Status: room constructed and dressed; scene sequence not started. Screenshots were reviewed with Alex present at 3x, lamp on and off.

## Where things are
| What | Path | Edited? |
|---|---|---|
| Six original boards (byte-identical, SHA-256 verified) + handoff manifest | `art/source/alex_bedroom/` | Never |
| Handoff design docs | `design/levels/level4_bedroom/` (README, BEDROOM_DESIGN, SCENE_AND_STATES, ASSET_EXTRACTION, MASTER_LIBRARY) | Reference |
| Crop map: every piece, its rect, class, tags, world size, state pairs | `art/requests/alex_bedroom_extraction.json` | Yes (the master for extraction) |
| Extraction tool | `tools/cut_library_pieces.py <manifest>` | Code |
| Library: full-resolution transparent crops (icon/inspection sources), world sprites, `library.json` provenance, `preview_world.png` | `art/sheets/alex_bedroom/` | Generated |
| Engine atlas (world sprites, native scale) | `art/atlases/prototype/interior_kit_atlas.png` + `interior_kit.json` (engine `HINT`, `im: 2`) | Generated |
| Room data | `content/levels/level4_sneaking_out/level4_sneaking_out.level.json` | Master |
| Layout helper (engine px against Alex 66 → level JSON) | `tools/layout_alex_bedroom.py` | Yes |
| Tests | `tests/regression/level4.js` (17 checks) | Yes |

## Extraction
201 library pieces, 148 also at world scale. Magenta boards: key + 1 px fringe + despill (window glass). Labelled dark boards: border flood-fill against the panel colour, so dark outlines and clothing survive. World sprites: premultiplied box downscale to the documented logical sizes, hard alpha. Paired states share one canvas and base (door, window/blinds, desk lamp, workbench chair with/without hoodie, Bayze stereo open/intact), so swaps never move.
Not imported (listed under `skipped` in the manifest): mood reference board, scene/room previews, labels, palettes, scale legends, the framed sample icons, and the robot model figure (too close to an existing franchise mecha design).
Lore-sensitive art is extracted but tagged `lore_review` and not placed: poster_sigil, poster_tentacle, note_target, note_eye, note_star, note_sigil_red, pill_bottle, red_vial, journal_sigil, sketchpad_eye, notes_targets.
Cross-references, not new items: `red_vial` → existing `ichor_vial`; `skateboard_deck_top` → Alex's existing board; `variable_capacitor_hd` → the part he diagnoses (repair deferred).

## Emera crafting candidates (68; icon/material candidates only, no recipes or stats)
bayze_stereo_screws, multimeter, soldering_iron, solder_spool, helping_hand, power_supply_bench, component_drawers_large, component_drawers_small, component_bin, board_bin, screwdriver_set, pliers, wire_cutters, tweezers, spudger, wire_stripper, isopropyl_alcohol, flux_tin, electrical_tape, wire_spool, capacitors_group, resistors_group, ics_group, connectors_group, leds_group, circuit_boards_group, salvage_box, cable_coiled, multimeter_hd, soldering_station_hd, variable_capacitor_hd, screwdriver_red_hd, solder_spool_hd, electrical_tape_hd, screwdriver_blue_hd, screwdriver_yellow_hd, screwdriver_precision_hd, pliers_combination_hd, pliers_needlenose_hd, wire_cutters_hd, tweezers_hd, parts_tray_hd, component_drawers_hd, power_strip_hd, capacitors_electrolytic_hd, capacitor_film_hd, capacitor_ceramic_hd, resistor_hd, resistor_b_hd, diode_hd, led_red_hd, led_clear_hd, transistor_hd, ic_dip8_hd, jack_socket_hd, header_connector_hd, terminal_lug_hd, terminal_lug_b_hd, inductor_toroid_hd, transformer_small_hd, relay_hd, toggle_switch_hd, potentiometer_hd, wire_bundle_hd, batteries_aa_hd, battery_9v_hd, circuit_board_hd, circuit_boards_small_hd

## Room (engine px; Alex 66)
192 wide, wall 100, floor depth 72; fixed camera 3x (whole room visible). Back wall: deco panel + plain wall modules; window with closed blinds (opens via flag `l4_bedroom_window_open`, exterior view drawn behind the opening, not baked); door 82 high. Messy bed front-left with a walkway behind it to the window and nightstand; nightstand with Sword bodyspray; secondhand desk (30 high) as the workbench, dressed with parts drawers, multimeter, screwdrivers, the disassembled Bayze stereo, screws and the salvaged desk lamp; workbench chair with the black hoodie (`l4_hoodie_collected` swaps to the plain chair); posters, photos, sticker, shelf with books/speaker/snow globe; clothes pile, headphones, salvage box under the desk, board on the floor.
Lighting: ambient `#3e4a5e`, desk lamp `#ffd795` radius 66 engine px bound to the lamp prop, `l4_bedroom_lamp_off` toggles it (E at the lamp). Ceiling fixture not placed (off in the opening scene; no off sprite exists).
Interactions: inspect barks adapted from SCENE_AND_STATES (stereo, lamp, bed, clothes, bodyspray, posters, board), window toggle, door says "Not yet." Attack, dash, board and powers are disabled.

## Deviations and judgement calls
- Source files keep the handoff's folder and names (`art/source/alex_bedroom/`) instead of the flat `<date>_<id>_v<N>` naming, as the handoff and `art/requests/alex_bedroom_batch1.md` specify.
- Desk: the Batch 2 desk (matching the furniture family) is the workbench; Batch 3 workbench variants are in the library. Chair: the matched Batch 3 pair (plain + hoodie) is used, so the hoodie state never swaps furniture.
- Desk lamp: the neutral "off" body is used in both states; light and glow come from the lighting system (the "on" sprite has baked glow; kept in the library).
- Layout follows BEDROOM_DESIGN's composition, adjusted to the actual sprites: the door art is 54 wide (frame included), so the desk sits at x 76–132 and the door at 136–190.
- Proposed flags registered now: `l4_bedroom_lamp_off`, `l4_bedroom_window_open`, `l4_hoodie_collected` (state hook only; nothing sets it yet). The rest wait for the scene pass.
- No icon cell size exists in the engine yet, so icon candidates are kept as full-resolution transparent crops (no invented size).

## Next (not in this pass)
Scene sequence (stereo diagnosis, Darcy interruption, phone, hoodie/board pickup, hallway exchange, window escape), Darcy art, hallway and fire escape rooms, Alex special animations, contact shadows for furniture.
