# Sophetia (`sophetia`) — character context

Kind: hero · master: `content/characters/sophetia.char.json` · speaker: `sophetia`

Levels: test_fangs_point, test_utilities · spoken lines: 0 · tracker: type=character, written=yes, art_requested=partial

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/sophetia.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/2026-12-19_sophetia_hd_design_master_v1.png` sha256 `7b22f6a026d91be5…` approved 2026-12-19

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `sophetia_cast` | `art/atlases/prototype/sophetia_cast_atlas.webp` | 2240×1344 | 448×448 @x4 (logical 112.0) | 0 |  | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `sophetia_cast` → `sophetia` | `art/atlases/prototype/sophetia_cast_atlas.webp` | 2240×1344 | 448×448 @x4 (logical 112.0) | 18 | hurt:2, idle:7, reach:1, walk:8 | approval **library** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| sophetia_fangs_point_blocking | scholar robes (December 10-11 boards) / Fang's Point blocking: idle 4, walk 8, reach, hurt 2 (15 of the donor's 126 fram | library | — / — | 2 |


Open visual debt (active records, first items):

- sophetia_fangs_point_blocking: Off palette against the 2026-12-19 guide: the cloak reads crimson-plum instead of slate-charcoal. Do not ship.
- sophetia_fangs_point_blocking: No wrist-grab, drag or grip-break pose exists; reach is an open hand.


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
