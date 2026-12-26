# Couronne (`act2_couronne_streets`) — scene context

Region: unassigned · order: 7.07 · engine key: `None` · master: `content/levels/act2_couronne_streets/act2_couronne_streets.level.json`

Party: evan · start: cs_gate · tracker: type=level, written=partial, art_requested=no, art_in=partial, integrated=yes, tested=2026-12-26: greybox of 2.11, 4 rooms, 1 quests; placeholder text and stand-ins; needs in design/levels/act2/

**Summary:** Evan and Emera slip in with the pilgrims, lose their only part to a pickpocket, catch him, and make enemies of the city guard. Above the city the ritual goes wrong.

**Goal:** Get through the city unseen.

Design docs: `design/levels/act2/2_11_couronne_streets.md`

Preview: `ai_context/previews/scenes/act2_couronne_streets.webp` (all rooms); per room `ai_context/previews/rooms/act2_couronne_streets__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `cs_gate` | Pilgrim gate | 1400×360 | civ_ardenne_03, emera | cs_docks | 10/1 |  |  |
| `cs_docks` | Couronne docks | 1400×360 | civ_calais_06 | cs_gate, cs_alley | 4/2 |  |  |
| `cs_alley` | Slum alleys | 1300×360 | veraken | cs_docks | 3/4 |  |  |
| `cs_ruin` | The burned temple above the city | 1000×360 |  |  | 0/2 | cinematic |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/imp_set_buildings_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_buildings_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_damage_kit_atlas.webp` | 12 | `ai_context/previews/environments/imp_set_damage_kit_atlas.webp` |
| `art/atlases/prototype/imp_set_structure_kit_atlas.webp` | 18 | `ai_context/previews/environments/imp_set_structure_kit_atlas.webp` |
| `art/atlases/prototype/wld_ground_kit_atlas.webp` | 20 | `ai_context/previews/environments/wld_ground_kit_atlas.webp` |
| `art/atlases/prototype/wld_parallax_kit_atlas.webp` | 21 | `ai_context/previews/environments/wld_parallax_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `a2d_cs_arrival` | 1 | 1 | narrator |  |
| `a2d_cs_emera` | 1 | 1 | narrator |  |
| `a2d_cs_pilgrim` | 1 | 1 | narrator |  |
| `a2d_cs_sailor` | 1 | 1 | narrator |  |
| `a2d_cs_thief_missing` | 1 | 2 | narrator |  |
| `a2d_cs_thief_ritual` | 2 | 4 | narrator |  |
| `a2d_cs_thief_run` | 1 | 1 | narrator |  |
| `a2d_cs_thief_summoning` | 1 | 1 | narrator |  |
| `a2d_cs_veraken` | 2 | 3 | narrator |  |


## Characters (packs in `ai_context/characters/`)

`emera`, `evan`, `veraken`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py act2_couronne_streets <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
