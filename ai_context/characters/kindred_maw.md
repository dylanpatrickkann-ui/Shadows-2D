# kindred_maw (`kindred_maw`) — character context

Kind: art_only · master: `None`

Levels: act2_couronne_mist · spoken lines: 0 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/kindred_maw.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `kindred_cast` | `art/atlases/prototype/kindred_cast_atlas.webp` | 3920×2240 | 784×448 @x4 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `kindred_cast` → `kindred_maw` | `art/atlases/prototype/kindred_cast_atlas.webp` | 3920×2240 | 784×448 @x4 (logical 112.0) | 25 | attack:3, climb:2, defeat:4, idle:4, rear:1, run:4, stagger:3, walk:4 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| kindred_maw |  / stalking, climbing, leaping, damage, defeat, whip tongue | integrated | — / — | 1 |


Open visual debt (active records, first items):

- kindred_maw: no encounter uses it, by design


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
