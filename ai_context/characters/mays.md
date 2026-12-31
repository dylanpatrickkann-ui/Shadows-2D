# mays (`mays`) — character context

Kind: art_only · master: `None`

Levels: act2_blue_rose_wreck, act2_couronne_streets, act2_e1_first_camp, act2_e2_ostet, act2_e3_hopes_crossing, act2_e4_fourth_camp, act2_e5_veyrac · spoken lines: 14 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/mays.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `mays_cast` | `art/atlases/prototype/mays_cast_atlas.webp` | 4060×2520 | 580×420 @x5 (logical 84.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `mays_cast` → `mays` | `art/atlases/prototype/mays_cast_atlas.webp` | 4060×2520 | 580×420 @x5 (logical 84.0) | 32 | defeat:6, draw:4, idle:4, lash:6, run:6, walk:6 | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| mays_haven_officer | haven officer coat / idle, walk, gestures, ritual, kneeling, lash, defeat, portraits | integrated | — / — | 1 |


Open visual debt (active records, first items):

- mays_haven_officer: lash and defeat have no scene yet


## Portraits (6) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `speaking`, `angry`, `brooding`, `haughty`, `wary`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_e1_mays`, `a2d_e1_q0_camp`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
