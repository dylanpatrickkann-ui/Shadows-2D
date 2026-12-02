# Desktop room editor

Run `python tools/room_editor/server.py` from your checked-out repository, then open **http://127.0.0.1:8765**
(add `?level=<level id>` to open a level directly). Requires Python 3.10+ and a desktop browser. On Windows,
double-click `start-room-editor.bat` in the repository root. Keep the terminal open; Ctrl+C stops the server. Use `--port 8766` for another port.

The room is drawn by the **real game renderer** (the prototype engine, paused), built from the master files, so what
you see is what the game shows. Saving writes the level's master JSON in this checkout only.

## Quick start

1. Check out a branch and start the server from that checkout.
2. Pick a level and a room at the top.
3. Click something to select it, drag it into place, and press Ctrl+S.
4. Review `git diff`, run `python tools/build_prototype.py`, test, commit, merge. The editor never commits or pushes.

## Selecting

- **Click a sprite** (prop, NPC, encounter enemy), an **anchor** `+` (spawns, lights, backgrounds), or **inside a
  rectangle** (collider, trigger, exit, footprint). Sprites in front win; among rectangles, the smallest wins.
- The selected object keeps the drag even if something else is drawn in front of it.
- **Alt+click** again at the same spot to step through everything under the cursor.
- **Esc** clears the selection. The *Selection* list on the right has every object, grouped by type.
- **Layers** (the checkbox row) hide guides and stop picking for a type, e.g. untick Triggers to grab the props under a
  big trigger area.

Guide colours: props blue, NPCs violet, footprints orange, colliders red (filled), triggers yellow (dashed), exits
cyan (dotted), spawns green, lights pale yellow (with radius), encounter enemies pink, floor band green.

## Moving, resizing, scale, draw order

| Do | How |
|---|---|
| Move | Drag. Arrows nudge 1 unit, Shift+arrows 10. *Snap* rounds drags to that many units (0 = off). A prop's footprint moves with it. |
| Move only a footprint | Drag the orange rectangle itself. |
| Resize a collider / trigger / exit / footprint | Select it, drag one of the 8 yellow handles. A collider's handles change `w` and `d` (depth); its wall height `h` is in the panel. |
| Scale a prop or NPC | `]` / `[` (×1.05), Alt+mouse wheel, *Scale ±* buttons, or the Scale field. Visual only. |
| Draw order | *Bring forward* / *Send back* (Page Up / Page Down) step the selection past its neighbour in the engine's real paint order (listed under *Draw order*). This writes `sort_offset`, which changes only the order. The *Depth anchor* field (`depth_offset`) also moves the art. |
| Add | *Add ▸ Trigger / Collider / Spawn point* places one in the middle of the view. *Footprint* adds one to the selected prop. New triggers have no effects: fill them in the inspector. |
| Duplicate / delete | Ctrl+D / Delete. Duplicates get a unique id. Delete warns if the id is used elsewhere in the level. |
| Anything else | Edit *Selected source JSON* and click *Apply inspector*. *Room settings* covers floor, camera, backgrounds and `hero_scale`. |

## Undo, saving, playtest

- **Undo / redo**: Ctrl+Z, Ctrl+Shift+Z (or Ctrl+Y). One drag or one inspector change is one step. Repeated nudges or
  scale presses on the same object within a moment merge into one step. A click that moves nothing adds no step.
- **Save** (Ctrl+S) validates an isolated copy of the content with `tools/validate.py`, checks that the file wasn't changed
  on disk since it was loaded, then writes it atomically.
  - **Nothing you didn't edit changes.** Values come back as they were on disk (`90.0` stays `90.0`), existing keys keep
    their order, unknown fields are kept, and the file keeps its indentation. A save with no edits doesn't touch the file.
  - One file (`level2_breakfast`) mixes indentation styles; an edited save normalises its odd block to the file's
    main style.
  - If the file changed on disk (another tool, a `git pull`), the save is refused: *Export* your draft, *Reload disk*, redo.
- **Export** downloads the current JSON without saving. Switching rooms keeps edits; switching levels or closing the tab
  warns about unsaved changes.
- **Playtest** runs the room with normal game controls. *Stop* resets the game state and keeps your edits. Conditional
  objects follow gameplay flags; this is not a save-game editor.

## Units and fields

Positions are authored level units (room JSON), not screen pixels. Optional fields the editor writes, all valid
in the engine:

- `scale` on props and NPCs, `hero_scale` on rooms (0.05–10, default 1). Visual only: collisions, reach and heights
  stay explicit, so adjust footprints/colliders separately.
- `sort_offset` on props and NPCs (level units, default 0): added to the paint-order key only.

## Limits

- Props placed with `on_top` can be selected but not dragged: edit their `on_top` offsets in the inspector.
  Lights tied to a prop (`"prop": ...`) drag along X only (offset); set their height in the panel.
- NPC sprite boxes are approximate (about Evan's size × scale); click the feet anchor if a box is off.
- No multi-selection, no asset browser, no exits created from scratch (duplicate an existing exit instead).
- Scripted movement targets don't follow objects you move: check scripts that reference a moved object.
- Generated level JSON can be overwritten by its Python layout generator (`tools/layout_*.py`). If you'll rerun that
  generator, change its source too.
- Only levels registered in `LEVEL_BY_ID` open. Restart the server after switching branches or changing build modules.
- The server binds to localhost, checks Host/Origin and a per-session token, and only writes existing level JSON.
  Don't expose it publicly.

## Checks

- `python -m unittest discover -s tools/room_editor -p 'test_server.py'`: save path, conflicts, security, and a
  simulated open + save of every level in the repository (must leave each one unchanged).
- `python tools/room_editor/test_editor_e2e.py`: drives the real UI in headless Chromium against a temporary copy of
  the repo: open + save of all levels byte-identical, select by sprite, drag, resize, scale, draw order, add/duplicate/
  delete, undo/redo, layers, validated save. Set `EDITOR_SCREENSHOT=/tmp/ed` for screenshots.
- `node --check tools/room_editor/editor.js` and `node --check tools/room_editor/bridge.js`.
- Engine edits also need `python tests/regression/harness.py run`.
