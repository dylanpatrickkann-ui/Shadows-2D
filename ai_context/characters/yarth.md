# yarth (`yarth`) — character context

Kind: art_only · master: `None`

Levels: act2_a1_alainne, act2_a2_calais, act2_a3_geralt_manor, act2_a4_bellereve, act2_a5_mireval, act2_alainne_arrival, act2_alainne_inn, act2_alex_cell · spoken lines: 27 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/yarth.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `yarth_cast` | `art/atlases/prototype/yarth_cast_atlas.webp` | 3456×1632 | 288×272 @x8 (logical 34.0) | 0 |  | approval **integrated** · resolution hd (x8) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `yarth_cast` → `yarth` | `art/atlases/prototype/yarth_cast_atlas.webp` | 3456×1632 | 288×272 @x8 (logical 34.0) | 81 | caw:5, dissolve:5, fall:4, fly:6, form:5, hop:4, idle:8, land:6, look:5, peck:5, perch:10, speak:4, stare:4, takeoff:6, walk:4 | approval **integrated** · resolution hd (x8) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| yarth_crow | crow / 56 crow drawings, 12 of his own | integrated | — / — | 0 |


## Dialogue

`a2d_a1_yarth`, `a2d_ac_lesson`, `a2d_ac_pilot`, `a2d_ac_rescue`, `a2d_ac_step`, `a2d_ac_summon`, `a2d_av_arrival_scout`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
