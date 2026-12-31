# irr_poacher (`irr_poacher`) — character context

Kind: art_only · master: `None`

Levels: act2_a1_alainne · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/irr_poacher.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `irr_poacher_cast` | `art/atlases/prototype/irr_poacher_cast_atlas.webp` | 4080×3680 | 680×460 @x5 (logical 92.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_poacher_cast` → `irr_poacher` | `art/atlases/prototype/irr_poacher_cast_atlas.webp` | 4080×3680 | 680×460 @x5 (logical 92.0) | 50 | death:6, hurt:2, idle:6, retreat:6, run:6, shot:8, sidearm:6, staggered:4, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_poacher_scene_cast` | `art/atlases/prototype/irr_poacher_scene_cast_atlas.webp` | 4080×3220 | 680×460 @x5 (logical 92.0) | 0 |  | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `irr_poacher_scene_cast` → `irr_poacher_scene` | `art/atlases/prototype/irr_poacher_scene_cast_atlas.webp` | 4080×3220 | 680×460 @x5 (logical 92.0) | 34 | draw_knife:6, give_up:4, handle_gear:3, idle:1, laugh:1, nock:3, set_down:6, talk:4, turnaround:3, watch:3 | approval **approved_source** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| irregular_poacher | green hood, bow and knife / A11: idle, walk, run, attacks, reactions, defeat; surrender and talking on a sheet of their  | integrated | — / — | 1 |


Open visual debt (active records, first items):

- irregular_poacher: three stagger drawings change the bow hand and are not played


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
