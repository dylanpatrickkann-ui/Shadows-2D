# Passenger (`commuter_c`) — character context

Kind: npc · master: `content/npcs/commuter_c.npc.json` · speaker: `commuter_c`

Levels: level1_errand, level2_breakfast, level5_the_study · spoken lines: 1

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/commuter_c.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `commuter_c` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 7 | idle:4, read:1, rest:1, talk:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| commuter_c | street / seated civilian (idle/read/talk/rest) | integrated | — / — | 1 |


Open visual debt (active records, first items):

- commuter_c: Sits behind a bench (composite has no seat): hips/bench alignment by eye


## Dialogue

`l5_train_passenger`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
