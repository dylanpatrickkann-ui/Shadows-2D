# Lab tech (`lab_tech`) — character context

Kind: npc · master: `content/npcs/lab_tech.npc.json` · speaker: `lab_tech`

Levels: level5_the_study · spoken lines: 3

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/lab_tech.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `lab_tech` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 2 | idle:1, talk:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `medical_staff_cast` | `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `medical_staff_cast` → `lab_tech` | `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 672×672 @x6 (logical 112.0) | 12 | confirm:1, idle:5, operate_control:1, point_terminal:1, read_results:1, talk:3 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| lab_tech | clinic / generic Haven medical staff: lab tech (front view, static) | superseded | — / — | 1 |
| lab_tech_illustrated_v1 |  / New Innsmouth medical staff | integrated | — / — | 0 |


## Dialogue

`l5_station_aetheric`, `l5_station_questionnaire`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
