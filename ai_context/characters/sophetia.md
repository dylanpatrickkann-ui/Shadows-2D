# Sophetia (`sophetia`) — character context

Kind: hero · master: `content/characters/sophetia.char.json` · speaker: `sophetia`

Levels: test_utilities · spoken lines: 0 · tracker: type=character, written=yes, art_requested=partial, art_in=yes, integrated=yes, tested=partial

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/sophetia.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `sophetia` | `art/atlases/prototype/sophetia_atlas.webp` | 4032×2688 | 448×448 @x4 (logical 112.0) | 57 | dash:6, hurt:2, idle:7, jump:4, ko:3, ko_recover:1, land:2, light_bolt:6, physical_fallback:6, run:6, talk:6, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `sophetia_arts` | `art/atlases/prototype/sophetia_arts_atlas.webp` | 4032×2688 | 448×448 @x4 (logical 112.0) | 58 | bead_toss:6, beam_sustain:6, dispel:6, illusion_cast:6, jewel_ward:6, onyx_absorb:6, protective_cast:6, ring_cast:4, seal_inscribe:6, spear_volley:6 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `sophetia_scenes` | `art/atlases/prototype/sophetia_scenes_atlas.webp` | 2688×2240 | 448×448 @x4 (logical 112.0) | 30 | aid_comfort:1, aid_examine:1, aid_help_rise:1, aid_kneel:1, aid_offer_hand:1, aid_reassure:1, beckon:1, book_cast:1, book_close:1, book_closed:1, book_open:1, book_page_turn:1, book_think:1, ground_reach:1, ground_read:1, ground_rest:1, ground_think:1, halt:1, inspect:1, interact_ready:1, kneel:1, l | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| sophetia_illustrated_2026_12_10__sophetia__sophetia |  / art package sophetia_illustrated_2026_12_10: sophetia | integrated | — / — | 3 |
| sophetia_illustrated_2026_12_10__sophetia_arts__sophetia |  / art package sophetia_illustrated_2026_12_10: sophetia_arts | integrated | — / — | 2 |
| sophetia_illustrated_2026_12_10__sophetia_scenes__sophetia |  / art package sophetia_illustrated_2026_12_10: sophetia_scenes | integrated | — / — | 3 |


Open visual debt (active records, first items):

- sophetia_illustrated_2026_12_10__sophetia__sophetia: idle has 4 source poses (7 engine slots via aliases idle4-6 -> idle3, idle2, idle1); run has 6 poses (6-frame cycle): motion quality needs a playtest look
- sophetia_illustrated_2026_12_10__sophetia__sophetia: palette drift: P1 boards softer plum/brown, ability and scene boards saturated crimson, jewel_ward tan (not regraded)
- sophetia_illustrated_2026_12_10__sophetia__sophetia: logical height 65 is a provisional choice (5 ft 8 in vs Evan 68 / Rose 66)
- sophetia_illustrated_2026_12_10__sophetia_arts__sophetia: palette drift: P1 boards softer plum/brown, ability and scene boards saturated crimson, jewel_ward tan (not regraded)
- sophetia_illustrated_2026_12_10__sophetia_arts__sophetia: logical height 65 is a provisional choice (5 ft 8 in vs Evan 68 / Rose 66)
- sophetia_illustrated_2026_12_10__sophetia_scenes__sophetia: palette drift: P1 boards softer plum/brown, ability and scene boards saturated crimson, jewel_ward tan (not regraded)
- sophetia_illustrated_2026_12_10__sophetia_scenes__sophetia: logical height 65 is a provisional choice (5 ft 8 in vs Evan 68 / Rose 66)
- sophetia_illustrated_2026_12_10__sophetia_scenes__sophetia: rest and compassionate_aid boards have no upright pose: scale matched by pose (seated 52 px, kneel vs interactions kneel); review


## Portraits (12) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `talk`, `concerned`, `determined`, `surprised`, `confused`, `happy`, `amused`, `frustrated`, `hurt`, `angry`, `in_thought`

(* explicit: used only when a line asks for it)


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
