# Interlude: The Blue Rose (`interlude_01_blue_rose`) — scene context

Region: haven · order: 5.5 · engine key: `interlude` · master: `content/levels/interlude_01_blue_rose/interlude_01_blue_rose.level.json`

Party: rose · start: haven_airship_bay · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** After the study's 'Sleep', Haven's lower docks: Rose takes Durran's call, learns there is one staff pass, and throws the burner phone into the clouds.

Design docs: `design/levels/act2/2_01_blue_rose_fall.md`

Preview: `ai_context/previews/scenes/interlude_01_blue_rose.webp` (all rooms); per room `ai_context/previews/rooms/interlude_01_blue_rose__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `haven_airship_bay` | Haven, lower district: airship bay | 381.82×360 | dock_clipboard_cap, dock_strongman, dock_blonde_tablet, dock_redhead_goggles, dock_bob_cap, dock_goggles_ponytail |  | 15/1 |  |  |
| `haven_dock_alcove` | Haven, lower district: a private alcove | 218.18×360 |  |  | 6/0 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/haven_dock_kit_atlas.png` | 82 | `ai_context/previews/environments/haven_dock_kit_atlas.webp` |
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level5_kit_atlas.png` | 249 | `ai_context/previews/environments/level5_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `int_blue_rose_call` | 16 | 18 | durran, narrator, rose |  |


## Characters (packs in `ai_context/characters/`)

`dock_blonde_tablet`, `dock_bob_cap`, `dock_clipboard_cap`, `dock_goggles_ponytail`, `dock_redhead_goggles`, `dock_strongman`, `durran`, `rose`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py interlude_01_blue_rose <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
