# Alex (`alex_hospital`) — character context

Kind: npc · master: `content/npcs/alex_hospital.npc.json` · speaker: `alex_hospital`

Levels: hospital_awakening, maintenance_room · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/alex_hospital.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `alex_hospital_illustrated` | `art/atlases/prototype/alex_hospital_atlas.png` | 5120×1280 | 640×640 @x4 (logical 160.0) | 19 | curl:1, idle:1, loot:4, rise:3, sit:1, sleep:1, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `hospital_escape_cast` → `alex_hospital` | `art/atlases/prototype/hospital_escape_cast_atlas.png` | 2560×640 | 160×160 @x1 (logical 160.0) | 8 | curl:1, idle:1, loot:4, sleep:1, walk:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
