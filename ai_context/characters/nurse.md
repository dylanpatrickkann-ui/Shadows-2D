# Nurse (`nurse`) — character context

Kind: npc · master: `content/npcs/nurse.npc.json` · speaker: `nurse`

Levels: level5_the_study · spoken lines: 6

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/nurse.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `nurse` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 2 | idle:1, talk:1 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `medical_staff_cast` | `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `medical_staff_cast` → `nurse` | `art/atlases/prototype/medical_staff_cast_atlas.webp` | 4032×4032 | 672×672 @x6 (logical 112.0) | 17 | check_watch:1, enter_readings:1, greet:1, idle:5, prepare_cuff:1, reach_for_pulse:1, read_chart:1, read_monitor:1, reassure:1, talk:4 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| nurse | clinic / generic Haven medical staff: nurse (front view, static) | superseded | — / — | 1 |
| nurse_illustrated_v1 |  / New Innsmouth medical staff | integrated | — / — | 0 |


## Dialogue

`l5_station_vitals`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
