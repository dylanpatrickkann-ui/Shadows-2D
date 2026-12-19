# Room PNG renderer

Renders a whole room to one PNG straight from the checked-out level JSON and artwork. Python 3.9+ with Pillow and
numpy, nothing else: no Chromium, Playwright, Electron, web server, build step or network access.

```sh
python tools/render_room.py <level_id> <room_id> -o <out.png>
```

Examples:

```sh
python tools/render_room.py level3_arkham_park outskirts -o /mnt/data/arkham-outskirts.png
python tools/render_room.py level2_breakfast diner -o /mnt/data/diner.png
python tools/render_room.py level2_breakfast diner --seated -o /mnt/data/diner-seated.png
python tools/render_room.py prologue_party '1,0' --guides -o build/kitchen.png
python tools/render_room.py level3_arkham_park outskirts --fog rolling_banks --camera --time 2 -o build/fog.png
```

The level id is the folder under `content/levels/` (a path to a `.level.json` also works). Unknown levels, rooms or
spawns fail with the list of valid ids. stdout is just the output path. Default output is
`build/room_renders/<level>_<room>.png`.

## What the image shows

- **The entire room, at the game's scale.** Rooms with a camera object (`"camera": {"zoom": 2, "bounds": ...}`)
  are their camera bounds at the room zoom, with nearest-neighbour pixels like the game (the diner is
  2347 × 998). Other rooms are the room width × 544 at zoom 1, and never narrower than the 960 px screen
  (the outskirts are 1280 level units = 1877 px wide). The camera and spawn never crop the image, and larger
  rooms give larger images.
- **A clean art-review frame.** There is no HUD, no prompts, name tags, bubbles or dialogue box, no menus and no
  editor guides (add guides with `--guides`).
- **Characters.** NPCs stand at their authored positions, facing and anim. The player stands at the `arrival`
  spawn, or else the level's start spawn, the first spawn, or `--spawn NAME`. As in the game, the player stands on
  top of any collider under the spawn. `--no-hero` leaves the player out.
- **A fixed frame.** Idle frames, dancer facing, ambient prop motion and beacons use `--time` (default 0). Output is
  deterministic.
- **Fresh-start state.** Flags are empty and Marks are the level's starting value, so conditional props, NPCs and
  sprite states are as at the level start. `--flag NAME` (repeatable) sets story flags first.
- **Fog.** A room's `fog` layers (design/rules/room-fog.md) are drawn at `--time`. `--fog <preset|file.json|JSON>`
  tries fog on a room without editing the level (presets: `tools/fog_presets/`).
- **`--camera [--camera-x X]`** renders the game's own 960 × 544 camera frame instead of the whole room. It follows
  the hero, or centres on world x `X`, with the in-game sky parallax.
- **`--seated`** shows the room's `hero_seating` state: the hero in the booth, as while that seating dialogue runs.
  In the diner, Evan only takes the approved opposite seat in Chuck's booth once `diner_sunday_breakfast` reaches
  node `night`, and he gets up when that conversation ends. Without `--seated` the image shows the state at room
  entry: Evan standing at `arrival`, Chuck seated alone.

## How it works

`tools/roomrender/` is a Python port of the engine's room composition, function by function (`buildLevel`,
`addProp`, `hEnvBg`, `hBuilding`, `hFloor`, `hInterior`, `hGrade`, `kitBg`, `drawProp`, `drawNpc`, `drawHero`,
`drawChuckInBooth`, `applyLighting`, ...), drawn on a small numpy implementation of the canvas 2D API.

- `engine.py` reads the masters the build injects (`tools/proto_map.py`). Engine constants come straight from
  `engine/prototype/index.code.html`: PROPR, CHARMAP, ROOMSTYLE, the per-level `buildLevel` style options, atlas
  load sites and image order. A change in the engine that breaks the parsing fails loudly.
- The port draws what the game draws: the Haven facade recipes (buildings, anchored ground-floor modules, bays,
  cornices, crests, fixtures, decor and decals), floor tiles, the room `grade` (saturate, brightness and tint, with
  graded library props) and sky fog, kit and painted backdrops, motion layers at their entry phase, props with
  states, `on_top`, wall layer, scale and elevation, code furniture blocks, character atlases, cast sheets, seated
  booth poses with their table-front foreground, the lighting pass (ambient, light pools and glows) and the diner's
  warm screen tint.
- Rooms on the layered model (`lighting.influence`, LightFX) light the background and dim the characters by
  `influence.characters`. Tint colour, zones, emissive and particles are not drawn; a `NOTE` line says so. For the exact
  in-game picture use the gallery (`design/infrastructure/visual_review.md`).
- Depth order is the engine's: sort by depth key, then height, then insertion order. So foreground occlusion
  matches the game. A lamp in a facade recipe's `decor` or `fixtures` is part of the backdrop, behind everyone. A
  lamp placed as a room prop is depth-sorted with the characters.

## Reports

Anything the port cannot draw, and any missing art, prints one line on stderr naming the room, the object and the
feature. Nothing is silently left out and no generic art is substituted:

```
UNSUPPORTED room innsmouth_study_test, npc second_man: character 'red_cap_guy' has no sheet or CHARMAP entry; game shows generic NPC x7
UNSUPPORTED room <room>, prop <id>: sprite 'x' not found in any atlas; game shows the props.json 'label' board art instead
UNSUPPORTED room <room>: missing image file art/atlases/prototype/....png
```

`--strict` exits 3 when there is any UNSUPPORTED line. `NOTE` lines describe where a still differs from play by
design.

- **Parallax sky.** A parallax sky is drawn as at camera x=0 and extended across the room, because a still has no
  single camera. In the outskirts the facade covers the sky completely.
- **Play-state overlays are left out.** These are perception/Sanity effects, the prologue's drunk double vision,
  the warlock telekinesis cue, and encounter enemies (they spawn during play).
- **Fonts.** Code-drawn text (the medical-study flyer, day-street signs) uses a local fallback font. The game
  requests Oswald/Barlow from Google Fonts.

## Checking it against the engine (dev only)

`python tools/render_room_parity.py --all` (needs Playwright and Chromium) draws every room in the real engine with
its canvas enlarged to the whole room, renders it again with `render_room.py`, and prints the share of pixels that
differ by more than 16/255. Run it after engine changes.

On 2026-12-02 all 56 rooms were within 0.25%, and 46 of them within 0.01%. The remainder is one-pixel seams on
sprites drawn at non-integer scale (the prologue cast at 2.55×, zoom 1.35/1.4 rooms) and the fallback font on the
Level 3 flyer.

## Browser renderer

`tools/render_room_browser.py` is the previous renderer: the real engine in Chromium, one 960 × 544 camera frame with
the HUD. Keep it for gameplay framing checks. It loads levels through the room editor. Since 2026-12-08 the editor
rebuilds every level with the game's own `LEVELS` style options (recorded from the engine at boot), so backdrops match
the game there too; `tools/room_editor/test_studio_e2e.py` checks it for every room.
