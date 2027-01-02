# Subterranean EDK v1: integration record (2027-01-01)

Source: `Subterranean_EDK_v1_Approved_Art.zip` (16 boards, 99 pieces, `CLAUDE_HANDOFF.md`), filed unchanged in `handoff/`. Branch `claude/subterranean-edk`.

| | Source art | Processed | Integrated | Tested | Author review in engine |
|---|---|---|---|---|---|
| SUB-01 to SUB-16 | approved 2027-01-01 | yes | demonstration level, three campaign rooms | yes | **pending** |

The approval covers the original boards only. Cuts, sizes, derived surfaces, light and every room below are proposals until the author has seen them in the game.

**Look at it:** `python tools/godot/preview.py test_subterranean` (title menu, Testing: "Test: Subterranean kit"); `python tools/godot/preview.py act2_e2_ostet --room e2_cave`; `act2_a1_alainne --room a1_cave` and `--room a1_orepath`.
Pictures: [demonstration rooms](review_demo.webp), [campaign rooms](review_campaign.webp), [repeats](review_repeats.webp).

## Chain

`tools/subterranean_edk.py package <extracted zip>` (the handoff's proposal plus the review, as tables) → `./shadows art import build/subterranean_package` → `art approve` →
`art/requests/subterranean_edk_2027_01_01.board_atlas.json`. Then `tools/derive_subterranean.py` → `art/requests/subterranean_derived.board_atlas.json`. Both are in the build graph.
All 16 originals match `SHA256SUMS.txt` and lie byte for byte in `art/source/subterranean_edk_2027_01_01/` with `PROVENANCE.json`. Every piece, its cut, size, kit and rooms: [`asset_map.csv`](asset_map.csv).

| Kit | im | Pieces | Atlas px | File MB | Decoded MB | res min / median / max |
|---|---:|---:|---|---:|---:|---|
| sub_walls_kit | 89 | 10 | 4028×883 | 2.7 | 14.2 | 2.0 / 2.1 / 4.0 |
| sub_ground_kit | 90 | 3 | 1344×141 | 0.2 | 0.8 | 4.0 |
| sub_formations_kit | 91 | 21 | 3884×1136 | 3.0 | 17.6 | 2.0 / 4.0 / 4.0 |
| sub_resources_kit | 92 | 16 | 3328×240 | 0.7 | 3.2 | 4.0 |
| sub_water_kit | 93 | 9 | 2757×264 | 0.4 | 2.9 | 2.3 / 2.4 / 4.0 |
| sub_structures_kit | 94 | 13 | 3846×664 | 1.4 | 10.2 | 3.2 / 3.8 / 4.0 |
| sub_rail_kit | 95 | 6 | 1958×214 | 0.4 | 1.7 | 4.0 |
| sub_equipment_kit | 96 | 9 | 1791×200 | 0.3 | 1.4 | 4.0 |
| sub_ecology_kit | 97 | 6 | 2187×397 | 0.6 | 3.5 | 3.7 / 4.0 / 4.0 |
| sub_depth_kit | 98 | 6 | 2624×504 | 0.6 | 5.3 | 1.7 / 2.3 / 3.0 |
| sub_surfaces_kit (derived) | 99 | 12 | 3839×840 | 2.4 | 12.9 | 2.0 / 2.3 / 4.0 |
| **Total** | | **99 + 12** | | **12.7** | **73.7** | |

Lossless, native density per piece capped at 4, never upscaled. A kit loads only with a room that shows one of its pieces.
Moved from the proposal: the floor squares and parallax strips went to `sub_walls_kit`, the portals to `sub_formations_kit`. What rooms replace by a repeating version now sits together, so no room decodes those 14 MB.

## Review of the proposed rectangles

Every rectangle was measured against the board: paint cut off outside it, pieces of a neighbour inside it. **96 of 99 kept as proposed.** Changed:

- `sub_web_corner`, `sub_web_barrier`: their rectangles touched and each cut off a few pixels; now whole, the neighbour's silk erased.
- `sub_tool_shovel`: the lantern's handle showed in its margin; erased.

Key and colour (the handoff's checks by hand):

- **Amethyst geode:** the key took its crystals for backing (4,575 pixels thinned or greyed, also with the proposed option). New opt-in option `solid_core`: violet and opaque as painted.
- **Webs, nest, bones, burrow, ground decals, timber debris, broken rail:** pink tint below the key's limit. New opt-in option `spill_ref` measures it against the subject's own colour.
- **Lantern glass, ropes, bridges, egg sacs:** magenta showing through is neutralised in the whole piece. Everything else: 2 px at the silhouette. No global change of hue.
- Dark cavern mouths stay opaque; gaps in timber, rope, rails, webs and the double column are open.
- All seven state pairs share one canvas and density and are registered on their stable lower part.

## Scale (Evan 68 logical px = 1.75 m)

The suggested sizes were kept except: cave wall 184 instead of 140 px (4.7 m; the board has the pixels for it), columns and the foreground column 248 instead of 140 and 220 (their flat tops have to
meet the ceiling), foreground sides 248 instead of 220.
**Below the density of the 2x picture:** `sub_fg_column`, 1.7 source px per logical px; slightly softer.

## Repeating surfaces (`tools/derive_subterranean.py`)

None of the "repeating" pieces closed on itself. Ends are laid over each other and cut along the path where they differ least; every pixel is from the original, nothing is repainted, mirrored or cross-faded.
Step across the join, before → after (step inside the painting): wall 22 and 26 → 8 (7); stream 31 → 6 (5); bank 34 → 4 (7); parallax 11, 12, 19 → 3, 4, 5 (3, 4, 4); floors 9 to 19 → 4 to 7 (4 to 7).
Full figures: `art/sheets/subterranean_derived/derive_report.json`. Rails: the numbers say little (the cut runs through open gaps); judged by eye, sleepers about evenly spaced.

- **Hairlines:** tiles first showed a dark line at every repeat: mipmaps mix a tile's edge with the transparent margin round it. New opt-in option `wrap` fills that margin with the tile's other end.
  **The older ground tiles have the same lines** (`wld_ground_*`, seen in `wild_clearing` and `set_calais`). Not touched here; `wrap` would fix them.
- **Known flaws:** the wall repeats every 590 logical px, the stream every 120; both can be recognised in a long room. Cover with portals, columns and boulders.

## Demonstration level `test_subterranean` (`tools/layout_subterranean.py`)

Scale and pairs; natural cave; ore cavern; abandoned mine; creature den; water chamber; deep cavern. All 99 pieces are on show, 12 of them only through their repeating version. One test flag swaps every pair.

- Portals: jambs block, the threshold is a real exit. Timber frames: posts only. Water: authored regions, never the picture. Foreground and ceiling: never solid.
- Ladder, stairs, scaffold, walkway and bridges are pictures against the wall. **Capability gap:** no raised walking or climbing on them exists, and none was added.
- Crystals and fungi that glow have a room light. They are ordinary, tagged `not_beyond`.

- **Above the wall (author, 2027-01-01: no black gap under the ceiling):** the same rock goes on behind the ledge, darker and a little slower, up into the ceiling. In all walled caves, here and in
  the campaign; no new art. The open cavern has dim, blue-tinted rock behind its far layers. Its parallax strips are now shown only there.

## Campaign rooms (`tools/cave_look.py`)

**Only the look changed.** Triggers, fights, exits, spawns, people, quest places, sizes and walk lines equal `main` field by field. All scenery is non-solid and behind the walk line, except the foreground.

| Room | What it shows now |
|---|---|
| `act2_e2_ostet/e2_cave` | A spinner's lair: webs, eggs, a burrow, bones, turquoise fungi. Written by `tools/layout_act2_campaign.py` (look key `ostet_cave`). The web theme follows the giant spider that stands in for the beast |
| `act2_a1_alainne/a1_cave` | Dry and quiet: crystals, geode, gold fungi, a nest and bones at the far end. Hand-owned room, edited by `tools/cave_look.py apply` |
| `act2_a1_alainne/a1_orepath` | The forest stays. At the dead end on the right: timbered mine mouth, track, loaded cart, tools. The quest's "ore crates" box is now `sub_ore_sort_box`. Taken out: the decorative pond, a fir and cattails that stood there |

Still boxes: "cave treasure", "abandoned gear", "the thing in the dark" (creature not chosen). The kit has nothing for them.

## Author's questions

1. Do the three campaign rooms look right, above all the light (all values DRAFT) and the size of wall and columns?
2. The mine mouth on the ore road looks like a way in and is not one. Keep it, close it with the cave-in, or make a mine room later?
3. Ostet's webs and eggs suit a spider. If another beast is chosen for E2.q5, they should go.

## Next candidates (not touched)

`act2_a2_calais` smugglers' hideout (greybox "cave"), the predator den in the Alainne forest, Ardenne's catacombs and Fort Grossir's tunnels (natural passages only; masonry still has to be drawn), `./shadows generate` (it still makes no caves).
Not in this kit, as the handoff says: crypt and fort masonry, Mist-changed caves, moving water, loose cart wheels, swinging lantern or hoist, mining, raised movement.

## Tests

Godot 4.7.2, headless or software-drawn; no graphics card, no person playing.

| Check | Result |
|---|---|
| `python tests/godot/test_godot.py --tables` | OK. Every recorded fight of E2 and A1 replays step for step; every Alainne quest on foot; both engines register the same 53 levels and 100 kits. The same suite was green on `main` before. Run again, without `--tables`, after the gap above the walls was closed: OK |
| `engine/godot/tests/subterranean.gd` (new, in the suite) | 439 checks, 0 failed: every way, jambs, water, buffer, pairs there and back, scenery that never blocks, nothing of it in front of the walk line |
| Gameplay data of the three campaign rooms against `main` | equal, except the picture of `a1_q4_ore` |
| `./shadows test` | 18 of 19 suites at first. The art-ingest example used kit number 90, which is taken now; moved to 990, its suite then passed 70 of 70 |
| `python tests/regression/harness.py run` | OK, 0 unexpected differences |
| `python tests/perf/check_performance.py` | OK. It measures the levels of the campaign file, so **not** Ostet, Alainne or the test level |
| `python tools/validate.py`, `./shadows campaign check`, `tools/production_report.py` | OK |
| `./shadows art review` | no finding on any `sub_` kit. Its one error (`level5_fx`) is older |
| Rebuild | all 11 atlases byte-identical; `imperial_settlement_v1`, `imperial_edk_v1`, `wilderness_edk_v1` too, so the new builder options change nothing that does not ask for them |
| Whole build (`./shadows build`), act one end to end (`tests/e2e/campaign.py`) | not run: nothing of Act I or of the page's code changed |

Art in memory, measured in Godot with mipmaps: demonstration rooms 50 to 74 MB, `e2_cave` 79, `a1_cave` 143, `a1_orepath` 288 (trees, sky and people are most of it; the mine brings about 64, because one timber
frame loads the whole structures kit).

