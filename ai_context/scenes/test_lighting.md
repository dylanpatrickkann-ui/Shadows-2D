# Test: Lighting (`test_lighting`) — scene context

Region: unassigned · order: test · engine key: `littest` · master: `content/levels/test_lighting/test_lighting.level.json` · TEST LEVEL

Party: evan · start: fp_dock · tracker: —

**Summary:** LightFX demonstration (design/rules/room-lighting.md): Fang's Point lower-dock lighting on the airship-bay layout, and a magick lab with Evan's graphite, Alex's suppression, the Mist and emergency lighting as data presets.

**Goal:** Walk the dock to the open edge, then the lab's five floor zones.

Design docs: —

Preview: `ai_context/previews/scenes/test_lighting.webp` (all rooms); per room `ai_context/previews/rooms/test_lighting__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `fp_dock` | Lighting test: Fang's Point lower dock (night) | 381.82×360 | dock_clipboard_cap, dock_strongman, dock_blonde_tablet, dock_redhead_goggles, dock_bob_cap, dock_goggles_ponytail | magick_lab | 15/2 |  |  |
| `magick_lab` | Lighting test: magick and the Mist (Steamworks hallway layout) | 900×329 | stw_technician_b, stw_overseer_a | fp_dock | 10/5 |  | `art/source/haven_steamworks_2026-12-04/backgrounds/03_observation_hallway.png` |


## Runtime art loaded for this level (9.13 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/steamworks_cast_atlas.webp` | 3840×896 | 0.66 | not_recorded |
| `art/atlases/prototype/steamworks_fx_atlas.webp` | 2961×238 | 0.33 | not_recorded |
| `art/atlases/prototype/steamworks_kit_atlas.webp` | 4071×1193 | 5.02 | not_recorded |
| `art/source/haven_steamworks_2026-12-04/backgrounds/03_observation_hallway.png` | 2172×724 | 3.11 | approved |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_dock_kit_atlas.png` | 82 | `ai_context/previews/environments/haven_dock_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |
| `art/atlases/prototype/steamworks_fx_atlas.webp` | 24 | `ai_context/previews/environments/steamworks_fx_atlas.webp` |
| `art/atlases/prototype/steamworks_kit_atlas.webp` | 156 | `ai_context/previews/environments/steamworks_kit_atlas.webp` |

## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`dock_blonde_tablet`, `dock_bob_cap`, `dock_clipboard_cap`, `dock_goggles_ponytail`, `dock_redhead_goggles`, `dock_strongman`, `evan`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_lighting <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
