# Doctor (`attending_doctor`) — character context

Kind: npc · master: `content/npcs/attending_doctor.npc.json` · speaker: `attending_doctor`

Levels: level5_the_study · spoken lines: 3

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/attending_doctor.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `attending_doctor` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 6 | idle:4, talk:2 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `study_physician_cast` | `art/atlases/prototype/study_physician_cast_atlas.webp` | 4032×2016 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `study_physician_cast` → `attending_doctor` | `art/atlases/prototype/study_physician_cast_atlas.webp` | 4032×2016 | 672×672 @x6 (logical 112.0) | 13 | idle:4, instruct:1, observe:1, tablet_read:1, tablet_tap:2, talk:4 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| attending_doctor | clinic / generic Haven medical staff: attending doctor (tablet loop) | superseded | — / — | 0 |
| attending_doctor_study_v2 |  / Study cinematic key poses | integrated | — / — | 0 |


## Dialogue

`l5_group_admin`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
