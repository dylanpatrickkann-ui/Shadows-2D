# guardian (`guardian`) — character context

Kind: art_only · master: `None`

Levels: fangs_point · spoken lines: 4

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/guardian.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `guardian_hd` | `art/atlases/prototype/guardian_hd.png` | 3792×4096 | 632×512 @x4 (logical 128.0) | 0 |  | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `guardian_hd` → `guardian` | `art/atlases/prototype/guardian_hd.png` | 3792×4096 | 632×512 @x4 (logical 128.0) | 51 | activate:6, charge:6, death:6, dormant:1, hurt:6, idle:4, punch:6, slam:6, stagger:3, walk:6, wreck:1 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| guardian_hd__guardian_hd__guardian |  / art package guardian_hd: guardian_hd | library | — / — | 0 |


## Dialogue

`fp_guardian_intro_talk`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
