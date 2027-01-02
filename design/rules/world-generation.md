# World generation

`tools/worldgen.py` (`./shadows generate`) lays out rooms, settlements, wilderness and whole linked levels from approved kits, and gives greybox
rooms new scenery. What belongs together is data: `tools/worldgen_rules.json`. All values are DRAFT.

    ./shadows generate kinds
    ./shadows generate place village --seed 4 --time dusk --variants 3
    ./shadows generate place village --buildings inn,smithy,cottage,cottage --damage 0.6
    ./shadows generate level brief.json [--apply]
    ./shadows generate redress act2_a1_alainne a1_inn --kind tavern [--apply]
    ./shadows generate check act2_a1_alainne [a1_inn]

Without `--apply` nothing in `content/` changes; level files and pictures go to `build/worldgen/`. The same seed gives the same place.

## What makes a place believable here
- **Work before furniture.** The smallest unit is a group with a purpose: forge, bellows, water and anvil; bar, casks and keeper; bed, nightstand and candle.
- **Settlements have a centre.** The inn and trades stand around the square, homes further out, farms at the edge. Gaps widen with the distance;
  yards belong to the building beside them; fences and trees fill what is left.
- **Doors are doors.** A door exit sits where the building's art has its door (`doors` in the rules). An exit too close for a house gets a side lane.
- **Light has a source.** Every hearth, lantern and forge lights its surroundings; street lamps only after dark.
- **Nature comes in stands.** Two or three kinds a place, neighbours alike, undergrowth at their feet, one landmark off centre.
- **It has to play.** The planner makes up to 28 plans and keeps the best: everything reachable from the first spawn, nothing standing in anything
  else, few repeats, kits within the texture budget.

## A brief
```json
{"id": "west_road", "title": "West road", "seed": 7, "time": "day", "hero": "alex", "places": [
  {"id": "road_in", "kind": "woodland_road"},
  {"id": "village", "kind": "village", "buildings": ["inn", "smithy", "store", "cottage", "farm"], "enter": ["inn", "smithy"]},
  {"id": "pass", "kind": "rocky_pass", "fight": true}]}
```
Places are linked left to right in this order; `enter` builds the interior behind a building's door. A place may also set `name`, `width` (px),
`time`, `damage` (0 to 1), `people` (0 to 1) and `fight` (keeps the front floor clear of rocks). `level --apply` never overwrites a level.

## New scenery for a room that exists
`redress` replaces only the background, camera, light and scenery (ids `<room>_bg_*`, `<room>_set_*`; the same ids as `./shadows dress`). People, story props,
triggers, exits, spawns and encounters stay exactly as they are, and scenery keeps out of their floor. In a room with an encounter the scenery never
blocks. A room dressed before needs `--force`. Painted plates are refused.

## Limits
- Empire and wilderness only. Haven's rooms are painted plates and facade recipes, which this does not make.
- No cave, crypt, temple, stone hall or ship interior. Caves have an approved kit since 2027-01-01 (`tools/cave_look.py` composes them by hand), not yet a rule here; for the others there is none. Interiors all have the timber shell.
- No dialogue, quest, enemy, reward or combat number. Residents are placed without lines.
- Story people stay where they stood, so an innkeeper may not be behind the new bar. Move him in the Studio.
- The pictures of `render_room.py` show dusk and night brighter on props than the game does; judge light in Godot.

## Changing the rules
A piece is `sprite[|alternative]@dx,y[!][?chance]` (`!` mirrored), `sprite#dx,bottom` on the wall, or `sprite^n,dx,inset` on top of piece n of the
group. People are `dx,y,facing`. After a change: `python tests/worldgen/test_worldgen.py`.
