# Engine

`prototype/` holds the playable single-file prototype (the "City of Shadows: Prototype" artifact).

| File | What |
|---|---|
| `prototype/index.html` | Playable build (images and data embedded). Generated: don't edit. |
| `prototype/index.code.html` | The engine code with images replaced by `@asset:` refs. Edit this. |

Data the engine embeds comes from master files (see `tools/proto_map.py`):
levels and dialogue in `content/levels/`, prop drawing recipes (`PROPMAP`) in `content/props.json`, atlas frame data in `art/atlases/prototype/*.json`,
images in `art/atlases/prototype/*.png`.

```
python tools/build_prototype.py                                   # code + masters -> index.html
python tools/extract_prototype.py engine/prototype/index.html --apply   # newer index.html -> repo
```
To update the artifact on claude.ai, publish the rebuilt `index.html` as a new version.

Still embedded as JavaScript only: `PARTY` and `TREES` (prologue rooms and dialogue trees).
