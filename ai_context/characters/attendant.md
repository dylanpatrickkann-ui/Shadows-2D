# attendant (`attendant`) — character context

Kind: art_only · master: `None`

Levels: act2_xeras_debrief · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/attendant.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `xd_cast` | `art/atlases/prototype/xd_cast_atlas.webp` | 4000×780 | 400×390 @x5 (logical 78.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `xd_cast` → `attendant` | `art/atlases/prototype/xd_cast_atlas.webp` | 4000×780 | 400×390 @x5 (logical 78.0) | 5 | idle:1, walk:4 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| attendant_debrief | uniform / idle, walk 3, serving 4 | integrated | — / — | 1 |


Open visual debt (active records, first items):

- attendant_debrief: walk has 3 drawings


## Portraits (1) — `art/atlases/prototype/portraits_atlas.png`

`neutral`

(* explicit: used only when a line asks for it)


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
