# recon_drone (`recon_drone`) — character context

Kind: art_only · master: `None`

Levels: act2_e3_hopes_crossing · spoken lines: 0 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/recon_drone.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `recon_drone_cast` | `art/atlases/prototype/recon_drone_cast_atlas.webp` | 4032×2304 | 448×576 @x8 (logical 72.0) | 0 |  | approval **integrated** · resolution hd (x8) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `recon_drone_cast` → `recon_drone` | `art/atlases/prototype/recon_drone_cast_atlas.webp` | 4032×2304 | 448×576 @x8 (logical 72.0) | 31 | damaged:2, fall:2, idle:4, land:4, off:1, perch:5, stowed:1, takeoff:4, talk:4, walk:4 | approval **integrated** · resolution hd (x8) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| recon_drone_v1 |  / views, flight, take-off and landing, damage | integrated | — / — | 1 |


Open visual debt (active records, first items):

- recon_drone_v1: only the hover plays; cruise, take-off, landing and damage have no scene yet


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
