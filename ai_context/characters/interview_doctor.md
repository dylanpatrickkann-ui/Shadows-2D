# Doctor (`interview_doctor`) — character context

Kind: npc · master: `content/npcs/interview_doctor.npc.json` · speaker: `interview_doctor`

Levels: level5_the_study · spoken lines: 14

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/interview_doctor.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `interview_doctor` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 26 | idle:6, note:6, talk:6, walk:8 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `study_physician_cast` | `art/atlases/prototype/study_physician_cast_atlas.webp` | 4032×2016 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `study_physician_cast` → `interview_doctor` | `art/atlases/prototype/study_physician_cast_atlas.webp` | 4032×2016 | 672×672 @x6 (logical 112.0) | 20 | gesture:1, idle:4, lean:1, listen:1, note:2, observe:1, question:1, read:1, seat:1, seat_note:1, talk:4, waiver_offer:1, walk:1 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| interview_doctor | clinic / generic Haven medical staff: interviewing physician (role assignment provisional) | superseded | — / — | 0 |
| interview_doctor_study_v2 |  / Study cinematic key poses | integrated | — / — | 0 |


## Dialogue

`l5_interview`, `l5_lounge_doctor`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
