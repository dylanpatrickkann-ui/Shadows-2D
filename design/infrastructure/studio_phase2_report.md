# Infrastructure phase 2: room editor → Shadows 2D Studio (implementation report)

Date: 2026-12-08. Branch `editor-studio` on top of `main` at `ac0aa17` (AI context pipeline, PR #17).
The status of every item is tracked in `design/infrastructure/studio_tracker.json`. The usage guide is
`tools/room_editor/README.md`, and the screenshots are in `tools/room_editor/screenshots/`.

## 1. Audit (before any change)

Existing pieces, all kept and extended:

- **Room editor** `tools/room_editor/`. A localhost server and the real paused engine in an iframe (`bridge.js`).
  Features: single selection, drag, handle resize, scale, `sort_offset` draw order, add, duplicate and delete, undo
  and redo, layer filters, and lossless validated atomic saves with revision checks. It had 32 e2e and 16 server tests.
- **Rendering**: `tools/render_room.py` (Pillow port), `render_room_parity.py` (Pillow vs. engine) and
  `render_room_browser.py`.
- **Validation**: `tools/validate.py`. **Regression**: `tests/regression/harness.py`.
- **AI context**: `ai_context/` registries (assets, animations, art status, characters, environments) and previews.

Findings:

1. **Renderer discrepancy (documented in `tools/RENDER_ROOM.md`).** The editor rebuilt levels with `buildLevel(doc)`.
   The game uses `buildLevel(doc, {style: …})` for Level 2, Level 3, Level 4 and the camera test. Rooms whose backdrop
   comes from those options showed the default street; the camera-test bedroom drew `res` instead of `bedroom`.
2. **`test_skyrail` could not be opened** because it has no `LEVEL_BY_ID` entry. Because of this, the existing
   `test_editor_e2e.py` failed on `main` (it timed out on that level).
3. **Generators overwrite hand edits.** Running every `tools/layout_*.py` in an isolated copy showed that
   `layout_level5.py` would revert the five hand-tuned Level 5 rooms, rewrite five approved dialogue files and
   17 NPC records, and delete dialogue files it did not produce. The other generators reproduced the files exactly.
4. The editor had no multi-selection, no asset browser and no way to create exits from scratch. Prop mirroring has
   no engine field.

## 2. What was built

| Area | Result |
|---|---|
| Renderer parity | The preview records the game's `buildLevel` options at boot and the editor passes them on. Level keys come from the engine's own `LEVELS` table. Structural parity holds for **76/76 rooms in 16 levels**. Five rooms (style-option and painted) are **pixel-identical** to the game. The probe would catch the old bug: without the options, the camera-test bedroom builds `res`. The editor canvas keeps the game's render scale (2×). |
| Composition | Shift/Ctrl+click, box select, Ctrl+A. Group move, nudge, duplicate, delete and scale. Copy/paste across rooms and levels with id and reference remapping. Align ×6, distribute ×2. Grid snap and object alignment guides. Layer hide and lock. Corner-bracket outlines. Numeric group move and scale. Mirroring of NPC and spawn facing. Overlays: walkable floor, engine collision boxes, interaction reach (from the engine's `nearNpc`/`near`/utility constants), camera frame and bounds, safe areas, and a flag preview for conditional objects. Undo covers everything. |
| Asset browser | 2,008 catalog entries: kit frames in 6 categories (props, furniture, backgrounds, effects, items, UI), 140 cast actors, 21 costume and animation sets, 88 characters, 80 portraits and painted plates. Search, category and status filters (placeholder, superseded, pending upgrade, approval on record or not, used in this level), cached WebP thumbnails (1–20 KB each), animation strips from the runtime atlas, lifecycle facts from `ai_context/registry` (read-only), drag and drop onto the room, *Place* and *Replace selected*. |
| Scale reference | A real Evan, Alex or loaded NPC frame, drawn by the engine at the room's `hero_scale` and the camera zoom. It can be dragged and is measured: Evan is 46.4 units, 68 px at zoom 1, which matches the documented ~68 px. It is editor state only; saves refuse `_editor*` room keys. |
| Prefabs | `content/prefabs/*.prefab.json` (format `shadows2d.prefab/1`, a new validated content type). Save a selection (relative positions, attached lights included). Each placement gets fresh ids, remapped references and an instance tag. An instance list supports select and detach. Global references are stored and confirmed at every placement. Four starter prefabs were made in the editor. |
| Rooms | Four templates (`templates.json`). New-room form: id, size, floor band, camera, background, spawns, and exits linked both ways. Room duplication with id renaming. Add ▸ Exit with destination room and spawn, kind and `locked_if`. `tools/room_graph.py` derives the graph from exits, scripted `go`, cinematics and legacy grid rooms, and reports broken exits, missing spawns and unreachable rooms. All 16 repository levels report no errors. |
| AI collaboration | *Export room context* zip (281 KB for Tim's apartment). `tools/room_patch.py` (`shadows2d.room_patch/1`): set, unset, merge, add and remove by id. Room sha256 conflict detection with `expect`-based rebase. Preview, apply as one undo step, CLI check and apply. `ai_context/ASSISTANT_PROTOCOL.md` §8 and `INDEX.md` describe the round trip, and `registry/prefabs.json` lists the prefabs. |
| Source ownership | `tools/generated_guard.py` and `content/generated_ledger.json` (268 units). All 8 generator write sites go through it. Hand edits are never overwritten (CONFLICT, exit 1), foreign rooms are kept, manual units are kept, outputs that only reorder or reformat leave files byte-identical, and stale files are removed only if owned and unchanged. The ledger was seeded without writing anything: 241 units in sync, and 27 diverged Level 5 units recorded as `manual`. The editor shows a badge for generated rooms and can adopt a room. |
| Foundation | A `window.Studio` module host: tabs, events, `edit()`, and group, id and narrative helpers. Each feature is a module in `modules/*.js`; the server serves that folder only. |

## 3. Deferred and limits

- **Prop mirroring**: the engine has no prop mirror field, and engine changes were out of scope. Mirroring covers
  NPC and spawn facing only.
- **Prefab template → instance propagation**: needs a policy for per-instance overrides (tracked).
- **Room deletion, multi-room drag between rooms**: not requested; use duplicate and copy/paste.
- **NPC sprite boxes**: still approximate, as before.
- **The annotated render** in the context export is the current camera view. The clean render covers the whole room.
- **Thumbnails** need Pillow (already a project dependency). They are cached in `build/editor_cache/`, which is
  gitignored.
- Larger modules (cinematic timeline, dialogue graph, quest and flag editor, encounter designer, …) are planned in the
  tracker. They were not started.

## 4. Test results (2026-12-08)

| Check | Result |
|---|---|
| `python tools/room_editor/test_studio_e2e.py` (new) | **56/56** |
| `python tools/room_editor/test_editor_e2e.py` (existing) | **32/32** (failed on `main` before; fixed by the level-key fallback) |
| `python -m unittest … test_server.py` (existing) | 16/16 OK |
| `python -m unittest … test_studio_server.py` (new) | 24/24 OK |
| `python tools/validate.py` | OK |
| `python tools/build_prototype.py` | `index.html` unchanged (no engine or content change affects it) |
| `python tests/ai_context/test_build_ai_context.py`, `build_ai_context.py --check` | OK, up to date |
| Every layout generator, run in an isolated copy through the guard | No file changed (no-op), conflict detected on a simulated hand edit |
| `python tests/regression/harness.py run` | 3 failures, **identical on `main`** (Arkham recipe/grade, lighting pass, fog drift speed); no baseline changed |
| `tests/validator/test_v4_rules.py`, `tests/render_room/test_render_room.py` | 1 and 2 failures, identical on `main` (the validator test copies no images; the renderer size tests) |

## 5. Art fidelity

No artwork was modified, resampled or re-encoded. The editor draws placed assets from the original runtime atlases at
the game's render scale (2×); thumbnails are separate cached previews. Memory per level is unchanged because the engine
and content are unchanged.
