# Fog overlays

This covers fog art and previews. For fog in the game (moving layered banks over the whole screen, in front of or
behind characters), see **[room fog](../design/rules/room-fog.md)**: a room `"fog"` object built from the
`fog_atlas` frames, with presets in `tools/fog_presets/`.

`tools/fog.py` generates fog banks, merges sprites into fog after a transparency effect, and previews a fog in a room.
It uses Python, Pillow and numpy, with no browser. Output is straight-alpha RGBA PNG at engine px, in the same style
as the painted `mist_bank_*` / `mist_ribbon_*` frames in `haven_dock_kit_atlas`: soft alpha, cool grey-blue,
billowy tops and soft bottoms.

Each PNG gets a sidecar `<name>.fog.json` with the exact parameters and seed, so you can regenerate or tweak it.
Default output goes to `build/fog/`, which is generated and not committed. When a fog is approved, file it like other
art: cut it into an atlas with `tools/cut_library_pieces.py`, or place it as a background entry.

## 1. Fog banks

```sh
python tools/fog.py bank --width 480 --height 96 --thickness .55 --opacity .8 --seed 3 -o build/fog/bank_a.png
python tools/fog.py bank --thickness .3 --opacity .5 -o build/fog/thin.png                      # low, faint
python tools/fog.py bank --thickness .9 --opacity .95 --billow .25 -o build/fog/thick.png       # tall, dense
python tools/fog.py bank --shape ribbon --width 360 --height 40 --thickness .6 -o build/fog/ribbon.png
python tools/fog.py bank --shape sheet --width 1877 --height 120 --thickness .8 --opacity .45 --tile -o build/fog/haze.png
python tools/fog.py bank --variants 4 --seed 10 -o build/fog/bank.png                            # bank_v1..v4
```

| Option | Default | Effect |
|---|---|---|
| `--shape` | `bank` | `bank`: rises from the bottom edge, with a billowy top and tapered ends. `ribbon`: a floating band, soft on both sides. `sheet`: haze that thickens toward the bottom, for a room-wide ground fog. |
| `--thickness` | .6 | Share of the image height the fog fills, from the bottom for bank/sheet; band height for ribbon. Values above 1 overflow the top. |
| `--opacity` | .75 | Peak alpha, 0–1. |
| `--billow` | .45 | How far the top edge rises and falls. |
| `--puffs` | .5 | Rounded cumulus crests on the top edge. 0 gives smooth waves. |
| `--feature` | 70% of height | Billow size in px. |
| `--softness` / `--bottom-soft` | auto | Soft top edge / soft bottom edge in px. |
| `--taper` | .2 | Share of the width over which the ends thin out. Ignored with `--tile`. |
| `--texture` | .35 | Inner density variation. |
| `--color` / `--highlight` | `#98a8bf` / lifted | Fog colour and crest colour. The default colour is the mean of the painted mist. |
| `--tile` | off | Seamless horizontally, for `repeat_x` / motion layers. |
| `--levels` / `--pixel` | 0 / 1 | Quantised alpha steps and chunky pixel size, for a harder pixel-art look. |
| `--seed` / `--variants` | 1 / 1 | Same seed and options give the same image. |

## 2. Merging sprites into fog

```sh
python tools/fog.py merge build/fog/bank_a.png \
  --sprite "haven_lamp_01@180,146,embed=.6,fade=.5" \
  --sprite "SPR:evan:idle0@280,146,opacity=.85,fade=.3,haze=.25,embed=.45" \
  --sprite "haven_street_02@390,146,opacity=.6,haze=.6,embed=.7" \
  -o build/fog/bank_with_figures.png
```

Each sprite first gets a transparency effect, then is placed inside the fog:

| Key | Default | Effect |
|---|---|---|
| `opacity` | .7 | Overall alpha multiplier. |
| `fade` | .35 | Share of the sprite's visible height that dissolves into the fog. 0 = none. |
| `fade_from` | `bottom` | `bottom`: it sinks into the bank. `top`: it emerges from above. |
| `haze` | .3 | Pull the colour toward the fog's own colour (atmospheric depth). Alpha is kept. |
| `embed` | .5 | Share of the fog that sits in front of the sprite. 0 = sprite on top of the fog; 1 = fully inside it. The fog is split into a back and a front layer whose combined alpha equals the original, so the fog never gets denser and is unchanged away from sprites. |
| `scale`, `flip` | 1, off | Nearest-neighbour scale; mirror. |

- **Global defaults.** `--opacity --fade --fade-from --haze --embed` set the defaults for every sprite. Per-sprite
  keys override them.
- **Positions.** `@X,Y` is where the sprite's anchor lands in fog px: bottom-centre for environment and prop frames
  and PNG files, the feet (ax, ay) for character frames. Later sprites are nearer.
- **Sources.** A `.png` path, any environment/kit frame (`haven_lamp_01`), a prop-board cell (`PROPS:2_3`), or a
  character atlas frame (`SPR:evan:idle0`, `NS:a0_idle0`, `NSH:commuter_a:<frame>`). They resolve through the same
  engine data as `render_room.py`. An unknown source is an error, never a stand-in.
- **Batch.** `--spec file.json` with `{"sprites": [{"src": ..., "at": [x, y], "opacity": ...}]}` does the same in
  bulk.

## 3. Preview in a room

```sh
python tools/fog.py preview level3_arkham_park outskirts build/fog/bank_with_figures.png --at 560,300 -o build/fog/pv.png
```

This renders the whole room with `tools/render_room.py` and lays the fog over it. `--at X,Y` is in level units:
X = left edge, Y = bottom edge, as for kit background `pos`. In camera rooms the fog is scaled by the room zoom
(`--no-zoom` turns that off). The preview puts the fog in front of everything. In the game, its depth depends on how
it is placed: as a background entry it sits behind characters.

## 4. Engine fog art (`fog_atlas`)

```sh
python tools/fog.py atlas            # regenerates art/atlases/prototype/fog_atlas.png/.json from art/requests/fog_atlas.json
python tools/build_prototype.py      # embed it in the playable index.html
```

The request lists every frame with its `bank` options; frames are shelf-packed in order and tagged `im: 10`. Edit the
request, never the PNG. `tests/fog/test_fog.py` fails if the committed atlas does not match its request.

## 5. Moving previews

```sh
python tools/fog.py animate level3_arkham_park outskirts --fog rolling_banks --pan --scale .5 -o build/fog/rolling.gif
python tools/fog.py animate level2_breakfast diner --fog whiteout --seconds 5 -o build/fog/diner.webp
```

This renders the room over time through `tools/render_room.py`'s engine port, so the drift, bob, parallax and the
characters' idle frames all move.

- **`--fog`** takes a preset name, a `.json` file or inline JSON. Without it, the room's own `fog` is used.
- **`--view camera`** (the default) is the game's 960 × 544 frame, following the hero. `--pan` sweeps across the room
  and back to show parallax. `--view full` animates the whole room.
- **Output** is `.gif` (plays everywhere) or `.webp` (smaller, better gradients). `--seconds`, `--fps`, `--start` and
  `--scale` control the size.

Stills work the same way: `python tools/render_room.py <level> <room> --fog <preset> [--camera] [--time T]`.
