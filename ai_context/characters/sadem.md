# Dr. Sadem (`sadem`) — character context

Kind: npc · master: `content/npcs/sadem.npc.json` · bio: `design/characters/sadem.md` · speaker: `sadem`

Levels: level5_the_study, test_fangs_point · spoken lines: 1 · tracker: type=npc, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/sadem.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/xeras_sadem_illustrated_2026-12-04/silver_haired_dr_sadem_in_lab_coat.png` sha256 `143f6e51d2ce6770…` approved 2026-12-04

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `fp_shoulder_cast` | `art/atlases/prototype/fp_shoulder_cast_atlas.webp` | 3240×516 | 540×516 @x6 (logical 86.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `sadem` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 26 | examine:6, idle:6, lean:2, sleep:6, talk:6 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `sadem_illustrated` | `art/atlases/prototype/sadem_illustrated_atlas.png` | 3584×2688 | 448×448 @x4 (logical 112.0) | 46 | clipboard:6, examine:6, glasses:6, idle:6, lean:2, sleep:6, talk:6, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| sadem_alex_shoulder_hd | lab coat; with Alex kneeling / shoulder contact 6, joined | integrated | — / — | 0 |
| sadem_base | lab coat / idle, talk, examine/lean, sleep | superseded | — / — | 2 |
| sadem_illustrated_v1 | white lab coat, white shirt, red tie, black trousers, glasses / idle 6, walk 8, talk 6, glasses 6, clipboard 6, examine  | integrated | verified: alpha on light/dark grounds, one scale per board from standing poses, feet anchors, cell bounds, previews / level5_the_study group_testing: replaces the cast actor sadem (same actor ids, dialogue, story flags and positions); player-facing label unchanged | 2 |


Open visual debt (active records, first items):

- sadem_illustrated_v1: Glasses, clipboard and walk anims are packed but no current Level 5 script plays them.
- sadem_illustrated_v1: The intrusion eye glow (code-drawn) also overlays the art glow during the Sleep frames.


## Portraits (4) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `professional_smile`, `stern`, `mental_intrusion`*

(* explicit: used only when a line asks for it)


## Dialogue

`l5_sleep`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
