# Alex (`alex_companion`) — character context

Kind: npc · master: `content/npcs/alex_companion.npc.json` · speaker: `alex_companion`

Levels: level5_the_study, maintenance_room, test_fangs_point · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/alex_companion.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` → `alex_companion` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 18 | idle:7, interact:1, talk:2, walk:8 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
