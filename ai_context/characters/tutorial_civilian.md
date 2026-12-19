# tutorial_civilian (`tutorial_civilian`) — character context

Kind: art_only · master: `None`

Levels: haven_morning · spoken lines: 0 · tracker: type=npc, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/tutorial_civilian.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `haven_opening_civilian` | `art/atlases/prototype/haven_opening_civilian_atlas.webp` | 2688×896 | 448×448 @x4 (logical 112.0) | 0 |  | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `haven_opening_civilian` → `tutorial_civilian` | `art/atlases/prototype/haven_opening_civilian_atlas.webp` | 2688×896 | 448×448 @x4 (logical 112.0) | 12 | cower:1, defensive:1, idle:1, retrieve:1, startled:1, thankful:1, walk:6 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| haven_opening_2026_12_19__haven_opening_civilian__tutorial_civilian |  / art package haven_opening_2026_12_19: haven_opening_civilian | library | — / — | 0 |


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
