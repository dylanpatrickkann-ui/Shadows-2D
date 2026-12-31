# irr_brigand (`irr_brigand`) — character context

Kind: art_only · master: `None`

Levels: act2_a1_alainne · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/irr_brigand.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `irr_brigand_cast` | `art/atlases/prototype/irr_brigand_cast_atlas.webp` | 4080×4095 | 680×455 @x5 (logical 91.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_brigand_cast` → `irr_brigand` | `art/atlases/prototype/irr_brigand_cast_atlas.webp` | 4080×4095 | 680×455 @x5 (logical 91.0) | 54 | bash:5, block:4, death:6, guard:4, guard_break:5, guard_walk:6, hurt:2, idle:1, run:6, staggered:4, strike:5, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_brigand_scene_cast` | `art/atlases/prototype/irr_brigand_scene_cast_atlas.webp` | 4080×2730 | 680×455 @x5 (logical 91.0) | 0 |  | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_brigand_scene_cast` → `irr_brigand_scene` | `art/atlases/prototype/irr_brigand_scene_cast_atlas.webp` | 4080×2730 | 680×455 @x5 (logical 91.0) | 28 | cleave:6, give_up:4, idle:1, laugh:1, punch:4, sweep:6, talk:2, threaten:1, turnaround:3 | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| irregular_brigand | mail and leather, axe / A11: idle, walk, run, attacks, reactions, defeat; surrender and talking on a sheet of their own | integrated | — / — | 3 |


Open visual debt (active records, first items):

- irregular_brigand: one idle drawing
- irregular_brigand: no kick for Chapter Eleven
- irregular_brigand: cleave and sweep registered, no attack uses them


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
