# Participant (`participant_10`) — character context

Kind: npc · master: `content/npcs/participant_10.npc.json` · speaker: `participant_10`

Levels: level5_the_study · spoken lines: 1

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/participant_10.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `participant_10` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 5 | drink:1, hold:1, idle:1, seat:1, slump:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `study_group_cast` | `art/atlases/prototype/study_group_cast_atlas.webp` | 4032×2688 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `study_group_cast` → `participant_10` | `art/atlases/prototype/study_group_cast_atlas.webp` | 4032×2688 | 672×672 @x6 (logical 112.0) | 10 | dazed:1, drink:2, hold:1, idle:1, seat:1, slump:3, unconscious_seated:1 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| participant_10 | street / study participant seated/hold/drink/slump | superseded | — / — | 0 |
| participant_10_study_v2 |  / Study cinematic key poses | integrated | — / — | 1 |


Open visual debt (active records, first items):

- participant_10_study_v2: Never on the floor by design: slump ends in unconscious_seated (held).


## Dialogue

`l5_group_elderly_man`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
