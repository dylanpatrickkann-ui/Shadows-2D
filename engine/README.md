# Engine

Game / prototype code. Open `engine/prototype/index.html` in a browser to play.

The engine loads its level, dialogue and prop data from `build/bundle/bundle.js`, which
`python tools/build_bundle.py` generates from `content/`. After changing a level, a dialogue or
`content/props.json`, rebuild the bundle and reload the page. If the bundle is missing the page
says so instead of starting.

| Engine name | Comes from |
|---|---|
| `L1` | `content/levels/level1_errand/level1_errand.level.json` |
| `L2` | `content/levels/level2_breakfast/level2_breakfast.level.json` |
| `DLGS` | every `content/levels/*/dialogue/*.dialogue.json` |
| `PROPMAP` | `content/props.json` (`props`) |

Still inside the prototype code: the prologue (party rooms and its dialogue trees), sprite atlases
(embedded images), `CHARMAP` / `CHARNAME` / `ROOMSTYLE` and the Haven environment library.
