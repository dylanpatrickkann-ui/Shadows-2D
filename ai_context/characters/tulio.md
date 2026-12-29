# Tulio (`tulio`) — character context

Kind: hero · master: `content/characters/tulio.char.json` · speaker: `tulio`

Levels: act2_blue_rose_fall, act2_blue_rose_wreck, act2_tulio_ship_escape, test_utilities · spoken lines: 19 · tracker: type=character, written=yes, art_requested=yes, art_in=partial, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/tulio.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `tulio_cast` | `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 576×384 @x4 (logical 96.0) | 0 |  | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `tulio_cast` → `tulio` | `art/atlases/prototype/tulio_atlas.webp` | 4032×2304 | 576×384 @x4 (logical 96.0) | 39 | advance:2, armed:2, draw:3, idle:6, run:8, stagger:6, talk:4, walk:8 | approval **integrated** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `tulio_crew` | `art/atlases/prototype/tulio_crew_atlas.webp` | 3456×352 | 288×352 @x4 (logical 88.0) | 0 |  | approval **approved** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| tulio_narrative | captain / idle 4, walk 8, run 8, talk 4, sword and stumble 12, six portraits | integrated | — / — | 1 |


Open visual debt (active records, first items):

- tulio_narrative: combat drawings for B02 (fencing, wind magic) are a separate package


## Portraits (6) — `art/atlases/prototype/portraits_atlas.png`

`confident`, `happy`, `grief`, `concerned`, `angry`, `neutral`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_br_tulio`, `a2d_br_vow`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
