# Alex (`alex_study`) — character context

Kind: npc · master: `content/npcs/alex_study.npc.json` · speaker: `alex_study`

Levels: level5_the_study · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/alex_study.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `alex_study_illustrated` | `art/atlases/prototype/alex_study_atlas.png` | 5120×1280 | 640×640 @x4 (logical 160.0) | 15 | floor:3, floor_still:1, idle:1, seat:1, seat_wait:1, slump:2, snicker:1, vial_after:2, vial_drink:2, vial_inspect:1 | approval **not_recorded** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `level5_cast` → `alex_study` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 15 | floor:3, idle:3, seat:3, seat_wait:2, slump:4 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
