# Tools

| Script | Does |
|---|---|
| `new.py` | Creates a new character/npc/enemy/item/ability/level/dialogue/scene/artreq from its template |
| `validate.py` | Checks ids, required fields, references (flags, items, enemies, dialogues, speakers) and TODOs |
| `build_registry.py` | Writes `build/registry.json` for the gpt-pack |
| `extract_prototype.py` | Splits the single-file prototype into engine code, images and level/dialogue JSON |
| `build_prototype.py` | Rebuilds the playable single-file prototype from `index.code.html`, the masters and images |
| `proto_map.py` | Which engine constant comes from which master file |

Python 3.9+, no extra packages.

## To move in from existing packages
- `scene_diner.py`, `check_scene.py` (diner_scene_integration.zip)
- `scene_rooftop.py`, `check_rooftop.py` (rooftop_scene_integration.zip)
- `build_library.py`, `comps.py`, `build_kit.py`, `recipes.py` (Haven environment)
- gpt-pack's `validate.py` and schema generator → rename to `validate_schema.py`

Later: one generic `scene_to_dialogue.py` for all scenes, an atlas builder, and `build_bundle.py` for the engine.
