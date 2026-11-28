# Tools

| Script | Does |
|---|---|
| `new.py` | Creates a new character/npc/enemy/item/ability/level/dialogue/scene/artreq from its template |
| `validate.py` | Checks ids, required fields, references (flags, items, enemies, dialogues, speakers) and TODOs |
| `build_registry.py` | Writes `build/registry.json` for the gpt-pack |
| `extract_prototype.py` | Splits the single-file prototype into engine code, images and level/dialogue JSON |
| `build_prototype.py` | Rebuilds the playable single-file prototype from `index.code.html`, the masters and images |
| `proto_map.py` | Which engine constant comes from which master file |
| `cut_approved_art.py` | Cuts labelled sprite boards (`art/source/`) into normalised 112 px sheets in `art/sheets/` (spec in `artcut/specs/`) |
| `cut_portraits.py` | Crops expression panels from portrait sheets into `art/sheets/portraits/` (lossless) |
| `pack_approved_atlases.py` | Packs engine-named candidate atlases into `art/atlases/approved/` |
| `check_approved_art.py` | Validates hashes, cells, anchors, alpha, engine names and portraits; prints OK |

Python 3.9+, no extra packages for the content tools. The art tools (`cut_*`, `pack_*`, `check_approved_art.py`, `artcut/`) need numpy, scipy and Pillow.

## To move in from existing packages
- `scene_diner.py`, `check_scene.py` (diner_scene_integration.zip)
- `scene_rooftop.py`, `check_rooftop.py` (rooftop_scene_integration.zip)
- `build_library.py`, `comps.py`, `build_kit.py`, `recipes.py` (Haven environment)
- gpt-pack's `validate.py` and schema generator → rename to `validate_schema.py`

Later: one generic `scene_to_dialogue.py` for all scenes, and `build_bundle.py` for the engine.
