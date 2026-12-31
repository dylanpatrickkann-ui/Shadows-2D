# irr_highwayman (`irr_highwayman`) — character context

Kind: art_only · master: `None`

Levels: act2_a1_alainne · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/irr_highwayman.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `irr_highwayman_cast` | `art/atlases/prototype/irr_highwayman_cast_atlas.webp` | 4080×3600 | 680×450 @x5 (logical 90.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_highwayman_cast` → `irr_highwayman` | `art/atlases/prototype/irr_highwayman_cast_atlas.webp` | 4080×3600 | 680×450 @x5 (logical 90.0) | 52 | death:6, dodge:5, hurt:2, idle:6, lunge:5, prowl:1, recover:2, run:6, slash:4, slash_2:5, staggered:4, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_highwayman_scene_cast` | `art/atlases/prototype/irr_highwayman_scene_cast_atlas.webp` | 4080×2250 | 680×450 @x5 (logical 90.0) | 0 |  | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_highwayman_scene_cast` → `irr_highwayman_scene` | `art/atlases/prototype/irr_highwayman_scene_cast_atlas.webp` | 4080×2250 | 680×450 @x5 (logical 90.0) | 21 | give_up:4, idle:1, laugh:1, ready:1, retreat_cut:6, talk:4, taunt:1, turnaround:3 | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| irregular_highwayman | vest and scarf, dagger / A11: idle, walk, run, attacks, reactions, defeat; surrender and talking on a sheet of their own | integrated | — / — | 1 |


Open visual debt (active records, first items):

- irregular_highwayman: retreating slash registered, no attack uses it


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
