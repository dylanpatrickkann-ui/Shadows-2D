# Veraken (`veraken`) — character context

Kind: hero · master: `content/characters/veraken.char.json` · speaker: `veraken`

Levels: act2_couronne_mist, act2_couronne_streets, act2_e1_first_camp, act2_e2_ostet, act2_e3_hopes_crossing, act2_e4_fourth_camp, act2_e5_veyrac, test_settlement, test_utilities · spoken lines: 19 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/veraken.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `act2p_party_cast` | `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 480×390 @x5 (logical 78.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `act2p_party_cast` → `veraken_cou` | `art/atlases/prototype/act2p_party_cast_atlas.webp` | 2880×1560 | 480×390 @x5 (logical 78.0) | 5 | draw_knife:4, idle:1 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_cast` | `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 320×272 @x4 (logical 68.0) | 0 |  | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_cast` → `veraken` | `art/atlases/prototype/veraken_cast_atlas.webp` | 3840×2448 | 320×272 @x4 (logical 68.0) | 106 | barrier:6, camp_eat:1, camp_laugh:1, camp_listen:1, camp_rest:1, camp_sit:1, camp_sleep:1, cast:6, climb_rear:6, climb_side:6, exhaust:2, exhaust_recover:4, hit:5, idle:8, jump:6, pickup:6, reach:6, roll:6, run:6, scout_advance:1, scout_alert:1, scout_duck:1, scout_look_back:1, scout_peek:1, scout_s | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_hood_cast` | `art/atlases/prototype/veraken_hood_cast_atlas.webp` | 3200×816 | 320×272 @x4 (logical 68.0) | 0 |  | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_hood_cast` → `veraken_hood` | `art/atlases/prototype/veraken_hood_cast_atlas.webp` | 3200×816 | 320×272 @x4 (logical 68.0) | 32 | hood_down:3, hood_up:4, idle:2, run:6, sneak:6, talk:3, talk_defiant:1, talk_hips:1, walk:6 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_pairs` | `art/atlases/prototype/veraken_pairs_atlas.webp` | 2688×960 | 448×320 @x4 (logical 80.0) | 0 |  | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_pairs` → `pair_alex_veraken` | `art/atlases/prototype/veraken_pairs_atlas.webp` | 2688×960 | 448×320 @x4 (logical 80.0) | 7 | comfort:1, fist_bump:1, hold:1, laugh:1, protect:1, ruffle:1, tease:1 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_pairs` → `pair_evan_veraken` | `art/atlases/prototype/veraken_pairs_atlas.webp` | 2688×960 | 448×320 @x4 (logical 80.0) | 7 | crouch_talk:1, explain:1, hold:1, hug:1, proud:1, question:1, shoulder:1 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `veraken_pairs` → `pair_evan_veraken_drawing` | `art/atlases/prototype/veraken_pairs_atlas.webp` | 2688×960 | 448×320 @x4 (logical 80.0) | 7 | hold:1, pass_pencil:1, praise:1, show_drawing:1, sketch:1, veraken_draws:1, watch:1 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| veraken_approved_2026_12_14__veraken_cast__veraken |  / art package veraken_approved_2026_12_14: veraken_cast | library | — / — | 0 |
| veraken_boot_knife |  / boot knife | integrated | — / — | 0 |


## Dialogue

`a2d_cm_arrival`, `a2d_cm_mist_come`, `a2d_cm_mist_deal`, `a2d_e1_arrival`, `a2d_e1_q0_camp`, `a2d_e1_veraken`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
