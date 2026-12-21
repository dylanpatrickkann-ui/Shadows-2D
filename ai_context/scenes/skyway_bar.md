# Haven: Skyway Bar (`skyway_bar`) — scene context

Region: unassigned · order: 6.4 · engine key: `skybar` · master: `content/levels/skyway_bar/skyway_bar.level.json`

Party: alex · start: skyway_bar_room · tracker: type=level, written=yes, art_requested=partial, art_in=partial, integrated=yes, tested=partial

**Summary:** Alex, Evan and Rose meet at the Skyway Bar. Rose explains the Awakening; Sophetia arrives and names herself. Chapter Four, pp. 27–29.

**Goal:** Join Rose and Evan at the booth.

Design docs: `design/gdd/briefs/skyway_bar.md`

Preview: `ai_context/previews/scenes/skyway_bar.webp` (all rooms); per room `ai_context/previews/rooms/skyway_bar__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `skyway_bar_room` | Skyway Bar — Fang’s Point | 455.664×360 | evan_companion, rose, sophetia, barista, resident_denim_woman, resident_bomber_glasses, passenger_book, passenger_phone |  | 1/1 |  | `art/source/fangs_point_recovered_2026_12_19/skyway_bar_at_fangs_point.png` |


## Runtime art loaded for this level (10.36 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/haven_residents_b_atlas.webp` | 4032×2688 | 2.17 | not_recorded |
| `art/atlases/prototype/haven_vendors_atlas.webp` | 3840×2688 | 2.59 | not_recorded |
| `art/atlases/prototype/skyrail_cast_atlas.webp` | 3840×2240 | 1.68 | not_recorded |
| `art/atlases/prototype/sophetia_cast_atlas.webp` | 4000×1200 | 1.57 | not_recorded |
| `art/rooms/skyway_bar/booth_table_foreground.png` | 164×161 | 0.04 | not_recorded |
| `art/source/fangs_point_recovered_2026_12_19/skyway_bar_at_fangs_point.png` | 2172×724 | 2.3 | candidate |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |
| `art/atlases/prototype/level5_fx_atlas.png` | 39 | `ai_context/previews/environments/level5_fx_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `skyway_bar_talk` | 62 | 62 | alex, evan, narrator, old_woman, rose, sophetia |  |


## Characters (packs in `ai_context/characters/`)

`alex`, `evan`, `evan_companion`, `rose`, `sophetia`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py skyway_bar <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
