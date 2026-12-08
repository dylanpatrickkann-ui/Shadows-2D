# Ted (`ted`) — character context

Kind: npc · master: `content/npcs/ted.npc.json` · speaker: `ted`

Levels: prologue_party · spoken lines: 6

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/ted.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `prologue_guests_living` → `g_ted` | `art/atlases/prototype/prologue_guests_living_atlas.webp` | 3840×1792 | 320×448 @x4 (logical 112.0) | 24 | idle:14, rest:1, settle:1, talk:8 | approval **other** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Dialogue

`prologue_ted`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
