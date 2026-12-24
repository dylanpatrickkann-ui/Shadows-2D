# Emera's lift and Uncle Pai's (2026-12-24)

Level `emera_lift_restaurant` (engine key `elift`, order 6.35), branch `feature/emera-lift-restaurant`. **Integrated, author review pending.**
Generator: `tools/layout_emera_lift_restaurant.py` (level, cinematics, events, `el_*` flags; `--art` recuts the table foregrounds).
Handoff text: [handoff/README_CLAUDE.md](handoff/README_CLAUDE.md). It supersedes the 2026-12-01 lift-only handoff.

Play it: title menu → Tests → "Lift and Uncle Pai's (Emera)", or finish the mining-drone bay and take the lift.

## Flow
`emera_drone_bay` (repair, ignored call and scrap test unchanged) → lift trigger → **`emera_lift_restaurant`** → `skyway_bar` (unchanged).

| Cinematic | What happens | Input |
|---|---|---|
| `cine_el_ascent` (32 s) | Three industrial decks, the floor divider, the farm and its suns. Phone buzzes with the farm level in view: reach, take, read, look up, dismiss, lower | none |
| `cine_el_arrival` (5 s) | She walks from the door to the booth (existing HD walk) | none |
| `cine_el_meal` | Soup: full, half, empty. Then the voicemail: reach, read, listen, worry, alarm, lower | advances the message |
| `cine_el_departure` (5 s) | Rise and pocket the phone, take the bag, shoulder it, adjust, stride, walk out | none |

- Each shot can be skipped on its own. Skipping all four ends in the bar with the same flags.
- **Saves:** on entering the lift, on entering the restaurant, and on entering the bar. A reload in the restaurant replays the arrival, not the lift.
- **Text:** no line was written for this level. The message is `maintenance_room/dialogue/mr_voicemail`, nodes `n1` and `n2`, played in place
  (its `n0`, "The call goes to voicemail.", is the caller's side). Edit it there and both scenes change.

## Registration
| Item | Value |
|---|---|
| Emera's four boards | Not drawn at one scale. Matched on her head and goggles: lift 1.00, eating 1.13, voicemail 1.177, departure 0.965. `source_heights` in the atlas request corrects each board with one factor; no single frame is rescaled |
| Anchors | Planted boots for standing and seated frames; hip for the stride; a reviewed point for "take the bag" (the hanging bag pulled the automatic one) |
| Seat | One position for all twelve seated poses. The table is a pixel-aligned cut of the plate drawn over her legs |
| Lift scale | 0.2246 engine px per preview px: Emera stands 64 px, as in the approved previews |
| Restaurant scale | 5 plate px per engine px (chair seats, table tops and door height agree with a 64 px Emera) |
| Bowl states | One canvas, one base, cross-faded |
| Spoon, phone, bag | Drawn into her hands. The spoon leaves the place setting and the bag leaves the floor on the frame she holds them |

Paint order on the lift: far city, decks with workers and mechs, girders, farm and suns, **floor divider**, shaft rails and beams, **carriage**, Emera.
The three staging previews are in `art/reference/emera_lift_2026_12_01/` (reference only).

## Art
- 13 approved originals byte-identical in `art/source/emera_lift_restaurant_hd_2026_12_24/`; request `art/requests/emera_lift_restaurant_hd_2026_12_24.board_atlas.json`.
- `emera_lift_cast` (24 poses, density 7), `emera_lift_kit` (im 65), `uncle_pai_kit` (im 66), all lossless. The four lift plates and the restaurant plate are
  read straight from the originals. Mattes checked on black, white and checker.
- Workers, mechs, cook and patrons are existing approved cast art.
- **Density:** the closest shots show plates above their own pixels: farm and decks up to about 1.8x, restaurant 1.2x wide and 2x in the voicemail shot.
  Emera's poses are at or near 1:1 up to zoom 3.5 and 1.4x at zoom 5.
- **Memory:** 144 MB of level art decoded with both rooms loaded (budget 256 MB): new art 57 MB, existing cast sheets 68 MB, phone UI 13 MB. Her existing HD
  sheet (47.5 MB) is cached besides. Nothing new loads at boot.
- **Registered but not staged:** unlit sun and lamp, `eat_rest`, `go_seated_phone` (phone at her ear; the message ends with it lowered), phone off.
- **Not cut:** modular booths, table, chair, tray (the plate paints its own furniture), backpack side and flat views, phone back.

## Engine additions (opt-in; `design/rules/content-format.md`)
- Composite props: `smooth`, `crop`, `flip_x`. Prop haze: `smooth`. Phone effect: `frame_rect`, `screen`, `items`. Atlas kit pieces: `mirror`.
- A room's `hero_sprite` sheet is waited for on entry. Before, Emera's old 1x sheet could show until the HD one had loaded.

## Provisional, for the author
- The clock on her phone (4:48) and the "New voicemail" / "VOICEMAIL" labels. Notes give the call as 4:12 in one place and "5 a.m." in another.
- Which existing people sit in the restaurant (food-cart cook, newspaper reader, woman with a phone).
- The street arrival is a fade. No street shot was staged; the older street preview is reference only.

## Open
- No sound: the engine has no audio bus. The phone buzz is an authored cue that stays silent.
- Next in the story: Emera's search montage (EM-03).

## Checks
`tests/regression/emera_lift_restaurant.js` (23): hand-overs, order, direction of travel, divider depth, no playback on the lift, bowl and spoon states, one seat,
message text and order, flags, skip, reload, abort. In-engine stills: `review.webp`.
