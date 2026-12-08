# Tim (`tim`) — character context

Kind: npc · master: `content/npcs/tim.npc.json` · speaker: `tim`

Levels: level3_arkham_park · spoken lines: 7 · tracker: type=npc, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/tim.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `arkham_tim` | `art/atlases/prototype/arkham_tim_atlas.webp` | 4032×1344 | 672×672 @x6 (logical 112.0) | 0 |  | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `arkham_tim` → `tim` | `art/atlases/prototype/arkham_tim_atlas.webp` | 4032×1344 | 672×672 @x6 (logical 112.0) | 25 | grin:1, handoff:2, idle:8, moon:2, pockets:1, recover:1, sale:5, sale_hold:1, talk:4 | approval **integrated** · resolution hd (x6) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| tim_arkham_v1 |  / idle/talk key poses + six-key sale (+ generic half-vial handoff); 6 dialogue portraits (art/sheets/tim/portraits) | integrated | — / — | 2 |


Open visual debt (active records, first items):

- tim_arkham_v1: Beard is shorter on the sale board than on the canonical idle sheet (handoff note): redraw the sale board for continuity.
- tim_arkham_v1: The drawn vial is full: the half-vial purchase uses a generic reach/withdraw handoff; a half-vial variant is missing.


## Portraits (6) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `amused`, `laugh`, `distant`, `conspiratorial`, `weary`

(* explicit: used only when a line asks for it)


## Dialogue

`l3_tim`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
