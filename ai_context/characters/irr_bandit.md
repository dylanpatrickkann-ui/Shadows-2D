# irr_bandit (`irr_bandit`) — character context

Kind: art_only · master: `None`

Levels: act2_a1_alainne · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/irr_bandit.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `irr_bandit_b_cast` | `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 680×455 @x5 (logical 91.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_b_cast` → `irr_bandit_b` | `art/atlases/prototype/irr_bandit_b_cast_atlas.webp` | 4080×3640 | 680×455 @x5 (logical 91.0) | 47 | backstep:4, death:6, hurt:2, idle:6, jab:5, lunge:6, recover:2, run:6, staggered:4, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_b_scene_cast` | `art/atlases/prototype/irr_bandit_b_scene_cast_atlas.webp` | 4080×1820 | 680×455 @x5 (logical 91.0) | 0 |  | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_b_scene_cast` → `irr_bandit_b_scene` | `art/atlases/prototype/irr_bandit_b_scene_cast_atlas.webp` | 4080×1820 | 680×455 @x5 (logical 91.0) | 22 | alert:1, give_up:4, heavy:6, idle:1, laugh:1, ready:1, talk:4, taunt:1, turnaround:3 | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_cast` | `art/atlases/prototype/irr_bandit_cast_atlas.webp` | 4080×3640 | 680×455 @x5 (logical 91.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_cast` → `irr_bandit` | `art/atlases/prototype/irr_bandit_cast_atlas.webp` | 4080×3640 | 680×455 @x5 (logical 91.0) | 47 | backstep:4, death:6, hurt:2, idle:6, jab:5, lunge:6, recover:2, run:6, staggered:4, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_scene_cast` | `art/atlases/prototype/irr_bandit_scene_cast_atlas.webp` | 4080×1820 | 680×455 @x5 (logical 91.0) | 0 |  | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_bandit_scene_cast` → `irr_bandit_scene` | `art/atlases/prototype/irr_bandit_scene_cast_atlas.webp` | 4080×1820 | 680×455 @x5 (logical 91.0) | 22 | alert:1, give_up:4, heavy:6, idle:1, laugh:1, ready:1, talk:4, taunt:1, turnaround:3 | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| irregular_bandit | patched vest, club / A11: idle, walk, run, attacks, reactions, defeat; surrender and talking on a sheet of their own | integrated | — / — | 1 |


Open visual debt (active records, first items):

- irregular_bandit: heavy overhead swing registered, no attack uses it


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
