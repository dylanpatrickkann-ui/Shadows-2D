# Prologue: The Party (`prologue_party`) — scene context

Region: haven · order: 0 · engine key: `party` · master: `content/levels/prologue_party/prologue_party.level.json`

Party: alex · start: 0,0 · tracker: type=level, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

**Summary:** Alex looks for Evan at the party and finds him on the roof.

**Goal:** Find Evan.

Design docs: `content/levels/prologue_party/brief.md`

Preview: `ai_context/previews/scenes/prologue_party.webp` (all rooms); per room `ai_context/previews/rooms/prologue_party__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `0,0` | Unit 4C, living room | 658.6363636363637×305.9090909090909 | g_ted, g_kayla, g_amy, g_u_cap, g_u_girl1, g_u_sleep, g_u_blue, g_u_jacket |  | 3/0 |  | `art/source/prologue_party/living_room.png` |
| `1,0` | Kitchen | 660×304.5454545454546 | g_rob, g_marlowe, g_andre, g_erik, g_u_girl2, g_u_hoodie |  | 0/0 |  | `art/source/prologue_party/kitchen.png` |
| `2,0` | Fourth-floor walkway | 643.6363636363636×312.72727272727275 | g_amara, g_rory, g_u_bucket, g_u_dreads, g_sketchy |  | 0/0 |  | `art/source/prologue_party/walkway.png` |
| `2,-1` | Roof | 643.6363636363636×312.72727272727275 | evan |  | 0/0 |  | `art/source/prologue_party/roof.png` |


## Runtime art loaded for this level (11.88 MB on disk, plus shared boot art)

| asset | px | MB | approval |
|---|---|---|---|
| `art/atlases/prototype/prologue_guests_kitchen_atlas.webp` | 3840×1344 | 1.02 | not_recorded |
| `art/atlases/prototype/prologue_guests_living_atlas.webp` | 3840×1792 | 1.31 | not_recorded |
| `art/atlases/prototype/prologue_guests_walkway_atlas.webp` | 3840×1344 | 0.79 | not_recorded |
| `art/source/prologue_party/kitchen.png` | 1938×811 | 1.92 | not_imported |
| `art/source/prologue_party/living_room.png` | 1935×812 | 2.28 | not_imported |
| `art/source/prologue_party/roof.png` | 1888×833 | 2.3 | not_imported |
| `art/source/prologue_party/walkway.png` | 1888×833 | 2.25 | not_imported |


## Environment kits

| atlas | frames | preview |
|---|---|---|
| `art/atlases/prototype/interior_kit_atlas.png` | 130 | `ai_context/previews/environments/interior_kit_atlas.webp` |

## Dialogue

| id | nodes | lines | speakers | sets flags |
|---|---|---|---|---|
| `prologue_erik` | 8 | 13 | erik | prologue_erik |
| `prologue_living_room_intro` | 1 | 3 | alex |  |
| `prologue_rooftop_evan` | 8 | 26 | alex, evan | prologue_rooftop_evan_completed, roof_evan_contact_unremarked, roof_ichor_offer_not_offered, roof_ichor_offer_offered |
| `prologue_stairwell_dealer` | 17 | 22 | stairwell_dealer | prologue_ichor_bought |
| `prologue_ted` | 4 | 6 | ted | prologue_ted_paid |


## Characters (packs in `ai_context/characters/`)

`alex`, `amara`, `amy`, `andre`, `erik`, `evan`, `kayla`, `marlowe`, `rob`, `rory`, `stairwell_dealer`, `ted`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py prologue_party <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
