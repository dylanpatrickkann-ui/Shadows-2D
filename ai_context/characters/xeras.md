# General Xeras (`xeras`) — character context

Kind: npc · master: `content/npcs/xeras.npc.json` · bio: `design/characters/xeras.md` · speaker: `xeras`

Levels: act2_xeras_debrief, fangs_point, level5_the_study · spoken lines: 42 · tracker: type=npc, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/xeras.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/xeras_sadem_illustrated_2026-12-04/general_xeras_in_command.png` sha256 `11d16b35332818e3…` approved 2026-12-04

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `fp_split_cast` | `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 552×552 @x6 (logical 92.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `fp_split_cast` → `xeras_fps` | `art/atlases/prototype/fp_split_cast_atlas.webp` | 3864×3312 | 552×552 @x6 (logical 92.0) | 9 | idle:1, walk:8 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `level5_cast` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 0 |  | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `level5_cast` → `xeras` | `art/atlases/prototype/level5_cast_atlas.png` | 2560×1920 | 160×160 @x1 (logical 160.0) | 8 | idle:6, talk:2 | approval **mixed** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |
| `xeras_illustrated` | `art/atlases/prototype/xeras_illustrated_atlas.png` | 3584×2688 | 448×448 @x4 (logical 112.0) | 42 | idle:6, orders:8, talk:6, terminal:6, view_back:1, view_front:1, view_front_3q_left:1, view_front_3q_right:1, view_profile_left:1, view_profile_right:1, view_rear_3q_left:1, view_rear_3q_right:1, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (cached) |
| `xeras_sweep_cast` | `art/atlases/prototype/xeras_sweep_atlas.webp` | 3744×1104 | 624×552 @x6 (logical 92.0) | 0 |  | approval **approved_source** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `xeras_sweep_cast` → `xeras_sweep` | `art/atlases/prototype/xeras_sweep_atlas.webp` | 3744×1104 | 624×552 @x6 (logical 92.0) | 12 | sweep_far:6, sweep_near:6 | approval **approved_source** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| xeras_base | uniform / authority idle | superseded | — / — | 2 |
| xeras_fangs_point_hd | uniform, eyepatch / walk right 8, walk left 8, command gestures 6 | integrated | — / — | 0 |
| xeras_illustrated_v1 | uniform as approved / idle 6, walk 8, talk 6, orders 8, terminal 6 + 8 directional reference views + console prop; 4 por | integrated | verified: alpha on light/dark grounds, one scale per board from standing poses, feet anchors, cell bounds, previews / level5_the_study group_testing: replaces the cast actor xeras (same actor ids, dialogue, story flags and positions); player-facing label unchanged | 5 |
| xeras_overhead_sweep_hd | uniform, eyepatch / overhead sweep: far arm 6, near arm 6 (alternatives) | approved_source | — / — | 0 |


Open visual debt (active records, first items):

- xeras_illustrated_v1: Walk board: the second row (frames 4-7) turns him toward the viewer compared with the first row, so the loop changes body angle at frames 4 and 0; needs a consistent redraw.
- xeras_illustrated_v1: Walk exists facing right only and he is never mirrored (asymmetric uniform); a left-facing walk would need new art.
- xeras_illustrated_v1: Terminal frames 2-3: fingertips touching the screen lose a few pixels where they blended with the console glow.
- xeras_illustrated_v1: Terminal and orders anims are packed but no current scene plays them; the turnaround is reference only.


## Portraits (4) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `assessing`, `warning`, `resolute`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_xd_truth`, `fp_dock_talk`, `fp_gunship_talk`, `fp_split_talk`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
