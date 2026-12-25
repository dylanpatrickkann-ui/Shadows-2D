# haven_mech_soldier (`haven_mech_soldier`) — character context

Kind: art_only · master: `None`

Levels: test_fangs_point · spoken lines: 0

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/haven_mech_soldier.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `haven_mech_soldier_cast` | `art/atlases/prototype/haven_mech_soldier_cast_atlas.webp` | 4032×2688 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `haven_mech_soldier_cast` → `haven_mech_soldier` | `art/atlases/prototype/haven_mech_soldier_cast_atlas.webp` | 4032×2688 | 672×672 @x6 (logical 112.0) | 28 | aim_hold:1, block:5, block_hold:1, block_recover:1, damaged_idle:1, damaged_step:2, idle:1, mauled:4, raise:6, walk:6 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| haven_mech_soldier_v1 |  / mech soldier: walk, raise, aim_hold, block, mauled, damaged states | integrated | — / — | 1 |


Open visual debt (active records, first items):

- haven_mech_soldier_v1: No attack/projectile or death frames: combat use needs attack, hit and death animations.


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
