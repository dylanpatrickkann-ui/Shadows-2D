# rainoc (`rainoc`) — character context

Kind: art_only · master: `None`

Levels: act2_couronne_streets, act2_e1_first_camp, act2_e2_ostet, act2_e3_hopes_crossing, act2_e4_fourth_camp, act2_e5_veyrac · spoken lines: 46 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/rainoc.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `rainoc_blades_cast` | `art/atlases/prototype/rainoc_blades_cast_atlas.webp` | 3920×1760 | 560×352 @x4 (logical 88.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `rainoc_blades_cast` → `rainoc_blades` | `art/atlases/prototype/rainoc_blades_cast_atlas.webp` | 3920×1760 | 560×352 @x4 (logical 88.0) | 55 | delayed:3, draw:5, fall:2, hurt:1, idle:2, light_counter:2, parry:4, pebble:6, recover:2, slash:4, stagger:3, staggered:2, strike:6, throw:6, thrust:3, walk:4 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `rainoc_cast` | `art/atlases/prototype/rainoc_cast_atlas.webp` | 3744×1280 | 416×320 @x4 (logical 80.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `rainoc_cast` → `rainoc` | `art/atlases/prototype/rainoc_cast_atlas.webp` | 3744×1280 | 416×320 @x4 (logical 80.0) | 30 | dash:4, idle:4, pass_out:5, ritual:4, run:4, talk:3, walk:6 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| rainoc_sabres | warlock captain / draw, guard, strikes, parries, throw, stagger | integrated | — / — | 1 |
| rainoc_story | warlock captain / idle, walk 6, run and dash, talk 6, ritual 6, fainting 6 | integrated | — / — | 0 |


Open visual debt (active records, first items):

- rainoc_sabres: no walk with drawn sabres


## Portraits (6) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `amused`, `speaking`, `smug`, `stern`, `distressed`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_cs_thief_ritual`, `a2d_e1_q0_camp`, `a2d_e1_q0_rainoc`, `a2d_e1_q0_talk`, `a2d_e1_q1_praise`, `a2d_e1_rainoc`, `a2d_e2_rainoc`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
