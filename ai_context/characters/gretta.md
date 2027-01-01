# Gretta (`gretta`) — character context

Kind: hero · master: `content/characters/gretta.char.json` · speaker: `gretta`

Levels: act2_alex_cell, act2_couronne_outskirts, act2_couronne_streets, act2_s1_refugee_camp, act2_s2_ardenne, act2_s3_fort_grossir, act2_s4_valcroix, act2_s5_monte, test_utilities · spoken lines: 30 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/gretta.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `gretta_axe_cast` | `art/atlases/prototype/gretta_axe_cast_atlas.webp` | 3808×2208 | 544×368 @x4 (logical 92.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `gretta_axe_cast` → `gretta_axe` | `art/atlases/prototype/gretta_axe_cast_atlas.webp` | 3808×2208 | 544×368 @x4 (logical 92.0) | 38 | chop:6, cleave:6, counter:3, draw:4, idle:2, invoke:6, parry:4, slide:6, wipe:1 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `gretta_cast` | `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 416×336 @x4 (logical 84.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `gretta_cast` → `gretta` | `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 416×336 @x4 (logical 84.0) | 33 | collapse:4, hurt:3, idle:6, lift:2, push:4, run:6, talk:4, walk:4 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `gretta_cast` → `gretta_boy` | `art/atlases/prototype/gretta_cast_atlas.webp` | 3744×1680 | 416×336 @x4 (logical 84.0) | 5 | catch:3, give_back:2 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| gretta_axe | outrider / ready, cleave, chop, guard and counter, slide, invocation | integrated | — / — | 1 |
| gretta_unarmed | outrider / idle, walk 4, run 6, talk, hurt, camp, strength, pickpocket pair | integrated | — / — | 1 |


Open visual debt (active records, first items):

- gretta_unarmed: walk has 4 drawings
- gretta_axe: no walk with the axe


## Portraits (6) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `warm`, `angry`, `stern`, `sad`, `smile`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_ac_church`, `a2d_co_gate_line`, `a2d_co_gate_meet`, `a2d_co_gate_spider`, `a2d_cs_exp_gretta`, `a2d_s1_arrival`, `a2d_s1_gretta`, `a2d_s1_q1_distribute`, `a2d_s1_tulio`, `a2d_s1_volunteer`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
