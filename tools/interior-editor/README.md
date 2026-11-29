# Interior editor

A dependency-free browser editor for `shadows2d.level/1`. It edits exported content, without modifying the engine or introducing a new level format.

## Start

From the repository root:

```
python -m http.server 8000 --bind 127.0.0.1
```

Open http://localhost:8000/tools/interior-editor/ and click **Open Alex's bedroom**, or import a level JSON. Opening the HTML directly with `file://` does not support atlas loading.

## Edit

- Filter the interior sprite names and click one to place a new prop. Drag objects to move them; movement is applied when you release the pointer.
- Select a prop, choose **Draw collision**, and drag a rectangle. Existing collision footprints move with their prop.
- Choose **Draw interaction zone** and drag a rectangle. Edit its starter bark, conditions, and effects in the JSON inspector.
- NPCs and spawns appear as labelled markers. Add NPCs through the room JSON inspector, then drag their markers or edit their IDs and dialogue references.
- Select **Room / camera / lights** to edit the room JSON, including backgrounds, camera bounds, ambient colour, and light sources. Bounds and light radii appear as guides.
- Tabletop props move through their `on_top` offsets. Furniture deletion is blocked while props or lights reference it.
- **Apply JSON** commits inspector edits. Undo/redo retain up to 60 editing steps. Export includes the entire level and preserves fields outside the edited object. Replacing an object in the inspector replaces that object in full.

## Save and play

Export downloads `<level_id>.level.json`. Replace the corresponding master file in `content/levels/`, inspect the diff, then run:

```
python tools/validate.py
python tools/build_registry.py
python tools/build_prototype.py
```

Playtest the rebuilt game. Do not rerun `layout_alex_bedroom.py` after manual layout edits: that script regenerates and replaces the bedroom level.

## Preview limits

The preview supports the existing interior atlas, bottom-centre prop anchors, wall layers, tiled backgrounds, attachment placement, and collision/interaction overlays. NPCs are markers. Sprite state conditions, exterior views, gameplay, the actual lighting pass, and the camera viewport are not simulated. JSON/engine coordinate conversion uses the current engine ratio `220/150`; the 4 engine-pixel floor prop offset is included. Other atlas art is preserved in JSON but not drawn. This is a layout editor, not a replacement renderer.

Drafts live in memory until export; closing or reloading prompts if edits are pending. No server write endpoint, packages, external services, or engine modifications are required.

## Checks

```
node --check tools/interior-editor/editor.js
node tools/interior-editor/test.cjs
```

Tests cover lossless loading against the actual bedroom master, collision/attachment movement, failed-edit rollback, undo/redo, and controller operations through a lightweight DOM mock. They do not replace a browser visual check.
