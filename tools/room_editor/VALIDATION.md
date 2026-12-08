# Validation

## 2026-12-08: studio phase 2 (multi-select, asset browser, scale reference, prefabs, rooms, AI patches, ownership)
- `python tools/room_editor/test_studio_e2e.py`: 56/56 in headless Chromium against a temporary repo copy. Covers renderer
  parity (structural for all 76 rooms, pixel for 5), box/Shift selection, group move/align/duplicate/delete, layer lock,
  overlays, copy/paste between rooms with reference remapping, mirroring, the asset browser (catalog, thumbnails, real
  drop, replace), the scale reference, prefabs, room creation and linking, the graph, context export, patch import
  (conflict rejected, rebase, undo), ownership badges, and no-op saves of every other level.
- `python tools/room_editor/test_editor_e2e.py`: 32/32 (it failed on main before: test_skyrail could not open).
- `python -m unittest discover -s tools/room_editor -p 'test_*server.py'`: 16 + 24 tests OK.
- Engine untouched (index.html identical); `python tests/regression/harness.py run`: the same 3 failures as on main.

## 2026-12-02: selection, resize, draw order, history and lossless saves
- `python tools/room_editor/test_editor_e2e.py`: 32/32 in headless Chromium against a temporary repo copy. Covers
  opening and saving all 14 levels without edits (every file byte-identical), selecting a prop by its sprite, dragging
  (footprint follows; one undo step; exact undo/redo), trigger and collider handle resize, Add/Duplicate/Delete, scale
  keys (merged undo), Bring forward via `sort_offset` (art stays put), Alt+click cycling, layer filtering, inspector
  Apply keeping unknown fields, validated save keeping indentation, and a one-line diff when editing a float-heavy file.
- `python -m unittest discover -s tools/room_editor -p 'test_server.py'`: 16 tests, including a simulated browser
  round trip of every level in the repository.
- Engine change (`sort_offset`, opt-in): `python tests/regression/harness.py run` OK, all suites unchanged.
- Before this change, a save without edits rewrote 12 of 14 level files and changed 447 values (`90.0` → `90`).

## Initial implementation
- 12 server tests: validated writes, unknown-field preservation, revision conflicts, validation failures, concurrent
  external changes, localhost/session protections, path restrictions, invalid scales/geometry.
- No browser pass was possible in that environment; the 2026-12-02 end-to-end test covers it now.
