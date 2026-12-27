# Registering levels and artwork

Both engines, the room renderer, the Studio and the AI context learn which levels and artwork exist from `tools/registry.py`.
Nothing is registered in engine code. `python tools/registry.py` checks everything and prints the next free kit number.

| New | What to do |
|---|---|
| Level | `python tools/new.py level <id> --name "..."`. It is a small street you can play at once. To put it in the story, add it to `content/campaigns/book_one.campaign.json`. |
| Characters (cast sheet) | Nothing after the sheet is built: an `atlas_meta.json` entry with `chars` and `src` is a cast. Its characters stream with the rooms that show them. |
| Scenery kit | Nothing after it is built: `art/atlases/prototype/<name>.json` with `frames`, `atlas` and the next free `im` is a kit. `anims` in it are shared with every prop that names one. |
| Hero sheet, outfit, or a sheet that replaces another | One line in `art/registry.json`: `sheets` (loaded from the start) or `late_sheets` (outfits, scene actions, replacements) |

## The two masters

- `art/registry.json`: `sheets`, `late_sheets`, `casts`, `kits` in order. The order counts: when two hold the same character or frame, the
  later one wins, and a kit's place is its number. Also `companions` (a hero seen as a story character), older aliases and the first pixel boards.
- `content/level_registry.json`: only what a level's own file cannot say. `key` is the short name saves and tests use, `null` switches a
  derived setting off, and `style` gives a room another backdrop type or place on the minimap. Every other setting follows from the level file by
  one rule (`level_settings` in `tools/registry.py`).

A new level that cannot be built is left out of the page with a message in the console; it never stops the game.
Checks: `tests/registry/test_registry.py`; `python tests/godot/test_godot.py --tables` compares both engines.
