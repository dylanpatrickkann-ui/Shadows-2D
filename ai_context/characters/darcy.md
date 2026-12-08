# Darcy (`darcy`) — character context

Kind: npc · master: `content/npcs/darcy.npc.json` · bio: `design/characters/darcy.md` · speaker: `darcy`

Levels: level4_sneaking_out · spoken lines: 37 · tracker: type=npc, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/darcy.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `darcy` | `art/atlases/prototype/darcy_atlas.png` | 3584×2240 | 448×448 @x4 (logical 112.0) | 39 | dresses:6, dresses_talk:4, fold:4, fold_hold:1, idle:4, spray:5, spray_hold:1, talk:6, walk:8 | approval **not_recorded** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (shared) |


## Dialogue

`l4_darcy_doorway`, `l4_darcy_interrupt`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
