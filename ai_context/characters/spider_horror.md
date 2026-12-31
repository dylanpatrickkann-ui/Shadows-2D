# spider_horror (`spider_horror`) — character context

Kind: art_only · master: `None`

Levels: act2_couronne_outskirts · spoken lines: 0 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/spider_horror.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `spider_horror_cast` | `art/atlases/prototype/spider_horror_cast_atlas.webp` | 3760×2800 | 752×560 @x4 (logical 140.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `spider_horror_cast` → `spider_horror` | `art/atlases/prototype/spider_horror_cast_atlas.webp` | 3760×2800 | 752×560 @x4 (logical 140.0) | 23 | attack:3, defeat:4, idle:2, rear:3, remains:1, run:4, stagger:2, walk:4 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| spider_horror |  / walking, descending, grasping, struck, dead | integrated | — / — | 0 |


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
