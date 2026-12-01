# Desktop room editor

Run `python tools/room_editor/server.py` from your checked-out repository, then open **http://127.0.0.1:8765**. Requires Python 3.10+ and a desktop browser. On Windows double-click `start-room-editor.bat`. Keep the terminal open. Use `--port 8766` for another port. Ctrl+C stops the server.

## Workflow

1. Check out your working branch; launch the server from that checkout.
2. Select a level/room. This uses the **actual prototype renderer** in paused edit mode.
3. Click an anchor or choose Selection. Drag to move; arrows nudge; Shift = ten units. Snap uses authored level coordinates. A prop's explicit footprint moves with it. For on-top props, edit parent-relative offsets in the inspector.
4. Use X/Y/Scale controls, or edit Selected source JSON and click Apply inspector. Room settings exposes camera, floor, backgrounds and `hero_scale`. Inspector exposes collider sizes, trigger/exit rectangles and light settings. Unknown fields are preserved.
5. Undo/redo: Ctrl+Z / Ctrl+Shift+Z. Ctrl+S saves. Export downloads JSON without saving. Room switching retains changes. Level switching/tab closing warns about unsaved changes.
6. Playtest runs normal game controls and scripts; Stop resets gameplay state and keeps authored edits. Conditional art follows ordinary gameplay flags. This is not a save-game editor.
7. Save validates an isolated copy of content with the repository validator, checks the file revision, then writes the master atomically. External edits cause a conflict instead of being overwritten. Export before reloading a conflicted file.
8. Review `git diff`, run `python tools/build_prototype.py`, test, commit and merge as usual. The editor never commits, pushes or merges.

## Visual scale

Optional JSON fields, all defaulting to 1 and valid from 0.05–10:

- `rooms[].hero_scale`
- `rooms[].npcs[].scale`
- `rooms[].props[].scale`

These scale rendering around the feet/base only. Collisions, movement, interaction reach, height, surfaces and attachments remain explicit; adjust their geometry separately. Existing rooms retain their defaults. Camera +/- changes authored zoom; use camera center/bounds in Room settings for positioning. Fractional zoom can shimmer.

## Scope

Guides show floor bounds, collider/trigger/exit rectangles, feet, object anchors and light radii. Select near an anchor, not a sprite silhouette. Backgrounds without positions are inspector-only. Rectangle sizes are changed in the inspector; drag-resize handles, multi-selection and asset browsing are not included.

Only JSON levels registered in `LEVEL_BY_ID` work. The prologue is not migrated on this branch; it becomes editable after its migration is merged and the server restarted. Hardcoded PARTY content is untouched. Scripted movement targets do not follow object placement automatically: inspect them when moving scripted objects. Conditional objects require prerequisite gameplay flags in playtest.

Generated level JSON can be overwritten by its owning Python layout generator. If you will rerun that generator, update its source as well. The editor does not rewrite generators. Restart after changing branches or build modules. Dialogue editing uses the existing repository workflow.

The server binds to localhost, checks Host/Origin and a per-session write token, and only writes existing level JSON. Do not expose it publicly.

## Checks

`python -m unittest discover -s tools/room_editor -p 'test_*.py'`

`node --check tools/room_editor/editor.js`

`node --check tools/room_editor/bridge.js`

Engine edits also require the project's regression harness. Desktop visual review is required before approving staging.
