# Shadows 2D Studio: room editor

Run `python tools/room_editor/server.py` from your checked-out repository, then open **http://127.0.0.1:8765**
(add `?level=<level id>` to open a level directly). Requires Python 3.10+ with Pillow (thumbnails, context renders) and
a desktop browser. On Windows, double-click `start-room-editor.bat` in the repository root. Keep the terminal open;
Ctrl+C stops the server. Use `--port 8766` for another port.

The room is drawn by the **real game renderer** (the prototype engine, paused), built from the master files exactly as
the game builds them, including each level's `LEVELS` style options (renderer parity below). Saving writes the level's
master JSON in this checkout only.

## Quick start

1. Check out a branch and start the server from that checkout.
2. Pick a level and a room at the top. The badge next to *Reload disk* shows a room that a layout generator owns.
3. Click to select, drag to move, Ctrl+S to save. Use the side tabs: **Inspect**, **Assets**, **Scale ref**,
   **Prefabs**, **Rooms**, **AI**.
4. Review `git diff`, run `python tools/build_prototype.py`, test, commit, merge. The editor never commits or pushes.

## Selecting

- **Click** a sprite (prop, NPC, encounter enemy), an **anchor** `+` (spawns, lights, backgrounds), or **inside a
  rectangle** (collider, trigger, exit, footprint). Sprites in front win; among rectangles, the smallest wins.
- **Shift+click** (or Ctrl+click) adds or removes an object. **Drag on empty space** draws a selection box; Shift+drag
  adds to the selection. **Ctrl+A** selects everything that can be picked.
- **Alt+click** again at the same spot steps through everything under the cursor. **Esc** clears the selection.
- Selected objects get corner brackets (the primary one is brighter). The *Selection* list has every object by type.
- **Layers** row: the first checkbox hides a type (guides and picking); the 🔒 checkbox **locks** it: still visible,
  not pickable (e.g. lock Triggers to grab the props under a large trigger).

Guide colours: props blue, NPCs violet, footprints orange, colliders red (filled), triggers yellow (dashed), exits
cyan (dotted), spawns green, lights pale yellow (with radius), encounter enemies pink, floor band green.

## Moving, arranging, scale, draw order

| Do | How |
|---|---|
| Move | Drag. With several objects selected, dragging any of them moves them all. Arrows nudge 1 unit, Shift+arrows 10. A prop's footprint moves with it. |
| Snap | *Snap* rounds drags to that many units (0 = off). *Align guides* snaps the dragged object to other objects' x or depth within 6 screen px and draws a pink guide line. |
| Align / distribute | *Arrange* row: Left / Centre / Right align x; Back / Middle / Front align depth; *Distribute x / depth* spaces 3+ objects evenly. Anchors are used: `pos`, area origins, spawn points. |
| Numbers | Single object: X, Y, size, scale, draw-order and depth fields. Several objects: *Move by Δx/Δy* and *Scale ×*. |
| Resize a collider / trigger / exit / footprint | Select it alone, drag one of the 8 yellow handles. A collider's handles change `w` and `d` (depth); its wall height `h` is in the panel. |
| Scale props / NPCs | `]` / `[` (×1.05), Alt+wheel, *Scale ±* or the Scale field. Applies to every selected prop/NPC. Visual only. |
| Mirror | *Mirror* or `M` flips NPC and spawn `facing`. Props have no mirror field in the engine, so they are left alone (the status line says so). |
| Draw order | *Bring forward* / *Send back* (Page Up / Page Down) step the selection past its neighbour in the engine's real paint order (listed under *Draw order*). This writes `sort_offset`, which changes only the order. |
| Add | *Add ▸ Trigger / Collider / Spawn point / Exit / Light / Footprint*. New exits link to another room; pick the destination room, spawn, kind and an optional `locked_if` requirement in the inspector. |
| Duplicate / copy / paste / delete | Ctrl+D / Ctrl+C / Ctrl+V / Delete work on the whole selection. Copies get new unique ids and their internal references follow (a light hanging on a copied prop points at the copy). Paste works across rooms and levels (the clipboard is in the browser). If the copy contains global references (flags, dialogue, items, level hand-overs), you are asked whether to keep or remove them: nothing narrative is duplicated silently. Delete warns if an id is used elsewhere. |
| Anything else | Edit *Selected source JSON* and click *Apply inspector*. *Room settings* covers floor, camera, backgrounds and `hero_scale`. |

## View overlays

*View* row: **Labels**, **Walkable floor** (the floor band), **Collision** (the engine's built collision boxes, with
wall heights dashed), **Interaction reach** (NPC talk boxes and interaction boxes, using the engine's own `nearNpc` /
`near` limits; utility reach ellipses; `on: interact` trigger areas), **Camera frame** (the game's 960×544 view and the
room's camera bounds) and **Safe areas** (90% action and 80% title safe). **Flags** previews conditional objects with
story flags set (state only; never saved).

## Asset browser (Assets tab)

A searchable catalog of everything the engine can place: kit frames (props, furniture, backgrounds, effects, items,
UI), characters and cast actors, costume and animation sets, painted room plates and portraits. Search matches id, kit,
role and tags. Category chips and a status filter find placeholders, superseded art, pending upgrades, assets with or
without an approval record, and assets used in the open level.

- **Thumbnails** are small cached WebP crops (`/api/thumb*`, cached in `build/editor_cache/`). The browser never loads a
  full atlas just to browse. Placed assets are drawn by the engine from the original runtime atlas, at full
  resolution.
- **Inspect** shows the id, kit and atlas, the file, the size in atlas pixels and logical pixels, the density, the anchor,
  the role and tags, and lifecycle facts read from `ai_context/registry` (read-only): approval, resolution and upgrade
  status, whether the engine loads the asset, whether it is superseded or a placeholder, its packages and its levels.
  Animation sets play any of their animations from a strip of their real frames.
- **Place**: drag a card onto the room (or *Place at view centre*). Kit frames become props (`sprite`, `atlas`, `pos`,
  `solid: false`; wall roles get `layer: wall`). Characters become NPCs (`character`, `facing`, `anim: idle`). Plates
  set the room's painted plate.
- **Replace selected** swaps the sprite (props, background layers) or the character (NPCs). Id, position, scale,
  layer, footprint and every other field are kept.

## Scale reference (Scale ref tab)

Shows a real character (Evan, Alex, any loaded NPC or cast sheet) in the room, drawn with the engine's own frame at the
room's `hero_scale` and the camera zoom. Drag its pink cross. *Show measurements* prints its opaque height and width
in level units and screen pixels (Evan: about 46 units, 68 px at zoom 1). Use it to judge doors, furniture and
buildings. The reference is editor state only: it is never written to the level. The server also refuses any room key
starting with `_editor`. An asset card's *Use as scale reference* button also picks a character.

## Prefabs (Prefabs tab)

Reusable groups of room objects in `content/prefabs/<id>.prefab.json` (format `shadows2d.prefab/1`, checked by
`tools/validate.py` like other content). Select objects, fill in an id, title, category, description and tags, then
click *Save selection as prefab*. Positions are stored relative to the group's origin, and lights that hang on the
selected props are included.

- **Place** from the library (or drag a prefab card onto the room). Every placement gets fresh unique ids, and its
  references are remapped (lights, `on_top`). Each placed object is tagged `"_prefab": {"id", "instance"}`, which keeps
  templates (files) and placed instances (room objects) apart. *Instances in this room* selects or detaches them.
- Global references stored in a prefab (flags, dialogue, items, level hand-overs) are listed in `global_refs`. Each
  placement asks whether to keep them or remove them from the copy.
- Starter prefabs: `diner_table_for_two`, `cafe_table_parasol`, `market_produce_stall`, `clinic_reception_set`.

## Rooms (Rooms tab)

- **Connectivity graph** built from the level data on every refresh (`tools/room_graph.py`); there is no separate
  graph file. Edges come from exits, scripted `go` steps and cinematic rooms. Dashed edges are conditional. Red rings
  mark errors (exit to a missing room or spawn, missing start spawn), yellow rings mark warnings (no spawns,
  potentially unreachable). Click a room to open it.
- **New room** from a template (`tools/room_editor/templates.json`: kit interior, Haven street, painted plate, blank).
  Set the id, name, size, floor band, camera mode and zoom, an optional background sprite and extra spawn names.
  *Link from current room* creates an exit both ways with matching spawns.
- **Duplicate current room** renames every object id inside the copy and asks about global references.

## AI tab: room context export and patch import

- **Export room context** downloads `<level>__<room>__context.zip` (typically 150–400 KB). It contains a clean
  whole-room render (`tools/render_room.py`), the annotated editor view with object ids, `room.json`, `context.json`
  (file sha256, room sha256, git commit, ownership, exits in and out, dialogue, trigger and flag references, asset
  dependencies, validation output), a `README.md` for ChatGPT and a patch template. ChatGPT needs nothing else from the
  repository (`ai_context/ASSISTANT_PROTOCOL.md`, section 8).
- **Import a room patch** (`shadows2d.room_patch/1`, `tools/room_patch.py`): paste it or load the file, then click
  *Check & preview*. The server lists every change. *Apply* makes it one undo step; save validates as usual. Only the
  named values change. If the room changed since the export, the patch applies only when its `expect` values still
  match; otherwise it is rejected and nothing changes. Command line: `python tools/room_patch.py check|apply <patch>`.

## Cinematic Director (Director tab)

Authors cinematics as timelines and previews them with the engine's own cinematic runtime in the stage. Rules and
formats: `design/rules/cinematics.md` ("Event scripting and timelines"). Pick a cinematic: the Studio opens its level and
room. Tracks (camera, actors, dialogue, lighting, ...) hold clips; drag a clip to move it (0.05 s snap), drag its right
edge to change its length, Ctrl+wheel zooms, wheel scrolls, double-click the ruler for a timeline marker. The inspector's
fields come from the vocabulary (`engine/shared/cine_vocabulary.json`); dialogue clips show their nodes, lines and
choices; action clips open in the Animation Workbench. ▶ plays a preview (dialogue waits for you, or autoplays),
⏭ steps one frame, clicking the ruler scrubs (restart + deterministic simulation). Preview never applies persistent
effects or the outcome: the skipped effects are listed. The staging overlay draws markers (drag them in the room),
movement paths, camera framing per shot and draw order. Ctrl+Z / Ctrl+Shift+Z undo and redo, Ctrl+C / Ctrl+V copy
clips. Save validates through `tools/cinefx.py` and writes atomically; a file changed on disk is a conflict. "Export AI
context" downloads the package ChatGPT needs; "Import patch" previews a `shadows2d.cinematic_patch/1` and applies it as
one undo step (a stale revision is rejected). Steps-format cinematics open as JSON and can be converted to a timeline.
Test: `python tools/room_editor/test_director_e2e.py`.

## Dialogue editor (Dialogue tab)

Edits `content/**/dialogue/*.dialogue.json` (the existing format) as a graph or as structured text; rules, the text
syntax and the preview sandbox are in `design/rules/narrative.md`. Pick a dialogue (filter by level) or create one from a
template. Click a node to inspect it; drag a node to move it (saved as editor-only `_layout`); drag from a node's port
(●) to another node to link it (Shift: as a choice). Inspector: speaker, portrait expression, lines (`@speaker (expr): text`
for another speaker), effects, `next`, choices with conditions and effects, entry rules. Ctrl+Z / Ctrl+Shift+Z undo / redo,
Ctrl+S saves (validated by `tools/dialoguefx.py`, revision-checked, atomic; errors refuse the save). **Preview** stages the
dialogue's level and room and runs the engine's own dialogue runtime on a throw-away copy of the configured state (hero,
party, flags, inventory, marks, Sanity, abilities, quest states); every entry rule and choice shows why it passes or fails;
nothing is saved and the room reloads on stop. **Flags and references** searches the derived flag index and previews /
applies safe renames (`tools/flagindex.py`).

## Quests and Encounters (Quests and Encounters tabs)

**Quests** edits `content/quests/*.quest.json`: metadata, stages, objectives (type, target, completion condition or
trigger, requires, alternative group, optional), items, rewards (authored effects; run once), journal text and references
that open the dialogue, cinematic or room. The graph shows stages, requirements (yellow) and alternatives (dashed). A
journal preview evaluates a configured state with `tools/questfx.py`. Planning records carry a badge and never reach the
game. **Encounters** adds encounters, waves and spawns of registered enemy types to the open room (spawns are dragged in
the preview like props; Save JSON writes them), authors utility interactions on the selected prop / NPC / exit, and draws
the exploration overlay (◆ mandatory, ● item reward, ○ optional). Rules: `design/rules/narrative.md`.

Each encounter also has a form for what ends it (survive, protect, escort, escape, investigate, spar; time limits, threat), whether it comes back, and
its once-only rewards. Without an objective it ends when everyone is down.

## Tuning (Tuning tab)

The numbers both engines read, one file at a time: enemies, AI modules, statuses, faction relations, encounter systems, ally actions, utilities,
Alex's combat drawings (frames, effects, the beat in which he falls), and what rooms do (wards, Mist, traps, plates, watchers, breakables, drills, trails, fog, scrying, telepathy and charm difficulty; one file per level). Enemies standing in the open
room come first. A value marked "← module" is inherited: changing it writes an override into that enemy's own file; to change it for every enemy that
shares it, open the module. Only existing values change, never the structure; one save changes only those numbers and keeps the file's layout, runs
`tools/validate.py` and is undone when that refuses. An open "Play in Godot" window follows. Command line: `python tools/tuning.py`.
Room values are saved into the level's file: if that level is open with unsaved edits, save it first, and press "Reload disk" afterwards.

## Campaign and Playtest (Campaign and Playtest tabs)

**Campaign** shows the derived campaign model (`tools/campaignfx.py`): implemented levels in play order with their party,
hand-overs, quests and bosses (open them in the stage), the production register's units by act / route / hub when the
register exists, status indicators, story power grants, open author decisions (never resolved here), continuity findings
and a bounded progression search. It writes nothing. **Playtest** starts the open level from a configured state
(character, party, room / spawn, inventory, equipment, marks, HP, Sanity, flags, quest states, abilities, an encounter),
with optional invulnerability, unlimited resources, overlays and event / condition logs. Saves are refused while it runs
and the room reloads on stop; configurations are saved in `design/playtest/`.

## Undo, saving, playtest

- **Undo / redo**: Ctrl+Z, Ctrl+Shift+Z (or Ctrl+Y). One drag (also a group drag), one arrange command, one paste, one
  prefab placement or one patch is one step. Repeated nudges or scale presses merge into one step.
- **Save** (Ctrl+S) validates an isolated copy of the content with `tools/validate.py`, checks that the file wasn't
  changed on disk since it was loaded, then writes it atomically (keeping the file's permissions).
  - **Nothing you didn't edit changes.** Values come back as they were on disk (`90.0` stays `90.0`), existing keys
    keep their order, unknown fields are kept, and the file keeps its indentation. A save with no edits doesn't touch
    the file.
  - If the file changed on disk (another tool, a `git pull`), the save is refused: *Export* your draft, *Reload disk*,
    redo.
- **Play in Godot** opens the room in the real game with your unsaved edits, and leaves it open: press the button again, or save, and it carries on
  with the new content where the hero stands. In the Director tab, **Godot** plays the saved cinematic. Needs Godot 4.7 or later; an unzipped download in
  your Downloads folder is found by itself (`python tools/godot/preview.py --find`).
- **Playtest** runs the room with normal game controls. *Stop* resets the game state and keeps your edits.

## Source ownership (generated rooms)

Some levels are written by Python layout generators (`tools/layout_*.py`). `content/generated_ledger.json` records
which rooms, files and flags each generator owns, with the sha256 each one had when it was last generated. Generators
write through `tools/generated_guard.py`:

- A unit edited since it was generated (in this editor or by hand) is **never overwritten**. The generator keeps it,
  reports a CONFLICT and exits 1.
- Rooms that a generator never produced (for example, a room added in the editor) are kept.
- Generator output that only reorders units or changes formatting leaves the file byte for byte.

The header badge shows *generated by …* for owned rooms and *edited · generated by …* once you saved edits. Clicking it
**adopts** the room as hand-owned (`policy: manual`), so the generator never writes it again. Alternatively, port your
edit into the generator. Command line: `python tools/generated_guard.py status`,
`python tools/generated_guard.py adopt <file>#room:<id>`, and `SHADOWS_FORCE_GENERATE=1` to overwrite after porting.
On 2026-12-08 the five hand-tuned Level 5 rooms, five Level 5 dialogues and 17 Level 5 NPC records were recorded as manual,
because `layout_level5.py` would otherwise have reverted them.

## Renderer parity

The editor rebuilds each level with the same `buildLevel` options the game uses. The preview records them at boot.
Previously some levels were built without them, so the Level 2, Level 3, Level 4 and camera-test rooms showed the
default street backdrop instead of their interiors. Levels without a `LEVEL_BY_ID` entry (`test_skyrail`) open through
the engine's own `LEVELS` table. `test_studio_e2e.py` checks parity in two ways:

- Every room of every level is compared structurally with the game's own boot build.
- Five rooms with style options or painted plates are compared pixel by pixel.

The editor canvas runs at the game's default render scale, so high-resolution artwork is never shown downscaled.

## Units and fields

Positions are authored level units (room JSON), not screen pixels. Optional fields the editor writes, all valid
in the engine:

- `scale` on props and NPCs, `hero_scale` on rooms (0.05–10, default 1). Visual only.
- `sort_offset` on props and NPCs (level units, default 0): added to the paint-order key only.
- `_prefab` on placed prefab objects (editor metadata; keys starting with `_` are comments to every tool).

## Limits

- Props placed with `on_top` can be selected but not dragged: edit their `on_top` offsets in the inspector.
  Lights tied to a prop (`"prop": ...`) drag along X only (offset).
- NPC sprite boxes are approximate (about Evan's size × scale); click the feet anchor if a box is off.
- Prop mirroring is not supported by the engine; mirroring covers NPC and spawn facing.
- Scripted movement targets don't follow objects you move: check scripts that reference a moved object.
- The clipboard lives in this browser (localStorage); it does not reach other machines.
- Restart the server after switching branches or changing build modules.
- The server binds to localhost, checks Host on every request and Host/Origin plus a per-session token on every write,
  and only writes existing level JSON, prefab files and the ownership ledger. Don't expose it publicly.

## Extending the studio

Feature modules live in `tools/room_editor/modules/*.js` and are listed in `index.html`. A module calls
`Studio.register({id, title, mount(panel)})` to get a side tab, and listens with
`Studio.on('level' | 'room' | 'select' | 'options' | 'tab' | 'drop' | 'flags', fn)`. It changes the document only
through `Studio.edit(fn)`, so every change is one undo step and is saved through the validated save. Shared helpers:
`Studio.extractGroup`, `insertGroup`, `narrativeRefs`, `uniqueId`, `selectMany`, `switchRoom`, `api`, `post`. The server
serves every file in `modules/` and nothing else from disk. Planned modules (cinematic timeline, dialogue graph, quest
and flag editor, encounter designer, …) are listed in `design/infrastructure/studio_tracker.json`.

## Checks

- `python -m unittest discover -s tools/room_editor -p 'test_server.py'`: save path, conflicts, security, and a
  simulated open + save of every level in the repository (must leave each one unchanged).
- `python -m unittest discover -s tools/room_editor -p 'test_studio_server.py'`: room patches (apply, conflict, rebase,
  rejects), room graph (broken exits, missing spawns, unreachable rooms, every repository level), the generator guard
  (no overwrite of hand edits, adopt, force, seed, byte-stable no-op runs, the repository ledger in sync), prefab saves,
  editor-only data refused, endpoint security and the asset catalog.
- `python tools/room_editor/test_editor_e2e.py`: the original UI checks in headless Chromium (open + save of all
  levels byte-identical, select, drag, resize, scale, draw order, add/duplicate/delete, undo/redo, layers, validated save).
- `python tools/room_editor/test_studio_e2e.py`: the studio features in headless Chromium. Covers renderer parity
  (structural for all rooms, pixel for five), box and Shift selection, group move, align and duplicate, layer lock,
  overlays, copy and paste between rooms with reference remapping, mirroring, the asset browser (catalog, thumbnails,
  real drop, replace), the scale reference, prefabs (ids and references), room creation and linking, the graph,
  context export, patch import (conflict rejected, undo), ownership badges and no-op saves. Set
  `EDITOR_SCREENSHOT=/tmp/studio` for screenshots.
- `node --check tools/room_editor/editor.js tools/room_editor/bridge.js tools/room_editor/modules/*.js`.
- Engine edits also need `python tests/regression/harness.py run`.
