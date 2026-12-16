# Dockworker (`dock_goggles_ponytail`) — character context

Kind: npc · master: `content/npcs/dock_goggles_ponytail.npc.json` · speaker: `dock_goggles_ponytail`

Levels: interlude_01_blue_rose, test_lighting · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/dock_goggles_ponytail.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `haven_dock_cast` → `dock_goggles_ponytail` | `art/atlases/prototype/haven_dock_cast_atlas.png` | 2560×1120 | 160×160 @x1 (logical 160.0) | 13 | carry:3, idle:3, rest:4, walk:3 | approval **design_approved** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
